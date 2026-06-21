# -*- coding: utf-8 -*-
"""Presentation PFE RPS BOA - meme design (banner violet) + contenu de chaque slide."""
import os
import sys

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

# ---------- Palette (identique au design existant) ----------
BANNER = RGBColor(0x8E, 0x1C, 0xD6)  # violet vif du bandeau
VIOLET = RGBColor(0x70, 0x30, 0xA0)  # violet titre
VIO_LT = RGBColor(0xB2, 0x66, 0xE8)  # violet clair (onglet actif)
VIO_BG = RGBColor(0xF3, 0xEA, 0xFB)  # fond carte
GRAYTAB = RGBColor(0xC9, 0xC9, 0xC9)  # onglet inactif
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
DARK = RGBColor(0x2B, 0x2B, 0x2B)
GRAY = RGBColor(0x70, 0x70, 0x70)
FONT = "Segoe UI"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
W, H = Inches(13.333), Inches(7.5)


def logo(n):
    p = os.path.join("images", n)
    return p if os.path.exists(p) else None


def bg(s, c=WHITE):
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = c


def rect(s, x, y, w, h, color, shape=MSO_SHAPE.RECTANGLE, line=None, shadow=False):
    sp = s.shapes.add_shape(shape, x, y, w, h)
    sp.fill.solid()
    sp.fill.fore_color.rgb = color
    if line is None:
        sp.line.fill.background()
    else:
        sp.line.color.rgb = line
        sp.line.width = Pt(1)
    sp.shadow.inherit = shadow
    return sp


def txt(
    s,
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
    italic=False,
    space=6,
):
    tb = s.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    if isinstance(lines, str):
        lines = [lines]
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space)
        text, kw = ln if isinstance(ln, tuple) else (ln, {})
        r = p.add_run()
        r.text = text
        f = r.font
        f.size = Pt(kw.get("size", size))
        f.bold = kw.get("bold", bold)
        f.italic = kw.get("italic", italic)
        f.name = FONT
        f.color.rgb = kw.get("color", color)
    return tb


_n = [0]


def banner(title, subtitle=None):
    """Bandeau violet arrondi en haut (style identique au deck existant)."""
    s = prs.slides.add_slide(BLANK)
    bg(s)
    _n[0] += 1
    h = Inches(0.95) if not subtitle else Inches(1.15)
    b = rect(s, Inches(0.15), Inches(0.12), Inches(13.03), h, BANNER, MSO_SHAPE.ROUNDED_RECTANGLE, shadow=True)
    ty = Inches(0.18) if subtitle else Inches(0.12)
    txt(
        s,
        Inches(0.3),
        ty,
        Inches(12.7),
        Inches(0.7),
        title,
        size=26,
        color=WHITE,
        bold=True,
        align=PP_ALIGN.CENTER,
        anchor=MSO_ANCHOR.MIDDLE,
    )
    if subtitle:
        txt(
            s,
            Inches(0.3),
            Inches(0.75),
            Inches(12.7),
            Inches(0.4),
            subtitle,
            size=14,
            color=WHITE,
            align=PP_ALIGN.CENTER,
        )
    txt(s, Inches(12.5), Inches(7.05), Inches(0.7), Inches(0.4), str(_n[0]), size=12, color=GRAY, align=PP_ALIGN.RIGHT)
    return s


def tabs(s, active, y=Inches(1.35)):
    labels = ["Problématique", "Solution", "Objectif de Projet", "Cibles du Projet"]
    wseg = Inches(2.9)
    gap = Inches(0.35)
    x = Inches(0.7)
    for i, lab in enumerate(labels):
        col = VIO_LT if i == active else GRAYTAB
        rect(s, x, y, wseg, Inches(0.6), col, MSO_SHAPE.ROUNDED_RECTANGLE, shadow=True)
        txt(
            s,
            x,
            y,
            wseg,
            Inches(0.6),
            lab,
            size=14,
            color=(DARK),
            bold=True,
            align=PP_ALIGN.CENTER,
            anchor=MSO_ANCHOR.MIDDLE,
        )
        x += wseg + gap


def card(s, x, y, w, h, title, lines, accent=VIOLET, tsize=15, lsize=12.5):
    rect(s, x, y, w, h, VIO_BG, MSO_SHAPE.ROUNDED_RECTANGLE)
    rect(s, x, y, Inches(0.12), h, accent, MSO_SHAPE.ROUNDED_RECTANGLE)
    txt(s, x + Inches(0.3), y + Inches(0.15), w - Inches(0.45), Inches(0.5), title, size=tsize, color=VIOLET, bold=True)
    txt(s, x + Inches(0.3), y + Inches(0.7), w - Inches(0.45), h - Inches(0.8), lines, size=lsize, color=DARK, space=4)


def kpi(s, x, y, w, val, lab, h=Inches(1.5)):
    rect(s, x, y, w, h, VIO_BG, MSO_SHAPE.ROUNDED_RECTANGLE)
    txt(
        s,
        x,
        y + Inches(0.18),
        w,
        Inches(0.75),
        val,
        size=30,
        color=VIOLET,
        bold=True,
        align=PP_ALIGN.CENTER,
        anchor=MSO_ANCHOR.MIDDLE,
    )
    txt(s, x, y + Inches(0.95), w, Inches(0.5), lab, size=12, color=DARK, align=PP_ALIGN.CENTER)


def bullets(s, items, x=Inches(0.7), y=Inches(1.7), w=Inches(12), size=16, gap=9):
    tb = s.shapes.add_textbox(x, y, w, Inches(5))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, it in enumerate(items):
        text, lvl = it if isinstance(it, tuple) else (it, 0)
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(gap)
        p.level = lvl
        r1 = p.add_run()
        r1.text = "▸  " if lvl == 0 else "•   "
        r1.font.color.rgb = VIOLET if lvl == 0 else VIO_LT
        r1.font.bold = True
        r1.font.size = Pt(size)
        r1.font.name = FONT
        r2 = p.add_run()
        r2.text = text
        r2.font.size = Pt(size if lvl == 0 else size - 2)
        r2.font.color.rgb = DARK
        r2.font.name = FONT
    return tb


def minitable(s, rows, x, y, cw, rh=Inches(0.5), fs=13):
    for ri, row in enumerate(rows):
        cx = x
        for ci, cell in enumerate(row):
            fill = BANNER if ri == 0 else (VIO_BG if ri % 2 else WHITE)
            rect(s, cx, y + rh * ri, cw[ci], rh, fill, line=VIO_LT)
            txt(
                s,
                cx,
                y + rh * ri,
                cw[ci],
                rh,
                cell,
                size=fs,
                color=WHITE if ri == 0 else DARK,
                bold=(ri == 0 or ci <= 1),
                align=PP_ALIGN.CENTER,
                anchor=MSO_ANCHOR.MIDDLE,
            )
            cx += cw[ci]


# =====================================================================
# 1 — PAGE DE TITRE
# =====================================================================
s = prs.slides.add_slide(BLANK)
bg(s)
y0 = Inches(0.4)
if logo("BANKOFAFRICA-LOGOO.png"):
    s.shapes.add_picture(logo("BANKOFAFRICA-LOGOO.png"), Inches(0.5), y0, height=Inches(0.8))
if logo("tamayouz.png"):
    s.shapes.add_picture(logo("tamayouz.png"), Inches(6.1), Inches(0.3), height=Inches(1.0))
if logo("Faculte.png"):
    s.shapes.add_picture(logo("Faculte.png"), Inches(11.6), y0, height=Inches(0.9))
txt(
    s,
    Inches(1),
    Inches(1.5),
    Inches(11.3),
    Inches(1.2),
    [
        ("UNIVERSITÉ IBN ZOHR", {"size": 20, "bold": True, "color": VIOLET}),
        ("FACULTÉ DES SCIENCES — CENTRE D'EXCELLENCE IT", {"size": 15, "bold": True, "color": VIOLET}),
        ("PROJET DE FIN D'ÉTUDE (PFE)", {"size": 15, "bold": True, "color": DARK}),
        (
            "Master d'Excellence en Analytique de Données et Intelligence Artificielle",
            {"size": 12, "color": GRAY, "italic": True},
        ),
    ],
    align=PP_ALIGN.CENTER,
    space=3,
)
rect(s, Inches(0.7), Inches(3.25), Inches(11.93), Inches(1.5), VIO_LT, MSO_SHAPE.ROUNDED_RECTANGLE, shadow=True)
txt(
    s,
    Inches(0.9),
    Inches(3.3),
    Inches(11.5),
    Inches(1.4),
    [
        "Conception et Déploiement d'une Plateforme MLOps de Détection Proactive des Risques Psychosociaux",
        ("par Machine Learning et d'Assistance Conversationnelle Intelligente fondée sur un LLM", {"size": 16}),
    ],
    size=20,
    color=WHITE,
    bold=True,
    align=PP_ALIGN.CENTER,
    anchor=MSO_ANCHOR.MIDDLE,
)
txt(
    s,
    Inches(1),
    Inches(5.0),
    Inches(11.3),
    Inches(0.5),
    "Réalisé par : RSSAIM SANAA          Soutenue le : 01/07/2026",
    size=15,
    color=DARK,
    bold=True,
    align=PP_ALIGN.CENTER,
)
txt(
    s,
    Inches(0.7),
    Inches(5.7),
    Inches(6),
    Inches(1.2),
    [
        ("Devant le jury :", {"bold": True, "color": VIOLET, "size": 13}),
        "Pr. AIT LAHCEN Yassine",
        "Pr. Abdelilah ET TALBY",
        "Pr. Youssef EL HABOUZ",
    ],
    size=12,
    color=DARK,
    space=2,
)
txt(
    s,
    Inches(7.4),
    Inches(5.7),
    Inches(5.5),
    Inches(1.2),
    [
        ("Encadrant pédagogique : ", {"bold": True, "color": VIOLET, "size": 13}),
        "M. AIT LAHCEN Yassine",
        ("Encadrant professionnel : ", {"bold": True, "color": VIOLET, "size": 13}),
        "M. MIHFAD Nabil",
    ],
    size=12,
    color=DARK,
    space=2,
)
txt(
    s,
    Inches(1),
    Inches(7.0),
    Inches(11.3),
    Inches(0.4),
    "Année universitaire 2025/2026",
    size=12,
    color=VIOLET,
    bold=True,
    align=PP_ALIGN.CENTER,
)

# =====================================================================
# 2 — PLAN
# =====================================================================
s = banner("Plan de la présentation")
plan = [
    "Contexte, problématique & objectifs",
    "Cadre théorique des RPS (modèles cliniques)",
    "Architecture de la plateforme MLOps",
    "Données, feature engineering & modélisation",
    "Entraînement, Champion/Challenger & MLflow",
    "Scoring, explicabilité & tableau de bord",
    "Assistant conversationnel (text-to-SQL / LLM)",
    "Résultats, conclusion & perspectives",
]
for i, p in enumerate(plan):
    col = i // 4
    yy = Inches(1.7) + Inches(1.25) * (i % 4)
    xx = Inches(0.8) + Inches(6.3) * col
    rect(s, xx, yy, Inches(0.6), Inches(0.6), BANNER, MSO_SHAPE.OVAL, shadow=True)
    txt(
        s,
        xx,
        yy,
        Inches(0.6),
        Inches(0.6),
        str(i + 1),
        size=18,
        color=WHITE,
        bold=True,
        align=PP_ALIGN.CENTER,
        anchor=MSO_ANCHOR.MIDDLE,
    )
    txt(s, xx + Inches(0.8), yy, Inches(5.2), Inches(0.7), p, size=14, color=DARK, anchor=MSO_ANCHOR.MIDDLE)

# =====================================================================
# 3 — INTRODUCTION : santé mentale
# =====================================================================
s = banner("Santé mentale au travail : un enjeu majeur")
txt(
    s,
    Inches(0.7),
    Inches(1.4),
    Inches(12),
    Inches(0.6),
    "La santé mentale des salariés est aujourd'hui un levier essentiel de performance, "
    "d'engagement et de durabilité pour les organisations.",
    size=15,
    color=DARK,
)
data = [
    ("1 sur 5", "salariés concernés par un trouble mental (OMS)"),
    ("1 000 Md$", "coût mondial annuel (perte de productivité)"),
    ("27 %", "ont déjà souffert d'un trouble lié au travail"),
    ("61 %", "jugent leur employeur peu attentif"),
    ("30–50 %", "des arrêts liés à la santé mentale"),
]
for i, (v, l) in enumerate(data):
    kpi(s, Inches(0.55) + Inches(2.5) * i, Inches(2.3), Inches(2.3), v, l, h=Inches(2.0))
rect(s, Inches(0.7), Inches(4.6), Inches(11.9), Inches(0.9), VIO_BG, MSO_SHAPE.ROUNDED_RECTANGLE)
txt(
    s,
    Inches(1),
    Inches(4.6),
    Inches(11.4),
    Inches(0.9),
    "Agir pour la santé mentale, c'est préserver le bien-être des collaborateurs "
    "et la performance durable de l'entreprise.",
    size=15,
    color=VIOLET,
    bold=True,
    anchor=MSO_ANCHOR.MIDDLE,
)

# =====================================================================
# 4 — ORGANISME D'ACCUEIL
# =====================================================================
s = banner("Présentation de l'organisme d'accueil")
txt(
    s,
    Inches(0.7),
    Inches(1.35),
    Inches(7),
    Inches(2),
    "Bank of Africa (BMCE Group) est un groupe bancaire multinational, "
    "parmi les principaux groupes financiers panafricains, fort de plus de 60 ans d'expérience.",
    size=15,
    color=DARK,
)
for i, (v, l) in enumerate(
    [("32", "pays / 4 continents"), ("6,6 M+", "clients"), ("~2 000", "points de vente"), ("+60 ans", "d'existence")]
):
    kpi(s, Inches(0.7) + Inches(2.95) * i, Inches(2.5), Inches(2.75), v, l)
txt(s, Inches(0.7), Inches(4.4), Inches(12), Inches(0.5), "Nos valeurs :", size=16, color=VIOLET, bold=True)
vals = ["Engagement", "Ouverture", "Excellence", "Bienveillance", "Appartenance"]
for i, v in enumerate(vals):
    xx = Inches(0.7) + Inches(2.45) * i
    rect(s, xx, Inches(4.95), Inches(2.25), Inches(0.7), VIO_LT, MSO_SHAPE.ROUNDED_RECTANGLE, shadow=True)
    txt(
        s,
        xx,
        Inches(4.95),
        Inches(2.25),
        Inches(0.7),
        v,
        size=13,
        color=WHITE,
        bold=True,
        align=PP_ALIGN.CENTER,
        anchor=MSO_ANCHOR.MIDDLE,
    )
rect(s, Inches(0.7), Inches(5.9), Inches(11.9), Inches(0.9), VIO_BG, MSO_SHAPE.ROUNDED_RECTANGLE)
txt(
    s,
    Inches(1),
    Inches(5.9),
    Inches(11.4),
    Inches(0.9),
    "Notre engagement : le capital humain au cœur de la stratégie (intégration, formation, "
    "mobilité, bien-être au travail).",
    size=14,
    color=DARK,
    anchor=MSO_ANCHOR.MIDDLE,
)

# =====================================================================
# 5 — PRESENTATION GENERALE : PROBLEMATIQUE
# =====================================================================
s = banner("Présentation générale du projet")
tabs(s, 0)
card(
    s,
    Inches(0.7),
    Inches(2.2),
    Inches(5.9),
    Inches(2.3),
    "Limites de la gestion actuelle",
    [
        "Enquêtes annuelles : un instantané, ne détecte pas les dégradations.",
        "Signalements individuels : sous-déclaration des cas réels.",
        "Médecine du travail : intervention trop tardive.",
        "→ Approche réactive, tardive et coûteuse.",
    ],
    accent=BANNER,
)
card(
    s,
    Inches(6.8),
    Inches(2.2),
    Inches(5.8),
    Inches(2.3),
    "Le paradoxe des données",
    [
        "La banque dispose de nombreuses données comportementales (absences, retards, "
        "congés, évaluations, sanctions, certificats médicaux).",
        "Ces données contiennent des signaux faibles… mais restent inexploitées.",
        "« Nous avons les données, pas la capacité à anticiper. »",
    ],
    accent=VIO_LT,
)
rect(s, Inches(0.7), Inches(4.75), Inches(11.9), Inches(1.6), VIO_BG, MSO_SHAPE.ROUNDED_RECTANGLE)
txt(
    s,
    Inches(1),
    Inches(4.85),
    Inches(11.4),
    Inches(1.4),
    [
        ("Problématique centrale : ", {"bold": True, "color": VIOLET, "size": 16}),
        (
            "Comment exploiter les données RH disponibles pour détecter précocement, de façon "
            "automatisée et fiable, les employés à risque psychosocial, et restituer aux RH des "
            "prédictions individualisées, scientifiquement fondées et actionnables ?",
            {"size": 15, "color": DARK},
        ),
    ],
    anchor=MSO_ANCHOR.MIDDLE,
)

# =====================================================================
# 6 — SOLUTION  (etait vide)
# =====================================================================
s = banner("Présentation générale du projet")
tabs(s, 1)
txt(
    s,
    Inches(0.7),
    Inches(2.2),
    Inches(12),
    Inches(0.5),
    "Une plateforme MLOps prédictive et préventive, fondée sur les données et la science des RPS :",
    size=16,
    color=VIOLET,
    bold=True,
)
sol = [
    ("Données", "Pipeline ETL + feature engineering ancré cliniquement."),
    ("Intelligence Artificielle", "Deux modèles ML prédisant le risque, avec explicabilité."),
    ("Industrialisation MLOps", "Airflow, MLflow, Docker : cycle de vie automatisé et fiable."),
    ("Restitution", "Dashboard, alertes e-mail et assistant conversationnel."),
]
for i, (t, d) in enumerate(sol):
    xx = Inches(0.7) + Inches(6.2) * (i % 2)
    yy = Inches(2.9) + Inches(1.85) * (i // 2)
    card(s, xx, yy, Inches(5.8), Inches(1.6), t, [d], accent=BANNER if i % 2 == 0 else VIO_LT)

# =====================================================================
# 7 — OBJECTIF DE PROJET
# =====================================================================
s = banner("Présentation générale du projet")
tabs(s, 2)
steps = [
    ("1. Collecter", "Données RH (HR Access)"),
    ("2. Construire", "Indicateurs RPS scientifiques"),
    ("3. Prédire", "Employés à risque (ML)"),
    ("4. Industrialiser", "Pipeline MLOps fiable"),
    ("5. Visualiser", "Dashboard interactif"),
    ("6. Alerter", "Notifications automatiques"),
]
for i, (t, d) in enumerate(steps):
    xx = Inches(0.55) + Inches(2.13) * i
    rect(s, xx, Inches(2.7), Inches(1.95), Inches(0.7), BANNER, MSO_SHAPE.ROUNDED_RECTANGLE, shadow=True)
    txt(
        s,
        xx,
        Inches(2.7),
        Inches(1.95),
        Inches(0.7),
        t,
        size=13,
        color=WHITE,
        bold=True,
        align=PP_ALIGN.CENTER,
        anchor=MSO_ANCHOR.MIDDLE,
    )
    txt(s, xx, Inches(3.5), Inches(1.95), Inches(1.3), d, size=11.5, color=DARK, align=PP_ALIGN.CENTER)
    if i < 5:
        txt(
            s,
            xx + Inches(1.9),
            Inches(2.7),
            Inches(0.35),
            Inches(0.7),
            "→",
            size=20,
            color=VIO_LT,
            bold=True,
            align=PP_ALIGN.CENTER,
            anchor=MSO_ANCHOR.MIDDLE,
        )
txt(
    s,
    Inches(0.7),
    Inches(5.3),
    Inches(12),
    Inches(0.6),
    "Objectif global : transformer une approche réactive en une démarche préventive fondée sur les données.",
    size=15,
    color=VIOLET,
    bold=True,
)

# =====================================================================
# 8 — CIBLES DU PROJET  (etait vide)
# =====================================================================
s = banner("Présentation générale du projet")
tabs(s, 3)
txt(
    s,
    Inches(0.7),
    Inches(2.15),
    Inches(12),
    Inches(0.4),
    "À qui s'adresse la plateforme ? (utilisateurs & bénéficiaires)",
    size=15,
    color=VIOLET,
    bold=True,
)
audiences = [
    ("Équipe RH / DRH", "Utilisateur principal : consulte le dashboard, reçoit les alertes, pilote la prévention."),
    ("Managers d'équipe", "Relais de proximité pour les actions préventives auprès des collaborateurs."),
    ("Médecine du travail / service social", "Accompagnement et prise en charge des cas détectés."),
    ("Direction générale", "Pilotage du climat social et décisions RH stratégiques."),
    ("Les collaborateurs", "Bénéficiaires finaux : leur santé mentale et leur bien-être sont protégés."),
]
for i, (t, d) in enumerate(audiences):
    yy = Inches(2.65) + Inches(0.82) * i
    rect(
        s,
        Inches(0.7),
        yy,
        Inches(3.7),
        Inches(0.7),
        BANNER if i % 2 == 0 else VIO_LT,
        MSO_SHAPE.ROUNDED_RECTANGLE,
        shadow=True,
    )
    txt(s, Inches(0.82), yy, Inches(3.5), Inches(0.7), t, size=13, color=WHITE, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    txt(s, Inches(4.6), yy, Inches(8.1), Inches(0.7), d, size=13, color=DARK, anchor=MSO_ANCHOR.MIDDLE)

# =====================================================================
# 9 — CADRE SCIENTIFIQUE RPS
# =====================================================================
s = banner("Cadre scientifique des Risques Psychosociaux (RPS)")
txt(
    s,
    Inches(0.7),
    Inches(1.35),
    Inches(12),
    Inches(0.5),
    "Les variables ne sont pas choisies au hasard : chacune s'appuie sur un modèle clinique reconnu.",
    size=15,
    color=DARK,
    bold=True,
)
minitable(
    s,
    [
        ["Modèle scientifique", "Indicateur RH associé"],
        ["Karasek (1990)", "Heures supplémentaires (surcharge)"],
        ["Siegrist — ERI (1996)", "Écart d'évaluation (auto vs N+1)"],
        ["Maslach — MBI (1981)", "Retards répétés (épuisement)"],
        ["Bakker — JD-R (2007)", "Absence de formation (désengagement)"],
        ["INRS (2013)", "Sanctions disciplinaires"],
        ["OMS — CIM-11 (2022)", "Certificats psychiatriques"],
    ],
    Inches(1.6),
    Inches(2.0),
    [Inches(4.5), Inches(5.5)],
    rh=Inches(0.52),
)
txt(
    s,
    Inches(0.7),
    Inches(6.0),
    Inches(12),
    Inches(0.8),
    "→ 88 variables comportementales + 3 scores composites (stress, désengagement, instabilité).",
    size=15,
    color=VIOLET,
    bold=True,
)

# =====================================================================
# 9b — METHODOLOGIE & PLANNING (GANTT)
# =====================================================================
s = banner("Méthodologie & planning du projet")
txt(
    s,
    Inches(0.7),
    Inches(1.3),
    Inches(12),
    Inches(0.4),
    "Approche Agile itérative — 107 jours (02/02 → 30/06/2026)",
    size=15,
    color=VIOLET,
    bold=True,
)
gx, gw, span = Inches(4.6), Inches(8.0), 150.0
for day, m in [(0, "Fév"), (27, "Mar"), (58, "Avr"), (88, "Mai"), (119, "Juin")]:
    xx = gx + int(gw * day / span)
    txt(s, xx - Inches(0.3), Inches(1.72), Inches(0.8), Inches(0.3), m, size=10, color=GRAY, align=PP_ALIGN.CENTER)
gantt = [
    ("Expression des besoins", 0, 6),
    ("Exploration des données", 8, 8),
    ("Conception (archi & modélisation)", 21, 7),
    ("Préparation données (ETL & FE)", 31, 15),
    ("Modélisation & entraînement IA", 52, 12),
    ("Évaluation & sélection", 70, 4),
    ("Industrialisation MLOps", 77, 12),
    ("Dashboard & alertes", 77, 10),
    ("Recette & tests", 93, 6),
    ("Rédaction & soutenance", 100, 50),
]
top, rowh = Inches(2.15), Inches(0.44)
for i, (name, st, du) in enumerate(gantt):
    yy = top + rowh * i
    txt(s, Inches(0.6), yy, Inches(3.9), rowh, name, size=11, color=DARK, anchor=MSO_ANCHOR.MIDDLE)
    bx = gx + int(gw * st / span)
    bw = max(int(gw * du / span), Inches(0.12))
    rect(s, bx, yy + Inches(0.07), bw, Inches(0.3), BANNER if i % 2 == 0 else VIO_LT, MSO_SHAPE.ROUNDED_RECTANGLE)

# =====================================================================
# 10 — ARCHITECTURE
# =====================================================================
s = banner("Architecture de la plateforme MLOps")
if logo("Arch.png"):
    s.shapes.add_picture(logo("Arch.png"), Inches(0.5), Inches(1.3), width=Inches(8.4))
    cards = [
        ("Microservices", "Chaque service un rôle précis."),
        ("Conteneurisé", "100 % Docker Compose."),
        ("On-premise", "Aucune donnée dans le cloud."),
    ]
    for i, (t, d) in enumerate(cards):
        card(
            s,
            Inches(9.1),
            Inches(1.4) + Inches(1.8) * i,
            Inches(3.9),
            Inches(1.6),
            t,
            [d],
            accent=BANNER if i % 2 == 0 else VIO_LT,
        )
else:
    for i, (t, d) in enumerate(
        [
            ("PostgreSQL", "Données"),
            ("Airflow", "Orchestration"),
            ("MLflow", "Suivi modèles"),
            ("MinIO", "Artefacts"),
            ("Streamlit", "Dashboard"),
            ("Docker", "Conteneurs"),
        ]
    ):
        card(
            s,
            Inches(0.8) + Inches(4.1) * (i % 3),
            Inches(1.8) + Inches(1.7) * (i // 3),
            Inches(3.8),
            Inches(1.4),
            t,
            [d],
        )

# =====================================================================
# 10b — OUTILS, TECHNOLOGIES & BIBLIOTHEQUES
# =====================================================================
s = banner("Outils, technologies & bibliothèques")
techno = [
    ("Langages", ["Python", "SQL", "Bash"]),
    ("Data & Machine Learning", ["Pandas, NumPy", "Scikit-learn", "XGBoost, LightGBM", "imbalanced-learn (SMOTE)"]),
    ("MLOps & orchestration", ["Apache Airflow", "MLflow", "MinIO (S3)"]),
    ("Conteneurisation & BD", ["Docker / Docker Compose", "PostgreSQL", "pgAdmin"]),
    ("Interface & restitution", ["Streamlit", "Plotly", "Jinja2 (e-mails HTML)"]),
    ("IA générative & dev", ["LLM (text-to-SQL)", "Git / GitHub", "VS Code"]),
]
for i, (t, items) in enumerate(techno):
    xx = Inches(0.7) + Inches(4.15) * (i % 3)
    yy = Inches(1.55) + Inches(2.55) * (i // 3)
    card(
        s,
        xx,
        yy,
        Inches(3.9),
        Inches(2.3),
        t,
        ["•  " + x for x in items],
        accent=BANNER if i % 2 == 0 else VIO_LT,
        tsize=15,
        lsize=13,
    )

# =====================================================================
# 11 — PIPELINE ETL
# =====================================================================
s = banner("Pipeline ETL d'ingestion des données")
flow = [
    ("Source", "Fichiers Excel (export HR Access)"),
    ("Extract", "Lecture des feuilles, 1 feuille = 1 table"),
    ("Transform", "Nettoyage, typage, NaT/NaN → NULL, mapping"),
    ("Load", "Ordre des FK respecté (employés → reste)"),
    ("Destination", "PostgreSQL — 15 tables liées par matricule"),
]
for i, (t, d) in enumerate(flow):
    yy = Inches(1.6) + Inches(1.05) * i
    rect(
        s,
        Inches(0.8),
        yy,
        Inches(2.6),
        Inches(0.85),
        BANNER if i % 2 == 0 else VIO_LT,
        MSO_SHAPE.ROUNDED_RECTANGLE,
        shadow=True,
    )
    txt(
        s,
        Inches(0.8),
        yy,
        Inches(2.6),
        Inches(0.85),
        t,
        size=15,
        color=WHITE,
        bold=True,
        align=PP_ALIGN.CENTER,
        anchor=MSO_ANCHOR.MIDDLE,
    )
    txt(s, Inches(3.7), yy, Inches(9), Inches(0.85), d, size=14, color=DARK, anchor=MSO_ANCHOR.MIDDLE)
txt(
    s,
    Inches(0.8),
    Inches(6.95),
    Inches(12),
    Inches(0.4),
    "Import idempotent (ON CONFLICT DO NOTHING) : aucun doublon. Mapping déclaratif et extensible.",
    size=12,
    color=GRAY,
    italic=True,
)

# =====================================================================
# 12 — CONSTRUCTION DU DATASET  (etait vide)
# =====================================================================
s = banner("Construction du Dataset")
bullets(
    s,
    [
        "Construction d'une master table : une requête SQL (CTE) joint les 11 tables sources.",
        "Une seule ligne par employé, agrégeant tout son historique (2021–2024).",
        "Jeu de données : ~5 000 collaborateurs sur 4 années.",
        "Séparation train/test stratifiée (80 % / 20 %), préservant le déséquilibre.",
        "Ensemble de test intact de 1 000 individus pour une évaluation honnête.",
    ],
    y=Inches(1.7),
    gap=14,
    size=17,
)
for i, (v, l) in enumerate(
    [("11", "tables jointes"), ("5 000", "employés"), ("4 ans", "d'historique"), ("1 000", "individus de test")]
):
    kpi(s, Inches(0.7) + Inches(2.95) * i, Inches(5.0), Inches(2.75), v, l)

# =====================================================================
# 13 — FEATURE ENGINEERING
# =====================================================================
s = banner("Feature Engineering")
txt(
    s,
    Inches(0.7),
    Inches(1.35),
    Inches(12),
    Inches(0.5),
    "Transformation des données RH en indicateurs exploitables (88 variables → 123 features).",
    size=15,
    color=DARK,
    bold=True,
)
cats = [
    ("Absentéisme", "16 vars"),
    ("Charge de travail", "8 vars"),
    ("Performance", "14 vars"),
    ("Développement", "10 vars"),
    ("Organisationnel", "12 vars"),
    ("Congés", "8 vars"),
]
for i, (t, n) in enumerate(cats):
    xx = Inches(0.7) + Inches(4.1) * (i % 3)
    yy = Inches(2.0) + Inches(0.85) * (i // 3)
    rect(s, xx, yy, Inches(3.8), Inches(0.7), VIO_BG, MSO_SHAPE.ROUNDED_RECTANGLE)
    txt(s, xx + Inches(0.2), yy, Inches(2.6), Inches(0.7), t, size=13, color=DARK, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    txt(
        s,
        xx + Inches(2.7),
        yy,
        Inches(1.0),
        Inches(0.7),
        n,
        size=13,
        color=VIOLET,
        bold=True,
        align=PP_ALIGN.CENTER,
        anchor=MSO_ANCHOR.MIDDLE,
    )
txt(
    s,
    Inches(0.7),
    Inches(4.0),
    Inches(12),
    Inches(0.4),
    "3 scores composites (0–100) :",
    size=16,
    color=VIOLET,
    bold=True,
)
for i, (t, d) in enumerate(
    [
        ("Score de STRESS", "Karasek + Maslach"),
        ("Score de DÉSENGAGEMENT", "Bakker JD-R"),
        ("Score d'INSTABILITÉ", "INRS"),
    ]
):
    card(
        s,
        Inches(0.7) + Inches(4.1) * i,
        Inches(4.5),
        Inches(3.8),
        Inches(1.5),
        t,
        [d],
        accent=BANNER if i % 2 == 0 else VIO_LT,
    )

# =====================================================================
# 14 — LABELLISATION  (etait vide)
# =====================================================================
s = banner("Construction du Dataset et Labellisation")
card(
    s,
    Inches(0.7),
    Inches(1.45),
    Inches(5.9),
    Inches(2.2),
    "Le problème",
    [
        "Les données indiquent le motif administratif d'un départ (démission, retraite…), "
        "mais PAS s'il est d'origine psychosociale.",
        "→ Aucune étiquette directe disponible.",
    ],
    accent=BANNER,
)
card(
    s,
    Inches(6.8),
    Inches(1.45),
    Inches(5.8),
    Inches(2.2),
    "La solution : supervision faible",
    [
        "Paradigme Snorkel : des labeling functions (règles) fondées sur les modèles cliniques.",
        "Un départ = PSY s'il s'accompagne de signaux cohérents avant le départ.",
    ],
    accent=VIO_LT,
)
txt(
    s,
    Inches(0.7),
    Inches(3.9),
    Inches(12),
    Inches(0.4),
    "Signaux retenus (avant le départ) :",
    size=15,
    color=VIOLET,
    bold=True,
)
for i, sg in enumerate(
    [
        "↑ Absences maladie (certificat psychiatrique)",
        "↑ Retards / baisse d'assiduité",
        "↓ Solde de congés (désengagement)",
        "↓ Dégradation des évaluations N+1",
    ]
):
    xx = Inches(0.8) + Inches(6.2) * (i % 2)
    yy = Inches(4.4) + Inches(0.6) * (i // 2)
    rect(s, xx, yy, Inches(0.32), Inches(0.32), VIO_LT, MSO_SHAPE.OVAL)
    txt(
        s,
        xx + Inches(0.5),
        yy - Inches(0.05),
        Inches(5.5),
        Inches(0.45),
        sg,
        size=13,
        color=DARK,
        anchor=MSO_ANCHOR.MIDDLE,
    )
txt(
    s,
    Inches(0.7),
    Inches(5.8),
    Inches(12),
    Inches(0.5),
    "Taux de départs psychosociaux : 1,1 % (2021) → 5,7 % (2024).",
    size=13,
    color=GRAY,
    italic=True,
)

# =====================================================================
# 14a — EDA (ANALYSE EXPLORATOIRE)
# =====================================================================
s = banner("Analyse exploratoire des données (EDA)")
txt(
    s,
    Inches(0.7),
    Inches(1.3),
    Inches(12),
    Inches(0.45),
    "Une étape de validation scientifique avant la modélisation : qualité, distribution, "
    "déséquilibre des classes et présence des signaux RPS.",
    size=14,
    color=DARK,
    bold=True,
)
card(
    s,
    Inches(0.7),
    Inches(1.95),
    Inches(5.0),
    Inches(4.2),
    "Constats clés",
    [
        "Fort déséquilibre de la cible PSY (~3 % des cas) → rééquilibrage nécessaire.",
        "Séparation nette des profils à risque (certificats psy, absences, retards).",
        "Corrélations significatives indicateurs ↔ cible : variables pertinentes.",
        "Tendance temporelle : aggravation des signaux à l'approche du départ.",
    ],
    accent=BANNER,
    lsize=13,
)
if logo("analyse.png"):
    s.shapes.add_picture(logo("analyse.png"), Inches(6.05), Inches(1.95), width=Inches(6.9))
txt(
    s,
    Inches(6.05),
    Inches(6.45),
    Inches(7),
    Inches(0.4),
    "Distribution des cibles · turnover PSY annuel · matrice de corrélation · profils risque vs stables.",
    size=11,
    color=GRAY,
    italic=True,
)

# =====================================================================
# 14b — LES DEUX CIBLES DE PREDICTION (ML)
# =====================================================================
s = banner("Les deux cibles de prédiction (ML)")
txt(
    s,
    Inches(0.7),
    Inches(1.35),
    Inches(12),
    Inches(0.5),
    "Le modèle prédit deux variables cibles complémentaires :",
    size=15,
    color=DARK,
    bold=True,
)
card(
    s,
    Inches(0.7),
    Inches(2.1),
    Inches(5.85),
    Inches(3.0),
    "Attrition",
    [
        "Probabilité de départ, toutes causes confondues.",
        "",
        "Rôle : indicateur de turnover et garde-fou.",
        "",
        "Un départ peut être positif (promotion externe) : pas forcément une souffrance.",
    ],
    accent=BANNER,
)
card(
    s,
    Inches(6.85),
    Inches(2.1),
    Inches(5.75),
    Inches(3.0),
    "Attrition_PSY",
    [
        "Probabilité de départ lié à un risque psychosocial.",
        "",
        "Rôle : cible préventive prioritaire.",
        "",
        "Identifie précisément les cas nécessitant une intervention RH.",
    ],
    accent=VIO_LT,
)
txt(
    s,
    Inches(0.7),
    Inches(5.3),
    Inches(12),
    Inches(0.5),
    "→ Distinguer le départ « neutre » du départ psychosocial évite les fausses alertes.",
    size=14,
    color=VIOLET,
    bold=True,
)

# =====================================================================
# 14c — SMOTE (GESTION DU DESEQUILIBRE)
# =====================================================================
s = banner("Gestion du déséquilibre : SMOTE")
card(
    s,
    Inches(0.7),
    Inches(1.45),
    Inches(5.9),
    Inches(1.95),
    "Le problème",
    [
        "Très peu de cas positifs (3 à 10 %).",
        "Un modèle qui prédit toujours « aucun risque » aurait une bonne exactitude… mais serait inutile.",
        "→ Il faut rééquilibrer les classes.",
    ],
    accent=BANNER,
    lsize=13,
)
card(
    s,
    Inches(6.8),
    Inches(1.45),
    Inches(5.8),
    Inches(1.95),
    "SMOTE — la solution",
    [
        "Synthetic Minority Over-sampling Technique.",
        "Génère des exemples synthétiques de la classe minoritaire (interpolation entre voisins proches).",
        "Complété par class_weight = 'balanced'.",
    ],
    accent=VIO_LT,
    lsize=13,
)
kpi(s, Inches(2.0), Inches(3.7), Inches(3.3), "3 – 10 %", "Positifs (données réelles)")
txt(
    s,
    Inches(5.4),
    Inches(3.7),
    Inches(2.5),
    Inches(1.5),
    "→",
    size=44,
    color=VIO_LT,
    bold=True,
    align=PP_ALIGN.CENTER,
    anchor=MSO_ANCHOR.MIDDLE,
)
kpi(s, Inches(8.0), Inches(3.7), Inches(3.3), "50 %", "Positifs (train, après SMOTE)")
rect(s, Inches(0.7), Inches(5.5), Inches(11.9), Inches(1.1), VIO_BG, MSO_SHAPE.ROUNDED_RECTANGLE)
txt(
    s,
    Inches(1.0),
    Inches(5.5),
    Inches(11.4),
    Inches(1.1),
    [
        ("Règle d'or : ", {"bold": True, "color": VIOLET, "size": 16}),
        (
            "SMOTE est appliqué UNIQUEMENT sur le train, APRÈS la séparation train/test → "
            "aucune fuite de données, ensemble de test intact et représentatif.",
            {"size": 14, "color": DARK},
        ),
    ],
    anchor=MSO_ANCHOR.MIDDLE,
)

# =====================================================================
# 15 — METHODOLOGIE ML  (etait vide)
# =====================================================================
s = banner("Méthodologie Machine Learning")
bullets(
    s,
    [
        "Séparation train/test stratifiée (80 % / 20 %).",
        "Rééquilibrage SMOTE appliqué UNIQUEMENT sur le train (évite la fuite de données).",
        "10 algorithmes de classification mis en compétition.",
        "Recherche d'hyperparamètres (RandomizedSearchCV) + validation croisée stratifiée.",
        "Sélection automatique du meilleur modèle au sens de l'AUC.",
        "Évaluation finale sur 9 métriques (AUC, KS, F1, Recall, Precision, MCC, Brier…).",
    ],
    y=Inches(1.7),
    gap=13,
    size=17,
)

# =====================================================================
# 16 — MODELES DEVELOPPES  (etait vide)
# =====================================================================
s = banner("Modèles développés")
txt(
    s,
    Inches(0.7),
    Inches(1.35),
    Inches(12),
    Inches(0.5),
    "10 algorithmes entraînés pour chacune des 2 cibles :",
    size=16,
    color=VIOLET,
    bold=True,
)
algos = [
    "Régression logistique",
    "Ridge calibré",
    "Arbre de décision",
    "Random Forest",
    "Extra Trees",
    "Gradient Boosting",
    "HistGradientBoosting",
    "AdaBoost",
    "XGBoost",
    "LightGBM",
]
for i, a in enumerate(algos):
    xx = Inches(0.7) + Inches(4.1) * (i % 3)
    yy = Inches(2.0) + Inches(0.7) * (i // 3)
    rect(s, xx, yy, Inches(3.85), Inches(0.58), VIO_BG, MSO_SHAPE.ROUNDED_RECTANGLE)
    rect(s, xx, yy, Inches(0.1), Inches(0.58), BANNER if i % 2 == 0 else VIO_LT)
    txt(
        s, xx + Inches(0.25), yy, Inches(3.5), Inches(0.58), a, size=13, color=DARK, bold=True, anchor=MSO_ANCHOR.MIDDLE
    )
card(
    s,
    Inches(0.7),
    Inches(4.65),
    Inches(11.9),
    Inches(1.4),
    "Stratégie Champion / Challenger",
    [
        "Le meilleur modèle de chaque cible devient Champion ; les suivants sont des Challengers "
        "comparés à chaque cycle. Promotion automatique du meilleur."
    ],
    accent=BANNER,
)

# =====================================================================
# 17 — PIPELINE MLOPS / AIRFLOW
# =====================================================================
s = banner("Pipeline MLOps — DAG Airflow")
card(
    s,
    Inches(0.7),
    Inches(1.5),
    Inches(5.9),
    Inches(2.2),
    "Phase A — Prédiction",
    [
        "Modèle champion en place (cycle précédent).",
        "Scoring des 4 245 employés actifs.",
        "→ Niveaux de risque + alertes e-mail.",
    ],
    accent=BANNER,
)
card(
    s,
    Inches(6.8),
    Inches(1.5),
    Inches(5.8),
    Inches(2.2),
    "Phase B — Réentraînement",
    ["Preprocess + SMOTE + RAG-MLflow.", "10 modèles × 2 cibles réentraînés.", "→ Meilleur candidat = Challenger."],
    accent=VIO_LT,
)
rect(s, Inches(0.7), Inches(4.0), Inches(11.9), Inches(1.1), VIO_BG, MSO_SHAPE.ROUNDED_RECTANGLE)
txt(
    s,
    Inches(1),
    Inches(4.0),
    Inches(11.4),
    Inches(1.1),
    [
        ("Principe anti-fuite de données : ", {"bold": True, "color": VIOLET, "size": 15}),
        ("le nouveau modèle n'est promu Champion qu'au cycle suivant.", {"size": 14, "color": DARK}),
    ],
    anchor=MSO_ANCHOR.MIDDLE,
)
txt(
    s,
    Inches(0.7),
    Inches(5.3),
    Inches(12),
    Inches(0.4),
    "10 tâches orchestrées : promote → extract → predict → alerts ∥ preprocess → train → compare.",
    size=13,
    color=GRAY,
    italic=True,
)

# =====================================================================
# 18 — RESULTATS D'ENTRAINEMENT  (etait vide)
# =====================================================================
s = banner("Résultats d'entraînement")
txt(
    s,
    Inches(0.7),
    Inches(1.35),
    Inches(12),
    Inches(0.5),
    "Champions sélectionnés automatiquement (au sens de l'AUC) par cible :",
    size=15,
    color=DARK,
    bold=True,
)
minitable(
    s,
    [
        ["Cible", "Champion", "AUC", "KS", "F1"],
        ["Attrition", "Gradient Boosting", "0,945", "0,763", "0,805"],
        ["Attrition_PSY", "Random Forest", "0,979", "0,885", "—"],
    ],
    Inches(1.3),
    Inches(2.1),
    [Inches(2.8), Inches(3.4), Inches(1.5), Inches(1.5), Inches(1.5)],
    rh=Inches(0.55),
)
bullets(
    s,
    [
        "Performances réalistes (AUC 0,94–0,98), sous le seuil de sur-apprentissage (0,99).",
        "Cible PSY (4,2 % de positifs) = événement rare → détection par scoring relatif (percentile).",
        "Évaluation rigoureuse sur 9 métriques complémentaires.",
    ],
    y=Inches(4.3),
    gap=10,
    size=15,
)

# =====================================================================
# 19 — MLFLOW & CHAMPION/CHALLENGER  (etait vide)
# =====================================================================
s = banner("MLflow & Gestion Champion/Challenger", "Industrialisation MLOps — Traçabilité et promotion automatisées")
bullets(
    s,
    [
        "Chaque run tracé dans MLflow : paramètres, 9 métriques, artefacts.",
        "Modèles sérialisés stockés dans MinIO (compatible S3).",
        "Comparaison automatique candidat vs champion en place (AUC).",
        "Garde-fou anti-sur-apprentissage : un modèle avec AUC > 0,99 est jugé suspect et écarté.",
        "RAG-MLflow : réutilisation des meilleurs hyperparamètres passés.",
        "Model Registry : transition Challenger → Champion → Archivé.",
    ],
    y=Inches(1.7),
    gap=11,
    size=16,
)

# =====================================================================
# 19b — CI/CD & QUALITE (DEVOPS)
# =====================================================================
s = banner("CI/CD & qualité du code (DevOps)")
txt(
    s,
    Inches(0.7),
    Inches(1.3),
    Inches(12),
    Inches(0.4),
    "Pipeline d'intégration continue (GitHub Actions), déclenché à chaque push / pull request :",
    size=15,
    color=DARK,
    bold=True,
)
jobs = [
    ("Qualité du code", "Black, Flake8, isort, Mypy, Pylint"),
    ("Tests unitaires", "Pytest + couverture (Python 3.10 & 3.11)"),
    ("Validation modèle", "Seuils : AUC ≥ 0,75 · F1 ≥ 0,65 · Recall ≥ 0,70"),
    ("Sécurité", "Bandit, Safety, pip-audit (vulnérabilités)"),
    ("Build Docker", "Images Dashboard, Airflow, MLflow"),
    ("Tests d'intégration", "PostgreSQL + pipeline preprocessing"),
]
for i, (t, d) in enumerate(jobs):
    xx = Inches(0.7) + Inches(4.15) * (i % 3)
    yy = Inches(1.9) + Inches(2.5) * (i // 3)
    card(s, xx, yy, Inches(3.9), Inches(2.25), t, [d], accent=BANNER if i % 2 == 0 else VIO_LT, tsize=14, lsize=12.5)

# =====================================================================
# 19c — SCORING & EXPLICABILITE
# =====================================================================
s = banner("Scoring & explicabilité RH")
for i, (t, d) in enumerate(
    [
        (
            "1. Classement du risque",
            "Seuils absolus ; si trop bas, fallback automatique par percentile (top 1 % Critique, top 5 % Élevé…).",
        ),
        ("2. Recalibrage 0–100", "Scores remappés en bandes alignées sur les niveaux, lisibles par les RH."),
        ("3. Explication RH", "Facteurs de risque en langage métier, triés par impact (fonction compute_causes_rh)."),
    ]
):
    yy = Inches(1.55) + Inches(1.4) * i
    card(s, Inches(0.7), yy, Inches(11.9), Inches(1.2), t, [d], accent=BANNER if i % 2 == 0 else VIO_LT)
txt(
    s,
    Inches(0.7),
    Inches(6.0),
    Inches(12),
    Inches(0.5),
    "→ Chaque cas à risque est livré avec ses 5 facteurs déclencheurs principaux.",
    size=15,
    color=VIOLET,
    bold=True,
)

# =====================================================================
# 20 — ASSISTANT CONVERSATIONNEL IA  (etait vide)
# =====================================================================
s = banner("Assistant conversationnel IA (text-to-SQL)")
bullets(
    s,
    [
        "Un LLM traduit une question en langage naturel en requête SQL.",
        "Architecture multi-fournisseurs (LLM interchangeable).",
        "Accès strictement en lecture seule → conception sécurisée.",
        "Permet aux RH d'interroger les données sans compétence technique.",
    ],
    x=Inches(0.7),
    y=Inches(1.6),
    w=Inches(7),
    size=16,
    gap=11,
)
card(
    s,
    Inches(8.1),
    Inches(1.6),
    Inches(4.5),
    Inches(3.8),
    "Exemple",
    [
        "Question :",
        "« Combien d'employés Critiques au Réseau ce mois-ci ? »",
        "",
        "↓  LLM (text-to-SQL)",
        "",
        "SELECT COUNT(*) FROM v_latest_predictions WHERE niveau_risque = 'Critique' …",
        "",
        "→ Réponse en langage naturel.",
    ],
    accent=BANNER,
    lsize=12,
)

# =====================================================================
# 21 — TABLEAU DE BORD & ALERTES
# =====================================================================
s = banner("Tableau de bord & alertes automatiques")
txt(
    s,
    Inches(0.7),
    Inches(1.35),
    Inches(12),
    Inches(0.4),
    "Tableau de bord Streamlit :",
    size=15,
    color=VIOLET,
    bold=True,
)
for i, p in enumerate(
    [
        "Synthèse globale",
        "Employés à risque",
        "Alertes & notifications",
        "Performance IA",
        "Suivi du pipeline",
        "Configuration",
    ]
):
    xx = Inches(0.7) + Inches(4.1) * (i % 3)
    yy = Inches(1.85) + Inches(0.8) * (i // 3)
    rect(s, xx, yy, Inches(3.8), Inches(0.65), VIO_BG, MSO_SHAPE.ROUNDED_RECTANGLE)
    rect(s, xx, yy, Inches(3.8), Inches(0.1), BANNER)
    txt(
        s,
        xx,
        yy,
        Inches(3.8),
        Inches(0.65),
        p,
        size=13,
        color=VIOLET,
        bold=True,
        align=PP_ALIGN.CENTER,
        anchor=MSO_ANCHOR.MIDDLE,
    )
txt(
    s,
    Inches(0.7),
    Inches(3.9),
    Inches(12),
    Inches(0.4),
    "Alertes e-mail (templates HTML, charte BOA) :",
    size=15,
    color=VIOLET,
    bold=True,
)
for i, (t, d) in enumerate(
    [
        ("Cas Critique", "alerte individuelle"),
        ("Département", "seuil de risque dépassé"),
        ("Nouveau champion", "notification modèle"),
    ]
):
    card(
        s,
        Inches(0.7) + Inches(4.1) * i,
        Inches(4.4),
        Inches(3.8),
        Inches(1.3),
        t,
        [d],
        accent=BANNER if i % 2 == 0 else VIO_LT,
    )

# =====================================================================
# 22 — RESULTATS SUR LA POPULATION
# =====================================================================
s = banner("Résultats sur la population active")
for i, (v, l) in enumerate([("4 245", "employés actifs"), ("48", "Critiques"), ("169", "Élevés"), ("352", "Modérés")]):
    kpi(s, Inches(0.7) + Inches(2.95) * i, Inches(1.7), Inches(2.75), v, l)
card(
    s,
    Inches(0.7),
    Inches(3.6),
    Inches(5.9),
    Inches(2.0),
    "Disparité Siège / Réseau",
    [
        "Réseau : ~9,4 % à risque (pression commerciale).",
        "Siège : ~0,8 % à risque.",
        "→ Cohérent avec la littérature RPS bancaire.",
    ],
    accent=BANNER,
)
card(
    s,
    Inches(6.8),
    Inches(3.6),
    Inches(5.8),
    Inches(2.0),
    "Facteurs dominants",
    ["Surcharge horaire, déséquilibre effort/reconnaissance, dégradation note N+1, " "instabilité managériale."],
    accent=VIO_LT,
)

# =====================================================================
# 22b — DIFFICULTES & APPORTS DU STAGE
# =====================================================================
s = banner("Difficultés rencontrées & apports du stage")
card(
    s,
    Inches(0.7),
    Inches(1.5),
    Inches(5.9),
    Inches(3.7),
    "Difficultés & solutions",
    [
        "Absence d'étiquettes PSY → supervision faible (labeling functions).",
        "Fort déséquilibre des classes → SMOTE + scoring par percentile.",
        "Risque de fuite de données → séparation stricte prédiction / réentraînement.",
        "Scores bruts peu lisibles → recalibrage 0–100 pour les RH.",
    ],
    accent=BANNER,
    lsize=13,
)
card(
    s,
    Inches(6.8),
    Inches(1.5),
    Inches(5.8),
    Inches(3.7),
    "Compétences acquises",
    [
        "MLOps de bout en bout (Airflow, MLflow, Docker).",
        "Machine Learning sur données déséquilibrées.",
        "Conception de bases de données & ETL.",
        "Intégration d'un LLM (text-to-SQL).",
        "Gestion de projet Agile & rigueur scientifique.",
    ],
    accent=VIO_LT,
    lsize=13,
)

# =====================================================================
# 23 — CONCLUSION & PERSPECTIVES
# =====================================================================
s = banner("Conclusion & perspectives")
card(
    s,
    Inches(0.7),
    Inches(1.5),
    Inches(5.9),
    Inches(3.7),
    "Réalisations",
    [
        "Pipeline ETL + 2 modèles ML performants (AUC > 0,90).",
        "Cible PSY construite par supervision faible.",
        "Cycle de vie industrialisé (Airflow, MLflow, Docker).",
        "Explicabilité RH + alertes automatiques.",
        "Assistant conversationnel text-to-SQL (LLM).",
        "Approche réactive → préventive, fondée sur les données.",
    ],
    accent=BANNER,
)
card(
    s,
    Inches(6.8),
    Inches(1.5),
    Inches(5.8),
    Inches(3.7),
    "Perspectives",
    [
        "Boucle de feedback RH (validation des cas).",
        "Monitoring du drift en production.",
        "Modèles de deep learning sur séries temporelles.",
        "Déploiement multi-filiales du Groupe.",
        "Intégration temps réel à HR Access.",
    ],
    accent=VIO_LT,
)

# =====================================================================
# 24 — MERCI
# =====================================================================
s = prs.slides.add_slide(BLANK)
bg(s, BANNER)
txt(
    s,
    Inches(1),
    Inches(2.9),
    Inches(11.3),
    Inches(1.3),
    "Merci de votre attention",
    size=42,
    color=WHITE,
    bold=True,
    align=PP_ALIGN.CENTER,
    anchor=MSO_ANCHOR.MIDDLE,
)
txt(
    s,
    Inches(1),
    Inches(4.3),
    Inches(11.3),
    Inches(0.7),
    "Place à vos questions",
    size=20,
    color=VIO_BG,
    align=PP_ALIGN.CENTER,
)
txt(
    s,
    Inches(1),
    Inches(6.5),
    Inches(11.3),
    Inches(0.5),
    "RSSAIM SANAA — PFE 2025/2026 — Université Ibn Zohr × Bank of Africa",
    size=12,
    color=WHITE,
    align=PP_ALIGN.CENTER,
)

out = sys.argv[1] if len(sys.argv) > 1 else "Presentation_PFE_RPS_BOA_COMPLETE.pptx"
prs.save(out)
print("OK ->", out, "|", len(prs.slides._sldIdLst), "slides")
