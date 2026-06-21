import numpy as np
import pandas as pd
import streamlit as st
from db_connector import fetch_model_champions

# ── Palette ────────────────────────────────────────────────────────────────────
BOA_BLUE = "#003087"
BOA_GOLD = "#C9A84C"

# ── SVG Icons ──────────────────────────────────────────────────────────────────
ICON_TRENDING = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m22 7-8.5 8.5-5-5L2 17"/><path d="M16 7h6v6"/></svg>'
ICON_CHECK = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#15803D" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><path d="m9 11 3 3L22 4"/></svg>'

METRIC_COLORS = ["#15803D", BOA_BLUE, "#CA8A04"]

# ── Load REAL data from database ──────────────────────────────────────────────
df_models = fetch_model_champions()

# ── Header Guide ──────────────────────────────────────────────────────────────
st.markdown(
    f"""
<div style="background: #FFFFFF; border: 1px solid #BFDBFE; border-radius: 14px; padding: 18px; margin-bottom: 20px;">
<div style="display: flex; gap: 14px;">
<div style="width: 44px; height: 44px; border-radius: 12px; background: {BOA_BLUE}; display: flex; align-items: center; justify-content: center; flex-shrink: 0;">
{ICON_TRENDING}
</div>
<div>
<p style="margin: 0 0 6px; font-size: 14px; font-weight: 700; color: #0F172A;">Guide de lecture — Pour les équipes RH</p>
<p style="margin: 0; font-size: 13px; color: #374151; line-height: 1.7;">
L'IA s'entraîne automatiquement chaque mois sur les données RH pour mieux prédire les risques psychosociaux.
Les indicateurs ci-dessous mesurent sa fiabilité. Plus le score est proche de <strong>100%</strong>, plus le modèle est précis.
Le modèle <strong>"Champion"</strong> est celui actuellement utilisé pour générer les prédictions mensuelles.
</p>
</div>
</div>
</div>
""",
    unsafe_allow_html=True,
)

# ── Handle empty data ─────────────────────────────────────────────────────────
if df_models.empty:
    st.info(
        "ℹ️ Aucun modèle enregistré dans la base de données. Attendez la première exécution du pipeline d'entraînement MLOps."
    )
    st.stop()

# ── Find champion model (statut = 'champion', otherwise latest) ───────────────
champion_rows = df_models[df_models["statut"] == "champion"]
if champion_rows.empty:
    # Fallback: use the most recent model
    champion_row = df_models.iloc[0]
else:
    champion_row = champion_rows.iloc[0]

champion_name = champion_row.get("model_name", "Modèle IA")
champion_auc = float(champion_row.get("auc_roc", 0))
champion_f1 = float(champion_row.get("f1_score", 0))
champion_recall = float(champion_row.get("recall", 0))
champion_date = champion_row.get("created_at", "—")
if hasattr(champion_date, "strftime"):
    champion_date_str = champion_date.strftime("%d/%m/%Y")
else:
    champion_date_str = str(champion_date)

# ── Champion Card ─────────────────────────────────────────────────────────────
metrics = [
    {
        "label": "AUC-ROC",
        "val": champion_auc,
        "desc": "Capacité à distinguer les employés à risque des autres",
        "note": f"{'Excellent' if champion_auc >= 0.9 else 'Bon' if champion_auc >= 0.8 else 'Moyen'} ({int(champion_auc*100)}%)",
        "color": "#15803D",
    },
    {
        "label": "F1-Score",
        "val": champion_f1,
        "desc": "Équilibre entre précision et détection des vrais risques",
        "note": f"{'Très bon' if champion_f1 >= 0.85 else 'Bon' if champion_f1 >= 0.75 else 'Moyen'} ({int(champion_f1*100)}%)",
        "color": BOA_BLUE,
    },
    {
        "label": "Rappel",
        "val": champion_recall,
        "desc": "Part des employés à risque réellement détectés par l'IA",
        "note": f"Détecte {int(champion_recall*10)}/10 risques",
        "color": "#CA8A04",
    },
]

st.markdown(
    f"""
<div style="background: white; border-radius: 14px; padding: 22px; border: 2px solid {BOA_GOLD}40; box-shadow: 0 4px 16px rgba(201,168,76,0.12); margin-bottom: 4px;">
<div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">
<div>
<span style="font-size: 11px; font-weight: 700; color: #94A3B8; text-transform: uppercase; letter-spacing: 0.07em;">Modèle actif en production</span>
<p style="margin: 4px 0 0; font-size: 20px; font-weight: 800; color: #0F172A;">{champion_name}</p>
</div>
<div style="display:flex;align-items:center;gap:10px;">
<span style="font-size: 12px; color: #64748B;">Déployé le {champion_date_str}</span>
<span style="background: {BOA_GOLD}; color: white; padding: 6px 16px; border-radius: 20px; font-size: 13px; font-weight: 800;">★ Champion</span>
</div>
</div>
</div>
""",
    unsafe_allow_html=True,
)

# Metric cards — each rendered separately
m_cols = st.columns(3, gap="small")
for idx, m in enumerate(metrics):
    with m_cols[idx]:
        val_pct = min(int(m["val"] * 100), 100)
        st.markdown(
            f"""
<div style="background: #F8FAFC; border-radius: 12px; padding: 16px; margin-bottom: 18px;">
<div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 10px;">
<span style="font-size: 12px; font-weight: 700; color: #64748B; text-transform: uppercase; letter-spacing: 0.05em;">{m['label']}</span>
<span style="font-size: 22px; font-weight: 800; color: {m['color']};">{val_pct}%</span>
</div>
<div style="height: 6px; background: #E2E8F0; border-radius: 3px; margin-bottom: 8px;">
<div style="width: {val_pct}%; height: 100%; background: {m['color']}; border-radius: 3px;"></div>
</div>
<p style="margin: 4px 0 0; font-size: 11px; color: #64748B;">{m['desc']}</p>
<span style="display: inline-block; margin-top: 6px; background: #F0FDF4; color: #15803D; font-size: 11px; font-weight: 700; padding: 2px 8px; border-radius: 6px;">{m['note']}</span>
</div>
""",
            unsafe_allow_html=True,
        )

# ── History Table — All models from the database ──────────────────────────────
st.markdown(
    "<h3 style='font-size: 15px; font-weight: 700; color: #0F172A; margin-bottom: 14px;'>Historique des versions — Évolution de la performance</h3>",
    unsafe_allow_html=True,
)

GRID_COLS = "1.2fr 0.7fr 1.4fr 1.4fr 1.4fr 1fr 0.9fr"
TH_STYLE = "font-size:11px;font-weight:700;color:#475569;text-transform:uppercase;letter-spacing:0.06em;"
SUB_STYLE = "text-transform:none;font-weight:500;color:#64748B;display:block;font-size:10px;margin-top:2px;"

header_html = f"""
<div style="display:grid;grid-template-columns:{GRID_COLS};gap:8px;padding:12px 14px;background:#F8FAFC;border:1px solid #E2E8F0;border-radius:14px 14px 0 0;align-items:center;">
<span style="{TH_STYLE}">Modèle</span>
<span style="{TH_STYLE}">Cycle</span>
<span style="{TH_STYLE}" title="Sur 100 employés analysés, combien le modèle a bien classés. Plus c'est haut, plus le modèle est fiable.">AUC-ROC<span style="{SUB_STYLE}">capacité du modèle à bien distinguer à risque vs en bonne santé</span></span>
<span style="{TH_STYLE}" title="Note globale qui combine éviter les fausses alertes ET ne rater personne.">F1-Score<span style="{SUB_STYLE}">équilibre entre justesse des alertes et cas non manqués</span></span>
<span style="{TH_STYLE}" title="Sur 100 employés réellement en souffrance, combien le modèle a détecté.">Rappel<span style="{SUB_STYLE}">% des employés en souffrance que le modèle détecte</span></span>
<span style="{TH_STYLE}">Target</span>
<span style="{TH_STYLE}">Statut</span>
</div>
"""

rows_html = ""
for i, (_, m) in enumerate(df_models.iterrows()):
    statut_raw = str(m.get("statut", "candidate")).lower()
    is_champion = statut_raw == "champion"
    bg = "#FFFBEB" if is_champion else ("white" if i % 2 == 0 else "#FAFBFC")
    if is_champion:
        status_bg, status_tx, status_label = "#FEF3C7", "#92400E", "★ Champion"
    elif statut_raw == "candidate":
        status_bg, status_tx, status_label = "#DBEAFE", "#1E40AF", "Candidat"
    elif statut_raw == "retired":
        status_bg, status_tx, status_label = "#FEE2E2", "#991B1B", "Retiré"
    else:
        status_bg, status_tx, status_label = "#F1F5F9", "#0F172A", statut_raw.capitalize() or "—"

    auc_val = float(m.get("auc_roc", 0))
    f1_val = float(m.get("f1_score", 0))
    recall_val = float(m.get("recall", 0))
    model_name = str(m.get("model_name", "—"))
    cycle = str(m.get("mois_cycle", "—"))
    target = str(m.get("target", "—"))

    metric_cells = ""
    for ci, val in enumerate([auc_val, f1_val, recall_val]):
        mc = METRIC_COLORS[ci]
        val_pct = min(int(val * 100), 100)
        metric_cells += (
            f'<div style="display:flex;align-items:center;gap:8px;">'
            f'<div style="flex:1;height:5px;background:#E2E8F0;border-radius:3px;min-width:30px;">'
            f'<div style="width:{val_pct}%;height:100%;background:{mc};border-radius:3px;"></div></div>'
            f'<span style="font-size:13px;font-weight:700;color:{mc};min-width:36px;">{val_pct}%</span></div>'
        )

    rows_html += (
        f'<div style="display:grid;grid-template-columns:{GRID_COLS};gap:8px;padding:12px 14px;'
        f'background:{bg};border-left:1px solid #E2E8F0;border-right:1px solid #E2E8F0;border-bottom:1px solid #F1F5F9;align-items:center;">'
        f'<span style="font-family:monospace;font-size:13px;font-weight:700;color:{BOA_BLUE};">{model_name}</span>'
        f'<span style="font-size:13px;color:#475569;">{cycle}</span>'
        f"{metric_cells}"
        f'<span style="font-size:12px;color:#475569;">{target}</span>'
        f'<span style="background:{status_bg};color:{status_tx};padding:3px 10px;border-radius:10px;'
        f'font-size:12px;font-weight:700;display:inline-block;text-align:center;">{status_label}</span>'
        f"</div>"
    )

st.markdown(
    header_html
    + rows_html
    + '<div style="border:1px solid #E2E8F0;border-top:none;border-radius:0 0 14px 14px;height:0;"></div>',
    unsafe_allow_html=True,
)

# ── Performance comparison chart ──────────────────────────────────────────────
if len(df_models) >= 2:
    import plotly.graph_objects as go

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(
        "<h3 style='font-size: 15px; font-weight: 700; color: #0F172A; margin-bottom: 14px;'>Évolution des métriques de performance</h3>",
        unsafe_allow_html=True,
    )

    df_chart = df_models.sort_values("created_at", ascending=True).copy()
    labels = df_chart["model_name"].astype(str).tolist()

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=labels,
            y=(df_chart["auc_roc"] * 100).round(1),
            name="AUC-ROC",
            mode="lines+markers",
            line=dict(color="#15803D", width=2.5),
            marker=dict(size=8),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=labels,
            y=(df_chart["f1_score"] * 100).round(1),
            name="F1-Score",
            mode="lines+markers",
            line=dict(color=BOA_BLUE, width=2.5),
            marker=dict(size=8),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=labels,
            y=(df_chart["recall"] * 100).round(1),
            name="Rappel",
            mode="lines+markers",
            line=dict(color="#CA8A04", width=2.5),
            marker=dict(size=8),
        )
    )

    y_min = min(df_chart["auc_roc"].min(), df_chart["f1_score"].min(), df_chart["recall"].min()) * 100 - 5
    fig.update_layout(
        height=220,
        margin=dict(l=20, r=20, t=10, b=20),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter", color="#0F172A"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(color="#0F172A")),
        xaxis=dict(
            showgrid=True,
            gridcolor="#E2E8F0",
            griddash="dot",
            tickfont=dict(color="#0F172A"),
            title_font=dict(color="#0F172A"),
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor="#E2E8F0",
            griddash="dot",
            range=[max(0, y_min), 100],
            ticksuffix="%",
            tickfont=dict(color="#0F172A"),
            title_font=dict(color="#0F172A"),
        ),
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
