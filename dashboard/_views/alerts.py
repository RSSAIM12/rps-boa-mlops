import os

import pandas as pd
import streamlit as st
from db_connector import fetch_alerts_data

# ── Palette ────────────────────────────────────────────────────────────────────
RISK_COLORS = {"Critique": "#DC2626", "Élevé": "#EA580C", "Modéré": "#CA8A04", "Normal": "#16A34A"}
RISK_BG = {"Critique": "#FEF2F2", "Élevé": "#FFF7ED", "Modéré": "#FEFCE8", "Normal": "#F0FDF4"}
RISK_BORDER = {"Critique": "#FECACA", "Élevé": "#FED7AA", "Modéré": "#FEF08A", "Normal": "#BBF7D0"}
BOA_BLUE = "#003087"

ICON_CLOCK = '<svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>'
ICON_CHECK = '<svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="#16A34A" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><path d="m9 11 3 3L22 4"/></svg>'

# ── Session state ──────────────────────────────────────────────────────────────
if "dismissed_alerts" not in st.session_state:
    st.session_state.dismissed_alerts = set()
if "all_read" not in st.session_state:
    st.session_state.all_read = False

# ── Data ───────────────────────────────────────────────────────────────────────
df = fetch_alerts_data()


def get_risk_type(row):
    if "Niveau" in row and pd.notna(row.get("Niveau")):
        return row["Niveau"]
    score = row.get("Score", 0)
    if score >= 85:
        return "Critique"
    if score >= 70:
        return "Élevé"
    if score >= 50:
        return "Modéré"
    return "Normal"


# ── Empty State ────────────────────────────────────────────────────────────────
if df.empty:
    st.markdown(
        f"""
<div style="text-align: center; padding: 60px 20px; color: #94A3B8;">
<div style="width: 64px; height: 64px; border-radius: 50%; background: #F0FDF4; display: flex; align-items: center; justify-content: center; margin: 0 auto 16px;">
{ICON_CHECK}
</div>
<p style="font-size: 16px; font-weight: 700; color: #374151; margin: 0 0 4px;">Aucune alerte active</p>
<p style="font-size: 14px; margin: 0;">Toutes les alertes ont été traitées.</p>
</div>
""",
        unsafe_allow_html=True,
    )
    st.stop()

visible_df = df[
    ~df.apply(lambda r: str(r.get("Matricule", r.get("Alert ID", ""))) in st.session_state.dismissed_alerts, axis=1)
]

if visible_df.empty:
    st.markdown(
        f"""
<div style="text-align: center; padding: 60px 20px; color: #94A3B8;">
<div style="width: 64px; height: 64px; border-radius: 50%; background: #F0FDF4; display: flex; align-items: center; justify-content: center; margin: 0 auto 16px;">
{ICON_CHECK}
</div>
<p style="font-size: 16px; font-weight: 700; color: #374151; margin: 0 0 4px;">Toutes les alertes traitées ✓</p>
<p style="font-size: 14px; margin: 0;">Aucune alerte restante dans ce cycle.</p>
</div>
""",
        unsafe_allow_html=True,
    )
    st.stop()

# ── Header Badges ──────────────────────────────────────────────────────────────
unread_count = len(visible_df[visible_df.apply(lambda r: get_risk_type(r) == "Critique", axis=1)])
unread_badge = (
    f'<span style="padding: 5px 14px; background: #FEF2F2; color: #DC2626; border-radius: 20px; font-size: 13px; font-weight: 700;">{unread_count} non lue(s)</span>'
    if unread_count > 0 and not st.session_state.all_read
    else ""
)

badge_left, badge_right = st.columns([3, 1])
with badge_left:
    st.markdown(
        f"""
<div style="display: flex; gap: 10px; align-items: center;">
{unread_badge}
<span style="padding: 5px 14px; background: #F1F5F9; color: #64748B; border-radius: 20px; font-size: 13px;">{len(visible_df)} alerte(s) au total</span>
</div>
""",
        unsafe_allow_html=True,
    )
with badge_right:
    if st.button("✓ Tout marquer comme lu", key="mark_all_read", use_container_width=True):
        st.session_state.all_read = True
        st.rerun()


# ── Email send dialog ─────────────────────────────────────────────────────────
@st.dialog("📧 Envoyer une Alerte par Email", width="large")
def send_alert_email_dialog(row_data):
    matricule = str(row_data.get("Matricule", "—"))
    nom = str(row_data.get("Nom", "—"))
    score = row_data.get("Score", 0)
    niveau = str(row_data.get("Niveau", get_risk_type(row_data)))
    cause = str(row_data.get("Cause", "Non spécifié"))

    st.markdown(
        f"""
    <div style="background:linear-gradient(135deg,#003087,#0050d0);border-radius:12px;padding:16px 18px;margin-bottom:16px;">
        <p style="margin:0;font-size:14px;font-weight:700;color:white;">Alerte Employé — {nom}</p>
        <p style="margin:4px 0 0;font-size:12px;color:rgba(255,255,255,0.7);">Matricule: {matricule} · Score: {score:.0f}/100 · Niveau: {niveau}</p>
    </div>
    """,
        unsafe_allow_html=True,
    )

    default_email = st.session_state.get("alert_recipients", os.getenv("ALERT_RECIPIENTS", "rh@bankofafrica.ma"))
    default_subject = f"[RPS BOA] ⚠️ Alerte {niveau} — {nom} (ID: {matricule})"
    default_body = f"""Bonjour,

Une alerte de risque psychosocial a été détectée par le système RPS de Bank of Africa.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📋 DÉTAILS DE L'ALERTE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

👤 Employé       : {nom}
🆔 Matricule     : {matricule}
📊 Score PSY     : {score:.0f}/100
⚠️ Niveau        : {niveau}
📝 Cause         : {cause}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Action recommandée : Planifier un entretien confidentiel avec l'employé dans les plus brefs délais.

Cordialement,
Système RPS — Bank of Africa
"""

    email_to = st.text_input("Destinataire(s)", value=default_email, key="alert_email_to")
    email_subject = st.text_input("Objet", value=default_subject, key="alert_email_subject")
    email_body = st.text_area("Message", value=default_body, height=280, key="alert_email_body")

    if st.button("📤 Envoyer l'alerte par email", key="send_alert_email_btn", use_container_width=True, type="primary"):
        try:
            import smtplib
            from email.mime.text import MIMEText

            smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
            smtp_port = int(os.getenv("SMTP_PORT", "587"))
            smtp_user = os.getenv("SMTP_USER", "")
            smtp_pass = os.getenv("SMTP_PASSWORD", "")
            smtp_from = os.getenv("SMTP_FROM", smtp_user)

            if not smtp_user or not smtp_pass:
                st.warning("⚠️ Configuration SMTP manquante. Vérifiez SMTP_USER et SMTP_PASSWORD dans .env.")
            else:
                msg = MIMEText(email_body, "plain", "utf-8")
                msg["Subject"] = email_subject
                msg["From"] = smtp_from
                msg["To"] = email_to

                recipients = [r.strip() for r in email_to.split(",") if r.strip()]
                server = smtplib.SMTP(smtp_host, smtp_port, timeout=10)
                server.starttls()
                server.login(smtp_user, smtp_pass)
                server.sendmail(smtp_from, recipients, msg.as_string())
                server.quit()
                st.success(f"✅ Alerte envoyée avec succès pour {nom} (ID: {matricule})")
        except Exception as e:
            st.error(f"❌ Erreur d'envoi : {e}")


# ── Track actions ──────────────────────────────────────────────────────────────
_dismiss_key = None
_view_emp_matricule = None
_send_email_row = None

# ── Render each alert card ─────────────────────────────────────────────────────
for row_idx, (_, row) in enumerate(visible_df.iterrows()):
    risk_type = get_risk_type(row)
    color = RISK_COLORS.get(risk_type, BOA_BLUE)
    bg = RISK_BG.get(risk_type, "#F1F5F9")
    bd = RISK_BORDER.get(risk_type, "#E2E8F0")

    nom = str(row.get("Nom", "—")).replace("<", "&lt;").replace(">", "&gt;")
    matricule = str(row.get("Matricule", row.get("Alert ID", "—")))
    score = row.get("Score", 0)
    cause = str(row.get("Cause", "Non spécifié")).replace("<", "&lt;").replace(">", "&gt;")
    date = str(row.get("Date", "—"))

    is_new = risk_type == "Critique" and not st.session_state.all_read
    opacity = "1" if is_new else "0.85"

    message = (
        f"Score RPS critique détecté : {score:.0f}/100"
        if risk_type == "Critique"
        else f"Risque {risk_type.lower()} détecté : {score:.0f}/100"
    )
    nouveau_badge = (
        f'<span style="background: {BOA_BLUE}; color: white; font-size: 10px; padding: 2px 8px; border-radius: 8px; font-weight: 700; letter-spacing: 0.04em;">NOUVEAU</span>'
        if is_new
        else ""
    )

    card_col, actions_col = st.columns([6, 1])

    with card_col:
        st.markdown(
            f"""
<div class="alert-card" style="border-left: 5px solid {color}; opacity: {opacity};">
<div style="flex: 1;">
<div style="display: flex; align-items: center; gap: 10px; margin-bottom: 8px;">
<span class="badge" style="background: {bg}; color: {color}; border: 1px solid {bd};">{risk_type}</span>
{nouveau_badge}
<span style="font-family: monospace; font-size: 11px; background: #F1F5F9; color: #64748B; padding: 2px 8px; border-radius: 6px; font-weight: 600;">ID: {matricule}</span>
</div>
<p style="margin: 0; font-size: 14px; font-weight: 700; color: var(--text-main);">{nom}</p>
<p style="margin: 3px 0; font-size: 13px; color: var(--text-sub);">{message}</p>
<p style="margin: 4px 0 0; font-size: 12px; color: var(--text-muted);"><strong>Cause :</strong> {cause}</p>
<p style="margin: 6px 0 0; font-size: 11px; color: var(--text-light); display: flex; align-items: center; gap: 6px;">
{ICON_CLOCK} {date}
</p>
</div>
</div>
""",
            unsafe_allow_html=True,
        )

    with actions_col:
        alert_key = str(row.get("Matricule", row.get("Alert ID", row_idx)))
        btn_col1, btn_col2, btn_col3 = st.columns(3)
        with btn_col1:
            if st.button("👁️", key=f"view_alert_{row_idx}", help="Voir le profil employé"):
                _view_emp_matricule = matricule
        with btn_col2:
            if st.button("📧", key=f"email_alert_{row_idx}", help="Envoyer alerte par email"):
                _send_email_row = row.to_dict()
        with btn_col3:
            if st.button("🗑️", key=f"dismiss_alert_{row_idx}", help="Supprimer l'alerte"):
                _dismiss_key = alert_key

# ── Process actions ────────────────────────────────────────────────────────────
if _dismiss_key is not None:
    st.session_state.dismissed_alerts.add(_dismiss_key)
    st.rerun()

if _view_emp_matricule is not None:
    st.session_state.current_page = "Employés à Risque"
    st.query_params["emp_id"] = _view_emp_matricule
    st.rerun()

if _send_email_row is not None:
    send_alert_email_dialog(_send_email_row)
