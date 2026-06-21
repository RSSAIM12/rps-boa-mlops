import json
import os

import pandas as pd
import streamlit as st
from db_connector import fetch_alerts_data

# ── Rendu des causes (JSON → HTML structuré) ──────────────────────────────────
_IMPACT_COLORS = {
    "Critique": "#DC2626",
    "Élevé": "#EA580C",
    "Modéré": "#CA8A04",
    "Faible": "#16A34A",
}
_IMPACT_BG = {
    "Critique": "#FEF2F2",
    "Élevé": "#FFF7ED",
    "Modéré": "#FEFCE8",
    "Faible": "#F0FDF4",
}


def causes_to_text(cause_str: str) -> str:
    """Convertit le JSON brut en texte lisible (pour email, copier-coller, etc.)."""
    if not cause_str or cause_str in ("Non spécifié", "None", "nan"):
        return "Aucune cause détaillée disponible."
    try:
        causes = cause_str if isinstance(cause_str, list) else json.loads(cause_str)
    except (ValueError, TypeError):
        return str(cause_str)
    if not isinstance(causes, list) or not causes:
        return "Aucune cause détaillée."
    lines = []
    for i, c in enumerate(causes, start=1):
        lines.append(f"  {i}. [{c.get('impact','—')}] {c.get('categorie','')} — {c.get('label','')}")
        if c.get("detail"):
            lines.append(f"     → {c['detail']}")
    return "\n".join(lines)


def render_causes_html(cause_str: str) -> str:
    """Convertit le JSON brut des causes en cards HTML lisibles."""
    if not cause_str or cause_str in ("Non spécifié", "None", "nan"):
        return '<p style="margin: 4px 0 0; font-size: 12px; color: var(--text-muted);">Aucune cause détaillée disponible.</p>'

    # Le champ peut déjà être une liste (selon ce que renvoie la DB)
    try:
        if isinstance(cause_str, list):
            causes = cause_str
        else:
            causes = json.loads(cause_str)
    except (ValueError, TypeError):
        # Fallback : ancienne cause en texte brut
        safe = str(cause_str).replace("<", "&lt;").replace(">", "&gt;")
        return f'<p style="margin: 4px 0 0; font-size: 12px; color: var(--text-muted);">{safe}</p>'

    if not isinstance(causes, list) or not causes:
        return '<p style="margin: 4px 0 0; font-size: 12px; color: var(--text-muted);">Aucune cause détaillée.</p>'

    items_html = []
    for c in causes:
        cat = str(c.get("categorie", "")).replace("<", "&lt;").replace(">", "&gt;")
        lab = str(c.get("label", "")).replace("<", "&lt;").replace(">", "&gt;")
        det = str(c.get("detail", "")).replace("<", "&lt;").replace(">", "&gt;")
        impact = c.get("impact", "Modéré")
        icone = c.get("icone", "•")
        ic_color = _IMPACT_COLORS.get(impact, "#64748B")
        ic_bg = _IMPACT_BG.get(impact, "#F1F5F9")

        items_html.append(
            f"""
<div style="display: flex; gap: 10px; padding: 8px 10px; background: {ic_bg};
            border-left: 3px solid {ic_color}; border-radius: 4px; margin-top: 6px;">
  <div style="font-size: 16px; line-height: 1;">{icone}</div>
  <div style="flex: 1; min-width: 0;">
    <div style="display: flex; justify-content: space-between; align-items: baseline; gap: 8px;">
      <span style="font-size: 12px; font-weight: 700; color: {ic_color};">{cat}</span>
      <span style="font-size: 10px; font-weight: 700; color: {ic_color}; text-transform: uppercase;
                   letter-spacing: 0.05em; white-space: nowrap;">{impact}</span>
    </div>
    <p style="margin: 2px 0 0; font-size: 12px; font-weight: 600; color: var(--text-main);">{lab}</p>
    <p style="margin: 2px 0 0; font-size: 11px; color: var(--text-sub); line-height: 1.4;">{det}</p>
  </div>
</div>"""
        )

    return f"""
<div style="margin-top: 8px;">
  <p style="margin: 0; font-size: 11px; font-weight: 700; text-transform: uppercase;
            letter-spacing: 0.06em; color: var(--text-muted);">📋 Facteurs détectés ({len(causes)})</p>
  {''.join(items_html)}
</div>"""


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
# ── Track actions ──────────────────────────────────────────────────────────────
_dismiss_key = None
_view_emp_matricule = None

# ── Render each alert card ─────────────────────────────────────────────────────
for row_idx, (_, row) in enumerate(visible_df.iterrows()):
    risk_type = get_risk_type(row)
    color = RISK_COLORS.get(risk_type, BOA_BLUE)
    bg = RISK_BG.get(risk_type, "#F1F5F9")
    bd = RISK_BORDER.get(risk_type, "#E2E8F0")

    nom = str(row.get("Nom", "—")).replace("<", "&lt;").replace(">", "&gt;")
    matricule = str(row.get("Matricule", row.get("Alert ID", "—")))
    score = row.get("Score", 0)
    date = str(row.get("Date", "—"))

    is_new = risk_type == "Critique" and not st.session_state.all_read
    opacity = "1" if is_new else "0.85"

    nouveau_badge = (
        f'<span style="background: {BOA_BLUE}; color: white; font-size: 10px; padding: 2px 8px; border-radius: 8px; font-weight: 700; letter-spacing: 0.04em;">NOUVEAU</span>'
        if is_new
        else ""
    )

    card_col, actions_col = st.columns([6, 1])

    with card_col:
        st.markdown(
            f"""
<div class="alert-card" style="border-left: 5px solid {color}; opacity: {opacity}; align-items: center; gap: 16px;">
<div style="flex: 1; min-width: 0;">
<div style="display: flex; align-items: center; gap: 8px; margin-bottom: 7px; flex-wrap: wrap;">
<span class="badge" style="background: {bg}; color: {color}; border: 1px solid {bd};">{risk_type}</span>
{nouveau_badge}
<span style="font-family: monospace; font-size: 11px; background: #F1F5F9; color: #64748B; padding: 2px 8px; border-radius: 6px; font-weight: 600;">{matricule}</span>
</div>
<p style="margin: 0; font-size: 15px; font-weight: 700; color: var(--text-main);">{nom}</p>
<p style="margin: 4px 0 0; font-size: 11px; color: var(--text-light); display: flex; align-items: center; gap: 6px;">
{ICON_CLOCK} {date}
</p>
</div>
<div style="flex-shrink: 0; text-align: center; min-width: 64px; padding: 6px 10px; background: {bg}; border-radius: 12px;">
<div style="font-size: 24px; font-weight: 800; color: {color}; line-height: 1;">{score:.0f}</div>
<div style="font-size: 9px; color: {color}; font-weight: 700; letter-spacing: 0.08em; opacity: 0.7;">/ 100</div>
</div>
</div>
""",
            unsafe_allow_html=True,
        )

    with actions_col:
        alert_key = str(row.get("Matricule", row.get("Alert ID", row_idx)))
        btn_col1, btn_col2 = st.columns(2)
        with btn_col1:
            if st.button("👁️", key=f"view_alert_{row_idx}", help="Voir le profil employé"):
                _view_emp_matricule = matricule
        with btn_col2:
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
