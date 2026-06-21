# -*- coding: utf-8 -*-
"""
Soutenance PFE - RPS BOA - version "objectif 18/20".
Design mauve/blanc, ~26 slides, speaker notes complets (ce qu'il faut DIRE).
Sortie : Soutenance_PFE_RPS_BOA_18sur20.pptx
"""
import os

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

# ---------- Palette ----------
PURPLE = RGBColor(0x70, 0x30, 0xA0)
PURPLE_DK = RGBColor(0x4A, 0x1E, 0x6E)
PURPLE_LT = RGBColor(0x9B, 0x59, 0xB6)
PURPLE_BG = RGBColor(0xF4, 0xEE, 0xFA)
PURPLE_BG2 = RGBColor(0xE9, 0xDD, 0xF6)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
DARK = RGBColor(0x2D, 0x2A, 0x35)
GRAY = RGBColor(0x6B, 0x6B, 0x7B)
GREEN = RGBColor(0x1E, 0x8E, 0x4F)
RED = RGBColor(0xC0, 0x39, 0x2B)
FONT = "Segoe UI"
EMU_W, EMU_H = Inches(13.333), Inches(7.5)

prs = Presentation()
prs.slide_width, prs.slide_height = EMU_W, EMU_H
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
        text, kw = ln if isinstance(ln, tuple) else (ln, {})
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
    rect(slide, 0, 0, Inches(0.22), EMU_H, PURPLE)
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
    txt(slide, Inches(0.6), Inches(0.55), Inches(12.2), Inches(0.9), title, size=28, color=PURPLE_DK, bold=True)
    rect(slide, Inches(0.62), Inches(1.42), Inches(2.2), Pt(3), PURPLE)


_num = [0]


def footer(slide):
    _num[0] += 1
    txt(
        slide,
        Inches(0.6),
        Inches(7.05),
        Inches(8),
        Inches(0.35),
        "RSSAIM SANAA  -  PFE 2025/2026  -  Bank of Africa",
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
        Inches(2.55),
        Inches(9.7),
        Inches(1.2),
        title,
        size=33,
        color=WHITE,
        bold=True,
        anchor=MSO_ANCHOR.MIDDLE,
    )
    rect(s, Inches(2.85), Inches(3.8), Inches(3.5), Pt(3), WHITE)
    if subtitle:
        txt(
            s,
            Inches(2.8),
            Inches(3.95),
            Inches(9.7),
            Inches(0.7),
            subtitle,
            size=15,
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


def kpi(slide, x, y, w, value, label, h=Inches(1.5), accent=PURPLE):
    rect(slide, x, y, w, h, PURPLE_BG, MSO_SHAPE.ROUNDED_RECTANGLE)
    txt(
        slide,
        x,
        y + Inches(0.15),
        w,
        Inches(0.8),
        value,
        size=30,
        color=accent,
        bold=True,
        align=PP_ALIGN.CENTER,
        anchor=MSO_ANCHOR.MIDDLE,
    )
    txt(slide, x, y + Inches(0.92), w, Inches(0.5), label, size=12, color=DARK, align=PP_ALIGN.CENTER)


def card(slide, x, y, w, h, title, lines, accent=PURPLE):
    rect(slide, x, y, w, h, PURPLE_BG, MSO_SHAPE.ROUNDED_RECTANGLE)
    rect(slide, x, y, Inches(0.12), h, accent, MSO_SHAPE.ROUNDED_RECTANGLE)
    txt(
        slide,
        x + Inches(0.3),
        y + Inches(0.16),
        w - Inches(0.45),
        Inches(0.5),
        title,
        size=15,
        color=PURPLE_DK,
        bold=True,
    )
    txt(
        slide,
        x + Inches(0.3),
        y + Inches(0.68),
        w - Inches(0.45),
        h - Inches(0.78),
        lines,
        size=12.5,
        color=DARK,
        space=4,
    )


def picture(slide, name, x, y, w=None, h=None, caption=None):
    p = logo(name)
    if not p:
        return
    kw = {}
    if w:
        kw["width"] = w
    if h:
        kw["height"] = h
    pic = slide.shapes.add_picture(p, x, y, **kw)
    # cadre fin
    fr = rect(slide, pic.left, pic.top, pic.width, pic.height, WHITE, MSO_SHAPE.RECTANGLE, line=PURPLE_LT)
    fr.fill.background()
    if caption:
        txt(
            slide,
            x,
            y + pic.height + Inches(0.05),
            pic.width,
            Inches(0.4),
            caption,
            size=11,
            color=GRAY,
            align=PP_ALIGN.CENTER,
            italic=True,
        )
    return pic


# =====================================================================
# 1 - TITRE
# =====================================================================
s = prs.slides.add_slide(BLANK)
bg(s)
rect(s, 0, 0, EMU_W, Inches(0.25), PURPLE)
rect(s, 0, Inches(7.25), EMU_W, Inches(0.25), PURPLE)
if logo("BANKOFAFRICA-LOGOO.png"):
    s.shapes.add_picture(logo("BANKOFAFRICA-LOGOO.png"), Inches(0.6), Inches(0.5), height=Inches(0.9))
rx = Inches(12.7)
for lg in ["Faculte.png", "tamayouz.png"]:
    if logo(lg):
        s.shapes.add_picture(logo(lg), rx - Inches(1.4), Inches(0.5), height=Inches(1.0))
        rx -= Inches(1.6)
txt(
    s,
    Inches(1),
    Inches(1.7),
    Inches(11.3),
    Inches(0.5),
    "UNIVERSITE IBN ZOHR  -  FACULTE DES SCIENCES  -  CENTRE D'EXCELLENCE IT",
    size=14,
    color=PURPLE,
    bold=True,
    align=PP_ALIGN.CENTER,
)
txt(
    s,
    Inches(1),
    Inches(2.2),
    Inches(11.3),
    Inches(0.5),
    "Projet de Fin d'Etudes - Master d'Excellence en Analytique de Donnees et IA",
    size=13,
    color=GRAY,
    align=PP_ALIGN.CENTER,
    italic=True,
)
rect(s, Inches(2.5), Inches(2.9), Inches(8.3), Pt(3), PURPLE)
txt(
    s,
    Inches(0.9),
    Inches(3.15),
    Inches(11.5),
    Inches(1.8),
    [
        "Plateforme MLOps de Detection des Risques Psychosociaux",
        ("par Machine Learning & Assistant Conversationnel (LLM)", {"size": 20, "color": PURPLE_LT, "bold": True}),
    ],
    size=27,
    color=PURPLE_DK,
    bold=True,
    align=PP_ALIGN.CENTER,
)
rect(s, Inches(2.5), Inches(4.9), Inches(8.3), Pt(3), PURPLE)
txt(
    s,
    Inches(1),
    Inches(5.1),
    Inches(11.3),
    Inches(0.5),
    "Presentee par :  RSSAIM SANAA            Soutenue le : 01/07/2026",
    size=15,
    color=DARK,
    bold=True,
    align=PP_ALIGN.CENTER,
)
txt(
    s,
    Inches(1),
    Inches(5.7),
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
    Inches(6.05),
    Inches(11.3),
    Inches(0.9),
    [
        "Pr. Youssef EL HABOUZ - President        Pr. Yassine AIT LAHCEN - Encadrant",
        "Pr. Abdelilah ET TALBY - Examinateur",
    ],
    size=12,
    color=GRAY,
    align=PP_ALIGN.CENTER,
    space=3,
)
notes(
    s,
    "Bonjour, Mesdames et Messieurs les membres du jury. Je suis Sanaa RSSAIM. "
    "Je vais vous presenter mon projet de fin d'etudes realise au sein de Bank of Africa : "
    "une plateforme MLOps de detection proactive des risques psychosociaux, combinant "
    "Machine Learning et un assistant conversationnel base sur un LLM. "
    "Ma presentation durera environ 20 minutes. Je reste a votre disposition pour vos questions a la fin.",
)

# =====================================================================
# 2 - PLAN
# =====================================================================
s = new(
    "Plan de la presentation",
    kicker="Sommaire",
    note="J'articule ma presentation en 7 parties : du contexte metier jusqu'aux resultats. "
    "Je commence par le contexte et la problematique, puis le cadre theorique des RPS, "
    "ensuite les donnees et la methodologie, la modelisation, l'architecture MLOps, "
    "la realisation, et enfin les resultats et perspectives.",
)
plan = [
    "Contexte, problematique & objectifs",
    "Cadre theorique des RPS & etat de l'art",
    "Donnees, labellisation & methodologie",
    "Modelisation Machine Learning & resultats",
    "Architecture MLOps (Airflow, MLflow, anti-fuite)",
    "Explicabilite, dashboard & assistant LLM",
    "Ethique, limites, perspectives & conclusion",
]
for i, p in enumerate(plan):
    yy = Inches(1.85) + Inches(0.72) * i
    rect(s, Inches(1.2), yy, Inches(0.5), Inches(0.5), PURPLE, MSO_SHAPE.OVAL)
    txt(
        s,
        Inches(1.2),
        yy,
        Inches(0.5),
        Inches(0.5),
        str(i + 1),
        size=16,
        color=WHITE,
        bold=True,
        align=PP_ALIGN.CENTER,
        anchor=MSO_ANCHOR.MIDDLE,
    )
    txt(s, Inches(1.95), yy, Inches(10.5), Inches(0.5), p, size=18, color=DARK, bold=True, anchor=MSO_ANCHOR.MIDDLE)

# =====================================================================
# PARTIE 1
# =====================================================================
divider("Contexte, problematique & objectifs", "Pourquoi detecter les RPS a la Bank of Africa ?")

# 3 - Contexte
s = new("Contexte : un enjeu humain et economique", kicker="Partie 1 - Contexte")
bullets(
    s,
    [
        "Les Risques PsychoSociaux (RPS) - stress, burnout, mal-etre - sont la 2e cause d'arret de travail.",
        "Dans le secteur bancaire : forte pression, objectifs, charge mentale elevee.",
        "La detection est aujourd'hui REACTIVE : on agit apres l'arret maladie ou la demission.",
        "Cout d'un depart : plusieurs mois de salaire (recrutement, formation, perte de competence).",
    ],
    y=Inches(1.8),
    size=17,
    gap=12,
)
kpi(s, Inches(0.9), Inches(5.0), Inches(3.6), "2e cause", "d'absenteisme au travail (OMS)")
kpi(s, Inches(4.85), Inches(5.0), Inches(3.6), "~5 000", "employes analyses")
kpi(s, Inches(8.8), Inches(5.0), Inches(3.6), "Reactif -> Proactif", "changement de paradigme", accent=GREEN)
notes(
    s,
    "Les risques psychosociaux sont devenus un enjeu majeur de sante au travail, "
    "2e cause d'absenteisme selon l'OMS. Le secteur bancaire est particulierement expose : "
    "pression commerciale, charge mentale. Aujourd'hui, la BOA detecte ces situations de maniere "
    "REACTIVE, c'est-a-dire trop tard : une fois l'arret maladie ou la demission survenus. "
    "Or chaque depart coute plusieurs mois de salaire. Mon objectif : passer d'une logique "
    "reactive a une logique PROACTIVE, en detectant les signaux faibles avant la crise.",
)

# 4 - Problematique & objectifs
s = new("Problematique & objectifs", kicker="Partie 1 - Cadrage")
card(
    s,
    Inches(0.8),
    Inches(1.75),
    Inches(11.6),
    Inches(1.4),
    "Question de recherche",
    [
        "Comment exploiter les donnees RH deja disponibles pour detecter PRECOCEMENT et de maniere "
        "AUTOMATIQUE les collaborateurs en risque psychosocial, tout en fournissant une explication "
        "actionnable aux equipes RH ?"
    ],
    accent=PURPLE,
)
txt(s, Inches(0.8), Inches(3.4), Inches(11), Inches(0.4), "Objectifs du projet", size=18, color=PURPLE_DK, bold=True)
objs = [
    ("Detecter", "un score de risque RPS par employe, chaque mois, automatiquement"),
    ("Expliquer", "les facteurs de risque en langage RH (pas une boite noire)"),
    ("Industrialiser", "un pipeline MLOps reproductible et reentraine automatiquement"),
    ("Assister", "les RH via un assistant conversationnel securise (LLM)"),
]
for i, (t, d) in enumerate(objs):
    x = Inches(0.8) + Inches(3.05) * i
    card(s, x, Inches(3.9), Inches(2.85), Inches(2.4), t, [d], accent=[PURPLE, PURPLE_LT, GREEN, PURPLE_DK][i])
notes(
    s,
    "Ma problematique : comment exploiter les donnees RH DEJA disponibles - sans nouvelle "
    "collecte couteuse - pour detecter precocement et automatiquement les employes a risque, "
    "tout en donnant une explication utile aux RH. "
    "J'ai fixe 4 objectifs : DETECTER un score mensuel, EXPLIQUER les facteurs en langage metier, "
    "INDUSTRIALISER le tout dans un pipeline MLOps reproductible, et ASSISTER les RH avec un "
    "assistant conversationnel. Ce sont ces 4 axes qui structurent tout mon travail.",
)

# 5 - Etat de l'art (point 8 du prof)
s = new("Etat de l'art : positionnement scientifique", kicker="Partie 1 - Litterature")
txt(
    s,
    Inches(0.8),
    Inches(1.65),
    Inches(11.6),
    Inches(0.4),
    "Travaux academiques recents sur la detection RPS / burnout par ML",
    size=15,
    color=PURPLE_DK,
    bold=True,
)
lit = [
    ("Feher (2024)", "Burnout enseignants (ML) - BMC Public Health"),
    ("Kim (2023)", "Depression employes coreens - Frontiers Public Health"),
    ("Hasan (2025)", "Stress au travail par ML + LLM - PLOS One"),
]
for i, (a, d) in enumerate(lit):
    card(s, Inches(0.8) + Inches(4.0) * i, Inches(2.1), Inches(3.75), Inches(1.5), a, [d], accent=PURPLE_LT)
txt(
    s,
    Inches(0.8),
    Inches(3.9),
    Inches(11.6),
    Inches(0.4),
    "Comparaison avec les solutions industrielles",
    size=15,
    color=PURPLE_DK,
    bold=True,
)
bullets(
    s,
    [
        "IBM Watson / Workday Peakon / Microsoft Viva : reposent sur des ENQUETES declaratives (sondages).",
        "Ma contribution : approche COMPORTEMENTALE, sur signaux objectifs du SIRH, en continu, sans solliciter le salarie.",
        "Originalite : couplage detection ML + assistant LLM + pipeline MLOps anti-fuite de bout en bout.",
    ],
    y=Inches(4.35),
    size=15,
    gap=9,
)
notes(
    s,
    "J'ai situe mon travail par rapport a la litterature. Trois etudes recentes - Feher 2024, "
    "Kim 2023 et Hasan 2025 - montrent que le ML detecte efficacement le burnout et la depression "
    "au travail ; Hasan combine meme ML et LLM, comme moi. "
    "Cote industriel, les solutions comme IBM Watson, Workday Peakon ou Microsoft Viva reposent sur "
    "des SONDAGES declaratifs. Ma difference : j'utilise des signaux COMPORTEMENTAUX objectifs deja "
    "presents dans le SIRH - absences, retards, conges - en continu et sans deranger le salarie. "
    "Mon originalite est le couplage complet : detection ML + assistant LLM + pipeline MLOps anti-fuite.",
)

# =====================================================================
# PARTIE 2
# =====================================================================
divider("Cadre theorique des RPS", "Ancrer chaque variable dans un modele clinique reconnu")

# 6 - Modeles cliniques
s = new("Des modeles cliniques aux variables", kicker="Partie 2 - Fondements")
models = [
    ("Karasek", "Demande / latitude / soutien -> charge & autonomie"),
    ("Siegrist (ERI)", "Desequilibre effort / recompense -> reconnaissance"),
    ("Maslach", "Epuisement, cynisme, perte d'accomplissement -> burnout"),
    ("Job Demands-Resources", "Ressources vs exigences -> desengagement"),
]
for i, (t, d) in enumerate(models):
    col, row = i % 2, i // 2
    card(
        s,
        Inches(0.8) + Inches(6.0) * col,
        Inches(1.85) + Inches(1.55) * row,
        Inches(5.6),
        Inches(1.35),
        t,
        [d],
        accent=[PURPLE, PURPLE_LT, RED, GREEN][i],
    )
txt(
    s,
    Inches(0.8),
    Inches(5.15),
    Inches(11.6),
    Inches(1.5),
    [
        ("Principe directeur :  ", {"bold": True, "color": PURPLE_DK, "size": 16}),
        (
            "chaque variable construite est la traduction mesurable d'un concept clinique valide. "
            "Le modele n'apprend pas du bruit, mais des indicateurs ancres scientifiquement.",
            {"size": 15},
        ),
    ],
    space=4,
)
notes(
    s,
    "Avant tout calcul, j'ai ancre mon travail dans la litterature clinique des RPS. "
    "Le modele de Karasek relie la charge et l'autonomie ; le modele Effort-Recompense de Siegrist "
    "explique le manque de reconnaissance ; Maslach definit le burnout par l'epuisement et le cynisme ; "
    "le modele Job Demands-Resources explique le desengagement. "
    "Le principe directeur est essentiel : CHAQUE variable que je construis est la traduction mesurable "
    "d'un concept clinique reconnu. Ainsi le modele n'apprend pas du bruit, mais des signaux valides "
    "scientifiquement - c'est ce qui donne du sens metier a mes predictions.",
)

# =====================================================================
# PARTIE 3
# =====================================================================
divider("Donnees, labellisation & methodologie", "Le coeur scientifique du projet")

# 7 - Donnees
s = new("Les donnees", kicker="Partie 3 - Donnees")
bullets(
    s,
    [
        "Jeu de donnees representatif reproduisant les distributions reelles du SIRH de la banque.",
        "~5 000 employes, structures en 15 tables relationnelles (PostgreSQL).",
        "Sources : absences, conges, evaluations, formations, pointage, sanctions, mobilites, hierarchie.",
        "Choix d'un jeu representatif : protection des donnees sensibles (RGPD / secret medical).",
    ],
    y=Inches(1.75),
    w=Inches(7.2),
    size=15.5,
    gap=10,
)
picture(s, "diagramme_classes.png", Inches(8.2), Inches(1.7), w=Inches(4.6), caption="Modele de donnees - 15 tables")
notes(
    s,
    "Mon jeu de donnees est representatif : il reproduit fidelement les distributions reelles "
    "du systeme RH de la banque - absences, conges, evaluations, formations, pointage, sanctions. "
    "Il couvre environ 5 000 employes, organises en 15 tables relationnelles sous PostgreSQL. "
    "J'insiste sur un point : j'ai travaille sur un jeu representatif plutot que sur des donnees "
    "nominatives, car ces informations - notamment medicales - sont extremement sensibles et "
    "protegees par le RGPD. La methodologie reste strictement identique sur des donnees reelles.",
)

# 8 - Feature engineering
s = new("Feature engineering : 88 variables", kicker="Partie 3 - Variables")
bullets(
    s,
    [
        "A partir des donnees brutes, ~88 variables construites par employe.",
        "Chaque famille traduit un modele clinique du chapitre 1 :",
        ("Absenteisme : nombre, duree, irregularite, certificats psychiatriques (Karasek, OMS)", 1),
        ("Charge : heures supplementaires, jours travailles (Karasek)", 1),
        ("Performance : note N+1, ecart auto/N+1 (Siegrist - ERI)", 1),
        ("Developpement : formations suivies / absentes (JD-R)", 1),
        ("Organisationnel : changements de manager, sanctions, retards (INRS, Maslach)", 1),
    ],
    y=Inches(1.75),
    size=16,
    gap=8,
)
notes(
    s,
    "A partir de ces donnees brutes, j'ai construit environ 88 variables caracterisant le "
    "comportement de chaque employe. Elles sont regroupees en familles, et chaque famille traduit "
    "directement un modele clinique : l'absenteisme et la charge renvoient a Karasek, la performance "
    "au desequilibre effort-recompense de Siegrist, le developpement au modele Job Demands-Resources, "
    "et les facteurs organisationnels a l'INRS et Maslach. "
    "C'est cette traçabilite theorique qui distingue mon feature engineering d'une simple extraction "
    "de colonnes.",
)

# 9 - Labellisation / weak supervision (POINT 1 du prof)
s = new("Labellisation par supervision faible", kicker="Partie 3 - Methodologie")
card(
    s,
    Inches(0.8),
    Inches(1.7),
    Inches(11.6),
    Inches(1.5),
    "Le defi : aucune etiquette RPS n'existe en base",
    [
        "Les RH IDENTIFIENT les departs d'origine psychosociale a partir des memes signaux "
        "(retards, absences, certificats), mais cette appreciation N'EST JAMAIS consignee. "
        "La verite terrain existe dans l'expertise humaine, sans etre materialisee en donnee."
    ],
    accent=RED,
)
txt(
    s,
    Inches(0.8),
    Inches(3.45),
    Inches(11.6),
    Inches(0.4),
    "Solution : weak supervision (paradigme Snorkel)",
    size=16,
    color=PURPLE_DK,
    bold=True,
)
bullets(
    s,
    [
        "On encode le savoir expert sous forme de fonctions de labellisation (regles programmatiques).",
        "Snorkel combine plusieurs regles via un label model -> etiquettes probabilistes debruitees.",
        "Mon choix : une fonction deterministe UNIQUE, pour la transparence et l'auditabilite (au prix d'une moindre robustesse au bruit).",
    ],
    y=Inches(3.9),
    size=14.5,
    gap=8,
)
notes(
    s,
    "Point central et methodologique. Le defi : aucune etiquette 'RPS' n'existe en base. "
    "Mes echanges avec les RH ont revele un constat cle : elles identifient bien les departs "
    "psychosociaux, en utilisant precisement les memes signaux que moi - retards, absences, "
    "certificats - mais elles ne consignent JAMAIS cette appreciation. La verite terrain existe "
    "dans l'expertise humaine, sans etre enregistree. "
    "Ma solution est la supervision faible, le paradigme de Snorkel : on encode le savoir expert "
    "sous forme de regles programmatiques. Snorkel combine plusieurs regles via un label model. "
    "J'ai fait le choix d'une regle deterministe UNIQUE : je privilegie la transparence et "
    "l'auditabilite, quitte a etre moins robuste au bruit qu'une combinaison de regles.",
)

# 10 - Test de sensibilite (POINT 2 du prof)
s = new("Test de sensibilite de la labellisation", kicker="Partie 3 - Robustesse")
bullets(
    s,
    [
        "Crainte legitime : les seuils choisis sont-ils arbitraires ?",
        "Test : faire varier les seuils (configuration stricte / nominale / souple) et mesurer la stabilite.",
    ],
    y=Inches(1.7),
    w=Inches(7.0),
    size=15.5,
    gap=10,
)
kpi(s, Inches(0.9), Inches(3.2), Inches(3.3), "94,4 %", "accord global entre configurations", accent=GREEN)
kpi(s, Inches(4.45), Inches(3.2), Inches(3.3), "Jaccard >= 0,94", "stabilite de l'etiquetage", accent=GREEN)
txt(
    s,
    Inches(0.9),
    Inches(5.0),
    Inches(7.0),
    Inches(1.6),
    [
        ("Conclusion :  ", {"bold": True, "color": PURPLE_DK, "size": 15}),
        (
            "le classement des employes a risque ne depend quasiment pas du choix precis des seuils. "
            "La labellisation est ROBUSTE, pas arbitraire.",
            {"size": 14},
        ),
    ],
    space=4,
)
picture(
    s,
    "sensibilite.png",
    Inches(8.2),
    Inches(1.7),
    w=Inches(4.6),
    caption="Variation des seuils -> etiquetage quasi inchange",
)
notes(
    s,
    "Une crainte legitime du jury : mes seuils sont-ils arbitraires ? Pour y repondre, j'ai mene "
    "un test de sensibilite. J'ai fait varier les seuils selon trois configurations - stricte, "
    "nominale, souple - et mesure la stabilite de l'etiquetage. "
    "Resultat : l'accord global atteint 94,4 %, et l'indice de Jaccard reste superieur ou egal a 0,94. "
    "Autrement dit, le groupe d'employes identifies a risque reste quasiment le meme quel que soit le "
    "seuil. La labellisation est donc robuste, ce n'est pas un choix arbitraire de parametres.",
)

# 11 - Data leakage (POINT 3 du prof)
s = new("Discussion : risque de circularite (data leakage)", kicker="Partie 3 - Honnetete scientifique")
card(
    s,
    Inches(0.8),
    Inches(1.7),
    Inches(11.6),
    Inches(1.55),
    "Le probleme assume",
    [
        "Certains signaux qui CONSTRUISENT la cible Attrition_PSY (certificats, absences, retards) "
        "figurent aussi parmi les variables d'ENTREE. Le modele peut donc apprendre en partie a "
        "reproduire la regle -> performances optimistes (data leakage), inherent a la supervision faible."
    ],
    accent=RED,
)
bullets(
    s,
    [
        "Limite ASSUMEE et documentee dans le rapport (transparence).",
        "Protocole de validation propose : ablation -> reentrainer sans les signaux du label et verifier qu'un signal reel subsiste.",
        "Solution de reference (perspective) : un label INDEPENDANT (confirmation RH, entretien de depart, ou questionnaire MBI).",
        "En production : le modele s'applique a des actifs NON etiquetes -> il hierarchise le risque, il ne diagnostique pas.",
    ],
    y=Inches(3.5),
    size=14.5,
    gap=9,
)
notes(
    s,
    "Je tiens a aborder moi-meme un point methodologique delicat, par honnetete scientifique. "
    "Certains signaux qui servent a CONSTRUIRE ma cible - certificats, absences, retards - figurent "
    "aussi parmi mes variables d'entree. Cela cree une circularite, un data leakage : le modele peut "
    "apprendre en partie a reproduire ma regle, ce qui rend les performances optimistes. "
    "C'est inherent a la supervision faible, et je l'assume explicitement dans le rapport. "
    "Je propose un protocole d'ablation pour le mesurer : reentrainer sans ces signaux et voir si un "
    "pouvoir predictif subsiste. La solution de reference serait un label independant, comme le "
    "questionnaire MBI - c'est une perspective. Enfin, en production, le modele s'applique a des employes "
    "actifs non etiquetes : il HIERARCHISE un risque pour aider la decision RH, il ne pose aucun diagnostic.",
)

# =====================================================================
# PARTIE 4
# =====================================================================
divider("Modelisation Machine Learning & resultats", "Du desequilibre des classes au modele champion")

# 12 - SMOTE
s = new("Gerer le desequilibre : SMOTE", kicker="Partie 4 - Pre-traitement")
bullets(
    s,
    [
        "Les cas a risque sont minoritaires -> sans correction, le modele les ignore.",
        "SMOTE genere des exemples synthetiques par interpolation entre voisins de la classe minoritaire.",
        "Point cle (anti-fuite) : SMOTE applique UNIQUEMENT sur le train, APRES le split train/test.",
        "Le test reste intact et representatif -> evaluation honnete, aucune fuite de donnees.",
        "Complement : class_weight = balanced sur les algorithmes qui le supportent.",
    ],
    y=Inches(1.8),
    size=16,
    gap=11,
)
txt(
    s,
    Inches(0.8),
    Inches(5.9),
    Inches(11.6),
    Inches(0.7),
    [
        ("A retenir :  ", {"bold": True, "color": RED, "size": 15}),
        ("SMOTE APRES le split - jamais avant. C'est la garantie d'une evaluation non biaisee.", {"size": 15}),
    ],
)
notes(
    s,
    "Mes classes sont desequilibrees : les employes a risque sont minoritaires. Sans correction, "
    "le modele predirait 'aucun risque' pour tout le monde. J'utilise SMOTE, qui genere des exemples "
    "synthetiques par interpolation entre voisins de la classe rare. "
    "Le point crucial, souvent piege en soutenance : SMOTE est applique UNIQUEMENT sur l'ensemble "
    "d'entrainement, APRES le decoupage train/test. L'ensemble de test reste intact et representatif "
    "de la realite, ce qui garantit une evaluation honnete, sans fuite. J'ai complete par class_weight "
    "balanced. A retenir : SMOTE apres le split, jamais avant.",
)

# 13 - Champion / Challenger
s = new("Selection de modeles : Champion / Challenger", kicker="Partie 4 - Selection")
bullets(
    s,
    [
        "Plusieurs algorithmes mis en COMPETITION : RandomForest, GradientBoosting, etc.",
        "Methodes d'ensemble d'arbres : etat de l'art sur donnees tabulaires heterogenes.",
        "Le meilleur (AUC) devient candidat ; s'il bat le Champion en place, il est promu au cycle suivant.",
        "Selection independante pour CHAQUE cible (Attrition et Attrition_PSY).",
    ],
    y=Inches(1.8),
    w=Inches(7.2),
    size=15.5,
    gap=11,
)
card(
    s,
    Inches(8.1),
    Inches(1.85),
    Inches(4.4),
    Inches(2.0),
    "Attrition",
    ["Champion : GradientBoosting", "AUC = 0,9455"],
    accent=PURPLE,
)
card(
    s,
    Inches(8.1),
    Inches(4.05),
    Inches(4.4),
    Inches(2.0),
    "Attrition_PSY",
    ["Champion : RandomForest", "AUC = 0,9794"],
    accent=GREEN,
)
notes(
    s,
    "Je n'ai pas impose un algorithme : je les ai mis en competition selon une logique "
    "Champion/Challenger. J'utilise des methodes d'ensemble d'arbres - RandomForest, GradientBoosting - "
    "qui sont l'etat de l'art sur des donnees tabulaires. Le meilleur en AUC devient candidat, et s'il "
    "depasse le champion en place, il est promu. Cette selection est faite separement pour mes deux "
    "cibles : pour l'Attrition c'est GradientBoosting qui gagne avec une AUC de 0,94, et pour "
    "Attrition_PSY c'est RandomForest avec 0,98.",
)

# 14 - Resultats
s = new("Resultats : deux cibles complementaires", kicker="Partie 4 - Performances")
picture(
    s,
    "train_attrition.png",
    Inches(0.7),
    Inches(1.7),
    w=Inches(5.9),
    caption="Cible Attrition - champion GradientBoosting",
)
picture(
    s, "train_psy.png", Inches(6.9), Inches(1.7), w=Inches(5.9), caption="Cible Attrition_PSY - champion RandomForest"
)
kpi(s, Inches(1.6), Inches(5.4), Inches(4.0), "AUC 0,9455", "Attrition (turnover)")
kpi(s, Inches(7.8), Inches(5.4), Inches(4.0), "AUC 0,9794", "Attrition_PSY (RPS)", accent=GREEN)
notes(
    s,
    "Voici mes resultats sur les deux cibles. L'AUC, ou aire sous la courbe ROC, mesure la capacite "
    "a distinguer les deux classes ; je l'ai choisie plutot que l'accuracy, trompeuse en cas de "
    "desequilibre. Pour l'Attrition, mon champion GradientBoosting atteint 0,9455. Pour la cible "
    "psychosociale, RandomForest atteint 0,9794. "
    "Je rappelle honnetement que l'AUC de Attrition_PSY est partiellement optimiste a cause de la "
    "circularite que j'ai evoquee - c'est une limite que j'assume.",
)

# =====================================================================
# PARTIE 5
# =====================================================================
divider("Architecture MLOps", "Industrialiser : de l'experimentation a la production")

# 15 - Architecture globale
s = new("Architecture de la plateforme", kicker="Partie 5 - Vue d'ensemble")
picture(s, "Arch.png", Inches(2.0), Inches(1.7), w=Inches(9.3), caption="Architecture MLOps conteneurisee (Docker)")
txt(
    s,
    Inches(0.8),
    Inches(6.35),
    Inches(11.6),
    Inches(0.8),
    [
        ("Stack :  ", {"bold": True, "color": PURPLE_DK, "size": 14}),
        (
            "PostgreSQL (donnees) - Airflow (orchestration) - MLflow (suivi & registre) - "
            "MinIO (stockage modeles) - Streamlit (dashboard) - le tout conteneurise avec Docker.",
            {"size": 14},
        ),
    ],
)
notes(
    s,
    "Mon projet n'est pas qu'un notebook : c'est une plateforme industrialisee, entierement "
    "conteneurisee avec Docker. PostgreSQL stocke les donnees, Airflow orchestre le pipeline, "
    "MLflow assure le suivi des experiences et le registre des modeles, MinIO stocke les modeles "
    "entraines, et Streamlit fournit le tableau de bord pour les RH. Chaque composant est un service "
    "isole, ce qui rend la solution reproductible et deployable.",
)

# 16 - DAG anti-fuite (point fort)
s = new("Pipeline anti-fuite : predire puis reentrainer", kicker="Partie 5 - Innovation")
picture(s, "DAG.png", Inches(7.1), Inches(1.7), w=Inches(5.7), caption="DAG Airflow mensuel - 2 phases paralleles")
bullets(
    s,
    [
        "DAG mensuel scinde en DEUX phases paralleles depuis le meme point d'extraction :",
        ("Phase 1 : le Champion ACTUEL predit les risques du mois.", 1),
        ("Phase 2 : de nouveaux modeles (Challengers) s'entrainent.", 1),
        "Regle d'or : un nouveau modele n'est JAMAIS promu immediatement.",
        "Il ne devient Champion qu'au cycle SUIVANT -> aucune fuite temporelle, predictions reproductibles.",
    ],
    x=Inches(0.7),
    y=Inches(1.75),
    w=Inches(6.3),
    size=14.5,
    gap=9,
)
notes(
    s,
    "Voici l'innovation dont je suis la plus fiere, et un point que le jury appreciera. "
    "Un pipeline naif entrainerait un modele sur les donnees du mois, puis predirait avec ce meme "
    "modele : c'est une fuite de donnees, le modele a deja vu ce qu'il doit predire. "
    "Ma solution : un DAG mensuel scinde en deux phases paralleles. La phase 1 utilise le champion "
    "ACTUEL pour predire. La phase 2 entraine de nouveaux challengers. La regle d'or : un nouveau "
    "modele n'est jamais promu immediatement, il ne devient champion qu'au cycle suivant. Cette "
    "separation stricte entre le modele qui predit et ceux qui s'entrainent garantit l'absence de "
    "fuite temporelle et la reproductibilite.",
)

# 17 - MLflow
s = new("Suivi & gouvernance des modeles : MLflow", kicker="Partie 5 - Tracabilite")
picture(
    s, "mlflow_runs.png", Inches(0.7), Inches(1.75), w=Inches(6.0), caption="Comparaison des runs (AUC, parametres)"
)
picture(
    s,
    "mlflow_registry.png",
    Inches(7.0),
    Inches(1.75),
    w=Inches(5.8),
    caption="Model Registry - versions & stage Champion",
)
bullets(
    s,
    [
        "Chaque entrainement est trace : parametres, metriques, artefacts.",
        "Le Model Registry gere les versions et la promotion Champion -> rollback possible.",
        "Reentrainement automatique chaque mois -> le modele suit l'evolution reelle de la population (anti-drift).",
    ],
    y=Inches(5.35),
    size=13.5,
    gap=7,
)
notes(
    s,
    "MLflow assure la tracabilite et la gouvernance. Chaque entrainement enregistre ses parametres, "
    "ses metriques et ses artefacts : je peux comparer tous mes runs. Le Model Registry gere les "
    "versions et la promotion du champion, avec possibilite de revenir en arriere - le rollback. "
    "Enfin, le reentrainement automatique mensuel permet au modele de suivre l'evolution reelle de la "
    "population, ce qui me protege de la derive, le model drift.",
)

# =====================================================================
# PARTIE 6
# =====================================================================
divider("Explicabilite, dashboard & assistant LLM", "Rendre l'IA utile et utilisable par les RH")

# 18 - Scoring & explicabilite (honnete)
s = new("Du score a l'explication actionnable", kicker="Partie 6 - Explicabilite")
bullets(
    s,
    [
        "Le score brut du modele est recalibre en un indice lisible 0-100 (classement par percentile).",
        "Chaque alerte est accompagnee d'une EXPLICATION en langage RH (module compute_causes_rh) :",
        ("analyse des valeurs brutes + seuils cliniques -> facteurs concrets, tries par priorite", 1),
        ("ex : '2 certificats psychiatriques', '9 retards', 'solde de conges a 1 jour'", 1),
        "Distinction honnete : c'est une JUSTIFICATION CLINIQUE (memes signaux que le modele),",
        ("pas une attribution formelle du score (type SHAP) -> SHAP prevu en perspective.", 1),
    ],
    x=Inches(0.7),
    y=Inches(1.75),
    w=Inches(7.0),
    size=14.5,
    gap=8,
)
picture(s, "facteur.png", Inches(8.0), Inches(1.8), w=Inches(4.7), caption="Facteurs de risque expliques au RH")
notes(
    s,
    "Un score seul ne sert a rien si le RH ne le comprend pas. Je recalibre donc le score en un "
    "indice lisible de 0 a 100, par classement percentile. Surtout, chaque alerte est accompagnee "
    "d'une explication en langage RH, generee par mon module compute_causes_rh : il analyse les "
    "valeurs brutes de l'employe au regard de seuils cliniques et liste les facteurs concrets, comme "
    "'2 certificats psychiatriques' ou '9 retards', tries par priorite. "
    "Je suis honnete sur la nature de cette explication : c'est une justification CLINIQUE, fondee sur "
    "les memes signaux que ceux appris par le modele, et non une attribution formelle du score comme le "
    "ferait SHAP. SHAP est prevu en perspective pour expliquer directement la decision du modele.",
)

# 19 - Dashboard
s = new("Tableau de bord RH (Streamlit)", kicker="Partie 6 - Realisation")
picture(s, "dash1.png", Inches(0.7), Inches(1.75), w=Inches(6.0), caption="Vue d'ensemble - indicateurs cles")
picture(s, "alert.png", Inches(7.0), Inches(1.75), w=Inches(5.8), caption="Liste des employes a risque & alertes")
bullets(
    s,
    [
        "Vue d'ensemble, hierarchie, fiches employes, alertes, suivi du pipeline et des modeles.",
        "Alertes par email (templates HTML) vers les RH pour les cas critiques.",
    ],
    y=Inches(5.4),
    size=14,
    gap=8,
)
notes(
    s,
    "Toute cette chaine se materialise dans un tableau de bord Streamlit destine aux RH. "
    "On y trouve une vue d'ensemble avec les indicateurs cles, la hierarchie, les fiches "
    "individuelles, la liste des employes a risque, et le suivi du pipeline et des modeles. "
    "Pour les cas critiques, le systeme envoie automatiquement des alertes par email aux RH, "
    "avec des templates HTML clairs. L'outil est pense pour etre utilise au quotidien, pas par un "
    "data scientist.",
)

# 20 - Assistant LLM + securite (point 4)
s = new("Assistant conversationnel & securite", kicker="Partie 6 - LLM / Securite")
bullets(
    s,
    [
        "Assistant text-to-SQL : traduit une question en langage naturel en requete SQL sur la vraie base.",
        "La reponse vient des DONNEES reelles -> hallucinations fortement reduites.",
        "Securite (defense en profondeur) face aux injections SQL :",
        ("seules les requetes SELECT / WITH sont autorisees,", 1),
        ("blocage des commentaires (--, /* */), des requetes empilees (;) et des mots-cles dangereux,", 1),
        ("detection par frontieres de mots + acces en lecture seule.", 1),
    ],
    x=Inches(0.7),
    y=Inches(1.75),
    w=Inches(7.0),
    size=14,
    gap=7,
)
picture(s, "securite_sql.png", Inches(8.0), Inches(1.8), w=Inches(4.7), caption="Filtrage des requetes dangereuses")
notes(
    s,
    "Dernier composant : un assistant conversationnel pour les RH. Il fait du text-to-SQL : il "
    "traduit une question en francais en requete SQL executee sur la vraie base. La reponse vient "
    "donc des donnees reelles, ce qui reduit fortement le risque d'hallucination du LLM. "
    "La securite a ete une preoccupation forte. Suite a une remarque, j'ai renforce la defense en "
    "profondeur contre les injections SQL : seules les requetes SELECT ou WITH passent, je bloque les "
    "commentaires, les requetes empilees avec point-virgule, et les mots-cles dangereux par detection "
    "avec frontieres de mots, le tout en acces lecture seule.",
)

# =====================================================================
# PARTIE 7
# =====================================================================
divider("Ethique, limites, perspectives & conclusion", "Un usage responsable de l'IA au service de l'humain")

# 21 - Ethique
s = new("Ethique & conformite", kicker="Partie 7 - Responsabilite")
cards = [
    ("Aide a la decision", "Hierarchisation du risque, JAMAIS un diagnostic ni une decision automatisee."),
    ("Donnees professionnelles", "Absences, evaluations - pas la vie privee. Agregats uniquement."),
    ("Finalite bienveillante", "Declencher un accompagnement RH preventif, jamais une sanction."),
    ("Conformite RGPD / CNDP", "Base legale, information des salaries et DPIA requises avant production."),
]
for i, (t, d) in enumerate(cards):
    col, row = i % 2, i // 2
    card(
        s,
        Inches(0.8) + Inches(6.0) * col,
        Inches(1.85) + Inches(1.75) * row,
        Inches(5.6),
        Inches(1.55),
        t,
        [d],
        accent=[PURPLE, GREEN, PURPLE_LT, RED][i],
    )
notes(
    s,
    "Scorer psychologiquement des salaries souleve des questions ethiques que j'ai prises au serieux. "
    "Quatre garde-fous : d'abord, le systeme est une AIDE A LA DECISION, il hierarchise un risque mais "
    "ne pose jamais de diagnostic ni de decision automatique. Ensuite, il n'utilise que des donnees "
    "professionnelles agregees, pas la vie privee. Sa finalite est bienveillante : declencher un "
    "accompagnement, jamais une sanction - un faux positif mene au pire a un entretien RH. Enfin, un "
    "deploiement reel exigerait une base legale, l'information des salaries et une analyse d'impact, "
    "conformement au RGPD et a la CNDP.",
)

# 22 - Limites & perspectives
s = new("Limites assumees & perspectives", kicker="Partie 7 - Recul critique")
txt(s, Inches(0.8), Inches(1.7), Inches(5.7), Inches(0.4), "Limites assumees", size=17, color=RED, bold=True)
bullets(
    s,
    [
        "Circularite liee a la supervision faible.",
        "Explicabilite : justification clinique, pas encore SHAP.",
        "Conformite RGPD/CNDP a formaliser.",
        "Jeu de donnees representatif (pas de prod reelle).",
    ],
    x=Inches(0.8),
    y=Inches(2.15),
    w=Inches(5.7),
    size=14.5,
    gap=9,
)
txt(s, Inches(6.9), Inches(1.7), Inches(5.7), Inches(0.4), "Perspectives", size=17, color=GREEN, bold=True)
bullets(
    s,
    [
        "Ablation + validation par questionnaire MBI.",
        "Integrer SHAP pour l'explicabilite du modele.",
        "Surveillance automatique du drift.",
        "Enrichir les donnees (enquetes, medecine du travail).",
    ],
    x=Inches(6.9),
    y=Inches(2.15),
    w=Inches(5.7),
    size=14.5,
    gap=9,
)
notes(
    s,
    "Je termine avec un recul critique. Je n'occulte aucune limite : la circularite liee a la "
    "supervision faible, une explicabilite encore au stade de justification clinique, la conformite "
    "RGPD a formaliser, et un jeu de donnees representatif. "
    "Mais chaque limite ouvre une perspective concrete : valider par ablation et questionnaire MBI, "
    "integrer SHAP, surveiller automatiquement le drift, et enrichir les donnees avec des enquetes "
    "d'engagement. Aucune de ces limites ne remet en cause ma contribution principale, qui est "
    "l'architecture MLOps de bout en bout.",
)

# 23 - Conclusion
s = new("Conclusion", kicker="Partie 7 - Bilan")
bullets(
    s,
    [
        "Une plateforme MLOps complete et industrialisee pour la prevention des RPS.",
        "Pipeline automatise anti-fuite + reentrainement continu (Airflow / MLflow).",
        "Detection ML sur deux cibles, avec explication metier des alertes.",
        "Assistant conversationnel securise pour les RH (LLM / text-to-SQL).",
        "Demarche transparente : limites documentees, choix methodologiques justifies.",
    ],
    y=Inches(1.8),
    size=16.5,
    gap=12,
)
txt(
    s,
    Inches(0.8),
    Inches(6.0),
    Inches(11.6),
    Inches(0.9),
    [
        ("Au-dela de la technique :  ", {"bold": True, "color": PURPLE_DK, "size": 15}),
        (
            "mettre la donnee et l'IA au service de l'humain, pour un environnement de travail plus sain.",
            {"size": 15, "italic": True},
        ),
    ],
)
notes(
    s,
    "Pour conclure, j'ai concu une plateforme MLOps complete et industrialisee pour la prevention "
    "des RPS : un pipeline automatise anti-fuite avec reentrainement continu, une detection ML sur "
    "deux cibles avec explication metier, et un assistant conversationnel securise. "
    "J'ai mene une demarche transparente, en documentant mes limites et en justifiant mes choix. "
    "Au-dela de la technique, mon ambition etait de mettre la donnee et l'IA au service de l'humain, "
    "pour contribuer a un environnement de travail plus sain. Je vous remercie de votre attention.",
)

# 24 - Merci / questions
s = prs.slides.add_slide(BLANK)
bg(s, PURPLE)
rect(s, 0, Inches(3.25), EMU_W, Inches(1.0), PURPLE_DK)
txt(
    s,
    Inches(1),
    Inches(2.3),
    Inches(11.3),
    Inches(1.0),
    "Merci de votre attention",
    size=40,
    color=WHITE,
    bold=True,
    align=PP_ALIGN.CENTER,
    anchor=MSO_ANCHOR.MIDDLE,
)
txt(
    s,
    Inches(1),
    Inches(3.45),
    Inches(11.3),
    Inches(0.6),
    "Je suis a votre disposition pour vos questions",
    size=18,
    color=PURPLE_BG,
    align=PP_ALIGN.CENTER,
    anchor=MSO_ANCHOR.MIDDLE,
)
txt(
    s,
    Inches(1),
    Inches(5.0),
    Inches(11.3),
    Inches(0.5),
    "RSSAIM SANAA  -  PFE 2025/2026  -  Bank of Africa",
    size=14,
    color=WHITE,
    align=PP_ALIGN.CENTER,
    bold=True,
)
notes(
    s,
    "Je vous remercie de votre attention et je suis prete a repondre a toutes vos questions. "
    "(Reflexe : ecouter la question en entier, reformuler si besoin, et toujours ASSUMER les "
    "limites avec calme et confiance.)",
)

# ---------- Save ----------
out = "Soutenance_PFE_RPS_BOA_18sur20.pptx"
prs.save(out)
print("OK ->", out, "|", len(prs.slides.__iter__.__self__._sldIdLst), "slides")
