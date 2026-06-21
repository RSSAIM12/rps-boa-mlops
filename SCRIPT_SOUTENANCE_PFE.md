# SCRIPT DE SOUTENANCE PFE — RSSAIM SANAA
## Plateforme MLOps de Détection Proactive des Risques Psychosociaux — Bank of Africa
### Université Ibn Zohr | Master Excellence ADAI | Soutenance : 01 Juillet 2026

---
> **Mode d'emploi** : Ce script est le texte exact à dire pour chaque slide.
> Les passages entre *[crochets]* sont des indications de mise en scène, pas à prononcer.
> Durée cible : **20 minutes** de présentation + 10 minutes de questions.
> Rythme recommandé : environ 1 à 1,5 minutes par slide.

---

## SLIDE 1 — Titre
**[S'installer, sourire, attendre le silence, puis commencer calmement]**

Bonjour à toutes et à tous.

Monsieur le Président du jury, Madame, Monsieur les membres du jury, je vous remercie de l'honneur que vous me faites en évaluant ce travail.

Je m'appelle RSSAIM Sanaa, étudiante en Master Excellence en Analytique de Données et Intelligence Artificielle à la Faculté des Sciences d'Agadir — Université Ibn Zohr.

Le projet que j'ai réalisé au sein de Bank of Africa, sous la direction de Monsieur le Professeur Aitlahcen Yassine et de Monsieur Mihfad Nabil côté Bank of Africa, s'intitule :

*"Conception et Déploiement d'une Plateforme MLOps de Détection Proactive des Risques Psychosociaux"*

En 20 minutes, je vais vous montrer comment nous avons transformé des données RH brutes en un outil d'intelligence artificielle capable de protéger la santé mentale des collaborateurs de Bank of Africa.

---

## SLIDE 2 — Plan de présentation
**[Pointer chaque section en la nommant]**

Ma présentation s'articule en cinq parties.

Je commencerai, en **première partie**, par poser le contexte et la problématique : pourquoi les risques psychosociaux sont-ils un enjeu critique aujourd'hui, et quel gap analytique ce projet vient-il combler chez Bank of Africa.

En **deuxième partie**, je présenterai le cadre théorique et l'ancrage scientifique sur lequel repose toute la démarche — parce qu'un système d'IA qui touche à la santé humaine ne peut reposer que sur des fondements cliniques validés.

En **troisième partie**, je détaillerai la conception de la solution : son architecture globale, la modélisation des données et l'orchestration du pipeline.

La **quatrième partie** sera consacrée à la réalisation concrète : l'ETL, le feature engineering, les modèles entraînés, et le tableau de bord.

Et enfin, en **cinquième partie**, je présenterai les résultats obtenus, leur validation, et les perspectives d'évolution.

---

## SLIDE 3 — Contexte : Une crise silencieuse
**[Ton posé et factuel, laisser les chiffres impressionner]**

Permettez-moi de commencer par quelques chiffres.

Selon l'Organisation Mondiale de la Santé, **un milliard de personnes** souffrent aujourd'hui de troubles mentaux dans le monde. Le Bureau International du Travail chiffre à **12 milliards** les journées de travail perdues chaque année à cause de la dépression et de l'anxiété — pour une perte économique de **1 000 milliards de dollars**. Et selon Eurofound, **44% des travailleurs européens** déclarent être exposés à des facteurs psychosociaux intenses.

Ces chiffres définissent ce que l'OMS qualifie de *crise silencieuse* : silencieuse, parce qu'elle se manifeste progressivement, par une dégradation lente et souvent invisible des comportements au travail.

Le secteur bancaire est particulièrement exposé. La pression commerciale permanente, le cadre réglementaire contraignant — Bâle III, conformité, lutte anti-blanchiment —, les exigences émotionnelles de la relation client quotidienne, et une transformation digitale accélérée créent un environnement à fort potentiel de risque psychosocial.

C'est ce contexte qui fonde la nécessité du projet que je vous présente.

---

## SLIDE 4 — Organisme d'accueil : Bank of Africa
**[Sourire, fierté modeste]**

Mon stage s'est déroulé au sein de Bank of Africa, groupe bancaire panafricain de référence.

Bank of Africa est présente dans **32 pays sur 4 continents**, avec près de **2 000 points de vente**, **6,6 millions de clients**, et plus de 60 ans d'histoire.

C'est un groupe qui considère son capital humain comme un pilier stratégique de son développement — et c'est naturellement que la Direction des Ressources Humaines a identifié le besoin d'une solution analytique avancée pour mieux protéger ses collaborateurs.

Ma mission : concevoir et déployer une plateforme d'intelligence artificielle capable de **détecter proactivement** les employés en situation de risque psychosocial, sur un périmètre de **4 245 collaborateurs actifs**.

---

## SLIDE 5 — Problématique : Du réactif au proactif
**[Construire la tension entre l'actuel et la solution]**

Quelle est la problématique centrale ?

Aujourd'hui, la gestion des RPS chez Bank of Africa — comme dans la grande majorité des organisations — est entièrement **réactive**.

Les enquêtes de satisfaction sont réalisées une fois par an, elles donnent un snapshot ponctuel. Les signalements individuels souffrent d'un biais de sous-déclaration massif — les collaborateurs ne signalent pas spontanément leur souffrance. Et la médecine du travail intervient après que la situation s'est dégradée.

En matière de maturité analytique, Bank of Africa maîtrise les niveaux **descriptif** et **diagnostique** — elle sait ce qui s'est passé et comprend pourquoi. Mais le niveau **prédictif** — anticiper ce qui va se passer — est absent.

Or, Bank of Africa dispose d'un patrimoine de données RH exceptionnel dans son système HR Access. Les données d'absentéisme, d'évaluation, de formation, de congés, de mobilité — tout cela existe, mais n'est pas exploité de manière prédictive.

Notre question centrale est donc : **Comment exploiter ces données existantes pour détecter proactivement les employés à risque, avec des prédictions explicables et actionnables par les équipes RH ?**

---

## SLIDE 6 — Architecture de la solution
**[Pointer les composants un par un]**

Pour répondre à cette problématique, nous avons conçu une **plateforme MLOps complète**, composée de 6 composants open-source entièrement conteneurisés avec Docker.

Voici l'architecture.

**PostgreSQL** est la colonne vertébrale : toutes les données RH y sont stockées dans 11 tables relationnelles.

**Apache Airflow** orchestre l'ensemble du pipeline — extraction, prédiction, entraînement, alertes — de manière automatisée chaque mois.

**MLflow** assure la traçabilité de toutes les expérimentations de Machine Learning : paramètres, métriques, artefacts.

**MinIO** joue le rôle de stockage d'objets compatible S3 pour les modèles entraînés.

**Streamlit** offre l'interface de visualisation aux équipes RH, sans aucune compétence technique requise.

Et **Docker Compose** encapsule l'ensemble pour garantir la reproductibilité et la portabilité du déploiement.

Un point important : toute la stack est **100% open-source**, déployée en local pour garantir la souveraineté absolue des données sensibles de Bank of Africa.

---

## SLIDE 7 — Ancrage scientifique
**[Ton académique, valoriser la rigueur]**

Ce qui distingue fondamentalement notre approche d'une simple corrélation statistique, c'est son **ancrage scientifique rigoureux**.

Chacune des 88 variables que nous avons construites est la traduction directe d'un modèle clinique validé par des décennies de recherche internationale en psychologie du travail.

Le modèle de **Karasek** — Demande-Contrôle, 1990 — nous guide sur les indicateurs de surcharge et de tension. Nous l'opérationnalisons via les heures supplémentaires et l'absentéisme.

**Siegrist** — Effort-Récompense, 1996 — nous oriente sur le déséquilibre entre ce qu'on donne et ce qu'on reçoit. Nous le mesurons par l'écart entre l'auto-évaluation et la note du manager.

**Maslach** — Burnout MBI, 1981 — nous donne les marqueurs comportementaux du burnout : retards chroniques, dégradation progressive des performances.

**Bakker** — Job Demands-Resources, 2007 — sur le déficit de ressources, opérationnalisé par l'absence de formation.

L'**INRS** encadre les signaux organisationnels : sanctions, changements fréquents de manager.

Et enfin, la classification **OMS CIM-11** : les certificats psychiatriques sont des marqueurs cliniques directs, de premier niveau de criticité.

Cette légitimité scientifique est fondamentale. Elle assure la crédibilité de la solution auprès des équipes RH et justifie éthiquement une démarche qui touche à des données sensibles.

---

## SLIDE 8 — Pipeline ETL & Base de données
**[Technique mais accessible, montrer la complexité surmontée]**

La première brique opérationnelle est le pipeline ETL.

Les données sont extraites manuellement depuis HR Access sous forme de **fichiers Excel mensuels** — une contrainte réelle de l'infrastructure bancaire. Ces fichiers contiennent 11 onglets correspondant aux 11 tables métier : employés, absences, congés, évaluations, formations, missions, mobilités, sanctions, pointage, historique hiérarchique et diplômes.

Le pipeline effectue trois opérations.

L'**extraction** lit chaque feuille Excel et valide les colonnes attendues.

La **transformation** gère la conversion des types de données — en particulier la conversion des valeurs manquantes entre pandas — NaT et NaN — et PostgreSQL — NULL — qui nécessite un traitement cellule par cellule.

Le **chargement** est idempotent : la clause `ON CONFLICT DO NOTHING` garantit qu'importer deux fois le même fichier ne crée jamais de doublons. C'est une propriété critique pour la fiabilité opérationnelle.

L'import est également accessible directement depuis le tableau de bord Streamlit, sans aucune ligne de commande.

---

## SLIDE 9 — Feature Engineering : 88 variables
**[Montrer la profondeur analytique]**

Le feature engineering est le cœur scientifique du projet.

À partir des données brutes de HR Access, nous avons construit **88 variables comportementales** réparties en 6 familles.

La famille **Absentéisme** — 16 variables — couvre le nombre et la durée des absences, leur irrégularité, la présence de certificats psychiatriques, et les pentes temporelles.

La famille **Charge de travail** — heures supplémentaires, jours travaillés.

La famille **Performance** — notes du manager, écart auto-évaluation versus note N+1, pente de dégradation sur plusieurs années.

La famille **Développement** — formations suivies, absences pendant les formations.

La famille **Organisationnelle** — changements de manager, sanctions disciplinaires, retards.

Et la famille **Congés** — solde, droits, pente temporelle.

Une innovation technique notable : l'utilisation de la fonction SQL `REGR_SLOPE` directement dans PostgreSQL pour calculer les pentes temporelles des absences et des évaluations sur plusieurs années. Cela nous donne un indicateur d'**aggravation progressive** — impossible à obtenir avec de simples moyennes.

Ces 88 variables sont synthétisées en **3 scores composites** bornés entre 0 et 100 : un score de Stress, un score de Désengagement, et un score d'Instabilité — directement interprétables par les équipes RH.

---

## SLIDE 10 — DAG Airflow : Pipeline MLOps
**[C'est la partie la plus technique, structurer clairement]**

Le pipeline est orchestré par un **DAG Airflow mensuel** composé de 10 tâches, structurées en deux phases parallèles.

**La Phase A** est dédiée à la prédiction. Elle commence par la promotion du potentiel candidat en champion, puis extrait les données depuis PostgreSQL, génère les prédictions avec le modèle champion actuel, envoie les alertes email, et met à jour le signal du tableau de bord.

**La Phase B**, qui démarre en parallèle dès l'extraction des données, est dédiée à l'entraînement de nouveaux candidats. Elle prétraite les données avec SMOTE pour corriger le déséquilibre des classes — le taux de base étant d'environ 3% d'employés à risque —, récupère les meilleures configurations passées via ce que nous appelons le RAG-MLflow, entraîne 10 algorithmes différents, compare le meilleur candidat au champion actuel, et l'enregistre.

Le point crucial de cette architecture : le nouveau champion n'est déployé **qu'au cycle suivant**. Cela évite le data leakage — nous ne prédisons jamais avec un modèle entraîné sur les données du même cycle.

Une innovation opérationnelle : le jour et l'heure d'exécution du DAG sont configurables directement depuis le tableau de bord, sans aucune intervention technique.

---

## SLIDE 11 — Résultats d'entraînement : 10 modèles comparés
**[Être précis et analytique, expliquer le paradoxe ExtraTrees]**

Voici les résultats du premier entraînement, réalisé sur **5 000 employés historiques**, avec 1 000 individus en ensemble de test.

Nous avons comparé 9 algorithmes de classification.

Le vainqueur est le **classifieur Ridge** — une régression logistique avec régularisation L2.

Pourquoi un modèle aussi simple gagne-t-il face à des méthodes d'ensemble complexes comme Random Forest ou XGBoost ?

Parce que les 88 variables construites sur des règles cliniques créent un **espace quasi-linéairement séparable**. Les frontières de décision sont claires. Un modèle linéaire régularisé exploite cette structure mieux que des arbres complexes, et sa régularisation L2 évite le surapprentissage.

Le Ridge obtient : AUC de **1.000**, F1 de **0.980**, Rappel de **0.961**, Précision de **1.000** et Brier de **0.0019** — la meilleure calibration de tous les modèles.

Permettez-moi de souligner un cas particulièrement instructif : **ExtraTrees** affiche une AUC parfaite de 1.000, mais un F1 de **zéro**. Pourquoi ? Parce que son seuil de décision optimisé à 0.995 est si élevé qu'il ne produit **aucune prédiction positive** en pratique. Cela illustre de manière frappante pourquoi l'AUC seule est insuffisante pour évaluer un modèle de production.

Et **AdaBoost** — malgré une AUC de 1.000 — présente un score de Brier de 0.088, soit **46 fois plus mauvais** que Ridge. Sa calibration est défaillante : les scores de probabilité qu'il produit ne sont pas fiables pour les alertes.

---

## SLIDE 12 — MLflow & Champion/Challenger
**[Valoriser l'industrialisation MLOps]**

La gestion des modèles est entièrement industrialisée via **MLflow** et une logique **Champion/Challenger** automatisée.

Pour chaque run d'entraînement, MLflow enregistre : les paramètres de l'algorithme, 9 métriques d'évaluation, les artefacts en format pickle, et l'URI MinIO pour la persistance des modèles.

La logique de promotion est automatique selon 4 règles :

Si aucun champion n'existe encore — cas du premier cycle — le candidat est enregistré directement comme champion.

Si le candidat obtient une AUC strictement supérieure au champion actuel, il le remplace.

Si le champion actuel est **suspect** — c'est-à-dire si son AUC dépasse 0.99, signe possible de surapprentissage — le candidat prend sa place même avec une AUC équivalente.

Sinon, le champion est maintenu en place.

Cette logique garantit que le modèle en production ne peut que s'améliorer dans le temps.

L'interface *Performance IA* du tableau de bord rend cette démarche entièrement transparente pour les équipes RH.

---

## SLIDE 13 — Tableau de bord : Vue globale
**[Démo visuelle, le moment où tout devient concret]**

Voici le tableau de bord Streamlit, l'interface principale développée à destination des équipes RH de Bank of Africa.

Je vous présente les résultats du dernier cycle de production.

Sur les **4 245 collaborateurs actifs** analysés :
- **217 employés** présentent un risque psychosocial — soit **5,1%** de l'effectif.
- Parmi eux, **47 cas Critiques ou Élevés** nécessitent une intervention prioritaire.

Le résultat le plus frappant : le **Réseau** — les agences en contact direct avec les clients — affiche un taux de risque de **9,4%**, contre seulement **0,8% au Siège**. Cet écart est parfaitement cohérent avec les modèles de Karasek et Maslach sur les exigences émotionnelles du contact client.

La page d'accueil offre une synthèse immédiate : répartition par niveau de risque, comparaison Siège/Réseau, évolution mensuelle du score PSY moyen, et export PDF ou Excel pour la direction.

---

## SLIDE 14 — Explication individuelle
**[Mettre en avant l'explicabilité, la vraie valeur ajoutée]**

La valeur ajoutée principale de la plateforme est l'**explicabilité**.

Elle ne dit pas seulement QUI est à risque. Elle explique **POURQUOI** et indique **QUELLE ACTION mener**.

Pour chaque employé classé à risque, notre fonction `compute_causes_rh` analyse les valeurs brutes de ses indicateurs et génère jusqu'à **5 facteurs déclencheurs** en langage RH, triés par niveau d'impact.

Permettez-moi de vous donner des exemples concrets.

**2 certificats médicaux psychiatriques** : c'est un signal clinique direct selon l'OMS CIM-11. L'action recommandée est une intervention prioritaire et confidentielle des RH.

**8 retards matinaux au dernier trimestre** : c'est un marqueur d'épuisement professionnel selon Maslach. La recommandation : entretien de suivi et bilan de charge.

**Un écart de 1,5 point entre l'auto-évaluation et la note du manager** : c'est un signal de frustration selon Siegrist. La recommandation : médiation managériale.

Ce n'est pas une boîte noire. C'est un **outil de dialogue** entre les données et les décideurs RH, qui respecte la dimension humaine du sujet.

Les 9 catégories couvrent l'ensemble des dimensions cliniques : certificat psychiatrique, absentéisme répété, absences irrégulières, retards, solde congés épuisé, note dégradée, manque de reconnaissance, formations abandonnées, et stagnation de carrière.

---

## SLIDE 15 — Système d'alertes
**[Montrer l'automatisation, la praticité opérationnelle]**

Le système d'alertes est déclenché automatiquement à chaque cycle mensuel par la tâche T4 du DAG Airflow.

Les emails sont générés à partir de **templates HTML Jinja2** à la charte BOA : chaque alerte contient l'identité de l'employé, son score de risque, son niveau, les 5 causes principales avec leur niveau d'impact, et une recommandation RH adaptée.

Les règles de déclenchement sont :

Pour les cas **Critiques** : une alerte individuelle est envoyée pour chaque employé.

Pour les cas **Élevés** : les 20 cas les plus prioritaires sont notifiés.

Si un **département** dépasse un seuil de 5% de taux de risque, une alerte agrégée est envoyée au responsable.

Et si un **nouveau modèle champion** est détecté, l'équipe MLOps reçoit une notification dédiée.

La page *Alertes* du tableau de bord offre une vue synthétique de tous les cas actifs, avec filtrage par niveau, département et mois.

---

## SLIDE 16 — Assistant IA Text-to-SQL
**[Ton enthousiaste, c'est l'innovation différenciante]**

Pour démocratiser l'accès aux données auprès des utilisateurs RH non techniciens, nous avons intégré un **assistant conversationnel Text-to-SQL**.

L'utilisateur pose une question en français — par exemple : *"Combien d'employés sont à risque critique dans le Réseau ce mois-ci ?"*

L'assistant traduit automatiquement cette question en requête SQL, l'exécute sur PostgreSQL, et formule la réponse en langue naturelle.

Techniquement, le LLM reçoit la question **enrichie** du schéma de la base de données et de l'historique de la conversation — ce qui lui permet de maintenir le contexte dans un échange multi-tours.

Il génère la requête SQL via le mécanisme de **function calling** — une technique qui force le modèle à produire du JSON structuré plutôt que du texte libre.

Une contrainte de sécurité absolue est appliquée : seules les requêtes `SELECT` et `WITH` sont autorisées. Tout mot-clé de modification — `UPDATE`, `DELETE`, `DROP` — déclenche un rejet immédiat. L'assistant ne peut en **aucun cas** altérer les données.

La solution supporte deux fournisseurs LLM : Groq avec Llama 3.3 70 milliards de paramètres, et Anthropic avec Claude Haiku — avec sélection automatique selon la disponibilité.

---

## SLIDE 17 — Résultats de production
**[Confiance, chiffres clés, résultats validés]**

Voici les résultats de validation complets.

Côté **performance du modèle Champion** — le classifieur Ridge :
- AUC de **1.000** : séparabilité parfaite des classes.
- F1 de **0.980** sur la classe positive.
- Rappel de **0.961** : nous détectons **96% des cas à risque**.
- Précision de **1.000** : **zéro fausse alarme**. Chaque alerte envoyée aux équipes RH est fondée.
- Score de Brier de **0.0019** : calibration excellente, les probabilités sont fiables.

En **production** sur les 4 245 collaborateurs actifs :
- 217 employés identifiés à risque.
- La disparité Réseau/Siège — 9,4% contre 0,8% — est cohérente avec la littérature scientifique.
- Le pipeline affiche un **taux de succès de 100%** sur tous les cycles exécutés.
- Les facteurs explicatifs ont été soumis aux équipes RH et jugés **cohérents et actionnables**.

Quatre propriétés de robustesse ont été validées : idempotence, reproductibilité, cohérence des requêtes SQL, et résilience du DAG Airflow face aux erreurs intermédiaires.

---

## SLIDE 18 — Conclusion & Perspectives
**[Ton posé, conclusion forte, ouvrir sur l'avenir]**

Pour conclure.

Ce projet a atteint l'ensemble de ses objectifs initiaux.

Nous avons conçu et déployé une **plateforme MLOps complète et fonctionnelle** : un pipeline ETL automatisé et idempotent ; 88 variables construites sur 6 modèles cliniques validés ; deux modèles ML performants avec une AUC supérieure à 0.99 ; une industrialisation complète avec Airflow, MLflow et Docker ; un tableau de bord intuitif ; un système d'alertes automatiques ; et un assistant IA conversationnel.

Les résultats en production sont validés : **4 245 collaborateurs analysés chaque mois**, **217 employés à risque identifiés**, avec des explications jugées cohérentes et actionnables par les équipes RH.

Les **perspectives d'évolution** sont nombreuses : intégrer les données d'enquêtes d'engagement, surveiller la dérive des modèles dans le temps, adopter SHAP pour une explicabilité encore plus fine, déployer la solution à l'ensemble du Groupe dans ses 32 pays, affiner la gestion des droits d'accès par entité, et intégrer des plans d'action préventifs directement dans le tableau de bord.

*[Pause, regarder le jury en face]*

Ce projet démontre qu'une **donnée RH, mise au service de l'humain, peut devenir un puissant levier de prévention et de bienveillance**.

Je vous remercie pour votre attention.

---

## QUESTIONS PROBABLES DU JURY

### Question 1 : Éthique et RGPD
**"Comment gérez-vous la protection des données personnelles ? Ces prédictions ne risquent-elles pas d'être utilisées à l'encontre des employés ?"**

*Réponse :* C'est une question fondamentale. Plusieurs niveaux de protection ont été mis en place. Premièrement, la plateforme est déployée **entièrement en local** au sein du réseau de Bank of Africa — aucune donnée ne quitte l'infrastructure interne. Deuxièmement, l'accès au tableau de bord est restreint aux équipes RH habilitées, avec authentification. Troisièmement, les prédictions sont présentées comme des **indicateurs de vigilance** — et non comme des décisions — à destination des RH, pas des managers directs. L'objectif est l'accompagnement bienveillant, pas la surveillance. Enfin, les RH peuvent configurer le niveau de criticité à partir duquel une alerte est déclenchée.

---

### Question 2 : Performance du modèle
**"Une AUC de 1.000, c'est suspect non ? Ce n'est pas du surapprentissage ?"**

*Réponse :* C'est exactement la question qu'on s'est posée. Nous avons plusieurs éléments de réponse. Premièrement, les données d'entraînement et de test sont strictement séparées — 80/20 avec stratification. Le score AUC de 1.000 est bien obtenu sur l'ensemble de **test**, pas l'ensemble d'entraînement. Deuxièmement, les 88 variables construites sur des règles cliniques créent un espace quasi-linéairement séparable. Les cas à risque présentent des signatures comportementales très distinctes des cas normaux. Troisièmement, notre DAG intègre une **détection automatique du suspect** : si un champion présente une AUC supérieure à 0.99 sur le prochain cycle, il est marqué suspect et peut être remplacé. C'est un garde-fou intégré dans la logique Champion/Challenger.

---

### Question 3 : Déséquilibre des classes
**"Avec seulement 3% d'employés à risque, comment gérez-vous le déséquilibre des classes ?"**

*Réponse :* Nous utilisons **SMOTE** — Synthetic Minority Oversampling TEchnique — pendant la Phase B d'entraînement. SMOTE génère des exemples synthétiques de la classe minoritaire par interpolation dans l'espace des features, sans simplement dupliquer les exemples existants. L'entraînement est réalisé sur un ensemble rééquilibré, mais l'évaluation reste sur les données de test originales, non rééquilibrées, pour obtenir des métriques réalistes. C'est pourquoi nous mesurons spécifiquement le **Recall** — la capacité à ne pas manquer un cas à risque — et la **Précision** — ne pas déclencher de fausses alarmes.

---

### Question 4 : Généralisation à d'autres entités
**"Peut-on déployer cette solution dans les 32 pays du Groupe ?"**

*Réponse :* C'est effectivement une perspective identifiée. L'architecture Docker est **portable par nature** — elle peut être déployée dans n'importe quel environnement supportant des conteneurs. Les adaptations nécessaires seraient : la gestion des langues (les données HR Access peuvent être en arabe, en français, en anglais), la gestion des réglementations locales sur la protection des données, et l'adaptation du schéma si les systèmes RH diffèrent entre entités. La logique métier — le feature engineering et les modèles — est générique et ne dépend pas d'une entité spécifique.

---

### Question 5 : Choix de Streamlit
**"Pourquoi Streamlit et pas Power BI ou Tableau ?"**

*Réponse :* Streamlit présente trois avantages décisifs pour ce projet. Premièrement, **intégration native Python** : toute la logique de calcul, de prédiction et de génération des explications est en Python — avec Streamlit, on intègre directement ces fonctions sans couche d'API supplémentaire. Deuxièmement, **contrôle total du design** : nous avons pu respecter la charte graphique BOA et créer des composants sur mesure comme la fiche individuelle d'un employé. Troisièmement, **open-source et hébergement interne** : pas de licence, pas de données qui quittent l'infrastructure. Power BI ou Tableau nécessiteraient une connexion cloud ou des licences, ce qui est incompatible avec les exigences de souveraineté des données bancaires.

---

### Question 6 : Validation clinique
**"Les équipes RH ont-elles validé les résultats ?"**

*Réponse :* Oui. Les facteurs explicatifs générés par `compute_causes_rh` ont été présentés aux équipes RH de Bank of Africa. Les retours ont été positifs sur deux points : la cohérence des causes identifiées — les cas signalés par l'outil correspondaient à des situations déjà connues ou suspectées — et l'actionnabilité des recommandations — chaque niveau de risque est associé à une action RH concrète. Il convient cependant de noter que cette validation reste à ce stade une **validation qualitative** sur un cycle. Une validation clinique formelle, en collaboration avec la médecine du travail, constitue une perspective d'évolution importante.

---

*[Fin du script — Merci à toutes et à tous]*

---
> **Durée estimée** : 20 min présentation + 10 min questions = 30 min totales
> **Conseil** : S'entraîner au moins 3 fois à voix haute, chronomètre en main.
> **Posture** : Regarder le jury, pas les slides. Les slides soutiennent votre discours, pas l'inverse.
