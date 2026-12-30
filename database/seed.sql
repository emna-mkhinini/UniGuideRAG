-- Donnees FICTIVES

INSERT INTO etudiants (id_etudiant, nom, prenom, filiere, niveau) VALUES
(1, 'Ben Ali',  'Ahmed',   'IoT', 1),
(2, 'Mansouri', 'Sarra',   'IoT', 1),
(3, 'Trabelsi', 'Youssef', 'IoT', 1),
(4, 'Gharbi',   'Mariem',  'IoT', 1),
(5, 'Saidi',    'Mohamed', 'IoT', 1),
(6, 'Hamdi',    'Nour',    'IoT', 1),
(7, 'Jlassi',   'Rania',   'Genie Logiciel', 1),
(8, 'Karoui',   'Omar',    'Genie Logiciel', 1);

INSERT INTO unites_enseignement (id_ue, nom_ue, credits, coefficient, semestre) VALUES
(1,  'Algorithmique',                6, 3, 1),
(2,  'Mathematiques',                6, 3, 1),
(3,  'Architecture des ordinateurs', 6, 3, 1),
(4,  'Programmation Python',         6, 3, 1),
(5,  'Reseaux informatiques',        6, 3, 1),
(6,  'Bases de donnees',             6, 3, 2),
(7,  'Programmation Java',           6, 3, 2),
(8,  'Systemes embarques',           6, 3, 2),
(9,  'Developpement Web',            6, 3, 2),
(10, 'Internet des objets',          6, 3, 2);

INSERT INTO resultats (id_etudiant, id_ue, note) VALUES
(1,1,14),(1,2,12),(1,3,15),(1,4,16),(1,5,13),(1,6,14),(1,7,12),(1,8,15),(1,9,17),(1,10,16),
(2,1,12),(2,2,8), (2,3,11),(2,4,13),(2,5,9), (2,6,12),(2,7,11),(2,8,10),(2,9,14),(2,10,13),
(3,1,10),(3,2,5), (3,3,10),(3,4,10),(3,5,10),(3,6,10),(3,7,10),(3,8,10),(3,9,10),(3,10,5),
(4,1,18),(4,2,16),(4,3,17),(4,4,19),(4,5,15),(4,6,18),(4,7,16),(4,8,17),(4,9,18),(4,10,19),
(5,1,7), (5,2,6), (5,3,8), (5,4,9), (5,5,10),(5,6,7), (5,7,8), (5,8,9), (5,9,11),(5,10,6),
(6,1,13),(6,2,9), (6,3,12),(6,4,8), (6,5,11),(6,6,14),(6,7,7), (6,8,12),(6,9,13),(6,10,10),
(7,1,15),(7,2,11),(7,3,12),(7,4,17),(7,5,10),(7,6,16),(7,7,15),(7,8,9), (7,9,18),(7,10,12),
(8,1,9), (8,2,7), (8,3,11),(8,4,10),(8,5,8), (8,6,12),(8,7,10),(8,8,6), (8,9,13),(8,10,9);
