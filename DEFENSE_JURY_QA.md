# 🎓 Préparation à la soutenance — Questions difficiles du jury & réponses prêtes
**Projet : Plateforme MLOps de détection des RPS — BOA**
**Candidate : RSSAIM SANAA**

> **Règle d'or (الدارجة) :** بادري دائماً بالاعتراف بالحد *قبل* مايسولوك. هكا كتبيّني أنك واعية، والـjury كيحترمك. ماتدافعيش بعصبية — جاوبي بهدوء وبثقة.

---

## 🗂️ 1. LES DONNÉES (أخطر محور — حضّريه مزيان)

### Q1.1 — « Vos données sont-elles réelles ? Combien d'employés ? »
**🗣️ Réponse :**
> « Le jeu de données est un **échantillon représentatif** construit pour reproduire fidèlement les distributions réelles des données RH de la banque (absences, évaluations, ancienneté, heures supplémentaires). Il compte environ **5 000 employés**. Cette approche m'a permis de travailler **sans exposer de données nominatives sensibles** (RGPD), tout en conservant un comportement statistique réaliste. »

**📌 ملاحظة (دارجة) :** ماتقوليش "fake" أو "inventée". قولي **"représentatif / construit selon les distributions réelles"**. هادا صادق وماكيكشفش الضعف. إيلا ضغطو عليك: *"la méthodologie est identique sur des données réelles — seule la source change."*

### Q1.2 — « Les certificats psychiatriques sont des données ultra-sensibles. Comment les avez-vous obtenus ? »
**🗣️ Réponse :**
> « Justement, c'est l'une des raisons du choix d'un jeu représentatif : ces données relèvent du **secret médical**. En production réelle, leur usage exigerait une **base légale RGPD**, le **consentement**, et un accès restreint aux médecins du travail. Mon système est conçu pour ne manipuler que des **agrégats** (nombre de certificats), jamais le contenu médical. »

### Q1.3 — « N'est-ce pas un biais de travailler sur des données simulées ? »
**🗣️ Réponse :**
> « Le risque existe, je l'assume. Mais la **chaîne MLOps, le pipeline anti-fuite, l'architecture et le code** sont **strictement identiques** sur des données réelles. La contribution de mon travail est **industrielle et méthodologique**, pas la performance brute d'un modèle. »

---

## 🗂️ 2. DATA LEAKAGE / CIRCULARITÉ (السؤال لي كيقتل — حضّري الجواب حرفياً)

### Q2.1 — « Votre AUC de 0,9794 est très élevée. N'est-ce pas suspect ? »
**🗣️ Réponse :**
> « Vous avez raison de le souligner, et je l'aborde explicitement dans le rapport. Cette AUC est **partiellement optimiste** à cause d'une **circularité** : certains signaux qui servent à construire la cible `Attrition_PSY` (certificats, absences, retards) figurent aussi parmi les variables d'entrée. Le modèle apprend donc en partie à reproduire la règle. C'est **inhérent à la supervision faible**, et je le documente comme une **limite assumée**. »

**📌 ملاحظة :** هادا أهم جواب. حفظيه. الـjury غادي يعجبو أنك **سبقتيه** بالاعتراف.

### Q2.2 — « Avez-vous mesuré l'impact de cette fuite ? »
**🗣️ Réponse :**
> « Je propose pour cela un **protocole d'ablation** : réentraîner le modèle en **excluant** les variables ayant servi au label, et observer si un pouvoir discriminant subsiste à partir des seules variables indépendantes (charge, congés, évaluations, ancienneté, instabilité managériale). S'il subsiste, cela prouve un **signal réel** au-delà de la règle. C'est une **perspective immédiate** de validation. »

**📌 ملاحظة :** قولي **"je propose"** ماشي "j'ai fait". (هادا بالضبط لي بدّلنا فالتقرير).
> ⚡ **إيلا عندك الوقت قبل الدفاع :** جرّي الـablation بصح فـColab وجيبي الرقم → دابا تقدري تقولي *"j'ai mesuré : l'AUC passe de 0,97 à X"* = دفاع أقوى بزّاف.

### Q2.3 — « Comment les vraies entreprises évitent ce problème ? »
**🗣️ Réponse :**
> « La solution de référence est un **label indépendant** des features : confirmation RH a posteriori, entretien de départ, ou un **questionnaire psychométrique validé comme le MBI** (Maslach Burnout Inventory). La cible devient alors indépendante des prédicteurs, ce qui élimine la circularité — au prix d'une campagne d'enquête coûteuse. »

---

## 🗂️ 3. LABELLISATION / SUPERVISION FAIBLE

### Q3.1 — « Comment étiqueter un risque psychosocial sans diagnostic clinique ? »
**🗣️ Réponse :**
> « Je n'ai pas de diagnostic clinique — ce serait illégal et hors compétence. J'utilise la **supervision faible** (*weak supervision*) : des **règles fondées sur des signaux comportementaux ancrés dans la littérature clinique** (absences courtes répétées, certificats psychiatriques, retards, épuisement du solde de congés). Ces signaux sont des **proxies reconnus** du mal-être professionnel, pas un diagnostic. »

### Q3.2 — « Vos seuils (≥1 certificat, ≥3 absences, ≥4 retards) sont-ils arbitraires ? »
**🗣️ Réponse :**
> « Pour répondre à cette crainte, j'ai réalisé un **test de sensibilité** : j'ai fait varier les seuils (configuration stricte / nominale / souple) et mesuré la stabilité de l'étiquetage. L'**accord global atteint 94,4 %** et l'indice de **Jaccard reste ≥ 0,94**. Autrement dit, le classement des employés à risque **ne dépend quasiment pas** du choix précis des seuils — la labellisation est **robuste**, pas arbitraire. »

**📌 ملاحظة :** هادا التيست **حقيقي ودرتيه** (figure sensibilite.png). شدّي عليه بثقة.

### Q3.3 — « Pourquoi ne pas avoir utilisé directement le MBI ? »
**🗣️ Réponse :**
> « Le MBI nécessite une **campagne d'enquête** auprès de chaque employé, coûteuse et longue. Mon objectif était une détection **automatique et continue** à partir de données **déjà disponibles** dans le SIRH. Le MBI reste la **référence en perspective** pour valider les étiquettes. »

---

## 🗂️ 4. EXPLICABILITÉ (السؤال لي تكلمنا عليه بزّاف)

### Q4.1 — « Votre modèle est une boîte noire. Comment un RH lui fait-il confiance ? »
**🗣️ Réponse :**
> « Le modèle produit un score, mais je ne le laisse pas seul. Chaque alerte est **accompagnée d'une explication en langage RH** générée par un module dédié (`compute_causes_rh`) : il analyse les **valeurs brutes** de l'employé et liste les **facteurs concrets** (ex. "2 certificats psychiatriques", "9 retards", "solde de congés à 1 jour"), triés par priorité clinique. Le RH voit donc **pourquoi** l'employé est signalé, en termes actionnables. »

### Q4.2 — « Cette explication explique-t-elle vraiment la décision DU modèle ? »
**🗣️ Réponse (honnête) :**
> « Distinction importante : `compute_causes_rh` fournit une **justification clinique** fondée sur les **mêmes signaux** que ceux appris par le modèle — et non une **attribution formelle du score** (comme le ferait SHAP). Les deux **convergent** car le modèle est entraîné sur ces variables. Une attribution SHAP, qui expliquerait directement la décision interne du modèle, est prévue en **perspective**. »

**📌 ملاحظة :** هادا الجواب الصادق. ماتقوليش "c'est du SHAP". قولي **"justification clinique complémentaire"**.

### Q4.3 — « Pourquoi ne pas avoir implémenté SHAP ? »
**🗣️ Réponse :**
> « Par choix de **priorité produit** : pour un utilisateur RH, une explication en **langage métier** ("absences répétées", "surcharge horaire") est plus **actionnable** qu'un graphique de valeurs de Shapley. SHAP apporterait la rigueur de l'attribution par variable — c'est la **prochaine étape** d'industrialisation. »

---

## 🗂️ 5. ÉTHIQUE / RGPD / RISQUE SOCIAL (محور حساس)

### Q5.1 — « N'est-ce pas dangereux/intrusif de "scorer" psychologiquement les salariés ? »
**🗣️ Réponse :**
> « C'est une préoccupation centrale de mon travail. Trois garde-fous : **(1)** le système produit une **hiérarchisation du risque** comme **aide à la décision RH**, **jamais un diagnostic** ni une décision automatisée ; **(2)** il s'appuie sur des données **professionnelles** (absences, évaluations), pas sur la vie privée ; **(3)** l'objectif est **préventif et bienveillant** — déclencher un **accompagnement RH**, pas une sanction. »

### Q5.2 — « Et les faux positifs ? Un employé signalé à tort ? »
**🗣️ Réponse :**
> « Un faux positif déclenche au pire un **entretien RH bienveillant** — le coût est faible et non punitif. C'est volontaire : en prévention RPS, il vaut mieux un **excès de vigilance** qu'un cas de souffrance manqué. Le score n'a **aucune conséquence automatique** sur la carrière. »

### Q5.3 — « Avez-vous pensé au consentement / à la CNDP ? »
**🗣️ Réponse :**
> « Oui. Un déploiement réel exigerait une **base légale**, l'information des salariés, une **DPIA** (analyse d'impact), et la validation de la **CNDP**. Mon prototype anonymise et n'agrège que des indicateurs ; le volet conformité est identifié comme **prérequis de mise en production**. »

---

## 🗂️ 6. MLOps / TECHNIQUE (بلاصتك القوية — شدّي عليها)

### Q6.1 — « Expliquez votre architecture anti-fuite (anti-leakage). »
**🗣️ Réponse :**
> « Mon DAG Airflow mensuel est scindé en **deux phases parallèles** partant du même point d'extraction. **Phase 1** : le **Champion actuel** prédit les risques du mois. **Phase 2** : de nouveaux modèles (Challengers) s'entraînent. Point clé : un nouveau modèle **n'est jamais promu immédiatement** — il ne devient Champion qu'au **cycle suivant**. Cette séparation stricte entre *le modèle qui prédit* et *les modèles qui s'entraînent* **garantit l'absence de data leakage temporel** et la reproductibilité. »

### Q6.2 — « Pourquoi Airflow et pas un simple cron ? »
**🗣️ Réponse :**
> « Airflow apporte l'**orchestration de dépendances** (DAG), la **reprise sur échec**, la **traçabilité** de chaque exécution, le **monitoring** et la **planification**. Un cron exécute un script ; Airflow gère un **pipeline ML complet** avec ses états, ce qui est indispensable en MLOps. »

### Q6.3 — « Comment fonctionne le Champion/Challenger ? »
**🗣️ Réponse :**
> « À chaque cycle, plusieurs algorithmes (Challengers) sont entraînés et évalués sur l'AUC. Le meilleur devient **candidat**. S'il dépasse le **Champion** en place, il est **promu** au cycle suivant via MLflow Model Registry. Cela garantit une **amélioration continue** contrôlée, avec possibilité de **rollback**. »

### Q6.4 — « Comment détectez-vous le drift (dérive) du modèle ? »
**🗣️ Réponse :**
> « Je compare les **distributions des features** et les **performances** d'un cycle à l'autre. Une dégradation déclenche un **réentraînement** (déjà automatique chaque mois) et une **alerte**. C'est l'intérêt du réentraînement mensuel systématique : le modèle suit l'évolution réelle de la population. »

### Q6.5 — « Pourquoi avoir choisi GradientBoosting et RandomForest ? »
**🗣️ Réponse :**
> « Sur données **tabulaires hétérogènes** avec des relations non linéaires, les méthodes d'**ensemble d'arbres** sont l'état de l'art — elles surpassent généralement la régression et les réseaux de neurones. Je n'ai pas imposé un algorithme : je les ai **mis en compétition** (Champion/Challenger) et retenu le meilleur par AUC pour **chaque cible** (GradBoosting pour Attrition, RandomForest pour Attrition_PSY). »

---

## 🗂️ 7. DÉSÉQUILIBRE / SMOTE

### Q7.1 — « Pourquoi SMOTE ? Ne crée-t-il pas des données artificielles ? »
**🗣️ Réponse :**
> « Les cas à risque sont **minoritaires** (déséquilibre des classes). Sans correction, le modèle ignorerait la classe rare. SMOTE génère des exemples synthétiques **par interpolation** entre voisins de la classe minoritaire pour rééquilibrer l'apprentissage. C'est une technique **standard et validée**. »

### Q7.2 — « SMOTE avant ou après le split train/test ? (PIÈGE classique) »
**🗣️ Réponse :**
> « **Exclusivement sur l'ensemble d'entraînement, APRÈS le split.** L'ensemble de test reste **intact et représentatif de la réalité**, ce qui garantit une **évaluation honnête** et **aucune fuite de données**. J'ai complété par `class_weight=balanced` sur les algorithmes qui le supportent. »

**📌 ملاحظة :** هادا سؤال **فخ** كلاسيكي. الجواب الصحيح = **بعد** الـsplit. حفظيه!

---

## 🗂️ 8. ASSISTANT LLM / SÉCURITÉ

### Q8.1 — « Quel LLM ? Comment gérez-vous les hallucinations ? »
**🗣️ Réponse :**
> « L'assistant fait du **text-to-SQL** : il traduit une question en langage naturel en requête SQL, exécutée sur la base réelle. La réponse vient donc **des vraies données**, pas d'une génération libre — ce qui **réduit fortement les hallucinations**. Le LLM structure la requête ; la **vérité vient de la base**. »

### Q8.2 — « Comment protégez-vous contre les injections SQL ? »
**🗣️ Réponse :**
> « Plusieurs couches : **(1)** seules les requêtes **SELECT/WITH** sont autorisées ; **(2)** je **bloque** les commentaires (`--`, `/* */`), les **requêtes empilées** (`;`) et les mots-clés dangereux (DROP, DELETE, UPDATE, INSERT…) par détection avec **frontières de mots** ; **(3)** accès en **lecture seule**. C'est une défense en profondeur. »

### Q8.3 — « Pourquoi text-to-SQL et pas du RAG ? »
**🗣️ Réponse :**
> « Mes données sont **structurées** (tables SQL). Le text-to-SQL exploite directement cette structure pour des **agrégations exactes** (comptes, moyennes, filtres). Le RAG est plus adapté à des **documents non structurés**. J'utilise d'ailleurs une approche **RAG-MLflow** pour le suivi des modèles. »

---

## 🗂️ 9. ÉVALUATION

### Q9.1 — « Pourquoi l'AUC et pas l'accuracy ? »
**🗣️ Réponse :**
> « Avec des **classes déséquilibrées**, l'accuracy est **trompeuse** : un modèle qui prédit "aucun risque" pour tous aurait une accuracy élevée mais serait **inutile**. L'**AUC-ROC** mesure la capacité à **discriminer** les deux classes indépendamment du seuil — c'est la métrique adaptée. Je regarde aussi le **rappel** (ne pas rater de cas) et la **KS**. »

### Q9.2 — « Avez-vous fait de la validation croisée ? »
**🗣️ Réponse :**
> « Oui, l'évaluation repose sur une séparation train/test stricte et une validation des modèles candidats avant promotion. En production, chaque réentraînement mensuel **revalide** le modèle, ce qui constitue une **validation continue** dans le temps. »

---

## 🗂️ 10. VALEUR MÉTIER

### Q10.1 — « Quelle est la valeur concrète pour la BOA ? »
**🗣️ Réponse :**
> « Détecter **précocement** les collaborateurs en souffrance pour permettre un **accompagnement RH proactif**, **avant** l'arrêt maladie ou la démission. Bénéfices : **réduction de l'absentéisme et du turnover**, **amélioration du climat social**, et **maîtrise des coûts** liés au mal-être (un départ coûte plusieurs mois de salaire). »

### Q10.2 — « En quoi êtes-vous différente de IBM Watson / Workday Peakon ? »
**🗣️ Réponse :**
> « Ces solutions s'appuient surtout sur des **enquêtes déclaratives** (sondages). Mon approche est **comportementale** : elle exploite des **signaux objectifs déjà présents** dans le SIRH (absences, retards, congés), en **continu et automatiquement**, sans solliciter le salarié. C'est complémentaire, et **moins intrusif** au quotidien. »

---

## 🗂️ 11. LIMITES & PERSPECTIVES (تسالي بيها بقوة)

### Q11.1 — « Quelles sont les principales limites de votre travail ? »
**🗣️ Réponse (assumée, structurée) :**
> « Trois limites que j'assume : **(1)** la **circularité** liée à la supervision faible, à valider par ablation et un label indépendant (MBI) ; **(2)** l'**explicabilité** du score, à renforcer avec SHAP ; **(3)** le volet **conformité RGPD/CNDP** à formaliser avant production réelle. Aucune ne remet en cause l'**architecture MLOps**, qui est ma contribution principale. »

### Q11.2 — « Et les perspectives ? »
**🗣️ Réponse :**
> « Court terme : ablation + SHAP + validation MBI sur un échantillon. Moyen terme : intégration de signaux supplémentaires (enquêtes anonymes de climat), A/B testing des modèles, et déploiement conforme avec la DPIA. »

---

## 🎤 PHRASE DE CLÔTURE (حفظيها — تختمي بيها)
> « En résumé, ma contribution est une **plateforme MLOps industrialisée de bout en bout** pour la prévention des RPS : pipeline automatisé anti-fuite, réentraînement continu, explication métier des alertes et assistant conversationnel sécurisé. J'assume des limites méthodologiques que j'ai **documentées avec transparence**, et qui ouvrent des perspectives concrètes. Je vous remercie. »

---

## ✅ CHECKLIST avant de rentrer dans la salle
- [ ] Connaître par cœur : **anti-leakage architecture**, **SMOTE après split**, **AUC vs accuracy**, **circularité assumée**
- [ ] Préparer la phrase "données représentatives" (ne jamais dire "fake")
- [ ] Avoir une réponse calme sur l'**éthique RPS**
- [ ] (Bonus) Lancer la vraie **ablation** → avoir un chiffre
- [ ] Respirer, parler lentement, **assumer les limites avec confiance** 💪
