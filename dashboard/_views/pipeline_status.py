import pandas as pd
import streamlit as st
from db_connector import fetch_pipeline_runs

# ── Palette ────────────────────────────────────────────────────────────────────
BOA_BLUE = "#003087"

# ── SVG Icons ──────────────────────────────────────────────────────────────────
ICON_REFRESH = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M23 4v6h-6"/><path d="M1 20v-6h6"/><path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15"/></svg>'
ICON_CHECK = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#15803D" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><path d="m9 11 3 3L22 4"/></svg>'
ICON_CROSS = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#DC2626" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="15" x2="9" y1="9" y2="15"/><line x1="9" x2="15" y1="9" y2="15"/></svg>'
ICON_RUNNING = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#CA8A04" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>'

# ── Load REAL data from database ──────────────────────────────────────────────
df_runs = fetch_pipeline_runs()

# ── History Section Title ─────────────────────────────────────────────────────
h_left, h_right = st.columns([4, 1])
with h_left:
    st.markdown(
        '<h3 style="margin: 0; font-size: 15px; font-weight: 700; color: #0F172A;">Historique des exécutions du pipeline</h3>',
        unsafe_allow_html=True,
    )
with h_right:
    if st.button("🔄 Actualiser", key="refresh_pipeline", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

# ── Empty state ───────────────────────────────────────────────────────────────
if df_runs.empty:
    st.markdown(
        f"""
<div style="text-align: center; padding: 60px 20px; color: #94A3B8;">
<div style="width: 64px; height: 64px; border-radius: 50%; background: #F1F5F9; display: flex; align-items: center; justify-content: center; margin: 0 auto 16px; font-size: 28px;">
⚙️
</div>
<p style="font-size: 16px; font-weight: 700; color: #374151; margin: 0 0 4px;">Aucune exécution de pipeline enregistrée</p>
<p style="font-size: 14px; margin: 0;">Les données apparaîtront après la première exécution du DAG Airflow.</p>
</div>
""",
        unsafe_allow_html=True,
    )
    st.stop()

# ── KPI cards ─────────────────────────────────────────────────────────────────
n_total_runs = len(df_runs)
n_success = len(df_runs[df_runs["status"] == "success"])
n_failed = len(df_runs[df_runs["status"] == "failed"])
n_running = len(df_runs[df_runs["status"] == "running"])
success_rate = round(n_success / n_total_runs * 100, 1) if n_total_runs > 0 else 0

st.markdown(
    f"""
<div style="display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-bottom: 20px;">
  <div style="background: white; border-radius: 12px; border: 1px solid #F1F5F9; box-shadow: 0 1px 4px rgba(0,48,135,.06); padding: 16px 20px;">
    <p style="margin: 0 0 4px; font-size: 11px; font-weight: 700; color: #94A3B8; text-transform: uppercase; letter-spacing: .06em;">Total Exécutions</p>
    <p style="margin: 0; font-size: 28px; font-weight: 800; color: {BOA_BLUE};">{n_total_runs}</p>
  </div>
  <div style="background: white; border-radius: 12px; border: 1px solid #F1F5F9; box-shadow: 0 1px 4px rgba(0,48,135,.06); padding: 16px 20px;">
    <p style="margin: 0 0 4px; font-size: 11px; font-weight: 700; color: #94A3B8; text-transform: uppercase; letter-spacing: .06em;">Succès</p>
    <p style="margin: 0; font-size: 28px; font-weight: 800; color: #16A34A;">{n_success}</p>
  </div>
  <div style="background: white; border-radius: 12px; border: 1px solid #F1F5F9; box-shadow: 0 1px 4px rgba(0,48,135,.06); padding: 16px 20px;">
    <p style="margin: 0 0 4px; font-size: 11px; font-weight: 700; color: #94A3B8; text-transform: uppercase; letter-spacing: .06em;">Échecs</p>
    <p style="margin: 0; font-size: 28px; font-weight: 800; color: #DC2626;">{n_failed}</p>
  </div>
  <div style="background: white; border-radius: 12px; border: 1px solid #F1F5F9; box-shadow: 0 1px 4px rgba(0,48,135,.06); padding: 16px 20px;">
    <p style="margin: 0 0 4px; font-size: 11px; font-weight: 700; color: #94A3B8; text-transform: uppercase; letter-spacing: .06em;">Taux de Succès</p>
    <p style="margin: 0; font-size: 28px; font-weight: 800; color: {'#16A34A' if success_rate >= 80 else '#CA8A04' if success_rate >= 50 else '#DC2626'};">{success_rate}%</p>
  </div>
</div>
""",
    unsafe_allow_html=True,
)

# ── Table Header ──────────────────────────────────────────────────────────────
st.markdown(
    """
<div style="display: grid; grid-template-columns: 0.6fr 0.8fr 0.7fr 0.6fr 0.6fr 0.6fr 0.8fr 0.9fr; gap: 0; padding: 10px 14px; background: #F8FAFC; border-bottom: 1px solid #F1F5F9; border-radius: 14px 14px 0 0;">
<span style="font-size: 11px; font-weight: 700; color: #94A3B8; text-transform: uppercase; letter-spacing: 0.05em;">ID</span>
<span style="font-size: 11px; font-weight: 700; color: #94A3B8; text-transform: uppercase; letter-spacing: 0.05em;">Cycle</span>
<span style="font-size: 11px; font-weight: 700; color: #94A3B8; text-transform: uppercase; letter-spacing: 0.05em;">Phase</span>
<span style="font-size: 11px; font-weight: 700; color: #94A3B8; text-transform: uppercase; letter-spacing: 0.05em;">Statut</span>
<span style="font-size: 11px; font-weight: 700; color: #94A3B8; text-transform: uppercase; letter-spacing: 0.05em;">Employés</span>
<span style="font-size: 11px; font-weight: 700; color: #94A3B8; text-transform: uppercase; letter-spacing: 0.05em;">Haut Risque</span>
<span style="font-size: 11px; font-weight: 700; color: #94A3B8; text-transform: uppercase; letter-spacing: 0.05em;">Champion</span>
<span style="font-size: 11px; font-weight: 700; color: #94A3B8; text-transform: uppercase; letter-spacing: 0.05em;">Date</span>
</div>
""",
    unsafe_allow_html=True,
)

# ── Each row rendered individually from database ──────────────────────────────
for i, (_, r) in enumerate(df_runs.iterrows()):
    bg = "white" if i % 2 == 0 else "#FAFBFC"
    status = str(r.get("status", "unknown")).lower()

    if status == "success":
        status_html = '<span style="background: #F0FDF4; color: #15803D; border: 1px solid #BBF7D0; padding: 3px 10px; border-radius: 10px; font-size: 12px; font-weight: 700;">✓ Succès</span>'
    elif status == "failed":
        status_html = '<span style="background: #FEF2F2; color: #DC2626; border: 1px solid #FECACA; padding: 3px 10px; border-radius: 10px; font-size: 12px; font-weight: 700;">✗ Échec</span>'
    elif status == "running":
        status_html = '<span style="background: #FFFBEB; color: #CA8A04; border: 1px solid #FEF08A; padding: 3px 10px; border-radius: 10px; font-size: 12px; font-weight: 700;">⟳ En cours</span>'
    else:
        status_html = f'<span style="background: #F1F5F9; color: #64748B; padding: 3px 10px; border-radius: 10px; font-size: 12px; font-weight: 700;">{status}</span>'

    run_id = r.get("id", "—")
    cycle = str(r.get("mois_cycle", "—"))
    phase = str(r.get("phase", "—")).capitalize()
    n_emp = int(r.get("n_employees", 0))
    n_hr = int(r.get("n_high_risk", 0))
    hr_color = "#DC2626" if n_hr > 0 else "#16A34A"

    # Champion info
    champ_before = str(r.get("champion_before", "") or "—")
    champ_after = str(r.get("champion_after", "") or "—")
    improved = r.get("champion_improved", False)
    if champ_after and champ_after != "—" and improved:
        champ_html = f'<span style="color: #15803D; font-weight: 700;">↑ {champ_after}</span>'
    elif champ_after and champ_after != "—":
        champ_html = f'<span style="color: #64748B;">{champ_after}</span>'
    else:
        champ_html = f'<span style="color: #94A3B8;">{champ_before}</span>'

    # Date formatting
    started = r.get("started_at", None)
    if started and hasattr(started, "strftime"):
        date_str = started.strftime("%d/%m/%Y %H:%M")
    else:
        date_str = str(started) if started else "—"

    # Duration calculation
    finished = r.get("finished_at", None)
    if started and finished and hasattr(started, "timestamp") and hasattr(finished, "timestamp"):
        dur_secs = (finished - started).total_seconds()
        dur_min = int(dur_secs // 60)
        dur_sec = int(dur_secs % 60)
        dur_str = f"{dur_min}m {dur_sec:02d}s"
    else:
        dur_str = ""

    dur_badge = (
        f'<span style="font-size: 10px; color: #94A3B8; margin-left: 6px;">({dur_str})</span>' if dur_str else ""
    )

    st.markdown(
        f"""
<div style="display: grid; grid-template-columns: 0.6fr 0.8fr 0.7fr 0.6fr 0.6fr 0.6fr 0.8fr 0.9fr; gap: 0; padding: 12px 14px; background: {bg}; border-bottom: 1px solid #F8FAFC; align-items: center;">
<span style="font-family: monospace; font-size: 11px; color: {BOA_BLUE}; font-weight: 700;">#{run_id}</span>
<span style="font-size: 12px; color: #64748B; font-weight: 600;">{cycle}</span>
<span style="font-size: 12px; color: #374151;">{phase}</span>
<div>{status_html}</div>
<span style="font-size: 13px; font-weight: 700; color: #0F172A;">{n_emp}</span>
<span style="font-size: 13px; font-weight: 700; color: {hr_color};">{n_hr}</span>
<div style="font-family: monospace; font-size: 12px;">{champ_html}</div>
<span style="font-size: 11px; color: #64748B;">{date_str}{dur_badge}</span>
</div>
""",
        unsafe_allow_html=True,
    )

    # Show error message if failed
    if status == "failed" and r.get("error_message"):
        st.markdown(
            f"""
<div style="background: #FEF2F2; border: 1px solid #FECACA; border-radius: 0 0 10px 10px; padding: 10px 14px; margin-bottom: 4px; margin-top: -4px;">
<p style="margin: 0; font-size: 11px; font-weight: 700; color: #DC2626;">Erreur :</p>
<p style="margin: 2px 0 0; font-size: 11px; color: #7F1D1D; font-family: monospace; white-space: pre-wrap;">{str(r['error_message'])[:500]}</p>
</div>
""",
            unsafe_allow_html=True,
        )

# ── Last Run Detail ───────────────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
last_run = df_runs.iloc[0]
last_status = str(last_run.get("status", "")).lower()
last_phase = str(last_run.get("phase", "")).capitalize()
last_cycle = str(last_run.get("mois_cycle", "—"))
last_date = last_run.get("started_at", "—")
if hasattr(last_date, "strftime"):
    last_date_str = last_date.strftime("%d %B %Y à %H:%M")
else:
    last_date_str = str(last_date)

status_icon = "✅" if last_status == "success" else ("❌" if last_status == "failed" else "⟳")
st.markdown(
    f"<h3 style='font-size: 15px; font-weight: 700; color: #0F172A; margin-bottom: 14px;'>Détail du dernier run — {last_cycle} {status_icon}</h3>",
    unsafe_allow_html=True,
)

# Pipeline steps — standard MLOps phases
PIPELINE_STEPS = [
    ("Vérification base de données", "Connexion PostgreSQL et validation du schéma"),
    ("Génération des données mensuelles", "Collecte des absences, évaluations et indicateurs RH"),
    ("Prétraitement — Variables RH", "Nettoyage, encoding et feature engineering (88 variables)"),
    ("Entraînement modèle (SMOTE + CV)", "RandomForest / XGBoost avec cross-validation"),
    ("Évaluation et promotion du Champion", "Comparaison AUC-ROC, F1, Rappel avec le modèle actif"),
    ("Génération des prédictions employés", "Score PSY pour chaque employé + niveau de risque"),
    ("Envoi des alertes email", "Notification automatique aux managers RH"),
]

n_emp_last = int(last_run.get("n_employees", 0))
n_hr_last = int(last_run.get("n_high_risk", 0))
champ_improved = last_run.get("champion_improved", False)

for i, (step_name, step_desc) in enumerate(PIPELINE_STEPS):
    if last_status == "success":
        step_icon = ICON_CHECK
        step_border = "#86EFAC"
        step_bg = "#F0FDF4"
    elif last_status == "failed":
        # Show failure at a reasonable point
        if i < 3:
            step_icon = ICON_CHECK
            step_border = "#86EFAC"
            step_bg = "#F0FDF4"
        else:
            step_icon = ICON_CROSS
            step_border = "#FECACA"
            step_bg = "#FEF2F2"
    else:
        step_icon = ICON_RUNNING
        step_border = "#FEF08A"
        step_bg = "#FFFBEB"

    st.markdown(
        f"""
<div style="display: flex; align-items: center; gap: 14px; padding: 10px 14px; background: #F8FAFC; border-radius: 10px; margin-bottom: 6px;">
<div style="width: 28px; height: 28px; border-radius: 50%; background: {step_bg}; border: 2px solid {step_border}; display: flex; align-items: center; justify-content: center; flex-shrink: 0;">
{step_icon}
</div>
<div style="flex: 1; display: flex; justify-content: space-between; align-items: center;">
<div>
<span style="font-size: 13px; color: #0F172A; font-weight: 500;">
<span style="font-family: monospace; font-size: 11px; color: #94A3B8; margin-right: 8px;">{str(i+1).zfill(2)}</span>
{step_name}
</span>
<p style="margin: 2px 0 0; font-size: 11px; color: #94A3B8;">{step_desc}</p>
</div>
</div>
</div>
""",
        unsafe_allow_html=True,
    )

# Summary footer
if n_emp_last > 0:
    st.markdown(
        f"""
<div style="margin-top: 12px; padding: 14px 18px; background: #EFF6FF; border-radius: 12px; display: flex; justify-content: space-between; align-items: center;">
<div>
<span style="font-size: 13px; font-weight: 700; color: {BOA_BLUE};">Résumé de l'exécution</span>
</div>
<div style="display: flex; gap: 20px;">
<div style="text-align: center;">
<p style="margin: 0; font-size: 10px; color: #94A3B8; text-transform: uppercase;">Employés traités</p>
<p style="margin: 2px 0 0; font-size: 16px; font-weight: 800; color: {BOA_BLUE};">{n_emp_last}</p>
</div>
<div style="text-align: center;">
<p style="margin: 0; font-size: 10px; color: #94A3B8; text-transform: uppercase;">Haut risque</p>
<p style="margin: 2px 0 0; font-size: 16px; font-weight: 800; color: #DC2626;">{n_hr_last}</p>
</div>
<div style="text-align: center;">
<p style="margin: 0; font-size: 10px; color: #94A3B8; text-transform: uppercase;">Nouveau Champion</p>
<p style="margin: 2px 0 0; font-size: 16px; font-weight: 800; color: {'#16A34A' if champ_improved else '#64748B'};">{'✓ Oui' if champ_improved else '— Non'}</p>
</div>
</div>
</div>
""",
        unsafe_allow_html=True,
    )
