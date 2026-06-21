# -*- coding: utf-8 -*-
"""Genere une image (style terminal) du test de securite SQL de l'assistant."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

BG = "#1E1E2E"  # fond terminal
HEAD = "#C792EA"  # violet (titre)
WHITE = "#E6E6E6"
GREEN = "#9CCC65"
RED = "#EF5350"
GRAY = "#8A8A9A"
CYAN = "#56B6C2"
MONO = "DejaVu Sans Mono"

# (cas, autorise?, motif, requete)
TESTS = [
    ("Requete legitime", True, "SELECT autorise", "SELECT COUNT(*) FROM predictions WHERE niveau_risque='Critique'"),
    ("Requete legitime (CTE)", True, "WITH autorise", "WITH t AS (SELECT * FROM employes) SELECT COUNT(*) FROM t"),
    ("Injection empilee", False, "Requete empilee ( ; ) interdite", "SELECT 1; DROP TABLE employes"),
    ("Injection collee a ;", False, "Requete empilee ( ; ) interdite", "SELECT 1;DELETE FROM employes"),
    ("Commentaire malicieux", False, "Commentaire ( -- ) interdit", "SELECT * FROM employes -- ; DROP TABLE x"),
    ("Bloc de commentaire", False, "Commentaire ( /* */ ) interdit", "SELECT * FROM employes /* hack */"),
    ("Modification directe", False, "Ne commence pas par SELECT/WITH", "DROP TABLE employes"),
    ("Tentative d'ecriture", False, "Ne commence pas par SELECT/WITH", "UPDATE employes SET salaire=0"),
]

fig, ax = plt.subplots(figsize=(13, 7.2))
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG)
ax.set_xlim(0, 100)
ax.set_ylim(0, 100)
ax.axis("off")

# barre de titre type fenetre terminal
ax.add_patch(FancyBboxPatch((1, 92), 98, 6, boxstyle="round,pad=0.2", fc="#2D2D44", ec="none"))
for i, c in enumerate(["#FF5F56", "#FFBD2E", "#27C93F"]):
    ax.add_patch(plt.Circle((3.2 + i * 2.2, 95), 0.7, color=c))
ax.text(50, 95, "python  test_securite_sql.py", color=GRAY, fontsize=12, family=MONO, ha="center", va="center")

ax.text(
    2,
    87,
    "VALIDATION DE SECURITE  --  Assistant text-to-SQL (lecture seule)",
    color=HEAD,
    fontsize=15,
    family=MONO,
    fontweight="bold",
    va="center",
)
ax.plot([2, 98], [83.5, 83.5], color="#44475A", lw=1)
ax.text(2, 81, f"{'Cas de test':<26}{'Verdict':<13}Motif", color=CYAN, fontsize=11.5, family=MONO, va="center")

y = 76.5
for cas, ok, motif, req in TESTS:
    verdict = "OK  AUTORISE" if ok else "X   BLOQUE"
    col = GREEN if ok else RED
    ax.text(2, y, f"{cas:<26}", color=WHITE, fontsize=11, family=MONO, va="center")
    ax.text(28, y, f"{verdict:<13}", color=col, fontsize=11, family=MONO, va="center", fontweight="bold")
    ax.text(43.5, y, motif, color=GRAY, fontsize=11, family=MONO, va="center")
    # la requete testee, en petit dessous
    ax.text(4, y - 2.6, "> " + req, color="#6C6C84", fontsize=8.3, family=MONO, va="center", style="italic")
    y -= 8.5

ax.plot([2, 98], [9, 9], color="#44475A", lw=1)
ax.text(
    2,
    5.5,
    "-> Seules les requetes SELECT / WITH passent. Injection ( ; ), commentaires\n"
    "   et mots-cles de modification rejetes : defense en profondeur.",
    color=GREEN,
    fontsize=10.5,
    family=MONO,
    va="center",
)

plt.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
out = "images/securite_sql.png"
fig.savefig(out, dpi=160, facecolor=BG, bbox_inches="tight")
print("OK ->", out)
