# -*- coding: utf-8 -*-
"""Presentation de soutenance PFE - RPS BOA (design mauve / blanc, ~20 min)."""
import os

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

# ---------- Palette ----------
PURPLE = RGBColor(0x70, 0x30, 0xA0)  # violet principal (report)
PURPLE_DK = RGBColor(0x4A, 0x1E, 0x6E)
PURPLE_LT = RGBColor(0x9B, 0x59, 0xB6)
PURPLE_BG = RGBColor(0xF4, 0xEE, 0xFA)  # fond carte tres clair
PURPLE_BG2 = RGBColor(0xE9, 0xDD, 0xF6)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
DARK = RGBColor(0x2D, 0x2A, 0x35)
GRAY = RGBColor(0x6B, 0x6B, 0x7B)

FONT = "Segoe UI"
EMU_W, EMU_H = Inches(13.333), Inches(7.5)

prs = Presentation()
prs.slide_width = EMU_W
prs.slide_height = EMU_H
BLANK = prs.slide_layouts[6]

IMG = "images"


def logo(name):
    p = os.path.join(IMG, name)
    return p if os.path.exists(p) else None


# ---------- Helpers ----------
def bg(slide, color=WHITE):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = color


def rect(slide, x, y, w, h, color, shape=MSO_SHAPE.RECTANGLE, line=None):
    sp = slide.shapes.add_shape(shape, x, y, w, h)
    sp.fill.solid()
    sp.fill.fore_color.rgb = color
    if line is None:
        sp.line.fill.background()
    else:
        sp.line.color.rgb = line
        sp.line.width = Pt(1)
    sp.shadow.inherit = False
    return sp


def txt(
    slide,
    x,
    y,
    w,
    h,
    lines,
    size=18,
    color=DARK,
    bold=False,
    align=PP_ALIGN.LEFT,
    anchor=MSO_ANCHOR.TOP,
    font=FONT,
    space=6,
    italic=False,
):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    if isinstance(lines, str):
        lines = [lines]
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space)
        if isinstance(ln, tuple):
            text, kw = ln
        else:
            text, kw = ln, {}
        r = p.add_run()
        r.text = text
        f = r.font
        f.size = Pt(kw.get("size", size))
        f.bold = kw.get("bold", bold)
        f.italic = kw.get("italic", italic)
        f.name = font
        f.color.rgb = kw.get("color", color)
    return tb


def header(slide, title, kicker=None):
    """Barre laterale + titre + filet."""
    rect(slide, 0, 0, Inches(0.22), EMU_H, PURPLE)  # barre gauche
    if kicker:
        txt(
            slide,
            Inches(0.6),
            Inches(0.30),
            Inches(11),
            Inches(0.4),
            kicker.upper(),
            size=12,
            color=PURPLE_LT,
            bold=True,
        )
    txt(slide, Inches(0.6), Inches(0.55), Inches(12.2), Inches(0.9), title, size=30, color=PURPLE_DK, bold=True)
    rect(slide, Inches(0.62), Inches(1.45), Inches(2.2), Pt(3), PURPLE)


_num = [0]


def footer(slide):
    _num[0] += 1
    txt(
        slide,
        Inches(0.6),
        Inches(7.05),
        Inches(8),
        Inches(0.35),
        "RSSAIM SANAA  •  PFE 2025/2026  •  Bank of Africa",
        size=10,
        color=GRAY,
    )
    txt(
        slide,
        Inches(12.2),
        Inches(7.02),
        Inches(0.9),
        Inches(0.4),
        str(_num[0]),
        size=12,
        color=PURPLE,
        bold=True,
        align=PP_ALIGN.RIGHT,
    )


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def new(title=None, kicker=None, note=None):
    s = prs.slides.add_slide(BLANK)
    bg(s)
    if title is not None:
        header(s, title, kicker)
        footer(s)
    if note:
        notes(s, note)
    return s


_part = [0]


def divider(title, subtitle=""):
    s = prs.slides.add_slide(BLANK)
    bg(s, PURPLE)
    _part[0] += 1
    rect(s, Inches(0.9), Inches(2.55), Inches(1.5), Inches(1.5), WHITE, MSO_SHAPE.OVAL)
    txt(
        s,
        Inches(0.9),
        Inches(2.55),
        Inches(1.5),
        Inches(1.5),
        "%02d" % _part[0],
        size=40,
        color=PURPLE,
        bold=True,
        align=PP_ALIGN.CENTER,
        anchor=MSO_ANCHOR.MIDDLE,
    )
    txt(
        s,
        Inches(2.8),
        Inches(2.6),
        Inches(9.7),
        Inches(1.1),
        title,
        size=34,
        color=WHITE,
        bold=True,
        anchor=MSO_ANCHOR.MIDDLE,
    )
    rect(s, Inches(2.85), Inches(3.75), Inches(3.5), Pt(3), WHITE)
    if subtitle:
        txt(
            s,
            Inches(2.8),
            Inches(3.9),
            Inches(9.7),
            Inches(0.7),
            subtitle,
            size=16,
            color=PURPLE_BG,
            anchor=MSO_ANCHOR.MIDDLE,
        )
    return s


def bullets(slide, items, x=Inches(0.7), y=Inches(1.8), w=Inches(12), h=Inches(5), size=18, gap=10):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    for i, it in enumerate(items):
        lvl = 0
        text = it
        if isinstance(it, tuple):
            text, lvl = it
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(gap)
        p.level = lvl
        marker = "▸ " if lvl == 0 else "•  "
        r1 = p.add_run()
        r1.text = marker
        r1.font.color.rgb = PURPLE if lvl == 0 else PURPLE_LT
        r1.font.size = Pt(size)
        r1.font.bold = True
        r1.font.name = FONT
        r2 = p.add_run()
        r2.text = text
        r2.font.size = Pt(size if lvl == 0 else size - 2)
        r2.font.color.rgb = DARK
        r2.font.name = FONT
        r2.font.bold = lvl == 0 and text.endswith(":")
    return tb


def kpi(slide, x, y, w, value, label, h=Inches(1.5)):
    card = rect(slide, x, y, w, h, PURPLE_BG, MSO_SHAPE.ROUNDED_RECTANGLE)
    txt(
        slide,
        x,
        y + Inches(0.15),
        w,
        Inches(0.8),
        value,
        size=30,
        color=PURPLE,
        bold=True,
        align=PP_ALIGN.CENTER,
        anchor=MSO_ANCHOR.MIDDLE,
    )
    txt(slide, x, y + Inches(0.95), w, Inches(0.5), label, size=12, color=DARK, align=PP_ALIGN.CENTER)


def card(slide, x, y, w, h, title, lines, accent=PURPLE):
    rect(slide, x, y, w, h, PURPLE_BG, MSO_SHAPE.ROUNDED_RECTANGLE)
    rect(slide, x, y, Inches(0.12), h, accent, MSO_SHAPE.ROUNDED_RECTANGLE)
    txt(
        slide,
        x + Inches(0.3),
        y + Inches(0.18),
        w - Inches(0.45),
        Inches(0.5),
        title,
        size=16,
        color=PURPLE_DK,
        bold=True,
    )
    txt(
        slide, x + Inches(0.3), y + Inches(0.72), w - Inches(0.45), h - Inches(0.8), lines, size=13, color=DARK, space=4
    )


# =====================================================================
# SLIDE 1 — TITRE
# =====================================================================
s = prs.slides.add_slide(BLANK)
bg(s)
rect(s, 0, 0, EMU_W, Inches(0.25), PURPLE)
rect(s, 0, Inches(7.25), EMU_W, Inches(0.25), PURPLE)
# logos
y0 = Inches(0.5)
if logo("BANKOFAFRICA-LOGOO.png"):
    s.shapes.add_picture(logo("BANKOFAFRICA-LOGOO.png"), Inches(0.6), y0, height=Inches(0.9))
rx = Inches(12.7)
for lg in ["Faculte.png", "tamayouz.png"]:
    if logo(lg):
        pic = s.shapes.add_picture(logo(lg), rx - Inches(1.4), y0, height=Inches(1.0))
        rx -= Inches(1.6)
txt(
    s,
    Inches(1),
    Inches(1.7),
    Inches(11.3),
    Inches(0.9),
    ["UNIVERSITÉ IBN ZOHR  •  FACULTÉ DES SCIENCES  •  CENTRE D'EXCELLENCE IT"],
    size=14,
    color=PURPLE,
    bold=True,
    align=PP_ALIGN.CENTER,
)
txt(
    s,
    Inches(1),
    Inches(2.25),
    Inches(11.3),
    Inches(0.5),
    "Projet de Fin d'Études — Master d'Excellence en Analytique de Données et IA",
    size=13,
    color=GRAY,
    align=PP_ALIGN.CENTER,
    italic=True,
)
rect(s, Inches(2.5), Inches(2.95), Inches(8.3), Pt(3), PURPLE)
txt(
    s,
    Inches(0.9),
    Inches(3.2),
    Inches(11.5),
    Inches(1.8),
    [
        "Plateforme MLOps de Détection Proactive des Risques Psychosociaux",
        ("par Machine Learning & Assistance Conversationnelle (LLM)", {"size": 20, "color": PURPLE_LT, "bold": True}),
    ],
    size=27,
    color=PURPLE_DK,
    bold=True,
    align=PP_ALIGN.CENTER,
)
rect(s, Inches(2.5), Inches(4.95), Inches(8.3), Pt(3), PURPLE)
txt(
    s,
    Inches(1),
    Inches(5.15),
    Inches(11.3),
    Inches(0.5),
    [
        ("Présentée par : ", {"bold": True, "color": PURPLE_DK, "size": 16}),
    ],
    align=PP_ALIGN.CENTER,
)
txt(
    s,
    Inches(1),
    Inches(5.15),
    Inches(11.3),
    Inches(0.5),
    "Présentée par :  RSSAIM SANAA          Soutenue le : 01/07/2026",
    size=15,
    color=DARK,
    bold=True,
    align=PP_ALIGN.CENTER,
)
# jury
txt(
    s,
    Inches(1),
    Inches(5.75),
    Inches(11.3),
    Inches(0.35),
    "Devant le jury",
    size=13,
    color=PURPLE,
    bold=True,
    align=PP_ALIGN.CENTER,
)
txt(
    s,
    Inches(1),
    Inches(6.1),
    Inches(11.3),
    Inches(0.9),
    [
        "Pr. Youssef EL HABOUZ — Président       Pr. Yassine AIT LAHCEN — Encadrant",
        "Pr. Abdelilah ET TALBY — Examinateur",
    ],
    size=12,
    color=GRAY,
    align=PP_ALIGN.CENTER,
    space=3,
)
notes(
    s,
    "Bonjour, je suis Sanaa RSSAIM. Je vous presente mon PFE realise a Bank of Africa : "
    "une plateforme MLOps de detection proactive des risques psychosociaux. Duree ~20 min.",
)

# =====================================================================
# SLIDE 2 — PLAN
# =====================================================================
s = new(
    "Plan de la présentation",
    kicker="Sommaire",
    note="Annoncer le fil : contexte -> conception -> ML/MLOps -> realisation -> resultats.",
)
plan = [
    "Contexte, problématique & objectifs",
    "Cadre théorique des RPS (modèles cliniques)",
    "Architecture de la plateforme MLOps",
    "Données, feature engineering & modélisation ML",
    "Entraînement, Champion/Challenger & réentraînement Airflow",
    "Scoring, explicabilité & tableau de bord",
    "Assistant conversationnel (text-to-SQL / LLM)",
    "Résultats, conclusion & perspectives",
]
for i, p in enumerate(plan):
    col = 0 if i < 4 else 1
    yy = Inches(1.9) + Inches(1.05) * (i % 4)
    xx = Inches(0.8) + Inches(6.2) * col
    rect(s, xx, yy, Inches(0.55), Inches(0.55), PURPLE, MSO_SHAPE.OVAL)
    txt(
        s,
        xx,
        yy,
        Inches(0.55),
        Inches(0.55),
        str(i + 1),
        size=18,
        color=WHITE,
        bold=True,
        align=PP_ALIGN.CENTER,
        anchor=MSO_ANCHOR.MIDDLE,
    )
    txt(s, xx + Inches(0.75), yy, Inches(5.2), Inches(0.7), p, size=15, color=DARK, anchor=MSO_ANCHOR.MIDDLE)

divider("Contexte & cadrage", "Pourquoi ce projet ?")

# =====================================================================
# SLIDE 3 — CONTEXTE & PROBLEMATIQUE
# =====================================================================
s = new(
    "Contexte & problématique",
    kicker="01 — Pourquoi ce projet ?",
    note="Sante mentale = enjeu majeur. Secteur bancaire expose. La banque est data-riche "
    "mais aveugle face aux RPS : gestion REACTIVE. D'ou le besoin d'une approche PREDICTIVE.",
)
bullets(
    s,
    [
        "La santé mentale au travail : un enjeu humain, légal et économique majeur.",
        ("Coût mondial : 1 000 milliards $/an de perte de productivité (OMS).", 1),
        "Le secteur bancaire est particulièrement exposé (pression commerciale, objectifs).",
        "Bank of Africa : organisation riche en données RH… mais aveugle face aux RPS.",
        ("Les outils existants sont descriptifs et réactifs : ils agissent trop tard.", 1),
    ],
    y=Inches(1.8),
    w=Inches(7.3),
)
card(
    s,
    Inches(8.4),
    Inches(1.9),
    Inches(4.4),
    Inches(2.0),
    "Problématique",
    [
        "Comment passer d'une gestion RÉACTIVE des RPS à une démarche "
        "PRÉDICTIVE et PRÉVENTIVE, fondée sur les données RH déjà disponibles ?"
    ],
)
card(
    s,
    Inches(8.4),
    Inches(4.1),
    Inches(4.4),
    Inches(1.7),
    "Le paradoxe data-riche",
    [
        "Un patrimoine de données RH considérable, mais sans couche analytique "
        "prédictive : la valeur reste inexploitée."
    ],
    accent=PURPLE_LT,
)

# =====================================================================
# SLIDE 4 — OBJECTIFS
# =====================================================================
s = new(
    "Objectifs du projet",
    kicker="01 — Objectifs",
    note="5 objectifs : ingerer, predire (2 cibles), expliquer, industrialiser MLOps, restituer.",
)
objs = [
    ("Ingérer", "Automatiser l'ingestion des données RH (HR Access → PostgreSQL)."),
    ("Prédire", "Détecter les employés à risque via 2 modèles ML complémentaires."),
    ("Expliquer", "Justifier chaque prédiction en langage RH (explicabilité)."),
    ("Industrialiser", "Cycle de vie MLOps complet : Airflow, MLflow, Docker."),
    ("Restituer", "Tableau de bord, alertes e-mail & assistant conversationnel."),
]
for i, (t, d) in enumerate(objs):
    yy = Inches(1.85) + Inches(1.0) * i
    rect(s, Inches(0.8), yy, Inches(2.6), Inches(0.8), PURPLE, MSO_SHAPE.ROUNDED_RECTANGLE)
    txt(
        s,
        Inches(0.8),
        yy,
        Inches(2.6),
        Inches(0.8),
        t,
        size=16,
        color=WHITE,
        bold=True,
        align=PP_ALIGN.CENTER,
        anchor=MSO_ANCHOR.MIDDLE,
    )
    txt(s, Inches(3.7), yy, Inches(9), Inches(0.8), d, size=15, color=DARK, anchor=MSO_ANCHOR.MIDDLE)

# =====================================================================
# SLIDE — METHODOLOGIE & PLANNING (GANTT)
# =====================================================================
s = new(
    "Méthodologie & planning",
    kicker="Conduite de projet",
    note="Approche Agile iterative, 107 jours (fev->juin 2026). Mini-Gantt des grandes phases.",
)
txt(
    s,
    Inches(0.7),
    Inches(1.6),
    Inches(12),
    Inches(0.4),
    "Approche Agile itérative — 107 jours (02/02 → 30/06/2026)",
    size=15,
    color=PURPLE_DK,
    bold=True,
)
gx, gw, span = Inches(4.6), Inches(8.0), 150.0
# ticks de mois
for day, m in [(0, "Fév"), (27, "Mar"), (58, "Avr"), (88, "Mai"), (119, "Juin")]:
    xx = gx + int(gw * day / span)
    txt(s, xx - Inches(0.3), Inches(2.05), Inches(0.8), Inches(0.3), m, size=10, color=GRAY, align=PP_ALIGN.CENTER)
gantt = [
    ("Expression des besoins", 0, 6),
    ("Exploration des données", 8, 8),
    ("Conception (archi & modélisation)", 21, 7),
    ("Préparation données (ETL & FE)", 31, 15),
    ("Modélisation & entraînement IA", 52, 12),
    ("Évaluation & sélection du modèle", 70, 4),
    ("Industrialisation MLOps", 77, 12),
    ("Dashboard & alertes", 77, 10),
    ("Recette & tests", 93, 6),
    ("Rédaction & soutenance", 100, 50),
]
top, rowh = Inches(2.4), Inches(0.42)
for i, (name, st, du) in enumerate(gantt):
    yy = top + rowh * i
    txt(s, Inches(0.6), yy, Inches(3.9), rowh, name, size=11, color=DARK, anchor=MSO_ANCHOR.MIDDLE)
    bx = gx + int(gw * st / span)
    bw = max(int(gw * du / span), Inches(0.12))
    rect(s, bx, yy + Inches(0.06), bw, Inches(0.28), PURPLE if i % 2 == 0 else PURPLE_LT, MSO_SHAPE.ROUNDED_RECTANGLE)

# =====================================================================
# SLIDE 5 — CADRE THEORIQUE RPS
# =====================================================================
s = new(
    "Cadre théorique : ancrage clinique",
    kicker="02 — Science des RPS",
    note="Originalite : les variables ne sont pas choisies au hasard, elles derivent de modeles "
    "cliniques reconnus. C'est ce qui rend le modele credible et explicable.",
)
txt(
    s,
    Inches(0.7),
    Inches(1.7),
    Inches(12),
    Inches(0.5),
    "Chaque indicateur comportemental est dérivé d'un modèle clinique reconnu :",
    size=16,
    color=DARK,
    bold=True,
)
models = [
    ("Karasek", "Demande / latitude\n(tension au travail)"),
    ("Siegrist — ERI", "Déséquilibre\neffort / récompense"),
    ("Maslach — MBI", "Épuisement\nprofessionnel"),
    ("Bakker — JD-R", "Demandes /\nressources"),
    ("INRS", "6 axes\nde risque RPS"),
]
for i, (t, d) in enumerate(models):
    xx = Inches(0.7) + Inches(2.45) * i
    card(s, xx, Inches(2.4), Inches(2.25), Inches(2.2), t, [d], accent=PURPLE if i % 2 == 0 else PURPLE_LT)
txt(
    s,
    Inches(0.7),
    Inches(5.0),
    Inches(12),
    Inches(0.6),
    "→ 88 variables comportementales + 3 scores composites (stress, désengagement, instabilité).",
    size=16,
    color=PURPLE_DK,
    bold=True,
)

divider("Conception & réalisation", "De l'architecture au déploiement")

# =====================================================================
# SLIDE 6 — ARCHITECTURE GLOBALE
# =====================================================================
s = new(
    "Architecture MLOps de la plateforme",
    kicker="03 — Conception",
    note="Architecture microservices conteneurisee. Chaque service un role. Tout sous Docker Compose.",
)
stack = [
    ("PostgreSQL", "Base de données"),
    ("Apache Airflow", "Orchestration"),
    ("MLflow", "Suivi des modèles"),
    ("MinIO (S3)", "Stockage artefacts"),
    ("Streamlit", "Tableau de bord"),
    ("Docker", "Conteneurisation"),
]
for i, (t, d) in enumerate(stack):
    xx = Inches(0.8) + Inches(4.1) * (i % 3)
    yy = Inches(2.0) + Inches(1.7) * (i // 3)
    card(s, xx, yy, Inches(3.8), Inches(1.4), t, [d], accent=PURPLE if i % 2 == 0 else PURPLE_LT)
txt(
    s,
    Inches(0.8),
    Inches(5.6),
    Inches(12),
    Inches(0.6),
    "Architecture microservices, 100 % conteneurisée et reproductible (Docker Compose).",
    size=15,
    color=PURPLE_DK,
    bold=True,
)

# =====================================================================
# SLIDE — OUTILS & TECHNOLOGIES
# =====================================================================
s = new(
    "Outils & technologies",
    kicker="Environnement de travail",
    note="Langages et outils utilises : Python pour data/ML, SQL, ecosysteme MLOps, conteneurisation.",
)
groups = [
    ("Langages", ["Python", "SQL", "Bash"]),
    ("Data & Machine Learning", ["Pandas / NumPy", "Scikit-learn", "XGBoost / LightGBM", "SMOTE (imbalanced-learn)"]),
    ("MLOps & infrastructure", ["Apache Airflow", "MLflow", "MinIO (S3)", "Docker Compose"]),
    ("Données & interfaces", ["PostgreSQL", "Streamlit", "Jinja2 (e-mails)", "LLM (text-to-SQL)"]),
]
for i, (t, items) in enumerate(groups):
    xx = Inches(0.8) + Inches(6.2) * (i % 2)
    yy = Inches(1.95) + Inches(2.45) * (i // 2)
    card(
        s, xx, yy, Inches(5.7), Inches(2.15), t, ["•  " + x for x in items], accent=PURPLE if i % 2 == 0 else PURPLE_LT
    )

# =====================================================================
# SLIDE 7 — PIPELINE / DAG AIRFLOW
# =====================================================================
s = new(
    "Pipeline mensuel : DAG Airflow dual",
    kicker="03 — Orchestration",
    note="Cle anti-leakage : Phase A predit avec le champion EN PLACE ; Phase B reentraine en "
    "parallele ; le nouveau modele n'est promu qu'au cycle suivant.",
)
card(
    s,
    Inches(0.8),
    Inches(1.9),
    Inches(5.7),
    Inches(2.4),
    "Phase A — Prédiction",
    [
        "Modèle champion EN PLACE (cycle précédent)",
        "Scoring des 4 245 employés actifs",
        "→ Niveaux de risque + alertes e-mail",
    ],
    accent=PURPLE,
)
card(
    s,
    Inches(6.8),
    Inches(1.9),
    Inches(5.7),
    Inches(2.4),
    "Phase B — Réentraînement (parallèle)",
    ["Preprocess + SMOTE + RAG-MLflow", "10 modèles × 2 cibles entraînés", "→ Meilleur candidat = Challenger"],
    accent=PURPLE_LT,
)
rect(s, Inches(0.8), Inches(4.7), Inches(11.7), Inches(1.1), PURPLE_BG, MSO_SHAPE.ROUNDED_RECTANGLE)
txt(
    s,
    Inches(1.1),
    Inches(4.7),
    Inches(11.2),
    Inches(1.1),
    [
        ("Principe anti-data-leakage : ", {"bold": True, "color": PURPLE_DK, "size": 16}),
        (
            "le nouveau modèle n'est jamais déployé immédiatement — il devient Champion seulement au cycle suivant.",
            {"size": 15, "color": DARK},
        ),
    ],
    anchor=MSO_ANCHOR.MIDDLE,
)

# =====================================================================
# SLIDE 8 — MODELE DE DONNEES
# =====================================================================
s = new(
    "Modèle de données : 15 tables",
    kicker="04 — Données",
    note="Entite centrale = employe. 11 tables metier liees par matricule + 3 tables techniques.",
)
kpi(s, Inches(0.8), Inches(2.0), Inches(2.7), "15", "tables PostgreSQL")
kpi(s, Inches(3.7), Inches(2.0), Inches(2.7), "11", "tables métier (FK)")
kpi(s, Inches(6.6), Inches(2.0), Inches(2.7), "3", "tables techniques")
kpi(s, Inches(9.5), Inches(2.0), Inches(2.7), "1", "entité centrale")
bullets(
    s,
    [
        "Entité centrale : employes (clé matricule).",
        "Tables métier : absences, congés, évaluations, formations, missions, mobilités, "
        "diplômes, pointage, sanctions, historique responsable, prédictions.",
        "Tables techniques : model_champions, alerts_log, pipeline_runs.",
        "Intégrité & idempotence garanties (ON CONFLICT DO NOTHING).",
    ],
    y=Inches(3.9),
    w=Inches(12),
    gap=8,
)

# =====================================================================
# SLIDE — LABELLISATION DE LA CIBLE PSY
# =====================================================================
s = new(
    "Le défi : labelliser le départ psychosocial",
    kicker="04 — Variable cible",
    note="Probleme central du projet : le motif administratif ne dit pas si un depart est PSY. "
    "Solution = weak supervision (Snorkel) : labeling functions basees sur les signaux cliniques.",
)
card(
    s,
    Inches(0.8),
    Inches(1.9),
    Inches(5.7),
    Inches(2.3),
    "Le problème",
    [
        "Les données RH enregistrent le motif administratif (démission, retraite…), "
        "mais PAS si le départ découle d'un mal-être psychosocial.",
        "→ Aucune étiquette directe disponible.",
    ],
    accent=PURPLE,
)
card(
    s,
    Inches(6.8),
    Inches(1.9),
    Inches(5.7),
    Inches(2.3),
    "La solution : weak supervision",
    [
        "Labeling functions (paradigme Snorkel) : règles heuristiques ancrées dans les modèles cliniques.",
        "Un départ est PSY s'il s'accompagne de signaux cohérents observés avant le départ.",
    ],
    accent=PURPLE_LT,
)
txt(
    s,
    Inches(0.8),
    Inches(4.45),
    Inches(12),
    Inches(0.4),
    "Signaux comportementaux retenus (période précédant le départ) :",
    size=15,
    color=PURPLE_DK,
    bold=True,
)
sigs = [
    "Hausse des absences maladie (certificat psychiatrique)",
    "Multiplication des retards / baisse d'assiduité",
    "Baisse du solde de congés (désengagement)",
    "Dégradation des évaluations managériales",
]
for i, sg in enumerate(sigs):
    xx = Inches(0.8) + Inches(6.2) * (i % 2)
    yy = Inches(4.95) + Inches(0.6) * (i // 2)
    rect(s, xx, yy, Inches(0.32), Inches(0.32), PURPLE_LT, MSO_SHAPE.OVAL)
    txt(
        s,
        xx + Inches(0.5),
        yy - Inches(0.03),
        Inches(5.5),
        Inches(0.45),
        sg,
        size=12,
        color=DARK,
        anchor=MSO_ANCHOR.MIDDLE,
    )
txt(
    s,
    Inches(0.8),
    Inches(6.25),
    Inches(12),
    Inches(0.5),
    "Taux de départs psychosociaux : 1,1 % (2021) → 5,7 % (2024) — tendance croissante.",
    size=13,
    color=GRAY,
    italic=True,
)

# =====================================================================
# SLIDE 9 — FEATURE ENGINEERING
# =====================================================================
s = new(
    "Feature engineering & scores composites",
    kicker="04 — Variables",
    note="88 variables comportementales -> 123 features apres encodage. 3 scores composites synthetiques.",
)
kpi(s, Inches(0.8), Inches(1.95), Inches(2.9), "88", "variables comportementales")
kpi(s, Inches(3.9), Inches(1.95), Inches(2.9), "123", "features (après encodage)")
kpi(s, Inches(7.0), Inches(1.95), Inches(2.9), "3", "scores composites")
card(
    s,
    Inches(0.8),
    Inches(3.7),
    Inches(3.8),
    Inches(2.1),
    "Score de stress",
    ["Tendance des absences, certificats psy, retards, dégradation des notes (Karasek, Maslach)."],
)
card(
    s,
    Inches(4.8),
    Inches(3.7),
    Inches(3.8),
    Inches(2.1),
    "Score de désengagement",
    ["Absence de formation, peu de missions, congés bas (modèle JD-R de Bakker)."],
    accent=PURPLE_LT,
)
card(
    s,
    Inches(8.8),
    Inches(3.7),
    Inches(3.8),
    Inches(2.1),
    "Score d'instabilité",
    ["Changements de grade, taux d'absences irrégulières (cadre INRS)."],
)

# =====================================================================
# SLIDE 10 — LES DEUX CIBLES
# =====================================================================
s = new(
    "Deux cibles complémentaires",
    kicker="04 — Modélisation",
    note="Choix methodologique cle : distinguer le depart global du depart PSY. Evite les fausses alertes.",
)
card(
    s,
    Inches(0.8),
    Inches(2.0),
    Inches(5.7),
    Inches(3.2),
    "Attrition",
    [
        "Probabilité de départ, toutes causes confondues.",
        "",
        "Rôle : indicateur de turnover & garde-fou.",
        "",
        "Un départ peut être positif (promotion externe) → pas forcément une souffrance.",
    ],
    accent=PURPLE,
)
card(
    s,
    Inches(6.8),
    Inches(2.0),
    Inches(5.7),
    Inches(3.2),
    "Attrition_PSY",
    [
        "Probabilité de départ lié à un risque psychosocial.",
        "",
        "Rôle : cible préventive prioritaire.",
        "",
        "Identifie précisément les situations nécessitant une intervention RH.",
    ],
    accent=PURPLE_LT,
)

# =====================================================================
# SLIDE 11 — ENTRAINEMENT & RESULTATS
# =====================================================================
s = new(
    "Entraînement & résultats",
    kicker="05 — Machine Learning",
    note="10 algos en competition par cible. Champions : GradBoosting (Attrition) et RandomForest (PSY). "
    "Performances realistes (AUC 0.94-0.98), sous le seuil de sur-apprentissage 0.99.",
)
txt(
    s,
    Inches(0.7),
    Inches(1.7),
    Inches(12),
    Inches(0.5),
    "10 algorithmes en compétition par cible, sélection automatique au sens de l'AUC :",
    size=16,
    color=DARK,
    bold=True,
)
# mini-tableau resultats
rows = [
    ["Cible", "Champion", "AUC", "KS", "F1"],
    ["Attrition", "GradBoosting", "0,945", "0,763", "0,805"],
    ["Attrition_PSY", "RandomForest", "0,979", "0,885", "—"],
]
tx, ty, cw = Inches(0.8), Inches(2.35), [Inches(2.7), Inches(3.0), Inches(1.6), Inches(1.6), Inches(1.6)]
for ri, row in enumerate(rows):
    cx = tx
    for ci, cell in enumerate(row):
        fill = PURPLE if ri == 0 else (PURPLE_BG if ri % 2 else WHITE)
        rect(s, cx, ty + Inches(0.55) * ri, cw[ci], Inches(0.55), fill, line=PURPLE_LT)
        txt(
            s,
            cx,
            ty + Inches(0.55) * ri,
            cw[ci],
            Inches(0.55),
            cell,
            size=14,
            color=WHITE if ri == 0 else DARK,
            bold=(ri == 0 or ci <= 1),
            align=PP_ALIGN.CENTER,
            anchor=MSO_ANCHOR.MIDDLE,
        )
        cx += cw[ci]
bullets(
    s,
    [
        "Performances réalistes (AUC 0,94–0,98), sous le seuil de sur-apprentissage (0,99).",
        "La cible PSY (4,2 % de positifs) est un problème d'événement rare → traité par scoring relatif.",
    ],
    y=Inches(4.5),
    w=Inches(12),
    gap=8,
    size=16,
)

# =====================================================================
# SLIDE 12 — CHAMPION/CHALLENGER & REENTRAINEMENT
# =====================================================================
s = new(
    "Champion / Challenger & MLflow",
    kicker="05 — MLOps",
    note="Amelioration continue automatisee. Garde-fou anti-overfit (AUC>0.99 = suspect). "
    "RAG-MLflow recupere les meilleurs hyperparametres passes. Tout trace dans MLflow + MinIO.",
)
bullets(
    s,
    [
        "Comparaison automatique candidat vs champion en place (AUC).",
        "Garde-fou anti-sur-apprentissage : un modèle avec AUC > 0,99 est jugé suspect et écarté.",
        "RAG-MLflow : récupération des meilleurs hyperparamètres des cycles passés.",
        "Traçabilité complète : paramètres, 9 métriques, artefacts (modèles dans MinIO).",
        "Model Registry : transition Challenger → Champion → Archivé.",
    ],
    y=Inches(1.9),
    w=Inches(12),
    gap=12,
    size=18,
)

# =====================================================================
# SLIDE 13 — SCORING & EXPLICABILITE
# =====================================================================
s = new(
    "Scoring & explicabilité RH",
    kicker="06 — Restitution",
    note="3 etapes : seuils absolus -> si trop bas, fallback percentile -> recalibrage 0-100. "
    "Puis compute_causes_rh genere les facteurs en langage RH.",
)
steps = [
    ("1. Classement", "Seuils absolus, sinon fallback par percentile (top 1 % Critique…)."),
    ("2. Recalibrage", "Scores remappés en bandes 0–100 interprétables par les RH."),
    ("3. Explication", "compute_causes_rh : facteurs de risque en langage métier, triés par impact."),
]
for i, (t, d) in enumerate(steps):
    yy = Inches(1.95) + Inches(1.35) * i
    card(s, Inches(0.8), yy, Inches(11.7), Inches(1.15), t, [d], accent=PURPLE if i % 2 == 0 else PURPLE_LT)
txt(
    s,
    Inches(0.8),
    Inches(6.05),
    Inches(12),
    Inches(0.5),
    "→ Chaque cas à risque est accompagné de ses 5 facteurs déclencheurs principaux.",
    size=15,
    color=PURPLE_DK,
    bold=True,
)

# =====================================================================
# SLIDE 14 — TABLEAU DE BORD
# =====================================================================
s = new(
    "Tableau de bord Streamlit",
    kicker="06 — Interface RH",
    note="Interface unique pour les RH : synthese, employes a risque, alertes, performance IA, "
    "suivi pipeline, configuration.",
)
pages = [
    "Synthèse globale",
    "Employés à risque",
    "Alertes & notifications",
    "Performance IA",
    "Suivi du pipeline",
    "Configuration & permissions",
]
for i, p in enumerate(pages):
    xx = Inches(0.8) + Inches(4.1) * (i % 3)
    yy = Inches(2.1) + Inches(1.6) * (i // 3)
    rect(s, xx, yy, Inches(3.8), Inches(1.2), PURPLE_BG, MSO_SHAPE.ROUNDED_RECTANGLE)
    rect(s, xx, yy, Inches(3.8), Inches(0.12), PURPLE)
    txt(
        s,
        xx,
        yy,
        Inches(3.8),
        Inches(1.2),
        p,
        size=16,
        color=PURPLE_DK,
        bold=True,
        align=PP_ALIGN.CENTER,
        anchor=MSO_ANCHOR.MIDDLE,
    )

# =====================================================================
# SLIDE 15 — ASSISTANT CONVERSATIONNEL
# =====================================================================
s = new(
    "Assistant conversationnel (text-to-SQL)",
    kicker="07 — Innovation GenAI",
    note="Valeur ajoutee : un LLM traduit une question RH en langage naturel en SQL, en lecture "
    "seule (securise). Permet aux RH d'interroger les donnees sans competence technique.",
)
bullets(
    s,
    [
        "Un LLM traduit une question en langage naturel en requête SQL (text-to-SQL).",
        "Architecture multi-fournisseurs (LLM interchangeable).",
        "Accès strictement en lecture seule → conception sécurisée.",
        "Permet aux RH d'interroger les données sans aucune compétence technique.",
    ],
    y=Inches(1.9),
    w=Inches(7.2),
    gap=12,
    size=18,
)
card(
    s,
    Inches(8.3),
    Inches(1.95),
    Inches(4.4),
    Inches(3.6),
    "Exemple",
    [
        "Question RH :",
        "« Combien d'employés Critiques au Réseau ce mois-ci ? »",
        "",
        "↓ LLM",
        "",
        "SELECT COUNT(*) FROM ... WHERE niveau_risque = 'Critique' ...",
        "",
        "→ Réponse en langage naturel.",
    ],
)

# =====================================================================
# SLIDE 16 — ALERTES
# =====================================================================
s = new(
    "Système d'alertes automatiques",
    kicker="06 — Action",
    note="3 types d'alertes e-mail (templates HTML Jinja2, charte BOA) + notification nouveau champion.",
)
alerts = [
    ("Alerte individuelle", "Un e-mail par cas Critique avec fiche détaillée."),
    ("Alerte département", "Si un département dépasse le seuil de taux de risque."),
    ("Top cas Élevés", "Les 20 cas Élevés les plus prioritaires."),
    ("Nouveau champion", "Notification automatique à chaque promotion de modèle."),
]
for i, (t, d) in enumerate(alerts):
    yy = Inches(1.95) + Inches(1.15) * i
    card(s, Inches(0.8), yy, Inches(11.7), Inches(0.95), t, [d], accent=PURPLE if i % 2 == 0 else PURPLE_LT)
txt(
    s,
    Inches(0.8),
    Inches(6.65),
    Inches(12),
    Inches(0.4),
    "Templates HTML Jinja2 respectant la charte graphique de Bank of Africa.",
    size=13,
    color=GRAY,
    italic=True,
)

divider("Résultats & bilan", "Impact, conclusion et perspectives")

# =====================================================================
# SLIDE 17 — RESULTATS POPULATION
# =====================================================================
s = new(
    "Résultats sur la population active",
    kicker="08 — Impact",
    note="Applique aux 4245 actifs : repartition coherente. Disparite forte Reseau (9.4%) vs Siege (0.8%), "
    "conforme a la litterature -> oriente la prevention.",
)
kpi(s, Inches(0.8), Inches(1.95), Inches(2.7), "4 245", "employés actifs")
kpi(s, Inches(3.7), Inches(1.95), Inches(2.7), "48", "cas Critiques")
kpi(s, Inches(6.6), Inches(1.95), Inches(2.7), "169", "cas Élevés")
kpi(s, Inches(9.5), Inches(1.95), Inches(2.7), "352", "cas Modérés")
card(
    s,
    Inches(0.8),
    Inches(3.8),
    Inches(5.7),
    Inches(2.0),
    "Disparité Siège / Réseau",
    [
        "Réseau : ~9,4 % à risque (pression commerciale).",
        "Siège : ~0,8 % à risque.",
        "→ Conforme à la littérature RPS bancaire.",
    ],
    accent=PURPLE,
)
card(
    s,
    Inches(6.8),
    Inches(3.8),
    Inches(5.7),
    Inches(2.0),
    "Facteurs dominants",
    ["Surcharge horaire, déséquilibre effort/reconnaissance, " "dégradation de la note N+1, instabilité managériale."],
    accent=PURPLE_LT,
)

# =====================================================================
# SLIDE — SYNTHESE DES REALISATIONS
# =====================================================================
s = new(
    "Synthèse des réalisations",
    kicker="08 — Ce qui a été livré",
    note="Recapitulatif concret de TOUT le travail realise, pour valoriser l'effort fourni.",
)
deliv = [
    ("Pipeline ETL", "Ingestion automatisée HR Access → PostgreSQL, idempotente (15 tables)."),
    ("Labellisation", "Construction de la cible PSY par weak supervision (labeling functions)."),
    ("Feature engineering", "88 variables + 3 scores composites ancrés cliniquement (123 features)."),
    ("Modélisation IA", "10 algorithmes testés × 2 cibles, champions évalués sur 9 métriques."),
    ("Industrialisation MLOps", "DAG Airflow dual, MLflow, MinIO, Champion/Challenger, RAG."),
    ("Restitution", "Dashboard Streamlit + alertes e-mail + assistant text-to-SQL (LLM)."),
    ("Déploiement", "Plateforme 100 % conteneurisée et reproductible (Docker Compose)."),
]
for i, (t, d) in enumerate(deliv):
    yy = Inches(1.75) + Inches(0.73) * i
    rect(s, Inches(0.8), yy + Inches(0.08), Inches(0.32), Inches(0.32), PURPLE, MSO_SHAPE.OVAL)
    txt(
        s,
        Inches(0.8),
        yy + Inches(0.08),
        Inches(0.32),
        Inches(0.32),
        "✓",
        size=13,
        color=WHITE,
        bold=True,
        align=PP_ALIGN.CENTER,
        anchor=MSO_ANCHOR.MIDDLE,
    )
    txt(s, Inches(1.35), yy, Inches(3.5), Inches(0.6), t, size=15, color=PURPLE_DK, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    txt(s, Inches(4.9), yy, Inches(7.8), Inches(0.6), d, size=13, color=DARK, anchor=MSO_ANCHOR.MIDDLE)

# =====================================================================
# SLIDE 18 — CONCLUSION & PERSPECTIVES
# =====================================================================
s = new(
    "Conclusion & perspectives",
    kicker="08 — Bilan",
    note="Bilan : plateforme MLOps complete, de la donnee a la prevention. Perspectives : "
    "feedback RH, drift monitoring, deep learning, deploiement multi-filiales.",
)
card(
    s,
    Inches(0.8),
    Inches(1.9),
    Inches(5.7),
    Inches(3.6),
    "Réalisations",
    [
        "Pipeline ETL + 2 modèles ML performants (AUC > 0,90).",
        "Cycle de vie industrialisé (Airflow, MLflow, Docker).",
        "Explicabilité RH + alertes automatiques.",
        "Assistant conversationnel text-to-SQL (LLM).",
        "Approche réactive → préventive, fondée sur les données.",
    ],
    accent=PURPLE,
)
card(
    s,
    Inches(6.8),
    Inches(1.9),
    Inches(5.7),
    Inches(3.6),
    "Perspectives",
    [
        "Boucle de feedback RH (validation des cas).",
        "Monitoring du drift en production.",
        "Modèles de deep learning sur séries temporelles.",
        "Déploiement multi-filiales du Groupe.",
        "Intégration directe à HR Access (temps réel).",
    ],
    accent=PURPLE_LT,
)

# =====================================================================
# SLIDE 19 — MERCI
# =====================================================================
s = prs.slides.add_slide(BLANK)
bg(s, PURPLE)
rect(s, 0, Inches(3.0), EMU_W, Inches(1.6), PURPLE_DK)
txt(
    s,
    Inches(1),
    Inches(3.05),
    Inches(11.3),
    Inches(1.5),
    "Merci de votre attention",
    size=44,
    color=WHITE,
    bold=True,
    align=PP_ALIGN.CENTER,
    anchor=MSO_ANCHOR.MIDDLE,
)
txt(
    s,
    Inches(1),
    Inches(4.8),
    Inches(11.3),
    Inches(0.8),
    "Place à vos questions",
    size=22,
    color=PURPLE_BG,
    align=PP_ALIGN.CENTER,
)
txt(
    s,
    Inches(1),
    Inches(6.4),
    Inches(11.3),
    Inches(0.5),
    "RSSAIM SANAA — PFE 2025/2026 — Université Ibn Zohr × Bank of Africa",
    size=13,
    color=PURPLE_BG2,
    align=PP_ALIGN.CENTER,
)
notes(s, "Merci. Je reste a votre disposition pour vos questions.")

import sys

out = sys.argv[1] if len(sys.argv) > 1 else "Soutenance_PFE_RPS_BOA_DESIGN.pptx"
prs.save(out)
print("OK ->", out, "|", len(prs.slides._sldIdLst), "slides")
