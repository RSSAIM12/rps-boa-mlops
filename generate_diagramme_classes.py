# -*- coding: utf-8 -*-
"""Diagramme de classes du modele de donnees RPS BOA (employes au centre)."""
import math

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

# ---- Donnees : 15 tables exactes du schema PostgreSQL ----
HEADER = "#1F4E79"  # bleu BOA
HEADER_EMP = "#0B7A3B"  # vert pour la table centrale
HEADER_TECH = "#7A4B0B"  # marron pour tables techniques
BODY = "#FFFFFF"
BORDER = "#22303C"

employes = (
    "employes",
    HEADER_EMP,
    [
        ("matricule", "PK"),
        ("prenom", ""),
        ("nom_naissance", ""),
        ("poste", ""),
        ("unite_organisat", ""),
        ("qualification", ""),
        ("anciennete_ans", ""),
        ("salaire_brut_mad", ""),
        ("attrition", ""),
        ("attrition_psy", ""),
    ],
)

# (nom_table, [champs], verbe_relation)
children = [
    (
        "absences",
        [("id", "PK"), ("matricule", "FK"), ("date_debut", ""), ("nombre_jours", ""), ("cert_psy", ""), ("annee", "")],
        "s'absente",
    ),
    (
        "evaluations",
        [("id", "PK"), ("matricule", "FK"), ("annee", ""), ("note_n1", ""), ("potentiel", ""), ("ecart_auto_n1", "")],
        "est evalue",
    ),
    (
        "conges",
        [("id", "PK"), ("matricule", "FK"), ("annee", ""), ("droits_restants_n", ""), ("total_solde", "")],
        "pose",
    ),
    (
        "formations",
        [("id", "PK"), ("matricule", "FK"), ("titre", ""), ("categorie", ""), ("statut", ""), ("heures", "")],
        "suit",
    ),
    (
        "missions",
        [("id", "PK"), ("matricule", "FK"), ("date_debut", ""), ("nature_mission", ""), ("montant_total", "")],
        "effectue",
    ),
    (
        "mobilites",
        [("id", "PK"), ("matricule", "FK"), ("date_debut", ""), ("poste_dest", ""), ("unite_dest", "")],
        "connait",
    ),
    ("diplomes", [("id", "PK"), ("matricule", "FK"), ("niveau", ""), ("diplome", ""), ("specialite", "")], "detient"),
    ("pointage", [("id", "PK"), ("matricule", "FK"), ("annee", ""), ("mois", ""), ("nb_heures_sup", "")], "pointe"),
    (
        "historique_responsable",
        [("id", "PK"), ("matricule", "FK"), ("responsable_matricule", ""), ("date_debut", ""), ("date_fin", "")],
        "rattache a",
    ),
    (
        "sanctions",
        [
            ("id", "PK"),
            ("matricule", "FK"),
            ("type_sanction", ""),
            ("date_sanction", ""),
            ("gravite", ""),
            ("annee", ""),
        ],
        "recoit",
    ),
    (
        "predictions",
        [
            ("id", "PK"),
            ("matricule", "FK"),
            ("mois_cycle", ""),
            ("score_psy", ""),
            ("niveau_risque", ""),
            ("model_champion", ""),
        ],
        "fait l'objet de",
    ),
]

standalone = [
    (
        "model_champions",
        [("id", "PK"), ("mois_cycle", ""), ("model_name", ""), ("auc_roc", ""), ("target", ""), ("statut", "")],
    ),
    (
        "alerts_log",
        [
            ("id", "PK"),
            ("mois_cycle", ""),
            ("alert_type", ""),
            ("matricule", ""),
            ("niveau_risque", ""),
            ("status", ""),
        ],
    ),
    ("pipeline_runs", [("id", "PK"), ("mois_cycle", ""), ("phase", ""), ("status", ""), ("n_high_risk", "")]),
]

ROW_H = 0.40
HEAD_H = 0.55
CHAR_W = 0.092
PAD = 0.35


def box_size(name, fields):
    longest = max([len(name)] + [len(f"{c}  {t}") for c, t in fields])
    w = max(2.4, longest * CHAR_W + PAD)
    h = HEAD_H + len(fields) * ROW_H
    return w, h


def draw_table(ax, cx, cy, name, color, fields):
    """cx,cy = centre du rectangle."""
    w, h = box_size(name, fields)
    x = cx - w / 2
    y = cy - h / 2
    # corps
    body = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.02,rounding_size=0.08",
        linewidth=1.3,
        edgecolor=BORDER,
        facecolor=BODY,
        zorder=3,
    )
    ax.add_patch(body)
    # bandeau titre
    head = FancyBboxPatch(
        (x, y + h - HEAD_H),
        w,
        HEAD_H,
        boxstyle="round,pad=0.02,rounding_size=0.08",
        linewidth=0,
        facecolor=color,
        zorder=4,
    )
    ax.add_patch(head)
    ax.text(
        cx, y + h - HEAD_H / 2, name, ha="center", va="center", color="white", fontsize=10, fontweight="bold", zorder=5
    )
    # champs
    for i, (col, tag) in enumerate(fields):
        ty = y + h - HEAD_H - ROW_H / 2 - i * ROW_H
        label = col
        weight = "normal"
        style = "normal"
        if tag == "PK":
            label = f"{col}  •PK"
            weight = "bold"
        elif tag == "FK":
            label = f"{col}  •FK"
            style = "italic"
        ax.text(
            x + 0.18,
            ty,
            label,
            ha="left",
            va="center",
            fontsize=8.5,
            family="monospace",
            fontweight=weight,
            fontstyle=style,
            color="#16222B",
            zorder=5,
        )
    return w, h


fig, ax = plt.subplots(figsize=(20, 15))
ax.set_xlim(-13, 13)
ax.set_ylim(-13.5, 11)
ax.axis("off")

# table centrale
emp_w, emp_h = draw_table(ax, 0, 1.5, *employes)

# enfants en cercle (ellipse) autour de employes
n = len(children)
RX, RY = 8.6, 6.6
centers = {}
start = 90  # commencer en haut
for i, (name, fields, verb) in enumerate(children):
    ang = math.radians(start - i * (360.0 / n))
    cx = RX * math.cos(ang)
    cy = 1.5 + RY * math.sin(ang)
    w, h = draw_table(ax, cx, cy, name, HEADER, fields)
    centers[name] = (cx, cy, w, h, verb)

# associations UML : employes 1 ---- 0..* enfant  (avec cardinalites + verbe)
EMP_CY = 1.5
for name, (cx, cy, w, h, verb) in centers.items():
    dx, dy = cx - 0.0, cy - EMP_CY
    dist = math.hypot(dx, dy)
    ux, uy = dx / dist, dy / dist
    # decalage perpendiculaire pour poser les labels a cote du trait
    px, py = -uy, ux
    arr = FancyArrowPatch(
        (0, EMP_CY),
        (cx, cy),
        arrowstyle="-|>",
        mutation_scale=15,
        color="#5A6B78",
        linewidth=1.2,
        shrinkA=emp_w / 2 + 8,
        shrinkB=max(w, h) / 2 + 8,
        zorder=1,
    )
    ax.add_patch(arr)
    # cardinalite "1" cote employes
    b1x = ux * (emp_w / 2 + 0.55)
    b1y = EMP_CY + uy * (emp_h / 2 + 0.20)
    ax.text(
        b1x + px * 0.28,
        b1y + py * 0.28,
        "1",
        ha="center",
        va="center",
        fontsize=10,
        fontweight="bold",
        color="#0B7A3B",
        zorder=6,
        bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=0.85),
    )
    # cardinalite "0..*" cote enfant
    b2x = cx - ux * (max(w, h) / 2 + 0.55)
    b2y = cy - uy * (h / 2 + 0.25)
    ax.text(
        b2x + px * 0.30,
        b2y + py * 0.30,
        "0..*",
        ha="center",
        va="center",
        fontsize=9.5,
        fontweight="bold",
        color="#1F4E79",
        zorder=6,
        bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=0.85),
    )
    # nom de l'association (verbe) au milieu du trait
    mx, my = (0 + cx) / 2, (EMP_CY + cy) / 2
    rot = math.degrees(math.atan2(dy, dx))
    if rot > 90:
        rot -= 180
    if rot < -90:
        rot += 180
    ax.text(
        mx,
        my,
        verb,
        ha="center",
        va="center",
        rotation=rot,
        rotation_mode="anchor",
        fontsize=8.5,
        fontstyle="italic",
        color="#3A4A56",
        zorder=6,
        bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.9),
    )

# tables techniques (sans FK) en bas
ax.text(
    0,
    -8.4,
    "Tables techniques (sans cle etrangere)",
    ha="center",
    va="center",
    fontsize=11,
    fontstyle="italic",
    color="#7A4B0B",
)
sx = [-7.5, 0, 7.5]
tech = {}
for (name, fields), x in zip(standalone, sx):
    w, h = draw_table(ax, x, -10.8, name, HEADER_TECH, fields)
    tech[name] = (x, -10.8, w, h)


# ---- Associations LOGIQUES (non contraintes par une FK) : trait pointille ----
def dashed_link(p_from, p_to, rad, label, card_from, card_to):
    arr = FancyArrowPatch(
        p_from,
        p_to,
        arrowstyle="-|>",
        mutation_scale=13,
        color="#B0792F",
        linewidth=1.1,
        linestyle=(0, (5, 4)),
        connectionstyle=f"arc3,rad={rad}",
        shrinkA=12,
        shrinkB=12,
        zorder=1,
    )
    ax.add_patch(arr)
    mx, my = (p_from[0] + p_to[0]) / 2, (p_from[1] + p_to[1]) / 2
    # decaler le label vers l'exterieur de la courbe
    dx, dy = p_to[0] - p_from[0], p_to[1] - p_from[1]
    d = math.hypot(dx, dy)
    ox, oy = -dy / d, dx / d
    ax.text(
        mx + ox * rad * d * 0.9,
        my + oy * rad * d * 0.9,
        label,
        ha="center",
        va="center",
        fontsize=8,
        fontstyle="italic",
        color="#8A5A1A",
        zorder=6,
        bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.9),
    )


# alerts_log.matricule -> employes (logique)
ax_, ay_, aw_, ah_ = tech["alerts_log"]
dashed_link((ax_, ay_ + ah_ / 2), (0, EMP_CY - emp_h / 2), 0.25, "logique (matricule)", "0..*", "1")

# predictions.model_champion -> model_champions (logique)
pcx, pcy, pcw, pch, _ = centers["predictions"]
mcx, mcy, mcw, mch = tech["model_champions"]
dashed_link((mcx, mcy + mch / 2), (pcx, pcy - pch / 2), -0.35, "logique (model_champion)", "0..*", "1")

# ---- Legende (zone vide bas-gauche) ----
lx, ly = -12.6, -5.6
ax.add_patch(
    FancyBboxPatch(
        (lx - 0.3, ly - 1.35), 6.7, 1.85, boxstyle="round,pad=0.1", fc="#FBFAF7", ec="#C9C2B5", linewidth=0.8, zorder=2
    )
)
ax.annotate(
    "", xy=(lx + 1.0, ly), xytext=(lx, ly), arrowprops=dict(arrowstyle="-|>", color="#5A6B78", lw=1.4), zorder=3
)
ax.text(lx + 1.2, ly, "Association (cle etrangere FK)", ha="left", va="center", fontsize=8.5, zorder=3)
ax.annotate(
    "",
    xy=(lx + 1.0, ly - 0.75),
    xytext=(lx, ly - 0.75),
    arrowprops=dict(arrowstyle="-|>", color="#B0792F", lw=1.2, linestyle=(0, (5, 4))),
    zorder=3,
)
ax.text(lx + 1.2, ly - 0.75, "Lien logique (non contraint par FK)", ha="left", va="center", fontsize=8.5, zorder=3)

ax.text(
    -12.5,
    10.3,
    "Diagramme de classes — Modele de donnees RPS BOA (15 tables)",
    ha="left",
    va="center",
    fontsize=15,
    fontweight="bold",
    color="#16222B",
)
ax.text(
    -12.5,
    9.6,
    "employes 1 → 0..* (relation via matricule)  |  •PK cle primaire  •FK cle etrangere",
    ha="left",
    va="center",
    fontsize=9.5,
    color="#5A6B78",
)

plt.tight_layout()
out = r"images/diagramme_classes.png"
fig.savefig(out, dpi=210, bbox_inches="tight", facecolor="white")
print("OK ->", out)
