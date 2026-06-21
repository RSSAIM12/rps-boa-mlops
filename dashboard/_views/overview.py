from datetime import datetime

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from db_connector import (
    fetch_overview_data,
    fetch_population_thresholds,
    fetch_risk_drivers,
    fetch_risk_evolution,
    fetch_risk_vs_normal,
)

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
PIE_COLORS = ["#16A34A", "#CA8A04", "#EA580C", "#DC2626"]
PLOT_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(family="Inter", color="#64748B")
)

# ── Cause mapping: raw text → real HR psychosocial risk dimensions ────────────
# Référence : modèle INRS (RPS), Karasek (job strain), Siegrist (effort-récompense)
CAUSE_KEYWORDS = [
    ("absentéisme", "Souffrance physique & arrêts maladie"),
    ("absence", "Souffrance physique & arrêts maladie"),
    ("cert_psy", "Souffrance physique & arrêts maladie"),
    ("notation n1", "Manque de reconnaissance"),
    ("notation", "Manque de reconnaissance"),
    ("n1/n2", "Manque de reconnaissance"),
    ("ev_ecart", "Manque de reconnaissance"),
    ("congés", "Surcharge & charge de travail excessive"),
    ("cg_solde", "Surcharge & charge de travail excessive"),
    ("retard", "Épuisement & fatigue cumulée"),
    ("performance", "Démotivation & perte de sens"),
    ("ev_pente", "Démotivation & perte de sens"),
    ("assiduité", "Présentéisme dégradé"),
    ("ab_pct_irr", "Présentéisme dégradé"),
    ("désengagement", "Désengagement progressif"),
    ("form_nb", "Désengagement progressif"),
    ("épuisement", "Risque de burn-out avéré"),
    ("stress_score", "Risque de burn-out avéré"),
    ("climat", "Climat de travail dégradé"),
    ("ancienneté", "Stagnation & blocage de carrière"),
    ("mob_nb", "Stagnation & blocage de carrière"),
    ("formation", "Sentiment d'abandon — pas d'investissement"),
    ("salaire", "Iniquité salariale ressentie"),
    ("feat_salaire", "Iniquité salariale ressentie"),
]

# Descriptions scientifiques avec référentiel + symptôme observé dans la base
CAUSE_DESC = {
    "Hyperinvestissement & surcharge chronique": "Modèle Karasek/Siegrist · Solde de congés extrêmement bas (top 10% des plus surchargés)",
    "Manque de reconnaissance & justice managériale": "Modèle Siegrist (effort-récompense) · Note N+1 dans le bottom 25% ou forte surestimation",
    "Épuisement professionnel (burn-out)": "Maslach Burnout Inventory · Au moins 2 symptômes cumulés (absences + cert psy + retards + congés)",
    "Démobilisation & désengagement": "Modèle JD-R Demerouti · Aucune formation suivie + retards récurrents",
    "Plafonnement & blocage de carrière": "Career Plateau Syndrome (Bardwick) · >10 ans d'ancienneté sans évolution observable",
    "Iniquité salariale perçue": "Théorie de l'équité (Adams) · Ratio salaire/ancienneté très faible vs grille",
}


def extract_causes(raw_text):
    if not raw_text or str(raw_text).strip() in ("", "Non spécifié"):
        return []
    text_lower = str(raw_text).lower()
    found = []
    for keyword, label in CAUSE_KEYWORDS:
        if keyword.lower() in text_lower and label not in found:
            found.append(label)
    if not found:
        found.append("Autres signaux combinés")
    return found


# ── Data ───────────────────────────────────────────────────────────────────────
df = fetch_overview_data()
evo = fetch_risk_evolution()

if df.empty:
    st.info("ℹ️ Aucune donnée disponible. Attendez la prochaine exécution du pipeline Airflow.")
    st.stop()

n_total = len(df)
n_eleve = len(df[df["niveau_risque"].isin(["Élevé", "Critique"])])
n_normal = len(df[df["niveau_risque"].isin(["Faible", "Très Faible", "Normal"])])
n_modere = n_total - n_eleve - n_normal

# ── KPI Cards ──────────────────────────────────────────────────────────────────
ICON_USERS = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>'
ICON_ALERT = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/><path d="M12 9v4"/><path d="M12 17h.01"/></svg>'
ICON_CHECK = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><path d="m9 11 3 3L22 4"/></svg>'
ICON_ACTIVITY = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 12h-2.48a2 2 0 0 0-1.93 1.46l-2.35 8.36a.25.25 0 0 1-.48 0L9.24 2.18a.25.25 0 0 0-.48 0l-2.35 8.36A2 2 0 0 1 4.49 12H2"/></svg>'

pct_risque = round(n_eleve / n_total * 100, 1) if n_total else 0
pct_normal = round(n_normal / n_total * 100, 1) if n_total else 0

st.markdown(
    f"""
<div class="kpi-grid">
<div class="kpi-box" style="--kpi-color:{BOA_BLUE};">
    <div>
        <p class="kpi-label">Effectif Analysé</p>
        <p class="kpi-val" style="color:{BOA_BLUE};">{n_total:,}</p>
        <p style="margin:6px 0 0;font-size:11px;color:var(--text-light);">Dernier cycle complet</p>
    </div>
    <div class="kpi-icon" style="background:#EFF6FF;color:{BOA_BLUE};">{ICON_USERS}</div>
</div>
<div class="kpi-box" style="--kpi-color:#DC2626;">
    <div>
        <p class="kpi-label">Employés à Risque</p>
        <p class="kpi-val" style="color:#DC2626;">{n_eleve:,}</p>
        <p style="margin:6px 0 0;font-size:11px;color:#DC2626;font-weight:600;">{pct_risque}% de l'effectif</p>
    </div>
    <div class="kpi-icon" style="background:#FEF2F2;color:#DC2626;">{ICON_ALERT}</div>
</div>
<div class="kpi-box" style="--kpi-color:#16A34A;">
    <div>
        <p class="kpi-label">État Normal</p>
        <p class="kpi-val" style="color:#16A34A;">{n_normal:,}</p>
        <p style="margin:6px 0 0;font-size:11px;color:#16A34A;font-weight:600;">{pct_normal}% de l'effectif</p>
    </div>
    <div class="kpi-icon" style="background:#F0FDF4;color:#16A34A;">{ICON_CHECK}</div>
</div>
<div class="kpi-box" style="--kpi-color:#CA8A04;">
    <div>
        <p class="kpi-label">Vigilance Modérée</p>
        <p class="kpi-val" style="color:#CA8A04;">{n_modere:,}</p>
        <p style="margin:6px 0 0;font-size:11px;color:var(--text-light);">Suivi recommandé</p>
    </div>
    <div class="kpi-icon" style="background:#FEFCE8;color:#CA8A04;">{ICON_ACTIVITY}</div>
</div>
</div>
""",
    unsafe_allow_html=True,
)

# ═══ ROW 1 — Donut + Siège vs Réseau ══════════════════════════════════════════
c1, c2 = st.columns(2, gap="medium")

with c1:
    st.markdown('<div class="clean-card">', unsafe_allow_html=True)
    st.markdown("<h3>Répartition par niveau de risque</h3>", unsafe_allow_html=True)
    dist = df["niveau_risque"].value_counts().reset_index()
    dist.columns = ["Niveau", "Count"]
    dist["Niveau"] = dist["Niveau"].replace({"Faible": "Normal", "Très Faible": "Normal"})
    dist = dist.groupby("Niveau").sum().reset_index()
    order = ["Normal", "Modéré", "Élevé", "Critique"]
    dist["Niveau"] = pd.Categorical(dist["Niveau"], categories=order, ordered=True)
    dist = dist.sort_values("Niveau").dropna()
    dist["Pct"] = (dist["Count"] / dist["Count"].sum() * 100).round(1)

    c_left, c_right = st.columns([1, 1])
    with c_left:
        fig_donut = go.Figure(
            go.Pie(
                labels=dist["Niveau"],
                values=dist["Count"],
                hole=0.67,
                marker_colors=[PIE_COLORS[order.index(n)] for n in dist["Niveau"]],
                textinfo="none",
                hoverinfo="label+percent",
                direction="clockwise",
                sort=False,
            )
        )
        fig_donut.update_layout(
            height=180,
            showlegend=False,
            margin=dict(l=0, r=0, t=10, b=0),
            annotations=[
                dict(
                    text=f"<b>{n_total}</b><br><span style='font-size:11px;color:#64748B'>employés</span>",
                    x=0.5,
                    y=0.5,
                    font_size=22,
                    showarrow=False,
                    font_color="#0F172A",
                )
            ],
        )
        fig_donut.update_layout(**PLOT_LAYOUT)
        st.plotly_chart(fig_donut, use_container_width=True, config={"displayModeBar": False})
    with c_right:
        html_legend = "<div style='display:flex;flex-direction:column;justify-content:center;height:100%;'>"
        for _, row in dist.iterrows():
            niv = row["Niveau"]
            if niv not in order:
                continue
            col = PIE_COLORS[order.index(niv)]
            html_legend += f"""<div style="display:flex;justify-content:space-between;align-items:center;padding:7px 0;border-bottom:1px solid #F8FAFC;">
                <div style="display:flex;align-items:center;gap:8px;"><div style="width:10px;height:10px;border-radius:3px;background:{col};"></div><span style="font-size:13px;color:var(--text-sub);">{niv}</span></div>
                <div><span style="font-size:14px;font-weight:700;color:{col};">{row['Pct']}%</span><span style="font-size:11px;color:var(--text-light);margin-left:6px;">{int(row['Count'])}</span></div></div>"""
        html_legend += "</div>"
        st.markdown(html_legend, unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

with c2:
    st.markdown('<div class="clean-card">', unsafe_allow_html=True)
    st.markdown("<h3>Risque Siège vs Réseau (%)</h3>", unsafe_allow_html=True)
    hier_col = next((c for c in ["hier_reseau_siege", "hier_type_uo", "hier_pole"] if c in df.columns), None)
    if hier_col:
        df_sr = df.copy()
        # Normalise les variantes (Reseau/Réseau, Siege/Siège) → 2 catégories uniquement
        if hier_col == "hier_reseau_siege":
            df_sr[hier_col] = (
                df_sr[hier_col]
                .fillna("")
                .astype(str)
                .str.contains("seau", case=False)
                .map({True: "Réseau", False: "Siège"})
            )
        df_sr["Cat"] = df_sr["niveau_risque"].apply(lambda x: "À risque" if x in ["Élevé", "Critique"] else "Normal")
        grp = df_sr.groupby([hier_col, "Cat"]).size().unstack(fill_value=0)
        if "Normal" not in grp.columns:
            grp["Normal"] = 0
        if "À risque" not in grp.columns:
            grp["À risque"] = 0
        grp["Total"] = grp["Normal"] + grp["À risque"]
        grp["Normal_pct"] = (grp["Normal"] / grp["Total"] * 100).round(1)
        grp["Risque_pct"] = (grp["À risque"] / grp["Total"] * 100).round(1)
        grp = grp.reset_index()

        x_labels = grp[hier_col].tolist()
        fig_bar = go.Figure()
        # Barres EMPILÉES (1 seule barre par catégorie) : vert en bas, rouge au-dessus
        # Vert d'abord — il sera en bas du stack
        fig_bar.add_trace(
            go.Bar(
                name="Normal",
                x=x_labels,
                y=grp["Normal_pct"],
                marker_color="#16A34A",
                marker=dict(line=dict(width=0)),
                text=[f"🟢 {v:.0f}%" for v in grp["Normal_pct"]],
                textposition="inside",
                insidetextanchor="middle",
                textfont=dict(color="white", size=13, family="Inter", weight=700),
                hovertemplate="<b>%{x}</b><br>🟢 Normal : %{y:.1f}%<br>(%{customdata:,} employés)<extra></extra>",
                customdata=grp["Normal"],
            )
        )
        # Rouge ensuite — il sera EMPILÉ AU-DESSUS du vert
        fig_bar.add_trace(
            go.Bar(
                name="À risque",
                x=x_labels,
                y=grp["Risque_pct"],
                marker_color="#DC2626",
                marker=dict(line=dict(width=2, color="#991B1B")),
                text=[f"🔴 {v:.1f}%" for v in grp["Risque_pct"]],
                textposition="outside",
                textfont=dict(color="#991B1B", size=13, family="Inter", weight=700),
                hovertemplate="<b>%{x}</b><br>🔴 À risque : %{y:.1f}%<br>(%{customdata:,} employés)<extra></extra>",
                customdata=grp["À risque"],
            )
        )
        fig_bar.update_layout(
            height=260,
            barmode="stack",  # ← UNE seule barre par catégorie (vert + rouge empilés)
            bargap=0.45,
            showlegend=False,
            margin=dict(l=0, r=0, t=30, b=0),
            xaxis=dict(tickfont=dict(size=13, color="#334155", family="Inter"), showgrid=False, zeroline=False),
            yaxis=dict(
                tickfont=dict(size=11, color="#94A3B8"),
                showgrid=True,
                gridcolor="#F1F5F9",
                gridwidth=1,
                zeroline=False,
                ticksuffix="%",
                range=[0, 115],  # ← 0-100% + marge pour le label "À risque" au-dessus
            ),
        )
        fig_bar.update_layout(**PLOT_LAYOUT)
        st.plotly_chart(fig_bar, use_container_width=True, config={"displayModeBar": False})
        st.markdown(
            '<div style="display:flex;justify-content:center;gap:20px;margin-top:8px;">'
            '<span style="display:flex;align-items:center;gap:6px;font-size:12px;color:#64748B;"><div style="width:12px;height:12px;border-radius:3px;background:#16A34A;"></div> Normal</span>'
            '<span style="display:flex;align-items:center;gap:6px;font-size:12px;color:#64748B;"><div style="width:12px;height:12px;border-radius:3px;background:#DC2626;"></div> À risque</span>'
            "</div>",
            unsafe_allow_html=True,
        )
    else:
        st.info("Données de hiérarchie non disponibles.")
    st.markdown("</div>", unsafe_allow_html=True)

# ═══ ROW 2 — Évolution + Top causes ═══════════════════════════════════════════
c3, c4 = st.columns(2, gap="medium")

with c3:
    st.markdown('<div class="clean-card">', unsafe_allow_html=True)
    st.markdown("<h3>Évolution mensuelle du score PSY moyen</h3>", unsafe_allow_html=True)
    if not evo.empty and len(evo) >= 1:
        evo["m_label"] = pd.to_datetime(evo["mois_cycle"]).dt.strftime("%b").str.capitalize()
        fig_evo = go.Figure()
        fig_evo.add_trace(
            go.Scatter(
                x=evo["m_label"],
                y=evo["score_moyen"],
                mode="lines+markers",
                line=dict(color=BOA_BLUE, width=2.5),
                marker=dict(size=8, color=BOA_BLUE),
                hovertemplate="<b>%{x}</b><br>Score PSY: %{y:.1f}/100<extra></extra>",
            )
        )
        fig_evo.update_layout(
            height=175,
            showlegend=False,
            margin=dict(l=20, r=20, t=10, b=20),
            xaxis=dict(showgrid=True, gridcolor="#F1F5F9", griddash="dot", tickfont=dict(size=12, color="#64748B")),
            yaxis=dict(
                showgrid=True,
                gridcolor="#F1F5F9",
                griddash="dot",
                tickfont=dict(size=11, color="#94A3B8"),
                range=[max(0, evo["score_moyen"].min() - 10), min(100, evo["score_moyen"].max() + 10)],
            ),
        )
        fig_evo.update_layout(**PLOT_LAYOUT)
        st.plotly_chart(fig_evo, use_container_width=True, config={"displayModeBar": False})
    else:
        st.info("Données insuffisantes.")
    st.markdown("</div>", unsafe_allow_html=True)

# ── 4. Top causes — Vraies différences entre AT-RISQUE et NORMAUX ─────────────
with c4:
    st.markdown('<div class="clean-card">', unsafe_allow_html=True)
    st.markdown("<h3>Top causes de risque PSY (population à risque)</h3>", unsafe_allow_html=True)

    cmp_df = fetch_risk_vs_normal()
    if cmp_df is not None and not cmp_df.empty:
        R = cmp_df.iloc[0]
        n_risk = max(int(R.get("n_risk") or 0), 1)
        n_norm = max(int(R.get("n_norm") or 0), 1)

        # Seuils dynamiques pour affichage transparent
        thr_abs = float(R.get("thr_abs") or 0)
        thr_ret = float(R.get("thr_ret") or 0)
        thr_cg = float(R.get("thr_cg") or 0)
        thr_note = float(R.get("thr_note") or 0)
        thr_ecart = float(R.get("thr_ecart") or 0)
        thr_hsup = float(R.get("thr_hsup") or 0)

        # Chaque signal : (label RH, cadre scientifique, couleur, clé_risk, clé_norm, description seuil)
        SIGNALS = [
            (
                "Certificat médical psychiatrique",
                "CIM-11 OMS (2022) · INRS Axe 2",
                "#DC2626",
                "r_cert",
                "n_cert",
                "Signal clinique direct de souffrance psychologique liée au travail",
            ),
            (
                "Sanctions disciplinaires (12-24 derniers mois)",
                "INRS Axe 4 · Stansfeld & Candy BMJ (2006) — OR = 3,1",
                "#B91C1C",
                "r_sanc",
                "n_sanc",
                "Conflits organisationnels formalisés — OR = 3,1 pour dépression prof. (Stansfeld & Candy, BMJ 2006)",
            ),
            (
                "Surcharge horaire (top 25% heures supplémentaires)",
                "Karasek & Theorell (1990) · Kivimäki et al. Lancet (2015)",
                "#EA580C",
                "r_hsup",
                "n_hsup",
                f"Heures sup > {thr_hsup:.0f}h/mois (p75 pop.) — risque anxio-dépressif +43% (Kivimäki Lancet 2015)",
            ),
            (
                "Instabilité managériale (≥2 managers en 3 ans)",
                "ERI Siegrist (1996) · Nyberg et al. (2009) — ×2,2",
                "#7C3AED",
                "r_tmgr",
                "n_tmgr",
                "Changement ≥2 responsables en 36 mois — déficit soutien social, RPS ×2,2 (Nyberg 2009)",
            ),
            (
                "Absentéisme élevé (top 25% population)",
                "Karasek & Theorell (1990) · Job Strain",
                "#F97316",
                "r_abs",
                "n_abs",
                f"Jours d'absence > {thr_abs:.0f}j/an — seuil p75 calculé sur la population réelle",
            ),
            (
                "Retards répétés (top 25% population)",
                "Maslach MBI (1981) · Épuisement émotionnel",
                "#D97706",
                "r_ret",
                "n_ret",
                f"Nb retards > {thr_ret:.0f} — indicateur comportemental d'épuisement (MBI Maslach)",
            ),
            (
                "Solde congés insuffisant (bas 25% population)",
                "Sonnenschein et al. (2007) · MBI Maslach",
                "#CA8A04",
                "r_cg",
                "n_cg",
                f"Solde restant < {thr_cg:.0f}j — privation de récupération = burnout ×2,4",
            ),
            (
                "Déséquilibre effort-récompense perçu",
                "Siegrist ERI (1996) · INRS Axe 4",
                "#0050d0",
                "r_ec",
                "n_ec",
                f"Écart auto-éval. > {thr_ecart:.1f}pt — OR = 2,5 dépression (Stansfeld & Candy, BMJ 2006)",
            ),
            (
                "Note d'évaluation N+1 dégradée (bas 35%)",
                "Siegrist ERI (1996) · Niedhammer et al. EJPH (2021)",
                "#1D4ED8",
                "r_no",
                "n_no",
                f"Note N+1 < {thr_note:.1f}/5 — déficit de récompense managériale = RPS ×2",
            ),
            (
                "Aucune formation suivie (24 derniers mois)",
                "JD-R Bakker & Demerouti (2007) · INRS Axe 3",
                "#059669",
                "r_fo",
                "n_fo",
                "Absence de ressources organisationnelles — désengagement progressif (JD-R)",
            ),
            (
                "Plafonnement de carrière (anc. > médiane, 0 formation)",
                "ERI Siegrist · Hackman & Oldham (1976) · INRS Axe 6",
                "#003087",
                "r_pl",
                "n_pl",
                "Insécurité de statut = facteur RPS indépendant (OR = 1,8 dépression, Niedhammer 2021)",
            ),
        ]

        rows = []
        for label, framework, color, k_r, k_n, desc in SIGNALS:
            r_count = int(R.get(k_r) or 0)
            n_count = int(R.get(k_n) or 0)
            r_pct = round(r_count / n_risk * 100, 1)
            n_pct = round(n_count / n_norm * 100, 1)
            lift_pts = r_pct - n_pct
            # Multiplicateur : combien de fois plus fréquent chez les à-risque
            lift_ratio = round(r_pct / max(n_pct, 0.5), 1)
            rows.append(
                {
                    "label": label,
                    "framework": framework,
                    "desc": desc,
                    "color": color,
                    "r_count": r_count,
                    "r_pct": r_pct,
                    "n_pct": n_pct,
                    "lift_pts": lift_pts,
                    "lift_ratio": lift_ratio,
                }
            )

        # Trier par lift en points décroissant (vrais différenciateurs en premier)
        rows = sorted(rows, key=lambda x: x["lift_pts"], reverse=True)

        if rows:
            # Icône + label court pour chaque cause
            cause_meta = {
                "Certificat médical psychiatrique": ("🏥", "Souffrance psychologique"),
                "Sanctions disciplinaires (12-24 derniers mois)": ("⚠️", "Sanctions disciplinaires"),
                "Surcharge horaire (top 25% heures supplémentaires)": ("⏰", "Surcharge horaire"),
                "Instabilité managériale (≥2 managers en 3 ans)": ("🔄", "Instabilité managériale"),
                "Absentéisme élevé (top 25% population)": ("📅", "Absentéisme élevé"),
                "Retards répétés (top 25% population)": ("🕘", "Retards répétés"),
                "Solde congés insuffisant (bas 25% population)": ("🌴", "Congés non pris"),
                "Déséquilibre effort-récompense perçu": ("⚖️", "Effort > Reconnaissance"),
                "Note d'évaluation N+1 dégradée (bas 35%)": ("📉", "Note N+1 dégradée"),
                "Aucune formation suivie (24 derniers mois)": ("📚", "Aucune formation"),
                "Plafonnement de carrière (anc. > médiane, 0 formation)": ("🚫", "Plafonnement carrière"),
            }

            # Top 6 par nombre absolu d'employés concernés
            rows_sorted = sorted(rows, key=lambda x: x["r_count"], reverse=True)[:6]

            # Header explicatif court
            st.markdown(
                f"<p style='font-size:12px;color:var(--text-sub);margin:0 0 14px 0;line-height:1.5;'>"
                f"Sur les <b style='color:#DC2626;'>{n_risk:,} employés à risque</b>, voici les "
                f"<b>6 facteurs les plus répandus</b> :</p>",
                unsafe_allow_html=True,
            )

            # Grid 2 colonnes × 3 lignes
            html = "<div style='display:grid;grid-template-columns:1fr 1fr;gap:10px;'>"
            for i, row in enumerate(rows_sorted):
                icon, short = cause_meta.get(row["label"], ("•", row["label"]))
                count = int(row["r_count"])
                pct = row["r_pct"]
                rank = i + 1

                # Couleur selon nombre (intensité)
                if pct >= 80:
                    color, bg, accent = "#991B1B", "#FEE2E2", "#DC2626"
                elif pct >= 50:
                    color, bg, accent = "#C2410C", "#FED7AA", "#EA580C"
                else:
                    color, bg, accent = "#A16207", "#FEF3C7", "#CA8A04"

                html += (
                    f"<div style='background:var(--bg-card);border:1px solid var(--border);"
                    f"border-radius:12px;padding:14px 16px;border-left:4px solid {accent};"
                    f"box-shadow:0 1px 3px rgba(0,0,0,0.04);position:relative;'>"
                    # Badge rang en haut à droite
                    f"<div style='position:absolute;top:8px;right:10px;font-size:9px;"
                    f"font-weight:700;color:var(--text-light);background:var(--bg-badge-area);"
                    f"padding:2px 6px;border-radius:6px;'>#{rank}</div>"
                    # Ligne 1 : icône + chiffre
                    f"<div style='display:flex;align-items:center;gap:10px;margin-bottom:6px;'>"
                    f"<div style='width:40px;height:40px;border-radius:10px;background:{bg};"
                    f"display:flex;align-items:center;justify-content:center;font-size:22px;flex-shrink:0;'>{icon}</div>"
                    f"<div style='flex:1;min-width:0;'>"
                    f"<div style='font-size:24px;font-weight:800;color:{color};line-height:1;'>{count}</div>"
                    f"<div style='font-size:10px;color:var(--text-light);text-transform:uppercase;"
                    f"letter-spacing:0.05em;font-weight:600;margin-top:2px;'>employés</div>"
                    f"</div>"
                    f"</div>"
                    # Nom de la cause
                    f"<div style='font-size:13px;font-weight:700;color:var(--text-main);line-height:1.3;"
                    f"margin-top:6px;'>{short}</div>"
                    # Mini barre de progression
                    f"<div style='margin-top:8px;display:flex;align-items:center;gap:6px;'>"
                    f"<div style='flex:1;height:5px;background:var(--border);border-radius:3px;overflow:hidden;'>"
                    f"<div style='width:{pct:.0f}%;height:100%;background:{accent};border-radius:3px;'></div>"
                    f"</div>"
                    f"<span style='font-size:10.5px;font-weight:700;color:{color};flex-shrink:0;'>{pct:.0f}%</span>"
                    f"</div>"
                    f"</div>"
                )
            html += "</div>"
            st.markdown(html, unsafe_allow_html=True)
        else:
            st.info("Aucun signal différenciant détecté.")
    else:
        st.info("Aucun collaborateur à risque élevé détecté ce cycle.")
    st.markdown("</div>", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)


# ═══ EXPORT SECTION ════════════════════════════════════════════════════════════
def _fig_to_png(fig, width=900, height=420):
    """Convertit une figure Plotly en PNG bytes via Kaleido."""
    fig2 = go.Figure(fig)
    fig2.update_layout(paper_bgcolor="white", plot_bgcolor="white", margin=dict(l=40, r=40, t=30, b=40))
    return fig2.to_image(format="png", width=width, height=height, scale=2)


BOA_NAVY = (0, 48, 135)
BOA_GOLD = (201, 168, 76)
INK = (15, 23, 42)
MUTE = (100, 116, 139)
LIGHT = (148, 163, 184)
BORDER = (226, 232, 240)
BG_SOFT = (248, 250, 252)
RED = (220, 38, 38)
ORANGE = (234, 88, 12)
YELLOW = (202, 138, 4)
GREEN = (22, 163, 74)


def _kpi_card(pdf, x, y, w, h, label, value, color, sublabel=None):
    """Carte KPI premium: fond blanc, ombre simulée, barre colorée verticale, badge valeur."""
    pdf.set_fill_color(255, 255, 255)
    pdf.rect(x, y, w, h, "F")
    pdf.set_draw_color(*BORDER)
    pdf.set_line_width(0.2)
    pdf.rect(x, y, w, h)
    r, g, b = color
    pdf.set_fill_color(r, g, b)
    pdf.rect(x, y, 2, h, "F")
    pdf.set_xy(x + 6, y + 4)
    pdf.set_font("Helvetica", "B", 7)
    pdf.set_text_color(*MUTE)
    pdf.cell(w - 8, 3.5, label.upper())
    pdf.set_xy(x + 6, y + 10)
    pdf.set_font("Helvetica", "B", 20)
    pdf.set_text_color(*INK)
    pdf.cell(w - 8, 9, str(value))
    if sublabel:
        pdf.set_xy(x + 6, y + h - 6)
        pdf.set_font("Helvetica", "", 7)
        pdf.set_text_color(*LIGHT)
        pdf.cell(w - 8, 3.5, sublabel)


def _section_title(pdf, title, subtitle=None):
    """Titre de section avec barre dorée + sous-titre optionnel."""
    y = pdf.get_y()
    pdf.set_fill_color(*BOA_GOLD)
    pdf.rect(15, y + 1, 2, 8, "F")
    pdf.set_xy(20, y)
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(*BOA_NAVY)
    pdf.cell(0, 8, title, ln=True)
    if subtitle:
        pdf.set_xy(20, pdf.get_y())
        pdf.set_font("Helvetica", "", 9)
        pdf.set_text_color(*MUTE)
        pdf.cell(0, 5, subtitle, ln=True)
    pdf.set_draw_color(*BORDER)
    pdf.set_line_width(0.2)
    pdf.line(15, pdf.get_y() + 2, 195, pdf.get_y() + 2)
    pdf.ln(6)


def _page_header(pdf, page_label):
    """Bandeau de header sur chaque page sauf la cover."""
    pdf.set_fill_color(*BOA_NAVY)
    pdf.rect(0, 0, 210, 12, "F")
    pdf.set_fill_color(*BOA_GOLD)
    pdf.rect(0, 12, 210, 0.5, "F")
    pdf.set_xy(15, 3)
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 6, "BANK OF AFRICA  -  Rapport RPS")
    pdf.set_xy(0, 3)
    pdf.set_font("Helvetica", "", 8)
    pdf.cell(195, 6, page_label, align="R")
    pdf.set_text_color(*INK)
    pdf.set_y(20)


def _page_footer(pdf, page_num, total_pages):
    pdf.set_y(-14)
    pdf.set_draw_color(*BORDER)
    pdf.line(15, pdf.get_y(), 195, pdf.get_y())
    pdf.set_y(-11)
    pdf.set_font("Helvetica", "I", 7)
    pdf.set_text_color(*LIGHT)
    pdf.cell(60, 5, f"Genere le {datetime.now().strftime('%d/%m/%Y a %H:%M')}", align="L")
    pdf.set_xy(75, pdf.get_y())
    pdf.cell(60, 5, "Confidentiel - Usage interne BOA", align="C")
    pdf.set_xy(135, pdf.get_y())
    pdf.cell(60, 5, f"Page {page_num} / {total_pages}", align="R")
    pdf.set_text_color(*INK)


def _insight_box(pdf, title, text, color=BOA_NAVY):
    """Boîte d'insight avec fond doux et accent coloré."""
    y0 = pdf.get_y()
    r, g, b = color
    pdf.set_fill_color(
        r,
        g,
        b,
    )
    pdf.set_fill_color(min(r + 200, 255), min(g + 200, 255), min(b + 200, 255))
    pdf.rect(15, y0, 180, 18, "F")
    pdf.set_fill_color(r, g, b)
    pdf.rect(15, y0, 2.5, 18, "F")
    pdf.set_xy(22, y0 + 3)
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_text_color(r, g, b)
    pdf.cell(0, 4, title.upper(), ln=True)
    pdf.set_xy(22, y0 + 8.5)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(*INK)
    pdf.multi_cell(170, 4.5, text)
    pdf.set_y(y0 + 22)


def generate_pdf_report():
    import io

    from fpdf import FPDF

    class BOAReport(FPDF):
        def footer(self):
            # Skip cover page (page 1)
            if self.page_no() == 1:
                return
            self.set_y(-14)
            self.set_draw_color(*BORDER)
            self.line(15, self.get_y(), 195, self.get_y())
            self.set_y(-11)
            self.set_font("Helvetica", "I", 7)
            self.set_text_color(*LIGHT)
            self.cell(60, 5, f"Genere le {datetime.now().strftime('%d/%m/%Y a %H:%M')}", align="L")
            self.set_xy(75, self.get_y())
            self.cell(60, 5, "Confidentiel - Usage interne BOA", align="C")
            self.set_xy(135, self.get_y())
            self.cell(60, 5, f"Page {self.page_no()} / {{nb}}", align="R")
            self.set_text_color(*INK)

    pdf = BOAReport(format="A4")
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=20)

    # ╔══ PAGE 1 — COVER ═══════════════════════════════════════════════════════╗
    pdf.add_page()
    # Fond bleu plein écran
    pdf.set_fill_color(*BOA_NAVY)
    pdf.rect(0, 0, 210, 297, "F")
    # Bande dorée diagonale décorative
    pdf.set_fill_color(*BOA_GOLD)
    pdf.rect(0, 80, 210, 3, "F")
    pdf.rect(0, 215, 210, 3, "F")
    # Logo zone (placeholder textuel)
    pdf.set_y(30)
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(*BOA_GOLD)
    pdf.cell(0, 6, "BANK OF AFRICA", align="C", ln=True)
    pdf.set_font("Helvetica", "", 8)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 4, "Direction des Ressources Humaines", align="C", ln=True)
    # Titre principal
    pdf.set_y(110)
    pdf.set_font("Helvetica", "B", 32)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 14, "Rapport Mensuel", align="C", ln=True)
    pdf.set_font("Helvetica", "B", 22)
    pdf.set_text_color(*BOA_GOLD)
    pdf.cell(0, 12, "Risques Psychosociaux", align="C", ln=True)
    # Période
    pdf.set_y(155)
    pdf.set_font("Helvetica", "", 11)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 6, "Periode d'analyse", align="C", ln=True)
    pdf.set_font("Helvetica", "B", 18)
    pdf.cell(0, 9, datetime.now().strftime("%B %Y").upper(), align="C", ln=True)
    # KPI résumé sur cover
    pdf.set_y(185)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(*BOA_GOLD)
    pdf.cell(0, 5, "EN UN COUP D'OEIL", align="C", ln=True)
    pdf.ln(4)
    cov_kpis = [
        (f"{n_total:,}", "Effectif analyse"),
        (str(n_eleve + n_modere), "Sous vigilance"),
        (f"{round((n_eleve / max(n_total, 1)) * 100, 1)}%", "Taux a risque"),
    ]
    cw = 60
    cy = pdf.get_y()
    for i, (val, lbl) in enumerate(cov_kpis):
        cx = 15 + i * cw
        pdf.set_xy(cx, cy)
        pdf.set_font("Helvetica", "B", 22)
        pdf.set_text_color(255, 255, 255)
        pdf.cell(cw, 9, val, align="C", ln=True)
        pdf.set_xy(cx, cy + 10)
        pdf.set_font("Helvetica", "", 8)
        pdf.set_text_color(*BOA_GOLD)
        pdf.cell(cw, 4, lbl, align="C")
    # Footer cover
    pdf.set_y(255)
    pdf.set_font("Helvetica", "I", 8)
    pdf.set_text_color(200, 200, 200)
    pdf.cell(0, 5, "Document confidentiel - Reserve a la Direction et aux equipes RH", align="C", ln=True)
    pdf.set_font("Helvetica", "", 8)
    pdf.cell(0, 5, f"Genere le {datetime.now().strftime('%d/%m/%Y a %H:%M')}", align="C", ln=True)
    pdf.cell(0, 5, "Systeme RPS - Plateforme MLOps BOA", align="C", ln=True)

    # ╔══ PAGE 2 — Synthèse exécutive ══════════════════════════════════════════╗
    pdf.add_page()
    _page_header(pdf, "Synthese executive")
    _section_title(pdf, "Synthese executive", subtitle="Vue d'ensemble du cycle et points cles a retenir")

    # Boîtes d'insight
    pct_risque = round((n_eleve / max(n_total, 1)) * 100, 1)
    if pct_risque >= 5:
        _insight_box(
            pdf,
            "Alerte - Niveau de vigilance eleve",
            f"{n_eleve} employes sont classes a risque eleve ({pct_risque}% de l'effectif), au-dessus du seuil critique de 5%. Une intervention RH ciblee est recommandee dans les 15 jours.",
            color=RED,
        )
    elif pct_risque >= 2:
        _insight_box(
            pdf,
            "Attention - Niveau modere",
            f"{n_eleve} employes a risque eleve ({pct_risque}%). Niveau dans la norme mais necessite une surveillance reguliere.",
            color=ORANGE,
        )
    else:
        _insight_box(
            pdf,
            "Situation stable",
            f"Seulement {n_eleve} employes ({pct_risque}%) sont a risque eleve - en dessous des seuils d'alerte. Maintenir la veille.",
            color=GREEN,
        )

    if n_modere > 0:
        _insight_box(
            pdf,
            "Vigilance moderee",
            f"{n_modere} employes presentent des signaux moderes de RPS - un suivi de proximite par les managers directs est conseille pour prevenir une degradation.",
            color=YELLOW,
        )

    # KPIs detaillés
    _section_title(pdf, "Indicateurs cles", subtitle="Repartition des employes par niveau de risque psychosocial")
    y = pdf.get_y() + 2
    card_w, card_h = 43, 26
    gap = 3
    x0 = 15
    kpis = [
        ("Effectif total", f"{n_total:,}", BOA_NAVY, "100% population"),
        ("Critique + Eleve", str(n_eleve), RED, f"{pct_risque}% effectif"),
        ("Vigilance moderee", str(n_modere), YELLOW, "A surveiller"),
        ("Etat stable", str(n_normal), GREEN, f"{round((n_normal/max(n_total,1))*100,1)}% effectif"),
    ]
    for i, (lbl, val, col, sub) in enumerate(kpis):
        _kpi_card(pdf, x0 + i * (card_w + gap), y, card_w, card_h, lbl, val, col, sublabel=sub)
    pdf.set_y(y + card_h + 8)

    # ── Donut: répartition par niveau ─────────────────────────────────────────
    _section_title(pdf, "Repartition par niveau de risque", subtitle="Distribution graphique de la population analysee")
    try:
        order = ["Normal", "Modéré", "Élevé", "Critique"]
        dist_pdf = df["niveau_risque"].value_counts().reset_index()
        dist_pdf.columns = ["Niveau", "Count"]
        dist_pdf["Niveau"] = dist_pdf["Niveau"].replace({"Faible": "Normal", "Très Faible": "Normal"})
        dist_pdf = dist_pdf.groupby("Niveau").sum().reset_index()
        dist_pdf["Niveau"] = pd.Categorical(dist_pdf["Niveau"], categories=order, ordered=True)
        dist_pdf = dist_pdf.sort_values("Niveau").dropna()

        fig_d = go.Figure(
            go.Pie(
                labels=dist_pdf["Niveau"],
                values=dist_pdf["Count"],
                hole=0.6,
                marker_colors=[PIE_COLORS[order.index(n)] for n in dist_pdf["Niveau"]],
                textinfo="label+percent",
                textfont=dict(size=14, family="Inter"),
            )
        )
        fig_d.update_layout(
            showlegend=False,
            height=380,
            width=700,
            annotations=[dict(text=f"<b>{n_total}</b>", x=0.5, y=0.5, font_size=28, showarrow=False)],
        )
        png = _fig_to_png(fig_d, 700, 380)
        pdf.image(io.BytesIO(png), x=30, y=pdf.get_y(), w=150)
        pdf.set_y(pdf.get_y() + 75)
    except Exception as e:
        pdf.set_font("Helvetica", "I", 9)
        pdf.set_text_color(150, 150, 150)
        pdf.cell(0, 6, f"[Chart non disponible : {str(e)[:80]}]", ln=True)
        pdf.set_text_color(15, 23, 42)

    # ╔══ PAGE 3 — Siège vs Réseau + Évolution ═════════════════════════════════╗
    pdf.add_page()
    _page_header(pdf, "Analyse comparative")
    _section_title(
        pdf,
        "Risque Siege vs Reseau",
        subtitle="Comparaison de l'exposition au risque par type d'unite organisationnelle (en %)",
    )
    try:
        hier_col = next((c for c in ["hier_reseau_siege", "hier_type_uo", "hier_pole"] if c in df.columns), None)
        if hier_col:
            df_sr2 = df.copy()
            if hier_col == "hier_reseau_siege":
                df_sr2[hier_col] = (
                    df_sr2[hier_col]
                    .fillna("")
                    .astype(str)
                    .str.contains("seau", case=False)
                    .map({True: "Réseau", False: "Siège"})
                )
            df_sr2["Cat"] = df_sr2["niveau_risque"].apply(
                lambda x: "À risque" if x in ["Élevé", "Critique"] else "Normal"
            )
            grp2 = df_sr2.groupby([hier_col, "Cat"]).size().unstack(fill_value=0)
            if "Normal" not in grp2.columns:
                grp2["Normal"] = 0
            if "À risque" not in grp2.columns:
                grp2["À risque"] = 0
            grp2["Total"] = grp2["Normal"] + grp2["À risque"]
            grp2["Normal_pct"] = (grp2["Normal"] / grp2["Total"] * 100).round(1)
            grp2["Risque_pct"] = (grp2["À risque"] / grp2["Total"] * 100).round(1)
            grp2 = grp2.reset_index()

            fig_sr = go.Figure()
            fig_sr.add_trace(
                go.Bar(
                    name="Normal",
                    x=grp2[hier_col],
                    y=grp2["Normal_pct"],
                    marker_color="#16A34A",
                    text=[f"{v}%" for v in grp2["Normal_pct"]],
                    textposition="inside",
                    textfont=dict(color="white", size=14),
                )
            )
            fig_sr.add_trace(
                go.Bar(
                    name="À risque",
                    x=grp2[hier_col],
                    y=grp2["Risque_pct"],
                    marker_color="#DC2626",
                    text=[f"{v}%" for v in grp2["Risque_pct"]],
                    textposition="inside",
                    textfont=dict(color="white", size=14),
                )
            )
            fig_sr.update_layout(
                barmode="stack",
                showlegend=True,
                height=380,
                width=900,
                yaxis=dict(ticksuffix="%", range=[0, 100]),
                legend=dict(orientation="h", x=0.3, y=-0.15),
            )
            png2 = _fig_to_png(fig_sr, 900, 380)
            pdf.image(io.BytesIO(png2), x=15, y=pdf.get_y(), w=180)
            pdf.set_y(pdf.get_y() + 90)
    except Exception as e:
        pdf.cell(0, 6, f"[Chart Siege/Reseau indisponible]", ln=True)

    # ── Évolution PSY ──────────────────────────────────────────────────────────
    _section_title(
        pdf,
        "Evolution mensuelle du score PSY moyen",
        subtitle="Tendance du score moyen de risque psychosocial sur les derniers cycles",
    )
    try:
        if not evo.empty:
            evo2 = evo.copy()
            evo2["m_label"] = pd.to_datetime(evo2["mois_cycle"]).dt.strftime("%b %Y")
            fig_e = go.Figure(
                go.Scatter(
                    x=evo2["m_label"],
                    y=evo2["score_moyen"],
                    mode="lines+markers+text",
                    line=dict(color="#003087", width=3),
                    marker=dict(size=10, color="#003087"),
                    text=[f"{v:.1f}" for v in evo2["score_moyen"]],
                    textposition="top center",
                    textfont=dict(size=11),
                )
            )
            fig_e.update_layout(
                height=300, width=900, showlegend=False, yaxis=dict(title="Score PSY moyen", range=[0, 100])
            )
            png3 = _fig_to_png(fig_e, 900, 300)
            pdf.image(io.BytesIO(png3), x=15, y=pdf.get_y(), w=180)
            pdf.set_y(pdf.get_y() + 70)
    except Exception:
        pdf.cell(0, 6, "[Donnees evolution insuffisantes]", ln=True)

    # ╔══ PAGE 4 — Causes RPS (vraies causes différenciantes) ═══════════════════╗
    pdf.add_page()
    _page_header(pdf, "Facteurs de risque")
    _section_title(
        pdf,
        "Principales causes de risque PSY",
        subtitle="Comparaison statistique entre population a risque et population stable",
    )

    try:
        cmp = fetch_risk_vs_normal()
        if cmp is not None and not cmp.empty:
            R2 = cmp.iloc[0]
            n_r = max(int(R2.get("n_risk") or 0), 1)
            n_n = max(int(R2.get("n_norm") or 0), 1)
            SIGNALS_PDF = [
                ("Certificat medical psychiatrique [CIM-11 OMS 2022]", "r_cert", "n_cert", (220, 38, 38)),
                ("Sanctions disciplinaires [INRS Axe 4 · OR=3.1]", "r_sanc", "n_sanc", (185, 28, 28)),
                ("Surcharge horaire heures sup [Karasek 1990]", "r_hsup", "n_hsup", (234, 88, 12)),
                ("Instabilite manageriale >=2 managers [Nyberg 2009]", "r_tmgr", "n_tmgr", (124, 58, 237)),
                ("Absenteisme eleve top 25% pop. [Karasek 1990]", "r_abs", "n_abs", (249, 115, 22)),
                ("Retards repetes top 25% pop. [MBI Maslach 1981]", "r_ret", "n_ret", (217, 119, 6)),
                ("Solde conges faible bas 25% pop. [Sonnenschein]", "r_cg", "n_cg", (202, 138, 4)),
                ("Desequilibre effort-recompense [ERI Siegrist 1996]", "r_ec", "n_ec", (0, 80, 208)),
                ("Note N+1 degradee bas 35% pop. [ERI Siegrist]", "r_no", "n_no", (29, 78, 216)),
                ("Aucune formation 24 mois [JD-R Bakker 2007]", "r_fo", "n_fo", (5, 150, 105)),
                ("Plafonnement carriere [Hackman & Oldham 1976]", "r_pl", "n_pl", (0, 48, 135)),
            ]
            data_pdf = []
            for lbl, kr, kn, col in SIGNALS_PDF:
                rc = int(R2.get(kr) or 0)
                nc = int(R2.get(kn) or 0)
                rp = round(rc / n_r * 100)
                nP = round(nc / n_n * 100)
                data_pdf.append((lbl, col, rc, rp, nP, rp - nP))
            data_pdf.sort(key=lambda x: (x[3], x[5]), reverse=True)

            for lbl, col, rc, rp, nP, lift in data_pdf:
                y = pdf.get_y()
                # Label
                pdf.set_xy(15, y)
                pdf.set_font("Helvetica", "B", 10)
                pdf.set_text_color(15, 23, 42)
                pdf.cell(110, 5, lbl)
                # Pourcentage à droite
                pdf.set_xy(170, y)
                pdf.set_font("Helvetica", "B", 12)
                pdf.set_text_color(*col)
                pdf.cell(25, 5, f"{rp}%", align="R")
                pdf.set_y(y + 5.5)
                # Barre de progression
                pdf.set_fill_color(232, 239, 249)
                pdf.rect(15, pdf.get_y(), 180, 3, "F")
                pdf.set_fill_color(*col)
                bar_w = max(rp * 1.8, 2)
                pdf.rect(15, pdf.get_y(), bar_w, 3, "F")
                pdf.set_y(pdf.get_y() + 4)
                # Comparaison
                pdf.set_font("Helvetica", "", 8)
                pdf.set_text_color(100, 116, 139)
                pdf.cell(0, 4, f"  {rp}% des employes a risque  vs  {nP}% des autres  -  ecart: +{lift} pts", ln=True)
                pdf.ln(3)
    except Exception as e:
        pdf.cell(0, 6, f"[Causes indisponibles : {str(e)[:80]}]", ln=True)

    # ╔══ PAGE 5 — TOP employés à risque (avec Nom/Prénom) ═════════════════════╗
    pdf.add_page()
    _page_header(pdf, "Liste des employes prioritaires")

    # Charge nom/prénom depuis la DB pour les employés à risque
    from db_connector import _ensure_conn

    _conn = _ensure_conn()
    top_risk_full = pd.read_sql(
        """
        SELECT
            p.matricule,
            e.nom_naissance, e.prenom, e.poste,
            e.hier_departement, e.hier_pole,
            p.score_psy, p.niveau_risque
        FROM predictions p
        JOIN employes e ON p.matricule = e.matricule
        WHERE p.mois_cycle = (SELECT MAX(mois_cycle) FROM predictions)
          AND p.niveau_risque IN ('Critique','Élevé')
          AND e.attrition = 0   -- employés actifs uniquement
        ORDER BY
            CASE p.niveau_risque WHEN 'Critique' THEN 1 ELSE 2 END,
            p.score_psy DESC
        LIMIT 25
    """,
        _conn,
    )

    nb_critique = len(top_risk_full[top_risk_full["niveau_risque"] == "Critique"])
    _section_title(
        pdf,
        f"Top {len(top_risk_full)} employes prioritaires",
        subtitle=f"{nb_critique} Critique + {len(top_risk_full) - nb_critique} Eleve  -  Tries par severite decroissante",
    )

    if not top_risk_full.empty:
        # Header bandeau bleu BOA
        pdf.set_font("Helvetica", "B", 8)
        pdf.set_fill_color(0, 48, 135)
        pdf.set_text_color(255, 255, 255)
        cols = [
            ("#", 8),
            ("Matricule", 22),
            ("Nom Prenom", 40),
            ("Poste", 38),
            ("Departement", 38),
            ("Niveau", 22),
            ("Score", 14),
        ]
        for h, w in cols:
            pdf.cell(w, 7, "  " + h, border=0, fill=True, align="L" if h not in ("Score", "Niveau") else "C")
        pdf.ln()

        pdf.set_text_color(15, 23, 42)
        pdf.set_font("Helvetica", "", 8)
        for i, (_, r) in enumerate(top_risk_full.iterrows(), start=1):
            sv = float(r.get("score_psy", 0) or 0)
            sd = f"{sv * 100:.0f}" if sv <= 1 else f"{sv:.0f}"
            niv = str(r.get("niveau_risque", ""))
            is_critique = niv == "Critique"
            color_n = (220, 38, 38) if is_critique else (234, 88, 12)

            # Fond alterné + accent pour Critique
            fill_color = (254, 242, 242) if is_critique else (248, 250, 252) if i % 2 == 0 else (255, 255, 255)
            pdf.set_fill_color(*fill_color)
            fill = True

            nom_prenom = f"{str(r.get('prenom','')).strip()[:18]} {str(r.get('nom_naissance','')).strip()[:18]}".strip()

            pdf.cell(8, 6, "  " + str(i), fill=fill)
            pdf.cell(22, 6, "  " + str(r["matricule"]), fill=fill)
            pdf.set_font("Helvetica", "B", 8)
            pdf.cell(40, 6, "  " + nom_prenom[:36], fill=fill)
            pdf.set_font("Helvetica", "", 8)
            pdf.cell(38, 6, "  " + str(r.get("poste", ""))[:32], fill=fill)
            pdf.cell(38, 6, "  " + str(r.get("hier_departement", ""))[:32], fill=fill)
            # Niveau coloré
            pdf.set_text_color(*color_n)
            pdf.set_font("Helvetica", "B", 8)
            pdf.cell(22, 6, niv, align="C", fill=fill)
            # Score en gras coloré
            pdf.cell(14, 6, sd, align="C", fill=fill)
            pdf.set_text_color(15, 23, 42)
            pdf.set_font("Helvetica", "", 8)
            pdf.ln()

        # Note de bas de page
        pdf.ln(4)
        pdf.set_font("Helvetica", "I", 8)
        pdf.set_text_color(100, 116, 139)
        pdf.cell(0, 4, "Liste complete disponible dans l'export Excel (telechargement sur le dashboard).", ln=True)

    return pdf.output()


st.markdown('<div class="clean-card" style="padding:16px 22px;">', unsafe_allow_html=True)
exp1, exp2 = st.columns(2)
with exp1:
    st.markdown(
        """<div style="display:flex;align-items:center;gap:10px;">
        <div style="width:40px;height:40px;border-radius:10px;background:#EFF6FF;display:flex;align-items:center;justify-content:center;">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#003087" stroke-width="2"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" x2="12" y1="15" y2="3"/></svg>
        </div><div>
            <p style="margin:0;font-size:14px;font-weight:700;color:var(--text-main);">Exporter le Rapport</p>
            <p style="margin:0;font-size:12px;color:var(--text-light);">PDF avec statistiques complètes du cycle</p>
        </div></div>""",
        unsafe_allow_html=True,
    )
    try:
        pdf_bytes = bytes(generate_pdf_report())
        st.download_button(
            "📥 Télécharger PDF",
            data=pdf_bytes,
            file_name=f"rapport_rps_boa_{datetime.now().strftime('%Y%m')}.pdf",
            mime="application/pdf",
            use_container_width=True,
        )
    except Exception as e:
        st.error(f"Erreur PDF : {e}")

with exp2:
    st.markdown(
        """<div style="display:flex;align-items:center;gap:10px;">
        <div style="width:40px;height:40px;border-radius:10px;background:#F0FDF4;display:flex;align-items:center;justify-content:center;">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#16A34A" stroke-width="2"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" x2="12" y1="15" y2="3"/></svg>
        </div><div>
            <p style="margin:0;font-size:14px;font-weight:700;color:var(--text-main);">Exporter Excel</p>
            <p style="margin:0;font-size:12px;color:var(--text-light);">Liste des employés à risque élevé</p>
        </div></div>""",
        unsafe_allow_html=True,
    )
    try:
        import io

        from db_connector import _ensure_conn

        # Récupère les infos complètes des employés à risque depuis la DB
        _conn = _ensure_conn()
        risk_export = pd.read_sql(
            """
            SELECT
                p.matricule                  AS "Matricule",
                e.nom_naissance              AS "Nom",
                e.prenom                     AS "Prénom",
                e.sexe                       AS "Sexe",
                e.poste                      AS "Poste",
                e.type_contrat               AS "Type Contrat",
                e.qualification              AS "Qualification",
                e.classification             AS "Classification",
                ROUND(e.anciennete_ans::numeric, 1) AS "Ancienneté (ans)",
                TO_CHAR(e.date_entree, 'DD/MM/YYYY') AS "Date Entrée",
                e.salaire_brut_mad           AS "Salaire Brut (MAD)",
                e.ville_residence            AS "Ville",
                e.hier_pole                  AS "Pôle",
                e.hier_direction             AS "Direction",
                e.hier_departement           AS "Département",
                e.hier_service               AS "Service / Agence",
                e.hier_reseau_siege          AS "Réseau / Siège",
                p.niveau_risque              AS "Niveau Risque",
                ROUND((p.score_psy * 100)::numeric, 1) AS "Score PSY (/100)"
            FROM predictions p
            JOIN employes e ON p.matricule = e.matricule
            WHERE p.mois_cycle = (SELECT MAX(mois_cycle) FROM predictions)
              AND p.niveau_risque IN ('Critique','Élevé')
              AND e.attrition = 0   -- employés actifs uniquement
            ORDER BY
                CASE p.niveau_risque WHEN 'Critique' THEN 1 WHEN 'Élevé' THEN 2 ELSE 3 END,
                p.score_psy DESC
        """,
            _conn,
        )

        buf = io.BytesIO()
        with pd.ExcelWriter(buf, engine="openpyxl") as writer:
            risk_export.to_excel(writer, index=False, sheet_name="Employés à Risque")
            # Mise en forme : auto-ajustement largeur colonnes + header en gras coloré
            ws = writer.sheets["Employés à Risque"]
            from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

            header_fill = PatternFill(start_color="003087", end_color="003087", fill_type="solid")
            header_font = Font(color="FFFFFF", bold=True, size=11)
            border = Border(*[Side(border_style="thin", color="CBD5E1")] * 4)
            for col_idx, col_name in enumerate(risk_export.columns, start=1):
                cell = ws.cell(row=1, column=col_idx)
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = Alignment(horizontal="center", vertical="center")
                cell.border = border
                # Largeur auto
                max_len = max(
                    len(str(col_name)),
                    int(risk_export[col_name].astype(str).str.len().max() or 10),
                )
                ws.column_dimensions[cell.column_letter].width = min(max_len + 3, 35)
            # Coloration ligne par niveau de risque
            niveau_col = list(risk_export.columns).index("Niveau Risque") + 1
            for row_idx in range(2, len(risk_export) + 2):
                niveau = ws.cell(row=row_idx, column=niveau_col).value
                color = "FEE2E2" if niveau == "Critique" else ("FFEDD5" if niveau == "Élevé" else "FFFFFF")
                fill = PatternFill(start_color=color, end_color=color, fill_type="solid")
                for col_idx in range(1, len(risk_export.columns) + 1):
                    ws.cell(row=row_idx, column=col_idx).fill = fill
                    ws.cell(row=row_idx, column=col_idx).border = border
            ws.freeze_panes = "A2"  # Header figé

        st.download_button(
            "📥 Télécharger Excel",
            data=buf.getvalue(),
            file_name=f"employes_risque_boa_{datetime.now().strftime('%Y%m')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )
    except Exception as e:
        st.error(f"Erreur Excel : {e}")

st.markdown("</div>", unsafe_allow_html=True)

# ── Summary expander ──────────────────────────────────────────────────────────
with st.expander("📋 Résumé détaillé par niveau de risque", expanded=False):
    summary = (
        df.groupby("niveau_risque")
        .agg(Effectif=("matricule", "count"), Score_Moyen=("score_psy", "mean"))
        .reset_index()
    )
    summary = summary.rename(columns={"niveau_risque": "Niveau de Risque", "Score_Moyen": "Score Moyen"})
    summary["Score Moyen"] = (summary["Score Moyen"] * 100).round(1)
    summary["% du Total"] = (summary["Effectif"] / n_total * 100).round(1)
    summary = summary[["Niveau de Risque", "Effectif", "Score Moyen", "% du Total"]]
    st.dataframe(
        summary,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Score Moyen": st.column_config.ProgressColumn("Score Moyen", min_value=0, max_value=100, format="%.1f")
        },
    )
