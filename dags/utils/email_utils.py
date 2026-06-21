"""
email_utils.py — Alertes email SMTP pour le pipeline RPS BOA
"""

import json
import os
import smtplib
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from jinja2 import Template

# ── Templates HTML ───────────────────────────────────────
TEMPLATE_EMPLOYEE = """
<!DOCTYPE html><html><head>
<style>
  body{font-family:Arial,sans-serif;background:#f0f2f5;padding:20px;margin:0}
  .wrapper{max-width:660px;margin:0 auto}
  .card{background:white;border-radius:14px;overflow:hidden;
        box-shadow:0 4px 20px rgba(0,0,0,0.10)}
  .header{background:linear-gradient(135deg,#003087,#1565C0);color:white;
           padding:24px 28px;text-align:center}
  .header h2{margin:0;font-size:20px;font-weight:800;letter-spacing:-0.3px}
  .header p{margin:6px 0 0;opacity:0.75;font-size:13px}
  .body{padding:24px 28px}
  .emp-block{border-left:4px solid {{border_color}};padding:12px 16px;
             background:{{level_bg}};border-radius:0 10px 10px 0;margin:16px 0}
  .emp-block h3{margin:0 0 4px;color:#003087;font-size:17px}
  .emp-block p{margin:0;color:#555;font-size:13px}
  .metrics{display:table;width:100%;border-collapse:separate;border-spacing:8px;margin:16px 0}
  .metric{display:table-cell;background:#f8fafc;border-radius:10px;
          padding:12px 14px;text-align:center;width:50%}
  .metric-label{color:#64748b;font-size:11px;display:block;text-transform:uppercase;
                letter-spacing:0.05em;margin-bottom:4px}
  .metric-value{color:#003087;font-size:22px;font-weight:800;display:block}
  .badge{display:inline-block;padding:4px 14px;border-radius:20px;
         font-weight:700;font-size:13px}
  .causes-title{font-size:14px;font-weight:700;color:#1e293b;margin:20px 0 10px}
  .cause-row{display:flex;gap:12px;align-items:flex-start;padding:12px;
             background:#f8fafc;border-radius:10px;margin-bottom:8px;
             border:1px solid #e2e8f0}
  .cause-icon{font-size:16px;margin-top:1px;flex-shrink:0}
  .cause-body{flex:1}
  .cause-label{font-size:13px;font-weight:600;color:#1e293b;margin:0 0 2px}
  .cause-detail{font-size:11px;color:#64748b;margin:0;line-height:1.5}
  .cause-cat{font-size:10px;font-weight:700;color:#94a3b8;text-transform:uppercase;
             letter-spacing:0.06em;margin-top:4px;display:block}
  .impact-badge{font-size:10px;font-weight:700;padding:2px 8px;
                border-radius:10px;white-space:nowrap;flex-shrink:0;margin-top:2px}
  .imp-critique{background:#fee2e2;color:#991b1b}
  .imp-eleve{background:#ffedd5;color:#9a3412}
  .imp-modere{background:#fef9c3;color:#854d0e}
  .imp-faible{background:#f0fdf4;color:#166534}
  .reco-box{background:{{reco_bg}};border:1px solid {{reco_border}};
            border-radius:10px;padding:14px 16px;margin-top:16px}
  .reco-title{font-size:11px;font-weight:700;color:{{reco_color}};
              text-transform:uppercase;letter-spacing:0.06em;margin:0 0 4px}
  .reco-text{font-size:13px;color:{{reco_color}};margin:0;line-height:1.5}
  .footer{text-align:center;color:#94a3b8;font-size:11px;
          padding:16px;border-top:1px solid #f1f5f9;margin-top:4px}
  .meta-line{color:#94a3b8;font-size:12px;margin-top:16px;padding-top:12px;
             border-top:1px solid #f1f5f9}
</style></head><body>
<div class="wrapper">
<div class="card">
  <div class="header">
    <h2>⚠️ Alerte Risque Psychosocial — RPS BOA</h2>
    <p>Bank of Africa · Système de Détection RH Intelligent · {{mois_cycle}}</p>
  </div>
  <div class="body">
    <p style="color:#334155;font-size:14px;margin:0 0 4px">Bonjour,</p>
    <p style="color:#475569;font-size:13px;margin:0 0 16px">
      Un collaborateur présente un niveau de risque psychosocial
      <strong style="color:{{border_color}}">{{niveau}}</strong> nécessitant votre attention.
    </p>

    <div class="emp-block">
      <h3>{{prenom}} {{nom}}</h3>
      <p>{{poste}} &nbsp;·&nbsp; {{departement}}</p>
    </div>

    <div class="metrics">
      <div class="metric">
        <span class="metric-label">Score Risque PSY</span>
        <span class="metric-value" style="color:{{border_color}}">{{score_psy}}%</span>
      </div>
      <div class="metric">
        <span class="metric-label">Niveau de Risque</span>
        <span class="metric-value">
          <span class="badge" style="background:{{level_bg}};color:{{border_color}}">{{niveau}}</span>
        </span>
      </div>
    </div>

    <p class="causes-title">Facteurs de risque identifiés par le système :</p>
    {% for c in causes %}
    <div class="cause-row">
      <span class="cause-icon">{{c.icone}}</span>
      <div class="cause-body">
        <p class="cause-label">{{c.label}}</p>
        <p class="cause-detail">{{c.detail}}</p>
        <span class="cause-cat">{{c.categorie}}</span>
      </div>
      <span class="impact-badge imp-{{c.impact_class}}">{{c.impact}}</span>
    </div>
    {% endfor %}

    <div class="reco-box">
      <p class="reco-title">{{reco_icon}} Action recommandée</p>
      <p class="reco-text">{{action}}</p>
    </div>

    <p class="meta-line">
      Cycle : <strong>{{mois_cycle}}</strong> &nbsp;|&nbsp;
      Modèle : <strong>{{model_name}}</strong> &nbsp;|&nbsp;
      Généré le : <strong>{{date_generation}}</strong>
    </p>
  </div>
  <div class="footer">
    RPS BOA Alert System — Bank of Africa © {{annee}}<br>
    <em>Ce message est confidentiel et destiné exclusivement aux équipes RH autorisées.</em>
  </div>
</div>
</div>
</body></html>
"""

TEMPLATE_DEPT = """
<!DOCTYPE html><html><head>
<style>
  body{font-family:Arial,sans-serif;background:#f5f5f5;padding:20px}
  .card{background:white;border-radius:12px;padding:24px;max-width:680px;margin:0 auto;
        box-shadow:0 4px 16px rgba(0,0,0,0.1)}
  .header{background:linear-gradient(135deg,#4a148c,#6a1b9a);color:white;
           padding:20px;border-radius:8px 8px 0 0;text-align:center}
  table{width:100%;border-collapse:collapse;margin:16px 0}
  th{background:#f3e5f5;color:#4a148c;padding:10px;text-align:left}
  td{padding:8px 10px;border-bottom:1px solid #f0f0f0}
  tr:hover{background:#fafafa}
  .footer{text-align:center;color:#999;font-size:12px;margin-top:16px}
</style></head><body>
<div class="card">
  <div class="header">
    <h2 style="margin:0">📊 Alerte Département — Risque RPS Élevé</h2>
    <p style="margin:8px 0 0;opacity:0.8">Bank of Africa — Rapport Mensuel {{mois_cycle}}</p>
  </div>
  <div style="padding:20px">
    <p>Le département <strong>{{departement}}</strong> présente un taux de risque
       psychosocial de <strong>{{taux_risque}}%</strong>, supérieur au seuil d'alerte.</p>

    <table>
      <tr><th>Indicateur</th><th>Valeur</th></tr>
      <tr><td>Effectif total</td><td>{{nb_employes}}</td></tr>
      <tr><td>Employés à haut risque</td><td>{{nb_haut_risque}}</td></tr>
      <tr><td>Taux risque PSY</td><td>{{taux_risque}}%</td></tr>
      <tr><td>Score PSY moyen</td><td>{{score_moyen}}%</td></tr>
    </table>

    <h4>Top 5 employés les plus à risque :</h4>
    <table>
      <tr><th>Matricule</th><th>Poste</th><th>Score PSY</th><th>Niveau</th></tr>
      {% for e in top_employes %}
      <tr>
        <td>{{e.matricule}}</td><td>{{e.poste}}</td>
        <td>{{e.score_psy}}%</td><td>{{e.niveau_risque}}</td>
      </tr>
      {% endfor %}
    </table>
  </div>
  <div class="footer">RPS BOA Alert System — Bank of Africa © {{annee}}</div>
</div>
</body></html>
"""

TEMPLATE_CHAMPION = """
<!DOCTYPE html><html><head>
<style>
  body{font-family:Arial,sans-serif;background:#f5f5f5;padding:20px}
  .card{background:white;border-radius:12px;padding:24px;max-width:600px;margin:0 auto}
  .header{background:linear-gradient(135deg,#1b5e20,#2e7d32);color:white;
           padding:20px;border-radius:8px;text-align:center}
  .metric{background:#f1f8e9;border-radius:8px;padding:12px;margin:8px 0;display:flex;justify-content:space-between}
  .footer{text-align:center;color:#999;font-size:12px;margin-top:16px}
</style></head><body>
<div class="card">
  <div class="header">
    <h2 style="margin:0">🏆 Nouveau Modèle Champion Détecté</h2>
    <p style="margin:8px 0 0;opacity:0.8">Sera déployé au prochain cycle mensuel</p>
  </div>
  <div style="padding:20px">
    <p>Un nouveau modèle candidat a surpassé le champion actuel :</p>
    <div class="metric"><span>Modèle</span><strong>{{model_name}}</strong></div>
    <div class="metric"><span>Cible</span><strong>{{target}}</strong></div>
    <div class="metric"><span>AUC-ROC</span><strong>{{auc}}</strong></div>
    <div class="metric"><span>F1-Score</span><strong>{{f1}}</strong></div>
    <div class="metric"><span>Recall</span><strong>{{recall}}</strong></div>
    <div class="metric"><span>MCC</span><strong>{{mcc}}</strong></div>
    <div class="metric"><span>Cycle</span><strong>{{mois_cycle}}</strong></div>
    <div class="metric"><span>MLflow Run ID</span><code>{{run_id[:8]}}...</code></div>
    <p style="background:#fff9c4;padding:12px;border-radius:8px;margin-top:16px">
      ⏳ Ce modèle sera automatiquement promu en production au début du prochain cycle.
    </p>
  </div>
  <div class="footer">RPS BOA MLOps System — Bank of Africa © {{annee}}</div>
</div>
</body></html>
"""


def _send(to_list: list, subject: str, html_body: str):
    """Envoie un email HTML via SMTP."""
    host = os.getenv("SMTP_HOST", "smtp.gmail.com").strip()
    port = int(os.getenv("SMTP_PORT", 587))
    user = os.getenv("SMTP_USER", "").strip()
    pwd = os.getenv("SMTP_PASSWORD", "").strip()
    frm = os.getenv("SMTP_FROM", user).strip()

    if not user or not pwd:
        print(f"[EMAIL] SMTP non configuré — simulation envoi à {to_list}")
        print(f"[EMAIL] Sujet : {subject}")
        return

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = frm
    msg["To"] = ", ".join(to_list)
    msg.attach(MIMEText(html_body, "html", "utf-8"))

    try:
        with smtplib.SMTP(host, port) as s:
            s.starttls()
            s.login(user, pwd)
            s.sendmail(frm, to_list, msg.as_string())
        print(f"[EMAIL] ✉️  Envoyé à {to_list} — {subject}")
    except Exception as e:
        print(f"[EMAIL] Erreur lors de l'envoi SMTP ({e}) — simulation envoi à {to_list}")
        print(f"[EMAIL] Sujet : {subject}")


def _parse_causes_email(cause_raw: str) -> list:
    """Parse les causes JSON et prépare les données pour le template email."""
    IMPACT_CLASS = {
        "Critique": "critique",
        "Élevé": "eleve",
        "Modéré": "modere",
        "Faible": "faible",
    }
    try:
        causes = json.loads(cause_raw) if cause_raw else []
        if not isinstance(causes, list):
            raise ValueError
        result = []
        for c in causes:
            if c.get("impact") == "Faible" and c.get("prio", 0) == 0:
                continue  # skip profil stable
            result.append(
                {
                    "icone": c.get("icone", "🟠"),
                    "label": c.get("label", ""),
                    "detail": c.get("detail", ""),
                    "categorie": c.get("categorie", ""),
                    "impact": c.get("impact", "Modéré"),
                    "impact_class": IMPACT_CLASS.get(c.get("impact", "Modéré"), "modere"),
                }
            )
        return result or [
            {
                "icone": "🟡",
                "label": "Score de risque composite élevé",
                "detail": "Plusieurs indicateurs modérés convergents détectés par le modèle",
                "categorie": "Analyse globale",
                "impact": "Modéré",
                "impact_class": "modere",
            }
        ]
    except (json.JSONDecodeError, ValueError, TypeError):
        return [
            {
                "icone": "🟠",
                "label": cause_raw[:120] if cause_raw else "Risque détecté",
                "detail": "",
                "categorie": "Analyse ML",
                "impact": "Modéré",
                "impact_class": "modere",
            }
        ]


def send_employee_alert(employee: dict, mois_cycle: str, model_name: str, recipients: list):
    score_psy = round(employee["score_psy"] * 100, 1)
    score_att = round(employee["score_attrition"] * 100, 1)
    niveau = employee["niveau_risque"]

    # Palette couleur par niveau
    NIVEAU_STYLE = {
        "Critique": ("#DC2626", "#FEF2F2", "#FECACA", "#FEF2F2", "#FECACA", "#DC2626", "🚨"),
        "Élevé": ("#EA580C", "#FFF7ED", "#FED7AA", "#FFF7ED", "#FED7AA", "#EA580C", "⚠️"),
        "Modéré": ("#CA8A04", "#FEFCE8", "#FEF08A", "#FEFCE8", "#FEF08A", "#CA8A04", "💡"),
    }
    border_color, level_bg, _, reco_bg, reco_border, reco_color, reco_icon = NIVEAU_STYLE.get(
        niveau, ("#16A34A", "#F0FDF4", "#BBF7D0", "#F0FDF4", "#BBF7D0", "#16A34A", "✅")
    )

    action = {
        "Critique": "Entretien RH urgent à planifier sous 48h. Alerter le manager direct et la direction RH.",
        "Élevé": "Planifier un entretien de suivi dans la semaine. Proposer un accompagnement confidentiel.",
        "Modéré": "Entretien informel recommandé dans le mois. Surveiller l'évolution des indicateurs.",
    }.get(niveau, "Maintenir le suivi RH régulier.")

    causes = _parse_causes_email(employee.get("cause_risque", ""))

    html = Template(TEMPLATE_EMPLOYEE).render(
        prenom=employee.get("prenom", ""),
        nom=employee.get("nom_naissance", ""),
        poste=employee.get("poste", ""),
        departement=employee.get("unite_organisat", ""),
        score_psy=score_psy,
        score_attrition=score_att,
        niveau=niveau,
        border_color=border_color,
        level_bg=level_bg,
        reco_bg=reco_bg,
        reco_border=reco_border,
        reco_color=reco_color,
        reco_icon=reco_icon,
        causes=causes,
        action=action,
        mois_cycle=mois_cycle,
        model_name=model_name,
        date_generation=datetime.now().strftime("%d/%m/%Y %H:%M"),
        annee=datetime.now().year,
    )
    subject = f"⚠️ Alerte RPS {niveau} — {employee.get('prenom','')} {employee.get('nom_naissance','')} [{mois_cycle}]"
    _send(recipients, subject, html)


def send_dept_alert(dept_stats: dict, top_employes: list, mois_cycle: str, recipients: list):
    html = Template(TEMPLATE_DEPT).render(
        departement=dept_stats["unite_organisat"],
        nb_employes=dept_stats["nb_employes"],
        nb_haut_risque=dept_stats["nb_haut_risque"],
        taux_risque=round(dept_stats["pct_haut_risque"], 1),
        score_moyen=round(dept_stats["score_psy_moy"] * 100, 1),
        top_employes=[{**e, "score_psy": round(e["score_psy"] * 100, 1)} for e in top_employes],
        mois_cycle=mois_cycle,
        annee=datetime.now().year,
    )
    subject = f"📊 Alerte Département RPS — {dept_stats['unite_organisat']} [{mois_cycle}]"
    _send(recipients, subject, html)


def send_suspect_alert(model_name: str, target: str, auc: float, mois_cycle: str, recipients: list):
    """Alerte envoyée quand le champion actuel a AUC >= 0.99 (surapprentissage probable)."""
    TEMPLATE_SUSPECT = """
    <!DOCTYPE html><html><head>
    <style>
      body{font-family:Arial,sans-serif;background:#fff8f0;padding:20px}
      .card{background:white;border-radius:12px;max-width:600px;margin:0 auto;
            box-shadow:0 4px 16px rgba(0,0,0,0.1);overflow:hidden}
      .header{background:linear-gradient(135deg,#b45309,#d97706);color:white;
              padding:20px 24px;text-align:center}
      .header h2{margin:0;font-size:19px}
      .header p{margin:6px 0 0;opacity:0.8;font-size:13px}
      .body{padding:24px 28px}
      .metric{background:#fef3c7;border-radius:8px;padding:12px 16px;
              margin:8px 0;display:flex;justify-content:space-between;align-items:center}
      .metric span{color:#92400e;font-size:13px}
      .metric strong{color:#b45309;font-size:15px}
      .warning-box{background:#fef3c7;border:2px solid #f59e0b;border-radius:10px;
                   padding:14px 16px;margin-top:16px}
      .warning-title{color:#b45309;font-weight:700;font-size:13px;margin:0 0 6px}
      .warning-text{color:#92400e;font-size:13px;margin:0;line-height:1.6}
      .action-box{background:#fff7ed;border:1px solid #fed7aa;border-radius:10px;
                  padding:14px 16px;margin-top:12px}
      .footer{text-align:center;color:#999;font-size:11px;padding:14px;
              border-top:1px solid #f1f5f9}
    </style></head><body>
    <div class="card">
      <div class="header">
        <h2>⚠️ Champion ML Suspect — Surapprentissage Détecté</h2>
        <p>Bank of Africa · RPS MLOps System · {{mois_cycle}}</p>
      </div>
      <div class="body">
        <p style="color:#334155;font-size:14px;margin:0 0 16px">
          Le modèle champion actuellement en production présente une performance
          <strong>anormalement élevée</strong>, symptomatique d'un surapprentissage.
          Il sera automatiquement remplacé au prochain cycle.
        </p>
        <div class="metric"><span>Modèle concerné</span><strong>{{model_name}}</strong></div>
        <div class="metric"><span>Cible</span><strong>{{target}}</strong></div>
        <div class="metric"><span>AUC-ROC mesuré</span>
          <strong style="color:#dc2626">{{auc}} > 0.99 ⚠️</strong></div>
        <div class="metric"><span>Cycle détection</span><strong>{{mois_cycle}}</strong></div>

        <div class="warning-box">
          <p class="warning-title">🔍 Pourquoi est-ce problématique ?</p>
          <p class="warning-text">
            Une AUC de 0,99 ou supérieure sur le jeu de test suggère que le modèle a
            mémorisé les données d'entraînement plutôt que d'apprendre des patterns
            généralisables. Cela peut conduire à des prédictions peu fiables sur de
            nouvelles données en production.
          </p>
        </div>

        <div class="action-box">
          <p class="warning-title">✅ Action automatique prise</p>
          <p class="warning-text">
            Le système a déclenché un remplacement forcé du champion. Un nouveau modèle
            candidat (AUC inférieure à 0,99) sera promu au prochain cycle mensuel.
            Aucune action manuelle n'est requise, mais une vérification dans l'interface
            MLflow est recommandée.
          </p>
        </div>
      </div>
      <div class="footer">RPS BOA MLOps System — Bank of Africa © {{annee}}</div>
    </div>
    </body></html>
    """
    html = Template(TEMPLATE_SUSPECT).render(
        model_name=model_name,
        target=target,
        auc=round(auc, 4),
        mois_cycle=mois_cycle,
        annee=datetime.now().year,
    )
    subject = f"⚠️ Champion ML Suspect (AUC={auc:.4f}) — {model_name} [{mois_cycle}]"
    _send(recipients, subject, html)


def send_champion_alert(champion: dict, mois_cycle: str, recipients: list):
    html = Template(TEMPLATE_CHAMPION).render(
        model_name=champion["model_name"],
        target=champion["target"],
        auc=round(champion["auc_roc"], 4),
        f1=round(champion["f1_score"], 4),
        recall=round(champion["recall"], 4),
        mcc=round(champion["mcc"], 4),
        mois_cycle=mois_cycle,
        run_id=champion.get("mlflow_run_id", ""),
        annee=datetime.now().year,
    )
    subject = f"🏆 Nouveau Champion ML Détecté — {champion['model_name']} [{mois_cycle}]"
    _send(recipients, subject, html)
