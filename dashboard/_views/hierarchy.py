import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from db_connector import _run_query

BOA_BLUE = "#003087"
BOA_GOLD = "#C9A84C"
RISK_COLORS = {
    "Critique": "#DC2626", "Élevé": "#EA580C",
    "Modéré": "#CA8A04", "Faible": "#16A34A", "Très Faible": "#16A34A"
}
PLOT_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter", color="#64748B"),
    margin=dict(l=10, r=10, t=10, b=10)
)

@st.cache_data(ttl=300, show_spinner=False)
def load_hierarchy_data():
    return _run_query("""
        SELECT
            p.matricule,
            ROUND(p.score_psy::numeric * 100, 1)           AS score_psy,
            p.niveau_risque,
            COALESCE(e.unite_organisat,   'Autre') AS unite_organisat,
            COALESCE(e.hier_pole,         'Autre') AS hier_pole,
            COALESCE(e.hier_direction,    'Autre') AS hier_direction,
            COALESCE(e.hier_departement,  'Autre') AS hier_departement,
            COALESCE(e.hier_division,     'Autre') AS hier_division,
            COALESCE(e.hier_service,      'Autre') AS hier_service,
            COALESCE(e.hier_type_uo,      'Autre') AS hier_type_uo,
            COALESCE(e.hier_reseau_siege, 'Autre') AS hier_reseau_siege
        FROM predictions p
        JOIN employes e ON p.matricule = e.matricule
        WHERE p.mois_cycle = (SELECT MAX(mois_cycle) FROM predictions)
    """)

df = load_hierarchy_data()

if df is None or df.empty:
    st.info("ℹ️ Aucune donnée disponible. Attendez la première exécution du pipeline Airflow.")
    st.stop()

HIERARCHY = [
    ("Pôle / Région",    "hier_pole"),
    ("Direction",        "hier_direction"),
    ("Département",      "hier_departement"),
    ("Division / CAF",   "hier_division"),
    ("Service / Agence", "hier_service"),
    ("Type UO",          "hier_type_uo"),
    ("Unité Org.",       "unite_organisat"),
]

# ── Selectors ─────────────────────────────────────────────────────────────────
col_sel, col_metric = st.columns([2, 1])
with col_sel:
    level_label = st.selectbox("Niveau hiérarchique :", [lbl for lbl, _ in HIERARCHY])
    level_col   = dict(HIERARCHY)[level_label]
with col_metric:
    metric_choice = st.selectbox("Métrique :", ["Score moyen", "% Risque élevé", "Nb. critique", "Effectif"])

# ── Aggregate ─────────────────────────────────────────────────────────────────
grp = df.groupby(level_col).agg(
    Effectif       = ("matricule",     "count"),
    Score_Moyen    = ("score_psy",     "mean"),
    N_Critique     = ("niveau_risque", lambda x: (x == "Critique").sum()),
    N_Eleve        = ("niveau_risque", lambda x: (x == "Élevé").sum()),
    N_Modere       = ("niveau_risque", lambda x: (x == "Modéré").sum()),
    N_Faible       = ("niveau_risque", lambda x: x.isin(["Faible", "Très Faible"]).sum()),
).reset_index()
grp["Pct_Risque_Eleve"] = ((grp["N_Critique"] + grp["N_Eleve"]) / grp["Effectif"] * 100).round(1)
grp["Score_Moyen"]      = grp["Score_Moyen"].round(1)
grp = grp.rename(columns={level_col: level_label})

metric_map = {
    "Score moyen":    "Score_Moyen",
    "% Risque élevé": "Pct_Risque_Eleve",
    "Nb. critique":   "N_Critique",
    "Effectif":       "Effectif",
}
sort_col = metric_map[metric_choice]
grp = grp.sort_values(sort_col, ascending=False)

# ── Bar Chart ─────────────────────────────────────────────────────────────────
st.markdown('<div class="clean-card">', unsafe_allow_html=True)
st.markdown(f"<h3>{metric_choice} par {level_label}</h3>", unsafe_allow_html=True)
fig = go.Figure(go.Bar(
    x=grp[sort_col], y=grp[level_label], orientation="h",
    marker=dict(
        color=grp[sort_col],
        colorscale=[[0, "#16A34A"], [0.45, "#CA8A04"], [1, "#DC2626"]],
        showscale=True,
        colorbar=dict(thickness=10, len=0.7),
    ),
    hovertemplate=f"<b>%{{y}}</b><br>{metric_choice}: %{{x:.1f}}<extra></extra>"
))
fig.update_layout(**PLOT_LAYOUT, height=max(280, len(grp) * 34),
                  xaxis_title=metric_choice, yaxis_title="",
                  xaxis=dict(showgrid=True, gridcolor="#F1F5F9", zeroline=False),
                  yaxis=dict(showgrid=False, tickfont=dict(size=12)))
st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
st.markdown('</div>', unsafe_allow_html=True)

# ── Stacked Distribution ──────────────────────────────────────────────────────
st.markdown('<div class="clean-card">', unsafe_allow_html=True)
st.markdown(f"<h3>Distribution des niveaux de risque par {level_label}</h3>", unsafe_allow_html=True)
stack_data = df.groupby([level_col, "niveau_risque"]).size().reset_index(name="count")
stack_data.rename(columns={level_col: level_label}, inplace=True)
fig2 = px.bar(stack_data, x="count", y=level_label, color="niveau_risque",
              orientation="h", barmode="stack",
              category_orders={level_label: grp[level_label].tolist()},
              color_discrete_map=RISK_COLORS,
              labels={"count": "Employés", "niveau_risque": "Risque"})
fig2.update_layout(**PLOT_LAYOUT, height=max(280, len(grp) * 34),
                   legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
                   xaxis=dict(showgrid=True, gridcolor="#F1F5F9", zeroline=False),
                   yaxis=dict(showgrid=False, tickfont=dict(size=12)))
st.plotly_chart(fig2, use_container_width=True, config={"displayModeBar": False})
st.markdown('</div>', unsafe_allow_html=True)

# ── Drill-down Table ──────────────────────────────────────────────────────────
st.markdown('<div class="clean-card">', unsafe_allow_html=True)
st.markdown(f"<h3>Détail par {level_label}</h3>", unsafe_allow_html=True)
search_h = st.text_input("", placeholder="🔎 Rechercher une entité...", label_visibility="collapsed")
display  = grp.copy()
if search_h:
    display = display[display[level_label].str.contains(search_h, case=False, na=False)]
st.dataframe(display, use_container_width=True, hide_index=True,
    column_config={
        level_label:        st.column_config.TextColumn("Entité", width=220),
        "Effectif":         st.column_config.NumberColumn("Effectif", format="%d"),
        "Score_Moyen":      st.column_config.ProgressColumn("Score Moyen", min_value=0, max_value=100, format="%.1f"),
        "N_Critique":       st.column_config.NumberColumn("Critique", format="%d"),
        "N_Eleve":          st.column_config.NumberColumn("Élevé",    format="%d"),
        "N_Modere":         st.column_config.NumberColumn("Modéré",   format="%d"),
        "N_Faible":         st.column_config.NumberColumn("Faible",   format="%d"),
        "Pct_Risque_Eleve": st.column_config.NumberColumn("% Élevé+", format="%.1f%%"),
    })
st.markdown('</div>', unsafe_allow_html=True)

# ── Treemap ───────────────────────────────────────────────────────────────────
if "hier_pole" in df.columns and "hier_departement" in df.columns:
    tree_df = df[df["niveau_risque"].isin(["Élevé", "Critique"])].groupby(
        ["hier_reseau_siege", "hier_pole", "hier_departement"]).agg(
        count=("matricule", "count"), score=("score_psy", "mean")
    ).reset_index()
    if not tree_df.empty:
        st.markdown('<div class="clean-card">', unsafe_allow_html=True)
        st.markdown("<h3>Carte Hiérarchique — Employés à Risque Élevé / Critique</h3>", unsafe_allow_html=True)
        fig_tree = px.treemap(
            tree_df,
            path=["hier_reseau_siege", "hier_pole", "hier_departement"],
            values="count", color="score",
            color_continuous_scale=[[0, "#16A34A"], [0.5, "#CA8A04"], [1, "#DC2626"]],
            labels={"score": "Score moy.", "count": "Employés à risque"},
        )
        fig_tree.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Inter", color="#64748B"),
            margin=dict(l=0, r=0, t=10, b=0), height=420
        )
        fig_tree.update_traces(hovertemplate="<b>%{label}</b><br>Employés : %{value}<br>Score moy : %{color:.1f}<extra></extra>")
        st.plotly_chart(fig_tree, use_container_width=True, config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)
