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
        fig_bar.add_trace(
            go.Bar(
                name="Normal",
                x=x_labels,
                y=grp["Normal_pct"],
                marker_color="#16A34A",
                marker=dict(cornerradius=4),
                text=[f"{v}%" for v in grp["Normal_pct"]],
                textposition="inside",
                textfont=dict(color="white", size=12, family="Inter"),
                hovertemplate="<b>%{x}</b><br>Normal: %{y}%<extra></extra>",
            )
        )
        fig_bar.add_trace(
            go.Bar(
                name="À risque",
                x=x_labels,
                y=grp["Risque_pct"],
                marker_color="#DC2626",
                marker=dict(cornerradius=4),
                text=[f"{v}%" for v in grp["Risque_pct"]],
                textposition="inside",
                textfont=dict(color="white", size=12, family="Inter"),
                hovertemplate="<b>%{x}</b><br>À risque: %{y}%<extra></extra>",
            )
        )
        fig_bar.update_layout(
            height=200,
            barmode="stack",
            bargap=0.5,
            showlegend=False,
            margin=dict(l=0, r=0, t=10, b=0),
            xaxis=dict(tickfont=dict(size=13, color="#334155", family="Inter"), showgrid=False, zeroline=False),
            yaxis=dict(
                tickfont=dict(size=11, color="#94A3B8"),
                showgrid=True,
                gridcolor="#F1F5F9",
                gridwidth=1,
                zeroline=False,
                ticksuffix="%",
                range=[0, 100],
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
    st.markdown("<h3>Principales causes de risque PSY</h3>", unsafe_allow_html=True)

    cmp_df = fetch_risk_vs_normal()
    if cmp_df is not None and not cmp_df.empty:
        R = cmp_df.iloc[0]
        n_risk = max(int(R.get("n_risk") or 0), 1)
        n_norm = max(int(R.get("n_norm") or 0), 1)

        # Pour chaque indicateur : % chez les at-risk vs % chez les normaux
        SIGNALS = [
            (
                "Certificat médical psychologique",
                "📂 Source: table absences · feature ML: ab_nb_cert_psy",
                "#DC2626",
                "r_cert",
                "n_cert",
            ),
            (
                "Absences prolongées (>15j/an)",
                "📂 Source: table absences · feature ML: ab_nb_total",
                "#EA580C",
                "r_abs",
                "n_abs",
            ),
            (
                "Solde de congés épuisé (≤5j)",
                "📂 Source: table conges · feature ML: cg_solde_min",
                "#D97706",
                "r_cg",
                "n_cg",
            ),
            (
                "Retards récurrents (≥5)",
                "📂 Source: table absences · feature ML: ab_nb_retards",
                "#CA8A04",
                "r_ret",
                "n_ret",
            ),
            (
                "Surestimation de soi (écart >1pt)",
                "📂 Source: table evaluations · feature ML: ev_ecart_moy",
                "#7C3AED",
                "r_ec",
                "n_ec",
            ),
            (
                "Notation managériale faible (<3/5)",
                "📂 Source: table evaluations · feature ML: ev_note_n1_moy",
                "#0050d0",
                "r_no",
                "n_no",
            ),
            (
                "Plafonnement (>10 ans sans formation)",
                "📂 Sources: employes + formations · features: anciennete_ans, form_nb",
                "#003087",
                "r_pl",
                "n_pl",
            ),
        ]

        rows = []
        for label, desc, color, k_r, k_n in SIGNALS:
            r_count = int(R.get(k_r) or 0)
            n_count = int(R.get(k_n) or 0)
            r_pct = round(r_count / n_risk * 100)
            n_pct = round(n_count / n_norm * 100)
            lift = r_pct - n_pct  # écart en points
            rows.append(
                {
                    "label": label,
                    "desc": desc,
                    "color": color,
                    "r_count": r_count,
                    "r_pct": r_pct,
                    "n_pct": n_pct,
                    "lift": lift,
                }
            )

        # Afficher TOUTES les causes, triées par % chez les at-risk décroissant
        rows = sorted(rows, key=lambda x: (x["r_pct"], x["lift"]), reverse=True)

        if rows:
            # ── Header explicatif ────────────────────────────────────────────
            html_c = (
                f"<div style='padding:8px 12px;background:rgba(0,48,135,0.05);"
                f"border-left:3px solid #003087;border-radius:4px;margin-bottom:14px;'>"
                f"<div style='font-size:11.5px;color:var(--text-main);line-height:1.5;'>"
                f"✓ Analyse basée sur les <b>données réelles du SIRH</b> "
                f"(absences, évaluations, congés, formations) — <b>{n_risk}</b> employés à risque "
                f"vs <b>{n_norm}</b> employés normaux"
                f"</div></div>"
                f"<div style='display:flex;flex-direction:column;gap:14px;'>"
            )
            for row in rows:
                col = row["color"]
                bar_w = max(row["r_pct"], 4)
                lift_color = "#16A34A" if row["lift"] > 0 else "#94A3B8"
                lift_sign = "+" if row["lift"] >= 0 else ""
                html_c += (
                    f"<div>"
                    f"<div style='display:flex;justify-content:space-between;align-items:flex-start;gap:10px;margin-bottom:5px;'>"
                    f"<div style='flex:1;'>"
                    f"<div style='font-size:13px;color:var(--text-main);font-weight:600;line-height:1.3;'>{row['label']}</div>"
                    f"<div style='font-size:10.5px;color:var(--text-muted);font-weight:400;margin-top:2px;line-height:1.35;'>{row['desc']}</div>"
                    f"</div>"
                    f"<div style='text-align:right;flex-shrink:0;min-width:90px;'>"
                    f"<div style='font-size:15px;font-weight:800;color:{col};'>{row['r_pct']}%</div>"
                    f"<div style='font-size:10.5px;color:var(--text-light);font-weight:500;'><b>{row['r_count']}</b> sur {n_risk}</div>"
                    f"</div>"
                    f"</div>"
                    f"<div style='height:8px;background:var(--border);border-radius:4px;overflow:hidden;'>"
                    f"<div style='width:{bar_w}%;height:100%;background:{col};border-radius:4px;'></div>"
                    f"</div>"
                    f"<div style='display:flex;justify-content:space-between;font-size:10px;color:var(--text-light);margin-top:3px;'>"
                    f"<span>🔴 <b style='color:{col};'>{row['r_pct']}%</b> des à-risque ({row['r_count']}/{n_risk})</span>"
                    f"<span>🟢 <b>{row['n_pct']}%</b> des normaux · "
                    f"<b style='color:{lift_color};'>{lift_sign}{row['lift']}pts</b></span>"
                    f"</div>"
                    f"</div>"
                )
            html_c += "</div>"
            st.markdown(html_c, unsafe_allow_html=True)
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


def _kpi_card(pdf, x, y, w, h, label, value, color):
    """Carte KPI style dashboard (avec barre colorée à gauche)."""
    pdf.set_fill_color(255, 255, 255)
    pdf.rect(x, y, w, h, "F")
    # Bordure
    pdf.set_draw_color(229, 233, 242)
    pdf.set_line_width(0.3)
    pdf.rect(x, y, w, h)
    # Barre verticale colorée à gauche
    r, g, b = color
    pdf.set_fill_color(r, g, b)
    pdf.rect(x, y, 1.5, h, "F")
    # Label
    pdf.set_xy(x + 5, y + 4)
    pdf.set_font("Helvetica", "B", 8)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(w - 6, 4, label.upper())
    # Valeur
    pdf.set_xy(x + 5, y + 11)
    pdf.set_font("Helvetica", "B", 18)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(w - 6, 8, str(value))


def _section_title(pdf, title, color=(0, 48, 135)):
    """Titre de section style dashboard avec barre dorée."""
    y = pdf.get_y()
    # Barre dorée à gauche
    pdf.set_fill_color(201, 168, 76)
    pdf.rect(15, y + 1, 1.5, 6, "F")
    pdf.set_xy(20, y)
    pdf.set_font("Helvetica", "B", 13)
    pdf.set_text_color(*color)
    pdf.cell(0, 8, title, ln=True)
    pdf.ln(2)


def generate_pdf_report():
    import io

    from fpdf import FPDF

    pdf = FPDF(format="A4")
    pdf.set_auto_page_break(auto=True, margin=15)

    # ╔══ PAGE 1 — Header + KPIs + Donut ═══════════════════════════════════════╗
    pdf.add_page()
    # Header bandeau bleu BOA
    pdf.set_fill_color(0, 48, 135)
    pdf.rect(0, 0, 210, 38, "F")
    # Bande dorée fine
    pdf.set_fill_color(201, 168, 76)
    pdf.rect(0, 38, 210, 1, "F")
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 22)
    pdf.set_y(10)
    pdf.cell(0, 9, "Bank of Africa", ln=True, align="C")
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 6, f"Rapport Mensuel - Risques Psychosociaux - {datetime.now().strftime('%B %Y')}", ln=True, align="C")
    pdf.set_y(45)
    pdf.set_text_color(15, 23, 42)

    # ── KPIs en 4 cartes (style dashboard) ─────────────────────────────────────
    _section_title(pdf, "Indicateurs Cles de Performance")
    y = pdf.get_y() + 2
    card_w, card_h = 44, 22
    gap = 2.5
    x0 = 15
    kpis = [
        ("Effectif total", f"{n_total:,}", (0, 48, 135)),
        ("A risque", str(n_eleve), (220, 38, 38)),
        ("Vigilance moderee", str(n_modere), (202, 138, 4)),
        ("Etat normal", str(n_normal), (22, 163, 74)),
    ]
    for i, (lbl, val, col) in enumerate(kpis):
        _kpi_card(pdf, x0 + i * (card_w + gap), y, card_w, card_h, lbl, val, col)
    pdf.set_y(y + card_h + 6)

    # ── Donut: répartition par niveau ─────────────────────────────────────────
    _section_title(pdf, "Repartition par Niveau de Risque")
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

    # ╔══ PAGE 2 — Siège vs Réseau + Évolution ═════════════════════════════════╗
    pdf.add_page()
    _section_title(pdf, "Risque Siege vs Reseau (en %)")
    try:
        hier_col = next((c for c in ["hier_reseau_siege", "hier_type_uo", "hier_pole"] if c in df.columns), None)
        if hier_col:
            df_sr2 = df.copy()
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
    _section_title(pdf, "Evolution Mensuelle du Score PSY Moyen")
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

    # ╔══ PAGE 3 — Causes RPS (vraies causes différenciantes) ═══════════════════╗
    pdf.add_page()
    _section_title(pdf, "Principales Causes de Risque PSY")
    pdf.set_font("Helvetica", "I", 9)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(0, 5, "Comparaison entre employes a risque et population normale", ln=True)
    pdf.ln(4)
    pdf.set_text_color(15, 23, 42)

    try:
        cmp = fetch_risk_vs_normal()
        if cmp is not None and not cmp.empty:
            R2 = cmp.iloc[0]
            n_r = max(int(R2.get("n_risk") or 0), 1)
            n_n = max(int(R2.get("n_norm") or 0), 1)
            SIGNALS_PDF = [
                ("Certificat medical psychologique", "r_cert", "n_cert", (220, 38, 38)),
                ("Absences prolongees (>15j/an)", "r_abs", "n_abs", (234, 88, 12)),
                ("Solde de conges epuise (<=5j)", "r_cg", "n_cg", (217, 119, 6)),
                ("Retards recurrents (>=5)", "r_ret", "n_ret", (202, 138, 4)),
                ("Surestimation de soi (ecart >1pt)", "r_ec", "n_ec", (124, 58, 237)),
                ("Notation manageriale faible (<3/5)", "r_no", "n_no", (0, 80, 208)),
                ("Plafonnement (>10 ans sans formation)", "r_pl", "n_pl", (0, 48, 135)),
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

    # ╔══ PAGE 4 — Top 10 employés à risque ═════════════════════════════════════╗
    pdf.add_page()
    _section_title(pdf, "Top 10 Employes a Risque Eleve / Critique")
    top_risk = df[df["niveau_risque"].isin(["Élevé", "Critique"])].sort_values("score_psy", ascending=False).head(10)
    if not top_risk.empty:
        pdf.set_font("Helvetica", "B", 9)
        pdf.set_fill_color(0, 48, 135)
        pdf.set_text_color(255, 255, 255)
        cols = [("Matricule", 30), ("Departement", 60), ("Score", 25), ("Niveau", 30), ("Pole", 45)]
        for h, w in cols:
            pdf.cell(w, 7, "  " + h, border=0, fill=True)
        pdf.ln()
        pdf.set_text_color(15, 23, 42)
        pdf.set_font("Helvetica", "", 9)
        for i, (_, r) in enumerate(top_risk.iterrows()):
            if i % 2 == 0:
                pdf.set_fill_color(248, 250, 252)
                fill = True
            else:
                pdf.set_fill_color(255, 255, 255)
                fill = True
            sv = r.get("score_psy", 0) or 0
            sd = f"{float(sv) * 100:.0f}" if float(sv) <= 1 else f"{float(sv):.0f}"
            niv = str(r.get("niveau_risque", ""))
            color_n = (220, 38, 38) if niv == "Critique" else (234, 88, 12)

            pdf.cell(30, 7, "  " + str(r["matricule"]), fill=fill)
            pdf.cell(60, 7, "  " + str(r.get("hier_departement", ""))[:30], fill=fill)
            pdf.set_text_color(*color_n)
            pdf.set_font("Helvetica", "B", 9)
            pdf.cell(25, 7, sd, align="C", fill=fill)
            pdf.cell(30, 7, niv, align="C", fill=fill)
            pdf.set_text_color(15, 23, 42)
            pdf.set_font("Helvetica", "", 9)
            pdf.cell(45, 7, "  " + str(r.get("hier_pole", ""))[:22], fill=fill)
            pdf.ln()

    # ── Footer ─────────────────────────────────────────────────────────────────
    pdf.set_y(-15)
    pdf.set_font("Helvetica", "I", 8)
    pdf.set_text_color(148, 163, 184)
    pdf.cell(
        0,
        6,
        f"Genere le {datetime.now().strftime('%d/%m/%Y a %H:%M')}  -  Bank of Africa  -  Systeme RPS v2.0",
        align="C",
    )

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

        risk_export = df[df["niveau_risque"].isin(["Élevé", "Critique"])][
            ["matricule", "niveau_risque", "score_psy", "cause_risque", "hier_pole", "hier_departement"]
        ].copy()
        risk_export["score_psy"] = (risk_export["score_psy"] * 100).round(1)
        risk_export.columns = ["Matricule", "Niveau Risque", "Score PSY (%)", "Cause", "Pôle", "Département"]
        buf = io.BytesIO()
        with pd.ExcelWriter(buf, engine="openpyxl") as writer:
            risk_export.to_excel(writer, index=False, sheet_name="Employés à Risque")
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
