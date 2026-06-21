"""
Analyse Hiérarchique — Filtres cascadés.

L'utilisateur sélectionne progressivement : Pôle → Direction → Département → Division → Service.
Chaque niveau filtre les options du suivant. Le tableau affiche les employés
correspondant à la sélection finale.
"""

import pandas as pd
import streamlit as st
from db_connector import _run_query

BOA_BLUE = "#003087"
BOA_GOLD = "#C9A84C"

RISK_COLORS = {
    "Critique": "#DC2626",
    "Élevé": "#EA580C",
    "Modéré": "#CA8A04",
    "Faible": "#16A34A",
    "Très Faible": "#16A34A",
}

# Niveaux hiérarchiques (du plus large au plus fin)
HIERARCHY = [
    ("Pôle", "hier_pole", "🏢"),
    ("Direction", "hier_direction", "🗂️"),
    ("Département", "hier_departement", "🏬"),
    ("Division", "hier_division", "📁"),
    ("Service", "hier_service", "🔧"),
]


@st.cache_data(ttl=300, show_spinner=False)
def load_hierarchy_data():
    return _run_query(
        """
        SELECT
            p.matricule,
            e.prenom,
            e.nom_naissance,
            e.poste,
            ROUND(p.score_psy::numeric * 100, 1)           AS score_psy,
            p.niveau_risque,
            COALESCE(e.hier_pole,         'Non renseigné') AS hier_pole,
            COALESCE(e.hier_direction,    'Non renseigné') AS hier_direction,
            COALESCE(e.hier_departement,  'Non renseigné') AS hier_departement,
            COALESCE(e.hier_division,     'Non renseigné') AS hier_division,
            COALESCE(e.hier_service,      'Non renseigné') AS hier_service,
            COALESCE(e.hier_reseau_siege, 'Siège')         AS hier_reseau_siege
        FROM predictions p
        JOIN employes e ON p.matricule = e.matricule
        WHERE p.mois_cycle = (SELECT MAX(mois_cycle) FROM predictions)
    """
    )


df = load_hierarchy_data()

if df is None or df.empty:
    st.info("ℹ️ Aucune donnée disponible. Attendez la première exécution du pipeline.")
    st.stop()


# ── Header ────────────────────────────────────────────────────────────────────
st.markdown(
    f"""
<div style="background:linear-gradient(135deg,{BOA_BLUE},#1565C0);color:#FFFFFF;
            padding:16px 22px;border-radius:12px;margin-bottom:18px;
            box-shadow:0 4px 12px rgba(0,48,135,0.15);">
  <p style="margin:0;font-size:17px;font-weight:800;letter-spacing:-0.3px;color:#FFFFFF;">
    🏗️ Analyse Hiérarchique des Risques
  </p>
  <p style="margin:2px 0 0;font-size:12px;color:rgba(255,255,255,0.9);">
    Sélectionne progressivement chaque niveau pour explorer la hiérarchie organisationnelle
  </p>
</div>
""",
    unsafe_allow_html=True,
)


# ── Filtres cascadés ─────────────────────────────────────────────────────────
st.markdown(
    f"""
<div style="background:#F8FAFC;border:1px solid #E2E8F0;border-radius:10px;
            padding:12px 16px;margin-bottom:14px;">
  <p style="margin:0;font-size:11px;font-weight:700;color:#475569;
            text-transform:uppercase;letter-spacing:0.06em;">
    🔍 Filtres cascadés — affine ta sélection
  </p>
</div>
""",
    unsafe_allow_html=True,
)

# Initialise le dataframe filtré
filtered_df = df.copy()

# Place les 5 selectboxes côte à côte
cols = st.columns(len(HIERARCHY))
selections = {}
for i, (label, col_name, icon) in enumerate(HIERARCHY):
    with cols[i]:
        # Options disponibles dans le scope actuel (filtré par sélections précédentes)
        options_avail = sorted(filtered_df[col_name].dropna().unique().tolist())
        choice = st.selectbox(
            f"{icon} {label}",
            ["— Tous —"] + options_avail,
            key=f"hier_sel_{col_name}",
        )
        selections[col_name] = choice
        # Affine le scope pour le prochain selectbox
        if choice != "— Tous —":
            filtered_df = filtered_df[filtered_df[col_name] == choice]


# ── Résumé de la sélection ───────────────────────────────────────────────────
selected_path = [
    f"{HIERARCHY[i][2]} <b>{v}</b>" for i, (_, c, _) in enumerate(HIERARCHY) if (v := selections[c]) != "— Tous —"
]

n_employes = len(filtered_df)
n_critique = int((filtered_df["niveau_risque"] == "Critique").sum())
n_eleve = int((filtered_df["niveau_risque"] == "Élevé").sum())
n_modere = int((filtered_df["niveau_risque"] == "Modéré").sum())
n_stable = int(filtered_df["niveau_risque"].isin(["Faible", "Très Faible"]).sum())
pct_risque = round((n_critique + n_eleve) / n_employes * 100, 1) if n_employes else 0

path_html = (
    " <span style='color:#94A3B8;'>›</span> ".join(selected_path)
    if selected_path
    else "<i style='color:#94A3B8;'>Aucun filtre — toute l'organisation</i>"
)

st.markdown(
    f"""
<div style="background:white;border:1px solid #E2E8F0;border-radius:10px;
            padding:14px 18px;margin:14px 0;">
  <div style="display:flex;justify-content:space-between;align-items:center;
              gap:16px;flex-wrap:wrap;">
    <div style="flex:1;min-width:200px;">
      <p style="margin:0 0 4px;font-size:11px;color:#64748B;font-weight:700;
                text-transform:uppercase;letter-spacing:0.06em;">Sélection</p>
      <p style="margin:0;font-size:13px;color:#0F172A;">{path_html}</p>
    </div>
    <div style="display:flex;gap:8px;flex-wrap:wrap;">
      <span style="background:#EFF6FF;color:#1D4ED8;padding:6px 12px;border-radius:8px;
                   font-size:12px;font-weight:700;">{n_employes:,} employés</span>
      <span style="background:#FEF2F2;color:#DC2626;padding:6px 12px;border-radius:8px;
                   font-size:12px;font-weight:700;">🔴 {n_critique} Critique</span>
      <span style="background:#FFF7ED;color:#EA580C;padding:6px 12px;border-radius:8px;
                   font-size:12px;font-weight:700;">🟠 {n_eleve} Élevé</span>
      <span style="background:#FEFCE8;color:#A16207;padding:6px 12px;border-radius:8px;
                   font-size:12px;font-weight:700;">🟡 {n_modere} Modéré</span>
      <span style="background:#F0FDF4;color:#16A34A;padding:6px 12px;border-radius:8px;
                   font-size:12px;font-weight:700;">🟢 {n_stable} Stable</span>
      <span style="background:#FFFBEB;color:#92400E;padding:6px 12px;border-radius:8px;
                   font-size:12px;font-weight:700;border:1px solid #FDE68A;">
        ⚠️ {pct_risque}% à risque
      </span>
    </div>
  </div>
</div>
""",
    unsafe_allow_html=True,
)


# ── Tableau des employés (sélection actuelle) ────────────────────────────────
if n_employes == 0:
    st.warning("⚠️ Aucun employé ne correspond à cette sélection.")
    st.stop()

st.markdown(
    """
<p style='font-size:13px;font-weight:700;color:#0F172A;margin:18px 0 8px 0;'>
  👥 Employés de la sélection
</p>
""",
    unsafe_allow_html=True,
)

# Recherche texte
search_val = st.text_input(
    "Recherche",
    placeholder="🔎 Rechercher un nom, matricule ou poste…",
    label_visibility="collapsed",
    key="hier_search_emp",
)

display = filtered_df.copy()
if search_val:
    mask = (
        display["matricule"].astype(str).str.contains(search_val, case=False, na=False)
        | display["nom_naissance"].astype(str).str.contains(search_val, case=False, na=False)
        | display["prenom"].astype(str).str.contains(search_val, case=False, na=False)
        | display["poste"].astype(str).str.contains(search_val, case=False, na=False)
    )
    display = display[mask]

# Trier par score décroissant (les plus à risque en premier)
display = display.sort_values("score_psy", ascending=False)

display_show = display[
    [
        "matricule",
        "prenom",
        "nom_naissance",
        "poste",
        "hier_pole",
        "hier_direction",
        "hier_departement",
        "niveau_risque",
        "score_psy",
    ]
].rename(
    columns={
        "matricule": "Matricule",
        "prenom": "Prénom",
        "nom_naissance": "Nom",
        "poste": "Poste",
        "hier_pole": "Pôle",
        "hier_direction": "Direction",
        "hier_departement": "Département",
        "niveau_risque": "Niveau",
        "score_psy": "Score",
    }
)

st.dataframe(
    display_show,
    use_container_width=True,
    hide_index=True,
    column_config={
        "Matricule": st.column_config.TextColumn("Matricule", width="small"),
        "Prénom": st.column_config.TextColumn("Prénom", width="small"),
        "Nom": st.column_config.TextColumn("Nom", width="small"),
        "Poste": st.column_config.TextColumn("Poste", width="medium"),
        "Pôle": st.column_config.TextColumn("Pôle", width="medium"),
        "Direction": st.column_config.TextColumn("Direction", width="medium"),
        "Département": st.column_config.TextColumn("Département", width="medium"),
        "Niveau": st.column_config.TextColumn(
            "Niveau", width="small", help="Critique / Élevé / Modéré / Faible / Très Faible"
        ),
        "Score": st.column_config.ProgressColumn(
            "Score PSY",
            help="Score de risque psychosocial sur 100",
            format="%.0f/100",
            min_value=0,
            max_value=100,
        ),
    },
    height=min(650, 38 * (len(display_show) + 1) + 4),
)

st.caption(
    f"📊 **{len(display_show):,}** employé(s) affiché(s) · Triés par score décroissant · "
    "Clique sur l'entête d'une colonne pour trier autrement"
)
