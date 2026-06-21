# -*- coding: utf-8 -*-
"""Diagramme de cas d'utilisation REEL du systeme RPS BOA.
Base sur les roles definis dans dashboard/app.py.
Sortie : images/usecase.png"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyArrowPatch, Rectangle

BLEU, VIOLET, OR, ROUGE, VERT, GRIS = "#003087", "#7030A0", "#C9A84C", "#C0392B", "#1B7A3D", "#777777"

fig, ax = plt.subplots(figsize=(15, 9))
ax.set_xlim(0, 16)
ax.set_ylim(0, 10)
ax.axis("off")
fig.suptitle("Diagramme de cas d'utilisation — Système RPS BOA", fontsize=16, fontweight="bold", color=VIOLET, y=0.97)


def acteur(x, y, nom, color=BLEU):
    """Dessine un acteur (bonhomme baton) + nom."""
    ax.add_patch(plt.Circle((x, y + 0.42), 0.16, fill=False, lw=2, color=color))
    ax.plot([x, x], [y + 0.26, y - 0.22], color=color, lw=2)  # corps
    ax.plot([x - 0.22, x + 0.22], [y + 0.12, y + 0.12], color=color, lw=2)  # bras
    ax.plot([x, x - 0.18], [y - 0.22, y - 0.5], color=color, lw=2)  # jambe G
    ax.plot([x, x + 0.18], [y - 0.22, y - 0.5], color=color, lw=2)  # jambe D
    ax.text(x, y - 0.75, nom, ha="center", va="top", fontsize=10, fontweight="bold", color=color)


def uc(x, y, texte, color=BLEU, w=2.7, h=0.72):
    ax.add_patch(Ellipse((x, y), w, h, fill=True, facecolor="white", edgecolor=color, lw=1.6))
    ax.text(x, y, texte, ha="center", va="center", fontsize=8.5, color="#222")
    return (x, y)


def lien(p, x_act, y_act, color=GRIS):
    ax.plot([x_act, p[0]], [y_act, p[1]], color=color, lw=0.8, alpha=0.6, zorder=0)


def gen_arrow(x, y1, y2):
    """Fleche de generalisation (heritage) entre acteurs, triangle vers le parent."""
    ax.add_patch(
        FancyArrowPatch(
            (x, y1), (x, y2), arrowstyle="-|>", mutation_scale=22, color=VIOLET, lw=1.6, shrinkA=18, shrinkB=18
        )
    )


# ── Frontiere du systeme ─────────────────────────────────────────────
ax.add_patch(Rectangle((4.2, 0.5), 7.6, 8.7, fill=False, edgecolor=BLEU, lw=2))
ax.text(8.0, 8.95, "Système RPS — BOA", ha="center", fontsize=11, fontweight="bold", color=BLEU)

# ── Cas d'utilisation (colonnes) ─────────────────────────────────────
# Colonne gauche
u_auth = uc(8.0, 8.2, "S'authentifier", VERT)
u_dash = uc(6.1, 7.3, "Consulter le\ntableau de bord", BLEU)
u_risk = uc(6.1, 6.3, "Consulter les\nemployés à risque", BLEU)
u_alert = uc(6.1, 5.3, "Consulter\nles alertes", VIOLET)
u_perf = uc(6.1, 4.3, "Suivre la\nperformance IA", VIOLET)
u_pipe = uc(6.1, 3.3, "Suivre le\npipeline", VIOLET)
# Colonne droite
u_assist = uc(9.9, 7.3, "Assistant IA\n(text-to-SQL)", VIOLET)
u_import = uc(9.9, 6.3, "Importer les\ndonnées HR", ROUGE)
u_config = uc(9.9, 5.3, "Configurer &\ngérer utilisateurs", ROUGE)
# Cas systeme (bas)
u_cycle = uc(6.1, 1.5, "Exécuter le\npipeline mensuel", VERT)
u_mail = uc(9.9, 1.5, "Envoyer les\nalertes e-mail", VERT)

# ── Acteurs ──────────────────────────────────────────────────────────
acteur(1.6, 2.3, "Chargé RH", BLEU)
acteur(1.6, 5.0, "DRH", VIOLET)
acteur(1.6, 7.6, "Administrateur", ROUGE)
acteur(14.2, 1.6, "Système /\nApache Airflow", VERT)

# Generalisation (heritage) : Admin -> DRH -> Chargé RH
gen_arrow(1.6, 6.85, 5.75)  # Admin  --|> DRH
gen_arrow(1.6, 4.25, 3.05)  # DRH    --|> Chargé RH
ax.text(2.05, 5.6, "hérite", fontsize=7.5, color=VIOLET, rotation=90, style="italic")
ax.text(2.05, 3.0, "hérite", fontsize=7.5, color=VIOLET, rotation=90, style="italic")

# ── Liens acteur -> cas d'utilisation ────────────────────────────────
# Chargé RH (base)
for p in (u_dash, u_risk):
    lien(p, 1.95, 2.3, BLEU)
# DRH (ses cas propres)
for p in (u_alert, u_perf, u_pipe, u_assist):
    lien(p, 1.95, 5.0, VIOLET)
# Administrateur (ses cas propres)
for p in (u_import, u_config):
    lien(p, 1.95, 7.6, ROUGE)
# Système / Airflow
for p in (u_cycle, u_mail):
    lien(p, 13.8, 1.6, VERT)

# ── Note <<include>> S'authentifier ──────────────────────────────────
ax.text(
    8.0,
    7.75,
    "« include » : tout accès requiert l'authentification",
    ha="center",
    fontsize=7.5,
    color=GRIS,
    style="italic",
)

# ── Legende ──────────────────────────────────────────────────────────
ax.text(
    0.2,
    0.2,
    "Héritage : Chargé RH ⊂ DRH ⊂ Administrateur   |   " "Acteur secondaire : Système (Airflow, automatique)",
    fontsize=8.5,
    color="#444",
)

plt.tight_layout(rect=[0, 0, 1, 0.95])
os.makedirs("images", exist_ok=True)
plt.savefig("images/usecase.png", dpi=200, bbox_inches="tight", facecolor="white")
print("OK -> images/usecase.png")
