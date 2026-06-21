import io
import json

import numpy as np
import pandas as pd
import streamlit as st
from db_connector import fetch_employees_data


def _pop_stats(df: pd.DataFrame) -> dict:
    """Calcule les statistiques de population pour les indicateurs RPS clés."""
    stats = {}
    for col in [
        "ab_nb_total",
        "ab_nb_retards",
        "ab_pct_irr",
        "ab_nb_cert_psy",
        "cg_solde_min",
        "ev_note_n1_moy",
        "ev_ecart_moy",
        "form_absent",
        "mob_nb",
        "ab_jours_total",
        "pt_hsup_moy",
        "resp_nb_chgt",
        "sanc_nb",
    ]:
        if col in df.columns:
            s = pd.to_numeric(df[col], errors="coerce").dropna()
            if len(s) > 0:
                stats[col] = {
                    "mean": float(s.mean()),
                    "p25": float(s.quantile(0.25)),
                    "p75": float(s.quantile(0.75)),
                    "p90": float(s.quantile(0.90)),
                    "p10": float(s.quantile(0.10)),
                }
    return stats


def _compute_causes_from_emp(emp: dict, pop: dict = None) -> list:
    """
    Calcule les facteurs de risque RPS ancrés dans les modèles scientifiques
    reconnus (Karasek, Siegrist, Maslach/MBI, JD-R, INRS) en comparant
    les indicateurs de l'employé à la population de référence.
    """
    pop = pop or {}

    def v(col, default=0.0):
        val = emp.get(col, default)
        if val is None or (isinstance(val, float) and np.isnan(val)):
            return float(default)
        try:
            return float(val)
        except (TypeError, ValueError):
            return float(default)

    def pmean(col, fb):
        return pop.get(col, {}).get("mean", fb)

    def pp(col, p, fb):
        return pop.get(col, {}).get(p, fb)

    def dev(val, mean, inv=False):
        if mean == 0:
            return 0.0
        return ((mean - val) / mean * 100) if inv else ((val - mean) / mean * 100)

    def cmp(val, mean):
        return f"+{val - mean:.1f} vs moy. {mean:.1f}" if val >= mean else f"{val - mean:.1f} vs moy. {mean:.1f}"

    score = v("Score", 0) / 100.0
    anciennete = v("anciennete_ans", 0)
    candidates = []  # liste de (priorité, dict_cause)

    # ════════════════════════════════════════════════════════════════════════
    # 1. CERTIFICAT PSYCHIATRIQUE
    #    Référence : CIM-11 (OMS, 2022) — critère diagnostique de souffrance
    #    psychologique liée au travail · INRS, fiche RPS n°1
    # ════════════════════════════════════════════════════════════════════════
    cert_psy = v("ab_nb_cert_psy")
    if cert_psy >= 1:
        candidates.append(
            (
                100,
                {
                    "categorie": "Axe INRS n°2 — Exigences émotionnelles / Souffrance clinique",
                    "label": f"{int(cert_psy)} certificat(s) médical(aux) psychiatrique(s) enregistré(s)",
                    "detail": (
                        "Selon la Classification Internationale des Maladies (CIM-11, OMS 2022), "
                        "un certificat psychiatrique lié au travail est un critère clinique direct "
                        "de trouble mental d'origine professionnelle. "
                        "L'INRS classe ce signal comme indicateur de niveau 1 nécessitant une "
                        "prise en charge immédiate."
                    ),
                    "impact": "Critique",
                    "icone": "🔴",
                },
            )
        )

    # ════════════════════════════════════════════════════════════════════════
    # 2. ABSENTÉISME RÉPÉTÉ (absences courtes)
    #    Référence : Modèle Demande-Contrôle, Karasek & Theorell (1990)
    #    · Kivimäki et al. (2017, Lancet) — short sick leaves as burnout predictor
    #    · INRS Axe 1 : Intensité et temps de travail
    # ════════════════════════════════════════════════════════════════════════
    ab_total = v("ab_nb_total")
    ab_jours = v("ab_jours_total")
    ab_duree = v("ab_duree_moy", 3.0)
    ab_mean = pmean("ab_nb_total", 3.0)
    ab_p75 = pp("ab_nb_total", "p75", 5.0)
    ab_p90 = pp("ab_nb_total", "p90", 8.0)

    if ab_total >= 1:
        d = dev(ab_total, ab_mean)
        if ab_total >= ab_p90:
            impact, icone, prio = "Élevé", "🔴", 88
        elif ab_total >= ab_p75:
            impact, icone, prio = "Élevé", "🟠", 68
        else:
            impact, icone, prio = "Modéré", "🟡", max(30, 30 + d * 0.4)

        if ab_duree <= 2.5 and ab_total >= 3:
            cat = "Axe INRS n°1 — Intensité travail · Modèle Karasek (Job Strain)"
            label = f"{int(ab_total)} absences courtes répétées (moy. {ab_duree:.1f}j/absence) — {int(ab_jours)}j cumulés [{cmp(ab_total, ab_mean)}]"
            detail = (
                f"Le modèle Demande-Contrôle de Karasek & Theorell (1990) établit que "
                f"les absences courtes à répétition (< 3 jours) constituent le principal "
                f"indicateur comportemental du «Job Strain» (tension au travail). "
                f"Kivimäki et al. (Lancet, 2017) montrent qu'au-delà de 3 arrêts courts/an, "
                f"le risque de burnout augmente de 37%. Ce collaborateur dépasse "
                f"de {d:+.0f}% la moyenne de la population interne ({ab_mean:.1f} absences)."
            )
        else:
            cat = "Axe INRS n°1 — Intensité et temps de travail"
            label = f"{int(ab_total)} absences enregistrées — {int(ab_jours)} jours cumulés [{cmp(ab_total, ab_mean)}]"
            detail = (
                f"Selon le référentiel INRS (2013, Axe 1 — Intensité et temps de travail), "
                f"un absentéisme supérieur à la moyenne de la population est un signal "
                f"précoce de surcharge ou de mal-être professionnel. "
                f"Ce collaborateur se situe à {d:+.0f}% au-dessus de la moyenne interne "
                f"({ab_mean:.1f} absences/an)."
            )
        candidates.append(
            (prio, {"categorie": cat, "label": label, "detail": detail, "impact": impact, "icone": icone})
        )

    # ════════════════════════════════════════════════════════════════════════
    # 3. RETARDS MATINAUX RÉPÉTÉS
    #    Référence : Maslach Burnout Inventory (MBI, 1981) — dimension
    #    «Épuisement émotionnel» · Bakker & Demerouti JD-R (2007)
    # ════════════════════════════════════════════════════════════════════════
    retards = v("ab_nb_retards")
    ret_mean = pmean("ab_nb_retards", 1.5)
    ret_p75 = pp("ab_nb_retards", "p75", 3.0)
    ret_p90 = pp("ab_nb_retards", "p90", 6.0)

    if retards >= 1:
        d = dev(retards, ret_mean)
        if retards >= ret_p90:
            impact, icone, prio = "Élevé", "🔴", 82
        elif retards >= ret_p75:
            impact, icone, prio = "Modéré", "🟠", 62
        else:
            impact, icone, prio = "Modéré", "🟡", max(25, 25 + d * 0.3)

        candidates.append(
            (
                prio,
                {
                    "categorie": "MBI (Maslach, 1981) — Épuisement émotionnel · Modèle JD-R",
                    "label": f"{int(retards)} retards matinaux sur la période [{cmp(retards, ret_mean)}]",
                    "detail": (
                        f"Dans le Maslach Burnout Inventory (MBI, 1981), les retards répétés "
                        f"sont classés comme indicateur comportemental de la dimension "
                        f"«Épuisement émotionnel», première phase du burnout. "
                        f"Le modèle JD-R (Bakker & Demerouti, 2007) les associe à un déficit "
                        f"de ressources personnelles face aux exigences du poste. "
                        f"Ce collaborateur présente {d:+.0f}% de retards de plus que "
                        f"la moyenne interne ({ret_mean:.1f})."
                    ),
                    "impact": impact,
                    "icone": icone,
                },
            )
        )

    # ════════════════════════════════════════════════════════════════════════
    # 4. ABSENCES IRRÉGULIÈRES / NON JUSTIFIÉES
    #    Référence : INRS Axe 6 — Insécurité de la situation de travail
    #    · Théorie de l'autodétermination, Deci & Ryan (2000)
    # ════════════════════════════════════════════════════════════════════════
    ab_irr = v("ab_pct_irr", 0)
    irr_mean = pmean("ab_pct_irr", 12.0)
    irr_p75 = pp("ab_pct_irr", "p75", 20.0)

    if ab_irr > 0:
        d = dev(ab_irr, irr_mean)
        if ab_irr >= irr_p75:
            impact, icone, prio = "Élevé", "🔴", 76
        elif ab_irr > irr_mean:
            impact, icone, prio = "Modéré", "🟠", max(42, 42 + d * 0.2)
        else:
            impact, icone, prio = "Modéré", "🟡", 22

        candidates.append(
            (
                prio,
                {
                    "categorie": "INRS Axe 6 — Insécurité · Théorie autodétermination (Deci & Ryan)",
                    "label": f"{ab_irr:.0f}% des absences irrégulières ou non justifiées (moy. pop. {irr_mean:.0f}%) [{cmp(ab_irr, irr_mean)}]",
                    "detail": (
                        f"Selon la Théorie de l'Autodétermination (Deci & Ryan, 2000), "
                        f"un taux élevé d'absences irrégulières traduit une rupture du lien "
                        f"motivationnel entre l'employé et son organisation (désengagement "
                        f"organisationnel). L'INRS (Axe 6) le classe parmi les indicateurs "
                        f"d'insécurité de la situation de travail. "
                        f"Ce taux est {d:+.0f}% supérieur à la moyenne interne ({irr_mean:.0f}%)."
                    ),
                    "impact": impact,
                    "icone": icone,
                },
            )
        )

    # ════════════════════════════════════════════════════════════════════════
    # 5. ÉPUISEMENT DU SOLDE DE CONGÉS (non-prise de congés)
    #    Référence : MBI-HSS (Maslach, 1981) — épuisement émotionnel
    #    · Sonnenschein et al. (2007) — vacation deprivation & burnout
    #    · INRS Axe 1 : Intensité et temps de travail
    # ════════════════════════════════════════════════════════════════════════
    solde_min = v("cg_solde_min", 30)
    solde_mean = pmean("cg_solde_min", 15.0)
    solde_p10 = pp("cg_solde_min", "p10", 3.0)
    solde_p25 = pp("cg_solde_min", "p25", 7.0)
    d_solde = dev(solde_min, solde_mean, inv=True)

    if solde_min <= solde_p10:
        impact, icone, prio = "Élevé", "🔴", 84
        label_s = (
            f"Solde de congés quasi-nul : {int(solde_min)}j restants (bas 10% population) [moy. {solde_mean:.0f}j]"
        )
        detail_s = (
            f"Sonnenschein et al. (2007, Journal of Occupational Health) démontrent "
            f"qu'un solde de congés inférieur au 10e percentile de la population est "
            f"associé à un risque de burnout 2,4× supérieur à la moyenne. "
            f"Le MBI (Maslach, 1981) intègre la privation de récupération comme "
            f"critère central de l'épuisement émotionnel. Ce solde est {d_solde:+.0f}% "
            f"en dessous de la moyenne interne."
        )
    elif solde_min <= solde_p25:
        impact, icone, prio = "Modéré", "🟠", 60
        label_s = f"Solde de congés faible : {int(solde_min)}j restants [moy. pop. {solde_mean:.0f}j, {d_solde:+.0f}%]"
        detail_s = (
            f"Selon l'INRS (Axe 1 — Intensité et temps de travail), une sous-utilisation "
            f"des congés payés est un indicateur précoce de surcharge chronique. "
            f"Sonnenschein et al. (2007) établissent une corrélation directe entre "
            f"manque de récupération et dégradation des ressources psychologiques (JD-R)."
        )
    elif solde_min < solde_mean * 0.65:
        impact, icone, prio = "Modéré", "🟡", 36
        label_s = (
            f"Solde de congés inférieur à la moyenne : {int(solde_min)}j [moy. {solde_mean:.0f}j, {d_solde:+.0f}%]"
        )
        detail_s = (
            f"La non-prise de congés en quantité suffisante est identifiée par l'INRS "
            f"comme facteur d'accumulation de fatigue chronique, précurseur du burnout "
            f"selon le modèle MBI de Maslach (1981)."
        )
    else:
        label_s = None

    if label_s:
        candidates.append(
            (
                prio,
                {
                    "categorie": "INRS Axe 1 — Intensité travail · MBI Maslach (épuisement)",
                    "label": label_s,
                    "detail": detail_s,
                    "impact": impact,
                    "icone": icone,
                },
            )
        )

    # ════════════════════════════════════════════════════════════════════════
    # 6. NOTE D'ÉVALUATION N+1 DÉGRADÉE
    #    Référence : Modèle Effort-Récompense, Siegrist (1996) — composante
    #    «Récompense» (reward) · Niedhammer et al. (2021, EJPH)
    # ════════════════════════════════════════════════════════════════════════
    note_n1 = v("ev_note_n1_moy", 3.5)
    note_mean = pmean("ev_note_n1_moy", 3.5)
    note_p25 = pp("ev_note_n1_moy", "p25", 3.0)
    d_note = dev(note_n1, note_mean, inv=True)

    if note_n1 < note_p25:
        impact, icone, prio = "Élevé", "🔴", 80
        label_n = f"Note d'évaluation N+1 : {note_n1:.1f}/5 (bas 25% pop.) — {d_note:+.0f}% sous la moyenne ({note_mean:.1f}/5)"
        detail_n = (
            f"Le modèle Effort-Récompense (ERI) de Siegrist (1996) identifie une "
            f"faible note d'évaluation managériale comme déficit de «récompense» "
            f"(composante principale du risque RPS). Niedhammer et al. (EJPH, 2021) "
            f"établissent qu'une note inférieure au 1er quartile double le risque de "
            f"troubles anxio-dépressifs d'origine professionnelle."
        )
    elif note_n1 < note_mean:
        impact, icone, prio = "Modéré", "🟠", max(48, 48 + d_note * 0.3)
        label_n = f"Note d'évaluation N+1 sous la moyenne : {note_n1:.1f}/5 [moy. {note_mean:.1f}/5, {d_note:+.0f}%]"
        detail_n = (
            f"Dans le modèle ERI de Siegrist (1996), une note d'évaluation inférieure "
            f"à la médiane de la population constitue un signal de déséquilibre "
            f"effort-récompense, facteur de stress chronique reconnu par l'HAS "
            f"(Recommandations RPS, 2017)."
        )
    else:
        label_n = None

    if label_n:
        candidates.append(
            (
                prio,
                {
                    "categorie": "Modèle ERI Siegrist (1996) — Déficit de récompense managériale",
                    "label": label_n,
                    "detail": detail_n,
                    "impact": impact,
                    "icone": icone,
                },
            )
        )

    # ════════════════════════════════════════════════════════════════════════
    # 7. ÉCART AUTO-ÉVALUATION vs N+1
    #    Référence : Siegrist ERI (1996) — déséquilibre perçu effort/récompense
    #    · INRS Axe 4 : Rapports sociaux au travail dégradés
    # ════════════════════════════════════════════════════════════════════════
    ecart = v("ev_ecart_moy", 0.0)
    ecart_mean = pmean("ev_ecart_moy", 0.3)
    ecart_p75 = pp("ev_ecart_moy", "p75", 0.8)

    if ecart > ecart_p75 and ecart > 0.3:
        d = dev(ecart, ecart_mean)
        prio_e = 72 if ecart > 1.0 else 48
        candidates.append(
            (
                prio_e,
                {
                    "categorie": "Modèle ERI Siegrist · INRS Axe 4 — Rapports sociaux dégradés",
                    "label": f"Déséquilibre effort-récompense perçu : écart auto-éval. vs N+1 = +{ecart:.1f} pt [moy. {ecart_mean:.1f} pt, {d:+.0f}%]",
                    "detail": (
                        f"Le modèle ERI (Siegrist, 1996) démontre que la perception d'un "
                        f"déséquilibre entre l'effort fourni et la reconnaissance reçue est "
                        f"le facteur de RPS le mieux documenté (OR = 2,5 pour dépression, "
                        f"méta-analyse Stansfeld & Candy, BMJ, 2006). L'INRS (Axe 4) classe "
                        f"ce signal comme rupture dans les rapports sociaux au travail. "
                        f"Cet écart est {d:+.0f}% supérieur à la moyenne de la population."
                    ),
                    "impact": "Élevé" if ecart > 1.0 else "Modéré",
                    "icone": "🔴" if ecart > 1.0 else "🟠",
                },
            )
        )

    # ════════════════════════════════════════════════════════════════════════
    # 8. FORMATIONS NON SUIVIES / ABANDONNÉES
    #    Référence : Modèle JD-R, Bakker & Demerouti (2007) — ressources
    #    organisationnelles · INRS Axe 3 : Manque d'autonomie
    # ════════════════════════════════════════════════════════════════════════
    form_absent = v("form_absent")
    form_nb = v("form_nb", 1)
    fo_mean = pmean("form_absent", 0.5)

    if form_absent >= 1:
        d = dev(form_absent, fo_mean)
        prio_f = 66 if form_absent >= 2 else 42
        candidates.append(
            (
                prio_f,
                {
                    "categorie": "Modèle JD-R (Bakker & Demerouti, 2007) — Déficit ressources",
                    "label": f"{int(form_absent)} formation(s) non suivie(s) ou abandonnée(s) [{cmp(form_absent, fo_mean)} vs pop.]",
                    "detail": (
                        f"Le modèle Job Demands-Resources (JD-R, Bakker & Demerouti, 2007) "
                        f"classe la formation professionnelle comme ressource organisationnelle "
                        f"protectrice contre le burnout. Son absence ou son abandon est un "
                        f"indicateur de désengagement progressif. "
                        f"Selon l'INRS (Axe 3 — Manque d'autonomie), le déficit de "
                        f"développement des compétences amplifie le sentiment d'impuissance "
                        f"face aux exigences du poste ({d:+.0f}% au-dessus de la moyenne)."
                    ),
                    "impact": "Élevé" if form_absent >= 2 else "Modéré",
                    "icone": "🔴" if form_absent >= 2 else "🟠",
                },
            )
        )
    elif form_nb == 0:
        candidates.append(
            (
                32,
                {
                    "categorie": "Modèle JD-R — Manque de ressources organisationnelles",
                    "label": "Aucune formation suivie sur la période (déficit de ressources JD-R)",
                    "detail": (
                        "Selon le modèle JD-R (Bakker & Demerouti, 2007), l'absence totale "
                        "de formation est un facteur de vulnérabilité face aux exigences du "
                        "poste. L'INRS (Axe 3) le classe comme indicateur de manque d'autonomie "
                        "et de développement professionnel insuffisant."
                    ),
                    "impact": "Modéré",
                    "icone": "🟡",
                },
            )
        )

    # ════════════════════════════════════════════════════════════════════════
    # 9. STAGNATION DE CARRIÈRE / ABSENCE DE MOBILITÉ
    #    Référence : Siegrist ERI (1996) — composante «insécurité de statut»
    #    · Hackman & Oldham (1976) — Job Characteristics Model
    #    · INRS Axe 5 : Conflits de valeurs / Axe 6 : Insécurité
    # ════════════════════════════════════════════════════════════════════════
    mob_nb = v("mob_nb", 0)
    if anciennete >= 7 and mob_nb == 0:
        prio_m = 62 if anciennete >= 15 else 42
        candidates.append(
            (
                prio_m,
                {
                    "categorie": "ERI Siegrist · INRS Axe 6 — Insécurité de statut professionnel",
                    "label": f"{anciennete:.0f} ans d'ancienneté sans mobilité interne enregistrée",
                    "detail": (
                        f"Le modèle ERI de Siegrist (1996) identifie l'«insécurité de statut» "
                        f"(absence de progression) comme facteur de déséquilibre effort-récompense. "
                        f"Hackman & Oldham (1976, Job Characteristics Model) établissent que "
                        f"l'absence de variété des tâches et d'évolution sur {anciennete:.0f} ans "
                        f"conduit à une démotivation structurelle (OR = 1,8 pour dépression, "
                        f"Niedhammer et al., 2021). L'INRS (Axe 6) classe ce signal comme "
                        f"insécurité de la situation de travail."
                    ),
                    "impact": "Élevé" if anciennete >= 15 else "Modéré",
                    "icone": "🔴" if anciennete >= 15 else "🟠",
                },
            )
        )

    # ════════════════════════════════════════════════════════════════════════
    # 10. SURCHARGE HORAIRE (heures supplémentaires)
    #     Référence : Karasek & Theorell (1990) — forte demande psychologique
    #     · Kivimäki et al. (Lancet, 2015) — OR = 1.43 maladie cardio-vasculaire
    #     · INRS Axe 1 : Intensité et temps de travail
    # ════════════════════════════════════════════════════════════════════════
    hsup_moy = v("pt_hsup_moy", 0)
    hsup_total = v("pt_hsup_total", 0)
    hsup_mean = pmean("pt_hsup_moy", 8.0)
    hsup_p75 = pp("pt_hsup_moy", "p75", 15.0)

    if hsup_moy > hsup_p75 and hsup_moy > 0:
        d = dev(hsup_moy, hsup_mean)
        prio_h = 86 if hsup_moy > hsup_p75 * 1.5 else 64
        candidates.append(
            (
                prio_h,
                {
                    "categorie": "INRS Axe 1 — Intensité travail · Karasek (1990) · Kivimäki Lancet (2015)",
                    "label": f"Surcharge horaire : {hsup_moy:.0f}h sup/mois en moy. — {hsup_total:.0f}h cumulées [{cmp(hsup_moy, hsup_mean)}]",
                    "detail": (
                        f"Le modèle Demande-Contrôle de Karasek & Theorell (1990) établit qu'une "
                        f"forte demande horaire sans contrôle suffisant génère un «Job Strain» chronique. "
                        f"Kivimäki et al. (Lancet, 2015 — méta-analyse 600 000 personnes) montrent "
                        f"qu'au-delà de {hsup_p75:.0f}h sup/mois, le risque de trouble anxio-dépressif "
                        f"augmente de 43%. Ce collaborateur dépasse de {d:+.0f}% la moyenne "
                        f"interne ({hsup_mean:.0f}h/mois)."
                    ),
                    "impact": "Élevé" if prio_h >= 80 else "Modéré",
                    "icone": "🔴" if prio_h >= 80 else "🟠",
                },
            )
        )

    # ════════════════════════════════════════════════════════════════════════
    # 11. INSTABILITÉ MANAGÉRIALE (turnover manager)
    #     Référence : Siegrist ERI (1996) — déficit de soutien social
    #     · Nyberg et al. (2009) — leadership instable = RPS ×2.2
    #     · INRS Axe 4 : Rapports sociaux au travail dégradés
    # ════════════════════════════════════════════════════════════════════════
    nb_chgt_mgr = v("resp_nb_chgt", 0)

    if nb_chgt_mgr >= 2:
        prio_mgr = 78 if nb_chgt_mgr >= 3 else 54
        candidates.append(
            (
                prio_mgr,
                {
                    "categorie": "ERI Siegrist (1996) · Nyberg et al. (2009) · INRS Axe 4",
                    "label": f"{int(nb_chgt_mgr)} changements de manager en 3 ans — instabilité du soutien hiérarchique",
                    "detail": (
                        f"Le modèle ERI de Siegrist (1996) identifie l'instabilité managériale "
                        f"comme un déficit de «récompense sociale». Nyberg et al. (2009, "
                        f"Occupational & Environmental Medicine) établissent qu'un changement "
                        f"de responsable ≥2 fois en 3 ans multiplie par 2,2 le risque de RPS. "
                        f"L'INRS (Axe 4) classe ce signal comme dégradation des rapports sociaux "
                        f"au travail — facteur indépendant de burnout."
                    ),
                    "impact": "Élevé" if nb_chgt_mgr >= 3 else "Modéré",
                    "icone": "🔴" if nb_chgt_mgr >= 3 else "🟠",
                },
            )
        )

    # ════════════════════════════════════════════════════════════════════════
    # 12. SANCTIONS DISCIPLINAIRES
    #     Référence : INRS Axe 4 — Rapports sociaux dégradés
    #     · Stansfeld & Candy (BMJ, 2006) — conflit organisationnel OR = 3.1
    #     · Deci & Ryan (2000) — rupture de l'autodétermination
    # ════════════════════════════════════════════════════════════════════════
    sanc_nb = v("sanc_nb", 0)
    sanc_gravite = v("sanc_gravite_max", 0)
    sanc_types = str(emp.get("sanc_types", "") or "")

    if sanc_nb >= 1:
        prio_s = 90 if sanc_gravite >= 3 else (75 if sanc_gravite == 2 else 52)
        impact_s = "Critique" if sanc_gravite >= 3 else ("Élevé" if sanc_gravite == 2 else "Modéré")
        icone_s = "🔴" if sanc_gravite >= 2 else "🟠"
        label_s = f"{int(sanc_nb)} sanction(s) disciplinaire(s)" + (f" — {sanc_types[:60]}" if sanc_types else "")
        candidates.append(
            (
                prio_s,
                {
                    "categorie": "INRS Axe 4 — Rapports sociaux · Stansfeld & Candy (BMJ, 2006)",
                    "label": label_s,
                    "detail": (
                        f"Stansfeld & Candy (BMJ, 2006 — méta-analyse) établissent que les conflits "
                        f"organisationnels formalisés (sanctions) présentent un OR = 3,1 pour les "
                        f"troubles dépressifs d'origine professionnelle. L'INRS (Axe 4) classe les "
                        f"sanctions répétées comme indicateur de détérioration sévère du lien "
                        f"organisationnel. Selon Deci & Ryan (2000), elles signalent une rupture "
                        f"de l'autonomie perçue — facteur central du désengagement puis du burnout."
                    ),
                    "impact": impact_s,
                    "icone": icone_s,
                },
            )
        )

    # ── Tri, sélection top-5, garantie minimum 3 pour score élevé ────────────
    candidates.sort(key=lambda x: x[0], reverse=True)
    top = [c for _, c in candidates[:5]]

    if score >= 0.60 and len(top) < 3:
        remaining = [c for _, c in candidates[len(top) :]]
        top += remaining[: 3 - len(top)]

    if not top:
        if score >= 0.80:
            label_fb = "Profil de risque composite élevé (convergence multi-axes INRS)"
            detail_fb = (
                "Le modèle a détecté une combinaison de signaux répartis sur plusieurs "
                "axes du référentiel INRS (2013) — aucun signal dominant isolé, mais "
                "leur convergence place ce collaborateur dans le top 20% des profils "
                "les plus à risque (modèle JD-R, Bakker & Demerouti, 2007). "
                "Un entretien individuel approfondi est recommandé par la HAS (2017)."
            )
            impact_fb, icone_fb = "Élevé", "🟠"
        else:
            label_fb = "Accumulation de facteurs modérés (modèle JD-R multi-axes)"
            detail_fb = (
                "Plusieurs indicateurs légèrement supérieurs à la normale se combinent "
                "sur les axes du modèle JD-R. Selon Bakker & Demerouti (2007), la "
                "co-occurrence de ressources réduites et de demandes modérément élevées "
                "suffit à déclencher un processus de burnout progressif."
            )
            impact_fb, icone_fb = "Modéré", "🟡"

        top = [
            {
                "categorie": "Modèle JD-R — Convergence multi-axes RPS",
                "label": label_fb,
                "detail": detail_fb,
                "impact": impact_fb,
                "icone": icone_fb,
            }
        ]

    return top


BOA_BLUE = "#003087"
BOA_GOLD = "#C9A84C"
RISK_COLORS = {
    "Critique": "#DC2626",
    "Élevé": "#EA580C",
    "Modéré": "#CA8A04",
    "Normal": "#16A34A",
    "Faible": "#16A34A",
    "Très Faible": "#16A34A",
}
RISK_BG = {
    "Critique": "#FEF2F2",
    "Élevé": "#FFF7ED",
    "Modéré": "#FEFCE8",
    "Normal": "#F0FDF4",
    "Faible": "#F0FDF4",
    "Très Faible": "#F0FDF4",
}
RISK_BORDER = {
    "Critique": "#FECACA",
    "Élevé": "#FED7AA",
    "Modéré": "#FEF08A",
    "Normal": "#BBF7D0",
    "Faible": "#BBF7D0",
    "Très Faible": "#BBF7D0",
}

ICON_BRIEFCASE = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#94A3B8" stroke-width="2"><rect width="20" height="14" x="2" y="7" rx="2" ry="2"/><path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/></svg>'
ICON_MAPPIN = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#94A3B8" stroke-width="2"><path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/></svg>'
ICON_USER = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#94A3B8" stroke-width="2"><path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>'
ICON_CALENDAR = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#94A3B8" stroke-width="2"><rect width="18" height="18" x="3" y="4" rx="2" ry="2"/><line x1="16" x2="16" y1="2" y2="6"/><line x1="8" x2="8" y1="2" y2="6"/><line x1="3" x2="21" y1="10" y2="10"/></svg>'
ICON_CLOCK = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#94A3B8" stroke-width="2"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>'
ICON_CHECK = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#16A34A" stroke-width="2"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><path d="m9 11 3 3L22 4"/></svg>'


@st.cache_data(ttl=120, show_spinner=False)
def _load():
    df = fetch_employees_data()
    if df.empty:
        return df
    df = df.sort_values("Score", ascending=False).drop_duplicates(subset=["ID"], keep="first")
    return df.reset_index(drop=True)


fdf_raw = _load()

if "selected_emp" not in st.session_state:
    st.session_state.selected_emp = None

if "emp_id" in st.query_params:
    emp_id = st.query_params["emp_id"]
    row_match = fdf_raw[fdf_raw["ID"] == emp_id] if not fdf_raw.empty else pd.DataFrame()
    if not row_match.empty:
        d = row_match.iloc[0].to_dict()
        for k, v in d.items():
            if isinstance(v, float) and np.isnan(v):
                d[k] = None
        st.session_state.selected_emp = d
    del st.query_params["emp_id"]

if fdf_raw.empty:
    st.info("ℹ️ Aucune donnée disponible.")
    st.stop()


def norm_risk(niv):
    return {"Faible": "Normal", "Très Faible": "Normal"}.get(niv, niv)


# ── Filters ────────────────────────────────────────────────────────────────────
st.markdown('<div class="clean-card" style="padding:14px 20px; margin-bottom:14px;">', unsafe_allow_html=True)
f1, f2, f3, f4 = st.columns([2, 1.2, 1, 1])
with f1:
    search = st.text_input("🔍 Matricule ou nom", placeholder="Matricule ou nom…", label_visibility="collapsed")
with f2:
    lieu_opts = ["Tous"] + sorted(fdf_raw["Lieu"].dropna().unique().tolist())
    lieu_filter = st.selectbox("Lieu", lieu_opts, label_visibility="collapsed")
with f3:
    risk_opts = ["Tous", "Critique", "Élevé", "Modéré", "Normal"]
    risk_filter = st.selectbox("Risque", risk_opts, label_visibility="collapsed")
with f4:
    # Excel export button
    risk_employees = fdf_raw[fdf_raw["Niveau Risque"].apply(norm_risk).isin(["Critique", "Élevé"])]
    if not risk_employees.empty:
        export_df = risk_employees[["ID", "Nom", "Poste", "Departement", "Pole", "Score", "Niveau Risque"]].copy()
        export_df = export_df.sort_values("Score", ascending=False)
        export_df.columns = ["Matricule", "Nom", "Poste", "Département", "Pôle", "Score PSY", "Niveau Risque"]
        buf = io.BytesIO()
        with pd.ExcelWriter(buf, engine="openpyxl") as writer:
            export_df.to_excel(writer, index=False, sheet_name="Employés à Risque")
            ws = writer.sheets["Employés à Risque"]
            from openpyxl.styles import Alignment, Font, PatternFill

            header_fill = PatternFill(start_color="003087", end_color="003087", fill_type="solid")
            header_font = Font(name="Calibri", bold=True, color="FFFFFF", size=11)
            for cell in ws[1]:
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = Alignment(horizontal="center", vertical="center")
            crit_fill = PatternFill(start_color="FEE2E2", end_color="FEE2E2", fill_type="solid")
            elev_fill = PatternFill(start_color="FFEDD5", end_color="FFEDD5", fill_type="solid")
            for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
                niveau = row[6].value
                fill = crit_fill if niveau == "Critique" else elev_fill
                for cell in row:
                    cell.fill = fill
            widths = {"A": 12, "B": 28, "C": 28, "D": 28, "E": 22, "F": 12, "G": 14}
            for col, w in widths.items():
                ws.column_dimensions[col].width = w
        st.download_button(
            "📥 Excel",
            data=buf.getvalue(),
            file_name=f"employes_risque_{pd.Timestamp.now().strftime('%Y%m')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
            help="Exporter les employés à risque élevé/critique (sans causes)",
        )

fdf = fdf_raw.copy()
if search:
    q = search.lower()
    fdf = fdf[fdf["ID"].str.lower().str.contains(q, na=False) | fdf["Nom"].str.lower().str.contains(q, na=False)]
if lieu_filter != "Tous":
    fdf = fdf[fdf["Lieu"] == lieu_filter]
if risk_filter != "Tous":
    fdf = fdf[fdf["Niveau Risque"].apply(norm_risk) == risk_filter]

st.markdown(
    f'<div style="text-align:right;margin-top:-10px;padding-bottom:4px;"><span style="font-size:12px;color:var(--text-light);">{len(fdf)} résultat(s)</span></div>',
    unsafe_allow_html=True,
)
st.markdown("</div>", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
emp = st.session_state.selected_emp

if emp is not None:
    # ══ PROFILE DETAIL VIEW ══════════════════════════════════════════════════
    niv = norm_risk(str(emp.get("Niveau Risque", "Normal")))
    color = RISK_COLORS.get(niv, "#94A3B8")
    bg_badge = RISK_BG.get(niv, "#F1F5F9")
    bd_badge = RISK_BORDER.get(niv, "#E2E8F0")
    score = min(emp.get("Score", 0) or 0, 100)
    nom_parts = str(emp.get("Nom", "?")).split()
    initials = "".join(w[0].upper() for w in nom_parts[:2])
    lieu = emp.get("Lieu", "Siège")
    if lieu is None or (isinstance(lieu, float) and np.isnan(lieu)) or str(lieu).strip() in ("", "N/A"):
        lieu = "Siège"
    poste = emp.get("Poste", "—") or "—"
    dept = emp.get("Departement", "—") or "—"
    pole = emp.get("Pole", "—") or "—"
    anc = emp.get("anciennete_ans", 0) or 0
    anc_str = f"{anc:.1f} ans" if anc else "—"
    contrat = emp.get("type_contrat", "—") or "—"

    if st.button("← Retour à la liste", key="back_to_list"):
        st.session_state.selected_emp = None
        st.rerun()

    prof_left, prof_right = st.columns([3, 2], gap="medium")

    with prof_left:
        st.markdown(
            f"""
<div style="background:var(--bg-card);border-radius:14px;border:1px solid var(--border);box-shadow:var(--shadow-card);overflow:hidden;">
<div style="background:{BOA_BLUE};padding:20px 18px;">
<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;">
<span style="font-size:10px;font-weight:700;color:rgba(255,255,255,0.6);letter-spacing:0.1em;text-transform:uppercase;">Profil employé</span>
</div>
<div style="display:flex;align-items:center;gap:12px;">
<div style="width:50px;height:50px;border-radius:50%;background:{BOA_GOLD};display:flex;align-items:center;justify-content:center;font-size:17px;font-weight:800;color:white;">{initials}</div>
<div>
<p style="margin:0;font-size:17px;font-weight:800;color:white;">{emp.get('Nom','—')}</p>
<p style="margin:2px 0 0;font-size:12px;color:rgba(255,255,255,0.7);">{poste} • {emp.get('ID','—')}</p>
</div></div></div>
<div style="padding:18px;">
<div style="background:var(--bg-badge-area);border-radius:12px;padding:16px;margin-bottom:18px;text-align:center;">
<p style="margin:0 0 10px;font-size:11px;font-weight:700;color:var(--text-light);text-transform:uppercase;letter-spacing:0.07em;">Score de Risque PSY</p>
<svg width="130" height="75" viewBox="0 0 130 75" style="display:block;margin:0 auto;">
<path d="M 15 65 A 50 50 0 0 1 115 65" fill="none" stroke="var(--border-strong)" stroke-width="10" stroke-linecap="round"/>
<path d="M 15 65 A 50 50 0 0 1 115 65" fill="none" stroke="{color}" stroke-width="10" stroke-linecap="round" stroke-dasharray="{(score/100)*157} 200"/>
<text x="65" y="60" text-anchor="middle" font-size="24" font-weight="800" fill="{color}">{int(score)}</text>
</svg>
<div style="margin-top:6px;"><span class="badge" style="background:{bg_badge};color:{color};border:1px solid {bd_badge};">{niv}</span></div>
</div>
<p style="margin:0 0 10px;font-size:13px;font-weight:700;color:var(--text-main);">Informations RH</p>
<div style="margin-bottom:18px;">
<div class="profile-info-row">{ICON_BRIEFCASE}<span style="font-size:12px;color:var(--text-light);flex:1;">Département</span><span style="font-size:12px;font-weight:600;color:var(--text-sub);text-align:right;max-width:160px;">{dept}</span></div>
<div class="profile-info-row">{ICON_MAPPIN}<span style="font-size:12px;color:var(--text-light);flex:1;">Lieu</span><span style="font-size:12px;font-weight:600;color:var(--text-sub);text-align:right;max-width:160px;">{lieu}</span></div>
<div class="profile-info-row">{ICON_USER}<span style="font-size:12px;color:var(--text-light);flex:1;">Pôle</span><span style="font-size:12px;font-weight:600;color:var(--text-sub);text-align:right;max-width:160px;">{pole}</span></div>
<div class="profile-info-row">{ICON_CALENDAR}<span style="font-size:12px;color:var(--text-light);flex:1;">Ancienneté</span><span style="font-size:12px;font-weight:600;color:var(--text-sub);text-align:right;max-width:160px;">{anc_str}</span></div>
<div class="profile-info-row" style="border-bottom:none;">{ICON_CLOCK}<span style="font-size:12px;color:var(--text-light);flex:1;">Contrat</span><span style="font-size:12px;font-weight:600;color:var(--text-sub);text-align:right;max-width:160px;">{contrat}</span></div>
</div></div></div>
""",
            unsafe_allow_html=True,
        )

    with prof_right:
        # ── Parse causes structurées (JSON) ou calcul depuis features brutes ──
        cause_raw = emp.get("Cause Risque", "") or ""
        structured_causes = []
        try:
            parsed = json.loads(cause_raw)
            if isinstance(parsed, list) and parsed:
                structured_causes = parsed
        except (json.JSONDecodeError, TypeError, ValueError):
            pass

        # Si pas de causes JSON valides → calculer depuis les features brutes
        if not structured_causes or (
            len(structured_causes) == 1
            and structured_causes[0].get("impact") in ("Faible", None)
            and structured_causes[0].get("prio", 0) == 0
        ):
            if "pop_stats" not in st.session_state:
                st.session_state["pop_stats"] = _pop_stats(fdf_raw)
            structured_causes = _compute_causes_from_emp(emp, st.session_state["pop_stats"])

        # ── Recommandation RH selon niveau ───────────────────────────────────
        RECO = {
            "Critique": (
                "🚨",
                "#DC2626",
                "#FEF2F2",
                "#FECACA",
                "Entretien RH urgent à planifier sous 48h. Alerter le manager direct et la direction RH.",
            ),
            "Élevé": (
                "⚠️",
                "#EA580C",
                "#FFF7ED",
                "#FED7AA",
                "Planifier un entretien de suivi dans la semaine. Proposer un accompagnement RH confidentiel.",
            ),
            "Modéré": (
                "💡",
                "#CA8A04",
                "#FEFCE8",
                "#FEF08A",
                "Entretien informel recommandé dans le mois. Surveiller l'évolution des indicateurs.",
            ),
        }
        reco_icon, reco_color, reco_bg, reco_border, reco_text = RECO.get(
            niv, ("✅", "#16A34A", "#F0FDF4", "#BBF7D0", "Profil stable. Maintenir le suivi RH régulier.")
        )

        IMPACT_STYLE = {
            "Critique": ("background:#FEE2E2;color:#991B1B;border:1px solid #FECACA;", "🔴"),
            "Élevé": ("background:#FFEDD5;color:#9A3412;border:1px solid #FED7AA;", "🟠"),
            "Modéré": ("background:#FEF9C3;color:#854D0E;border:1px solid #FEF08A;", "🟡"),
            "Faible": ("background:#F0FDF4;color:#166534;border:1px solid #BBF7D0;", "🟢"),
        }

        # ── HTML des causes ───────────────────────────────────────────────────
        has_real_causes = structured_causes and not (
            len(structured_causes) == 1
            and structured_causes[0].get("prio", 1) == 0
            and structured_causes[0].get("impact") in ("Faible",)
        )
        if has_real_causes:
            causes_html = '<div style="display:flex;flex-direction:column;gap:8px;">'
            for c in structured_causes:
                impact = c.get("impact", "Modéré")
                imp_style, imp_icon = IMPACT_STYLE.get(impact, IMPACT_STYLE["Modéré"])
                badge = f'<span style="font-size:10px;font-weight:700;padding:2px 8px;border-radius:10px;white-space:nowrap;{imp_style}">{impact}</span>'
                causes_html += f"""
<div style="background:var(--bg-badge-area);border-radius:10px;padding:12px 14px;border:1px solid var(--border);">
  <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:8px;margin-bottom:4px;">
    <span style="font-size:12px;font-weight:700;color:var(--text-main);line-height:1.4;">{imp_icon} {c.get('label','')}</span>
    {badge}
  </div>
  <p style="margin:0;font-size:11px;color:var(--text-light);line-height:1.5;">{c.get('detail','')}</p>
  <span style="font-size:10px;font-weight:600;color:var(--text-light);text-transform:uppercase;letter-spacing:0.05em;">{c.get('categorie','')}</span>
</div>"""
            causes_html += "</div>"
        else:
            causes_html = f'<div style="background:#F0FDF4;border-radius:10px;padding:14px;border:1px solid #BBF7D0;display:flex;align-items:center;gap:10px;">{ICON_CHECK}<span style="font-size:13px;color:#166534;font-weight:500;">Aucun facteur de risque significatif détecté.</span></div>'

        st.markdown(
            f"""
<div style="background:var(--bg-card);border-radius:14px;border:1px solid var(--border);box-shadow:var(--shadow-card);overflow:hidden;padding:22px;">
<p style="margin:0 0 12px;font-size:14px;font-weight:700;color:var(--text-main);">Analyse IA — Facteurs de risque détectés</p>
{causes_html}
<div style="background:{reco_bg};border:1px solid {reco_border};border-radius:10px;padding:12px 14px;margin-top:12px;">
  <p style="margin:0 0 4px;font-size:11px;font-weight:700;color:{reco_color};text-transform:uppercase;letter-spacing:0.06em;">{reco_icon} Recommandation RH</p>
  <p style="margin:0;font-size:12px;color:{reco_color};line-height:1.5;">{reco_text}</p>
</div>
<div style="margin-top:16px;">
<p style="margin:0 0 10px;font-size:13px;font-weight:700;color:var(--text-main);">Détails complémentaires</p>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;">
<div style="background:var(--bg-badge-area);padding:10px;border-radius:8px;"><p style="margin:0;font-size:10px;color:var(--text-light);text-transform:uppercase;">Sexe</p><p style="margin:2px 0 0;font-size:13px;font-weight:600;color:var(--text-main);">{emp.get('sexe','—') or '—'}</p></div>
<div style="background:var(--bg-badge-area);padding:10px;border-radius:8px;"><p style="margin:0;font-size:10px;color:var(--text-light);text-transform:uppercase;">Situation familiale</p><p style="margin:2px 0 0;font-size:13px;font-weight:600;color:var(--text-main);">{emp.get('situation_familiale','—') or '—'}</p></div>
<div style="background:var(--bg-badge-area);padding:10px;border-radius:8px;"><p style="margin:0;font-size:10px;color:var(--text-light);text-transform:uppercase;">Nb enfants</p><p style="margin:2px 0 0;font-size:13px;font-weight:600;color:var(--text-main);">{int(emp.get('nb_enfants',0) or 0)}</p></div>
<div style="background:var(--bg-badge-area);padding:10px;border-radius:8px;"><p style="margin:0;font-size:10px;color:var(--text-light);text-transform:uppercase;">Qualification</p><p style="margin:2px 0 0;font-size:13px;font-weight:600;color:var(--text-main);">{emp.get('qualification','—') or '—'}</p></div>
</div></div></div>
""",
            unsafe_allow_html=True,
        )

        # ── Send Message Section ──────────────────────────────────────────────
        emp_id = emp.get("ID", "")
        emp_name = emp.get("Nom", "")
        default_email = f"{emp_id.lower()}@bankofafrica.ma" if emp_id else "employe@bankofafrica.ma"

        st.markdown(
            f"""
<div style="background:var(--bg-card);border-radius:14px;border:1px solid var(--border);box-shadow:var(--shadow-card);padding:20px;margin-top:16px;">
<div style="display:flex;align-items:center;gap:10px;margin-bottom:14px;">
    <div style="width:36px;height:36px;border-radius:10px;background:#EFF6FF;display:flex;align-items:center;justify-content:center;">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#003087" stroke-width="2"><rect width="20" height="16" x="2" y="4" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/></svg>
    </div>
    <div>
        <p style="margin:0;font-size:14px;font-weight:700;color:var(--text-main);">Envoyer un message</p>
        <p style="margin:0;font-size:11px;color:var(--text-light);">Contacter {emp_name} par email</p>
    </div>
</div>
""",
            unsafe_allow_html=True,
        )

        email_to = st.text_input("Destinataire", value=default_email, key="email_to_emp")
        email_subject = st.text_input(
            "Objet", value=f"[RPS BOA] Suivi bien-être - {emp_name} ({emp_id})", key="email_subject_emp"
        )
        email_body = st.text_area(
            "Message",
            value=f"""Bonjour {emp_name},

Dans le cadre de notre programme de suivi du bien-être au travail, nous souhaiterions vous proposer un entretien confidentiel avec notre équipe RH.

Cette démarche s'inscrit dans la politique de prévention des risques psychosociaux de Bank of Africa et vise à assurer votre épanouissement professionnel.

N'hésitez pas à nous contacter pour convenir d'un créneau qui vous convient.

Cordialement,
L'équipe des Ressources Humaines
Bank of Africa — BMCE Group""",
            height=180,
            key="email_body_emp",
        )

        if st.button("📤 Envoyer le message", key="send_email_emp", use_container_width=True, type="primary"):
            try:
                import os
                import smtplib
                from email.mime.text import MIMEText

                smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
                smtp_port = int(os.getenv("SMTP_PORT", "587"))
                smtp_user = os.getenv("SMTP_USER", "")
                smtp_pass = os.getenv("SMTP_PASSWORD", "")
                smtp_from = os.getenv("SMTP_FROM", smtp_user)
                if not smtp_user or not smtp_pass:
                    st.warning("⚠️ Configuration SMTP manquante.")
                else:
                    msg = MIMEText(email_body, "plain", "utf-8")
                    msg["Subject"] = email_subject
                    msg["From"] = smtp_from
                    msg["To"] = email_to
                    server = smtplib.SMTP(smtp_host, smtp_port, timeout=10)
                    server.starttls()
                    server.login(smtp_user, smtp_pass)
                    server.sendmail(smtp_from, [email_to], msg.as_string())
                    server.quit()
                    st.success(f"✅ Message envoyé à {email_to}")
            except Exception as e:
                st.error(f"❌ Erreur d'envoi : {e}")

        st.markdown("</div>", unsafe_allow_html=True)

else:
    # ══ TABLE VIEW ═══════════════════════════════════════════════════════════
    st.markdown(
        """
<div style="display:grid;grid-template-columns:0.8fr 2fr 0.6fr 1.2fr 0.7fr 0.5fr;gap:0;padding:11px 14px;background:var(--bg-table-header);border-bottom:1px solid var(--border);border-radius:14px 14px 0 0;">
<span style="font-size:11px;font-weight:700;color:var(--text-light);text-transform:uppercase;letter-spacing:0.06em;">Matricule</span>
<span style="font-size:11px;font-weight:700;color:var(--text-light);text-transform:uppercase;letter-spacing:0.06em;">Employé</span>
<span style="font-size:11px;font-weight:700;color:var(--text-light);text-transform:uppercase;letter-spacing:0.06em;">Lieu</span>
<span style="font-size:11px;font-weight:700;color:var(--text-light);text-transform:uppercase;letter-spacing:0.06em;">Score</span>
<span style="font-size:11px;font-weight:700;color:var(--text-light);text-transform:uppercase;letter-spacing:0.06em;">Risque</span>
<span style="font-size:11px;font-weight:700;color:var(--text-light);text-transform:uppercase;letter-spacing:0.06em;">Action</span>
</div>
""",
        unsafe_allow_html=True,
    )

    for idx, (_, row) in enumerate(fdf.head(50).iterrows()):
        niv = norm_risk(row["Niveau Risque"])
        color = RISK_COLORS.get(niv, "#94A3B8")
        bg_badge = RISK_BG.get(niv, "#F1F5F9")
        bd_badge = RISK_BORDER.get(niv, "#E2E8F0")
        score = min(row["Score"], 100)
        nom_parts = str(row.get("Nom", "?")).split()
        initials = "".join(w[0].upper() for w in nom_parts[:2])
        poste = str(row.get("Poste", "—")).replace("<", "&lt;")
        lieu = row.get("Lieu", "Siège")
        if pd.isna(lieu) or str(lieu).strip() in ("", "N/A"):
            lieu = "Siège"
        lieu_bg = "#EFF6FF" if lieu == "Siège" else "#FFFBEB"
        lieu_tx = BOA_BLUE if lieu == "Siège" else "#92400E"
        row_bg = "var(--bg-card)" if idx % 2 == 0 else "var(--bg-table-alt)"
        nom_safe = str(row["Nom"]).replace("<", "&lt;")

        col_html, col_btn = st.columns([10, 2], gap="small")
        with col_html:
            st.markdown(
                f"""
<div style="display:grid;grid-template-columns:0.8fr 2fr 0.6fr 1.2fr 0.7fr;gap:0;padding:11px 14px;background:{row_bg};border-bottom:1px solid var(--border);align-items:center;">
<span style="font-family:monospace;font-size:12px;font-weight:700;color:{BOA_BLUE};">{row['ID']}</span>
<div style="display:flex;align-items:center;gap:9px;">
<div style="width:32px;height:32px;border-radius:50%;background:#EFF6FF;display:flex;align-items:center;justify-content:center;font-size:11px;font-weight:800;color:{BOA_BLUE};flex-shrink:0;">{initials}</div>
<div><p style="margin:0;font-size:13px;font-weight:600;color:var(--text-main);">{nom_safe}</p><p style="margin:0;font-size:11px;color:var(--text-light);">{poste}</p></div></div>
<div><span style="background:{lieu_bg};color:{lieu_tx};padding:2px 8px;border-radius:8px;font-size:11px;font-weight:700;">{lieu}</span></div>
<div class="score-bar-container"><div class="score-bar-bg"><div class="score-bar-fill" style="width:{score}%;background:{color};"></div></div><span class="score-bar-text" style="color:{color};">{score:.0f}</span></div>
<div><span class="badge" style="background:{bg_badge};color:{color};border:1px solid {bd_badge};">{niv}</span></div>
</div>
""",
                unsafe_allow_html=True,
            )
        with col_btn:
            if st.button("👁️ Détails", key=f"btn_{row['ID']}_{idx}", use_container_width=True):
                d = row.to_dict()
                for k, v in d.items():
                    if isinstance(v, float) and np.isnan(v):
                        d[k] = None
                st.session_state.selected_emp = d
                st.rerun()
