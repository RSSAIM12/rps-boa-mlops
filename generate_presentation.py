#!/usr/bin/env python3
"""
===============================================================================
  GÉNÉRATEUR DE PRÉSENTATION PowerPoint — Projet RPS BOA
  Plateforme MLOps de Détection Proactive des Risques Psychosociaux
  Bank of Africa — PFE Master d'Excellence ADIA, Université Ibn Zohr
===============================================================================
  Auteur  : Sanaa RSSAIM
  Style   : Expert Data/IA & Professeur académique
===============================================================================
"""

import os

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

# ─── PALETTE DE COULEURS ────────────────────────────────────────────────────
BOA_BLUE = RGBColor(0x00, 0x33, 0xA0)  # Bleu BOA principal
BOA_BLUE_DARK = RGBColor(0x00, 0x1B, 0x5C)  # Bleu foncé
BOA_BLUE_LIGHT = RGBColor(0x1A, 0x4F, 0xCE)  # Bleu clair
BOA_GOLD = RGBColor(0xC6, 0xA3, 0x50)  # Or BOA
BOA_GOLD_LIGHT = RGBColor(0xE0, 0xC2, 0x78)  # Or clair
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BLACK = RGBColor(0x1A, 0x20, 0x2C)
DARK_BG = RGBColor(0x0F, 0x17, 0x2A)  # Fond sombre
GRAY_LIGHT = RGBColor(0xF0, 0xF2, 0xF5)
GRAY_MED = RGBColor(0x94, 0xA3, 0xB8)
GRAY_DARK = RGBColor(0x47, 0x55, 0x69)
RED = RGBColor(0xEF, 0x44, 0x44)
ORANGE = RGBColor(0xF9, 0x73, 0x16)
YELLOW = RGBColor(0xEA, 0xB3, 0x08)
GREEN = RGBColor(0x22, 0xC5, 0x5E)
VIOLET_UIZ = RGBColor(0x70, 0x30, 0xA0)  # Violet université


# ─── HELPERS ─────────────────────────────────────────────────────────────────


def set_slide_bg(slide, color):
    """Définir la couleur de fond d'un slide."""
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_shape_rect(slide, left, top, width, height, fill_color, border_color=None):
    """Ajouter un rectangle rempli."""
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if border_color:
        shape.line.color.rgb = border_color
        shape.line.width = Pt(1)
    else:
        shape.line.fill.background()
    return shape


def add_rounded_rect(slide, left, top, width, height, fill_color, border_color=None):
    """Ajouter un rectangle arrondi."""
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if border_color:
        shape.line.color.rgb = border_color
        shape.line.width = Pt(1)
    else:
        shape.line.fill.background()
    return shape


def add_text_box(
    slide,
    left,
    top,
    width,
    height,
    text,
    font_size=14,
    bold=False,
    color=BLACK,
    alignment=PP_ALIGN.LEFT,
    font_name="Calibri",
):
    """Ajouter une zone de texte."""
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(font_size)
    p.font.bold = bold
    p.font.color.rgb = color
    p.font.name = font_name
    p.alignment = alignment
    return txBox


def add_bullet_text(
    slide,
    left,
    top,
    width,
    height,
    items,
    font_size=13,
    color=BLACK,
    spacing=Pt(6),
    font_name="Calibri",
    bullet_char="▸",
):
    """Ajouter une liste à puces."""
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True

    for i, item in enumerate(items):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = f"{bullet_char} {item}"
        p.font.size = Pt(font_size)
        p.font.color.rgb = color
        p.font.name = font_name
        p.space_after = spacing
    return txBox


def add_kpi_card(slide, left, top, width, height, icon, value, label, accent_color=BOA_BLUE):
    """Ajouter une carte KPI stylisée."""
    # Fond blanc
    card = add_rounded_rect(slide, left, top, width, height, WHITE, GRAY_LIGHT)
    # Barre accent en haut
    add_shape_rect(slide, left + Inches(0.05), top + Inches(0.05), width - Inches(0.1), Inches(0.06), accent_color)
    # Icône
    add_text_box(
        slide,
        left + Inches(0.15),
        top + Inches(0.18),
        Inches(0.5),
        Inches(0.4),
        icon,
        font_size=22,
        alignment=PP_ALIGN.CENTER,
    )
    # Valeur
    add_text_box(
        slide,
        left + Inches(0.15),
        top + Inches(0.55),
        width - Inches(0.3),
        Inches(0.35),
        value,
        font_size=20,
        bold=True,
        color=BOA_BLUE_DARK,
        alignment=PP_ALIGN.CENTER,
    )
    # Label
    add_text_box(
        slide,
        left + Inches(0.1),
        top + Inches(0.9),
        width - Inches(0.2),
        Inches(0.35),
        label,
        font_size=9,
        color=GRAY_DARK,
        alignment=PP_ALIGN.CENTER,
    )
    return card


def add_section_header(slide, number, title, subtitle=""):
    """Ajouter un header de section sur fond bleu."""
    set_slide_bg(slide, BOA_BLUE_DARK)
    # Numéro
    add_text_box(
        slide,
        Inches(0.8),
        Inches(1.5),
        Inches(8),
        Inches(0.8),
        f"— {number} —",
        font_size=18,
        color=BOA_GOLD,
        alignment=PP_ALIGN.CENTER,
        bold=True,
    )
    # Titre
    add_text_box(
        slide,
        Inches(0.8),
        Inches(2.2),
        Inches(8),
        Inches(1.2),
        title,
        font_size=36,
        bold=True,
        color=WHITE,
        alignment=PP_ALIGN.CENTER,
    )
    if subtitle:
        add_text_box(
            slide,
            Inches(1.2),
            Inches(3.4),
            Inches(7),
            Inches(0.8),
            subtitle,
            font_size=16,
            color=GRAY_MED,
            alignment=PP_ALIGN.CENTER,
        )
    # Ligne or décorative
    add_shape_rect(slide, Inches(3.5), Inches(4.3), Inches(2.5), Inches(0.04), BOA_GOLD)


def add_footer(slide, text="Sanaa RSSAIM — PFE Master ADIA — Bank of Africa — 2025/2026"):
    """Ajouter un pied de page."""
    add_text_box(
        slide,
        Inches(0.3),
        Inches(6.85),
        Inches(9),
        Inches(0.3),
        text,
        font_size=8,
        color=GRAY_MED,
        alignment=PP_ALIGN.CENTER,
    )


def add_slide_title_bar(slide, title, with_bg=True):
    """Barre de titre en haut du slide."""
    if with_bg:
        add_shape_rect(slide, Inches(0), Inches(0), Inches(10), Inches(0.95), BOA_BLUE_DARK)
        add_shape_rect(slide, Inches(0), Inches(0.90), Inches(10), Inches(0.05), BOA_GOLD)
    add_text_box(
        slide,
        Inches(0.5),
        Inches(0.15),
        Inches(9),
        Inches(0.65),
        title,
        font_size=22,
        bold=True,
        color=WHITE,
        alignment=PP_ALIGN.LEFT,
    )


def add_table(slide, left, top, width, height, headers, rows, header_color=BOA_BLUE_DARK, header_text_color=WHITE):
    """Ajouter un tableau stylisé."""
    n_rows = len(rows) + 1
    n_cols = len(headers)
    table_shape = slide.shapes.add_table(n_rows, n_cols, left, top, width, height)
    table = table_shape.table

    # Headers
    for j, h in enumerate(headers):
        cell = table.cell(0, j)
        cell.text = h
        for para in cell.text_frame.paragraphs:
            para.font.size = Pt(10)
            para.font.bold = True
            para.font.color.rgb = header_text_color
            para.font.name = "Calibri"
            para.alignment = PP_ALIGN.CENTER
        cell.fill.solid()
        cell.fill.fore_color.rgb = header_color

    # Rows
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = table.cell(i + 1, j)
            cell.text = str(val)
            for para in cell.text_frame.paragraphs:
                para.font.size = Pt(9)
                para.font.color.rgb = BLACK
                para.font.name = "Calibri"
                para.alignment = PP_ALIGN.CENTER
            if i % 2 == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(0xF8, 0xF9, 0xFA)
            else:
                cell.fill.solid()
                cell.fill.fore_color.rgb = WHITE

    return table_shape


# =============================================================================
#                           CONSTRUCTION DES SLIDES
# =============================================================================


def build_presentation():
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)

    blank_layout = prs.slide_layouts[6]  # Layout vide

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 1 — PAGE DE GARDE
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    set_slide_bg(slide, BOA_BLUE_DARK)

    # Rectangle décoratif or
    add_shape_rect(slide, Inches(0), Inches(0), Inches(10), Inches(0.08), BOA_GOLD)
    add_shape_rect(slide, Inches(0), Inches(7.42), Inches(10), Inches(0.08), BOA_GOLD)

    # Texte UIZ
    add_text_box(
        slide,
        Inches(0.5),
        Inches(0.4),
        Inches(9),
        Inches(0.4),
        "UNIVERSITÉ IBN ZOHR — FACULTÉ DES SCIENCES — CENTRE D'EXCELLENCE IT",
        font_size=11,
        color=GRAY_MED,
        alignment=PP_ALIGN.CENTER,
    )

    add_text_box(
        slide,
        Inches(0.5),
        Inches(0.75),
        Inches(9),
        Inches(0.35),
        "Projet de Fin d'Études — Master d'Excellence ADIA",
        font_size=12,
        color=BOA_GOLD_LIGHT,
        alignment=PP_ALIGN.CENTER,
        bold=True,
    )

    # Ligne décorative
    add_shape_rect(slide, Inches(2.5), Inches(1.3), Inches(5), Inches(0.03), BOA_GOLD)

    # Titre principal
    add_text_box(
        slide,
        Inches(0.5),
        Inches(1.7),
        Inches(9),
        Inches(1.4),
        "Conception et Déploiement d'une\nPlateforme MLOps de Détection\nProactive des Risques Psychosociaux",
        font_size=28,
        bold=True,
        color=WHITE,
        alignment=PP_ALIGN.CENTER,
    )

    # Sous-titre
    add_text_box(
        slide,
        Inches(1),
        Inches(3.3),
        Inches(8),
        Inches(0.5),
        "🏦  Bank of Africa  —  Direction des Ressources Humaines",
        font_size=16,
        color=BOA_GOLD,
        alignment=PP_ALIGN.CENTER,
        bold=True,
    )

    # Ligne décorative
    add_shape_rect(slide, Inches(3), Inches(4.0), Inches(4), Inches(0.03), BOA_GOLD)

    # Infos
    add_text_box(
        slide,
        Inches(1),
        Inches(4.3),
        Inches(8),
        Inches(0.4),
        "Présentée par :  Sanaa RSSAIM",
        font_size=14,
        color=WHITE,
        alignment=PP_ALIGN.CENTER,
        bold=True,
    )

    add_text_box(
        slide,
        Inches(0.5),
        Inches(5.0),
        Inches(4.5),
        Inches(1.0),
        "Encadrant académique :\nPr. AITLAHCEN Yassine\nCentre d'Excellence IT — FS Agadir",
        font_size=11,
        color=GRAY_MED,
        alignment=PP_ALIGN.CENTER,
    )

    add_text_box(
        slide,
        Inches(5),
        Inches(5.0),
        Inches(4.5),
        Inches(1.0),
        "Encadrant professionnel :\nM. Nabil MIHFAD\nBank of Africa — DRH",
        font_size=11,
        color=GRAY_MED,
        alignment=PP_ALIGN.CENTER,
    )

    add_text_box(
        slide,
        Inches(1),
        Inches(6.5),
        Inches(8),
        Inches(0.4),
        "Année Universitaire 2025 — 2026",
        font_size=12,
        color=BOA_GOLD_LIGHT,
        alignment=PP_ALIGN.CENTER,
    )

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 2 — PLAN DE LA PRÉSENTATION
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    set_slide_bg(slide, WHITE)
    add_slide_title_bar(slide, "📋  Plan de la Présentation")

    plan_items = [
        ("01", "Contexte et Problématique", "Les RPS dans le secteur bancaire"),
        ("02", "Cadre Théorique et Scientifique", "Modèles cliniques de référence"),
        ("03", "Architecture de la Solution", "Vue d'ensemble du système MLOps"),
        ("04", "Pipeline de Données (ETL)", "Ingestion et transformation"),
        ("05", "Feature Engineering", "88 variables & scores composites"),
        ("06", "Modèles de Machine Learning", "Entraînement, SMOTE, Champion/Challenger"),
        ("07", "Résultats et Performance", "AUC > 0.90, répartition des risques"),
        ("08", "Dashboard Interactif", "Streamlit, i18n, alertes, assistant IA"),
        ("09", "Déploiement & Infrastructure", "Docker, Airflow, MLflow"),
        ("10", "Conclusion et Perspectives", "Bilan et axes d'amélioration"),
    ]

    for i, (num, title, desc) in enumerate(plan_items):
        row = i // 2
        col = i % 2
        x = Inches(0.5) + col * Inches(4.8)
        y = Inches(1.25) + row * Inches(1.1)

        # Numéro
        num_box = add_rounded_rect(slide, x, y, Inches(0.55), Inches(0.5), BOA_BLUE_DARK)
        add_text_box(
            slide,
            x + Inches(0.02),
            y + Inches(0.05),
            Inches(0.5),
            Inches(0.4),
            num,
            font_size=14,
            bold=True,
            color=WHITE,
            alignment=PP_ALIGN.CENTER,
        )

        # Titre
        add_text_box(
            slide, x + Inches(0.65), y, Inches(3.8), Inches(0.3), title, font_size=12, bold=True, color=BOA_BLUE_DARK
        )
        # Description
        add_text_box(
            slide, x + Inches(0.65), y + Inches(0.28), Inches(3.8), Inches(0.25), desc, font_size=9, color=GRAY_DARK
        )

    add_footer(slide)

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 3 — SECTION : CONTEXTE
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    add_section_header(
        slide, "PARTIE 1", "Contexte et Problématique", "Les Risques Psychosociaux dans le secteur bancaire"
    )

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 4 — PRÉSENTATION DE BOA
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    set_slide_bg(slide, WHITE)
    add_slide_title_bar(slide, "🏦  Bank of Africa — Organisme d'Accueil")

    add_text_box(
        slide,
        Inches(0.5),
        Inches(1.2),
        Inches(5.5),
        Inches(0.8),
        "Bank of Africa (anciennement BMCE Bank of Africa) est l'un des principaux "
        "groupes bancaires du Maroc, avec une présence étendue en Afrique et à l'international.",
        font_size=12,
        color=GRAY_DARK,
    )

    # KPI Cards
    add_kpi_card(slide, Inches(0.5), Inches(2.2), Inches(2.0), Inches(1.3), "👥", "4 661", "Employés actifs", BOA_BLUE)
    add_kpi_card(
        slide, Inches(2.8), Inches(2.2), Inches(2.0), Inches(1.3), "🏢", "Siège + Réseau", "Organisation", BOA_GOLD
    )
    add_kpi_card(slide, Inches(5.1), Inches(2.2), Inches(2.0), Inches(1.3), "💼", "102", "Codes de fonction", GREEN)
    add_kpi_card(
        slide,
        Inches(7.4),
        Inches(2.2),
        Inches(2.0),
        Inches(1.3),
        "🌍",
        "Multi-pays",
        "Présence Afrique",
        BOA_BLUE_LIGHT,
    )

    # Direction RH
    add_text_box(
        slide,
        Inches(0.5),
        Inches(3.9),
        Inches(4.5),
        Inches(0.35),
        "Direction des Ressources Humaines",
        font_size=14,
        bold=True,
        color=BOA_BLUE_DARK,
    )
    add_bullet_text(
        slide,
        Inches(0.5),
        Inches(4.3),
        Inches(4.5),
        Inches(2.0),
        [
            "Gestion administrative du personnel",
            "Développement des compétences",
            "Gestion des carrières",
            "Maintien du climat social",
        ],
        font_size=11,
        color=GRAY_DARK,
    )

    # SIRH
    add_text_box(
        slide,
        Inches(5.3),
        Inches(3.9),
        Inches(4.2),
        Inches(0.35),
        "Système SIRH : HR Access",
        font_size=14,
        bold=True,
        color=BOA_BLUE_DARK,
    )
    add_bullet_text(
        slide,
        Inches(5.3),
        Inches(4.3),
        Inches(4.2),
        Inches(2.0),
        [
            "Données administratives des employés",
            "Absences, congés, évaluations",
            "Formations, mobilités, diplômes",
            "Pointage et historique hiérarchique",
        ],
        font_size=11,
        color=GRAY_DARK,
    )

    add_footer(slide)

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 5 — PROBLÉMATIQUE
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    set_slide_bg(slide, WHITE)
    add_slide_title_bar(slide, "⚠️  Problématique : Les Risques Psychosociaux (RPS)")

    # Définition
    add_rounded_rect(
        slide, Inches(0.4), Inches(1.15), Inches(9.2), Inches(1.0), RGBColor(0xEF, 0xF6, 0xFF), BOA_BLUE_LIGHT
    )
    add_text_box(
        slide,
        Inches(0.6),
        Inches(1.2),
        Inches(8.8),
        Inches(0.9),
        "Définition INRS : « Les risques pour la santé mentale, physique et sociale, "
        "engendrés par les conditions d'emploi et les facteurs organisationnels et "
        "relationnels susceptibles d'interagir avec le fonctionnement mental. »",
        font_size=11,
        color=BOA_BLUE_DARK,
    )

    # Les limites de l'existant
    add_text_box(
        slide,
        Inches(0.5),
        Inches(2.4),
        Inches(4.3),
        Inches(0.35),
        "🔴  Approche actuelle (RÉACTIVE)",
        font_size=13,
        bold=True,
        color=RED,
    )
    add_bullet_text(
        slide,
        Inches(0.5),
        Inches(2.8),
        Inches(4.3),
        Inches(1.5),
        [
            "Enquêtes de climat social ponctuelles",
            "Signalements tardifs et volontaires",
            "Médecine du travail en aval",
            "Aucune exploitation des données SIRH",
        ],
        font_size=11,
        color=GRAY_DARK,
    )

    # Notre approche
    add_text_box(
        slide,
        Inches(5.3),
        Inches(2.4),
        Inches(4.3),
        Inches(0.35),
        "🟢  Notre approche (PROACTIVE)",
        font_size=13,
        bold=True,
        color=GREEN,
    )
    add_bullet_text(
        slide,
        Inches(5.3),
        Inches(2.8),
        Inches(4.3),
        Inches(1.5),
        [
            "Détection automatique par Machine Learning",
            "Pipeline mensuel industrialisé (MLOps)",
            "Explications actionnables par employé",
            "Alertes automatiques pour cas critiques",
        ],
        font_size=11,
        color=GRAY_DARK,
    )

    # Question centrale
    add_rounded_rect(slide, Inches(0.4), Inches(4.6), Inches(9.2), Inches(1.1), RGBColor(0xFF, 0xF7, 0xED), BOA_GOLD)
    add_text_box(
        slide,
        Inches(0.6),
        Inches(4.65),
        Inches(8.8),
        Inches(1.0),
        "❓ Question centrale : Comment exploiter les données RH disponibles pour "
        "détecter de manière précoce, fiable et automatisée les employés en situation "
        "de risque psychosocial, tout en fournissant aux équipes RH des explications actionnables ?",
        font_size=12,
        bold=True,
        color=BOA_BLUE_DARK,
    )

    # Conséquences
    add_text_box(
        slide,
        Inches(0.5),
        Inches(5.9),
        Inches(9),
        Inches(0.4),
        "Conséquences des RPS : Absentéisme ↑  •  Turnover ↑  •  Productivité ↓  •  Coûts directs et indirects",
        font_size=10,
        color=GRAY_DARK,
        alignment=PP_ALIGN.CENTER,
    )

    add_footer(slide)

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 5B — ÉTUDE DE L'EXISTANT : LE MAILLON MANQUANT
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    set_slide_bg(slide, WHITE)
    add_slide_title_bar(slide, "🔍  Étude de l'existant : le maillon manquant")

    # Accroche
    add_text_box(
        slide,
        Inches(0.5),
        Inches(1.02),
        Inches(9),
        Inches(0.45),
        "Bank of Africa maîtrise déjà l'exploitation de ses données RH — "
        "une seule marche reste à franchir : anticiper.",
        font_size=12,
        color=GRAY_DARK,
    )

    # Axe de maturité analytique
    add_text_box(
        slide,
        Inches(0.5),
        Inches(1.42),
        Inches(9),
        Inches(0.3),
        "Maturité analytique  —  sophistication & valeur croissantes  ↗",
        font_size=10,
        bold=True,
        color=GRAY_MED,
    )

    # --- 4 niveaux d'analyse disposés en escalier ascendant ---
    card_w = Inches(2.15)
    card_h = Inches(1.50)
    lefts = [Inches(0.30), Inches(2.70), Inches(5.10), Inches(7.50)]
    tops = [Inches(3.95), Inches(3.55), Inches(3.15), Inches(2.75)]

    levels = [
        ("Descriptif", "« Que s'est-il passé ? »", "Excel, Tableau", RGBColor(0xE7, 0xF6, 0xEC), GREEN, "✓  Couvert"),
        (
            "Diagnostique",
            "« Pourquoi cela ? »",
            "Analyses approfondies",
            RGBColor(0xE7, 0xF6, 0xEC),
            GREEN,
            "✓  Maîtrisé",
        ),
        ("Prédictif", "« Que va-t-il se passer ? »", "Aucune solution d'IA", BOA_GOLD_LIGHT, RED, "✗  ABSENT"),
        ("Prescriptif", "« Quelle action mener ? »", "Alertes à construire", GRAY_LIGHT, GRAY_DARK, "~  Partiel"),
    ]

    for i, (niveau, question, etat, bg, accent, badge) in enumerate(levels):
        left, top = lefts[i], tops[i]
        highlight = i == 2
        card = add_rounded_rect(slide, left, top, card_w, card_h, bg, BOA_GOLD if highlight else GRAY_LIGHT)
        if highlight:
            card.line.color.rgb = RED
            card.line.width = Pt(2.5)
        add_text_box(
            slide,
            left,
            top + Inches(0.06),
            card_w,
            Inches(0.28),
            badge,
            font_size=11,
            bold=True,
            color=accent,
            alignment=PP_ALIGN.CENTER,
        )
        add_text_box(
            slide,
            left,
            top + Inches(0.36),
            card_w,
            Inches(0.30),
            niveau,
            font_size=14,
            bold=True,
            color=BOA_BLUE_DARK,
            alignment=PP_ALIGN.CENTER,
        )
        add_text_box(
            slide,
            left + Inches(0.05),
            top + Inches(0.68),
            card_w - Inches(0.1),
            Inches(0.42),
            question,
            font_size=9,
            color=GRAY_DARK,
            alignment=PP_ALIGN.CENTER,
        )
        add_text_box(
            slide,
            left,
            top + Inches(1.14),
            card_w,
            Inches(0.3),
            etat,
            font_size=9,
            bold=True,
            color=accent,
            alignment=PP_ALIGN.CENTER,
        )

    # Callout au-dessus de la marche prédictive (3e carte)
    add_rounded_rect(slide, Inches(4.95), Inches(2.40), Inches(2.45), Inches(0.42), RED)
    add_text_box(
        slide,
        Inches(4.95),
        Inches(2.43),
        Inches(2.45),
        Inches(0.36),
        "◆  LE MAILLON MANQUANT",
        font_size=10,
        bold=True,
        color=WHITE,
        alignment=PP_ALIGN.CENTER,
    )
    add_text_box(
        slide,
        Inches(6.0),
        Inches(2.84),
        Inches(0.3),
        Inches(0.3),
        "▼",
        font_size=13,
        bold=True,
        color=RED,
        alignment=PP_ALIGN.CENTER,
    )

    # Bandeau de synthèse
    add_rounded_rect(slide, Inches(0.4), Inches(5.55), Inches(9.2), Inches(1.05), RGBColor(0xFF, 0xF7, 0xED), BOA_GOLD)
    add_text_box(
        slide,
        Inches(0.6),
        Inches(5.61),
        Inches(8.8),
        Inches(1.0),
        "Toutes les briques sont déjà réunies — données comportementales riches (HR Access), "
        "outils d'analyse, compétences décisionnelles — mais aucune IA n'exploite ce potentiel pour "
        "ANTICIPER : la détection reste réactive (absentéisme installé, départ) → trop tard.\n"
        "➜  Ce projet ajoute la brique prédictive manquante, sans remplacer l'existant.",
        font_size=11,
        bold=True,
        color=BOA_BLUE_DARK,
    )

    add_footer(slide)

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 6 — OBJECTIFS
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    set_slide_bg(slide, WHITE)
    add_slide_title_bar(slide, "🎯  Objectifs du Projet")

    objectives = [
        ("🔄", "Automatiser l'ingestion", "Pipeline ETL automatisé pour données HR Access → PostgreSQL"),
        ("📊", "Construire des indicateurs", "88 variables comportementales issues des modèles cliniques"),
        ("🤖", "Développer des modèles ML", "Classification supervisée (XGBoost, RF, LR) avec SMOTE"),
        ("⚙️", "Industrialiser le cycle de vie", "MLOps : Airflow + MLflow + Champion/Challenger"),
        ("📈", "Dashboard interactif", "Streamlit : KPIs, filtres, exports, multilingue (FR/EN/AR)"),
        ("🚨", "Système d'alertes", "Notifications automatiques par email pour cas critiques"),
    ]

    for i, (icon, title, desc) in enumerate(objectives):
        y = Inches(1.3) + i * Inches(0.9)
        # Icône
        add_rounded_rect(slide, Inches(0.5), y, Inches(0.6), Inches(0.6), BOA_BLUE_DARK)
        add_text_box(
            slide,
            Inches(0.5),
            y + Inches(0.08),
            Inches(0.6),
            Inches(0.4),
            icon,
            font_size=18,
            alignment=PP_ALIGN.CENTER,
        )
        # Titre + desc
        add_text_box(slide, Inches(1.3), y, Inches(8), Inches(0.3), title, font_size=13, bold=True, color=BOA_BLUE_DARK)
        add_text_box(slide, Inches(1.3), y + Inches(0.3), Inches(8), Inches(0.3), desc, font_size=11, color=GRAY_DARK)

    add_footer(slide)

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 7 — SECTION : CADRE THÉORIQUE
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    add_section_header(
        slide, "PARTIE 2", "Cadre Théorique et Scientifique", "Des modèles cliniques aux indicateurs opérationnels"
    )

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 8 — MODÈLES CLINIQUES
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    set_slide_bg(slide, WHITE)
    add_slide_title_bar(slide, "📚  Modèles Cliniques de Référence")

    models_data = [
        (
            "Karasek (1990)",
            "Demande-Contrôle",
            "Surcharge de travail,\nTension au travail",
            "Heures supplémentaires,\nAbsentéisme élevé",
        ),
        (
            "Siegrist (1996)",
            "Effort-Récompense (ERI)",
            "Déséquilibre\neffort-récompense",
            "Écart auto-évaluation\n/ N+1",
        ),
        ("Maslach (1981)", "Burnout (MBI)", "Épuisement,\nDésengagement", "Retards répétés,\nDésengagement"),
        ("Bakker (2007)", "Job Demands-Resources", "Déficit de\nressources", "Absence de formation"),
        ("INRS (2013)", "Cadre organisationnel", "Climat & Instabilité", "Sanctions,\nChangements de manager"),
    ]

    add_table(
        slide,
        Inches(0.3),
        Inches(1.2),
        Inches(9.4),
        Inches(4.2),
        ["Modèle", "Nom", "Facteur de risque", "Indicateur opérationnel"],
        models_data,
    )

    add_rounded_rect(slide, Inches(0.4), Inches(5.7), Inches(9.2), Inches(0.8), RGBColor(0xF0, 0xFD, 0xF4), GREEN)
    add_text_box(
        slide,
        Inches(0.6),
        Inches(5.75),
        Inches(8.8),
        Inches(0.7),
        "✅ Ancrage scientifique : chaque indicateur de notre feature engineering est "
        "directement dérivé d'un modèle clinique validé par la communauté scientifique.",
        font_size=11,
        bold=True,
        color=RGBColor(0x16, 0x6B, 0x34),
    )

    add_footer(slide)

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 9 — SECTION : ARCHITECTURE
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    add_section_header(slide, "PARTIE 3", "Architecture de la Solution", "Un système MLOps de bout en bout")

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 10 — ARCHITECTURE GLOBALE
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    set_slide_bg(slide, WHITE)
    add_slide_title_bar(slide, "🏗️  Architecture Globale du Système")

    # Composants en colonnes
    components = [
        ("📥", "HR Access\n(Source)", BOA_BLUE, Inches(0.3), Inches(1.5)),
        ("→", "", GRAY_MED, Inches(2.1), Inches(1.85)),
        ("🔄", "Pipeline ETL\n(Airflow)", ORANGE, Inches(2.5), Inches(1.5)),
        ("→", "", GRAY_MED, Inches(4.3), Inches(1.85)),
        ("💾", "PostgreSQL\n(Stockage)", GREEN, Inches(4.7), Inches(1.5)),
        ("→", "", GRAY_MED, Inches(6.5), Inches(1.85)),
        ("🤖", "ML Models\n(MLflow)", RED, Inches(6.9), Inches(1.5)),
        ("→", "", GRAY_MED, Inches(8.7), Inches(1.85)),
    ]

    for icon, label, color, x, y in components:
        if icon == "→":
            add_text_box(
                slide,
                x,
                y,
                Inches(0.4),
                Inches(0.3),
                "→",
                font_size=20,
                bold=True,
                color=GRAY_DARK,
                alignment=PP_ALIGN.CENTER,
            )
        else:
            add_rounded_rect(slide, x, y, Inches(1.6), Inches(1.0), color)
            add_text_box(
                slide,
                x,
                y + Inches(0.05),
                Inches(1.6),
                Inches(0.4),
                icon,
                font_size=18,
                color=WHITE,
                alignment=PP_ALIGN.CENTER,
            )
            add_text_box(
                slide,
                x,
                y + Inches(0.4),
                Inches(1.6),
                Inches(0.55),
                label,
                font_size=9,
                color=WHITE,
                alignment=PP_ALIGN.CENTER,
                bold=True,
            )

    # Dashboard en bas
    add_rounded_rect(slide, Inches(2.5), Inches(2.9), Inches(5), Inches(0.8), BOA_BLUE_DARK)
    add_text_box(
        slide,
        Inches(2.5),
        Inches(2.95),
        Inches(5),
        Inches(0.7),
        "📊  Dashboard Streamlit\nAuthentification  |  i18n (FR/EN/AR)  |  Thème Clair/Sombre  |  Assistant IA",
        font_size=11,
        color=WHITE,
        alignment=PP_ALIGN.CENTER,
        bold=True,
    )

    # Alertes
    add_rounded_rect(slide, Inches(0.3), Inches(2.9), Inches(2.0), Inches(0.8), RED)
    add_text_box(
        slide,
        Inches(0.3),
        Inches(2.95),
        Inches(2.0),
        Inches(0.7),
        "📧  Alertes Email\nCas critiques auto.",
        font_size=10,
        color=WHITE,
        alignment=PP_ALIGN.CENTER,
        bold=True,
    )

    # Docker
    add_rounded_rect(slide, Inches(7.7), Inches(2.9), Inches(2.0), Inches(0.8), GRAY_DARK)
    add_text_box(
        slide,
        Inches(7.7),
        Inches(2.95),
        Inches(2.0),
        Inches(0.7),
        "🐳  Docker Compose\n6 conteneurs",
        font_size=10,
        color=WHITE,
        alignment=PP_ALIGN.CENTER,
        bold=True,
    )

    # Stack en bas
    add_text_box(
        slide,
        Inches(0.3),
        Inches(4.1),
        Inches(9.4),
        Inches(0.35),
        "Stack Technique Complète",
        font_size=14,
        bold=True,
        color=BOA_BLUE_DARK,
    )

    stack_items = [
        ("Python 3.10+", "Langage transversal"),
        ("PostgreSQL", "Base de données relationnelle"),
        ("Apache Airflow 2.8+", "Orchestration des pipelines"),
        ("MLflow 2.10+ + MinIO", "Tracking & stockage modèles"),
        ("Streamlit 1.29+", "Interface utilisateur"),
        ("Docker Compose", "Conteneurisation"),
    ]

    for i, (tech, desc) in enumerate(stack_items):
        col = i % 3
        row = i // 3
        x = Inches(0.3) + col * Inches(3.2)
        y = Inches(4.6) + row * Inches(0.85)
        add_rounded_rect(slide, x, y, Inches(3.0), Inches(0.7), RGBColor(0xF0, 0xF2, 0xF5), BOA_BLUE_LIGHT)
        add_text_box(
            slide,
            x + Inches(0.1),
            y + Inches(0.05),
            Inches(2.8),
            Inches(0.3),
            tech,
            font_size=11,
            bold=True,
            color=BOA_BLUE_DARK,
        )
        add_text_box(
            slide, x + Inches(0.1), y + Inches(0.35), Inches(2.8), Inches(0.25), desc, font_size=9, color=GRAY_DARK
        )

    add_footer(slide)

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 11 — CHOIX TECHNOLOGIQUES JUSTIFIÉS
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    set_slide_bg(slide, WHITE)
    add_slide_title_bar(slide, "🔧  Justification des Choix Technologiques")

    tech_choices = [
        ("Streamlit", "Rapidité de dev, code Python pur", "Dash trop complexe, Flask trop long"),
        ("Plotly", "Interactivité native, responsive", "Chart.js trop de JS, matplotlib statique"),
        ("Airflow", "Standard industriel, communauté", "Prefect moins mature"),
        ("MLflow", "Intégration facile, open-source", "W&B payant"),
        ("XGBoost", "Performance, explicabilité", "PyTorch trop lourd"),
        ("PostgreSQL", "SQL avancé, fonctions window", "MongoDB non relationnel"),
        ("Docker", "Portabilité, reproductibilité", "Installation manuelle fragile"),
    ]

    add_table(
        slide,
        Inches(0.3),
        Inches(1.15),
        Inches(9.4),
        Inches(4.5),
        ["Technologie", "Pourquoi ce choix", "Alternative écartée"],
        tech_choices,
    )

    add_footer(slide)

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 12 — SECTION : PIPELINE ETL
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    add_section_header(slide, "PARTIE 4", "Pipeline de Données (ETL)", "Extract — Transform — Load")

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 13 — PIPELINE ETL DÉTAILLÉ
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    set_slide_bg(slide, WHITE)
    add_slide_title_bar(slide, "🔄  Pipeline ETL — Ingestion des Données")

    # 3 phases ETL
    phases = [
        ("📥", "EXTRACT", "Lecture des feuilles Excel\nHR Access (11 tables)", BOA_BLUE, Inches(0.3)),
        ("⚙️", "TRANSFORM", "Nettoyage, conversion types\nNaT/NaN → NULL SQL", ORANGE, Inches(3.5)),
        ("💾", "LOAD", "Insertion PostgreSQL\nON CONFLICT DO NOTHING", GREEN, Inches(6.7)),
    ]

    for icon, title, desc, color, x in phases:
        add_rounded_rect(slide, x, Inches(1.3), Inches(2.8), Inches(1.2), color)
        add_text_box(
            slide,
            x,
            Inches(1.35),
            Inches(2.8),
            Inches(0.4),
            f"{icon}  {title}",
            font_size=14,
            bold=True,
            color=WHITE,
            alignment=PP_ALIGN.CENTER,
        )
        add_text_box(
            slide,
            x,
            Inches(1.75),
            Inches(2.8),
            Inches(0.65),
            desc,
            font_size=10,
            color=WHITE,
            alignment=PP_ALIGN.CENTER,
        )

    # Flèches
    for x in [Inches(3.1), Inches(6.3)]:
        add_text_box(
            slide,
            x,
            Inches(1.6),
            Inches(0.5),
            Inches(0.4),
            "→",
            font_size=24,
            bold=True,
            color=GRAY_DARK,
            alignment=PP_ALIGN.CENTER,
        )

    # Tables de la BDD
    add_text_box(
        slide,
        Inches(0.3),
        Inches(2.8),
        Inches(9),
        Inches(0.35),
        "11 Tables Métier + 5 Tables Techniques",
        font_size=13,
        bold=True,
        color=BOA_BLUE_DARK,
    )

    tables_data = [
        ("employes", "Données admin et hiérarchiques"),
        ("absences", "Historique des absences"),
        ("evaluations", "Évaluations annuelles (auto, N+1, N+2)"),
        ("formations", "Formations suivies"),
        ("pointage", "Pointage mensuel et heures sup."),
        ("conges", "Soldes et droits congés"),
        ("mobilites", "Mobilités internes"),
        ("sanctions", "Sanctions disciplinaires"),
        ("historique_responsable", "Changements de manager"),
        ("predictions", "Scores et niveaux de risque"),
    ]

    add_table(
        slide,
        Inches(0.3),
        Inches(3.25),
        Inches(9.4),
        Inches(3.3),
        ["Table", "Description"],
        tables_data,
        header_color=BOA_BLUE,
    )

    add_footer(slide)

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 14 — SECTION : FEATURE ENGINEERING
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    add_section_header(slide, "PARTIE 5", "Feature Engineering", "88 variables comportementales & 3 scores composites")

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 15 — FAMILLES DE FEATURES
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    set_slide_bg(slide, WHITE)
    add_slide_title_bar(slide, "📊  88 Variables Comportementales")

    features_table = [
        ("Absentéisme", "Nb absences, jours cumulés, taux irrég., cert. psy", "Karasek, OMS"),
        ("Charge de travail", "Heures supplémentaires moy., jours travaillés", "Karasek"),
        ("Performance", "Note N+1, écart auto-évaluation/N+1, potentiel", "Siegrist (ERI)"),
        ("Développement", "Nombre de formations, absence de formation", "Bakker (JD-R)"),
        ("Organisationnel", "Changements de manager, sanctions, retards", "INRS, Maslach"),
        ("Congés", "Solde de congés, droits restants", "Sonnenschein"),
    ]

    add_table(
        slide,
        Inches(0.3),
        Inches(1.15),
        Inches(9.4),
        Inches(3.0),
        ["Famille", "Exemples de variables", "Modèle de référence"],
        features_table,
        header_color=BOA_BLUE,
    )

    # Scores composites
    add_text_box(
        slide,
        Inches(0.3),
        Inches(4.4),
        Inches(9),
        Inches(0.35),
        "3 Scores Composites (0 — 100)",
        font_size=14,
        bold=True,
        color=BOA_BLUE_DARK,
    )

    scores = [
        ("🔴", "Score de Stress", "Tendance absences + cert. psy + retards + dégradation éval.", RED, Inches(0.3)),
        (
            "🟡",
            "Score de Désengagement",
            "Absence de formation + faible missions + solde congés bas",
            ORANGE,
            Inches(3.4),
        ),
        (
            "🔵",
            "Score d'Instabilité",
            "Changements de grade + taux d'absences irrégulières",
            BOA_BLUE_LIGHT,
            Inches(6.5),
        ),
    ]

    for icon, title, desc, color, x in scores:
        add_rounded_rect(slide, x, Inches(4.9), Inches(2.9), Inches(1.5), RGBColor(0xF8, 0xF9, 0xFA), color)
        add_text_box(
            slide,
            x + Inches(0.1),
            Inches(4.95),
            Inches(2.7),
            Inches(0.35),
            f"{icon}  {title}",
            font_size=11,
            bold=True,
            color=color,
        )
        add_text_box(slide, x + Inches(0.1), Inches(5.3), Inches(2.7), Inches(0.9), desc, font_size=9, color=GRAY_DARK)

    add_footer(slide)

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 16 — DEUX CIBLES DE PRÉDICTION
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    set_slide_bg(slide, WHITE)
    add_slide_title_bar(slide, "🎯  Deux Cibles Complémentaires de Prédiction")

    # Cible 1
    add_rounded_rect(slide, Inches(0.5), Inches(1.3), Inches(4.2), Inches(2.5), RGBColor(0xF0, 0xF2, 0xF5), BOA_BLUE)
    add_text_box(
        slide,
        Inches(0.7),
        Inches(1.4),
        Inches(3.8),
        Inches(0.4),
        "🔵  Attrition (Générale)",
        font_size=15,
        bold=True,
        color=BOA_BLUE_DARK,
    )
    add_bullet_text(
        slide,
        Inches(0.7),
        Inches(1.9),
        Inches(3.8),
        Inches(1.5),
        [
            "Probabilité de départ, toutes causes",
            "Inclut : démission, mobilité, retraite",
            "Indicateur de turnover global",
            "Sert de validation croisée",
        ],
        font_size=11,
        color=GRAY_DARK,
    )

    # Cible 2
    add_rounded_rect(slide, Inches(5.3), Inches(1.3), Inches(4.2), Inches(2.5), RGBColor(0xFE, 0xF2, 0xF2), RED)
    add_text_box(
        slide,
        Inches(5.5),
        Inches(1.4),
        Inches(3.8),
        Inches(0.4),
        "🔴  Attrition_PSY (Psychosocial)",
        font_size=15,
        bold=True,
        color=RED,
    )
    add_bullet_text(
        slide,
        Inches(5.5),
        Inches(1.9),
        Inches(3.8),
        Inches(1.5),
        [
            "Départ lié à un risque psychosocial",
            "Détresse, burnout, mal-être",
            "Cible PRIORITAIRE d'intervention",
            "Nécessite une action préventive RH",
        ],
        font_size=11,
        color=GRAY_DARK,
    )

    # Importance de la distinction
    add_rounded_rect(slide, Inches(0.5), Inches(4.2), Inches(9.0), Inches(1.0), RGBColor(0xFF, 0xF7, 0xED), BOA_GOLD)
    add_text_box(
        slide,
        Inches(0.7),
        Inches(4.25),
        Inches(8.6),
        Inches(0.9),
        "💡 Distinction fondamentale : Un employé peut quitter pour des raisons positives "
        "(promotion, mobilité géographique). Le modèle Attrition_PSY cible précisément "
        "les situations de souffrance nécessitant une intervention préventive.",
        font_size=11,
        bold=True,
        color=BOA_BLUE_DARK,
    )

    add_footer(slide)

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 17 — SECTION : ML
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    add_section_header(
        slide, "PARTIE 6", "Modèles de Machine Learning", "Entraînement, SMOTE et stratégie Champion/Challenger"
    )

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 18 — ALGORITHMES & SMOTE
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    set_slide_bg(slide, WHITE)
    add_slide_title_bar(slide, "🤖  Algorithmes de Classification & SMOTE")

    # Algorithmes
    algos_data = [
        ("XGBoost", "Gradient Boosting", "Haute perf., explicabilité", "✅ Champion"),
        ("Random Forest", "Ensemble", "Robuste, peu d'hyperparamètres", "Challenger"),
        ("Régression Logistique", "Linéaire", "Interprétable, baseline", "Baseline"),
        ("Ridge Classifier", "Régularisation L2", "Variables corrélées", "Baseline"),
    ]

    add_table(
        slide,
        Inches(0.3),
        Inches(1.15),
        Inches(9.4),
        Inches(2.2),
        ["Algorithme", "Type", "Avantages", "Rôle"],
        algos_data,
        header_color=BOA_BLUE,
    )

    # SMOTE
    add_text_box(
        slide,
        Inches(0.3),
        Inches(3.6),
        Inches(9),
        Inches(0.35),
        "⚖️  Gestion du Déséquilibre de Classes avec SMOTE",
        font_size=14,
        bold=True,
        color=BOA_BLUE_DARK,
    )

    add_rounded_rect(slide, Inches(0.3), Inches(4.1), Inches(4.3), Inches(1.5), RGBColor(0xFE, 0xF2, 0xF2), RED)
    add_text_box(
        slide,
        Inches(0.5),
        Inches(4.15),
        Inches(3.9),
        Inches(0.35),
        "❌  Sans SMOTE",
        font_size=12,
        bold=True,
        color=RED,
    )
    add_text_box(
        slide,
        Inches(0.5),
        Inches(4.5),
        Inches(3.9),
        Inches(1.0),
        "~3% de cas à risque seulement\n→ Un modèle naïf prédirait « aucun risque »\n"
        "pour tous = 97% accuracy mais INUTILE !",
        font_size=10,
        color=GRAY_DARK,
    )

    add_rounded_rect(slide, Inches(5.0), Inches(4.1), Inches(4.7), Inches(1.5), RGBColor(0xF0, 0xFD, 0xF4), GREEN)
    add_text_box(
        slide,
        Inches(5.2),
        Inches(4.15),
        Inches(4.3),
        Inches(0.35),
        "✅  Avec SMOTE",
        font_size=12,
        bold=True,
        color=GREEN,
    )
    add_text_box(
        slide,
        Inches(5.2),
        Inches(4.5),
        Inches(4.3),
        Inches(1.0),
        "Génération de synthétiques minoritaires\n→ Équilibre l'apprentissage\n"
        "→ Appliqué SEULEMENT sur le train set\n→ Test set intact (pas de data leakage)",
        font_size=10,
        color=GRAY_DARK,
    )

    # Protocole
    add_text_box(
        slide,
        Inches(0.3),
        Inches(5.9),
        Inches(9),
        Inches(0.4),
        "Protocole : Split 80/20 stratifié  •  Validation croisée  •  "
        "RandomizedSearchCV  •  Évaluation sur test non vu",
        font_size=10,
        color=GRAY_DARK,
        alignment=PP_ALIGN.CENTER,
        bold=True,
    )

    add_footer(slide)

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 19 — CHAMPION / CHALLENGER
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    set_slide_bg(slide, WHITE)
    add_slide_title_bar(slide, "🏆  Stratégie Champion / Challenger")

    # Workflow
    add_text_box(
        slide,
        Inches(0.5),
        Inches(1.3),
        Inches(9),
        Inches(0.6),
        "À chaque cycle mensuel, le pipeline entraîne de nouveaux modèles candidats "
        "(Challengers) et les compare au modèle en production (Champion). "
        "Un candidat ne remplace le Champion que s'il démontre de meilleures performances.",
        font_size=12,
        color=GRAY_DARK,
    )

    # Étapes visuelles
    steps = [
        ("1", "Entraîner\nnouveaux\ncandidats", ORANGE),
        ("2", "Comparer\nAUC-ROC\nvs Champion", BOA_BLUE),
        ("3", "Détecter\nsur-apprentissage\n(AUC ≥ 0.99)", RED),
        ("4", "Promouvoir\nou conserver\nChampion", GREEN),
    ]

    for i, (num, desc, color) in enumerate(steps):
        x = Inches(0.5) + i * Inches(2.4)
        add_rounded_rect(slide, x, Inches(2.2), Inches(2.0), Inches(1.6), color)
        add_text_box(
            slide,
            x,
            Inches(2.25),
            Inches(2.0),
            Inches(0.4),
            f"ÉTAPE {num}",
            font_size=12,
            bold=True,
            color=WHITE,
            alignment=PP_ALIGN.CENTER,
        )
        add_text_box(
            slide, x, Inches(2.65), Inches(2.0), Inches(1.0), desc, font_size=10, color=WHITE, alignment=PP_ALIGN.CENTER
        )

    # Flèches entre étapes
    for i in range(3):
        x = Inches(2.5) + i * Inches(2.4)
        add_text_box(
            slide,
            x,
            Inches(2.7),
            Inches(0.5),
            Inches(0.4),
            "→",
            font_size=22,
            bold=True,
            color=GRAY_DARK,
            alignment=PP_ALIGN.CENTER,
        )

    # Détection suspects
    add_rounded_rect(slide, Inches(0.5), Inches(4.2), Inches(9.0), Inches(0.9), RGBColor(0xFF, 0xF7, 0xED), ORANGE)
    add_text_box(
        slide,
        Inches(0.7),
        Inches(4.25),
        Inches(8.6),
        Inches(0.8),
        "🛡️ Innovation : Détection automatique des modèles suspects — "
        "Un modèle avec AUC ≥ 0.99 est signalé comme potentiel sur-apprentissage "
        "et automatiquement remplacé pour garantir la robustesse.",
        font_size=11,
        bold=True,
        color=BOA_BLUE_DARK,
    )

    add_footer(slide)

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 20 — MÉTRIQUES D'ÉVALUATION
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    set_slide_bg(slide, WHITE)
    add_slide_title_bar(slide, "📐  Métriques d'Évaluation des Modèles")

    # Matrice de confusion
    add_text_box(
        slide,
        Inches(0.3),
        Inches(1.2),
        Inches(4.5),
        Inches(0.35),
        "Matrice de Confusion",
        font_size=14,
        bold=True,
        color=BOA_BLUE_DARK,
    )

    confusion_data = [
        ("Réel Positif", "VP (Vrais Positifs)", "FN (Faux Négatifs)"),
        ("Réel Négatif", "FP (Faux Positifs)", "VN (Vrais Négatifs)"),
    ]
    add_table(
        slide,
        Inches(0.3),
        Inches(1.6),
        Inches(4.5),
        Inches(1.2),
        ["", "Prédit Positif", "Prédit Négatif"],
        confusion_data,
        header_color=BOA_BLUE,
    )

    # Formules
    add_text_box(
        slide,
        Inches(5.3),
        Inches(1.2),
        Inches(4.5),
        Inches(0.35),
        "Formules Clés",
        font_size=14,
        bold=True,
        color=BOA_BLUE_DARK,
    )

    formulas = [
        "Précision = VP / (VP + FP)",
        "Rappel = VP / (VP + FN)",
        "F1 = 2 × (Précision × Rappel) / (Précision + Rappel)",
        "AUC-ROC = Aire sous la courbe ROC",
    ]
    add_bullet_text(
        slide,
        Inches(5.3),
        Inches(1.65),
        Inches(4.5),
        Inches(1.5),
        formulas,
        font_size=11,
        color=GRAY_DARK,
        bullet_char="•",
    )

    # Importance du rappel
    add_rounded_rect(slide, Inches(0.3), Inches(3.2), Inches(9.4), Inches(1.2), RGBColor(0xFE, 0xF2, 0xF2), RED)
    add_text_box(
        slide,
        Inches(0.5),
        Inches(3.3),
        Inches(9.0),
        Inches(1.0),
        "⚠️ Dans le contexte RPS, le RAPPEL est crucial :\n"
        "• Un faux négatif = un employé en souffrance non détecté → conséquences graves\n"
        "• Un faux positif = une fausse alerte → coût modéré (vérification RH)\n"
        "→ Le seuil de décision est calibré pour maximiser le rappel",
        font_size=11,
        bold=True,
        color=RGBColor(0x99, 0x11, 0x11),
    )

    add_footer(slide)

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 21 — SECTION : RÉSULTATS
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    add_section_header(slide, "PARTIE 7", "Résultats et Performance", "AUC > 0.90 — Déployé sur 4 661 employés")

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 22 — PERFORMANCES DES MODÈLES
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    set_slide_bg(slide, WHITE)
    add_slide_title_bar(slide, "📈  Performances des Modèles Champions")

    # KPI Cards
    add_kpi_card(slide, Inches(0.5), Inches(1.3), Inches(2.0), Inches(1.3), "📊", "0.91", "AUC Attrition", BOA_BLUE)
    add_kpi_card(slide, Inches(2.8), Inches(1.3), Inches(2.0), Inches(1.3), "📊", "0.96", "AUC Attrition_PSY", GREEN)
    add_kpi_card(slide, Inches(5.1), Inches(1.3), Inches(2.0), Inches(1.3), "🎯", "0.96", "Rappel PSY", RED)
    add_kpi_card(
        slide, Inches(7.4), Inches(1.3), Inches(2.0), Inches(1.3), "📐", "0.44", "F1 PSY (seuil inclusif)", ORANGE
    )

    # Tableau détaillé
    perf_data = [
        ("Attrition (générale)", "0.91", "0.83", "0.73"),
        ("Attrition_PSY (psychosocial)", "0.96", "0.44", "0.96"),
    ]
    add_table(
        slide,
        Inches(0.3),
        Inches(3.0),
        Inches(9.4),
        Inches(1.2),
        ["Modèle", "AUC-ROC", "F1-Score", "Rappel"],
        perf_data,
        header_color=BOA_BLUE,
    )

    # Interprétation
    add_text_box(
        slide,
        Inches(0.3),
        Inches(4.5),
        Inches(9),
        Inches(0.35),
        "Interprétation",
        font_size=14,
        bold=True,
        color=BOA_BLUE_DARK,
    )

    add_bullet_text(
        slide,
        Inches(0.3),
        Inches(4.9),
        Inches(9),
        Inches(2.0),
        [
            "AUC 0.96 : excellente capacité discriminante — le modèle distingue "
            "très bien les employés à risque des employés stables",
            "Rappel 0.96 : 96% des cas réels de souffrance sont détectés — " "quasi aucun cas de détresse n'est manqué",
            "F1 modéré (0.44) : choix ASSUMÉ d'un seuil très inclusif " "privilégiant la détection exhaustive des cas",
            "Justification : le coût d'un faux négatif (souffrance non détectée) >> "
            "coût d'un faux positif (vérification RH)",
        ],
        font_size=10,
        color=GRAY_DARK,
    )

    add_footer(slide)

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 23 — RÉPARTITION DES RISQUES
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    set_slide_bg(slide, WHITE)
    add_slide_title_bar(slide, "📊  Répartition des Risques — 4 661 Employés Actifs")

    # KPI résumé
    add_kpi_card(slide, Inches(0.3), Inches(1.2), Inches(2.2), Inches(1.3), "🔴", "47 (1%)", "Critique", RED)
    add_kpi_card(slide, Inches(2.7), Inches(1.2), Inches(2.2), Inches(1.3), "🟠", "187 (4%)", "Élevé", ORANGE)
    add_kpi_card(slide, Inches(5.1), Inches(1.2), Inches(2.2), Inches(1.3), "🟡", "466 (10%)", "Modéré", YELLOW)
    add_kpi_card(slide, Inches(7.5), Inches(1.2), Inches(2.2), Inches(1.3), "🟢", "3 961 (85%)", "Stable", GREEN)

    # Graphique camembert
    chart_data = CategoryChartData()
    chart_data.categories = ["Critique (1%)", "Élevé (4%)", "Modéré (10%)", "Stable (85%)"]
    chart_data.add_series("Répartition", (47, 187, 466, 3961))

    chart = slide.shapes.add_chart(
        XL_CHART_TYPE.PIE, Inches(0.5), Inches(2.8), Inches(4.5), Inches(3.5), chart_data
    ).chart

    chart.has_legend = True
    chart.legend.include_in_layout = False
    chart.legend.font.size = Pt(10)

    # Couleurs du camembert
    plot = chart.plots[0]
    series = plot.series[0]
    colors = [RED, ORANGE, YELLOW, GREEN]
    for i, color in enumerate(colors):
        point = series.points[i]
        point.format.fill.solid()
        point.format.fill.fore_color.rgb = color

    # Analyse Siège vs Réseau
    add_text_box(
        slide,
        Inches(5.3),
        Inches(2.8),
        Inches(4.5),
        Inches(0.35),
        "Analyse Siège vs Réseau",
        font_size=14,
        bold=True,
        color=BOA_BLUE_DARK,
    )

    add_bullet_text(
        slide,
        Inches(5.3),
        Inches(3.3),
        Inches(4.5),
        Inches(2.5),
        [
            "Le Réseau (agences) présente une exposition plus élevée aux RPS",
            "Pression commerciale directe + objectifs + contact client",
            "Conforme à la littérature sur les RPS dans le secteur bancaire",
            "→ Orientation des actions de prévention vers les populations les plus exposées",
        ],
        font_size=10,
        color=GRAY_DARK,
    )

    # Facteurs dominants
    add_text_box(
        slide,
        Inches(5.3),
        Inches(5.2),
        Inches(4.5),
        Inches(0.35),
        "Facteurs les plus fréquents :",
        font_size=11,
        bold=True,
        color=BOA_BLUE_DARK,
    )
    add_text_box(
        slide,
        Inches(5.3),
        Inches(5.5),
        Inches(4.5),
        Inches(0.8),
        "1. Absentéisme répété\n2. Dégradation évaluation N+1\n" "3. Instabilité managériale",
        font_size=10,
        color=GRAY_DARK,
    )

    add_footer(slide)

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 24 — JEU DE DONNÉES D'ENTRAÎNEMENT
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    set_slide_bg(slide, WHITE)
    add_slide_title_bar(slide, "📋  Jeu de Données d'Entraînement")

    # Deux phases
    add_rounded_rect(slide, Inches(0.3), Inches(1.2), Inches(4.5), Inches(1.5), RGBColor(0xEF, 0xF6, 0xFF), BOA_BLUE)
    add_text_box(
        slide,
        Inches(0.5),
        Inches(1.25),
        Inches(4.1),
        Inches(0.35),
        "📚  Phase d'Entraînement",
        font_size=13,
        bold=True,
        color=BOA_BLUE_DARK,
    )
    add_bullet_text(
        slide,
        Inches(0.5),
        Inches(1.6),
        Inches(4.1),
        Inches(1.0),
        [
            "5 000 employés historiques (2021-2024)",
            "Construit sur les référentiels réels BOA",
            "102 codes de fonction, grades officiels",
            "Signal RPS réaliste injecté",
        ],
        font_size=10,
        color=GRAY_DARK,
    )

    add_rounded_rect(slide, Inches(5.2), Inches(1.2), Inches(4.5), Inches(1.5), RGBColor(0xF0, 0xFD, 0xF4), GREEN)
    add_text_box(
        slide,
        Inches(5.4),
        Inches(1.25),
        Inches(4.1),
        Inches(0.35),
        "🚀  Phase de Production",
        font_size=13,
        bold=True,
        color=RGBColor(0x16, 0x6B, 0x34),
    )
    add_bullet_text(
        slide,
        Inches(5.4),
        Inches(1.6),
        Inches(4.1),
        Inches(1.0),
        [
            "4 661 employés actifs en production",
            "Prédictions mensuelles automatisées",
            "Scores et niveaux de risque par employé",
            "Alertes pour les cas critiques",
        ],
        font_size=10,
        color=GRAY_DARK,
    )

    # Évolution turnover PSY
    add_text_box(
        slide,
        Inches(0.3),
        Inches(3.0),
        Inches(9),
        Inches(0.35),
        "Évolution du Turnover Psychosocial (Historique)",
        font_size=13,
        bold=True,
        color=BOA_BLUE_DARK,
    )

    turnover_data = [
        ("2021", "90", "Faible", "2.2%"),
        ("2022", "110", "Croissant", "3.1%"),
        ("2023", "140", "Croissant", "4.5%"),
        ("2024", "175", "Élevé", "5.8%"),
    ]
    add_table(
        slide,
        Inches(0.3),
        Inches(3.4),
        Inches(9.4),
        Inches(2.0),
        ["Année", "Départs totaux", "Départs PSY", "Taux turnover PSY"],
        turnover_data,
        header_color=BOA_BLUE,
    )

    # Graphique barres
    chart_data2 = CategoryChartData()
    chart_data2.categories = ["2021", "2022", "2023", "2024"]
    chart_data2.add_series("Taux turnover PSY (%)", (2.2, 3.1, 4.5, 5.8))

    chart_shape = slide.shapes.add_chart(
        XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.3), Inches(5.5), Inches(9.4), Inches(1.5), chart_data2
    )
    chart = chart_shape.chart
    chart.has_legend = False
    series = chart.plots[0].series[0]
    series.format.fill.solid()
    series.format.fill.fore_color.rgb = BOA_BLUE

    add_footer(slide)

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 25 — SECTION : DASHBOARD
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    add_section_header(slide, "PARTIE 8", "Dashboard Interactif", "Streamlit — Authentification — i18n — Assistant IA")

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 26 — DASHBOARD FONCTIONNALITÉS
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    set_slide_bg(slide, WHITE)
    add_slide_title_bar(slide, "📊  Dashboard Streamlit — Pages et Fonctionnalités")

    pages = [
        ("📊", "Tableau de Bord", "KPIs, répartition risques,\ncomparaison Siège/Réseau, évolution"),
        ("👥", "Employés à Risque", "Liste filtrable, détaillée,\nexportable (PDF, Excel)"),
        ("🚨", "Alertes", "Notifications cas critiques\navec facteurs explicatifs"),
        ("🤖", "Performance IA", "Métriques modèles,\nhistorique des runs"),
        ("⚙️", "Pipeline", "État des DAGs Airflow,\nconfiguration planification"),
        ("📥", "Import HR", "Upload fichiers Excel\nHR Access mensuels"),
    ]

    for i, (icon, title, desc) in enumerate(pages):
        col = i % 3
        row = i // 3
        x = Inches(0.3) + col * Inches(3.2)
        y = Inches(1.3) + row * Inches(1.8)

        add_rounded_rect(slide, x, y, Inches(3.0), Inches(1.5), RGBColor(0xF0, 0xF2, 0xF5), BOA_BLUE_LIGHT)
        add_text_box(
            slide,
            x,
            y + Inches(0.1),
            Inches(3.0),
            Inches(0.4),
            f"{icon}  {title}",
            font_size=13,
            bold=True,
            color=BOA_BLUE_DARK,
            alignment=PP_ALIGN.CENTER,
        )
        add_text_box(
            slide,
            x + Inches(0.15),
            y + Inches(0.55),
            Inches(2.7),
            Inches(0.8),
            desc,
            font_size=10,
            color=GRAY_DARK,
            alignment=PP_ALIGN.CENTER,
        )

    # Features transversales
    add_text_box(
        slide,
        Inches(0.3),
        Inches(5.2),
        Inches(9),
        Inches(0.35),
        "Fonctionnalités Transversales",
        font_size=13,
        bold=True,
        color=BOA_BLUE_DARK,
    )

    features_list = [
        ("🔐", "Authentification RBAC", "Admin / RH Manager"),
        ("🌍", "Multilingue (i18n)", "FR / EN / AR + RTL"),
        ("🌓", "Thème Clair/Sombre", "Dark mode adaptatif"),
        ("💬", "Assistant IA", "Text-to-SQL, Q&A"),
    ]

    for i, (icon, title, desc) in enumerate(features_list):
        x = Inches(0.3) + i * Inches(2.4)
        add_rounded_rect(slide, x, Inches(5.6), Inches(2.2), Inches(0.8), BOA_BLUE_DARK)
        add_text_box(
            slide,
            x,
            Inches(5.65),
            Inches(2.2),
            Inches(0.35),
            f"{icon}  {title}",
            font_size=10,
            bold=True,
            color=WHITE,
            alignment=PP_ALIGN.CENTER,
        )
        add_text_box(
            slide,
            x,
            Inches(5.95),
            Inches(2.2),
            Inches(0.3),
            desc,
            font_size=9,
            color=BOA_GOLD_LIGHT,
            alignment=PP_ALIGN.CENTER,
        )

    add_footer(slide)

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 27 — AUTHENTIFICATION & SÉCURITÉ
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    set_slide_bg(slide, WHITE)
    add_slide_title_bar(slide, "🔐  Authentification et Contrôle d'Accès (RBAC)")

    # Rôles
    roles_data = [
        ("Vue Overview", "✅ Lecture", "✅ Lecture"),
        ("Gestion Employés", "❌", "✅ CRUD"),
        ("Analyse Hiérarchique", "❌", "✅ Lecture"),
        ("Export PDF/CSV", "❌", "✅ Export"),
        ("Suivi Pipeline", "✅ Lecture", "❌"),
        ("Performance Modèles", "✅ Lecture", "❌"),
        ("Configuration Admin", "✅ CRUD", "❌"),
        ("Assistant IA", "✅", "✅"),
    ]

    add_table(
        slide,
        Inches(0.3),
        Inches(1.15),
        Inches(9.4),
        Inches(3.8),
        ["Page / Fonctionnalité", "Admin Système", "Responsable RH"],
        roles_data,
        header_color=BOA_BLUE,
    )

    # Sécurité future
    add_text_box(
        slide,
        Inches(0.3),
        Inches(5.2),
        Inches(9),
        Inches(0.35),
        "Axes de Renforcement Sécurité (Production)",
        font_size=12,
        bold=True,
        color=BOA_BLUE_DARK,
    )

    add_bullet_text(
        slide,
        Inches(0.3),
        Inches(5.6),
        Inches(9),
        Inches(1.2),
        [
            "Hachage bcrypt + salt pour mots de passe",
            "JWT tokens avec expiration pour sessions",
            "HTTPS obligatoire en production",
            "Audit logging dans table SQL dédiée",
        ],
        font_size=10,
        color=GRAY_DARK,
    )

    add_footer(slide)

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 28 — i18n ET ASSISTANT IA
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    set_slide_bg(slide, WHITE)
    add_slide_title_bar(slide, "🌍  Multilingue (i18n) et Assistant IA Conversationnel")

    # i18n
    add_text_box(
        slide,
        Inches(0.3),
        Inches(1.2),
        Inches(4.5),
        Inches(0.35),
        "Support Multilingue (180+ clés)",
        font_size=13,
        bold=True,
        color=BOA_BLUE_DARK,
    )

    langs_data = [
        ("🇫🇷 Français", "180+", "✅ Complet"),
        ("🇬🇧 Anglais", "180+", "✅ Complet"),
        ("🇸🇦 Arabe", "180+", "✅ Complet + RTL"),
    ]
    add_table(
        slide,
        Inches(0.3),
        Inches(1.65),
        Inches(4.5),
        Inches(1.5),
        ["Langue", "Nb clés", "Statut"],
        langs_data,
        header_color=BOA_BLUE,
    )

    add_text_box(
        slide,
        Inches(0.3),
        Inches(3.3),
        Inches(4.5),
        Inches(0.6),
        "Support RTL automatique pour l'arabe\n" "Direction du texte inversée dynamiquement",
        font_size=10,
        color=GRAY_DARK,
    )

    # Assistant IA
    add_text_box(
        slide,
        Inches(5.2),
        Inches(1.2),
        Inches(4.5),
        Inches(0.35),
        "💬 Assistant IA (Text-to-SQL)",
        font_size=13,
        bold=True,
        color=BOA_BLUE_DARK,
    )

    add_bullet_text(
        slide,
        Inches(5.2),
        Inches(1.65),
        Inches(4.5),
        Inches(2.5),
        [
            "Questions en langage naturel",
            "Traduction automatique en SQL",
            "Exécution sur la base PostgreSQL",
            "Réponse en langage naturel",
            "Questions rapides suggérées",
            "Historique de conversation",
        ],
        font_size=10,
        color=GRAY_DARK,
    )

    # Design UI/UX
    add_text_box(
        slide,
        Inches(0.3),
        Inches(4.3),
        Inches(9),
        Inches(0.35),
        "🎨  Design UI/UX Premium",
        font_size=13,
        bold=True,
        color=BOA_BLUE_DARK,
    )

    design_items = [
        ("Palette BOA", "Bleu #0033A0 + Or #C6A350"),
        ("Glassmorphism", "Backdrop-filter blur + border subtile"),
        ("Typographie", "Inter, poids 400-700"),
        ("Badges risque", "Gradients colorés (Rouge/Orange/Jaune/Vert)"),
    ]

    for i, (title, desc) in enumerate(design_items):
        x = Inches(0.3) + i * Inches(2.4)
        add_rounded_rect(slide, x, Inches(4.8), Inches(2.2), Inches(0.8), RGBColor(0xF0, 0xF2, 0xF5), BOA_GOLD)
        add_text_box(
            slide,
            x + Inches(0.1),
            Inches(4.85),
            Inches(2.0),
            Inches(0.3),
            title,
            font_size=10,
            bold=True,
            color=BOA_BLUE_DARK,
            alignment=PP_ALIGN.CENTER,
        )
        add_text_box(
            slide,
            x + Inches(0.1),
            Inches(5.1),
            Inches(2.0),
            Inches(0.35),
            desc,
            font_size=8,
            color=GRAY_DARK,
            alignment=PP_ALIGN.CENTER,
        )

    add_footer(slide)

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 29 — SCORING ET EXPLICABILITÉ
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    set_slide_bg(slide, WHITE)
    add_slide_title_bar(slide, "🎯  Système de Scoring et Explicabilité")

    # Niveaux de risque
    add_text_box(
        slide,
        Inches(0.3),
        Inches(1.2),
        Inches(4.5),
        Inches(0.35),
        "Niveaux de Risque et Recalibrage",
        font_size=13,
        bold=True,
        color=BOA_BLUE_DARK,
    )

    risk_data = [
        ("🔴 Critique", "85 — 100", "Top 1%", "Intervention urgente"),
        ("🟠 Élevé", "70 — 85", "Top 5%", "Suivi prioritaire"),
        ("🟡 Modéré", "50 — 70", "Top 15%", "Surveillance active"),
        ("🟢 Faible", "30 — 50", "—", "Monitoring standard"),
        ("🔵 Très Faible", "0 — 30", "—", "Aucune action requise"),
    ]
    add_table(
        slide,
        Inches(0.3),
        Inches(1.65),
        Inches(4.8),
        Inches(2.5),
        ["Niveau", "Score", "Percentile", "Action RH"],
        risk_data,
        header_color=BOA_BLUE,
    )

    # Explicabilité
    add_text_box(
        slide,
        Inches(5.5),
        Inches(1.2),
        Inches(4.2),
        Inches(0.35),
        "Explication des Facteurs de Risque",
        font_size=13,
        bold=True,
        color=BOA_BLUE_DARK,
    )

    add_bullet_text(
        slide,
        Inches(5.5),
        Inches(1.65),
        Inches(4.2),
        Inches(2.5),
        [
            "Pour chaque employé à risque :",
            "  • Liste des facteurs détectés",
            "  • Rattachement au modèle clinique",
            "  • Niveau d'impact de chaque facteur",
            "",
            "Exemples de facteurs :",
            "  • Absences MDP élevées (Karasek)",
            "  • Écart auto-éval/N+1 (Siegrist)",
            "  • Changements de manager (INRS)",
        ],
        font_size=10,
        color=GRAY_DARK,
        bullet_char="",
    )

    # Recalibrage
    add_rounded_rect(
        slide, Inches(0.3), Inches(4.5), Inches(9.4), Inches(0.9), RGBColor(0xEF, 0xF6, 0xFF), BOA_BLUE_LIGHT
    )
    add_text_box(
        slide,
        Inches(0.5),
        Inches(4.55),
        Inches(9.0),
        Inches(0.8),
        "🔧 Innovation : Recalibrage par percentile — Quand la calibration absolue place "
        "tous les employés en zone « très faible » (effet du déséquilibre), les niveaux "
        "sont attribués selon le rang relatif, et les scores recalibrés dans des bandes "
        "cohérentes (Critique: 85-100, Élevé: 70-85, etc.).",
        font_size=10,
        bold=True,
        color=BOA_BLUE_DARK,
    )

    add_footer(slide)

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 30 — SECTION : DÉPLOIEMENT
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    add_section_header(slide, "PARTIE 9", "Déploiement et Infrastructure", "Docker Compose — Airflow — MLflow — MinIO")

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 31 — INFRASTRUCTURE DOCKER
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    set_slide_bg(slide, WHITE)
    add_slide_title_bar(slide, "🐳  Infrastructure Docker Compose — 6 Services")

    services_data = [
        ("dashboard", "8501", "Application Streamlit"),
        ("airflow-webserver", "8080", "Interface orchestration"),
        ("airflow-scheduler", "—", "Planificateur DAGs"),
        ("mlflow", "5000", "Suivi des modèles"),
        ("minio", "9000", "Stockage artefacts (S3)"),
        ("postgres", "5432", "Base de données"),
        ("pgadmin", "5050", "Administration BD"),
    ]

    add_table(
        slide,
        Inches(0.3),
        Inches(1.15),
        Inches(9.4),
        Inches(3.2),
        ["Service", "Port", "Rôle"],
        services_data,
        header_color=BOA_BLUE,
    )

    # Avantages
    add_text_box(
        slide,
        Inches(0.3),
        Inches(4.6),
        Inches(9),
        Inches(0.35),
        "Avantages de la Conteneurisation",
        font_size=13,
        bold=True,
        color=BOA_BLUE_DARK,
    )

    add_bullet_text(
        slide,
        Inches(0.3),
        Inches(5.0),
        Inches(4.5),
        Inches(1.5),
        [
            "Environnement identique dev → prod",
            "Démarrage en une commande",
            "Isolation des services",
            "Configuration reproductible",
        ],
        font_size=10,
        color=GRAY_DARK,
    )

    add_bullet_text(
        slide,
        Inches(5.0),
        Inches(5.0),
        Inches(4.5),
        Inches(1.5),
        [
            "Health checks automatiques",
            "Redémarrage auto (restart: always)",
            "Gestion des dépendances inter-services",
            "Tunnel sécurisé pour accès distant",
        ],
        font_size=10,
        color=GRAY_DARK,
    )

    add_footer(slide)

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 32 — PIPELINE AIRFLOW
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    set_slide_bg(slide, WHITE)
    add_slide_title_bar(slide, "🔄  Pipeline Airflow — DAG Mensuel")

    # DAG Steps
    dag_steps = [
        ("1", "Promote\nCandidate", "Promotion du candidat\ndu mois précédent", BOA_GOLD),
        ("2", "Extract\nData", "Extraction données\ndepuis PostgreSQL", BOA_BLUE),
        ("3", "Predict\nCurrent", "Prédictions avec\nle Champion actuel", GREEN),
        ("4", "Train\nModels", "Entraînement de\nnouveaux candidats", ORANGE),
        ("5", "Compare &\nRegister", "Champion vs\nChallenger", BOA_BLUE_LIGHT),
        ("6", "Send\nAlerts", "Alertes email\ncas critiques", RED),
    ]

    for i, (num, title, desc, color) in enumerate(dag_steps):
        x = Inches(0.2) + i * Inches(1.6)
        add_rounded_rect(slide, x, Inches(1.3), Inches(1.4), Inches(1.5), color)
        add_text_box(
            slide,
            x,
            Inches(1.35),
            Inches(1.4),
            Inches(0.6),
            title,
            font_size=10,
            bold=True,
            color=WHITE,
            alignment=PP_ALIGN.CENTER,
        )
        add_text_box(
            slide, x, Inches(1.9), Inches(1.4), Inches(0.8), desc, font_size=8, color=WHITE, alignment=PP_ALIGN.CENTER
        )

    # Flèches
    for i in range(5):
        x = Inches(1.55) + i * Inches(1.6)
        add_text_box(
            slide,
            x,
            Inches(1.8),
            Inches(0.3),
            Inches(0.3),
            "→",
            font_size=16,
            bold=True,
            color=GRAY_DARK,
            alignment=PP_ALIGN.CENTER,
        )

    # Planification
    add_text_box(
        slide,
        Inches(0.3),
        Inches(3.2),
        Inches(9),
        Inches(0.35),
        "⏰  Planification Configurable",
        font_size=13,
        bold=True,
        color=BOA_BLUE_DARK,
    )

    add_text_box(
        slide,
        Inches(0.3),
        Inches(3.6),
        Inches(9),
        Inches(0.8),
        "• CRON mensuel : 0 6 1 * * (1er du mois à 6h)\n"
        "• Jour et heure modifiables depuis le dashboard (sans intervention IT)\n"
        "• Déclenchement manuel possible via l'interface Airflow\n"
        "• Gestion des reprises sur erreur (retries: 2, retry_delay: 15min)",
        font_size=11,
        color=GRAY_DARK,
    )

    # Séparation Inférence / Entraînement
    add_rounded_rect(slide, Inches(0.3), Inches(4.6), Inches(9.4), Inches(1.2), RGBColor(0xFF, 0xF7, 0xED), BOA_GOLD)
    add_text_box(
        slide,
        Inches(0.5),
        Inches(4.65),
        Inches(9.0),
        Inches(1.1),
        "⚡ Point clé : Séparation stricte Inférence / Entraînement\n\n"
        "Les prédictions sont faites avec le Champion actuel AVANT l'entraînement de "
        "nouveaux modèles. Un candidat ne devient Champion qu'au cycle SUIVANT. "
        "Cela évite tout data leakage et garantit la stabilité des prédictions en production.",
        font_size=11,
        bold=True,
        color=BOA_BLUE_DARK,
    )

    add_footer(slide)

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 33 — TESTS ET VALIDATION
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    set_slide_bg(slide, WHITE)
    add_slide_title_bar(slide, "✅  Tests de Robustesse et Validation")

    tests = [
        (
            "🔁",
            "Idempotence",
            "La ré-importation d'un même fichier ne crée "
            "pas de doublons grâce aux contraintes d'unicité et ON CONFLICT DO NOTHING",
        ),
        (
            "🔄",
            "Reproductibilité",
            "L'utilisation de graines aléatoires fixes (random_state=42) "
            "garantit des résultats identiques à chaque exécution",
        ),
        (
            "🛡️",
            "Robustesse Pipeline",
            "Gestion des reprises sur erreur d'Airflow " "(retries, retry_delay) assure la résilience du traitement",
        ),
        (
            "📊",
            "Cohérence Affichages",
            "Vérifications par requêtes SQL directes : " "les valeurs affichées = données en base",
        ),
        (
            "👥",
            "Validation Métier",
            "Les facteurs explicatifs ont été jugés cohérents " "et actionnables par les équipes RH",
        ),
    ]

    for i, (icon, title, desc) in enumerate(tests):
        y = Inches(1.3) + i * Inches(1.1)
        add_rounded_rect(slide, Inches(0.3), y, Inches(0.6), Inches(0.6), BOA_BLUE_DARK)
        add_text_box(
            slide,
            Inches(0.3),
            y + Inches(0.08),
            Inches(0.6),
            Inches(0.4),
            icon,
            font_size=18,
            alignment=PP_ALIGN.CENTER,
        )
        add_text_box(
            slide, Inches(1.1), y, Inches(8.5), Inches(0.3), title, font_size=12, bold=True, color=BOA_BLUE_DARK
        )
        add_text_box(slide, Inches(1.1), y + Inches(0.3), Inches(8.5), Inches(0.5), desc, font_size=10, color=GRAY_DARK)

    add_footer(slide)

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 34 — SECTION : CONCLUSION
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    add_section_header(slide, "PARTIE 10", "Conclusion et Perspectives", "Bilan du projet et axes d'amélioration")

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 35 — BILAN
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    set_slide_bg(slide, WHITE)
    add_slide_title_bar(slide, "✅  Bilan du Projet — Objectifs Atteints")

    achievements = [
        ("✅", "Pipeline ETL automatisé", "Ingestion HR Access → PostgreSQL, idempotent"),
        ("✅", "88 indicateurs comportementaux", "Fondés sur 5 modèles cliniques validés"),
        ("✅", "Modèles ML performants", "AUC > 0.90, rappel PSY = 0.96"),
        ("✅", "Cycle MLOps complet", "Champion/Challenger + détection sur-apprentissage"),
        ("✅", "Dashboard intuitif", "Streamlit + i18n (FR/EN/AR) + thème clair/sombre"),
        ("✅", "Système d'alertes", "Email auto pour cas critiques + facteurs explicatifs"),
        ("✅", "Déployé en production", "4 661 employés actifs, pipeline mensuel"),
    ]

    for i, (icon, title, desc) in enumerate(achievements):
        y = Inches(1.15) + i * Inches(0.78)
        add_text_box(slide, Inches(0.5), y, Inches(0.4), Inches(0.3), icon, font_size=14, color=GREEN)
        add_text_box(
            slide, Inches(1.0), y, Inches(3.5), Inches(0.3), title, font_size=12, bold=True, color=BOA_BLUE_DARK
        )
        add_text_box(slide, Inches(4.5), y, Inches(5.0), Inches(0.3), desc, font_size=10, color=GRAY_DARK)

    # Transformation
    add_rounded_rect(slide, Inches(0.5), Inches(6.0), Inches(9.0), Inches(0.7), RGBColor(0xF0, 0xFD, 0xF4), GREEN)
    add_text_box(
        slide,
        Inches(0.7),
        Inches(6.05),
        Inches(8.6),
        Inches(0.6),
        "🔄 Transformation réussie : Approche RÉACTIVE → Approche PRÉVENTIVE\n"
        "fondée sur les données et scientifiquement étayée.",
        font_size=12,
        bold=True,
        color=RGBColor(0x16, 0x6B, 0x34),
        alignment=PP_ALIGN.CENTER,
    )

    add_footer(slide)

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 36 — PERSPECTIVES
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    set_slide_bg(slide, WHITE)
    add_slide_title_bar(slide, "🔮  Perspectives et Axes d'Amélioration")

    perspectives = [
        ("📊", "Sources de données", "Enrichir avec enquêtes d'engagement\net données de médecine du travail"),
        ("📉", "Model Drift", "Mettre en place une surveillance\nde la dérive des modèles"),
        ("📧", "Mode Digest", "Optimiser les alertes avec un\nrésumé hebdomadaire/mensuel"),
        ("☁️", "Cloud Enterprise", "Déployer sur Azure ML / AWS SageMaker\navec gestion fine des droits"),
        (
            "🧠",
            "Deep Learning",
            "Explorer des architectures plus avancées\n(LSTM, Transformers) sur séquences temporelles",
        ),
        ("🏥", "Extension Bien-être", "Étendre à d'autres dimensions\ndu bien-être au travail"),
    ]

    for i, (icon, title, desc) in enumerate(perspectives):
        col = i % 2
        row = i // 2
        x = Inches(0.3) + col * Inches(4.9)
        y = Inches(1.3) + row * Inches(1.5)

        add_rounded_rect(slide, x, y, Inches(4.6), Inches(1.2), RGBColor(0xF0, 0xF2, 0xF5), BOA_BLUE_LIGHT)
        add_text_box(slide, x + Inches(0.15), y + Inches(0.1), Inches(0.5), Inches(0.4), icon, font_size=18)
        add_text_box(
            slide,
            x + Inches(0.7),
            y + Inches(0.1),
            Inches(3.7),
            Inches(0.3),
            title,
            font_size=12,
            bold=True,
            color=BOA_BLUE_DARK,
        )
        add_text_box(
            slide, x + Inches(0.7), y + Inches(0.45), Inches(3.7), Inches(0.6), desc, font_size=10, color=GRAY_DARK
        )

    # Limites
    add_text_box(
        slide,
        Inches(0.3),
        Inches(5.8),
        Inches(9),
        Inches(0.35),
        "⚠️  Limites identifiées",
        font_size=12,
        bold=True,
        color=ORANGE,
    )
    add_text_box(
        slide,
        Inches(0.3),
        Inches(6.1),
        Inches(9),
        Inches(0.6),
        "• Données de démonstration incluant une part de simulation  "
        "• Quotas SMTP pour alertes  "
        "• Validation clinique à approfondir sur le long terme",
        font_size=10,
        color=GRAY_DARK,
    )

    add_footer(slide)

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 37 — COMPÉTENCES ACQUISES
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    set_slide_bg(slide, WHITE)
    add_slide_title_bar(slide, "🎓  Compétences Acquises")

    skills = [
        ("🤖", "MLOps", "Cycle de vie complet des modèles ML en production"),
        ("🐳", "DevOps / Docker", "Architectures conteneurisées multi-services"),
        ("📊", "Data Science", "Feature engineering, classification, SMOTE, évaluation"),
        ("🗄️", "Bases de données", "PostgreSQL avancé, modélisation, ETL"),
        ("🎨", "Data Visualization", "Dashboards interactifs, Plotly, Streamlit"),
        ("💼", "Métier RH", "Traduction besoin métier → solution technique explicable"),
        ("📚", "Recherche", "Ancrage clinique, modèles psychologiques du travail"),
    ]

    for i, (icon, title, desc) in enumerate(skills):
        y = Inches(1.2) + i * Inches(0.8)
        add_rounded_rect(slide, Inches(0.5), y, Inches(0.5), Inches(0.5), BOA_BLUE_DARK)
        add_text_box(
            slide,
            Inches(0.5),
            y + Inches(0.05),
            Inches(0.5),
            Inches(0.4),
            icon,
            font_size=16,
            alignment=PP_ALIGN.CENTER,
        )
        add_text_box(
            slide,
            Inches(1.2),
            y + Inches(0.02),
            Inches(2.5),
            Inches(0.3),
            title,
            font_size=13,
            bold=True,
            color=BOA_BLUE_DARK,
        )
        add_text_box(
            slide, Inches(3.8), y + Inches(0.05), Inches(5.8), Inches(0.4), desc, font_size=11, color=GRAY_DARK
        )

    add_footer(slide)

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 38 — PAGE DE FIN / MERCI
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    set_slide_bg(slide, BOA_BLUE_DARK)

    add_shape_rect(slide, Inches(0), Inches(0), Inches(10), Inches(0.08), BOA_GOLD)
    add_shape_rect(slide, Inches(0), Inches(7.42), Inches(10), Inches(0.08), BOA_GOLD)

    add_text_box(
        slide,
        Inches(1),
        Inches(1.5),
        Inches(8),
        Inches(1.0),
        "Merci de votre attention",
        font_size=40,
        bold=True,
        color=WHITE,
        alignment=PP_ALIGN.CENTER,
    )

    add_shape_rect(slide, Inches(3), Inches(2.7), Inches(4), Inches(0.03), BOA_GOLD)

    add_text_box(
        slide,
        Inches(1),
        Inches(3.0),
        Inches(8),
        Inches(0.6),
        "Plateforme MLOps de Détection Proactive\ndes Risques Psychosociaux — Bank of Africa",
        font_size=18,
        color=BOA_GOLD_LIGHT,
        alignment=PP_ALIGN.CENTER,
    )

    add_text_box(
        slide,
        Inches(1),
        Inches(4.0),
        Inches(8),
        Inches(0.5),
        "Sanaa RSSAIM",
        font_size=22,
        bold=True,
        color=WHITE,
        alignment=PP_ALIGN.CENTER,
    )

    add_text_box(
        slide,
        Inches(1),
        Inches(4.6),
        Inches(8),
        Inches(0.5),
        "Master d'Excellence en Analytique de Données et Intelligence Artificielle",
        font_size=12,
        color=GRAY_MED,
        alignment=PP_ALIGN.CENTER,
    )

    add_text_box(
        slide,
        Inches(1),
        Inches(5.3),
        Inches(8),
        Inches(0.8),
        "Encadrant académique : Pr. AITLAHCEN Yassine\n"
        "Encadrant professionnel : M. Nabil MIHFAD\n"
        "Université Ibn Zohr — Faculté des Sciences — Centre d'Excellence IT",
        font_size=11,
        color=GRAY_MED,
        alignment=PP_ALIGN.CENTER,
    )

    add_text_box(
        slide,
        Inches(1),
        Inches(6.3),
        Inches(8),
        Inches(0.4),
        "Questions ?",
        font_size=24,
        bold=True,
        color=BOA_GOLD,
        alignment=PP_ALIGN.CENTER,
    )

    # ═════════════════════════════════════════════════════════════════════════
    # SAUVEGARDE
    # ═════════════════════════════════════════════════════════════════════════
    base_dir = os.path.dirname(os.path.abspath(__file__))
    output_path = os.path.join(base_dir, "Presentation_PFE_RPS_BOA.pptx")
    try:
        prs.save(output_path)
    except PermissionError:
        # Le fichier cible est ouvert dans PowerPoint (verrouille) : on
        # enregistre sous un nom de secours pour ne pas perdre la generation.
        output_path = os.path.join(base_dir, "Presentation_PFE_RPS_BOA_MAJ.pptx")
        prs.save(output_path)
        print("  [!] 'Presentation_PFE_RPS_BOA.pptx' etait ouvert (verrouille).")
        print("      -> Enregistre sous : Presentation_PFE_RPS_BOA_MAJ.pptx")
    print(f"\n{'='*60}")
    print(f"  [OK] Presentation generee avec succes !")
    print(f"  Fichier      : {output_path}")
    print(f"  Nb de slides : {len(prs.slides)}")
    print(f"{'='*60}\n")
    return output_path


if __name__ == "__main__":
    build_presentation()
