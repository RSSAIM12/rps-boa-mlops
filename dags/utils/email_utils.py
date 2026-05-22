"""
email_utils.py — Alertes email SMTP pour le pipeline RPS BOA
"""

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
  body{font-family:Arial,sans-serif;background:#f5f5f5;padding:20px}
  .card{background:white;border-radius:12px;padding:24px;max-width:640px;margin:0 auto;
        box-shadow:0 4px 16px rgba(0,0,0,0.1)}
  .header{background:linear-gradient(135deg,#1a237e,#283593);color:white;
           padding:20px;border-radius:8px 8px 0 0;text-align:center}
  .badge{display:inline-block;padding:4px 14px;border-radius:20px;font-weight:bold;font-size:14px}
  .critical{background:#ffebee;color:#c62828}
  .high{background:#fff3e0;color:#e65100}
  .metric{background:#f8f9fa;border-radius:8px;padding:12px;margin:8px 0}
  .metric label{color:#666;font-size:12px;display:block}
  .metric value{color:#1a237e;font-size:20px;font-weight:bold}
  .footer{text-align:center;color:#999;font-size:12px;margin-top:16px}
</style></head><body>
<div class="card">
  <div class="header">
    <h2 style="margin:0">⚠️ Alerte RPS — Risque Psychosocial</h2>
    <p style="margin:8px 0 0;opacity:0.8">Bank of Africa — Système RH Intelligent</p>
  </div>
  <div style="padding:20px">
    <p>Bonjour,</p>
    <p>Un employé présente un niveau de risque psychosocial <strong>{{niveau}}</strong>
       nécessitant votre attention.</p>

    <div style="border-left:4px solid #c62828;padding-left:16px;margin:16px 0">
      <h3 style="margin:0 0 8px;color:#1a237e">{{prenom}} {{nom}}</h3>
      <p style="margin:0;color:#666">{{poste}} — {{departement}}</p>
    </div>

    <div style="display:flex;gap:12px;flex-wrap:wrap">
      <div class="metric" style="flex:1">
        <label>Score Risque PSY</label>
        <value>{{score_psy}}%</value>
      </div>
      <div class="metric" style="flex:1">
        <label>Score Attrition</label>
        <value>{{score_attrition}}%</value>
      </div>
      <div class="metric" style="flex:1">
        <label>Niveau de Risque</label>
        <value><span class="badge {{badge_class}}">{{niveau}}</span></value>
      </div>
    </div>

    <h4 style="color:#1a237e">Signaux détectés :</h4>
    <ul>
      {% for signal in signaux %}<li>{{signal}}</li>{% endfor %}
    </ul>

    <div style="background:#e8eaf6;border-radius:8px;padding:16px;margin-top:16px">
      <strong>Action recommandée :</strong> {{action}}
    </div>

    <p style="color:#666;font-size:13px;margin-top:16px">
      Cycle de prédiction : <strong>{{mois_cycle}}</strong> |
      Modèle : <strong>{{model_name}}</strong>
    </p>
  </div>
  <div class="footer">RPS BOA Alert System — Bank of Africa © {{annee}}</div>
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


def send_employee_alert(employee: dict, mois_cycle: str, model_name: str, recipients: list):
    score_psy = round(employee["score_psy"] * 100, 1)
    score_att = round(employee["score_attrition"] * 100, 1)
    niveau = employee["niveau_risque"]
    badge_class = "critical" if niveau == "Critique" else "high"

    signaux = []
    if employee.get("ab_nb_cert_psy", 0) > 0:
        signaux.append(f"{int(employee['ab_nb_cert_psy'])} certificat(s) psychiatrique(s) détecté(s)")
    if employee.get("ab_nb_retards", 0) > 5:
        signaux.append(f"{int(employee['ab_nb_retards'])} retards cumulés")
    if employee.get("ev_note_n1_moy", 5) < 3:
        signaux.append(f"Note N+1 basse : {employee['ev_note_n1_moy']:.1f}/5")
    if employee.get("cg_solde_min", 20) < 5:
        signaux.append(f"Solde congé minimal : {int(employee['cg_solde_min'])} jours")
    if not signaux:
        signaux.append("Score de risque composite élevé")

    action = (
        "Entretien RH urgent requis dans les 48h"
        if niveau == "Critique"
        else "Planifier un entretien de suivi dans la semaine"
    )

    html = Template(TEMPLATE_EMPLOYEE).render(
        prenom=employee.get("prenom", ""),
        nom=employee.get("nom_naissance", ""),
        poste=employee.get("poste", ""),
        departement=employee.get("unite_organisat", ""),
        score_psy=score_psy,
        score_attrition=score_att,
        niveau=niveau,
        badge_class=badge_class,
        signaux=signaux,
        action=action,
        mois_cycle=mois_cycle,
        model_name=model_name,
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
