import io

import numpy as np
import pandas as pd
import streamlit as st
from db_connector import fetch_employees_data

BOA_BLUE = "#003087"
BOA_GOLD = "#C9A84C"
RISK_COLORS = {
    "Critique": "#DC2626",
    "Élevé": "#EA580C",
    "Modéré": "#CA8A04",
    "Normal": "#16A34A",
    "Faible": "#16A34A",
    "Très Faible": "#16A34A",
}
RISK_BG = {
    "Critique": "#FEF2F2",
    "Élevé": "#FFF7ED",
    "Modéré": "#FEFCE8",
    "Normal": "#F0FDF4",
    "Faible": "#F0FDF4",
    "Très Faible": "#F0FDF4",
}
RISK_BORDER = {
    "Critique": "#FECACA",
    "Élevé": "#FED7AA",
    "Modéré": "#FEF08A",
    "Normal": "#BBF7D0",
    "Faible": "#BBF7D0",
    "Très Faible": "#BBF7D0",
}

ICON_BRIEFCASE = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#94A3B8" stroke-width="2"><rect width="20" height="14" x="2" y="7" rx="2" ry="2"/><path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/></svg>'
ICON_MAPPIN = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#94A3B8" stroke-width="2"><path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/></svg>'
ICON_USER = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#94A3B8" stroke-width="2"><path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>'
ICON_CALENDAR = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#94A3B8" stroke-width="2"><rect width="18" height="18" x="3" y="4" rx="2" ry="2"/><line x1="16" x2="16" y1="2" y2="6"/><line x1="8" x2="8" y1="2" y2="6"/><line x1="3" x2="21" y1="10" y2="10"/></svg>'
ICON_CLOCK = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#94A3B8" stroke-width="2"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>'
ICON_CHECK = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#16A34A" stroke-width="2"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><path d="m9 11 3 3L22 4"/></svg>'


@st.cache_data(ttl=120, show_spinner=False)
def _load():
    df = fetch_employees_data()
    if df.empty:
        return df
    df = df.sort_values("Score", ascending=False).drop_duplicates(subset=["ID"], keep="first")
    return df.reset_index(drop=True)


fdf_raw = _load()

if "selected_emp" not in st.session_state:
    st.session_state.selected_emp = None

if "emp_id" in st.query_params:
    emp_id = st.query_params["emp_id"]
    row_match = fdf_raw[fdf_raw["ID"] == emp_id] if not fdf_raw.empty else pd.DataFrame()
    if not row_match.empty:
        d = row_match.iloc[0].to_dict()
        for k, v in d.items():
            if isinstance(v, float) and np.isnan(v):
                d[k] = None
        st.session_state.selected_emp = d
    del st.query_params["emp_id"]

if fdf_raw.empty:
    st.info("ℹ️ Aucune donnée disponible.")
    st.stop()


def norm_risk(niv):
    return {"Faible": "Normal", "Très Faible": "Normal"}.get(niv, niv)


# ── Filters ────────────────────────────────────────────────────────────────────
st.markdown('<div class="clean-card" style="padding:14px 20px; margin-bottom:14px;">', unsafe_allow_html=True)
f1, f2, f3, f4 = st.columns([2, 1.2, 1, 1])
with f1:
    search = st.text_input("🔍 Matricule ou nom", placeholder="Matricule ou nom…", label_visibility="collapsed")
with f2:
    lieu_opts = ["Tous"] + sorted(fdf_raw["Lieu"].dropna().unique().tolist())
    lieu_filter = st.selectbox("Lieu", lieu_opts, label_visibility="collapsed")
with f3:
    risk_opts = ["Tous", "Critique", "Élevé", "Modéré", "Normal"]
    risk_filter = st.selectbox("Risque", risk_opts, label_visibility="collapsed")
with f4:
    # Excel export button
    risk_employees = fdf_raw[fdf_raw["Niveau Risque"].apply(norm_risk).isin(["Critique", "Élevé"])]
    if not risk_employees.empty:
        export_df = risk_employees[
            ["ID", "Nom", "Poste", "Departement", "Pole", "Score", "Niveau Risque", "Cause Risque"]
        ].copy()
        buf = io.BytesIO()
        with pd.ExcelWriter(buf, engine="openpyxl") as writer:
            export_df.to_excel(writer, index=False, sheet_name="Risque Élevé")
        st.download_button(
            "📥 Excel",
            data=buf.getvalue(),
            file_name="employes_risque.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
            help="Exporter les employés à risque élevé/critique",
        )

fdf = fdf_raw.copy()
if search:
    q = search.lower()
    fdf = fdf[fdf["ID"].str.lower().str.contains(q, na=False) | fdf["Nom"].str.lower().str.contains(q, na=False)]
if lieu_filter != "Tous":
    fdf = fdf[fdf["Lieu"] == lieu_filter]
if risk_filter != "Tous":
    fdf = fdf[fdf["Niveau Risque"].apply(norm_risk) == risk_filter]

st.markdown(
    f'<div style="text-align:right;margin-top:-10px;padding-bottom:4px;"><span style="font-size:12px;color:var(--text-light);">{len(fdf)} résultat(s)</span></div>',
    unsafe_allow_html=True,
)
st.markdown("</div>", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
emp = st.session_state.selected_emp

if emp is not None:
    # ══ PROFILE DETAIL VIEW ══════════════════════════════════════════════════
    niv = norm_risk(str(emp.get("Niveau Risque", "Normal")))
    color = RISK_COLORS.get(niv, "#94A3B8")
    bg_badge = RISK_BG.get(niv, "#F1F5F9")
    bd_badge = RISK_BORDER.get(niv, "#E2E8F0")
    score = min(emp.get("Score", 0) or 0, 100)
    nom_parts = str(emp.get("Nom", "?")).split()
    initials = "".join(w[0].upper() for w in nom_parts[:2])
    lieu = emp.get("Lieu", "Siège")
    if lieu is None or (isinstance(lieu, float) and np.isnan(lieu)) or str(lieu).strip() in ("", "N/A"):
        lieu = "Siège"
    poste = emp.get("Poste", "—") or "—"
    dept = emp.get("Departement", "—") or "—"
    pole = emp.get("Pole", "—") or "—"
    anc = emp.get("anciennete_ans", 0) or 0
    anc_str = f"{anc:.1f} ans" if anc else "—"
    contrat = emp.get("type_contrat", "—") or "—"

    if st.button("← Retour à la liste", key="back_to_list"):
        st.session_state.selected_emp = None
        st.rerun()

    prof_left, prof_right = st.columns([3, 2], gap="medium")

    with prof_left:
        st.markdown(
            f"""
<div style="background:var(--bg-card);border-radius:14px;border:1px solid var(--border);box-shadow:var(--shadow-card);overflow:hidden;">
<div style="background:{BOA_BLUE};padding:20px 18px;">
<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;">
<span style="font-size:10px;font-weight:700;color:rgba(255,255,255,0.6);letter-spacing:0.1em;text-transform:uppercase;">Profil employé</span>
</div>
<div style="display:flex;align-items:center;gap:12px;">
<div style="width:50px;height:50px;border-radius:50%;background:{BOA_GOLD};display:flex;align-items:center;justify-content:center;font-size:17px;font-weight:800;color:white;">{initials}</div>
<div>
<p style="margin:0;font-size:17px;font-weight:800;color:white;">{emp.get('Nom','—')}</p>
<p style="margin:2px 0 0;font-size:12px;color:rgba(255,255,255,0.7);">{poste} • {emp.get('ID','—')}</p>
</div></div></div>
<div style="padding:18px;">
<div style="background:var(--bg-badge-area);border-radius:12px;padding:16px;margin-bottom:18px;text-align:center;">
<p style="margin:0 0 10px;font-size:11px;font-weight:700;color:var(--text-light);text-transform:uppercase;letter-spacing:0.07em;">Score de Risque PSY</p>
<svg width="130" height="75" viewBox="0 0 130 75" style="display:block;margin:0 auto;">
<path d="M 15 65 A 50 50 0 0 1 115 65" fill="none" stroke="var(--border-strong)" stroke-width="10" stroke-linecap="round"/>
<path d="M 15 65 A 50 50 0 0 1 115 65" fill="none" stroke="{color}" stroke-width="10" stroke-linecap="round" stroke-dasharray="{(score/100)*157} 200"/>
<text x="65" y="60" text-anchor="middle" font-size="24" font-weight="800" fill="{color}">{int(score)}</text>
</svg>
<div style="margin-top:6px;"><span class="badge" style="background:{bg_badge};color:{color};border:1px solid {bd_badge};">{niv}</span></div>
</div>
<p style="margin:0 0 10px;font-size:13px;font-weight:700;color:var(--text-main);">Informations RH</p>
<div style="margin-bottom:18px;">
<div class="profile-info-row">{ICON_BRIEFCASE}<span style="font-size:12px;color:var(--text-light);flex:1;">Département</span><span style="font-size:12px;font-weight:600;color:var(--text-sub);text-align:right;max-width:160px;">{dept}</span></div>
<div class="profile-info-row">{ICON_MAPPIN}<span style="font-size:12px;color:var(--text-light);flex:1;">Lieu</span><span style="font-size:12px;font-weight:600;color:var(--text-sub);text-align:right;max-width:160px;">{lieu}</span></div>
<div class="profile-info-row">{ICON_USER}<span style="font-size:12px;color:var(--text-light);flex:1;">Pôle</span><span style="font-size:12px;font-weight:600;color:var(--text-sub);text-align:right;max-width:160px;">{pole}</span></div>
<div class="profile-info-row">{ICON_CALENDAR}<span style="font-size:12px;color:var(--text-light);flex:1;">Ancienneté</span><span style="font-size:12px;font-weight:600;color:var(--text-sub);text-align:right;max-width:160px;">{anc_str}</span></div>
<div class="profile-info-row" style="border-bottom:none;">{ICON_CLOCK}<span style="font-size:12px;color:var(--text-light);flex:1;">Contrat</span><span style="font-size:12px;font-weight:600;color:var(--text-sub);text-align:right;max-width:160px;">{contrat}</span></div>
</div></div></div>
""",
            unsafe_allow_html=True,
        )

    with prof_right:
        cause_text = emp.get("Cause Risque", "Non spécifié")
        if cause_text and cause_text != "Non spécifié" and str(cause_text).strip():
            # Extract clean cause categories
            CAUSE_KW = [
                ("absentéisme", "Absentéisme élevé"),
                ("notation", "Écarts de notation"),
                ("congés", "Congés épuisés"),
                ("retard", "Retards fréquents"),
                ("performance", "Stagnation performance"),
                ("assiduité", "Assiduité en baisse"),
                ("désengagement", "Désengagement"),
                ("épuisement", "Épuisement"),
                ("climat", "Climat dégradé"),
            ]
            text_low = str(cause_text).lower()
            causes_list = []
            for kw, label in CAUSE_KW:
                if kw in text_low and label not in causes_list:
                    causes_list.append(label)
            if not causes_list:
                causes_list = [c.strip() for c in str(cause_text).split(",") if c.strip()]
        else:
            causes_list = []

        st.markdown(
            f"""
<div style="background:var(--bg-card);border-radius:14px;border:1px solid var(--border);box-shadow:var(--shadow-card);overflow:hidden;padding:22px;">
<p style="margin:0 0 14px;font-size:14px;font-weight:700;color:var(--text-main);">Analyse IA — Facteurs de risque</p>
""",
            unsafe_allow_html=True,
        )

        if causes_list:
            causes_html = f'<div style="background:#FEF2F2;border-radius:10px;padding:14px;border:1px solid #FECACA;">'
            for i, c in enumerate(causes_list):
                mb = "8px" if i < len(causes_list) - 1 else "0"
                causes_html += f'<div style="display:flex;align-items:flex-start;gap:9px;margin-bottom:{mb};"><div style="width:6px;height:6px;border-radius:50%;background:{color};margin-top:6px;flex-shrink:0;"></div><span style="font-size:12px;color:#374151;line-height:1.5;">{c}</span></div>'
            causes_html += "</div>"
        else:
            causes_html = f'<div style="background:#F0FDF4;border-radius:10px;padding:14px;border:1px solid #BBF7D0;display:flex;align-items:center;gap:10px;">{ICON_CHECK}<span style="font-size:13px;color:#166534;font-weight:500;">Aucun facteur de risque significatif détecté.</span></div>'

        st.markdown(
            f"""{causes_html}
<div style="margin-top:18px;">
<p style="margin:0 0 10px;font-size:13px;font-weight:700;color:var(--text-main);">Détails complémentaires</p>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;">
<div style="background:var(--bg-badge-area);padding:10px;border-radius:8px;"><p style="margin:0;font-size:10px;color:var(--text-light);text-transform:uppercase;">Sexe</p><p style="margin:2px 0 0;font-size:13px;font-weight:600;color:var(--text-main);">{emp.get('sexe','—') or '—'}</p></div>
<div style="background:var(--bg-badge-area);padding:10px;border-radius:8px;"><p style="margin:0;font-size:10px;color:var(--text-light);text-transform:uppercase;">Situation familiale</p><p style="margin:2px 0 0;font-size:13px;font-weight:600;color:var(--text-main);">{emp.get('situation_familiale','—') or '—'}</p></div>
<div style="background:var(--bg-badge-area);padding:10px;border-radius:8px;"><p style="margin:0;font-size:10px;color:var(--text-light);text-transform:uppercase;">Nb enfants</p><p style="margin:2px 0 0;font-size:13px;font-weight:600;color:var(--text-main);">{int(emp.get('nb_enfants',0) or 0)}</p></div>
<div style="background:var(--bg-badge-area);padding:10px;border-radius:8px;"><p style="margin:0;font-size:10px;color:var(--text-light);text-transform:uppercase;">Qualification</p><p style="margin:2px 0 0;font-size:13px;font-weight:600;color:var(--text-main);">{emp.get('qualification','—') or '—'}</p></div>
</div></div></div>
""",
            unsafe_allow_html=True,
        )

        # ── Send Message Section ──────────────────────────────────────────────
        emp_id = emp.get("ID", "")
        emp_name = emp.get("Nom", "")
        default_email = f"{emp_id.lower()}@bankofafrica.ma" if emp_id else "employe@bankofafrica.ma"

        st.markdown(
            f"""
<div style="background:var(--bg-card);border-radius:14px;border:1px solid var(--border);box-shadow:var(--shadow-card);padding:20px;margin-top:16px;">
<div style="display:flex;align-items:center;gap:10px;margin-bottom:14px;">
    <div style="width:36px;height:36px;border-radius:10px;background:#EFF6FF;display:flex;align-items:center;justify-content:center;">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#003087" stroke-width="2"><rect width="20" height="16" x="2" y="4" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/></svg>
    </div>
    <div>
        <p style="margin:0;font-size:14px;font-weight:700;color:var(--text-main);">Envoyer un message</p>
        <p style="margin:0;font-size:11px;color:var(--text-light);">Contacter {emp_name} par email</p>
    </div>
</div>
""",
            unsafe_allow_html=True,
        )

        email_to = st.text_input("Destinataire", value=default_email, key="email_to_emp")
        email_subject = st.text_input(
            "Objet", value=f"[RPS BOA] Suivi bien-être - {emp_name} ({emp_id})", key="email_subject_emp"
        )
        email_body = st.text_area(
            "Message",
            value=f"""Bonjour {emp_name},

Dans le cadre de notre programme de suivi du bien-être au travail, nous souhaiterions vous proposer un entretien confidentiel avec notre équipe RH.

Cette démarche s'inscrit dans la politique de prévention des risques psychosociaux de Bank of Africa et vise à assurer votre épanouissement professionnel.

N'hésitez pas à nous contacter pour convenir d'un créneau qui vous convient.

Cordialement,
L'équipe des Ressources Humaines
Bank of Africa — BMCE Group""",
            height=180,
            key="email_body_emp",
        )

        if st.button("📤 Envoyer le message", key="send_email_emp", use_container_width=True, type="primary"):
            try:
                import os
                import smtplib
                from email.mime.text import MIMEText

                smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
                smtp_port = int(os.getenv("SMTP_PORT", "587"))
                smtp_user = os.getenv("SMTP_USER", "")
                smtp_pass = os.getenv("SMTP_PASSWORD", "")
                smtp_from = os.getenv("SMTP_FROM", smtp_user)
                if not smtp_user or not smtp_pass:
                    st.warning("⚠️ Configuration SMTP manquante.")
                else:
                    msg = MIMEText(email_body, "plain", "utf-8")
                    msg["Subject"] = email_subject
                    msg["From"] = smtp_from
                    msg["To"] = email_to
                    server = smtplib.SMTP(smtp_host, smtp_port, timeout=10)
                    server.starttls()
                    server.login(smtp_user, smtp_pass)
                    server.sendmail(smtp_from, [email_to], msg.as_string())
                    server.quit()
                    st.success(f"✅ Message envoyé à {email_to}")
            except Exception as e:
                st.error(f"❌ Erreur d'envoi : {e}")

        st.markdown("</div>", unsafe_allow_html=True)

else:
    # ══ TABLE VIEW ═══════════════════════════════════════════════════════════
    st.markdown(
        """
<div style="display:grid;grid-template-columns:0.8fr 2fr 0.6fr 1.2fr 0.7fr 0.5fr;gap:0;padding:11px 14px;background:var(--bg-table-header);border-bottom:1px solid var(--border);border-radius:14px 14px 0 0;">
<span style="font-size:11px;font-weight:700;color:var(--text-light);text-transform:uppercase;letter-spacing:0.06em;">Matricule</span>
<span style="font-size:11px;font-weight:700;color:var(--text-light);text-transform:uppercase;letter-spacing:0.06em;">Employé</span>
<span style="font-size:11px;font-weight:700;color:var(--text-light);text-transform:uppercase;letter-spacing:0.06em;">Lieu</span>
<span style="font-size:11px;font-weight:700;color:var(--text-light);text-transform:uppercase;letter-spacing:0.06em;">Score</span>
<span style="font-size:11px;font-weight:700;color:var(--text-light);text-transform:uppercase;letter-spacing:0.06em;">Risque</span>
<span style="font-size:11px;font-weight:700;color:var(--text-light);text-transform:uppercase;letter-spacing:0.06em;">Action</span>
</div>
""",
        unsafe_allow_html=True,
    )

    for idx, (_, row) in enumerate(fdf.head(50).iterrows()):
        niv = norm_risk(row["Niveau Risque"])
        color = RISK_COLORS.get(niv, "#94A3B8")
        bg_badge = RISK_BG.get(niv, "#F1F5F9")
        bd_badge = RISK_BORDER.get(niv, "#E2E8F0")
        score = min(row["Score"], 100)
        nom_parts = str(row.get("Nom", "?")).split()
        initials = "".join(w[0].upper() for w in nom_parts[:2])
        poste = str(row.get("Poste", "—")).replace("<", "&lt;")
        lieu = row.get("Lieu", "Siège")
        if pd.isna(lieu) or str(lieu).strip() in ("", "N/A"):
            lieu = "Siège"
        lieu_bg = "#EFF6FF" if lieu == "Siège" else "#FFFBEB"
        lieu_tx = BOA_BLUE if lieu == "Siège" else "#92400E"
        row_bg = "var(--bg-card)" if idx % 2 == 0 else "var(--bg-table-alt)"
        nom_safe = str(row["Nom"]).replace("<", "&lt;")

        col_html, col_btn = st.columns([10, 2], gap="small")
        with col_html:
            st.markdown(
                f"""
<div style="display:grid;grid-template-columns:0.8fr 2fr 0.6fr 1.2fr 0.7fr;gap:0;padding:11px 14px;background:{row_bg};border-bottom:1px solid var(--border);align-items:center;">
<span style="font-family:monospace;font-size:12px;font-weight:700;color:{BOA_BLUE};">{row['ID']}</span>
<div style="display:flex;align-items:center;gap:9px;">
<div style="width:32px;height:32px;border-radius:50%;background:#EFF6FF;display:flex;align-items:center;justify-content:center;font-size:11px;font-weight:800;color:{BOA_BLUE};flex-shrink:0;">{initials}</div>
<div><p style="margin:0;font-size:13px;font-weight:600;color:var(--text-main);">{nom_safe}</p><p style="margin:0;font-size:11px;color:var(--text-light);">{poste}</p></div></div>
<div><span style="background:{lieu_bg};color:{lieu_tx};padding:2px 8px;border-radius:8px;font-size:11px;font-weight:700;">{lieu}</span></div>
<div class="score-bar-container"><div class="score-bar-bg"><div class="score-bar-fill" style="width:{score}%;background:{color};"></div></div><span class="score-bar-text" style="color:{color};">{score:.0f}</span></div>
<div><span class="badge" style="background:{bg_badge};color:{color};border:1px solid {bd_badge};">{niv}</span></div>
</div>
""",
                unsafe_allow_html=True,
            )
        with col_btn:
            if st.button("👁️ Détails", key=f"btn_{row['ID']}_{idx}", use_container_width=True):
                d = row.to_dict()
                for k, v in d.items():
                    if isinstance(v, float) and np.isnan(v):
                        d[k] = None
                st.session_state.selected_emp = d
                st.rerun()
