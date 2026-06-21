# -*- coding: utf-8 -*-
"""
Présentation de soutenance PFE — RPS BOA (version enrichie + statistiques + notes).
Sortie : Soutenance_PFE_RPS_BOA_v2.pptx
Chaque slide contient des NOTES (volet présentateur) pour convaincre le jury.
"""
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

BLEU = RGBColor(0, 48, 135)
BLEU_F = RGBColor(0, 25, 78)
VIOLET = RGBColor(112, 48, 160)
OR = RGBColor(201, 168, 76)
BLANC = RGBColor(255, 255, 255)
GRIS = RGBColor(90, 90, 90)
GRIS_C = RGBColor(241, 245, 251)
ROUGE = RGBColor(192, 57, 43)
VERT = RGBColor(27, 122, 61)
NOIR = RGBColor(40, 40, 40)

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


def rect(slide, x, y, w, h, color):
    sh = slide.shapes.add_shape(1, x, y, w, h)
    sh.fill.solid()
    sh.fill.fore_color.rgb = color
    sh.line.fill.background()
    sh.shadow.inherit = False
    return sh


def header(slide, numero, titre):
    rect(slide, 0, 0, W, Inches(1.05), BLEU)
    rect(slide, 0, Inches(1.05), W, Inches(0.06), OR)
    b = slide.shapes.add_textbox(Inches(0.5), Inches(0.18), Inches(11.5), Inches(0.7))
    _txt(b, titre, 25, BLANC, bold=True)
    n = slide.shapes.add_textbox(Inches(12.3), Inches(0.32), Inches(0.8), Inches(0.5))
    _txt(n, str(numero), 16, OR, bold=True, align=PP_ALIGN.RIGHT)
    f = slide.shapes.add_textbox(Inches(0.4), Inches(7.05), Inches(12.5), Inches(0.35))
    _txt(f, "Détection proactive des RPS — Bank of Africa  |  PFE 2025-2026  |  RSSAIM Sanaa", 9, GRIS)


def bullets(slide, items, x=0.7, y=1.45, w=12.0, h=5.2, size=16, gap=9):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    for i, (txt, lvl, color, bold) in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(gap)
        p.level = lvl
        r = p.add_run()
        r.text = ("•  " if lvl == 0 else "–  ") + txt
        r.font.size = Pt(size - lvl * 2)
        r.font.bold = bold
        r.font.color.rgb = color
        r.font.name = "Calibri"
    return box


def stat_box(slide, x, y, w, valeur, label, color, h=1.5):
    rect(slide, Inches(x), Inches(y), Inches(w), Inches(h), color)
    v = slide.shapes.add_textbox(Inches(x), Inches(y + 0.15), Inches(w), Inches(0.75))
    _txt(v, valeur, 26, BLANC, bold=True, align=PP_ALIGN.CENTER)
    lb = slide.shapes.add_textbox(Inches(x + 0.1), Inches(y + 0.88), Inches(w - 0.2), Inches(0.55))
    _txt(lb, label, 11, BLANC, align=PP_ALIGN.CENTER)


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def B(t, lvl=0, color=NOIR, bold=False):
    return (t, lvl, color, bold)


# ════════════════════ SLIDE 1 — GARDE ════════════════════
s = prs.slides.add_slide(BLANK)
rect(s, 0, 0, W, H, BLEU_F)
rect(s, 0, Inches(2.5), W, Inches(0.08), OR)
b = s.shapes.add_textbox(Inches(1), Inches(0.5), Inches(11.3), Inches(0.5))
_txt(b, "UNIVERSITÉ IBN ZOHR — FACULTÉ DES SCIENCES — CENTRE D'EXCELLENCE IT", 13, OR, bold=True, align=PP_ALIGN.CENTER)
b = s.shapes.add_textbox(Inches(1), Inches(1.2), Inches(11.3), Inches(0.6))
_txt(b, "Projet de Fin d'Études — Master Analytique de Données & IA", 15, BLANC, align=PP_ALIGN.CENTER)
b = s.shapes.add_textbox(Inches(0.8), Inches(2.8), Inches(11.7), Inches(1.5))
_txt(
    b,
    "Conception et Déploiement d'une Plateforme MLOps\nde Détection Proactive des Risques Psychosociaux",
    29,
    BLANC,
    bold=True,
    align=PP_ALIGN.CENTER,
)
b = s.shapes.add_textbox(Inches(1), Inches(4.9), Inches(11.3), Inches(0.5))
_txt(b, "Présentée par : RSSAIM SANAA", 18, OR, bold=True, align=PP_ALIGN.CENTER)
b = s.shapes.add_textbox(Inches(1), Inches(5.6), Inches(11.3), Inches(1.0))
_txt(
    b,
    "Encadrant pédagogique : Pr. AITLAHCEN Yassine\nEncadrant professionnel : M. Nabil MIHFAD (Bank of Africa)",
    13,
    BLANC,
    align=PP_ALIGN.CENTER,
)
b = s.shapes.add_textbox(Inches(1), Inches(6.7), Inches(11.3), Inches(0.5))
_txt(b, "Année Universitaire 2025-2026", 12, OR, align=PP_ALIGN.CENTER)
notes(
    s,
    "Bonjour. Je suis Sanaa RSSAIM. Je vais vous présenter mon PFE réalisé à Bank of Africa : "
    "une plateforme MLOps de détection PROACTIVE des risques psychosociaux. "
    "Insister sur le mot PROACTIVE : anticiper au lieu de subir.",
)

# ════════════════════ SLIDE 2 — PLAN ════════════════════
s = prs.slides.add_slide(BLANK)
header(s, 2, "Plan de la présentation")
bullets(
    s,
    [
        B("Le problème : les RPS en chiffres", 0, BLEU, True),
        B("Contexte, organisme d'accueil et problématique", 0, BLEU, True),
        B("Fondement scientifique de la démarche", 0, BLEU, True),
        B("Étude de l'existant et objectifs", 0, BLEU, True),
        B("Architecture et pipeline de données", 0, BLEU, True),
        B("Labellisation, feature engineering et modélisation", 0, BLEU, True),
        B("Résultats, tableau de bord et impact", 0, BLEU, True),
        B("Conclusion et perspectives", 0, BLEU, True),
    ],
    y=1.6,
    size=18,
    gap=14,
)
notes(
    s,
    "Annoncer le fil : on part du PROBLÈME réel (chiffres), on montre l'ancrage SCIENTIFIQUE, "
    "puis la SOLUTION technique, et enfin les RÉSULTATS et l'IMPACT.",
)

# ════════════════════ SLIDE 3 — LE PROBLÈME EN CHIFFRES ════════════════════
s = prs.slides.add_slide(BLANK)
header(s, 3, "Le problème : les RPS en chiffres")
b = s.shapes.add_textbox(Inches(0.7), Inches(1.3), Inches(12), Inches(0.6))
_txt(b, "La santé mentale au travail est un enjeu mondial, humain ET économique :", 16, NOIR, bold=True)
stat_box(s, 0.9, 2.1, 3.7, "12 milliards", "de jours de travail perdus / an (dépression, anxiété)", ROUGE, h=1.7)
stat_box(s, 4.9, 2.1, 3.7, "1 000 Mds $", "de perte de productivité mondiale / an", VIOLET, h=1.7)
stat_box(s, 8.9, 2.1, 3.7, "50–200 %", "du salaire annuel = coût de remplacement d'un employé", BLEU, h=1.7)
bullets(
    s,
    [
        B("Secteur bancaire : pression commerciale, objectifs, contact client → exposition accrue", 0, NOIR, True),
        B("Conséquences : absentéisme, turnover, baisse de productivité, dégradation du climat social", 0),
        B(
            "Sources : Organisation Mondiale de la Santé (OMS) & Organisation Internationale du Travail (OIT), 2022",
            0,
            GRIS,
            False,
        ),
    ],
    y=4.2,
    size=14,
)
notes(
    s,
    "OBJECTIF : prouver que c'est un VRAI problème mondial, pas un sujet théorique. "
    "Chiffres OMS/OIT 2022 : 12 milliards de jours perdus, 1000 milliards $ de perte. "
    "Le coût de remplacement (50-200% du salaire) montre l'intérêt ÉCONOMIQUE de la prévention. "
    "⚠ Vérifier/citer précisément ces chiffres dans le rapport.",
)

# ════════════════════ SLIDE 4 — CONTEXTE & PROBLÉMATIQUE ════════════════════
s = prs.slides.add_slide(BLANK)
header(s, 4, "Contexte et problématique")
bullets(
    s,
    [
        B("Gestion traditionnelle des RPS = RÉACTIVE : on intervient trop tard", 0, ROUGE, True),
        B("enquêtes ponctuelles, signalements tardifs, médecine du travail", 1),
        B(
            "Les signaux faibles précurseurs existent DÉJÀ dans les données RH... mais ne sont pas exploités",
            0,
            NOIR,
            True,
        ),
    ],
    y=1.5,
    h=2.0,
)
rect(s, Inches(0.7), Inches(3.7), Inches(11.9), Inches(1.5), GRIS_C)
b = s.shapes.add_textbox(Inches(1.0), Inches(3.9), Inches(11.3), Inches(1.2))
_txt(
    b,
    "Problématique : Comment exploiter les données comportementales déjà disponibles dans HR Access pour détecter de façon précoce, automatisée et fiable les employés à risque psychosocial, avec des explications actionnables pour les RH ?",
    15,
    VIOLET,
    bold=True,
    italic=True,
)
bullets(
    s,
    [
        B("Réactif → Proactif : c'est tout l'enjeu de ce projet", 0, VERT, True),
    ],
    y=5.5,
    size=17,
)
notes(
    s,
    "Le cœur du problème : la détection est RÉACTIVE (trop tard). "
    "Or les signaux sont déjà dans les données. Lire la problématique encadrée. "
    "Message clé : transformer une approche réactive en démarche PROACTIVE.",
)

# ════════════════════ SLIDE 5 — ORGANISME ════════════════════
s = prs.slides.add_slide(BLANK)
header(s, 5, "Organisme d'accueil : Bank of Africa")
bullets(
    s,
    [
        B("Groupe bancaire panafricain, multi-métiers et multinational", 0, BLEU, True),
        B("Le capital humain : pilier essentiel du développement du Groupe", 0, BLEU, True),
        B("Projet réalisé au sein de la Direction des Ressources Humaines (DRH)", 0, NOIR, True),
        B("Encadrement : équipes SIRH et Assiduité (expertise HR Access & données)", 1),
    ],
    y=1.6,
    h=2.8,
)
stat_box(s, 0.9, 5.0, 3.6, "32 pays", "sur 4 continents", BLEU)
stat_box(s, 4.85, 5.0, 3.6, "+60 ans", "de développement", VIOLET)
stat_box(s, 8.8, 5.0, 3.6, "6,6 M", "de clients", OR)
notes(
    s,
    "BOA : groupe panafricain, capital humain au cœur de sa stratégie. "
    "J'ai travaillé à la DRH, avec les équipes SIRH et Assiduité qui maîtrisent HR Access. "
    "Cela montre l'ancrage MÉTIER réel du projet.",
)

# ════════════════════ SLIDE 6 — FONDEMENT SCIENTIFIQUE ════════════════════
s = prs.slides.add_slide(BLANK)
header(s, 6, "Fondement scientifique de la démarche")
b = s.shapes.add_textbox(Inches(0.7), Inches(1.25), Inches(12), Inches(0.5))
_txt(b, "Aucun indicateur n'est arbitraire : chacun découle d'un modèle clinique validé.", 15, NOIR, bold=True)
bullets(
    s,
    [
        B("Karasek (1990) — Demande-Contrôle → charge de travail, absentéisme", 0, BLEU, True),
        B("Siegrist / ERI (1996) — Effort-Récompense → écart auto-évaluation / N+1", 0, BLEU, True),
        B("Maslach / MBI (1981) — Burnout → retards, désengagement", 0, BLEU, True),
        B("Bakker / JD-R (2007) — Ressources → absence de formation", 0, BLEU, True),
        B("INRS (2013) — Climat organisationnel → sanctions, instabilité managériale", 0, BLEU, True),
        B("OMS (CIM-11) — Détresse clinique → certificats psychiatriques", 0, BLEU, True),
    ],
    y=1.9,
    size=15,
    gap=11,
)
notes(
    s,
    "POINT FORT à mettre en avant : la démarche n'est pas du 'data mining aveugle'. "
    "Chaque variable est ancrée dans un modèle clinique reconnu (Karasek, Siegrist, Maslach, Bakker, INRS, OMS). "
    "C'est ce qui donne la CRÉDIBILITÉ scientifique au projet. Citer les auteurs et années.",
)

# ════════════════════ SLIDE 7 — ÉTUDE DE L'EXISTANT ════════════════════
s = prs.slides.add_slide(BLANK)
header(s, 7, "Étude de l'existant : le maillon manquant")
bullets(
    s,
    [
        B("BOA dispose déjà d'un écosystème data mature (Business Intelligence)", 0, BLEU, True),
        B("Descriptif (que s'est-il passé ?) → maîtrisé (Excel, Tableau)", 1, VERT),
        B("Diagnostique (pourquoi ?) → maîtrisé", 1, VERT),
        B("Le niveau PRÉDICTIF (que va-t-il se passer ?) est ABSENT", 0, ROUGE, True),
        B("Aucune solution d'IA n'anticipe le risque", 1, ROUGE),
        B("Notre apport : ajouter la brique prédictive manquante, sans remplacer l'existant", 0, VIOLET, True),
    ],
    y=1.6,
)
notes(
    s,
    "Montrer que je n'arrive pas en terrain vide : BOA est mature (descriptif + diagnostique). "
    "Le MAILLON MANQUANT est le prédictif. Mon projet ajoute cette brique. "
    "Argument : je complète l'existant, je ne le remplace pas → adoption facilitée.",
)

# ════════════════════ SLIDE 8 — OBJECTIFS ════════════════════
s = prs.slides.add_slide(BLANK)
header(s, 8, "Objectifs du projet")
bullets(
    s,
    [
        B("Automatiser l'ingestion des données RH (HR Access → base centralisée)", 0, NOIR, True),
        B("Construire des indicateurs comportementaux fondés sur la science", 0, NOIR, True),
        B("Développer des modèles de Machine Learning prédisant le risque psychosocial", 0, NOIR, True),
        B("Industrialiser le cycle de vie des modèles (MLOps)", 0, NOIR, True),
        B("Restituer aux RH via un tableau de bord + alertes explicables", 0, NOIR, True),
    ],
    y=1.8,
    size=17,
    gap=14,
)
notes(
    s,
    "5 objectifs = le fil conducteur de la suite. Chaque slide suivante répond à un objectif. "
    "Insister sur 'de bout en bout' : de la donnée brute à l'alerte explicable.",
)

# ════════════════════ SLIDE 9 — ARCHITECTURE ════════════════════
s = prs.slides.add_slide(BLANK)
header(s, 9, "Architecture de la solution (MLOps)")
bullets(
    s,
    [
        B("Architecture microservices conteneurisée (Docker), 100 % locale (on-premise)", 0, BLEU, True),
        B("Apache Airflow : orchestration automatique mensuelle (le « chef d'orchestre »)", 1),
        B("MLflow + MinIO : suivi des modèles et stockage des artefacts", 1),
        B("Streamlit : tableau de bord RH + alertes e-mail", 1),
    ],
    y=1.5,
    h=2.4,
)
etapes = ["HR Access", "ETL", "PostgreSQL", "Modèles IA", "Dashboard"]
cols = [BLEU, VERT, BLEU, VIOLET, BLEU]
x0 = 0.55
for i, (e, c) in enumerate(zip(etapes, cols)):
    rect(s, Inches(x0), Inches(4.6), Inches(2.1), Inches(1.0), c)
    tb = s.shapes.add_textbox(Inches(x0), Inches(4.83), Inches(2.1), Inches(0.5))
    _txt(tb, e, 13, BLANC, bold=True, align=PP_ALIGN.CENTER)
    if i < 4:
        ar = s.shapes.add_textbox(Inches(x0 + 2.1), Inches(4.78), Inches(0.45), Inches(0.5))
        _txt(ar, "→", 22, OR, bold=True, align=PP_ALIGN.CENTER)
    x0 += 2.55
notes(
    s,
    "Architecture professionnelle et reproductible : tout est conteneurisé (Docker), 100% local "
    "(confidentialité des données RH = pas de cloud). Airflow orchestre, MLflow trace, Streamlit restitue. "
    "Suivre le flux du bas : HR Access → ETL → PostgreSQL → IA → Dashboard.",
)

# ════════════════════ SLIDE 10 — PIPELINE DONNÉES ════════════════════
s = prs.slides.add_slide(BLANK)
header(s, 10, "Pipeline de données : de l'Excel à la master table")
bullets(
    s,
    [
        B("Extraction manuelle depuis HR Access (confidentialité) → fichiers Excel", 0, NOIR, True),
        B("Pipeline ETL : nettoyage, conversion, mapping → PostgreSQL (idempotent)", 0, NOIR, True),
        B("Stockage en modèle relationnel normalisé : 11 tables liées par le matricule", 0, NOIR, True),
        B("Construction d'une master table par jointure et agrégation (à la volée)", 0, VIOLET, True),
        B("Historique : 5 000 employés sur 4 ans (2021-2024)", 0, BLEU, True),
    ],
    y=1.7,
    size=16,
)
notes(
    s,
    "Expliquer la chaîne de données : extraction manuelle (confidentialité), ETL, stockage normalisé "
    "(11 tables), puis jointure en une master table pour le ML. "
    "Insister : 5000 employés sur 4 ans = profondeur temporelle réelle.",
)

# ════════════════════ SLIDE 11 — LABELLISATION ════════════════════
s = prs.slides.add_slide(BLANK)
header(s, 11, "Labellisation : le défi de la cible")
bullets(
    s,
    [
        B("Les données disent QUI est parti, mais PAS la cause (psychosociale ou neutre)", 0, ROUGE, True),
        B("Défi : distinguer, parmi les démissions, celles liées à un mal-être", 1),
        B("Solution : labellisation par règles (apprentissage faiblement supervisé)", 0, VERT, True),
        B("Signaux pré-départ : certificats psychiatriques + absences maladie + retards", 1),
        B("Démarche scientifique reconnue : weak supervision (Snorkel, Stanford — VLDB 2017)", 0, VIOLET, True),
    ],
    y=1.7,
    size=16,
)
notes(
    s,
    "C'est un point TECHNIQUE FORT à valoriser. Le vrai défi : pas d'étiquette directe. "
    "J'ai dérivé la cible par des règles fondées sur les signaux cliniques = weak supervision. "
    "Citer Snorkel (Stanford, VLDB 2017) pour montrer que c'est une méthode reconnue, pas du bricolage. "
    "Si on me demande 'comment vous savez que c'est psychosocial ?' → répondre par le faisceau de signaux.",
)

# ════════════════════ SLIDE 12 — FEATURE ENGINEERING ════════════════════
s = prs.slides.add_slide(BLANK)
header(s, 12, "Feature engineering")
bullets(
    s,
    [
        B("≈ 88 variables construites, traduisant les modèles cliniques", 0, BLEU, True),
        B("Tendances temporelles (pentes) : capter la DYNAMIQUE du comportement", 1),
        B("3 scores composites synthétiques (0-100)", 0, VIOLET, True),
        B("Score de stress (Karasek/Maslach) · désengagement (Bakker) · instabilité (INRS)", 1),
        B("Interprétables pour les RH ET exploités par les modèles", 1),
    ],
    y=1.7,
    size=16,
)
notes(
    s,
    "88 variables, chacune reliée à un modèle clinique. "
    "Les pentes temporelles capturent l'évolution (un signal qui empire est plus alarmant qu'un signal stable). "
    "Les 3 scores composites rendent le tout lisible pour les RH. "
    "Si on me demande les pondérations : choix d'indicateurs = scientifique, pondérations = calibration experte, "
    "et le modèle apprend de toute façon les vrais poids.",
)

# ════════════════════ SLIDE 13 — MODÉLISATION ════════════════════
s = prs.slides.add_slide(BLANK)
header(s, 13, "Modélisation et industrialisation")
bullets(
    s,
    [
        B("2 cibles : Attrition globale & Attrition_PSY (risque psychosocial spécifique)", 0, BLEU, True),
        B("Déséquilibre (~3 %) traité par SMOTE — sur l'entraînement uniquement (anti-fuite)", 0, NOIR, True),
        B("7 modèles comparés (Régression, Ridge, Random Forest, XGBoost, LightGBM...)", 0, NOIR, True),
        B("Protocole rigoureux : split 80/20, validation croisée, RandomizedSearchCV", 1),
        B("Stratégie Champion / Challenger : promotion automatique du meilleur modèle", 0, VERT, True),
        B("Garde-fou : détection des modèles sur-appris (AUC ≥ 0,99)", 1, VIOLET),
    ],
    y=1.6,
    size=15,
)
notes(
    s,
    "Montrer la RIGUEUR : 2 cibles complémentaires, SMOTE sans fuite de données, 7 modèles comparés, "
    "validation croisée, recherche d'hyperparamètres. "
    "Champion/Challenger = MLOps : le système s'améliore tout seul et se protège du surapprentissage. "
    "C'est ce qui distingue un PROJET INDUSTRIEL d'un simple notebook.",
)

# ════════════════════ SLIDE 14 — RÉSULTATS ════════════════════
s = prs.slides.add_slide(BLANK)
header(s, 14, "Résultats")
stat_box(s, 0.9, 1.4, 3.6, "0,96", "AUC-ROC (Attrition_PSY)", VERT)
stat_box(s, 4.85, 1.4, 3.6, "0,96", "Rappel (cas détectés)", BLEU)
stat_box(s, 8.8, 1.4, 3.6, "0,91", "AUC (Attrition)", VIOLET)
bullets(
    s,
    [
        B("Excellente capacité discriminante (AUC > 0,90)", 0, NOIR, True),
        B("Rappel élevé : priorité RPS = ne manquer aucun cas de souffrance", 0, NOIR, True),
        B("Déploiement en production sur 4 661 employés actifs", 0, NOIR, True),
        B("Répartition : Critique 1 % · Élevé 4 % · Modéré 10 % · Stable 85 %", 1),
        B("Réseau plus exposé que Siège (conforme à la littérature bancaire)", 1),
    ],
    y=3.3,
    size=15,
)
notes(
    s,
    "Résultats solides : AUC 0,96 pour le risque psychosocial. "
    "Le RAPPEL élevé (0,96) est volontairement privilégié : en RPS, mieux vaut une fausse alerte "
    "que de rater une personne en souffrance. "
    "Le résultat Réseau > Siège valide le modèle (cohérent avec la littérature). "
    "Si on me demande le F1 plus bas : c'est le prix d'un rappel maximal, choix assumé.",
)

# ════════════════════ SLIDE 15 — TABLEAU DE BORD ════════════════════
s = prs.slides.add_slide(BLANK)
header(s, 15, "Restitution : le tableau de bord RH")
bullets(
    s,
    [
        B("Interface pensée pour des utilisateurs RH non techniciens (Streamlit)", 0, BLEU, True),
        B("KPIs, répartition des risques, comparaison Siège/Réseau", 1),
        B("Liste des employés à risque : filtrable, exportable (PDF / Excel)", 1),
        B("Explication des facteurs pour chaque cas (qui ET pourquoi)", 1),
        B("Alertes e-mail automatiques pour les cas critiques", 1),
        B("Assistant conversationnel (text-to-SQL) : questions en langage naturel", 0, VIOLET, True),
    ],
    y=1.7,
    size=16,
)
notes(
    s,
    "La valeur n'est pas que technique : elle se concrétise par un OUTIL UTILISABLE par les RH. "
    "Explicabilité = confiance. L'assistant text-to-SQL démocratise l'accès aux données. "
    "Si possible, faire une mini-démo ici.",
)

# ════════════════════ SLIDE 16 — IMPACT & VALEUR ════════════════════
s = prs.slides.add_slide(BLANK)
header(s, 16, "Impact et valeur ajoutée")
bullets(
    s,
    [
        B("Passage d'une logique réactive à une démarche PRÉVENTIVE et anticipée", 0, VERT, True),
        B("Détection précoce → réduction de l'absentéisme, du turnover et de leurs coûts", 0, NOIR, True),
        B("Aide à la décision RH : cibler les actions vers les populations les plus exposées", 0, NOIR, True),
        B("Conformité : obligation de l'employeur de protéger la santé mentale (cadre juridique)", 0, NOIR, True),
        B("Solution explicable et éthique (pas de boîte noire)", 0, VIOLET, True),
    ],
    y=1.8,
    size=16,
)
notes(
    s,
    "Slide CLÉ pour convaincre : à quoi ça sert concrètement ? "
    "Prévention = réduction des coûts (lien avec les chiffres du slide 3). "
    "Aide à la décision, conformité légale, et IA explicable/éthique. "
    "Message : ce projet résout un VRAI problème, avec un impact humain ET économique.",
)

# ════════════════════ SLIDE 17 — CONCLUSION ════════════════════
s = prs.slides.add_slide(BLANK)
header(s, 17, "Conclusion et perspectives")
bullets(
    s,
    [
        B("Une plateforme MLOps complète et opérationnelle, de la donnée à l'alerte explicable", 0, VERT, True),
        B("Ancrage scientifique (modèles cliniques) + rigueur ML + industrialisation MLOps", 1),
        B("Compétences : techniques, méthodologiques ET humaines (vulgarisation de l'IA)", 1),
        B("Perspectives", 0, BLEU, True),
        B("Surveillance de la dérive des modèles (model drift)", 1),
        B("Explicabilité avancée (SHAP) · accompagnement au changement", 1),
        B("Extension à d'autres dimensions du bien-être au travail", 1),
    ],
    y=1.6,
    size=15,
)
notes(
    s,
    "Synthèse : projet complet, scientifique, rigoureux, industrialisé. "
    "Mettre en avant les compétences HUMAINES (dialoguer avec des non-informaticiens, étude de besoin). "
    "Perspectives = je sais où aller plus loin (drift, SHAP, conduite du changement).",
)

# ════════════════════ SLIDE 18 — MERCI ════════════════════
s = prs.slides.add_slide(BLANK)
rect(s, 0, 0, W, H, BLEU_F)
rect(s, 0, Inches(3.5), W, Inches(0.08), OR)
b = s.shapes.add_textbox(Inches(1), Inches(2.6), Inches(11.3), Inches(1.0))
_txt(b, "Merci de votre attention", 40, BLANC, bold=True, align=PP_ALIGN.CENTER)
b = s.shapes.add_textbox(Inches(1), Inches(3.8), Inches(11.3), Inches(0.8))
_txt(b, "Place à vos questions", 20, OR, align=PP_ALIGN.CENTER)
notes(
    s,
    "Remercier le jury. Rester calme et confiant sur les questions. "
    "Réponses-clés préparées : choix des pondérations, F1 vs rappel, données représentatives (confidentialité), "
    "différence Colab/système, weak supervision.",
)

prs.save("Soutenance_PFE_RPS_BOA_v2.pptx")
print("OK -> Soutenance_PFE_RPS_BOA_v2.pptx |", len(prs.slides._sldIdLst), "slides (avec notes présentateur)")
