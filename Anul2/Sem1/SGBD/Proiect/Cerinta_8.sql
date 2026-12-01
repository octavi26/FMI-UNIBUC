-- Se doreste crearea unei functii care sa returneze denumirea abonamentului activ al unui
-- utilizator, identificat prin adresa de email. Functia trebuie sa interogheze baza de date
-- unificand informatiile despre utilizatori, istoricul platilor si tipurile de abonamente.
-- Daca utilizatorul nu este gasit sau nu are niciun abonament marcat ca activ, functia va
-- returna un mesaj corespunzator. De asemenea, daca dintr-o eroare de gestiune a datelor,
-- utilizatorul figureaza cu mai multe abonamente active simultan, functia trebuie sa
-- semnaleze aceasta anomalie.

create or replace function verifica_abonament_activ(p_email in varchar2) return varchar2 is
    v_rezultat ABONAMENTE.nume_abonament%type;
begin
    select a.nume_abonament
    into v_rezultat
    from UTILIZATORI u
    join ISTORIC_ACHIZITII ia on u.id_utilizator = ia.id_utilizator
    join ABONAMENTE a on ia.id_abonament = a.id_abonament
    where u.email = p_email
    and ia.este_activ = 1;

    return 'Clientul are activ abonamentul: ' || v_rezultat;

exception
    when no_data_found then
        return 'Nu exista un abonament activ pentru acest email.';
    when too_many_rows then
        return 'Eroare critica: Clientul are multiple abonamente active simultan!';
    when others then
        return 'A aparut o eroare neasteptata: ' || sqlerrm;
end;

-- EXEMPLU DE UTILIZARE

declare
    v_mesaj varchar2(200);
begin
    -- CAZ 1: Functionare normala
    dbms_output.put_line('--- TEST 1: CAZ VALID ---');
    v_mesaj := verifica_abonament_activ('maria.ionescu@email.com');
    dbms_output.put_line(v_mesaj);

    -- CAZ 2: NO_DATA_FOUND
    dbms_output.put_line(chr(10) || '--- TEST 2: NO DATA FOUND ---');
    v_mesaj := verifica_abonament_activ('email.inexistent@test.com');
    dbms_output.put_line(v_mesaj);

    -- CAZ 3: TOO_MANY_ROWS
    insert into ISTORIC_ACHIZITII (id_utilizator, id_abonament, data_inceput, data_sfarsit, este_activ)
    values (2, 1, sysdate, sysdate+30, 1);
    dbms_output.put_line(chr(10) || '--- TEST 3: TOO MANY ROWS ---');
    v_mesaj := verifica_abonament_activ('maria.ionescu@email.com');
    dbms_output.put_line(v_mesaj);

    rollback;
end;