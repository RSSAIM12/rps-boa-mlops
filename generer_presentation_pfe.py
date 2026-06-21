# -*- coding: utf-8 -*-
"""
Génère une présentation de soutenance PFE complète — Projet RPS BOA.
Sortie : Soutenance_PFE_RPS_BOA.pptx
"""
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

# ── Palette BOA ──────────────────────────────────────────────────────
BLEU = RGBColor(0, 48, 135)  # #003087
BLEU_F = RGBColor(0, 25, 78)  # #00194E
VIOLET = RGBColor(112, 48, 160)  # #7030A0
OR = RGBColor(201, 168, 76)  # #C9A84C
BLANC = RGBColor(255, 255, 255)
GRIS = RGBColor(90, 90, 90)
GRIS_C = RGBColor(241, 245, 251)
ROUGE = RGBColor(192, 57, 43)
VERT = RGBColor(27, 122, 61)

prs = Presentation()
prs.slide_width = Inches(13.33)
prs.slide_height = Inches(7.5)
W, H = prs.slide_width, prs.slide_height
BLANK = prs.slide_layouts[6]


def _txt(box, text, size, color, bold=False, align=PP_ALIGN.LEFT, italic=False):
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    r.font.name = "Calibri"
    return tf


def rect(slide, x, y, w, h, color, line=None):
    sh = slide.shapes.add_shape(1, x, y, w, h)  # rectangle
    sh.fill.solid()
    sh.fill.fore_color.rgb = color
    if line:
        sh.line.color.rgb = line
        sh.line.width = Pt(1)
    else:
        sh.line.fill.background()
    sh.shadow.inherit = False
    return sh


def header(slide, numero, titre):
    """Bandeau de titre + numéro de slide."""
    rect(slide, 0, 0, W, Inches(1.05), BLEU)
    rect(slide, 0, Inches(1.05), W, Inches(0.06), OR)
    b = slide.shapes.add_textbox(Inches(0.5), Inches(0.18), Inches(11.5), Inches(0.7))
    _txt(b, titre, 26, BLANC, bold=True)
    n = slide.shapes.add_textbox(Inches(12.3), Inches(0.32), Inches(0.8), Inches(0.5))
    _txt(n, str(numero), 16, OR, bold=True, align=PP_ALIGN.RIGHT)
    # pied de page
    f = slide.shapes.add_textbox(Inches(0.4), Inches(7.05), Inches(12.5), Inches(0.35))
    _txt(f, "Détection proactive des RPS — Bank of Africa  |  PFE 2025-2026", 9, GRIS)


def bullets(slide, items, x=0.7, y=1.45, w=12.0, h=5.2, size=16, gap=10):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    for i, (txt, lvl, color, bold) in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(gap)
        p.level = lvl
        r = p.add_run()
        puce = "•  " if lvl == 0 else "–  "
        r.text = puce + txt
        r.font.size = Pt(size - lvl * 2)
        r.font.bold = bold
        r.font.color.rgb = color
        r.font.name = "Calibri"
    return box


def stat_box(slide, x, y, w, valeur, label, color):
    rect(slide, Inches(x), Inches(y), Inches(w), Inches(1.5), color)
    v = slide.shapes.add_textbox(Inches(x), Inches(y + 0.18), Inches(w), Inches(0.8))
    _txt(v, valeur, 30, BLANC, bold=True, align=PP_ALIGN.CENTER)
    lb = slide.shapes.add_textbox(Inches(x), Inches(y + 0.95), Inches(w), Inches(0.5))
    _txt(lb, label, 12, BLANC, align=PP_ALIGN.CENTER)


def B(t, lvl=0, color=RGBColor(40, 40, 40), bold=False):
    return (t, lvl, color, bold)


# ════════════════════════════════════════════════════════════════════
# SLIDE 1 — PAGE DE GARDE
# ════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
rect(s, 0, 0, W, H, BLEU_F)
rect(s, 0, Inches(2.6), W, Inches(0.08), OR)
b = s.shapes.add_textbox(Inches(1), Inches(0.5), Inches(11.3), Inches(0.5))
_txt(b, "UNIVERSITÉ IBN ZOHR — FACULTÉ DES SCIENCES — CENTRE D'EXCELLENCE IT", 13, OR, bold=True, align=PP_ALIGN.CENTER)
b = s.shapes.add_textbox(Inches(1), Inches(1.2), Inches(11.3), Inches(0.5))
_txt(b, "Projet de Fin d'Études — Master Analytique de Données & IA", 15, BLANC, align=PP_ALIGN.CENTER)
b = s.shapes.add_textbox(Inches(0.8), Inches(2.9), Inches(11.7), Inches(1.6))
_txt(
    b,
    "Conception et Déploiement d'une Plateforme MLOps\nde Détection Proactive des Risques Psychosociaux",
    30,
    BLANC,
    bold=True,
    align=PP_ALIGN.CENTER,
)
b = s.shapes.add_textbox(Inches(1), Inches(5.0), Inches(11.3), Inches(0.5))
_txt(b, "Présentée par : RSSAIM SANAA", 18, OR, bold=True, align=PP_ALIGN.CENTER)
b = s.shapes.add_textbox(Inches(1), Inches(5.7), Inches(11.3), Inches(1.0))
_txt(
    b,
    "Encadrant pédagogique : Pr. AITLAHCEN Yassine\nEncadrant professionnel : M. Nabil MIHFAD (Bank of Africa)",
    13,
    BLANC,
    align=PP_ALIGN.CENTER,
)
b = s.shapes.add_textbox(Inches(1), Inches(6.7), Inches(11.3), Inches(0.5))
_txt(b, "Année Universitaire 2025-2026", 12, OR, align=PP_ALIGN.CENTER)

# ════════════════════════════════════════════════════════════════════
# SLIDE 2 — PLAN
# ════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
header(s, 2, "Plan de la présentation")
bullets(
    s,
    [
        B("Contexte et problématique", 0, BLEU, True),
        B("Organisme d'accueil : Bank of Africa", 0, BLEU, True),
        B("Cadre théorique et objectifs", 0, BLEU, True),
        B("Étude de l'existant", 0, BLEU, True),
        B("Architecture de la solution", 0, BLEU, True),
        B("Données, labellisation et feature engineering", 0, BLEU, True),
        B("Modélisation et industrialisation MLOps", 0, BLEU, True),
        B("Résultats et tableau de bord", 0, BLEU, True),
        B("Conclusion et perspectives", 0, BLEU, True),
    ],
    y=1.5,
    size=18,
    gap=12,
)

# ════════════════════════════════════════════════════════════════════
# SLIDE 3 — CONTEXTE & PROBLÉMATIQUE
# ════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
header(s, 3, "Contexte et problématique")
bullets(
    s,
    [
        B("La santé mentale au travail : un enjeu majeur de santé publique et de performance", 0, BLEU, True),
        B("Les Risques Psychosociaux (RPS) : stress, épuisement (burnout), mal-être", 1),
        B("Conséquences : absentéisme, turnover, baisse de productivité, coûts élevés", 1),
        B("Secteur bancaire : forte pression commerciale → risques accentués", 0, BLEU, True),
        B("Gestion traditionnelle = RÉACTIVE : on intervient trop tard", 0, ROUGE, True),
        B("enquêtes ponctuelles, signalements tardifs, médecine du travail", 1),
    ],
    y=1.5,
    h=3.0,
)
rect(s, Inches(0.7), Inches(5.4), Inches(11.9), Inches(1.2), GRIS_C)
b = s.shapes.add_textbox(Inches(1.0), Inches(5.55), Inches(11.3), Inches(1.0))
_txt(
    b,
    "Problématique : Comment exploiter les données RH pour détecter de façon précoce, fiable et automatisée les employés à risque psychosocial, avec des explications actionnables pour les RH ?",
    14,
    VIOLET,
    bold=True,
    italic=True,
)

# ════════════════════════════════════════════════════════════════════
# SLIDE 4 — ORGANISME D'ACCUEIL
# ════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
header(s, 4, "Organisme d'accueil : Bank of Africa")
bullets(
    s,
    [
        B("Groupe bancaire multi-métiers, multi-enseignes et multinational", 0, BLEU, True),
        B("Acteur panafricain de référence", 1),
        B("Le capital humain : pilier essentiel du développement du Groupe", 0, BLEU, True),
        B("Valeurs : engagement, ouverture, excellence, bienveillance, appartenance", 1),
        B("Projet réalisé au sein de la Direction des Ressources Humaines (DRH)", 0, BLEU, True),
    ],
    y=1.6,
    h=2.8,
)
stat_box(s, 0.9, 5.1, 3.5, "32 pays", "sur 4 continents", BLEU)
stat_box(s, 4.9, 5.1, 3.5, "+60 ans", "de développement", VIOLET)
stat_box(s, 8.9, 5.1, 3.5, "6,6 M", "de clients", OR)

# ════════════════════════════════════════════════════════════════════
# SLIDE 5 — CADRE THÉORIQUE & OBJECTIFS
# ════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
header(s, 5, "Cadre théorique et objectifs")
bullets(
    s,
    [
        B("Une démarche ancrée dans les modèles cliniques validés", 0, BLEU, True),
        B("Karasek (demande-contrôle) · Siegrist/ERI (effort-récompense)", 1),
        B("Maslach/MBI (burnout) · Bakker/JD-R (ressources) · INRS · OMS", 1),
        B("Objectifs du projet", 0, VERT, True),
        B("Automatiser l'ingestion des données RH (HR Access)", 1),
        B("Construire des indicateurs comportementaux fondés sur la science", 1),
        B("Développer et industrialiser des modèles de Machine Learning", 1),
        B("Livrer un tableau de bord et un système d'alertes aux RH", 1),
    ],
    y=1.5,
)

# ════════════════════════════════════════════════════════════════════
# SLIDE 6 — ÉTUDE DE L'EXISTANT
# ════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
header(s, 6, "Étude de l'existant : le maillon manquant")
bullets(
    s,
    [
        B("BOA dispose déjà d'un écosystème data mature (Business Intelligence)", 0, BLEU, True),
        B("Données riches (HR Access) · outils Excel · tableaux de bord", 1),
        B("Maîtrise du DESCRIPTIF (que s'est-il passé ?)", 1, VERT),
        B("Maîtrise du DIAGNOSTIQUE (pourquoi ?)", 1, VERT),
        B("Le niveau PRÉDICTIF (que va-t-il se passer ?) est ABSENT", 0, ROUGE, True),
        B("Aucune solution d'IA n'anticipe le risque", 1, ROUGE),
        B("Notre apport : ajouter la brique prédictive, sans remplacer l'existant", 0, VIOLET, True),
    ],
    y=1.5,
)

# ════════════════════════════════════════════════════════════════════
# SLIDE 7 — ARCHITECTURE
# ════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
header(s, 7, "Architecture de la solution (MLOps)")
bullets(
    s,
    [
        B("Architecture microservices conteneurisée (Docker), 100 % locale (on-premise)", 0, BLEU, True),
        B("HR Access → extraction → Pipeline ETL → base PostgreSQL", 1),
        B("Apache Airflow : orchestration automatique mensuelle (le « chef d'orchestre »)", 1),
        B("MLflow + MinIO : suivi des modèles et stockage des artefacts", 1),
        B("Streamlit : tableau de bord pour les équipes RH + alertes e-mail", 1),
    ],
    y=1.5,
    h=2.6,
)
# mini flux
etapes = ["HR Access", "ETL", "PostgreSQL", "Modèles IA", "Dashboard"]
cols = [BLEU, VERT, BLEU, VIOLET, BLEU]
x0 = 0.55
for i, (e, c) in enumerate(zip(etapes, cols)):
    rect(s, Inches(x0), Inches(4.6), Inches(2.1), Inches(1.0), c)
    tb = s.shapes.add_textbox(Inches(x0), Inches(4.85), Inches(2.1), Inches(0.5))
    _txt(tb, e, 13, BLANC, bold=True, align=PP_ALIGN.CENTER)
    if i < 4:
        ar = s.shapes.add_textbox(Inches(x0 + 2.1), Inches(4.8), Inches(0.45), Inches(0.5))
        _txt(ar, "→", 22, OR, bold=True, align=PP_ALIGN.CENTER)
    x0 += 2.55

# ════════════════════════════════════════════════════════════════════
# SLIDE 8 — DONNÉES & LABELLISATION
# ════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
header(s, 8, "Données et labellisation")
bullets(
    s,
    [
        B("Historique de 5 000 employés sur 4 ans (2021-2024)", 0, BLEU, True),
        B("11 tables relationnelles → jointure en une « master table »", 1),
        B("Défi : les données disent QUI est parti, mais pas la CAUSE (psy ou non)", 0, ROUGE, True),
        B("Solution : labellisation par règles (apprentissage faiblement supervisé)", 0, VERT, True),
        B("Signaux pré-départ : certificats psychiatriques + absences maladie + retards", 1),
        B("Démarche reconnue (weak supervision / Snorkel — Stanford)", 1, VIOLET),
    ],
    y=1.5,
)

# ════════════════════════════════════════════════════════════════════
# SLIDE 9 — FEATURE ENGINEERING
# ════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
header(s, 9, "Feature engineering")
bullets(
    s,
    [
        B("≈ 88 variables construites, traduisant les modèles cliniques", 0, BLEU, True),
        B("Absentéisme, charge, performance, développement, organisation", 1),
        B("Tendances temporelles (pentes) : capter la DYNAMIQUE du comportement", 1),
        B("3 scores composites synthétiques (0-100)", 0, VIOLET, True),
        B("Score de stress · Score de désengagement · Score d'instabilité", 1),
        B("Interprétables pour les RH ET exploités par les modèles", 1),
    ],
    y=1.5,
)

# ════════════════════════════════════════════════════════════════════
# SLIDE 10 — MODÉLISATION & MLOPS
# ════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
header(s, 10, "Modélisation et industrialisation")
bullets(
    s,
    [
        B("Apprentissage supervisé : 2 cibles (Attrition globale & Attrition_PSY)", 0, BLEU, True),
        B("Déséquilibre des classes (~3 %) traité par SMOTE", 1),
        B("Comparaison de plusieurs modèles (Régression, Random Forest, XGBoost…)", 1),
        B("Stratégie Champion / Challenger (MLOps)", 0, VERT, True),
        B("Le nouveau modèle n'est promu que s'il surpasse le champion", 1),
        B("Détection automatique des modèles suspects (sur-apprentissage)", 1),
        B("Prédiction avec le champion AVANT entraînement (anti data-leakage)", 1, VIOLET),
    ],
    y=1.5,
)

# ════════════════════════════════════════════════════════════════════
# SLIDE 11 — RÉSULTATS
# ════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
header(s, 11, "Résultats")
stat_box(s, 0.9, 1.45, 3.6, "0,96", "AUC-ROC (Attrition_PSY)", VERT)
stat_box(s, 4.85, 1.45, 3.6, "0,96", "Rappel (cas détectés)", BLEU)
stat_box(s, 8.8, 1.45, 3.6, "> 0,90", "AUC (Attrition)", VIOLET)
bullets(
    s,
    [
        B("Excellente capacité discriminante (AUC > 0,90)", 0, BLEU, True),
        B("Rappel élevé : ne manquer aucun cas de souffrance (priorité RPS)", 1),
        B("Déploiement en production sur 4 661 employés actifs", 0, BLEU, True),
        B("Répartition : Critique 1 % · Élevé 4 % · Modéré 10 % · Stable 85 %", 1),
        B("Explication détaillée des facteurs pour chaque employé à risque", 0, VIOLET, True),
    ],
    y=3.3,
)

# ════════════════════════════════════════════════════════════════════
# SLIDE 12 — TABLEAU DE BORD
# ════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
header(s, 12, "Le tableau de bord RH (Streamlit)")
bullets(
    s,
    [
        B("Interface pensée pour des utilisateurs RH non techniciens", 0, BLEU, True),
        B("Tableau de bord : KPIs, répartition des risques, comparaison Siège/Réseau", 1),
        B("Employés à risque : liste filtrable et exportable (PDF / Excel)", 1),
        B("Alertes : cas critiques avec facteurs explicatifs", 1),
        B("Performance IA & suivi du pipeline (planification configurable)", 1),
        B("Assistant conversationnel (text-to-SQL) : interroger les données en langage naturel", 0, VIOLET, True),
    ],
    y=1.5,
)

# ════════════════════════════════════════════════════════════════════
# SLIDE 13 — CONCLUSION & PERSPECTIVES
# ════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
header(s, 13, "Conclusion et perspectives")
bullets(
    s,
    [
        B("Une plateforme MLOps complète, de la donnée à l'alerte explicable", 0, VERT, True),
        B("Transformation d'une approche réactive en démarche préventive", 1),
        B("Compétences : techniques, méthodologiques ET humaines (vulgarisation IA)", 1),
        B("Perspectives", 0, BLEU, True),
        B("Surveillance de la dérive des modèles (model drift)", 1),
        B("Explicabilité avancée (SHAP) · accompagnement au changement", 1),
        B("Extension à d'autres dimensions du bien-être au travail", 1),
    ],
    y=1.5,
)

# ════════════════════════════════════════════════════════════════════
# SLIDE 14 — MERCI
# ════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
rect(s, 0, 0, W, H, BLEU_F)
rect(s, 0, Inches(3.5), W, Inches(0.08), OR)
b = s.shapes.add_textbox(Inches(1), Inches(2.6), Inches(11.3), Inches(1.0))
_txt(b, "Merci de votre attention", 40, BLANC, bold=True, align=PP_ALIGN.CENTER)
b = s.shapes.add_textbox(Inches(1), Inches(3.8), Inches(11.3), Inches(0.8))
_txt(b, "Place à vos questions", 20, OR, align=PP_ALIGN.CENTER)

prs.save("Soutenance_PFE_RPS_BOA.pptx")
print("OK -> Soutenance_PFE_RPS_BOA.pptx |", len(prs.slides._sldIdLst), "slides")
