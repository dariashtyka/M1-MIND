-- compléter l'entête 
-- ==================

-- NOM    :
-- Prénom :

-- NOM    :
-- Prénom :

-- Groupe :
-- binome :

-- ================================================ QUESTION 1 le volume, la masse et le prix ============================================
ALTER TYPE Piece_base
ADD MEMBER FUNCTION volume RETURN NUMBER
CASCADE;
/

ALTER TYPE Piece_base
ADD MEMBER FUNCTION masse RETURN NUMBER
CASCADE;
/

ALTER TYPE Piece_base
ADD MEMBER FUNCTION prix RETURN NUMBER
CASCADE;
/

-- -----------------------------VOLUME

-- CREATE OR REPLACE TYPE BODY Piece_base AS
-- 
--     MEMBER FUNCTION volume RETURN NUMBER IS
--     BEGIN
--     resultat = 0 
--     select ???
--   if value(p) is of type CUBE
-- si cube alors :
-- si sphere alors 
-- si cilyndre alors: 
-- si parallelepipede alors
--         RETURN longueur * largeur * hauteur;
--     END volume;

-- END;
-- /


CREATE OR REPLACE TYPE BODY Piece_base AS

    MEMBER FUNCTION volume RETURN NUMBER IS
    BEGIN
        RETURN 0;
    END volume;

    MEMBER FUNCTION masse RETURN NUMBER IS
        v_matiere Matiere;
    BEGIN
        SELECT DEREF(SELF.mat)
        INTO v_matiere
        FROM DUAL;

        RETURN SELF.volume() * v_matiere.masse_volumique;
    END masse;

    MEMBER FUNCTION prix RETURN NUMBER IS
        v_matiere Matiere;
    BEGIN
        SELECT DEREF(SELF.mat)
        INTO v_matiere
        FROM DUAL;

        RETURN SELF.masse() * v_matiere.prix_kilo;
    END prix;

END;
/


SELECT DBMS_METADATA.GET_DDL('TYPE', 'PIECE_BASE')
FROM DUAL;
SELECT ATTR_NAME, ATTR_TYPE_NAME
FROM USER_TYPE_ATTRS
WHERE TYPE_NAME = 'PIECE_BASE';

SELECT DBMS_METADATA.GET_DDL('TYPE', 'MATIERE')
FROM DUAL;
-- create or replace type Cube under Piece_base (
--  cote Number(10),
--  overriding member function volume return number
-- );
-- /
ALTER TYPE Cube
ADD OVERRIDING MEMBER FUNCTION volume RETURN NUMBER
CASCADE;
/
create or replace type body Cube AS
  overriding member function volume return Number is
  begin 
  return cote *cote *cote;
  end volume;
end;
/
SELECT *
FROM user_type_methods
WHERE type_name = 'CUBE';

ALTER TYPE Sphere
ADD OVERRIDING MEMBER FUNCTION volume RETURN NUMBER
CASCADE;
/
create or replace type body Sphere AS
  overriding member function volume return Number is
  begin 
  return (4 / 3) * 3.141592653589793 * POWER(rayon, 3);
  end volume;
end;
/
ALTER TYPE Cylindre
ADD OVERRIDING MEMBER FUNCTION volume RETURN NUMBER
CASCADE;
/
create or replace type body Cylindre AS
  overriding member function volume return Number is
  begin 
  return 3.141592653589793 * POWER((diametre/2), 2)*hauteur;
  end volume;
end;
/
ALTER TYPE Parallelepipede
ADD OVERRIDING MEMBER FUNCTION volume RETURN NUMBER
CASCADE;
/
create or replace type body Parallelepipede AS
  overriding member function volume return Number is
  begin 
  return profondeur * largeur * hauteur;
  end volume;
end;
/

-- ----------------------------- MASSE (VOIR EN HAUT CECI MARCHE PAS)
-- 
-- CREATE OR REPLACE TYPE BODY Piece_base AS
--     MEMBER FUNCTION masse RETURN NUMBER IS
--     Declarer les variables locales
--     v NUMBER;
--     m NUMBER;
--     BEGIN
--             v:= SELF.volume() -- ATENNTION SELF pour designer l'objet courant
--             select deref(SELF.mat).masse_volumique INTO m -- ATTENTION INTO m 
--             from dual -- piece_base p; -- 
--         RETURN  m * v;
--     END masse;
--       BEGIN
--           RETURN SELF.volume() * DEREF(SELF.mat).masse_volumique;
--       END masse;
-- END;
-- /
-- ================================================ QUESTION 2 nb_pieces_base ============================================
ALTER TYPE Piece_Composite
add member function nb_piece_base RETURN Number
CASCADE;
/
create or replace type body Piece_Composite AS
  member function nb_piece_base RETURN number is 
--   declaration du type local
  somme Number;
  begin
    select SUM(value(c).nombre) into somme
    from table(self.contenance) c; 
--       table(value(c).nombre) nb;
--      where deref(value(c)).piece_concernee <> self.nom;
    return somme;
  end nb_piece_base;
end;
/

-- ================================================ QUESTION 3 composee_de ============================================
CREATE TYPE Liste_Noms AS VARRAY(100) OF VARCHAR2(100);
/

ALTER TYPE Piece_Composite
add member function composee_de RETURN Liste_Noms
CASCADE;
/
ALTER TYPE Piece_Composite
add member function masse RETURN Number
CASCADE;
/
ALTER TYPE Piece_Composite
add member function prix RETURN Number
CASCADE;
/
create or replace type body Piece_Composite AS
  member function nb_piece_base RETURN number is 
--   declaration du type local
  somme Number;
  begin
    select SUM(value(c).nombre) into somme
    from table(self.contenance) c; 
--       table(value(c).nombre) nb;
--      where deref(value(c)).piece_concernee <> self.nom;
    return somme;
  end nb_piece_base;
  
--   MEMBER FUNCTION composee_de RETURN VARCHAR2 IS
--   BEGIN
--     RETURN NULL;
--   END composee_de;
  
  member function composee_de RETURN Liste_Noms is 
--   declaration du type local
  nom Liste_Noms;
  begin
    select deref(value(c).piece_concernee).nom bulk collect into nom
    from table(self.contenance) c; 
--       table(value(c).nombre) nb;
--      where deref(value(c)).piece_concernee <> self.nom;
    return nom;
  end composee_de;

-- ================================================ QUESTION 4 masse et prix de piece compo ============================================
  member function masse RETURN Number is 
  m Number;
  begin
    select SUM( TREAT(DEREF(VALUE(c).piece_concernee) AS Piece_base).masse()* VALUE(c).nombre) into m --ATTENTION à TREAT car value(c)/piece_concerné est PIECE et pas piece base
    from table(self.contenance) c; 
    return m;
  end masse;
  
  member function prix RETURN Number is 
  p Number;
  begin
    select SUM(   TREAT(DEREF(VALUE(c).piece_concernee) AS Piece_base).prix() * VALUE(c).nombre) into p
    from table(self.contenance) c; 
    return p;
  end prix;

end;
/
ALTER TYPE Piece_Composite
DROP MEMBER FUNCTION composee_de RETURN VARCHAR2
CASCADE;
/
SELECT TYPE_NAME, METHOD_NAME, METHOD_NO
FROM USER_TYPE_METHODS
WHERE TYPE_NAME IN ('PIECE', 'PIECE_BASE', 'PIECE_COMPOSITE')
ORDER BY TYPE_NAME, METHOD_NO;
