-- Trois tables : etudiants, unites_enseignement, resultats
-- "resultats" relie un etudiant a une matiere (2 cles etrangeres)

CREATE TABLE etudiants (
    id_etudiant INTEGER PRIMARY KEY,
    nom         TEXT NOT NULL,
    prenom      TEXT NOT NULL,
    filiere     TEXT NOT NULL,
    niveau      INTEGER NOT NULL
);

CREATE TABLE unites_enseignement (
    id_ue       INTEGER PRIMARY KEY,
    nom_ue      TEXT NOT NULL,
    credits     INTEGER NOT NULL,
    coefficient REAL NOT NULL,
    semestre    INTEGER NOT NULL
);

CREATE TABLE resultats (
    id_resultat INTEGER PRIMARY KEY AUTOINCREMENT,
    id_etudiant INTEGER NOT NULL,
    id_ue       INTEGER NOT NULL,
    note        REAL NOT NULL CHECK (note BETWEEN 0 AND 20),
    UNIQUE (id_etudiant, id_ue),
    FOREIGN KEY (id_etudiant) REFERENCES etudiants (id_etudiant),
    FOREIGN KEY (id_ue) REFERENCES unites_enseignement (id_ue)
);
