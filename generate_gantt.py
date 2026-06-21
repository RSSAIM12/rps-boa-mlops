# -*- coding: utf-8 -*-
"""Diagramme de Gantt style Jira / MS-Project :
panneau de gauche (taches groupees par phase) + timeline a droite.
Sortie : images/gantt.png"""
import matplotlib

matplotlib.use("Agg")
from datetime import datetime

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import FancyBboxPatch, Patch


def d(s):
    return datetime.strptime(s, "%Y-%m-%d")


# ----- Charte de couleurs unifiee (BOA / UIZ) -----
PHASE_C = "#7030A0"  # violet UIZ  (barres de phase)
TASK_C = "#2E74B5"  # bleu BOA    (taches)
MIL_C = "#C0392B"  # rouge       (jalons)
BANDE = "#F3EEF9"  # bande de phase (fond)

# (Phase, [(tache, debut, fin), ...])
PHASES = [
    (
        "1.  Cadrage & expression des besoins",
        [
            ("Expression des besoins", "2026-02-02", "2026-02-06"),
            ("Réunion de cadrage & validation", "2026-02-09", "2026-02-09"),
        ],
    ),
    (
        "2.  Étude & qualité des données",
        [
            ("Compréhension & exploration", "2026-02-10", "2026-02-19"),
            ("Validation de la qualité", "2026-02-20", "2026-02-20"),
        ],
    ),
    (
        "3.  Conception",
        [
            ("Architecture & modélisation", "2026-02-23", "2026-03-03"),
            ("Validation de la conception", "2026-03-04", "2026-03-04"),
        ],
    ),
    (
        "4.  Préparation des données",
        [
            ("ETL & Feature engineering", "2026-03-05", "2026-03-25"),
        ],
    ),
    (
        "5.  Modélisation IA",
        [
            ("Modélisation & entraînement", "2026-03-26", "2026-04-10"),
            ("Évaluation & sélection du modèle", "2026-04-13", "2026-04-16"),
            ("Réunion de présentation des modèles", "2026-04-17", "2026-04-17"),
        ],
    ),
    (
        "6.  Industrialisation & développement",
        [
            ("Industrialisation MLOps (Airflow, MLflow)", "2026-04-20", "2026-05-05"),
            ("Dashboard & alertes", "2026-04-20", "2026-05-01"),
        ],
    ),
    (
        "7.  Tests, déploiement & bilan",
        [
            ("Recette (tests & validation)", "2026-05-06", "2026-05-12"),
            ("Validation de recette", "2026-05-13", "2026-05-13"),
            ("Déploiement de la plateforme", "2026-05-14", "2026-05-18"),
            ("Bilan de projet", "2026-05-19", "2026-05-20"),
        ],
    ),
    (
        "8.  Rédaction & dépôt (en parallèle)",
        [
            ("Rédaction & finalisation du rapport", "2026-05-06", "2026-06-29"),
            ("Dépôt du rapport (jalon)", "2026-06-30", "2026-06-30"),
        ],
    ),
]

# Construire les lignes (haut -> bas)
rows = []
for nom, taches in PHASES:
    deb = min(d(t[1]) for t in taches)
    fin = max(d(t[2]) for t in taches)
    rows.append(("phase", nom, deb, fin))
    for tname, ts, te in taches:
        rows.append(("task", tname, d(ts), d(te)))
n = len(rows)

# ----- Figure : 2 panneaux (labels | timeline) -----
fig = plt.figure(figsize=(14, 0.46 * n + 1.6))
gs = fig.add_gridspec(1, 2, width_ratios=[1.15, 3], wspace=0.0)
axL = fig.add_subplot(gs[0])  # panneau des taches
axR = fig.add_subplot(gs[1], sharey=axL)  # timeline


def yof(i):
    return n - i


# Bandes de phase (fond) + zebra
for i, (typ, label, deb, fin) in enumerate(rows):
    y = yof(i)
    if typ == "phase":
        for a in (axL, axR):
            a.axhspan(y - 0.5, y + 0.5, color=BANDE, zorder=0)

# ----- Panneau gauche : noms -----
axL.set_xlim(0, 1)
for i, (typ, label, deb, fin) in enumerate(rows):
    y = yof(i)
    if typ == "phase":
        axL.text(0.03, y, label, ha="left", va="center", fontsize=11, fontweight="bold", color=PHASE_C)
    else:
        axL.text(0.10, y, label, ha="left", va="center", fontsize=9.3, color="#333")
axL.set_xticks([])
axL.set_yticks([])
for s in ["top", "right", "bottom", "left"]:
    axL.spines[s].set_visible(False)
axL.text(0.03, n + 1.1, "TÂCHES", fontsize=10, fontweight="bold", color="#777")

# ----- Panneau droit : barres -----
for i, (typ, label, deb, fin) in enumerate(rows):
    y = yof(i)
    x0 = mdates.date2num(deb)
    w = mdates.date2num(fin) - x0 + 1
    if typ == "phase":
        axR.add_patch(
            FancyBboxPatch(
                (x0, y - 0.26),
                w,
                0.52,
                boxstyle="round,pad=0,rounding_size=1.2",
                fc=PHASE_C,
                ec="none",
                alpha=0.95,
                zorder=3,
            )
        )
    elif deb == fin:  # jalon
        axR.plot(x0 + 0.5, y, marker="D", markersize=11, color=MIL_C, zorder=4)
    else:
        axR.add_patch(
            FancyBboxPatch(
                (x0, y - 0.20),
                w,
                0.40,
                boxstyle="round,pad=0,rounding_size=1.0",
                fc=TASK_C,
                ec="white",
                lw=0.6,
                alpha=0.9,
                zorder=3,
            )
        )
        jours = (fin - deb).days + 1
        axR.text(x0 + w + 1.5, y, f"{jours} j", ha="left", va="center", fontsize=8.3, color="#666")

axR.set_xlim(mdates.date2num(d("2026-02-01")), mdates.date2num(d("2026-07-04")))
axR.set_ylim(0.3, n + 1.4)
axR.xaxis.set_major_locator(mdates.MonthLocator())
axR.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
axR.xaxis.set_minor_locator(mdates.WeekdayLocator(byweekday=0))
axR.grid(axis="x", which="major", color="#B9B9C6", lw=0.9, zorder=1)
axR.grid(axis="x", which="minor", color="#ECECF2", lw=0.5, zorder=1)
axR.tick_params(axis="x", labelsize=9.5)
axR.set_yticks([])
for s in ["top", "right", "left"]:
    axR.spines[s].set_visible(False)

# Legende
leg = [
    Patch(fc=PHASE_C, ec="none"),
    Patch(fc=TASK_C, ec="none"),
    Line2D([0], [0], marker="D", color="w", markerfacecolor=MIL_C, markersize=10),
]
axR.legend(leg, ["Phase", "Tâche", "Jalon (1 jour)"], loc="lower right", fontsize=9, frameon=True, framealpha=0.95)

fig.suptitle(
    "Diagramme de Gantt — Plateforme MLOps de détection des RPS  " "(107 jours : 02/02 → 30/06/2026)",
    fontsize=13,
    fontweight="bold",
    color="#4A1E6E",
    y=0.98,
)

plt.subplots_adjust(left=0.005, right=0.985, top=0.93, bottom=0.05)
out = "images/gantt.png"
fig.savefig(out, dpi=160, bbox_inches="tight", facecolor="white")
print("OK ->", out, "|", n, "lignes")
