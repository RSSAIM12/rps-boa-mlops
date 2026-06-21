-- Contraintes UNIQUE sur clés naturelles
-- Empêche la duplication lors d'imports répétés (idempotence)

ALTER TABLE absences   DROP CONSTRAINT IF EXISTS uq_absences_natural;
ALTER TABLE absences   ADD CONSTRAINT uq_absences_natural   UNIQUE (matricule, date_debut, date_fin);

ALTER TABLE pointage   DROP CONSTRAINT IF EXISTS uq_pointage_natural;
ALTER TABLE pointage   ADD CONSTRAINT uq_pointage_natural   UNIQUE (matricule, annee, mois);

ALTER TABLE conges     DROP CONSTRAINT IF EXISTS uq_conges_natural;
ALTER TABLE conges     ADD CONSTRAINT uq_conges_natural     UNIQUE (matricule, annee);

ALTER TABLE evaluations DROP CONSTRAINT IF EXISTS uq_evaluations_nat;
ALTER TABLE evaluations ADD CONSTRAINT uq_evaluations_nat   UNIQUE (matricule, annee);

ALTER TABLE sanctions  DROP CONSTRAINT IF EXISTS uq_sanctions_natural;
ALTER TABLE sanctions  ADD CONSTRAINT uq_sanctions_natural  UNIQUE (matricule, date_sanction, type_sanction);

ALTER TABLE formations DROP CONSTRAINT IF EXISTS uq_formations_natural;
ALTER TABLE formations ADD CONSTRAINT uq_formations_natural UNIQUE (matricule, titre, date_debut);

ALTER TABLE missions   DROP CONSTRAINT IF EXISTS uq_missions_natural;
ALTER TABLE missions   ADD CONSTRAINT uq_missions_natural   UNIQUE (matricule, date_debut, nature_mission);

ALTER TABLE mobilites  DROP CONSTRAINT IF EXISTS uq_mobilites_natural;
ALTER TABLE mobilites  ADD CONSTRAINT uq_mobilites_natural  UNIQUE (matricule, date_debut);

ALTER TABLE diplomes   DROP CONSTRAINT IF EXISTS uq_diplomes_natural;
ALTER TABLE diplomes   ADD CONSTRAINT uq_diplomes_natural   UNIQUE (matricule, diplome, date_obtention);

ALTER TABLE historique_responsable DROP CONSTRAINT IF EXISTS uq_histresp_natural;
ALTER TABLE historique_responsable ADD CONSTRAINT uq_histresp_natural UNIQUE (matricule, responsable_matricule, date_debut);
