# -*- coding: utf-8 -*-
"""
Schema d'architecture globale CLAIR et PEDAGOGIQUE (meme pour non-IT)
pour la plateforme MLOps RPS.
Reflete le flux REEL : HR Access (pas d'acces direct) -> extraction MANUELLE
par un responsable -> import (Excel via dashboard) ou chargement -> PostgreSQL
-> entrainement / reentrainement + prediction -> dashboard / alertes.
Sortie : images/global.png
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

BLEU = "#003087"
VIOLET = "#7030A0"
ORANGE = "#E8820C"
VERT = "#1B7A3D"
ROUGE = "#C0392B"
GRISF = "#5A5A5A"

fig, ax = plt.subplots(figsize=(17, 9.5))
ax.set_xlim(0, 17)
ax.set_ylim(0, 9.5)
ax.axis("off")


def box(x, y, w, h, titre, soustitre, explication, couleur, num=None, badge=None):
    b = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.02,rounding_size=0.15",
        linewidth=2,
        edgecolor=couleur,
        facecolor="white",
        zorder=3,
    )
    ax.add_patch(b)
    band = FancyBboxPatch(
        (x, y + h - 0.5), w, 0.5, boxstyle="round,pad=0.02,rounding_size=0.15", linewidth=0, facecolor=couleur, zorder=4
    )
    ax.add_patch(band)
    cx = x + w / 2
    if num is not None:
        ax.add_patch(plt.Circle((x + 0.30, y + h - 0.25), 0.19, color="white", zorder=6))
        ax.text(
            x + 0.30,
            y + h - 0.25,
            str(num),
            ha="center",
            va="center",
            fontsize=10.5,
            fontweight="bold",
            color=couleur,
            zorder=7,
        )
    ax.text(
        cx, y + h - 0.25, titre, ha="center", va="center", fontsize=11.5, fontweight="bold", color="white", zorder=7
    )
    ax.text(
        cx, y + h - 0.72, soustitre, ha="center", va="center", fontsize=8.2, style="italic", color=couleur, zorder=5
    )
    ax.text(cx, y + (h - 0.85) / 2, explication, ha="center", va="center", fontsize=8.3, color=GRISF, zorder=5)
    if badge:
        bx = FancyBboxPatch(
            (x + w - 1.05, y + 0.12),
            0.95,
            0.4,
            boxstyle="round,pad=0.02,rounding_size=0.1",
            linewidth=0,
            facecolor=badge[1],
            zorder=8,
        )
        ax.add_patch(bx)
        ax.text(
            x + w - 0.575,
            y + 0.32,
            badge[0],
            ha="center",
            va="center",
            fontsize=7.5,
            fontweight="bold",
            color="white",
            zorder=9,
        )


def fleche(x1, y1, x2, y2, couleur=GRISF, style="-|>", lw=2.2, ls="-"):
    ax.add_patch(
        FancyArrowPatch(
            (x1, y1), (x2, y2), arrowstyle=style, mutation_scale=16, lw=lw, color=couleur, linestyle=ls, zorder=2
        )
    )


# ===== TITRE =====
ax.text(
    8.5,
    9.15,
    "Architecture globale de la plateforme MLOps RPS",
    ha="center",
    fontsize=15,
    fontweight="bold",
    color=VIOLET,
)

# ===== ORCHESTRATEUR =====
orch = FancyBboxPatch(
    (4.6, 7.9),
    12.1,
    0.85,
    boxstyle="round,pad=0.02,rounding_size=0.15",
    linewidth=2,
    edgecolor=ORANGE,
    facecolor="#FFF4E6",
    zorder=3,
)
ax.add_patch(orch)
ax.text(
    10.65,
    8.47,
    "Apache Airflow  —  le « chef d'orchestre » (automatique, chaque mois)",
    ha="center",
    fontsize=10.5,
    fontweight="bold",
    color=ORANGE,
)
ax.text(
    10.65,
    8.13,
    "Declenche tout seul : extraction, ENTRAINEMENT des modeles, prediction et envoi des alertes",
    ha="center",
    fontsize=8.3,
    color=GRISF,
)

# ===== FLUX PRINCIPAL =====
yb, hb, wb = 4.7, 1.95, 2.45
xs = [0.25, 2.95, 5.65, 8.35, 11.05, 13.95]

box(
    xs[0],
    yb,
    wb,
    hb,
    "HR Access",
    "(Source reelle)",
    "Systeme RH\nofficiel\n(absences, conges,\nevaluations...)",
    BLEU,
    1,
)
box(
    xs[1],
    yb,
    wb,
    hb,
    "Extraction",
    "(Responsable SIRH/RH)",
    "Un responsable\nextrait les\ndonnees a la main\n-> fichier Excel",
    ROUGE,
    2,
    badge=("MANUEL", ROUGE),
)
box(xs[2], yb, wb, hb, "Pipeline ETL", "(Ingestion)", "Nettoie, organise\net charge\nles donnees", VERT, 3)
box(
    xs[3],
    yb,
    wb,
    hb,
    "PostgreSQL",
    "(Base de donnees)",
    "Entrepot central\nqui stocke\ntoutes les\ndonnees RH",
    BLEU,
    4,
)
box(
    xs[4],
    yb,
    wb,
    hb,
    "Modeles d'IA",
    "(Entrainement + Prediction)",
    "Apprend des\ndeparts passes\n(re-entrainement)\net predit le\nrisque actuel",
    VIOLET,
    5,
)
box(
    xs[5], yb, wb, hb, "Tableau de bord", "(Streamlit)", "Affiche les\nresultats de\nfacon claire\net visuelle", BLEU, 6
)

# fleches du flux
fleche(xs[0] + wb, yb + hb / 2, xs[1], yb + hb / 2, couleur=ROUGE, lw=2.4)
ax.text(
    (xs[0] + wb + xs[1]) / 2,
    yb + hb / 2 + 0.33,
    "extraction\nMANUELLE",
    ha="center",
    fontsize=7.3,
    fontweight="bold",
    color=ROUGE,
)
ax.text(
    (xs[0] + wb + xs[1]) / 2,
    yb - 0.15,
    "(pas d'acces\ndirect/auto)",
    ha="center",
    fontsize=6.8,
    style="italic",
    color=ROUGE,
)

fleche(xs[1] + wb, yb + hb / 2, xs[2], yb + hb / 2)
ax.text((xs[1] + wb + xs[2]) / 2, yb + hb / 2 + 0.3, "Excel", ha="center", fontsize=7.5, color=GRISF)
for i in (2, 3, 4):
    fleche(xs[i] + wb, yb + hb / 2, xs[i + 1], yb + hb / 2)

# ===== Import via dashboard (chemin alternatif) =====
ax.text(
    xs[2] + wb / 2,
    yb - 0.55,
    "Variante : le responsable peut aussi importer le fichier Excel\ndirectement depuis le tableau de bord",
    ha="center",
    fontsize=7.6,
    style="italic",
    color=VERT,
)
fleche(xs[5] + wb / 2, yb, xs[2] + wb / 2 + 1.2, yb - 0.45, couleur=VERT, lw=1.2, ls=(0, (3, 3)))

# ===== Airflow pilote (pointilles oranges) : ETL, PostgreSQL, Modeles, Dashboard =====
for i in (2, 3, 4, 5):
    fleche(xs[i] + wb / 2, 7.9, xs[i] + wb / 2, yb + hb, couleur=ORANGE, style="-|>", lw=1.2, ls=(0, (4, 3)))

# ===== MLflow + MinIO (Champion/Challenger) sous Modeles IA =====
sup = FancyBboxPatch(
    (10.7, 2.25),
    3.15,
    1.55,
    boxstyle="round,pad=0.02,rounding_size=0.12",
    linewidth=2,
    edgecolor=VIOLET,
    facecolor="#F5EEFA",
    zorder=3,
)
ax.add_patch(sup)
ax.text(12.27, 3.45, "MLflow  +  MinIO", ha="center", fontsize=10, fontweight="bold", color=VIOLET)
ax.text(
    12.27,
    2.85,
    "« Memoire » des modeles.\nStrategie Champion / Challenger :\na chaque re-entrainement, garde\nle MEILLEUR modele",
    ha="center",
    fontsize=7.6,
    color=GRISF,
)
fleche(xs[4] + wb / 2, yb, 12.27, 3.8, couleur=VIOLET, style="<|-|>", lw=1.6)

# ===== Sorties =====
rh = FancyBboxPatch(
    (14.2, 2.5),
    2.5,
    1.15,
    boxstyle="round,pad=0.02,rounding_size=0.12",
    linewidth=2,
    edgecolor=BLEU,
    facecolor="#E8EEF7",
    zorder=3,
)
ax.add_patch(rh)
ax.text(15.45, 3.2, "Equipes RH", ha="center", fontsize=10, fontweight="bold", color=BLEU)
ax.text(15.45, 2.78, "Consultent et agissent", ha="center", fontsize=7.8, color=GRISF)
fleche(xs[5] + wb / 2 + 0.2, yb, 15.45, 3.65, couleur=BLEU, lw=1.7)

al = FancyBboxPatch(
    (14.2, 1.0),
    2.5,
    1.15,
    boxstyle="round,pad=0.02,rounding_size=0.12",
    linewidth=2,
    edgecolor=ORANGE,
    facecolor="#FFF4E6",
    zorder=3,
)
ax.add_patch(al)
ax.text(15.45, 1.7, "Alertes e-mail", ha="center", fontsize=10, fontweight="bold", color=ORANGE)
ax.text(15.45, 1.28, "Cas critiques signales", ha="center", fontsize=7.8, color=GRISF)
fleche(15.45, 2.5, 15.45, 2.15, couleur=ORANGE, lw=1.7)

# ===== Legende =====
ax.text(0.25, 1.55, "Comment lire ce schema :", fontsize=9.5, fontweight="bold", color=VIOLET)
ax.text(
    0.25,
    1.15,
    "Fleche ROUGE = etape MANUELLE (un responsable extrait les donnees de HR Access, car il n'y a pas d'acces automatique).\n"
    "Fleches grises = circulation des donnees.   Fleches oranges en pointilles = etapes lancees automatiquement par Airflow chaque mois.\n"
    "Le re-entrainement ameliore les modeles a chaque cycle ; les RH recoivent des analyses claires et des alertes, sans manipulation technique.",
    fontsize=8.0,
    color=GRISF,
    va="top",
)

plt.tight_layout()
import os

os.makedirs("images", exist_ok=True)
out = "images/global.png"
plt.savefig(out, dpi=200, bbox_inches="tight", facecolor="white")
print("OK ->", out)
