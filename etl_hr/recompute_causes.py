"""
Recalcule cause_risque pour les employés Critique/Élevé/Modéré à partir
des données réelles en DB (sans relancer tout le pipeline ML).

Utilisé après recalibration percentile pour rafraîchir les causes affichées
dans les pages Alertes / Employés à Risque du dashboard.
"""

import json
import sys

sys.path.insert(0, "/app")

import pandas as pd
from sqlalchemy import text

from etl_hr import db


def build_causes_for_matricule(mat: str, conn) -> list:
    """Calcule les causes RPS d'un employé à partir des données brutes."""
    causes = []

    # 1. Certificats psychiatriques (via cert_psy=1 dans absences)
    nb_cert_psy = (
        conn.execute(
            text("SELECT COUNT(*) FROM absences WHERE matricule=:m AND cert_psy=1"),
            {"m": mat},
        ).scalar()
        or 0
    )
    if nb_cert_psy >= 1:
        causes.append(
            {
                "categorie": "Souffrance psychologique",
                "label": f"{nb_cert_psy} certificat(s) médical(aux) psychiatrique(s) détecté(s)",
                "detail": "Signal clinique reconnu de détresse psychologique — intervention RH prioritaire",
                "impact": "Critique",
                "icone": "🔴",
                "prio": 10,
            }
        )

    # 2. Absences totales
    abs_data = conn.execute(
        text(
            """
        SELECT COUNT(*) AS nb, COALESCE(SUM(nombre_jours),0) AS jours,
               COUNT(*) FILTER (WHERE motif_code='IRR') AS irr
        FROM absences WHERE matricule=:m
    """
        ),
        {"m": mat},
    ).fetchone()
    nb_abs, jours_abs, nb_irr = abs_data
    if nb_abs >= 7:
        causes.append(
            {
                "categorie": "Absentéisme élevé",
                "label": f"{nb_abs} absences enregistrées ({jours_abs} jours cumulés)",
                "detail": "Fréquence d'absences supérieure à la moyenne — indicateur d'épuisement",
                "impact": "Élevé",
                "icone": "🔴",
                "prio": 8,
            }
        )
    elif nb_abs >= 4:
        causes.append(
            {
                "categorie": "Absentéisme",
                "label": f"{nb_abs} absences ({jours_abs} jours cumulés)",
                "detail": "Fréquence d'absences au-dessus de la moyenne population",
                "impact": "Modéré",
                "icone": "🟠",
                "prio": 6,
            }
        )

    if nb_irr >= 2:
        causes.append(
            {
                "categorie": "Absences injustifiées",
                "label": f"{nb_irr} absences injustifiées",
                "detail": "Taux d'absentéisme irrégulier — signal de désengagement",
                "impact": "Élevé",
                "icone": "🔴",
                "prio": 7,
            }
        )

    # 3. Heures supplémentaires (moyenne mensuelle)
    avg_hsup = (
        conn.execute(
            text("SELECT COALESCE(AVG(nb_heures_sup),0) FROM pointage WHERE matricule=:m"), {"m": mat}
        ).scalar()
        or 0
    )
    if avg_hsup >= 40:
        causes.append(
            {
                "categorie": "Surcharge horaire chronique",
                "label": f"Moyenne {avg_hsup:.0f}h supp/mois sur la période",
                "detail": "Heures supplémentaires régulièrement >40h — risque burnout (Karasek)",
                "impact": "Critique",
                "icone": "🔴",
                "prio": 9,
            }
        )
    elif avg_hsup >= 25:
        causes.append(
            {
                "categorie": "Charge horaire élevée",
                "label": f"Moyenne {avg_hsup:.0f}h supp/mois",
                "detail": "Heures supplémentaires soutenues — surveillance recommandée",
                "impact": "Modéré",
                "icone": "🟠",
                "prio": 6,
            }
        )

    # 4. Évaluations (dernière note N+1)
    eval_data = conn.execute(
        text(
            """
        SELECT note_n1, auto_evaluation, ecart_auto_n1
        FROM evaluations WHERE matricule=:m ORDER BY annee DESC LIMIT 1
    """
        ),
        {"m": mat},
    ).fetchone()
    if eval_data:
        note_n1, auto_eval, ecart = eval_data
        if note_n1 is not None and note_n1 < 2.5:
            causes.append(
                {
                    "categorie": "Performance insuffisante",
                    "label": f"Note d'évaluation N+1 : {note_n1:.1f}/5 (sous seuil d'alerte)",
                    "detail": "Dégradation significative des indicateurs de performance",
                    "impact": "Élevé",
                    "icone": "🔴",
                    "prio": 7,
                }
            )
        elif note_n1 is not None and note_n1 < 3.0:
            causes.append(
                {
                    "categorie": "Performance",
                    "label": f"Note d'évaluation : {note_n1:.1f}/5",
                    "detail": "Résultats en dessous des attentes",
                    "impact": "Modéré",
                    "icone": "🟠",
                    "prio": 5,
                }
            )
        if ecart is not None and ecart > 1.0:
            causes.append(
                {
                    "categorie": "Manque de reconnaissance ressenti",
                    "label": f"Écart auto-évaluation vs N+1 : +{ecart:.1f} point",
                    "detail": "L'employé se perçoit mieux apprécié que son manager — signal frustration",
                    "impact": "Modéré",
                    "icone": "🟠",
                    "prio": 6,
                }
            )

    # 5. Sanctions
    nb_sanc = conn.execute(text("SELECT COUNT(*) FROM sanctions WHERE matricule=:m"), {"m": mat}).scalar() or 0
    if nb_sanc >= 2:
        causes.append(
            {
                "categorie": "Conflits disciplinaires",
                "label": f"{nb_sanc} sanctions disciplinaires",
                "detail": "Conflits relationnels formalisés — OR=3.1 dépression (Stansfeld 2006)",
                "impact": "Élevé",
                "icone": "🔴",
                "prio": 7,
            }
        )
    elif nb_sanc == 1:
        causes.append(
            {
                "categorie": "Sanction disciplinaire",
                "label": "1 sanction disciplinaire enregistrée",
                "detail": "Tension professionnelle ponctuelle",
                "impact": "Modéré",
                "icone": "🟠",
                "prio": 4,
            }
        )

    # 6. Manager turnover
    nb_mgr = (
        conn.execute(
            text(
                """
        SELECT COUNT(DISTINCT responsable_matricule)
        FROM historique_responsable WHERE matricule=:m
    """
            ),
            {"m": mat},
        ).scalar()
        or 0
    )
    if nb_mgr >= 3:
        causes.append(
            {
                "categorie": "Instabilité managériale",
                "label": f"{nb_mgr} managers différents sur la période",
                "detail": "Changement fréquent de hiérarchie — déficit de soutien social (RPS ×2.2)",
                "impact": "Élevé",
                "icone": "🔴",
                "prio": 7,
            }
        )

    # 7. Pas de formation
    nb_form = conn.execute(text("SELECT COUNT(*) FROM formations WHERE matricule=:m"), {"m": mat}).scalar() or 0
    if nb_form == 0:
        causes.append(
            {
                "categorie": "Désengagement",
                "label": "Aucune formation suivie sur la période analysée",
                "detail": "Absence de développement compétences — désengagement (JD-R)",
                "impact": "Faible",
                "icone": "🟡",
                "prio": 3,
            }
        )

    # Si rien détecté : top percentile = signal faible composite
    if not causes:
        causes = [
            {
                "categorie": "Profil à surveiller",
                "label": "Convergence de signaux faibles détectés par le modèle ML",
                "detail": "Plusieurs indicateurs modérés combinés — vigilance recommandée",
                "impact": "Modéré",
                "icone": "🟡",
                "prio": 1,
            }
        ]

    # Tri + top 5
    causes.sort(key=lambda x: x["prio"], reverse=True)
    return causes[:5]


def main():
    engine = db.get_engine()
    with engine.connect() as conn:
        # Sélectionne les Critique/Élevé/Modéré du cycle courant
        rows = conn.execute(
            text(
                """
            SELECT id, matricule FROM predictions
            WHERE niveau_risque IN ('Critique','Élevé','Modéré')
              AND mois_cycle = (SELECT MAX(mois_cycle) FROM predictions)
        """
            )
        ).fetchall()

        print(f"Recalcul des causes pour {len(rows)} employés à risque…")
        updated = 0
        for pred_id, mat in rows:
            causes = build_causes_for_matricule(mat, conn)
            cause_json = json.dumps(causes, ensure_ascii=False)
            conn.execute(
                text("UPDATE predictions SET cause_risque = :c WHERE id = :i"),
                {"c": cause_json, "i": pred_id},
            )
            updated += 1
            if updated % 100 == 0:
                print(f"  {updated}/{len(rows)}…")
        conn.commit() if hasattr(conn, "commit") else None

        print(f"OK — {updated} causes recalculées et écrites en DB.")


if __name__ == "__main__":
    main()
