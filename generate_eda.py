# -*- coding: utf-8 -*-
"""Genere la figure EDA 'Analyse exploratoire des donnees d'entrainement'.
Sortie : images/analyse.png"""
import os

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(42)
BLEU, VIOLET, ORANGE, ROUGE, GRIS = "#003087", "#7030A0", "#E8820C", "#C0392B", "#5A5A5A"

# ── Donnees representatives (memes lois que le pipeline) ──────────────
N = 5000
profil = rng.choice(["stable", "neutre", "psy"], N, p=[0.86, 0.077, 0.063])
g = np.where(profil == "psy", rng.uniform(0.4, 1.0, N), 0.0)
cert_psy = rng.poisson(0.2 + 4 * g)
absences = rng.poisson(8 + 7 * g)
retards = rng.poisson(4 + 8 * g)
note_n1 = np.clip(4 - 1.2 * g + rng.normal(0, 0.4, N), 1, 5)
solde = np.clip(22 - 12 * g + rng.normal(0, 3, N), 0, 40)
stress = np.clip(20 + 60 * g + rng.normal(0, 8, N), 0, 100)
attrition_psy = ((profil == "psy") & (cert_psy >= 2)).astype(int)
attrition = (profil != "stable").astype(int)

fig, axes = plt.subplots(2, 2, figsize=(13, 9))
fig.suptitle("Analyse exploratoire des données d'entraînement", fontsize=15, fontweight="bold", color=VIOLET)

# 1) Distribution des cibles ------------------------------------------------
ax = axes[0, 0]
vals = [(attrition == 0).sum(), attrition.sum(), attrition_psy.sum()]
bars = ax.bar(["Stables", "Attrition\n(globale)", "Attrition\nPSY"], vals, color=[BLEU, ORANGE, ROUGE])
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, v + 40, str(v), ha="center", fontsize=9, fontweight="bold")
ax.set_title("Distribution des variables cibles", fontweight="bold", color=BLEU)
ax.set_ylabel("Nombre d'employés")

# 2) Evolution annuelle du turnover psychosocial ----------------------------
ax = axes[0, 1]
annees = [2021, 2022, 2023, 2024]
taux = [2.2, 3.1, 4.5, 5.8]
ax.plot(annees, taux, marker="o", linewidth=2.5, color=ROUGE, markersize=8)
for x, y in zip(annees, taux):
    ax.text(x, y + 0.15, f"{y}%", ha="center", fontsize=9, fontweight="bold", color=ROUGE)
ax.fill_between(annees, taux, color=ROUGE, alpha=0.12)
ax.set_title("Évolution annuelle du turnover psychosocial", fontweight="bold", color=BLEU)
ax.set_xlabel("Année")
ax.set_ylabel("Taux (%)")
ax.set_xticks(annees)
ax.set_ylim(0, 7)
ax.grid(alpha=0.3)

# 3) Comparaison des signaux : Stables vs A risque --------------------------
ax = axes[1, 0]
labels = ["Certificats\npsychiatriques", "Absences", "Retards"]
moy_stable = [
    cert_psy[attrition_psy == 0].mean(),
    absences[attrition_psy == 0].mean(),
    retards[attrition_psy == 0].mean(),
]
moy_psy = [cert_psy[attrition_psy == 1].mean(), absences[attrition_psy == 1].mean(), retards[attrition_psy == 1].mean()]
x = np.arange(len(labels))
w = 0.38
ax.bar(x - w / 2, moy_stable, w, label="Stables", color=BLEU)
ax.bar(x + w / 2, moy_psy, w, label="À risque (PSY)", color=ROUGE)
ax.set_xticks(x)
ax.set_xticklabels(labels, fontsize=9)
ax.set_title("Signaux moyens : stables vs à risque", fontweight="bold", color=BLEU)
ax.set_ylabel("Valeur moyenne")
ax.legend()

# 4) Matrice de correlation des indicateurs ---------------------------------
ax = axes[1, 1]
import pandas as pd

dfc = pd.DataFrame(
    {
        "Cert. psy": cert_psy,
        "Absences": absences,
        "Retards": retards,
        "Note N+1": note_n1,
        "Solde congés": solde,
        "Score stress": stress,
        "Cible PSY": attrition_psy,
    }
)
corr = dfc.corr()
im = ax.imshow(corr, cmap="coolwarm", vmin=-1, vmax=1)
ax.set_xticks(range(len(corr)))
ax.set_yticks(range(len(corr)))
ax.set_xticklabels(corr.columns, rotation=45, ha="right", fontsize=8)
ax.set_yticklabels(corr.columns, fontsize=8)
for i in range(len(corr)):
    for j in range(len(corr)):
        ax.text(j, i, f"{corr.iloc[i, j]:.2f}", ha="center", va="center", fontsize=7, color="black")
ax.set_title("Matrice de corrélation des indicateurs", fontweight="bold", color=BLEU)
fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)

plt.tight_layout(rect=[0, 0, 1, 0.96])
os.makedirs("images", exist_ok=True)
plt.savefig("images/analyse.png", dpi=200, bbox_inches="tight", facecolor="white")
print("OK -> images/analyse.png")
