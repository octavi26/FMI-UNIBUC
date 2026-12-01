-- Departamentul de marketing doreste sa identifice utilizatorii care sunt pasionati de un anumit
-- gen cinematografic pentru a le trimite oferte personalizate. Se cere implementarea unei proceduri
-- stocate care primeste ca parametri adresa de email a unui utilizator si denumirea unui gen.
--
-- Procedura trebuie sa verifice mai intai daca genul solicitat exista in baza de date. Daca genul
-- este valid, se va executa o singura interogare complexa care uneste 5 tabele
-- (UTILIZATORI, PROFILE, LISTA_URMARIRE, PRODUSE_GENURI, GENURI) pentru a numara cate titluri din
-- acel gen se regasesc, in total, in listele de urmarire ale tuturor profilurilor asociate
-- acelui utilizator.
--
-- Pe baza rezultatului, procedura va aplica urmatoarea logica de business folosind exceptii proprii:
--    1. Daca genul nu exista in baza de date, se ridica exceptia ex_gen_inexistent.
--    2. Daca utilizatorul are mai putin de 2 titluri din acel gen salvate
-- (nu este considerat fan devotat), se ridica exceptia ex_target_neatins.
--    3. Daca totul este in regula, se afiseaza mesajul de confirmare
-- "Client eligibil pentru campania [Gen]".

create or replace procedure verifica_eligibilitate_fan(
    p_email in varchar2,
    p_nume_gen in varchar2
) is
    v_id_utilizator number;
    v_total_titluri number;

    ex_gen_inexistent exception;
    ex_target_neatins exception;

    pragma exception_init(ex_gen_inexistent, -20001);
    pragma exception_init(ex_target_neatins, -20002);
begin
    select id_utilizator into v_id_utilizator
    from UTILIZATORI
    where email = p_email;

    select count(*) into v_total_titluri
    from GENURI
    where denumire = p_nume_gen;

    if v_total_titluri = 0 then
        raise ex_gen_inexistent;
    end if;

    select count(pg.id_produs)
    into v_total_titluri
    from UTILIZATORI u
    join PROFILE pr on u.id_utilizator = pr.id_utilizator
    join LISTA_URMARIRE lu on pr.id_profil = lu.id_profil
    join PRODUSE_GENURI pg on lu.id_produs = pg.id_produs
    join GENURI g on pg.id_gen = g.id_gen
    where u.id_utilizator = v_id_utilizator
    and g.denumire = p_nume_gen;

    if v_total_titluri < 2 then
        raise ex_target_neatins;
    else
        dbms_output.put_line('VALIDAT: Clientul ' || p_email ||
                             ' este fan ' || p_nume_gen ||
                             ' (Titluri gasite: ' || v_total_titluri || ').');
    end if;

exception
    when no_data_found then
        dbms_output.put_line('EROARE STANDARD: Adresa de email ' || p_email || ' nu exista.');
    when too_many_rows then
        dbms_output.put_line('EROARE STANDARD: Date inconsistente (email duplicat).');
    when ex_gen_inexistent then
        dbms_output.put_line('AVERTISMENT: Genul "' || p_nume_gen || '" nu exista in sistem.');
    when ex_target_neatins then
        dbms_output.put_line('INFO: Clientul nu este eligibil pentru "' || p_nume_gen ||
                             '" (Are doar ' || v_total_titluri || ' titluri).');
    when others then
        dbms_output.put_line('Eroare necunoscuta: ' || sqlerrm);
end;

-- EXEMPLU DE UTILIZARE

begin
    dbms_output.put_line('--- TEST 1: NO_DATA_FOUND ---');
    verifica_eligibilitate_fan('fantom@email.com', 'Drama');

    dbms_output.put_line(chr(10) || '--- TEST 2: Exceptie Proprie 1 ---');
    verifica_eligibilitate_fan('ion.popescu@email.com', 'Manele');

    dbms_output.put_line(chr(10) || '--- TEST 3: CAZ SUCCES ---');
    verifica_eligibilitate_fan('ion.popescu@email.com', 'SF');

    dbms_output.put_line(chr(10) || '--- TEST 4: Exceptie Proprie 2 ---');
    verifica_eligibilitate_fan('andrei.radu@email.com', 'Drama');
end;