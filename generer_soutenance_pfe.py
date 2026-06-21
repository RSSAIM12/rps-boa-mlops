"""
generer_soutenance_pfe.py
=========================
Génère automatiquement la présentation PowerPoint de soutenance PFE.
Usage : python generer_soutenance_pfe.py
Sortie : Soutenance_PFE_RPS_BOA_FINAL.pptx
"""

import os
import sys

try:
    from lxml import etree
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.text import PP_ALIGN
    from pptx.oxml.ns import qn
    from pptx.util import Emu, Inches, Pt
except ImportError:
    print("Installation des dépendances...")
    os.system("pip install python-pptx lxml")
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.text import PP_ALIGN
    from pptx.util import Emu, Inches, Pt

# ── Couleurs BOA ─────────────────────────────────────────────────────────────
BOA_BLUE = RGBColor(0x00, 0x30, 0x87)  # Bleu BOA officiel
BOA_DARK = RGBColor(0x00, 0x1A, 0x57)  # Bleu foncé
BOA_GOLD = RGBColor(0xD4, 0xAF, 0x37)  # Or BOA
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT_BG = RGBColor(0xF0, 0xF4, 0xFA)  # Fond clair bleuté
DARK_TEXT = RGBColor(0x1A, 0x1A, 0x2E)
GRAY_TEXT = RGBColor(0x64, 0x74, 0x8B)
RED_RISK = RGBColor(0xDC, 0x26, 0x26)
GREEN_OK = RGBColor(0x16, 0x65, 0x34)
VIOLET_UIZ = RGBColor(0x70, 0x30, 0xA0)

IMG = "images/"  # Dossier images


# ── Utilitaires ───────────────────────────────────────────────────────────────
def add_colored_rect(slide, x, y, w, h, color, alpha=None):
    from pptx.util import Emu

    shape = slide.shapes.add_shape(1, x, y, w, h)  # MSO_SHAPE_TYPE.RECTANGLE
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    return shape


def add_text_box(
    slide,
    text,
    x,
    y,
    w,
    h,
    font_size=18,
    bold=False,
    color=DARK_TEXT,
    align=PP_ALIGN.LEFT,
    italic=False,
    font_name="Calibri",
):
    txBox = slide.shapes.add_textbox(x, y, w, h)
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    run.font.name = font_name
    return txBox


def add_image_safe(slide, path, x, y, w, h=None):
    if os.path.exists(path):
        if h:
            slide.shapes.add_picture(path, x, y, w, h)
        else:
            slide.shapes.add_picture(path, x, y, w)
        return True
    print(f"  [WARN] Image manquante : {path}")
    return False


def add_notes(slide, text):
    notes_slide = slide.notes_slide
    tf = notes_slide.notes_text_frame
    tf.text = text


def add_bullet_text(slide, items, x, y, w, h, font_size=16, color=DARK_TEXT, bullet_char="▸ ", bold_first=False):
    txBox = slide.shapes.add_textbox(x, y, w, h)
    tf = txBox.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.space_before = Pt(4)
        run = p.add_run()
        run.text = bullet_char + item
        run.font.size = Pt(font_size)
        run.font.color.rgb = color
        run.font.bold = bold_first and i == 0
        run.font.name = "Calibri"


def slide_header(slide, title, subtitle=None, dark=True):
    """Ajoute un en-tête coloré en haut du slide."""
    bg_color = BOA_DARK if dark else BOA_BLUE
    rect = add_colored_rect(slide, Inches(0), Inches(0), Inches(13.33), Inches(1.4), bg_color)
    add_text_box(
        slide,
        title,
        Inches(0.4),
        Inches(0.15),
        Inches(11),
        Inches(0.8),
        font_size=28,
        bold=True,
        color=WHITE,
        align=PP_ALIGN.LEFT,
    )
    if subtitle:
        add_text_box(
            slide,
            subtitle,
            Inches(0.4),
            Inches(0.85),
            Inches(10),
            Inches(0.5),
            font_size=14,
            bold=False,
            color=BOA_GOLD,
            align=PP_ALIGN.LEFT,
        )
    # Ligne dorée
    line = add_colored_rect(slide, Inches(0), Inches(1.38), Inches(13.33), Pt(3), BOA_GOLD)


def set_slide_bg(slide, color=WHITE):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


# ══════════════════════════════════════════════════════════════════════════════
# CRÉATION DES SLIDES
# ══════════════════════════════════════════════════════════════════════════════


def make_slide_titre(prs):
    """Slide 1 : Titre"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank
    set_slide_bg(slide, BOA_DARK)

    # Fond dégradé simulé : rectangle bleu foncé + bande dorée bas
    add_colored_rect(slide, Inches(0), Inches(6.7), Inches(13.33), Inches(0.45), BOA_GOLD)

    # Logos
    add_image_safe(slide, IMG + "BANKOFAFRICA-LOGOO.png", Inches(0.3), Inches(0.2), Inches(2.2))
    add_image_safe(slide, IMG + "tamayouz.png", Inches(9.5), Inches(0.1), Inches(2.0))
    add_image_safe(slide, IMG + "Faculte.png", Inches(11.6), Inches(0.2), Inches(1.5))

    # Ligne séparatrice
    add_colored_rect(slide, Inches(0.4), Inches(1.3), Inches(12.5), Pt(2), BOA_GOLD)

    # Titre principal
    add_text_box(
        slide,
        "Conception et Déploiement d'une Plateforme MLOps\nde Détection Proactive des Risques Psychosociaux",
        Inches(0.4),
        Inches(1.5),
        Inches(12.5),
        Inches(1.8),
        font_size=30,
        bold=True,
        color=WHITE,
        align=PP_ALIGN.CENTER,
    )

    # Sous-titre
    add_text_box(
        slide,
        "— Projet de Fin d'Études —",
        Inches(0.4),
        Inches(3.35),
        Inches(12.5),
        Inches(0.5),
        font_size=16,
        bold=False,
        color=BOA_GOLD,
        align=PP_ALIGN.CENTER,
        italic=True,
    )

    # Étudiante
    add_text_box(
        slide,
        "RSSAIM SANAA",
        Inches(0.4),
        Inches(3.95),
        Inches(12.5),
        Inches(0.55),
        font_size=22,
        bold=True,
        color=WHITE,
        align=PP_ALIGN.CENTER,
    )

    add_text_box(
        slide,
        "Master Excellence — Analytique de Données et Intelligence Artificielle",
        Inches(0.4),
        Inches(4.55),
        Inches(12.5),
        Inches(0.45),
        font_size=14,
        bold=False,
        color=LIGHT_BG,
        align=PP_ALIGN.CENTER,
    )

    # Jury
    jury_text = "Encadrant : Pr. AITLAHCEN Yassine   |   Encadrant pro : M. MIHFAD Nabil (BOA)"
    add_text_box(
        slide,
        jury_text,
        Inches(0.4),
        Inches(5.2),
        Inches(12.5),
        Inches(0.45),
        font_size=13,
        color=LIGHT_BG,
        align=PP_ALIGN.CENTER,
    )

    add_text_box(
        slide,
        "Soutenance le 01 Juillet 2026   —   Université Ibn Zohr, Agadir",
        Inches(0.4),
        Inches(5.7),
        Inches(12.5),
        Inches(0.4),
        font_size=12,
        color=BOA_GOLD,
        align=PP_ALIGN.CENTER,
    )

    add_notes(
        slide,
        """Bonjour à toutes et à tous.

Monsieur le Président, Madame, Monsieur les membres du jury, je vous remercie de l'honneur que vous me faites en évaluant ce travail.

Je suis RSSAIM Sanaa, étudiante en Master Excellence en Analytique de Données et Intelligence Artificielle à la Faculté des Sciences d'Agadir.

Aujourd'hui, je vous présente mon Projet de Fin d'Études réalisé au sein de Bank of Africa, intitulé : "Conception et Déploiement d'une Plateforme MLOps de Détection Proactive des Risques Psychosociaux".""",
    )
    return slide


def make_slide_plan(prs):
    """Slide 2 : Plan"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, WHITE)
    slide_header(slide, "Plan de la présentation")

    plans = [
        ("I", "Contexte et problématique", "Enjeux RPS, Bank of Africa, gap analytique"),
        (
            "II",
            "Cadre théorique et ancrage scientifique",
            "Modèles cliniques de référence (Karasek, Siegrist, Maslach…)",
        ),
        ("III", "Conception de la solution", "Architecture MLOps, modélisation des données, DAG Airflow"),
        ("IV", "Réalisation et implémentation", "ETL, Feature Engineering, Entraînement, Dashboard"),
        ("V", "Résultats et validation", "Performances des modèles, démo, tests de robustesse"),
    ]

    y = Inches(1.6)
    colors = [BOA_BLUE, BOA_BLUE, BOA_BLUE, BOA_BLUE, BOA_BLUE]
    for i, (num, title, desc) in enumerate(plans):
        # Numéro
        add_colored_rect(slide, Inches(0.4), y, Inches(0.65), Inches(0.65), BOA_BLUE)
        add_text_box(
            slide,
            num,
            Inches(0.4),
            y + Pt(6),
            Inches(0.65),
            Inches(0.55),
            font_size=18,
            bold=True,
            color=WHITE,
            align=PP_ALIGN.CENTER,
        )
        # Titre section
        add_text_box(slide, title, Inches(1.2), y, Inches(8), Inches(0.38), font_size=18, bold=True, color=BOA_DARK)
        # Description
        add_text_box(
            slide,
            desc,
            Inches(1.2),
            y + Inches(0.35),
            Inches(10),
            Inches(0.32),
            font_size=13,
            color=GRAY_TEXT,
            italic=True,
        )
        y += Inches(0.95)

    add_notes(
        slide,
        """Ma présentation s'articule en cinq parties.

Je commencerai par poser le contexte et la problématique : pourquoi les risques psychosociaux sont-ils un enjeu critique, et quel est le gap que ce projet vient combler chez Bank of Africa.

Ensuite je présenterai le cadre théorique et scientifique sur lequel repose toute notre démarche.

Dans un troisième temps, je détaillerai la conception de la solution : architecture, données et pipeline.

La quatrième partie sera consacrée à la réalisation concrète — le code, les modèles, le tableau de bord.

Enfin je présenterai les résultats obtenus et leur validation.""",
    )
    return slide


def make_slide_contexte(prs):
    """Slide 3 : Contexte - Enjeux RPS"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, WHITE)
    slide_header(slide, "Contexte", "Une crise silencieuse de la santé mentale au travail")

    # 4 KPI boxes
    kpis = [
        ("1 Milliard", "de personnes souffrent\nde troubles mentaux", RED_RISK),
        ("12 Milliards", "de journées de travail\nperdues chaque année", BOA_BLUE),
        ("1 000 Mds $", "de perte économique\nmondiale annuelle", BOA_GOLD),
        ("44 %", "des travailleurs européens\nexposés aux RPS", VIOLET_UIZ),
    ]
    x_positions = [Inches(0.3), Inches(3.6), Inches(6.9), Inches(10.2)]
    for (val, label, color), x in zip(kpis, x_positions):
        add_colored_rect(slide, x, Inches(1.7), Inches(3.0), Inches(2.0), color)
        add_text_box(
            slide,
            val,
            x,
            Inches(1.85),
            Inches(3.0),
            Inches(0.7),
            font_size=24,
            bold=True,
            color=WHITE,
            align=PP_ALIGN.CENTER,
        )
        add_text_box(
            slide, label, x, Inches(2.55), Inches(3.0), Inches(0.7), font_size=12, color=WHITE, align=PP_ALIGN.CENTER
        )

    # Sources
    add_text_box(
        slide,
        "Sources : OMS (2022), BIT (2016), Eurofound (2021)",
        Inches(0.4),
        Inches(3.85),
        Inches(12),
        Inches(0.3),
        font_size=10,
        color=GRAY_TEXT,
        italic=True,
        align=PP_ALIGN.CENTER,
    )

    # Secteur bancaire
    add_colored_rect(slide, Inches(0.3), Inches(4.25), Inches(12.7), Inches(2.15), LIGHT_BG)
    add_text_box(
        slide,
        "🏦  Le secteur bancaire : un terrain particulièrement exposé",
        Inches(0.5),
        Inches(4.35),
        Inches(12),
        Inches(0.45),
        font_size=16,
        bold=True,
        color=BOA_DARK,
    )
    bullets = [
        "Pression commerciale intense et objectifs quantitatifs permanents",
        "Cadre réglementaire contraignant (Bâle III, conformité, lutte anti-blanchiment)",
        "Relation client exigeante : exposition quotidienne aux exigences émotionnelles",
        "Transformation digitale accélérée → insécurité professionnelle croissante",
    ]
    add_bullet_text(slide, bullets, Inches(0.5), Inches(4.85), Inches(12.3), Inches(1.5), font_size=14, color=DARK_TEXT)

    add_notes(
        slide,
        """Commençons par le contexte.

La santé mentale au travail est aujourd'hui une crise de santé publique mondiale. Selon l'OMS, un milliard de personnes souffrent de troubles mentaux, et les pathologies liées au travail représentent une part significative de ce chiffre.

Le BIT chiffre à 12 milliards les journées de travail perdues chaque année, pour un coût de 1 000 milliards de dollars. En Europe, Eurofound rapporte que 44% des travailleurs sont exposés à des facteurs psychosociaux intenses.

Le secteur bancaire est particulièrement touché : pression des objectifs, cadre réglementaire lourd, exigences émotionnelles de la relation client, et transformation digitale permanente créent un environnement à fort risque psychosocial.""",
    )
    return slide


def make_slide_boa(prs):
    """Slide 4 : Bank of Africa"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, WHITE)
    slide_header(slide, "Organisme d'accueil", "Bank of Africa — Groupe bancaire panafricain")

    add_image_safe(slide, IMG + "BANKOFAFRICA-LOGOO.png", Inches(0.4), Inches(1.6), Inches(3.0))

    chiffres = [
        ("32 pays", "sur 4 continents"),
        ("~2 000", "points de vente en Afrique"),
        ("6,6 millions", "de clients"),
        ("+60 ans", "d'histoire"),
        ("4 245", "employés actifs (périmètre projet)"),
    ]
    y = Inches(1.6)
    for val, label in chiffres:
        add_colored_rect(slide, Inches(4.2), y, Inches(0.08), Inches(0.48), BOA_GOLD)
        add_text_box(slide, val, Inches(4.5), y, Inches(3.5), Inches(0.32), font_size=18, bold=True, color=BOA_BLUE)
        add_text_box(
            slide, label, Inches(4.5), y + Inches(0.28), Inches(5), Inches(0.25), font_size=13, color=GRAY_TEXT
        )
        y += Inches(0.88)

    # Contexte projet
    add_colored_rect(slide, Inches(0.3), Inches(6.0), Inches(12.7), Inches(1.45), BOA_BLUE)
    add_text_box(
        slide,
        "🎯  Mission du stage : concevoir une plateforme MLOps de détection proactive des RPS\n"
        "pour les 4 245 collaborateurs actifs — Direction des Ressources Humaines",
        Inches(0.6),
        Inches(6.15),
        Inches(12.2),
        Inches(1.0),
        font_size=15,
        bold=False,
        color=WHITE,
        align=PP_ALIGN.CENTER,
    )

    add_notes(
        slide,
        """Bank of Africa est un groupe bancaire panafricain de référence, présent dans 32 pays sur 4 continents, avec près de 2 000 points de vente et 6,6 millions de clients.

C'est un groupe qui considère son capital humain comme un pilier stratégique de son développement. C'est dans ce contexte, et à la demande de la Direction des Ressources Humaines, que j'ai réalisé ce projet.

Ma mission était de concevoir et déployer une plateforme d'intelligence artificielle capable de détecter proactivement les employés en situation de risque psychosocial, sur un périmètre de 4 245 collaborateurs actifs.""",
    )
    return slide


def make_slide_problematique(prs):
    """Slide 5 : Problématique"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, WHITE)
    slide_header(slide, "Problématique", "Du diagnostic réactif à la détection proactive")

    # Gauche : approches actuelles
    add_colored_rect(slide, Inches(0.3), Inches(1.6), Inches(5.8), Inches(4.8), LIGHT_BG)
    add_text_box(
        slide,
        "❌  Gestion traditionnelle (Actuel)",
        Inches(0.5),
        Inches(1.7),
        Inches(5.4),
        Inches(0.45),
        font_size=15,
        bold=True,
        color=RED_RISK,
    )
    limits = [
        "Enquêtes annuelles → snapshot ponctuel",
        "Signalements individuels → sous-déclaration",
        "Médecine du travail → intervention a posteriori",
        "Détection APRÈS la souffrance installée",
    ]
    add_bullet_text(
        slide,
        limits,
        Inches(0.5),
        Inches(2.2),
        Inches(5.4),
        Inches(2.5),
        font_size=13,
        color=DARK_TEXT,
        bullet_char="✗  ",
    )

    # Maturité analytique
    add_text_box(
        slide,
        "Maturité analytique de BOA :",
        Inches(0.5),
        Inches(4.5),
        Inches(5.4),
        Inches(0.35),
        font_size=14,
        bold=True,
        color=BOA_DARK,
    )
    levels = [
        ("Descriptif", "Couvert ✓ (Excel, Tableau)", GREEN_OK),
        ("Diagnostique", "Couvert ✓ (analyses)", GREEN_OK),
        ("Prédictif", "ABSENT ✗ → besoin du projet", RED_RISK),
    ]
    y = Inches(4.9)
    for level, status, color in levels:
        add_text_box(
            slide, f"{level} :", Inches(0.5), y, Inches(2.2), Inches(0.35), font_size=13, bold=True, color=BOA_DARK
        )
        add_text_box(
            slide,
            status,
            Inches(2.8),
            y,
            Inches(3.0),
            Inches(0.35),
            font_size=13,
            color=color,
            bold=(level == "Prédictif"),
        )
        y += Inches(0.42)

    # Droite : notre solution
    add_colored_rect(slide, Inches(6.5), Inches(1.6), Inches(6.5), Inches(4.8), BOA_BLUE)
    add_text_box(
        slide,
        "✓  Solution proposée",
        Inches(6.7),
        Inches(1.7),
        Inches(6.1),
        Inches(0.45),
        font_size=15,
        bold=True,
        color=BOA_GOLD,
    )
    solutions = [
        "Exploitation des données HR Access existantes",
        "88 variables comportementales par employé",
        "Modèles ML entraînés sur 5 000 employés",
        "Détection mensuelle automatisée (Airflow)",
        "Explications actionnables pour les RH",
        "Pipeline MLOps industrialisé (Docker)",
    ]
    add_bullet_text(
        slide,
        solutions,
        Inches(6.7),
        Inches(2.25),
        Inches(6.0),
        Inches(3.5),
        font_size=14,
        color=WHITE,
        bullet_char="▸  ",
    )

    # Question centrale
    add_colored_rect(slide, Inches(0.3), Inches(6.55), Inches(12.7), Inches(0.9), BOA_GOLD)
    add_text_box(
        slide,
        "Comment exploiter les données RH disponibles pour détecter proactivement les employés "
        "à risque psychosocial, avec des prédictions explicables et actionnables ?",
        Inches(0.5),
        Inches(6.6),
        Inches(12.3),
        Inches(0.8),
        font_size=14,
        bold=True,
        color=BOA_DARK,
        align=PP_ALIGN.CENTER,
        italic=True,
    )

    add_notes(
        slide,
        """La problématique est claire : la gestion des RPS chez BOA est aujourd'hui entièrement réactive.

Les enquêtes annuelles ne captent que des snapshots, les signalements souffrent d'un biais de sous-déclaration massif, et la médecine du travail intervient après que la souffrance est déjà installée.

Pourtant, BOA dispose d'un patrimoine de données RH exceptionnel dans HR Access. L'organisation maîtrise les niveaux descriptif et diagnostique, mais il lui manque le niveau prédictif.

Notre question centrale : comment exploiter ces données pour anticiper plutôt que réagir ?""",
    )
    return slide


def make_slide_architecture(prs):
    """Slide 6 : Architecture globale"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, WHITE)
    slide_header(slide, "Architecture de la solution", "Plateforme MLOps conteneurisée — 6 composants")

    add_image_safe(slide, IMG + "Arch.png", Inches(0.3), Inches(1.55), Inches(8.5), Inches(5.6))

    # Légende composants
    composants = [
        (BOA_BLUE, "PostgreSQL", "Base de données centrale"),
        (BOA_BLUE, "Airflow", "Orchestration mensuelle"),
        (BOA_BLUE, "MLflow", "Traçabilité modèles"),
        (BOA_BLUE, "MinIO", "Stockage artefacts (S3)"),
        (BOA_BLUE, "Streamlit", "Tableau de bord RH"),
        (BOA_GOLD, "Docker", "Conteneurisation totale"),
    ]
    y = Inches(1.7)
    for color, name, desc in composants:
        add_colored_rect(slide, Inches(9.1), y, Inches(0.15), Inches(0.38), color)
        add_text_box(slide, name, Inches(9.4), y, Inches(2.5), Inches(0.25), font_size=13, bold=True, color=BOA_DARK)
        add_text_box(
            slide, desc, Inches(9.4), y + Inches(0.2), Inches(3.7), Inches(0.22), font_size=11, color=GRAY_TEXT
        )
        y += Inches(0.82)

    add_notes(
        slide,
        """Voici l'architecture globale de la plateforme. Elle repose sur 6 composants open-source conteneurisés avec Docker Compose.

Le flux est le suivant : les fichiers Excel HR Access sont importés dans PostgreSQL via le pipeline ETL. Chaque mois, Apache Airflow orchestre automatiquement le cycle complet : extraction, feature engineering, prédiction avec le modèle champion, envoi des alertes, et entraînement de nouveaux modèles candidats.

MLflow assure la traçabilité de toutes les expériences, MinIO stocke les artefacts modèles, et Streamlit offre l'interface de visualisation aux équipes RH.

Toute la stack est 100% open-source, déployée localement pour garantir la souveraineté des données sensibles de Bank of Africa.""",
    )
    return slide


def make_slide_scientifique(prs):
    """Slide 7 : Ancrage scientifique"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, WHITE)
    slide_header(slide, "Ancrage scientifique", "5 modèles cliniques validés → 88 variables opérationnelles")

    modeles = [
        ("Karasek (1990)", "Demande-Contrôle", "Heures supp., absentéisme", "Karasek DC"),
        ("Siegrist (1996)", "Effort-Récompense", "Écart auto-éval / N+1", "ERI"),
        ("Maslach (1981)", "Burnout — MBI", "Retards, dégradation notes", "MBI"),
        ("Bakker (2007)", "Job Demands-Resources", "Absence de formation", "JD-R"),
        ("INRS (2013)", "Cadre organisationnel", "Sanctions, changements mgr.", "INRS"),
        ("OMS CIM-11", "Détresse clinique", "Certificats psychiatriques", "OMS"),
    ]

    headers = ["Modèle", "Dimension", "Indicateur HR Access", "Référence"]
    col_w = [Inches(2.8), Inches(2.5), Inches(3.5), Inches(1.8)]
    col_x = [Inches(0.3), Inches(3.15), Inches(5.7), Inches(9.25)]

    # En-tête tableau
    for h, x, w in zip(headers, col_x, col_w):
        add_colored_rect(slide, x, Inches(1.6), w - Inches(0.05), Inches(0.42), BOA_BLUE)
        add_text_box(
            slide,
            h,
            x + Inches(0.05),
            Inches(1.63),
            w - Inches(0.1),
            Inches(0.38),
            font_size=13,
            bold=True,
            color=WHITE,
        )

    y = Inches(2.08)
    for i, (m, dim, ind, ref) in enumerate(modeles):
        bg = LIGHT_BG if i % 2 == 0 else WHITE
        row_h = Inches(0.65)
        for x, w in zip(col_x, col_w):
            add_colored_rect(slide, x, y, w - Inches(0.05), row_h, bg)
        vals = [m, dim, ind, ref]
        for val, x, w in zip(vals, col_x, col_w):
            bold = x == col_x[0]
            color = BOA_DARK if bold else DARK_TEXT
            add_text_box(
                slide,
                val,
                x + Inches(0.05),
                y + Inches(0.12),
                w - Inches(0.1),
                Inches(0.45),
                font_size=12,
                bold=bold,
                color=color,
            )
        y += row_h

    # Score en bas
    add_colored_rect(slide, Inches(0.3), Inches(6.65), Inches(12.7), Inches(0.72), BOA_GOLD)
    add_text_box(
        slide,
        "🔬  Chaque variable construite est la traduction directe d'un construit clinique validé "
        "— aucun choix arbitraire",
        Inches(0.5),
        Inches(6.72),
        Inches(12.3),
        Inches(0.55),
        font_size=15,
        bold=True,
        color=BOA_DARK,
        align=PP_ALIGN.CENTER,
    )

    add_notes(
        slide,
        """Ce qui distingue notre approche d'une corrélation statistique aveugle, c'est son ancrage scientifique rigoureux.

Chacune des 88 variables construites est la traduction directe d'un modèle clinique validé par des décennies de recherche en psychologie du travail.

Le modèle de Karasek nous donne les indicateurs de surcharge et de tension au travail. Siegrist nous guide sur le déséquilibre effort-récompense. Maslach sur les marqueurs comportementaux du burnout. Bakker sur le déficit de ressources. L'INRS sur les signaux organisationnels. Et l'OMS avec les certificats psychiatriques comme marqueurs cliniques directs.

Cette légitimité scientifique est fondamentale : elle assure la crédibilité de la solution auprès des équipes RH et justifie éthiquement la démarche.""",
    )
    return slide


def make_slide_etl(prs):
    """Slide 8 : ETL & Données"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, WHITE)
    slide_header(slide, "Pipeline ETL & Base de données", "De HR Access à PostgreSQL — 11 tables relationnelles")

    add_image_safe(
        slide, IMG + "diagram-export-11-06-2026-17_16_36.png", Inches(0.3), Inches(1.6), Inches(6.5), Inches(3.8)
    )
    add_image_safe(slide, IMG + "Table.png", Inches(7.0), Inches(1.6), Inches(6.0), Inches(3.8))

    # Étapes ETL
    etapes = [
        ("Extract", "Lecture des feuilles Excel HR Access (11 onglets)"),
        ("Transform", "Nettoyage, typage, NaT/NaN → NULL PostgreSQL"),
        ("Load", "Insertion idempotente ON CONFLICT DO NOTHING"),
    ]
    y = Inches(5.6)
    colors_etl = [BOA_BLUE, VIOLET_UIZ, GREEN_OK]
    for (step, desc), color in zip(etapes, colors_etl):
        add_colored_rect(slide, Inches(0.3), y, Inches(1.3), Inches(0.52), color)
        add_text_box(
            slide,
            step,
            Inches(0.3),
            y + Inches(0.06),
            Inches(1.3),
            Inches(0.38),
            font_size=14,
            bold=True,
            color=WHITE,
            align=PP_ALIGN.CENTER,
        )
        add_text_box(
            slide, desc, Inches(1.8), y + Inches(0.08), Inches(11.0), Inches(0.4), font_size=13, color=DARK_TEXT
        )
        y += Inches(0.6)

    add_notes(
        slide,
        """La première brique de la plateforme est le pipeline ETL.

Les données sont extraites manuellement depuis HR Access sous forme de fichiers Excel mensuels — une contrainte réelle de l'infrastructure bancaire — puis chargées dans PostgreSQL via notre pipeline.

Le schéma comprend 11 tables métier : employés, absences, congés, évaluations, formations, missions, mobilités, sanctions, pointage, historique hiérarchique, et diplômes.

Un point technique important : la gestion des valeurs manquantes entre pandas (NaT/NaN) et PostgreSQL (NULL) a nécessité une conversion cellule par cellule. L'idempotence est garantie par la clause ON CONFLICT DO NOTHING — ré-importer un fichier ne crée jamais de doublons.

L'import est aussi accessible directement depuis le tableau de bord, sans ligne de commande.""",
    )
    return slide


def make_slide_features(prs):
    """Slide 9 : Feature Engineering"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, WHITE)
    slide_header(slide, "Feature Engineering", "88 variables comportementales + 3 scores composites")

    familles = [
        ("Absentéisme", "16 vars", "Nb, durée, irrégularité, cert. psy, pente temporelle"),
        ("Charge de travail", "8 vars", "Heures supp., jours travaillés"),
        ("Performance", "14 vars", "Notes N+1, écart auto/N+1, pente évaluation"),
        ("Développement", "10 vars", "Formations suivies, absences en formation"),
        ("Organisationnel", "12 vars", "Changements de manager, sanctions, retards"),
        ("Congés", "8 vars", "Solde, droits, pente temporelle"),
    ]

    y = Inches(1.65)
    col2_x = Inches(4.4)
    for fam, nb, desc in familles:
        add_colored_rect(slide, Inches(0.3), y, Inches(3.8), Inches(0.6), LIGHT_BG)
        add_colored_rect(slide, Inches(0.3), y, Inches(0.06), Inches(0.6), BOA_BLUE)
        add_text_box(
            slide,
            fam,
            Inches(0.5),
            y + Inches(0.05),
            Inches(2.5),
            Inches(0.28),
            font_size=14,
            bold=True,
            color=BOA_DARK,
        )
        add_text_box(
            slide,
            nb,
            Inches(3.2),
            y + Inches(0.12),
            Inches(0.9),
            Inches(0.32),
            font_size=13,
            bold=True,
            color=BOA_BLUE,
            align=PP_ALIGN.CENTER,
        )
        add_text_box(
            slide, desc, Inches(0.5), y + Inches(0.32), Inches(3.6), Inches(0.28), font_size=11, color=GRAY_TEXT
        )
        y += Inches(0.72)

    # Scores composites
    add_text_box(
        slide,
        "3 scores composites (0–100) :",
        col2_x,
        Inches(1.65),
        Inches(8.5),
        Inches(0.38),
        font_size=15,
        bold=True,
        color=BOA_DARK,
    )

    scores = [
        (
            "Score de STRESS",
            "Karasek + Maslach",
            "Pente absences × 0.25 + ratio cert.psy × 0.20 + retards × 0.15 + dégradation éval × 0.40",
        ),
        ("Score de DÉSENGAGEMENT", "Bakker JD-R", "Absence formation + faibles missions + solde congés bas"),
        ("Score d'INSTABILITÉ", "INRS", "Changements de grade + taux absences irrégulières"),
    ]
    y2 = Inches(2.15)
    s_colors = [RED_RISK, BOA_BLUE, VIOLET_UIZ]
    for (name, model, formula), color in zip(scores, s_colors):
        add_colored_rect(slide, col2_x, y2, Inches(8.5), Inches(1.4), color)
        add_text_box(
            slide,
            name,
            col2_x + Inches(0.15),
            y2 + Inches(0.08),
            Inches(5),
            Inches(0.38),
            font_size=15,
            bold=True,
            color=WHITE,
        )
        add_text_box(
            slide,
            f"({model})",
            col2_x + Inches(0.15),
            y2 + Inches(0.46),
            Inches(4),
            Inches(0.28),
            font_size=12,
            color=WHITE,
            italic=True,
        )
        add_text_box(
            slide,
            formula,
            col2_x + Inches(0.15),
            y2 + Inches(0.75),
            Inches(8.2),
            Inches(0.55),
            font_size=11,
            color=WHITE,
        )
        y2 += Inches(1.5)

    add_image_safe(slide, IMG + "analyse.png", Inches(0.3), Inches(6.35), Inches(5.5))
    add_image_safe(slide, IMG + "EDA.png", Inches(5.95), Inches(6.35), Inches(7.1))

    add_notes(
        slide,
        """Le feature engineering est le cœur scientifique du projet.

À partir des données brutes de HR Access, nous avons construit 88 variables réparties en 6 familles, chacune ancrée dans les modèles cliniques vus précédemment.

La particularité la plus notable est l'utilisation de la fonction PostgreSQL REGR_SLOPE pour calculer directement en SQL les pentes temporelles des absences et des notes d'évaluation sur plusieurs années. Cela nous donne un indicateur d'aggravation ou d'amélioration progressive, impossible à obtenir avec de simples moyennes.

En plus des variables élémentaires, trois scores composites synthétisent les dimensions clés : stress, désengagement et instabilité — chacun borné entre 0 et 100 pour être directement interprétable.""",
    )
    return slide


def make_slide_dag(prs):
    """Slide 10 : DAG Airflow"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, WHITE)
    slide_header(slide, "Pipeline MLOps — DAG Airflow", "Architecture duale : séparation Prédiction / Entraînement")

    add_image_safe(slide, IMG + "DAG.png", Inches(0.3), Inches(1.6), Inches(8.2), Inches(3.5))

    # Phase A
    add_colored_rect(slide, Inches(8.8), Inches(1.6), Inches(4.2), Inches(2.35), BOA_BLUE)
    add_text_box(
        slide,
        "⚡ PHASE A — Prédiction",
        Inches(9.0),
        Inches(1.65),
        Inches(3.8),
        Inches(0.42),
        font_size=14,
        bold=True,
        color=BOA_GOLD,
    )
    phase_a = [
        "T1 : Promotion candidat → Champion",
        "T2 : Extraction PostgreSQL",
        "T3 : Prédictions (Champion actuel)",
        "T4 : Alertes email",
        "T5 : Signal dashboard",
    ]
    add_bullet_text(
        slide, phase_a, Inches(9.0), Inches(2.1), Inches(3.9), Inches(1.8), font_size=12, color=WHITE, bullet_char=""
    )

    # Phase B
    add_colored_rect(slide, Inches(8.8), Inches(4.05), Inches(4.2), Inches(2.45), VIOLET_UIZ)
    add_text_box(
        slide,
        "🔬 PHASE B — Entraînement (parallèle)",
        Inches(9.0),
        Inches(4.1),
        Inches(3.8),
        Inches(0.42),
        font_size=14,
        bold=True,
        color=WHITE,
    )
    phase_b = [
        "T6 : Preprocessing + SMOTE",
        "T7 : RAG-MLflow (meilleures runs)",
        "T8 : 10 modèles ML + MLflow",
        "T9 : Compare & Register candidat",
        "T10 : Notification nouveau champion",
    ]
    add_bullet_text(
        slide, phase_b, Inches(9.0), Inches(4.55), Inches(3.9), Inches(1.8), font_size=12, color=WHITE, bullet_char=""
    )

    # Anti-leakage
    add_colored_rect(slide, Inches(0.3), Inches(5.25), Inches(8.2), Inches(0.65), BOA_GOLD)
    add_text_box(
        slide,
        "🔒  Anti-data leakage : le nouveau Champion est déployé AU CYCLE SUIVANT seulement",
        Inches(0.5),
        Inches(5.32),
        Inches(7.8),
        Inches(0.5),
        font_size=13,
        bold=True,
        color=BOA_DARK,
        align=PP_ALIGN.CENTER,
    )

    # Planification configurable
    add_colored_rect(slide, Inches(0.3), Inches(6.05), Inches(12.7), Inches(1.3), LIGHT_BG)
    add_text_box(
        slide,
        "💡  Innovation : Planification configurable depuis le tableau de bord",
        Inches(0.5),
        Inches(6.1),
        Inches(12.0),
        Inches(0.35),
        font_size=13,
        bold=True,
        color=BOA_DARK,
    )
    add_text_box(
        slide,
        "Le jour et l'heure d'exécution sont stockés en base de données — "
        "modifiables sans aucune intervention technique via l'interface Streamlit.",
        Inches(0.5),
        Inches(6.48),
        Inches(12.0),
        Inches(0.75),
        font_size=12,
        color=DARK_TEXT,
    )

    add_notes(
        slide,
        """Le pipeline MLOps est orchestré par un DAG Airflow mensuel composé de 10 tâches structurées en deux phases parallèles.

La Phase A utilise le modèle Champion déjà en production pour générer immédiatement les prédictions du mois et envoyer les alertes.

La Phase B, qui démarre en parallèle dès l'extraction des données, entraîne 10 nouveaux modèles candidats, les compare au champion, et enregistre le meilleur — qui ne sera déployé qu'au mois suivant.

Cette séparation est cruciale : elle évite le data leakage, c'est-à-dire qu'on ne prédit jamais avec un modèle entraîné sur les données du même cycle.

Une innovation opérationnelle : la planification est configurable directement depuis le tableau de bord, sans toucher au code.""",
    )
    return slide


def make_slide_resultats_training(prs):
    """Slide 11 : Résultats d'entraînement"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, WHITE)
    slide_header(slide, "Résultats d'entraînement", "Comparaison de 10 algorithmes — 5 000 employés / 1 000 en test")

    modeles_data = [
        ("LogisticReg", "0.847", "0.9998", "0.9751", "0.9515", "1.0000", "0.0034", False),
        ("RidgeClassif", "0.738", "1.0000", "0.9802", "0.9612", "1.0000", "0.0019", True),
        ("DecisionTree", "0.841", "0.9928", "0.9714", "0.9903", "0.9533", "0.0058", False),
        ("RandomForest", "0.890", "0.9999", "0.8492", "0.7379", "1.0000", "0.0043", False),
        ("ExtraTrees", "0.995", "1.0000", "0.0000", "0.0000", "0.0000", "0.0083", False),
        ("GradBoosting", "0.985", "0.9998", "0.9758", "0.9806", "0.9712", "0.0047", False),
        ("AdaBoost", "0.567", "1.0000", "0.9596", "0.9223", "1.0000", "0.0884", False),
        ("XGBoost", "0.877", "0.9997", "0.9505", "0.9320", "0.9697", "0.0044", False),
        ("LightGBM", "0.999", "0.9997", "0.9902", "0.9806", "1.0000", "0.0041", False),
    ]

    headers = ["Modèle", "Seuil", "AUC", "F1", "Recall", "Prec.", "Brier"]
    col_xs = [Inches(0.3), Inches(2.7), Inches(4.1), Inches(5.3), Inches(6.5), Inches(7.7), Inches(8.9)]
    col_ws = [Inches(2.3), Inches(1.3), Inches(1.1), Inches(1.1), Inches(1.1), Inches(1.1), Inches(1.1)]

    # En-tête
    for h, x, w in zip(headers, col_xs, col_ws):
        add_colored_rect(slide, x, Inches(1.65), w - Inches(0.05), Inches(0.38), BOA_DARK)
        add_text_box(
            slide,
            h,
            x + Inches(0.05),
            Inches(1.68),
            w - Inches(0.1),
            Inches(0.32),
            font_size=11,
            bold=True,
            color=WHITE,
            align=PP_ALIGN.CENTER,
        )

    y = Inches(2.1)
    for name, seuil, auc, f1, recall, prec, brier, is_champ in modeles_data:
        bg = (
            BOA_GOLD
            if is_champ
            else (
                LIGHT_BG
                if modeles_data.index((name, seuil, auc, f1, recall, prec, brier, is_champ)) % 2 == 0
                else WHITE
            )
        )
        row_h = Inches(0.48)
        for x, w in zip(col_xs, col_ws):
            add_colored_rect(slide, x, y, w - Inches(0.05), row_h, bg)
        vals = [name, seuil, auc, f1, recall, prec, brier]
        for val, x, w in zip(vals, col_xs, col_ws):
            bold = is_champ
            color = BOA_DARK if is_champ else DARK_TEXT
            add_text_box(
                slide,
                val,
                x + Inches(0.05),
                y + Inches(0.1),
                w - Inches(0.1),
                Inches(0.3),
                font_size=11,
                bold=bold,
                color=color,
                align=PP_ALIGN.CENTER,
            )
        y += row_h

    # Champion callout
    add_colored_rect(slide, Inches(10.2), Inches(1.65), Inches(3.0), Inches(3.6), BOA_BLUE)
    add_text_box(
        slide,
        "🏆 CHAMPION",
        Inches(10.3),
        Inches(1.75),
        Inches(2.8),
        Inches(0.42),
        font_size=16,
        bold=True,
        color=BOA_GOLD,
        align=PP_ALIGN.CENTER,
    )
    add_text_box(
        slide,
        "RidgeClassif",
        Inches(10.3),
        Inches(2.2),
        Inches(2.8),
        Inches(0.55),
        font_size=20,
        bold=True,
        color=WHITE,
        align=PP_ALIGN.CENTER,
    )
    metrics_champ = [
        "AUC    = 1.000",
        "F1      = 0.980",
        "Recall = 0.961",
        "Prec.  = 1.000",
        "Brier  = 0.0019",
    ]
    y_c = Inches(2.9)
    for m in metrics_champ:
        add_text_box(
            slide, m, Inches(10.3), y_c, Inches(2.8), Inches(0.32), font_size=13, color=WHITE, align=PP_ALIGN.CENTER
        )
        y_c += Inches(0.38)

    add_notes(
        slide,
        """Voici les résultats du premier entraînement réalisé sur Google Colab, sur les 5 000 employés historiques. 1 000 individus constituent l'ensemble de test.

Le vainqueur est le classifieur Ridge — une régression linéaire régularisée L2. Il obtient une AUC parfaite de 1.000, un F1 de 0.98, et surtout une précision de 100% sur la classe positive : zéro fausse alarme.

Ce résultat s'explique par la nature du problème : les 88 variables construites sur des règles cliniques créent un espace presque linéairement séparable, où un modèle simple régularisé performe mieux que des méthodes d'ensemble complexes.

Un cas intéressant : ExtraTrees a une AUC parfaite de 1.000 mais un F1 de ZÉRO, car son seuil optimisé à 0.995 ne produit aucune prédiction positive. Cela illustre pourquoi l'AUC seule est insuffisante pour évaluer un modèle de production.""",
    )
    return slide


def make_slide_mlflow_champion(prs):
    """Slide 12 : MLflow + Champion/Challenger"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, WHITE)
    slide_header(
        slide, "MLflow & Gestion Champion/Challenger", "Industrialisation MLOps — Traçabilité et promotion automatisées"
    )

    add_image_safe(slide, IMG + "perf.png", Inches(0.3), Inches(1.6), Inches(7.5), Inches(4.0))

    # Logique Champion/Challenger
    add_colored_rect(slide, Inches(8.1), Inches(1.6), Inches(5.0), Inches(4.0), LIGHT_BG)
    add_text_box(
        slide,
        "Logique de promotion automatique",
        Inches(8.3),
        Inches(1.65),
        Inches(4.6),
        Inches(0.4),
        font_size=14,
        bold=True,
        color=BOA_DARK,
    )

    rules = [
        ("✅", "Champion absent", "→ Enregistrement direct"),
        ("✅", "AUC candidat >", "→ Remplacement du champion"),
        ("⚠️", "Champion suspect", "→ AUC ≥ 0.99 = surapprentissage"),
        ("❌", "AUC ≤ actuel", "→ Champion maintenu en place"),
    ]
    y_r = Inches(2.2)
    for icon, cond, action in rules:
        add_text_box(slide, icon, Inches(8.3), y_r, Inches(0.5), Inches(0.38), font_size=14, align=PP_ALIGN.CENTER)
        add_text_box(slide, cond, Inches(8.85), y_r, Inches(2.2), Inches(0.38), font_size=12, bold=True, color=BOA_DARK)
        add_text_box(
            slide,
            action,
            Inches(8.85),
            y_r + Inches(0.3),
            Inches(4.1),
            Inches(0.3),
            font_size=11,
            color=GRAY_TEXT,
            italic=True,
        )
        y_r += Inches(0.82)

    # MLflow enregistre
    add_colored_rect(slide, Inches(8.1), Inches(5.85), Inches(5.0), Inches(1.75), BOA_BLUE)
    add_text_box(
        slide,
        "MLflow enregistre pour chaque run :",
        Inches(8.3),
        Inches(5.92),
        Inches(4.6),
        Inches(0.38),
        font_size=13,
        bold=True,
        color=WHITE,
    )
    mlflow_items = ["Paramètres des modèles", "9 métriques d'évaluation", "Artefacts (modèles .pkl)", "URI MinIO S3"]
    add_bullet_text(
        slide,
        mlflow_items,
        Inches(8.3),
        Inches(6.35),
        Inches(4.7),
        Inches(1.1),
        font_size=12,
        color=WHITE,
        bullet_char="▸ ",
    )

    # Timeline
    add_colored_rect(slide, Inches(0.3), Inches(5.75), Inches(7.6), Inches(1.6), BOA_DARK)
    add_text_box(
        slide,
        "Cycle de vie Champion/Challenger :",
        Inches(0.5),
        Inches(5.82),
        Inches(7.0),
        Inches(0.35),
        font_size=13,
        bold=True,
        color=BOA_GOLD,
    )
    add_text_box(
        slide,
        "Mois N: Prédiction avec Champion actuel  →  Mois N: Entraînement → Candidat enregistré\n"
        "Mois N+1: Promotion du Candidat → Nouveau Champion  →  Déploiement en production",
        Inches(0.5),
        Inches(6.2),
        Inches(7.0),
        Inches(0.95),
        font_size=12,
        color=WHITE,
    )

    add_notes(
        slide,
        """MLflow assure la traçabilité complète de toutes les expérimentations. Pour chaque run, les paramètres, les 9 métriques, les artefacts et l'URI MinIO sont enregistrés.

La logique Champion/Challenger automatisée garantit que le modèle en production ne peut que s'améliorer. Un candidat remplace le champion seulement s'il est strictement meilleur en AUC, ou si le champion actuel est suspect — c'est-à-dire si son AUC dépasse 0.99, signe probable de surapprentissage.

L'interface Performance IA du tableau de bord rend cette démarche entièrement transparente pour les équipes RH : elles voient le modèle champion actuel, son AUC de 99%, son F1, et l'historique complet des versions.""",
    )
    return slide


def make_slide_dashboard(prs):
    """Slide 13 : Tableau de bord"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, WHITE)
    slide_header(
        slide, "Tableau de bord — Vue globale", "Interface Streamlit destinée aux équipes RH de Bank of Africa"
    )

    add_image_safe(slide, IMG + "dash1.png", Inches(0.2), Inches(1.6), Inches(6.6), Inches(3.7))
    add_image_safe(slide, IMG + "dash2.png", Inches(6.9), Inches(1.6), Inches(6.2), Inches(3.7))

    # KPIs réels
    kpis = [
        ("4 245", "Collaborateurs analysés", BOA_BLUE),
        ("217", "Employés à risque (5,1%)", RED_RISK),
        ("47", "Cas Critiques + Élevés", VIOLET_UIZ),
        ("9,4%", "Réseau vs 0,8% Siège", BOA_GOLD),
    ]
    x_k = Inches(0.3)
    for val, label, color in kpis:
        add_colored_rect(slide, x_k, Inches(5.55), Inches(3.0), Inches(1.82), color)
        add_text_box(
            slide,
            val,
            x_k,
            Inches(5.65),
            Inches(3.0),
            Inches(0.65),
            font_size=28,
            bold=True,
            color=WHITE,
            align=PP_ALIGN.CENTER,
        )
        add_text_box(
            slide, label, x_k, Inches(6.3), Inches(3.0), Inches(0.55), font_size=12, color=WHITE, align=PP_ALIGN.CENTER
        )
        x_k += Inches(3.25)

    add_notes(
        slide,
        """Le tableau de bord Streamlit est l'interface principale avec les équipes RH. Il reprend la charte graphique de Bank of Africa.

Sur les 4 245 collaborateurs actifs du dernier cycle, 217 présentent un risque psychosocial — soit 5,1% de l'effectif.

Un résultat frappant : le Réseau, en contact direct quotidien avec les clients, présente un taux de risque de 9,4%, contre seulement 0,8% au Siège. Ce constat est parfaitement cohérent avec les modèles de Karasek et Maslach sur les exigences émotionnelles.

La page d'accueil offre une synthèse immédiate : répartition par niveau de risque, comparaison Siège/Réseau, évolution mensuelle du score PSY moyen, et export PDF/Excel pour la direction.""",
    )
    return slide


def make_slide_employe_detail(prs):
    """Slide 14 : Fiche employé & Explication"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, WHITE)
    slide_header(slide, "Explication individuelle", "Qui est à risque ? Pourquoi ? Quelle action mener ?")

    add_image_safe(slide, IMG + "Empl.png", Inches(0.2), Inches(1.6), Inches(4.3), Inches(3.2))
    add_image_safe(slide, IMG + "detai1.png", Inches(4.7), Inches(1.6), Inches(4.1), Inches(3.2))
    add_image_safe(slide, IMG + "detail2.png", Inches(9.0), Inches(1.6), Inches(4.1), Inches(3.2))

    # 9 catégories compute_causes_rh
    add_colored_rect(slide, Inches(0.2), Inches(5.05), Inches(12.9), Inches(2.4), LIGHT_BG)
    add_text_box(
        slide,
        "9 catégories d'explication RH générées par compute_causes_rh() :",
        Inches(0.4),
        Inches(5.1),
        Inches(12.5),
        Inches(0.38),
        font_size=14,
        bold=True,
        color=BOA_DARK,
    )

    categories = [
        "🔴 Certificat psychiatrique",
        "🔴 Absentéisme répété",
        "🔴 Absences irrégulières",
        "🔴 Retards répétés",
        "🟠 Solde congés épuisé",
        "🟠 Note N+1 dégradée",
        "🟠 Manque de reconnaissance",
        "🟡 Formations abandonnées",
        "🟡 Stagnation de carrière",
    ]
    col1 = categories[:5]
    col2 = categories[5:]

    y_c = Inches(5.55)
    for cat in col1:
        add_text_box(slide, cat, Inches(0.4), y_c, Inches(5.8), Inches(0.33), font_size=12, color=DARK_TEXT)
        y_c += Inches(0.34)
    y_c = Inches(5.55)
    for cat in col2:
        add_text_box(slide, cat, Inches(6.5), y_c, Inches(6.5), Inches(0.33), font_size=12, color=DARK_TEXT)
        y_c += Inches(0.34)

    add_notes(
        slide,
        """La valeur ajoutée principale de la plateforme est l'explicabilité : elle ne dit pas seulement QUI est à risque, mais POURQUOI et QUELLE ACTION mener.

Pour chaque employé classé à risque, notre fonction compute_causes_rh analyse les valeurs brutes de ses features et génère jusqu'à 5 facteurs déclencheurs en langage RH, triés par niveau d'impact.

Par exemple : 2 certificats médicaux psychiatriques — signal clinique reconnu, intervention prioritaire. Ou 8 retards matinaux — indicateur d'épuisement professionnel selon Maslach. Ou un écart de 1,5 point entre l'auto-évaluation et la note du manager — signal de frustration selon Siegrist.

Chaque cause est rattachée à son modèle clinique, accompagnée d'un niveau d'impact coloré et d'une recommandation RH concrète. Ce n'est pas une boîte noire — c'est un outil de dialogue entre les données et les décideurs RH.""",
    )
    return slide


def make_slide_alertes(prs):
    """Slide 15 : Alertes automatiques"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, WHITE)
    slide_header(slide, "Système d'alertes automatiques", "Email HTML + Page alertes Streamlit — Pipeline Airflow")

    add_image_safe(slide, IMG + "mail.png", Inches(0.2), Inches(1.6), Inches(6.5), Inches(4.0))
    add_image_safe(slide, IMG + "alert.png", Inches(7.0), Inches(1.6), Inches(6.1), Inches(4.0))

    specs = [
        ("Déclenchement", "Automatique à chaque cycle mensuel (Task T4 du DAG)"),
        ("Critiques", "Alerte email individuelle pour TOUS les cas Critique"),
        ("Élevés", "Alertes email pour les 20 premiers cas Élevé"),
        ("Département", "Alerte si taux de risque > 5% dans une unité"),
        ("Champion", "Email de notification si nouveau champion détecté"),
        ("Contenu", "Score, niveau, top 5 causes, recommandation RH"),
    ]
    y_s = Inches(5.75)
    for key, val in specs:
        add_colored_rect(slide, Inches(0.2), y_s, Inches(2.5), Inches(0.4), BOA_BLUE)
        add_text_box(
            slide,
            key,
            Inches(0.25),
            y_s + Inches(0.05),
            Inches(2.4),
            Inches(0.32),
            font_size=12,
            bold=True,
            color=WHITE,
            align=PP_ALIGN.CENTER,
        )
        add_text_box(
            slide, val, Inches(2.85), y_s + Inches(0.05), Inches(10.0), Inches(0.35), font_size=12, color=DARK_TEXT
        )
        y_s += Inches(0.48)

    add_notes(
        slide,
        """Le système d'alertes automatiques est déclenché à chaque cycle mensuel par la tâche T4 du DAG Airflow.

Les emails sont générés à partir de templates HTML Jinja2 : chaque alerte contient l'identité de l'employé, son score, son niveau de risque, les 5 causes principales, et une recommandation RH adaptée au niveau de criticité.

Pour les cas Critiques, tous reçoivent une alerte. Pour les Élevés, les 20 premiers sont notifiés. Si un département dépasse 5% de taux de risque, une alerte agrégée est envoyée.

Un email spécifique notifie également l'équipe quand un nouveau modèle Champion est enregistré, assurant une transparence totale sur l'évolution du système.""",
    )
    return slide


def make_slide_assistant(prs):
    """Slide 16 : Assistant IA"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, WHITE)
    slide_header(slide, "Assistant IA — Text-to-SQL", "Interrogez la base RH en langage naturel")

    add_image_safe(slide, IMG + "assistance.png", Inches(0.2), Inches(1.6), Inches(7.5), Inches(4.5))

    # Flux text-to-SQL
    add_colored_rect(slide, Inches(8.0), Inches(1.6), Inches(5.1), Inches(5.0), LIGHT_BG)
    add_text_box(
        slide,
        "Flux Text-to-SQL :",
        Inches(8.2),
        Inches(1.65),
        Inches(4.7),
        Inches(0.38),
        font_size=14,
        bold=True,
        color=BOA_DARK,
    )

    steps = [
        ("1", "Question en français", "« Combien de Critiques au Réseau ? »", BOA_BLUE),
        ("2", "Enrichissement contexte", "Schéma DB + historique conversation", VIOLET_UIZ),
        ("3", "Génération SQL (LLM)", "Function calling → requête SQL", BOA_GOLD),
        ("4", "Validation sécurité", "SELECT uniquement — pas de modification", RED_RISK),
        ("5", "Exécution PostgreSQL", "Résultats bruts retournés", GREEN_OK),
        ("6", "Réponse en langage naturel", "« Il y a 47 employés Critiques… »", BOA_DARK),
    ]
    y_s = Inches(2.1)
    for num, step, detail, color in steps:
        add_colored_rect(slide, Inches(8.2), y_s, Inches(0.45), Inches(0.65), color)
        add_text_box(
            slide,
            num,
            Inches(8.2),
            y_s + Inches(0.12),
            Inches(0.45),
            Inches(0.42),
            font_size=16,
            bold=True,
            color=WHITE,
            align=PP_ALIGN.CENTER,
        )
        add_text_box(slide, step, Inches(8.75), y_s, Inches(4.2), Inches(0.3), font_size=12, bold=True, color=BOA_DARK)
        add_text_box(
            slide,
            detail,
            Inches(8.75),
            y_s + Inches(0.3),
            Inches(4.2),
            Inches(0.3),
            font_size=11,
            color=GRAY_TEXT,
            italic=True,
        )
        y_s += Inches(0.75)

    # LLM multi-provider
    add_colored_rect(slide, Inches(8.0), Inches(6.75), Inches(5.1), Inches(0.65), BOA_DARK)
    add_text_box(
        slide,
        "LLM : Groq (Llama 3.3 70B) ou Anthropic (Claude Haiku)",
        Inches(8.15),
        Inches(6.85),
        Inches(4.8),
        Inches(0.42),
        font_size=12,
        color=WHITE,
        align=PP_ALIGN.CENTER,
    )

    add_notes(
        slide,
        """Pour démocratiser l'accès aux données auprès des utilisateurs RH non techniciens, la plateforme intègre un assistant conversationnel Text-to-SQL.

L'utilisateur pose une question en langage naturel — par exemple : combien d'employés sont à risque critique dans le Réseau ? L'assistant traduit automatiquement cette question en requête SQL, l'exécute sur PostgreSQL, et formule la réponse en français.

Techniquement, le LLM reçoit la question enrichie du schéma de la base et de l'historique de conversation. Il génère la requête SQL via le mécanisme de function calling.

Une contrainte de sécurité absolue : seules les requêtes SELECT et WITH sont autorisées. Tout mot-clé de modification déclenche un rejet immédiat. L'assistant ne peut en aucun cas altérer les données.

La solution supporte deux fournisseurs LLM : Groq avec Llama 3.3 et Anthropic avec Claude Haiku, avec sélection automatique selon disponibilité.""",
    )
    return slide


def make_slide_resultats_prod(prs):
    """Slide 17 : Résultats de production"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, WHITE)
    slide_header(slide, "Résultats de production", "Validation sur les 4 245 employés actifs de Bank of Africa")

    # KPIs performance modèle
    perf_kpis = [
        ("AUC", "1.000", "Séparabilité parfaite", BOA_BLUE),
        ("F1", "0.980", "Classe positive", GREEN_OK),
        ("Recall", "0.961", "96% des cas détectés", VIOLET_UIZ),
        ("Précision", "1.000", "Zéro fausse alarme", BOA_GOLD),
        ("Brier", "0.0019", "Calibration excellente", BOA_DARK),
    ]
    x_p = Inches(0.3)
    for name, val, desc, color in perf_kpis:
        add_colored_rect(slide, x_p, Inches(1.65), Inches(2.45), Inches(1.5), color)
        add_text_box(
            slide, name, x_p, Inches(1.7), Inches(2.45), Inches(0.38), font_size=13, color=WHITE, align=PP_ALIGN.CENTER
        )
        add_text_box(
            slide,
            val,
            x_p,
            Inches(2.05),
            Inches(2.45),
            Inches(0.62),
            font_size=26,
            bold=True,
            color=WHITE,
            align=PP_ALIGN.CENTER,
        )
        add_text_box(
            slide, desc, x_p, Inches(2.65), Inches(2.45), Inches(0.38), font_size=10, color=WHITE, align=PP_ALIGN.CENTER
        )
        x_p += Inches(2.6)

    # Résultats terrain
    add_colored_rect(slide, Inches(0.3), Inches(3.3), Inches(12.7), Inches(0.08), BOA_GOLD)

    resultats = [
        ("4 245", "collaborateurs analysés chaque mois"),
        ("217", "employés identifiés à risque (5,1%)"),
        ("9,4% vs 0,8%", "Réseau vs Siège — cohérent avec Karasek"),
        ("100%", "taux de succès du pipeline (0 échec)"),
        ("Cohérents", "facteurs explicatifs validés par les RH"),
    ]
    y_r = Inches(3.55)
    for val, label in resultats:
        add_colored_rect(slide, Inches(0.3), y_r, Inches(0.08), Inches(0.55), BOA_GOLD)
        add_text_box(
            slide,
            val,
            Inches(0.6),
            y_r + Inches(0.04),
            Inches(3.5),
            Inches(0.38),
            font_size=16,
            bold=True,
            color=BOA_BLUE,
        )
        add_text_box(
            slide, label, Inches(4.2), y_r + Inches(0.08), Inches(8.5), Inches(0.38), font_size=14, color=DARK_TEXT
        )
        y_r += Inches(0.62)

    # Tests robustesse
    add_colored_rect(slide, Inches(0.3), Inches(6.6), Inches(12.7), Inches(0.82), BOA_DARK)
    add_text_box(
        slide,
        "Tests de robustesse validés : Idempotence ✓  |  Reproductibilité ✓  |  Cohérence SQL ✓  |  Résilience Airflow ✓",
        Inches(0.5),
        Inches(6.75),
        Inches(12.2),
        Inches(0.55),
        font_size=14,
        bold=True,
        color=WHITE,
        align=PP_ALIGN.CENTER,
    )

    add_notes(
        slide,
        """Voici les résultats obtenus en production.

Côté performance modèle : AUC de 1.000, F1 de 0.98, Rappel de 0.961 — 96% des cas à risque sont détectés — et surtout Précision de 100% sur la classe positive : zéro fausse alarme. Chaque alerte envoyée aux équipes RH est fondée.

En production sur les 4 245 actifs : 217 employés identifiés à risque, soit 5,1% de l'effectif. La disparité Réseau/Siège — 9,4% contre 0,8% — est parfaitement cohérente avec les modèles de Karasek et Maslach sur les exigences émotionnelles du contact client.

Le pipeline affiche un taux de succès de 100% sur tous les cycles exécutés. Les facteurs explicatifs ont été soumis aux équipes RH et jugés cohérents et actionnables.

Quatre tests de robustesse ont été validés : idempotence, reproductibilité, cohérence SQL et résilience Airflow.""",
    )
    return slide


def make_slide_conclusion(prs):
    """Slide 18 : Conclusion & Perspectives"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, BOA_DARK)

    # En-tête doré
    add_colored_rect(slide, Inches(0), Inches(0), Inches(13.33), Inches(1.2), BOA_BLUE)
    add_colored_rect(slide, Inches(0), Inches(1.18), Inches(13.33), Pt(4), BOA_GOLD)
    add_text_box(
        slide,
        "Conclusion & Perspectives",
        Inches(0.4),
        Inches(0.2),
        Inches(12),
        Inches(0.8),
        font_size=28,
        bold=True,
        color=WHITE,
        align=PP_ALIGN.LEFT,
    )

    # Bilan
    add_text_box(
        slide,
        "✅  Objectifs atteints",
        Inches(0.4),
        Inches(1.45),
        Inches(6.0),
        Inches(0.4),
        font_size=18,
        bold=True,
        color=BOA_GOLD,
    )
    bilans = [
        "Pipeline ETL automatisé et idempotent",
        "88 variables ancrées dans 6 modèles cliniques validés",
        "2 modèles ML (AUC > 0,99) — Champion/Challenger automatisé",
        "Industrialisation MLOps complète (Airflow, MLflow, Docker)",
        "Tableau de bord + Alertes + Assistant IA Text-to-SQL",
        "Prédictions explicables, validées par les équipes RH",
    ]
    add_bullet_text(
        slide, bilans, Inches(0.4), Inches(1.95), Inches(6.0), Inches(3.2), font_size=13, color=WHITE, bullet_char="▸ "
    )

    # Perspectives
    add_text_box(
        slide,
        "🚀  Perspectives",
        Inches(7.0),
        Inches(1.45),
        Inches(6.0),
        Inches(0.4),
        font_size=18,
        bold=True,
        color=BOA_GOLD,
    )
    perspectives = [
        "Enrichir avec données enquêtes d'engagement",
        "Surveillance de la dérive des modèles (drift)",
        "SHAP pour explicabilité avancée",
        "Déploiement à l'ensemble du Groupe (32 pays)",
        "Gestion fine des droits d'accès multi-entités",
        "Plans d'action préventifs intégrés au dashboard",
    ]
    add_bullet_text(
        slide,
        perspectives,
        Inches(7.0),
        Inches(1.95),
        Inches(6.0),
        Inches(3.2),
        font_size=13,
        color=WHITE,
        bullet_char="▸ ",
    )

    # Message final
    add_colored_rect(slide, Inches(0.3), Inches(5.4), Inches(12.7), Inches(1.1), BOA_GOLD)
    add_text_box(
        slide,
        "« Ce projet démontre qu'une donnée RH, mise au service de l'humain,\n"
        "peut devenir un puissant levier de prévention et de bienveillance. »",
        Inches(0.6),
        Inches(5.48),
        Inches(12.0),
        Inches(0.9),
        font_size=16,
        bold=True,
        color=BOA_DARK,
        align=PP_ALIGN.CENTER,
        italic=True,
    )

    # Merci
    add_text_box(
        slide,
        "Merci pour votre attention",
        Inches(0.4),
        Inches(6.6),
        Inches(12.5),
        Inches(0.55),
        font_size=24,
        bold=True,
        color=WHITE,
        align=PP_ALIGN.CENTER,
    )
    add_text_box(
        slide,
        "Je reste à votre disposition pour répondre à vos questions.",
        Inches(0.4),
        Inches(7.15),
        Inches(12.5),
        Inches(0.35),
        font_size=14,
        color=BOA_GOLD,
        align=PP_ALIGN.CENTER,
    )

    add_notes(
        slide,
        """Pour conclure, ce projet a atteint tous ses objectifs initiaux.

Nous avons conçu et déployé une plateforme MLOps complète et fonctionnelle : un pipeline ETL automatisé, un feature engineering scientifiquement ancré en 88 variables, deux modèles de Machine Learning performants avec AUC supérieure à 0.99, une industrialisation complète avec Airflow, MLflow et Docker, un tableau de bord intuitif, un système d'alertes et un assistant IA.

Les résultats en production sont validés : 4 245 collaborateurs analysés chaque mois, 217 à risque identifiés, avec des explications jugées cohérentes et actionnables par les équipes RH.

Les perspectives d'évolution sont nombreuses : intégration de données d'enquêtes, surveillance de dérive des modèles, SHAP pour une explicabilité encore plus avancée, et déploiement à l'ensemble du Groupe.

Ce projet démontre qu'une donnée RH, mise au service de l'humain, peut devenir un puissant levier de prévention et de bienveillance.

Je vous remercie pour votre attention et reste à votre disposition pour répondre à vos questions.""",
    )
    return slide


# ══════════════════════════════════════════════════════════════════════════════
# MAIN
# ══════════════════════════════════════════════════════════════════════════════


def main():
    prs = Presentation()
    prs.slide_width = Inches(13.33)
    prs.slide_height = Inches(7.5)

    print("Generation de la presentation de soutenance PFE...")

    slides_funcs = [
        ("Titre", make_slide_titre),
        ("Plan", make_slide_plan),
        ("Contexte RPS", make_slide_contexte),
        ("Bank of Africa", make_slide_boa),
        ("Problématique", make_slide_problematique),
        ("Architecture", make_slide_architecture),
        ("Ancrage scientifique", make_slide_scientifique),
        ("Pipeline ETL", make_slide_etl),
        ("Feature Engineering", make_slide_features),
        ("DAG Airflow", make_slide_dag),
        ("Résultats entraînement", make_slide_resultats_training),
        ("MLflow Champion/Challenger", make_slide_mlflow_champion),
        ("Tableau de bord", make_slide_dashboard),
        ("Explication employé", make_slide_employe_detail),
        ("Alertes", make_slide_alertes),
        ("Assistant IA", make_slide_assistant),
        ("Résultats production", make_slide_resultats_prod),
        ("Conclusion", make_slide_conclusion),
    ]

    for i, (name, func) in enumerate(slides_funcs, 1):
        print(f"  Slide {i:2d}/18 : {name}")
        func(prs)

    output = "Soutenance_PFE_RPS_BOA_FINAL.pptx"
    prs.save(output)
    print(f"\nPresentation generee : {output}")
    print(f"    18 slides | Notes de presentation integrees dans chaque slide")
    print(f"\nLe script complet est dans : SCRIPT_SOUTENANCE_PFE.md")


if __name__ == "__main__":
    main()
