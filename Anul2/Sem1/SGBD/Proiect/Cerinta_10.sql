-- O problema frecventa in administrarea continutului este desincronizarea dintre
-- tabele. Se cere implementarea unui trigger la nivel de comanda (STATEMENT LEVEL)
-- care sa se declanseze dupa orice operatiune de inserare sau stergere in tabelul
-- SEZOANE. Triggerul va recalcula automat coloana 'nr_total_sezoane' din tabelul
-- SERIALE pentru a reflecta realitatea din baza de date, asigurand integritatea
-- datelor fara interventie manuala.

create or replace trigger trg_sync_sezoane
    after insert or delete on SEZOANE
begin
    update SERIALE s
    set nr_total_sezoane = (
        select COUNT(*)
        from SEZOANE sz
        where sz.id_produs = s.id_produs
    )
    where s.id_produs in (select id_produs from SEZOANE);
end;

-- EXEMPLU UTILIZARE

declare
    v_nr_vechi number;
    v_nr_nou number;
begin
    select NR_TOTAL_SEZOANE into v_nr_vechi
    from SERIALE where ID_PRODUS = 8;

    insert into SEZOANE (ID_SEZON, ID_PRODUS, NR_SEZON, DATA_APARITIE)
    values (99999, 8, 99, sysdate);

    select NR_TOTAL_SEZOANE into v_nr_nou
    from SERIALE where ID_PRODUS = 8;

    dbms_output.put_line('nr sezoane ianinte de trigger: ' || v_nr_vechi);
    dbms_output.put_line('nr sezoane dupa trigger: ' || v_nr_nou);

    rollback;
end;