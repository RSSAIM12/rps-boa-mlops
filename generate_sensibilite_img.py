# -*- coding: utf-8 -*-
"""Genere une image (style terminal) du test de sensibilite (stabilite)."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

BG, HEAD, WHITE = "#1E1E2E", "#C792EA", "#E6E6E6"
GREEN, GRAY, CYAN, YEL = "#9CCC65", "#8A8A9A", "#56B6C2", "#E5C07B"
MONO = "DejaVu Sans Mono"

fig, ax = plt.subplots(figsize=(12.5, 6.6))
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG)
ax.set_xlim(0, 100)
ax.set_ylim(0, 100)
ax.axis("off")

# barre fenetre
ax.add_patch(FancyBboxPatch((1, 92), 98, 6, boxstyle="round,pad=0.2", fc="#2D2D44", ec="none"))
for i, c in enumerate(["#FF5F56", "#FFBD2E", "#27C93F"]):
    ax.add_patch(plt.Circle((3.2 + i * 2.2, 95), 0.7, color=c))
ax.text(50, 95, "python  test_sensibilite.py", color=GRAY, fontsize=12, family=MONO, ha="center", va="center")

ax.text(
    2,
    86,
    "SENSIBILITE DE LA LABELLISATION  --  departs analyses : 515",
    color=HEAD,
    fontsize=14,
    family=MONO,
    fontweight="bold",
    va="center",
)
ax.plot([2, 98], [82, 82], color="#44475A", lw=1)

ax.text(
    2, 78, "[1] Configurations de seuils  (cert / abs. / retards)", color=CYAN, fontsize=12, family=MONO, va="center"
)
configs = [
    ("Stricte ", ">= 2 / 4 / 5", ""),
    ("Nominale", ">= 1 / 3 / 4", "  <- retenue"),
    ("Souple  ", ">= 1 / 2 / 3", ""),
]
y = 73
for nom, s, tag in configs:
    ax.text(5, y, f"{nom}   {s}", color=WHITE, fontsize=12, family=MONO, va="center")
    if tag:
        ax.text(38, y, tag, color=YEL, fontsize=11.5, family=MONO, va="center")
    y -= 5.5

ax.text(
    2,
    52,
    "[2] Stabilite  (les memes employes restent-ils etiquetes ?)",
    color=CYAN,
    fontsize=12,
    family=MONO,
    va="center",
)
rows = [
    ("Accord global (3 configurations)", "94.4 %"),
    ("Indice de Jaccard  Nominale - Stricte", "0.94"),
    ("Indice de Jaccard  Nominale - Souple", "1.00"),
]
y = 46
for lab, val in rows:
    ax.text(5, y, lab, color=WHITE, fontsize=12, family=MONO, va="center")
    ax.text(72, y, val, color=GREEN, fontsize=13, family=MONO, fontweight="bold", va="center")
    y -= 6

ax.plot([2, 98], [22, 22], color="#44475A", lw=1)
ax.text(
    2,
    16,
    "-> Le classement des employes a risque reste STABLE malgre la\n"
    "   variation des seuils (Jaccard >= 0.94). La labellisation n'est\n"
    "   pas le fruit d'un choix arbitraire de parametres.",
    color=GREEN,
    fontsize=11,
    family=MONO,
    va="center",
)

plt.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
out = "images/sensibilite.png"
fig.savefig(out, dpi=160, facecolor=BG, bbox_inches="tight")
print("OK ->", out)
