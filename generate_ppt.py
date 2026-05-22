"""
Génération de la présentation PowerPoint — Projet RPS BOA
"""

import copy

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Emu, Inches, Pt

# ── Palette BOA ───────────────────────────────────────────────────────────────
BLUE_DARK = RGBColor(0, 25, 78)  # #00194E
BLUE_MID = RGBColor(0, 48, 135)  # #003087
BLUE_LIGHT = RGBColor(0, 80, 208)  # #0050D0
GOLD = RGBColor(201, 168, 76)  # #C9A84C
GOLD_LIGHT = RGBColor(255, 248, 220)  # #FFF8DC
WHITE = RGBColor(255, 255, 255)
GRAY_LIGHT = RGBColor(241, 245, 251)  # #F1F5FB
GRAY_MID = RGBColor(100, 116, 139)  # #64748B
GRAY_DARK = RGBColor(15, 23, 42)  # #0F172A
RED = RGBColor(220, 38, 38)  # #DC2626
GREEN = RGBColor(22, 163, 74)  # #16A34A
ORANGE = RGBColor(234, 88, 12)  # #EA580C
YELLOW = RGBColor(202, 138, 4)  # #CA8A04

prs = Presentation()
prs.slide_width = Inches(13.33)
prs.slide_height = Inches(7.5)

BLANK = prs.slide_layouts[6]  # totalement vide


# ══════════════════════════════════════════════════════════════════════════════
# HELPERS
# ══════════════════════════════════════════════════════════════════════════════
def add_rect(slide, x, y, w, h, fill=None, line=None, line_w=Pt(0)):
    shape = slide.shapes.add_shape(1, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.line.fill.background() if line is None else None
    if fill:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill
    else:
        shape.fill.background()
    if line:
        shape.line.color.rgb = line
        shape.line.width = line_w
    else:
        shape.line.fill.background()
    return shape


def add_text(slide, text, x, y, w, h, size=18, bold=False, color=WHITE, align=PP_ALIGN.LEFT, wrap=True, italic=False):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = wrap
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    run.font.name = "Calibri"
    return tb


def add_textbox_multi(slide, lines, x, y, w, h, size=13, color=GRAY_DARK):
    """lines = list of (text, bold, size_override)"""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    first = True
    for txt, bold, sz in lines:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.space_before = Pt(2)
        run = p.add_run()
        run.text = txt
        run.font.size = Pt(sz or size)
        run.font.bold = bold
        run.font.color.rgb = color
        run.font.name = "Calibri"
    return tb


def slide_header(slide, title, subtitle=None):
    """Bande bleue en haut + titre."""
    add_rect(slide, 0, 0, 13.33, 1.15, fill=BLUE_MID)
    add_rect(slide, 0, 1.15, 13.33, 0.04, fill=GOLD)
    add_text(slide, title, 0.45, 0.15, 11, 0.75, size=26, bold=True, color=WHITE, align=PP_ALIGN.LEFT)
    if subtitle:
        add_text(slide, subtitle, 0.45, 0.80, 10, 0.40, size=13, color=RGBColor(180, 200, 235), align=PP_ALIGN.LEFT)


def card(slide, x, y, w, h, title, body_lines, accent=BLUE_MID, icon=""):
    """Carte blanche avec bord coloré à gauche."""
    add_rect(slide, x, y, w, h, fill=WHITE, line=RGBColor(225, 232, 244), line_w=Pt(0.75))
    add_rect(slide, x, y, 0.055, h, fill=accent)
    add_text(
        slide,
        f"{icon}  {title}" if icon else title,
        x + 0.13,
        y + 0.10,
        w - 0.20,
        0.32,
        size=12,
        bold=True,
        color=BLUE_DARK,
    )
    tb = slide.shapes.add_textbox(Inches(x + 0.13), Inches(y + 0.42), Inches(w - 0.20), Inches(h - 0.52))
    tf = tb.text_frame
    tf.word_wrap = True
    first = True
    for line in body_lines:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        run = p.add_run()
        run.text = line
        run.font.size = Pt(10.5)
        run.font.color.rgb = GRAY_MID
        run.font.name = "Calibri"


def kpi_box(slide, x, y, w, h, value, label, sub="", accent=BLUE_MID):
    add_rect(slide, x, y, w, h, fill=WHITE, line=RGBColor(225, 232, 244), line_w=Pt(0.75))
    add_rect(slide, x, y, w, 0.045, fill=accent)
    add_text(slide, value, x, y + 0.08, w, 0.55, size=28, bold=True, color=accent, align=PP_ALIGN.CENTER)
    add_text(slide, label, x, y + 0.60, w, 0.28, size=10, bold=True, color=GRAY_DARK, align=PP_ALIGN.CENTER)
    if sub:
        add_text(slide, sub, x, y + 0.86, w, 0.22, size=9, color=GRAY_MID, align=PP_ALIGN.CENTER)


def bullet(slide, items, x, y, w, size=11.5, color=GRAY_DARK, spacing=0.30):
    for i, (icon, text) in enumerate(items):
        add_text(slide, icon, x, y + i * spacing, 0.28, 0.26, size=size, color=accent_of(icon), align=PP_ALIGN.CENTER)
        add_text(slide, text, x + 0.28, y + i * spacing, w - 0.28, 0.26, size=size, color=color)


def accent_of(icon):
    m = {
        "🔵": BLUE_MID,
        "🟡": GOLD,
        "🔴": RED,
        "🟢": GREEN,
        "⚙️": GRAY_MID,
        "📊": BLUE_MID,
        "🤖": BLUE_LIGHT,
        "🔔": ORANGE,
        "👥": BLUE_MID,
        "🏗️": GOLD,
        "✅": GREEN,
        "⚠️": ORANGE,
        "🚀": BLUE_LIGHT,
    }
    return m.get(icon, GRAY_DARK)


# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 1 — TITRE
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)

# Fond dégradé simulé (deux rectangles)
add_rect(s, 0, 0, 13.33, 7.5, fill=BLUE_DARK)
add_rect(s, 0, 0, 13.33, 4.2, fill=BLUE_MID)

# Accent doré diagonal (bande)
add_rect(s, 0, 3.95, 13.33, 0.08, fill=GOLD)

# Fond bas
add_rect(s, 0, 4.03, 13.33, 3.47, fill=BLUE_DARK)

# Cercle décoratif (simulé par rectangle arrondi non supporté → on utilise forme)
from pptx.util import Emu

shp = s.shapes.add_shape(9, Inches(9.5), Inches(0.3), Inches(5.5), Inches(5.5))
shp.fill.solid()
shp.fill.fore_color.rgb = RGBColor(0, 40, 100)
shp.line.fill.background()

# Logo BOA (texte)
add_rect(s, 0.55, 0.45, 1.4, 0.7, fill=GOLD)
add_text(s, "BOA", 0.55, 0.45, 1.4, 0.70, size=24, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

# Titre principal
add_text(s, "Pipeline MLOps", 2.20, 0.40, 10, 0.65, size=14, color=RGBColor(180, 200, 235))
add_text(s, "Prédiction des Risques", 2.20, 0.90, 10, 0.75, size=38, bold=True, color=WHITE)
add_text(s, "Psychosociaux (RPS)", 2.20, 1.55, 10, 0.75, size=38, bold=True, color=GOLD)

add_text(s, "Bank of Africa — BMCE Group", 2.20, 2.45, 10, 0.40, size=14, color=RGBColor(180, 200, 235))

# Ligne décorative
add_rect(s, 2.20, 2.90, 3.5, 0.05, fill=GOLD)

# Sous-titre
add_text(
    s,
    "Système intelligent de surveillance, prédiction et alerte\n" "des risques psychosociaux des collaborateurs",
    2.20,
    3.05,
    9.5,
    0.80,
    size=13,
    color=RGBColor(160, 185, 220),
)

# Bas de page
add_rect(s, 0, 6.8, 13.33, 0.70, fill=RGBColor(0, 15, 50))
add_text(
    s,
    "Département Ressources Humaines  ·  Direction Digitale  ·  Mai 2026",
    0,
    6.88,
    13.33,
    0.45,
    size=11,
    color=RGBColor(120, 150, 190),
    align=PP_ALIGN.CENTER,
)

# Badges technos
for i, (tech, col) in enumerate(
    [("Python", BLUE_LIGHT), ("Airflow", GOLD), ("MLflow", GREEN), ("PostgreSQL", BLUE_MID), ("Streamlit", RED)]
):
    add_rect(s, 2.20 + i * 1.88, 4.30, 1.70, 0.42, fill=RGBColor(0, 35, 90), line=col, line_w=Pt(1))
    add_text(s, tech, 2.20 + i * 1.88, 4.30, 1.70, 0.42, size=11, bold=True, color=col, align=PP_ALIGN.CENTER)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 2 — SOMMAIRE
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
add_rect(s, 0, 0, 13.33, 7.5, fill=GRAY_LIGHT)
slide_header(s, "Sommaire", "Vue d'ensemble de la présentation")

items = [
    ("01", "Contexte & Problématique", "Les défis RPS en entreprise bancaire", BLUE_MID),
    ("02", "Architecture Technique", "Stack MLOps end-to-end", BLUE_LIGHT),
    ("03", "Pipeline Automatisé", "Cycle mensuel d'inférence et d'entraînement", GOLD),
    ("04", "Dashboard RPS", "Interfaces métier Streamlit", GREEN),
    ("05", "Modèles & Performances", "Random Forest, XGBoost, LightGBM…", ORANGE),
    ("06", "Données & Sécurité", "6 000 profils · RGPD · Accès par rôle", RGBColor(124, 58, 237)),
    ("07", "Résultats & Valeur Métier", "Indicateurs clés de succès", RED),
]

for i, (num, title, sub, col) in enumerate(items):
    row = i % 4
    col_idx = i // 4
    x = 0.4 + col_idx * 6.55
    y = 1.45 + row * 1.48

    add_rect(s, x, y, 6.0, 1.28, fill=WHITE, line=RGBColor(225, 232, 244), line_w=Pt(0.75))
    add_rect(s, x, y, 0.7, 1.28, fill=col)
    add_text(s, num, x, y, 0.7, 1.28, size=20, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_text(s, title, x + 0.82, y + 0.12, 5.0, 0.45, size=13, bold=True, color=GRAY_DARK)
    add_text(s, sub, x + 0.82, y + 0.54, 5.0, 0.55, size=10.5, color=GRAY_MID)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 3 — CONTEXTE & PROBLÉMATIQUE
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
add_rect(s, 0, 0, 13.33, 7.5, fill=GRAY_LIGHT)
slide_header(s, "Contexte & Problématique", "01 · Les défis des Risques Psychosociaux")

# Colonne gauche — contexte
add_rect(s, 0.4, 1.40, 5.8, 5.70, fill=WHITE, line=RGBColor(225, 232, 244), line_w=Pt(0.75))
add_rect(s, 0.4, 1.40, 5.8, 0.045, fill=BLUE_MID)
add_text(s, "Contexte Bancaire", 0.60, 1.52, 5.40, 0.38, size=13, bold=True, color=BLUE_DARK)

context_items = [
    "🏦  Bank of Africa – BMCE Group",
    "    Premier groupe bancaire panafricain",
    "",
    "👥  +6 000 collaborateurs suivis",
    "    Réseau Siège + Agences régionales",
    "",
    "⚠️  Absentéisme en hausse de 12%",
    "    sur les 3 dernières années",
    "",
    "📉  Rotation du personnel : 8,4%",
    "    coût estimé à 45 000 MAD/départ",
    "",
    "🎯  Objectif : détecter les risques",
    "    PSY avant qu'ils deviennent critiques",
]
y_ctx = 2.02
for line in context_items:
    col = (
        BLUE_MID
        if line.startswith("🏦")
        or line.startswith("👥")
        or line.startswith("⚠️")
        or line.startswith("📉")
        or line.startswith("🎯")
        else GRAY_MID
    )
    sz = 11 if not line.startswith("    ") and line else 10
    add_text(s, line, 0.60, y_ctx, 5.35, 0.28, size=sz, color=col if line else GRAY_MID)
    y_ctx += 0.29

# Colonne droite — problématique
add_rect(s, 6.60, 1.40, 6.33, 5.70, fill=WHITE, line=RGBColor(225, 232, 244), line_w=Pt(0.75))
add_rect(s, 6.60, 1.40, 6.33, 0.045, fill=GOLD)
add_text(s, "Problématique Identifiée", 6.80, 1.52, 6.0, 0.38, size=13, bold=True, color=BLUE_DARK)

problems = [
    (RED, "Détection tardive", "Les problèmes PSY identifiés après\nl'arrêt maladie ou la démission"),
    (ORANGE, "Aucun indicateur prédictif", "Pas d'outil pour anticiper les\nrisques avant qu'ils surviennent"),
    (YELLOW, "Données dispersées", "Absences, évaluations, paie non\ncorrélées entre elles"),
    (GREEN, "Notre solution MLOps", "Pipeline mensuel automatisé\npour prédire et alerter proactivement"),
]
y_pb = 2.10
for color, title, desc in problems:
    add_rect(s, 6.80, y_pb, 5.90, 1.12, fill=RGBColor(248, 250, 252), line=color, line_w=Pt(1.5))
    add_rect(s, 6.80, y_pb, 0.08, 1.12, fill=color)
    add_text(s, title, 7.00, y_pb + 0.10, 5.60, 0.35, size=12, bold=True, color=GRAY_DARK)
    add_text(s, desc, 7.00, y_pb + 0.44, 5.60, 0.55, size=10, color=GRAY_MID)
    y_pb += 1.24

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 4 — ARCHITECTURE TECHNIQUE
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
add_rect(s, 0, 0, 13.33, 7.5, fill=GRAY_LIGHT)
slide_header(s, "Architecture Technique", "02 · Stack MLOps end-to-end — Infrastructure Docker")

components = [
    (
        BLUE_MID,
        "🐘  PostgreSQL",
        "Base de données centrale",
        ["Tables : employes, predictions,", "absences, evaluations,", "pipeline_runs, model_champions"],
    ),
    (
        RGBColor(0, 130, 90),
        "🟢  MLflow",
        "Tracking & Model Registry",
        ["Suivi des expérimentations", "Versioning des modèles", "Stockage artifacts (MinIO S3)"],
    ),
    (
        GOLD,
        "🌀  Apache Airflow",
        "Orchestration Pipeline",
        ["DAG mensuel automatisé", "Scheduler + Webserver", "Monitoring des tâches"],
    ),
    (
        RGBColor(220, 50, 50),
        "📊  Streamlit",
        "Dashboard Métier",
        ["7 pages interactives", "Auth + Rôles utilisateurs", "Assistant IA Text-to-SQL"],
    ),
    (
        RGBColor(40, 120, 200),
        "🪣  MinIO (S3)",
        "Stockage Artefacts",
        ["Compatible S3 API", "Bucket mlflow-artifacts", "Persistance modèles .pkl"],
    ),
    (
        RGBColor(100, 60, 200),
        "🤖  Claude AI",
        "Assistant Intelligent",
        ["Text-to-SQL en langage naturel", "Modèle Haiku 4.5", "Interrogation BDD temps réel"],
    ),
]

for i, (col, name, role, details) in enumerate(components):
    row = i // 3
    ci = i % 3
    x = 0.35 + ci * 4.28
    y = 1.45 + row * 2.88

    add_rect(s, x, y, 3.98, 2.60, fill=WHITE, line=RGBColor(220, 230, 245), line_w=Pt(0.75))
    add_rect(s, x, y, 3.98, 0.50, fill=col)
    add_text(s, name, x + 0.12, y + 0.08, 3.72, 0.38, size=13, bold=True, color=WHITE)
    add_text(s, role, x + 0.12, y + 0.60, 3.72, 0.30, size=11, bold=True, color=col)
    y_d = y + 0.96
    for d in details:
        add_text(s, f"→  {d}", x + 0.12, y_d, 3.72, 0.28, size=10, color=GRAY_MID)
        y_d += 0.29

# Flèche Docker
add_rect(s, 0.35, 7.08, 12.60, 0.30, fill=RGBColor(235, 242, 255), line=BLUE_MID, line_w=Pt(0.75))
add_text(
    s,
    "🐳  Tous les services sont conteneurisés via Docker Compose — déploiement one-command : docker-compose up -d --build",
    0.50,
    7.09,
    12.3,
    0.28,
    size=10,
    color=BLUE_MID,
)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 5 — PIPELINE MLOPS
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
add_rect(s, 0, 0, 13.33, 7.5, fill=GRAY_LIGHT)
slide_header(s, "Pipeline MLOps Mensuel", "03 · Cycle automatisé d'inférence et d'entraînement")

steps = [
    (BLUE_MID, "01", "Extraction", "Données PostgreSQL\n(employés, absences,\névaluations, paie)"),
    (BLUE_LIGHT, "02", "Prédiction", "Modèle Champion actif\nscore PSY 0→1\npar employé"),
    (GOLD, "03", "Alertes Email", "Notifications auto\naux managers RH\nrisques Élevé/Critique"),
    (GREEN, "04", "Entraînement", "10 modèles en parallèle\nRF, XGBoost, LGBM…\nSMOTE + Cross-Val"),
    (ORANGE, "05", "RAG MLflow", "Meilleurs hyperparams\nhistoriques via\nrecherche vectorielle"),
    (RED, "06", "Promotion Champion", "Comparaison AUC-ROC\nsi meilleur → Candidat\npuis Champion (J+1)"),
]

for i, (col, num, title, desc) in enumerate(steps):
    x = 0.35 + i * 2.12
    add_rect(s, x, 1.40, 1.96, 4.40, fill=WHITE, line=RGBColor(220, 230, 245), line_w=Pt(0.75))
    add_rect(s, x, 1.40, 1.96, 0.55, fill=col)
    add_text(s, num, x, 1.40, 1.96, 0.55, size=18, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_text(s, title, x + 0.08, 2.06, 1.80, 0.42, size=12, bold=True, color=col, align=PP_ALIGN.CENTER)
    add_text(s, desc, x + 0.08, 2.55, 1.80, 1.40, size=10, color=GRAY_MID, align=PP_ALIGN.CENTER)

    # Flèche entre les étapes
    if i < 5:
        add_rect(s, x + 1.97, 3.35, 0.14, 0.04, fill=GRAY_MID)

# Séparation inférence / entraînement
add_rect(s, 4.56, 1.25, 0.04, 4.65, fill=GOLD)
add_text(s, "INFÉRENCE", 0.35, 5.92, 4.20, 0.38, size=11, bold=True, color=BLUE_MID, align=PP_ALIGN.CENTER)
add_text(
    s,
    "ENTRAÎNEMENT (Séparation stricte — Anti Data Leakage)",
    4.70,
    5.92,
    8.50,
    0.38,
    size=11,
    bold=True,
    color=GOLD,
    align=PP_ALIGN.LEFT,
)

# Note Airflow
add_rect(s, 0.35, 6.45, 12.60, 0.72, fill=RGBColor(235, 242, 255), line=BLUE_MID, line_w=Pt(0.75))
add_text(
    s,
    "🌀  Orchestration Airflow  ·  DAG : rps_boa_monthly_pipeline  "
    "·  Fréquence : @monthly  ·  Trigger manuel disponible",
    0.55,
    6.55,
    12.20,
    0.45,
    size=11,
    color=BLUE_MID,
)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 6 — DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
add_rect(s, 0, 0, 13.33, 7.5, fill=GRAY_LIGHT)
slide_header(s, "Dashboard RPS — Streamlit", "04 · 7 modules métier interactifs · localhost:8501")

pages = [
    (
        BLUE_MID,
        "📊",
        "Tableau de Bord",
        [
            "KPIs : effectif, risques, normal, modéré",
            "Donut répartition + Siège vs Réseau",
            "Évolution mensuelle + Top causes",
            "Export PDF & Excel automatique",
        ],
    ),
    (
        RED,
        "👥",
        "Employés à Risque",
        [
            "Liste filtrée avec score PSY en temps réel",
            "Profil détaillé : score gauge, facteurs IA",
            "Envoi email direct depuis le profil",
            "Export Excel des employés à risque",
        ],
    ),
    (
        ORANGE,
        "🔔",
        "Alertes",
        [
            "Alertes Élevé/Critique du cycle courant",
            "Badge NOUVEAU pour risques critiques",
            "Envoi alerte email en 1 clic",
            "Dismiss et marquage comme lu",
        ],
    ),
    (
        GOLD,
        "🏗️",
        "Analyse Hiérarchique",
        [
            "Drill-down : Pôle→Direction→Département",
            "Score moyen / % risque / nb critique",
            "Graphiques barres + Treemap interactif",
            "Données 100% réelles depuis PostgreSQL",
        ],
    ),
    (
        GREEN,
        "🤖",
        "Performance IA",
        [
            "Modèle Champion en production",
            "AUC-ROC · F1-Score · Rappel",
            "Historique toutes versions",
            "Évolution des métriques dans le temps",
        ],
    ),
    (
        RGBColor(100, 60, 200),
        "⚙️",
        "Suivi Pipeline",
        [
            "Historique 20 dernières exécutions",
            "Statut : Succès / Échec / En cours",
            "Durée d'exécution + messages d'erreur",
            "Résumé employés traités & haut risque",
        ],
    ),
    (
        GRAY_MID,
        "🛡️",
        "Configuration",
        [
            "Gestion utilisateurs (admin only)",
            "4 rôles : Admin, RH Senior, RH, Viewer",
            "Permissions par page",
            "Ajout / modification / désactivation",
        ],
    ),
]

for i, (col, icon, title, feats) in enumerate(pages):
    row = i // 4
    ci = i % 4
    x = 0.25 + ci * 3.22
    y = 1.42 + row * 2.78
    w, h = 3.00, 2.58

    add_rect(s, x, y, w, h, fill=WHITE, line=RGBColor(220, 230, 245), line_w=Pt(0.75))
    add_rect(s, x, y, w, 0.048, fill=col)
    # Icon circle
    add_rect(
        s, x + 0.12, y + 0.12, 0.40, 0.40, fill=RGBColor(240, 245, 255), line=RGBColor(200, 215, 240), line_w=Pt(0.5)
    )
    add_text(s, icon, x + 0.12, y + 0.12, 0.40, 0.40, size=14, align=PP_ALIGN.CENTER, color=col)
    add_text(s, title, x + 0.60, y + 0.14, 2.28, 0.36, size=11.5, bold=True, color=BLUE_DARK)
    y_f = y + 0.60
    for feat in feats:
        add_text(s, f"•  {feat}", x + 0.12, y_f, 2.75, 0.30, size=9.5, color=GRAY_MID)
        y_f += 0.44

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 7 — MODÈLES & DONNÉES
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
add_rect(s, 0, 0, 13.33, 7.5, fill=GRAY_LIGHT)
slide_header(s, "Modèles IA & Données", "05 · Algorithmes · Features · Données synthétiques")

# Colonne gauche : modèles
add_rect(s, 0.35, 1.40, 5.95, 5.70, fill=WHITE, line=RGBColor(225, 232, 244), line_w=Pt(0.75))
add_rect(s, 0.35, 1.40, 5.95, 0.045, fill=BLUE_MID)
add_text(s, "🤖  Modèles entraînés chaque cycle", 0.55, 1.52, 5.60, 0.38, size=13, bold=True, color=BLUE_DARK)

models = [
    (BLUE_MID, "Random Forest", "Modèle de base robuste, résistant au surapprentissage"),
    (GREEN, "XGBoost", "Gradient boosting haute performance"),
    (ORANGE, "LightGBM", "Boosting rapide pour grands volumes"),
    (RGBColor(100, 60, 200), "SVM", "Classification à vecteurs de support"),
    (RED, "Régression Log.", "Modèle de référence interprétable"),
    (GOLD, "+ 5 autres", "ExtraTree, Bagging, AdaBoost, KNN, DT"),
]
y_m = 2.08
for col, name, desc in models:
    add_rect(s, 0.55, y_m, 5.55, 0.70, fill=RGBColor(248, 250, 252), line=col, line_w=Pt(1.2))
    add_rect(s, 0.55, y_m, 0.08, 0.70, fill=col)
    add_text(s, name, 0.75, y_m + 0.06, 2.0, 0.28, size=11, bold=True, color=GRAY_DARK)
    add_text(s, desc, 0.75, y_m + 0.34, 5.20, 0.28, size=10, color=GRAY_MID)
    y_m += 0.82

# Colonne droite : features & données
add_rect(s, 6.70, 1.40, 6.23, 2.62, fill=WHITE, line=RGBColor(225, 232, 244), line_w=Pt(0.75))
add_rect(s, 6.70, 1.40, 6.23, 0.045, fill=GOLD)
add_text(s, "📐  Features Engineering (88 variables)", 6.90, 1.52, 5.90, 0.38, size=13, bold=True, color=BLUE_DARK)

features = [
    ("Démographiques", "Âge, sexe, situation familiale, nb enfants"),
    ("RH", "Ancienneté, poste, qualification, contrat"),
    ("Performance", "Notes N1/N2, auto-éval, potentiel"),
    ("Absentéisme", "Nb jours, fréquence, motifs, tendances"),
    ("Rémunération", "Salaire brut, évolution annuelle"),
    ("Hiérarchique", "Pôle, direction, département, réseau"),
]
y_f = 2.08
for cat, val in features:
    add_text(s, f"▸  {cat}", 6.90, y_f, 2.0, 0.28, size=10.5, bold=True, color=BLUE_MID)
    add_text(s, val, 9.00, y_f, 3.80, 0.28, size=10, color=GRAY_MID)
    y_f += 0.34

# Données synthétiques
add_rect(s, 6.70, 4.20, 6.23, 2.90, fill=WHITE, line=RGBColor(225, 232, 244), line_w=Pt(0.75))
add_rect(s, 6.70, 4.20, 6.23, 0.045, fill=GREEN)
add_text(s, "🗄️  Données synthétiques réalistes", 6.90, 4.32, 5.90, 0.38, size=13, bold=True, color=BLUE_DARK)

data_items = [
    ("6 000", "profils d'employés générés", BLUE_MID),
    ("88", "variables par employé", GREEN),
    ("SMOTE", "rééquilibrage des classes", ORANGE),
    ("5-fold", "cross-validation stratifiée", RGBColor(100, 60, 200)),
]
y_d = 4.88
for val, label, col in data_items:
    add_rect(s, 6.90, y_d, 0.90, 0.46, fill=col)
    add_text(s, val, 6.90, y_d, 0.90, 0.46, size=14, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_text(s, label, 7.92, y_d + 0.08, 4.80, 0.30, size=11, color=GRAY_MID)
    y_d += 0.55

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 8 — RÉSULTATS & VALEUR MÉTIER
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
add_rect(s, 0, 0, 13.33, 7.5, fill=GRAY_LIGHT)
slide_header(s, "Résultats & Valeur Métier", "07 · Indicateurs de performance et impact attendu")

# KPIs
kpi_data = [
    ("≥ 92%", "AUC-ROC", "Discrimination\nexcellente", BLUE_MID),
    ("≥ 85%", "F1-Score", "Précision &\nrappel équilibrés", GREEN),
    ("≥ 88%", "Rappel", "Détection des\ncas à risque", ORANGE),
    ("6 000", "Employés", "Analysés chaque\ncycle mensuel", RGBColor(100, 60, 200)),
    ("-40%", "Temps détection", "Identification\n2 mois plus tôt", RED),
    ("100%", "Automatisé", "Zéro intervention\nmanuelle", GOLD),
]
for i, (val, label, sub, col) in enumerate(kpi_data):
    x = 0.35 + i * 2.12
    kpi_box(s, x, 1.40, 1.96, 1.32, val, label, sub, col)

# Valeur métier
add_rect(s, 0.35, 2.90, 12.60, 0.045, fill=GOLD)
add_text(
    s,
    "Impact Métier — Bénéfices Concrets pour Bank of Africa",
    0.35,
    2.98,
    12.60,
    0.40,
    size=14,
    bold=True,
    color=BLUE_DARK,
    align=PP_ALIGN.CENTER,
)

benefits = [
    (
        BLUE_MID,
        "Anticipation des risques",
        [
            "Détection 8 semaines avant l'arrêt maladie",
            "Alertes automatiques aux RH et managers",
            "Prioritisation des interventions par niveau",
        ],
    ),
    (
        GREEN,
        "Réduction des coûts RH",
        [
            "Diminution du turnover estimé -15%",
            "Économie sur les coûts de remplacement",
            "Prévention du présentéisme non détecté",
        ],
    ),
    (
        ORANGE,
        "Aide à la décision",
        [
            "Dashboard en temps réel 24h/24",
            "Rapports PDF automatiques mensuels",
            "Assistant IA pour interroger les données",
        ],
    ),
    (
        RGBColor(100, 60, 200),
        "Gouvernance des données",
        [
            "Accès sécurisé par rôle (Admin/RH/DRH)",
            "Traçabilité complète des prédictions",
            "Conformité RGPD — données anonymisées",
        ],
    ),
]
for i, (col, title, items) in enumerate(benefits):
    x = 0.35 + i * 3.24
    add_rect(s, x, 3.52, 3.05, 3.55, fill=WHITE, line=RGBColor(220, 230, 245), line_w=Pt(0.75))
    add_rect(s, x, 3.52, 3.05, 0.048, fill=col)
    add_text(s, title, x + 0.14, 3.62, 2.78, 0.38, size=12, bold=True, color=col)
    y_b = 4.10
    for item in items:
        add_text(s, f"✓  {item}", x + 0.14, y_b, 2.78, 0.34, size=10, color=GRAY_MID)
        y_b += 0.40

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 9 — CONCLUSION
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)

add_rect(s, 0, 0, 13.33, 7.5, fill=BLUE_DARK)
add_rect(s, 0, 0, 13.33, 3.80, fill=BLUE_MID)
add_rect(s, 0, 3.80, 13.33, 0.06, fill=GOLD)

# Cercle déco
shp2 = s.shapes.add_shape(9, Inches(10.0), Inches(0.2), Inches(4.5), Inches(4.5))
shp2.fill.solid()
shp2.fill.fore_color.rgb = RGBColor(0, 40, 110)
shp2.line.fill.background()

add_text(s, "En Résumé", 0.55, 0.40, 8, 0.50, size=14, color=RGBColor(180, 200, 235))
add_text(s, "Un Système MLOps Complet", 0.55, 0.82, 9.5, 0.72, size=34, bold=True, color=WHITE)
add_text(s, "pour la Prévention des Risques Psychosociaux", 0.55, 1.46, 9.5, 0.60, size=22, bold=False, color=GOLD)

add_rect(s, 0.55, 2.18, 3.0, 0.06, fill=GOLD)

summary_items = [
    "🚀  Pipeline 100% automatisé — déclenchement mensuel Airflow",
    "🤖  IA prédictive — 10 modèles comparés, le meilleur promu Champion",
    "📊  Dashboard interactif — 7 modules, données temps réel depuis PostgreSQL",
    "🔔  Système d'alertes — Notifications email automatiques aux RH",
    "🔒  Sécurisé — Accès par rôle, traçabilité complète",
]
y_s = 2.38
for item in summary_items:
    add_text(s, item, 0.55, y_s, 9.5, 0.32, size=12.5, color=WHITE)
    y_s += 0.38

# Technologies
add_text(s, "Stack Technologique", 0.55, 4.18, 12, 0.38, size=12, bold=True, color=GOLD)

techs = [
    ("Python 3.11", BLUE_LIGHT),
    ("Airflow 2.x", GOLD),
    ("MLflow 2.16", GREEN),
    ("PostgreSQL 15", BLUE_MID),
    ("Streamlit 1.38", RED),
    ("Docker Compose", GRAY_MID),
    ("Claude AI", RGBColor(100, 60, 200)),
    ("MinIO (S3)", ORANGE),
]
for i, (name, col) in enumerate(techs):
    x = 0.55 + i * 1.57
    add_rect(s, x, 4.62, 1.46, 0.44, fill=RGBColor(0, 35, 90), line=col, line_w=Pt(1))
    add_text(s, name, x, 4.62, 1.46, 0.44, size=10, bold=True, color=col, align=PP_ALIGN.CENTER)

# Footer
add_rect(s, 0, 6.80, 13.33, 0.70, fill=RGBColor(0, 10, 40))
add_text(
    s,
    "Bank of Africa — BMCE Group  ·  Département Ressources Humaines  ·  Plateforme RPS v2.0  ·  Mai 2026",
    0,
    6.88,
    13.33,
    0.45,
    size=11,
    color=RGBColor(100, 130, 175),
    align=PP_ALIGN.CENTER,
)

# Contact
add_text(
    s,
    "Contact : rps-boa@bankofafrica.ma  ·  http://localhost:8501",
    0,
    5.60,
    13.33,
    0.40,
    size=12,
    color=RGBColor(150, 180, 220),
    align=PP_ALIGN.CENTER,
)

# ══════════════════════════════════════════════════════════════════════════════
# SAUVEGARDE
# ══════════════════════════════════════════════════════════════════════════════
output_path = "c:/Projet_RPS_BOA/Presentation_RPS_BOA.pptx"
prs.save(output_path)
print(f"✅ PPT créé : {output_path}")
print(f"   {len(prs.slides)} slides")
