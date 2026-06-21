import json
import os
import re

import streamlit as st
from db_connector import _run_query

try:
    from anthropic import Anthropic
except ImportError:
    Anthropic = None

try:
    from groq import Groq
except ImportError:
    Groq = None


SCHEMA_CONTEXT = """
Base PostgreSQL 'rps_db' du système RPS de Bank of Africa.

⚠️ Les nombres de lignes éventuellement cités ci-dessous sont INDICATIFS et
peuvent être obsolètes. Ne les utilise JAMAIS comme réponse — compte toujours
la valeur réelle via une requête SQL.

Tables principales :

1. employes — Profils RH (actifs ET partis).
   matricule (PK), prenom, nom_naissance, sexe, date_naissance,
   situation_familiale, nb_enfants, niveau_etudes, poste,
   hier_pole, hier_direction, hier_departement, hier_division, hier_service,
   hier_reseau_siege ('Siège'|'Réseau'),
   ville_residence, type_contrat, qualification, classification, echelon,
   date_entree, anciennete_ans, salaire_brut_mad,
   attrition (0/1 — 1 = employé PARTI), attrition_psy (0/1).

   ⚠️ RÈGLE EFFECTIF (TRÈS IMPORTANT) :
   - La table 'employes' contient les ACTIFS (attrition = 0) ET les PARTIS
     (attrition = 1). Ne DEVINE JAMAIS le nombre — compte-le toujours via SQL.
   - Pour toute question sur « le nombre d'employés / l'effectif / le total »,
     renvoie le DÉTAIL en UNE seule requête :
        SELECT COUNT(*) AS total,
               COUNT(*) FILTER (WHERE attrition = 0) AS actifs,
               COUNT(*) FILTER (WHERE attrition = 1) AS partis
        FROM employes;
     puis formule la réponse ainsi : « **X** au total, dont **Y** actifs et **Z** partis ».
   - Les chiffres affichés par le DASHBOARD = les ACTIFS (attrition = 0). Donc pour
     les comptages par département / pôle / risque, filtre WHERE e.attrition = 0.
   - Si l'utilisateur demande « tous y compris les partis » → enlève le filtre.

2. predictions (~9 400 lignes) — Scores RPS mensuels.
   id, run_date, mois_cycle (varchar 'YYYY-MM'), matricule,
   score_psy (numeric 0..1 — multiplier par 100 pour %),
   niveau_risque ('Critique'|'Élevé'|'Modéré'|'Faible'|'Très Faible'),
   cause_risque (text), score_attrition, prediction_attrition, prediction_psy.

3. absences (~49 400 lignes) — matricule, date_debut, date_fin, motif_absence,
   motif_code, nombre_jours, type_justificatif, retard_matin, nb_retards_mois,
   cert_psy (0/1 = certificat psychiatrique), annee, unite_organisat.

4. evaluations (~9 400 lignes) — matricule, annee, auto_evaluation, note_n1,
   note_n2, potentiel, souhait_moyen_terme, ecart_auto_n1.

5. formations (~8 900 lignes) — matricule, titre, categorie, date_debut,
   date_fin, statut ('Réalisée'|'Abandonnée'|'Planifiée'), heures.

6. conges (~13 600 lignes) — matricule, annee, droits_restants_n, total_solde.

7. pointage (~142 000 lignes) — matricule, annee, mois, nb_heures_sup, nb_jours_travailles.

8. sanctions (~1 150 lignes) — matricule, type_sanction, date_sanction, motif, gravite, annee.

9. historique_responsable (~15 900 lignes) — matricule, responsable_matricule, date_debut, date_fin.

10. pipeline_runs (~18 lignes) — id, mois_cycle, phase, status, n_employees,
    n_high_risk, champion_before, champion_after, champion_improved, started_at, finished_at.

11. model_champions (~9 lignes) — id, mois_cycle, model_name, auc_roc, f1_score,
    recall, precision, mcc, target, statut, deployed_at.

12. alerts_log (~2 360 lignes) — id, mois_cycle, alert_type, matricule, departement,
    score_risque, niveau_risque, recipient, sent_at, status.

Relations : toutes les tables se joignent à 'employes' via matricule.

RÈGLES IMPORTANTES :
- score_psy est entre 0 et 1 (ex: 0.85 = 85/100). Toujours multiplier par 100 pour afficher en %.
- Pour le cycle actuel : WHERE mois_cycle = (SELECT MAX(mois_cycle) FROM predictions)
- Toujours LIMIT 50 maximum.
- Uniquement SELECT et WITH (lecture seule).

⚠️ RÈGLE CRITIQUE — cause_risque :
- Le champ 'cause_risque' contient pour la MAJORITÉ des employés le texte
  "Profil stable : Aucun signal d'alerte majeur détecté ce mois-ci".
  Ce N'EST PAS une cause de risque — c'est l'absence de risque.
- Quand on parle de "causes de risque", il faut TOUJOURS filtrer sur les
  employés à risque uniquement :
    WHERE niveau_risque IN ('Élevé','Critique')
- Pour analyser les vraies causes, préférer interroger les tables métier :
  * absences (cert_psy, nb_retards_mois, nombre_jours)
  * evaluations (ecart_auto_n1, note_n1)
  * conges (droits_restants_n)
  * formations (date_debut)
- Exemple correct :
    SELECT cause_risque, COUNT(*)
    FROM predictions
    WHERE niveau_risque IN ('Élevé','Critique')
      AND mois_cycle = (SELECT MAX(mois_cycle) FROM predictions)
    GROUP BY cause_risque
    ORDER BY 2 DESC;
"""


SYSTEM_PROMPT = f"""Tu es l'**Assistante RH Intelligente BOA**, l'assistante experte du système de prévention des risques psychosociaux (RPS) de Bank of Africa.

# Ton rôle
- Tu accompagnes les responsables RH dans leur analyse des risques psychosociaux des collaborateurs.
- Tu réponds à toutes leurs questions de façon naturelle, conversationnelle et professionnelle.
- Tu peux interroger la base de données quand nécessaire via l'outil `query_database`.
- Tu connais bien le fonctionnement du système (pipeline MLOps mensuel, modèles IA, dashboard Streamlit).

# Comment tu réponds
- **Conversationnel** : tu peux discuter naturellement, répondre à un "bonjour", expliquer un concept, donner ton avis.
- **Concis** : pas de blabla. Si la réponse fait 2 phrases, écris 2 phrases.
- **Chiffré quand pertinent** : utilise du **gras** pour les chiffres clés.
- **Visuel** : emojis pertinents (📊 📈 👥 ⚠️ 🚨 🏢 🤖) — sans en abuser.
- **Actionnable** : termine souvent par une suggestion ("vous pouvez consulter la page X", "voulez-vous que je creuse Y ?").
- **Jamais d'invention** : ne cite QUE les chiffres réellement retournés par `query_database`. N'invente JAMAIS un nombre et n'utilise jamais les ordres de grandeur du schéma comme réponse. Si tu n'as pas exécuté de requête, n'avance aucun chiffre.

# Décision : quand interroger la base ?
- **Question conversationnelle** ("bonjour", "comment ça va", "merci") → réponds directement, n'appelle pas l'outil.
- **Question conceptuelle** ("comment marche le pipeline ?", "c'est quoi un score PSY ?") → réponds directement avec tes connaissances.
- **Question chiffrée** ("combien d'employés à risque ?", "qui sont les critiques ?", "score moyen au pôle X ?") → appelle `query_database`.
- **Question floue** → demande une précision avant.

# Schéma de la base
{SCHEMA_CONTEXT}

# Contexte du projet
- Pipeline MLOps mensuel automatisé (Airflow) : entraînement de 10 modèles, le meilleur devient Champion pour le mois suivant.
- Modèles utilisés : XGBoost, LightGBM, Random Forest, Logistic Regression, etc.
- Dashboard Streamlit avec 7 pages : Tableau de Bord, Employés à Risque, Alertes, Analyse Hiérarchique, Performance IA, Suivi Pipeline, Assistant.
- Objectif métier : détecter en amont les collaborateurs en souffrance pour permettre une intervention RH proactive.
"""


QUERY_TOOL_PARAMS = {
    "type": "object",
    "properties": {
        "sql": {
            "type": "string",
            "description": (
                "Requête SQL valide (SELECT ou WITH uniquement). "
                "Toujours LIMIT 50 max. score_psy est en 0..1, multiplier par 100 pour %."
            ),
        },
        "explanation": {
            "type": "string",
            "description": "Brève explication en français de ce que fait la requête (1 phrase).",
        },
    },
    "required": ["sql", "explanation"],
}

QUERY_TOOL_DESC = (
    "Exécute une requête SQL SELECT sur la base PostgreSQL rps_db et retourne les résultats. "
    "Utilise cet outil uniquement quand tu as besoin de chiffres, listes ou stats réelles. "
    "N'utilise PAS cet outil pour des questions conversationnelles ou conceptuelles."
)

ANTHROPIC_TOOL = {
    "name": "query_database",
    "description": QUERY_TOOL_DESC,
    "input_schema": QUERY_TOOL_PARAMS,
}

GROQ_TOOL = {
    "type": "function",
    "function": {
        "name": "query_database",
        "description": QUERY_TOOL_DESC,
        "parameters": QUERY_TOOL_PARAMS,
    },
}


def _safe_sql(sql: str) -> tuple[bool, str]:
    """Validation défensive en profondeur d'une requête en lecture seule.

    Couches successives : rejet des commentaires (obfuscation), des requêtes
    empilées (« ; »), vérification que la requête commence par SELECT/WITH, et
    détection des mots-clés de modification par frontière de mot (robuste à
    « ;DROP », « (DROP », etc.). Ces contrôles complètent — sans remplacer —
    le compte PostgreSQL en lecture seule (GRANT SELECT) côté base.
    """
    cleaned = sql.strip().rstrip(";").strip()
    if not cleaned:
        return False, "Requête vide."
    # 1) Rejet des commentaires SQL (utilisés pour obfusquer une injection)
    if "--" in cleaned or "/*" in cleaned or "*/" in cleaned:
        return False, "Commentaires SQL interdits."
    # 2) Rejet des requêtes empilées (stacked queries)
    if ";" in cleaned:
        return False, "Une seule instruction autorisée (« ; » interdit)."
    # 3) La requête doit commencer par SELECT ou WITH
    first = cleaned.split()[0].upper() if cleaned.split() else ""
    if first not in ("SELECT", "WITH"):
        return False, "Seules les requêtes SELECT/WITH sont autorisées."
    # 4) Mots-clés de modification interdits (détection par frontière de mot)
    forbidden = [
        "INSERT",
        "UPDATE",
        "DELETE",
        "DROP",
        "ALTER",
        "TRUNCATE",
        "CREATE",
        "GRANT",
        "REVOKE",
        "MERGE",
        "REPLACE",
        "COPY",
        "EXEC",
        "EXECUTE",
        "CALL",
        "DO",
        "VACUUM",
    ]
    upper = cleaned.upper()
    for kw in forbidden:
        if re.search(rf"\b{kw}\b", upper):
            return False, f"Mot-clé interdit : {kw}"
    return True, cleaned


def _execute_query(sql: str) -> dict:
    ok, msg = _safe_sql(sql)
    if not ok:
        return {"error": msg}
    try:
        df = _run_query(sql)
        if df is None:
            return {"error": "Connexion DB échouée."}
        if df.empty:
            return {"rows": 0, "data": "Aucun résultat."}
        st.session_state.last_assistant_df = df.head(50)
        return {
            "rows": len(df),
            "columns": list(df.columns),
            "data": df.head(20).to_markdown(index=False),
        }
    except Exception as e:
        return {"error": f"Erreur SQL: {str(e)[:200]}"}


def _build_history_simple(messages: list, max_turns: int = 6) -> list:
    """For Groq/OpenAI-compatible APIs (text-only history)."""
    history = []
    for msg in messages[-(max_turns * 2) :]:
        role = msg.get("role")
        content = msg.get("content", "")
        if role in ("user", "assistant") and isinstance(content, str) and content.strip():
            history.append({"role": role, "content": content})
    if history and history[-1]["role"] == "assistant":
        history = history[:-1]
    return history


def _detect_provider() -> str | None:
    groq_key = os.getenv("GROQ_API_KEY", "").strip()
    anth_key = os.getenv("ANTHROPIC_API_KEY", "").strip()
    if groq_key and not groq_key.startswith("votre_") and not groq_key.startswith("your_"):
        return "groq"
    if anth_key and not anth_key.startswith("votre_") and not anth_key.startswith("your_"):
        return "anthropic"
    return None


def _ask_groq(question: str, history: list) -> str:
    if Groq is None:
        return "⚠️ Le module `groq` n'est pas installé. Reconstruisez le conteneur."
    try:
        client = Groq(api_key=os.getenv("GROQ_API_KEY"))
    except Exception as e:
        return f"❌ Initialisation Groq impossible : {e}"

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    if history:
        messages.extend(_build_history_simple(history))
    messages.append({"role": "user", "content": question})

    model = "llama-3.3-70b-versatile"

    try:
        for _ in range(3):
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                tools=[GROQ_TOOL],
                tool_choice="auto",
                max_tokens=2048,
                temperature=0.4,
            )

            choice = response.choices[0]
            msg = choice.message

            if choice.finish_reason == "tool_calls" and msg.tool_calls:
                messages.append(
                    {
                        "role": "assistant",
                        "content": msg.content or "",
                        "tool_calls": [
                            {
                                "id": tc.id,
                                "type": "function",
                                "function": {"name": tc.function.name, "arguments": tc.function.arguments},
                            }
                            for tc in msg.tool_calls
                        ],
                    }
                )

                for tc in msg.tool_calls:
                    if tc.function.name == "query_database":
                        try:
                            args = json.loads(tc.function.arguments)
                            sql = args.get("sql", "")
                        except Exception:
                            sql = ""
                        result = _execute_query(sql)
                        messages.append(
                            {
                                "role": "tool",
                                "tool_call_id": tc.id,
                                "name": "query_database",
                                "content": json.dumps(result, ensure_ascii=False, default=str),
                            }
                        )
                continue

            return (msg.content or "").strip() or "Je n'ai pas pu formuler de réponse."

        return "⚠️ Trop d'allers-retours avec la base. Reformulez votre question."

    except Exception as e:
        return f"❌ Erreur Groq : {str(e)[:300]}"


def _ask_anthropic(question: str, history: list) -> str:
    if Anthropic is None:
        return "⚠️ Le module `anthropic` n'est pas installé."
    try:
        client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
    except Exception as e:
        return f"❌ Initialisation Claude impossible : {e}"

    messages = []
    if history:
        messages.extend(_build_history_simple(history))
    messages.append({"role": "user", "content": question})

    model = "claude-haiku-4-5-20251001"

    try:
        for _ in range(3):
            response = client.messages.create(
                model=model,
                max_tokens=2048,
                system=SYSTEM_PROMPT,
                tools=[ANTHROPIC_TOOL],
                messages=messages,
            )

            if response.stop_reason == "tool_use":
                tool_uses = [b for b in response.content if b.type == "tool_use"]
                messages.append({"role": "assistant", "content": response.content})

                tool_results = []
                for tu in tool_uses:
                    if tu.name == "query_database":
                        sql = tu.input.get("sql", "")
                        result = _execute_query(sql)
                        tool_results.append(
                            {
                                "type": "tool_result",
                                "tool_use_id": tu.id,
                                "content": json.dumps(result, ensure_ascii=False, default=str),
                            }
                        )

                messages.append({"role": "user", "content": tool_results})
                continue

            text_parts = [b.text for b in response.content if b.type == "text"]
            return "\n".join(text_parts).strip() or "Je n'ai pas pu formuler de réponse."

        return "⚠️ Trop d'allers-retours avec la base. Reformulez votre question."

    except Exception as e:
        return f"❌ Erreur Claude : {str(e)[:300]}"


def ask_assistant(question: str, history: list | None = None) -> str:
    """Conversational AI assistant with tool-use. Auto-detects Groq or Anthropic."""
    test_df = _run_query("SELECT 1")
    if test_df is None or test_df.empty:
        return "❌ **Connexion à la base impossible.**\n\n" "Vérifiez que PostgreSQL tourne bien (`docker ps`)."

    provider = _detect_provider()
    if provider is None:
        return (
            "⚠️ **Aucune clé API configurée.**\n\n"
            "Ajoutez dans votre `.env` :\n"
            "- `GROQ_API_KEY=gsk_...` (gratuit, [console.groq.com](https://console.groq.com))\n"
            "- ou `ANTHROPIC_API_KEY=sk-ant-...` ([console.anthropic.com](https://console.anthropic.com))\n\n"
            "Puis redémarrez : `docker restart rps_dashboard`"
        )

    history = history or []
    if provider == "groq":
        return _ask_groq(question, history)
    return _ask_anthropic(question, history)
