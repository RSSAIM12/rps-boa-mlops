# 🎤 Script de soutenance — PFE RPS BOA
**Durée : ~20 minutes — Français simple — À dire slide par slide**

> Conseil : parle lentement, regarde le jury, et fais une petite pause après chaque slide.

---

## Slide 1 — Page de titre  *(30 s)*

« Bonjour. Madame, Messieurs les membres du jury, merci de votre présence.
Je m'appelle **Sanaa RSSAIM**. Je vais vous présenter mon projet de fin d'études,
réalisé au sein de **Bank of Africa**.
Le sujet : une **plateforme de détection précoce des risques psychosociaux**,
c'est-à-dire détecter à l'avance les employés en situation de mal-être au travail,
grâce au Machine Learning et à un assistant intelligent. »

---

## Slide 2 — Plan  *(30 s)*

« Je vais organiser ma présentation en trois grandes parties.
D'abord, le **contexte** et les objectifs du projet.
Ensuite, la **conception et la réalisation** de la solution.
Et enfin, les **résultats** et la conclusion. »

---

## 🟣 Partie 1 — Contexte & cadrage

## Slide 3 — Contexte & problématique  *(1 min 30)*

« La santé mentale au travail est devenue un enjeu très important.
Le stress et l'épuisement professionnel coûtent très cher aux entreprises.
Le secteur bancaire est particulièrement concerné, à cause de la pression commerciale.

Bank of Africa possède **beaucoup de données** sur ses employés.
Mais ces données ne servent pas à anticiper les risques.
Aujourd'hui, on agit seulement **quand le problème est déjà là** : c'est une approche réactive.

Ma problématique est donc la suivante :
**Comment passer d'une gestion réactive à une gestion prédictive et préventive des risques,
en utilisant les données RH déjà disponibles ?** »

---

## Slide 4 — Objectifs  *(1 min)*

« Pour répondre à cette question, je me suis fixé cinq objectifs :
**Ingérer** automatiquement les données RH.
**Prédire** les employés à risque avec des modèles d'intelligence artificielle.
**Expliquer** chaque prédiction en langage compréhensible par les RH.
**Industrialiser** toute la solution selon les bonnes pratiques MLOps.
Et enfin **restituer** les résultats via un tableau de bord et des alertes. »

---

## Slide 5 — Méthodologie & planning  *(1 min)*

« J'ai travaillé selon une **méthode Agile**, par étapes successives.
Le projet a duré environ **107 jours**, de février à juin 2026.
Ce diagramme de Gantt montre les grandes phases :
la compréhension des données, la conception, la préparation des données,
la modélisation, l'industrialisation, puis le développement des interfaces et les tests. »

---

## Slide 6 — Cadre théorique des RPS  *(1 min 15)*

« Un point important : je n'ai pas choisi mes variables au hasard.
Chaque indicateur vient d'un **modèle clinique reconnu** en psychologie du travail :
le modèle de Karasek, le modèle effort-récompense de Siegrist,
le modèle d'épuisement de Maslach, le modèle JD-R de Bakker, et le cadre de l'INRS.

Grâce à ces modèles, j'ai construit **88 variables** comportementales
et **trois scores composites** : le stress, le désengagement et l'instabilité.
C'est ce qui rend mon modèle **crédible et explicable**. »

---

## 🟣 Partie 2 — Conception & réalisation

## Slide 7 — Architecture MLOps  *(1 min)*

« Voici l'architecture de la plateforme.
J'ai choisi une **architecture en microservices**, où chaque outil a un rôle précis :
PostgreSQL pour les données, Airflow pour l'orchestration,
MLflow pour le suivi des modèles, MinIO pour le stockage,
et Streamlit pour l'interface.
Le tout est **conteneurisé avec Docker**, donc facile à déployer et reproductible. »

---

## Slide 8 — Outils & technologies  *(45 s)*

« Côté technique, j'ai principalement utilisé **Python** et **SQL**.
Pour la partie données et Machine Learning : Pandas, Scikit-learn, XGBoost et LightGBM.
Pour la partie MLOps : Airflow, MLflow, MinIO et Docker.
Et pour les interfaces : Streamlit, les e-mails avec Jinja2, et un **LLM** pour l'assistant. »

---

## Slide 9 — Pipeline Airflow  *(1 min 15)*

« Chaque mois, un pipeline automatique se déclenche dans Airflow.
Il est divisé en **deux phases qui tournent en parallèle**.
La **phase A** fait les prédictions avec le modèle déjà en place,
et envoie les alertes.
La **phase B** réentraîne de nouveaux modèles sur les données récentes.

Le point clé est le suivant : un nouveau modèle **n'est jamais utilisé tout de suite**.
Il devient le modèle principal seulement au cycle suivant.
Cela évite la fuite de données et garantit des résultats fiables. »

---

## Slide 10 — Modèle de données  *(1 min)*

« La base de données contient **15 tables**.
Au centre, la table **employés**.
Autour, onze tables qui décrivent son activité : absences, congés, évaluations,
formations, sanctions, etc., toutes reliées par le **matricule**.
Et trois tables techniques pour le fonctionnement de la plateforme.
J'ai aussi garanti que l'import des données ne crée jamais de doublons. »

---

## Slide 11 — Labellisation de la cible PSY  *(1 min 30)*  ⭐ *(point fort)*

« Voici le **plus grand défi** du projet.
Les données RH indiquent le motif administratif d'un départ, par exemple une démission.
Mais elles ne disent **pas** si ce départ est lié à un mal-être psychologique
ou à une raison neutre, comme une promotion ailleurs.

Je n'avais donc **aucune étiquette** pour entraîner mon modèle.
Pour résoudre ça, j'ai utilisé la **supervision faible**, le paradigme Snorkel :
j'ai créé des **règles** basées sur les signaux cliniques.
Un départ est considéré comme psychosocial s'il est accompagné de signaux cohérents :
hausse des absences maladie, retards répétés, désengagement, mauvaises évaluations.
C'est cette règle qui a permis de construire ma variable cible. »

---

## Slide 12 — Feature engineering  *(45 s)*

« À partir des données brutes, j'ai construit **88 variables**,
qui deviennent **123** après encodage.
Et surtout trois scores synthétiques :
le **score de stress**, le **score de désengagement** et le **score d'instabilité**,
chacun basé sur un modèle clinique précis. »

---

## Slide 13 — Les deux cibles  *(1 min)*

« J'ai choisi de prédire **deux choses différentes**.
La première, l'**attrition** : le départ de l'employé, toutes causes confondues.
La deuxième, l'**attrition psychosociale** : le départ lié à un mal-être.

Cette distinction est essentielle.
Un départ peut être positif, comme une promotion : ce n'est pas une souffrance.
Le modèle psychosocial cible vraiment les cas qui ont besoin d'une intervention. »

---

## Slide 14 — Entraînement & résultats  *(1 min 15)*

« Pour chaque cible, j'ai mis **dix algorithmes en compétition**.
Le meilleur est choisi automatiquement.
Pour l'attrition, le champion est **Gradient Boosting**, avec une AUC de 0,95.
Pour le risque psychosocial, c'est **Random Forest**, avec une AUC de 0,98.

Ce sont des performances **réalistes**, pas parfaites,
ce qui est un bon signe : le modèle généralise bien et n'apprend pas par cœur. »

---

## Slide 15 — Champion / Challenger  *(1 min)*

« La gestion des modèles est **automatique**.
À chaque cycle, le nouveau modèle est comparé à l'ancien.
J'ai même ajouté un **garde-fou** : si un modèle est trop parfait,
il est considéré comme suspect et écarté.
Tout est tracé dans MLflow : les paramètres, les métriques et les modèles sauvegardés. »

---

## Slide 16 — Scoring & explicabilité  *(1 min)*

« Une fois le score calculé, je le transforme en **niveau de risque** :
Critique, Élevé, Modéré, Faible.
Puis je le ramène sur une échelle de **0 à 100**, facile à lire pour les RH.

Et surtout, pour chaque employé à risque,
le système explique **pourquoi** : il liste les facteurs déclencheurs en langage simple.
Cela rend la prédiction **transparente et utile**. »

---

## Slide 17 — Tableau de bord  *(45 s)*

« Tous les résultats sont présentés dans un **tableau de bord Streamlit**.
Il contient plusieurs pages : la synthèse globale, la liste des employés à risque,
les alertes, la performance des modèles, le suivi du pipeline et la configuration. »

---

## Slide 18 — Assistant conversationnel  *(1 min)*  ⭐ *(innovation)*

« J'ai aussi développé un **assistant intelligent**.
L'utilisateur pose une question en langage normal,
par exemple : « Combien d'employés critiques au réseau ce mois-ci ? ».
Un **LLM** traduit automatiquement cette question en requête SQL,
en lecture seule pour la sécurité.
Cela permet aux RH d'interroger les données **sans connaître la technique**. »

---

## Slide 19 — Alertes automatiques  *(45 s)*

« Le système envoie aussi des **alertes e-mail automatiques** :
une alerte pour chaque cas critique, une alerte par département,
et une notification quand un nouveau modèle est mis en service.
Les e-mails respectent la charte graphique de Bank of Africa. »

---

## 🟣 Partie 3 — Résultats & bilan

## Slide 20 — Résultats sur la population  *(1 min)*

« Appliquée aux **4 245 employés actifs**, la plateforme a identifié
48 cas critiques, 169 cas élevés et 352 cas modérés.

Un résultat intéressant : le **réseau** est beaucoup plus exposé que le **siège**,
environ 9 % contre moins de 1 %.
C'est cohérent avec la littérature, et cela aide à cibler la prévention. »

---

## Slide 21 — Synthèse des réalisations  *(1 min)*

« Pour résumer tout le travail réalisé :
j'ai construit le pipeline d'ingestion des données,
j'ai créé la variable cible par supervision faible,
j'ai fait le feature engineering et entraîné deux modèles,
j'ai industrialisé toute la solution avec Airflow, MLflow et Docker,
et j'ai développé le tableau de bord, les alertes et l'assistant intelligent. »

---

## Slide 22 — Conclusion & perspectives  *(1 min)*

« En conclusion, j'ai réussi à transformer une approche réactive
en une véritable démarche **préventive, fondée sur les données**.

Comme perspectives, on pourrait ajouter une boucle de retour des RH,
surveiller la dérive des modèles dans le temps,
et déployer la solution dans les autres filiales du groupe. »

---

## Slide 23 — Merci  *(15 s)*

« Je vous remercie pour votre attention.
Je suis maintenant à votre disposition pour répondre à vos questions. »

---

### ✅ Checklist avant la soutenance
- [ ] Répéter 2 à 3 fois à voix haute (chronométrer)
- [ ] Préparer la démo du dashboard (au cas où)
- [ ] Anticiper les questions : « Pourquoi SMOTE ? », « Pourquoi deux cibles ? »,
      « Comment évites-tu la fuite de données ? », « Pourquoi le rappel PSY est faible ? »
- [ ] Rester calme, parler lentement, regarder le jury
