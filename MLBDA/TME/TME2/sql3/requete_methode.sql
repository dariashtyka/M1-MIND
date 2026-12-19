-- compléter l'entête 
-- ==================

-- NOM    :
-- Prénom :

-- NOM    :
-- Prénom :

-- Groupe :
-- binome :

-- ================================================

set sqlbl on

-- les requetes avec appel de methode


-- RM 1.	Quels sont le nom, le volume, la masse et le prix des pièces de base ?
prompt 'RM1'
SELECT p.nom, p.volume(), p.masse(), p.prix()
FROM LesPiecesBase p;

-- RM 2.	Quels sont le nom et la masse des pièces composites dont la masse est supérieure à 100 ?
prompt 'RM2'
SELECT p.nom, p.masse()
FROM LesPiecesCompo p
WHERE p.masse()>100;

-- RM 3.	Quelles sont les pièces composites contenant du bois ?
prompt 'RM3'
-- SELECT p.nom
-- FROM LesPiecesCompo p,
--      TABLE(p.contenance) c
-- WHERE deref(value(c).piece_concernee).mat.nom = 'bois'; -- presque correct mais il faut TREAT

-- WHERE 'bois' in (
--   SELECT m.nom
--   FROM table(value(p.contenance)) c, 
--   table(value(c).piece_concernee.mat) m
-- );
SELECT DISTINCT p.nom
FROM LesPiecesCompo p,
     TABLE(p.contenance) c
WHERE TREAT(DEREF(c.piece_concernee) AS Piece_Base).mat.nom = 'bois';

-- RM 4.	Quel est le nom des composantes de chaque pièce composite ?
prompt 'RM 4'
SELECT p.nom, COLUMN_VALUE AS composante
FROM LesPiecesCompo p,
     TABLE(p.composee_de()) ;

-- RM 5.	Quel est le nom de toutes les pièces répertoriées dans la base ?
prompt 'RM 5'
SELECT Distinct pc.nom as nom
FROM  LesPiecesCompo pc
UNION
SELECT Distinct pb.nom as nom
FROM LesPiecesBase pb;

-- RM 6.	Quel est le nom des pièces composites qui ont une canne ?
prompt 'RM 6'
SELECT p.nom
FROM LesPiecesCompo p,
     TABLE(p.contenance) c
WHERE TREAT(DEREF(c.piece_concernee) as Piece_Base).nom = 'canne';


-- RM 7.	Quel est le nom des pièces composites qui n'ont aucun clou ?
prompt 'RM 7'
SELECT DISTINCT p.nom
FROM LesPiecesCompo p,
     TABLE(p.contenance) c
WHERE NOT EXISTS (
  SELECT *
  FROM LesPiecesCompo p1,
       TABLE(p.contenance) c1
  WHERE p.nom=p1.nom and TREAT(DEREF(c1.piece_concernee) as Piece_Base).nom = 'clou'
); 


-- TREAT(DEREF(c.piece_concernee) as Piece_Base).nom <> 'clou';


-- RM 8.	(*) Quel est le nom des pièces finales ?  (i.e. celle qui n'entrent dans la fabrication d'aucune pièce)?
prompt 'RM 8'


-- RM 9.	(*) Combien de pièces de base entrent dans la composition d'une pièce donnée ?
prompt 'RM 9'
