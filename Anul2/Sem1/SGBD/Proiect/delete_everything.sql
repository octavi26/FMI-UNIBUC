DECLARE
    TYPE t_lista_nume IS TABLE OF VARCHAR2(30);
    v_tabele t_lista_nume := t_lista_nume(
        'ISTORIC_ACHIZITII', 
        'RECENZII', 
        'LISTA_URMARIRE', 
        'PROFILE', 
        'ABONAMENTE', 
        'UTILIZATORI_BACKUP',
        'UTILIZATORI',
        'PRODUSE_GENURI',
        'EPISOADE',
        'SEZOANE',
        'FILME',
        'SERIALE',
        'PRODUSE',
        'GENURI'
    );
BEGIN
    dbms_output.put_line('>>> INCEPE CURATENIA GENERALA <<<');

    -- 1. STERGE TRIGGERUL (Primul pas, ca sa nu faca backup automat)
    BEGIN
        EXECUTE IMMEDIATE 'DROP TRIGGER trg_backup_utilizatori';
        dbms_output.put_line('- Trigger sters.');
    EXCEPTION 
        WHEN OTHERS THEN NULL; -- Daca nu exista, ignoram eroarea
    END;

    -- 2. STERGE PACHETUL
    BEGIN
        EXECUTE IMMEDIATE 'DROP PACKAGE pkg_gestiune_inteligenta';
        dbms_output.put_line('- Pachet sters.');
    EXCEPTION 
        WHEN OTHERS THEN NULL;
    END;

    BEGIN
        EXECUTE IMMEDIATE 'DROP PROCEDURE restaurare_din_dezastru';
        dbms_output.put_line('- Procedura stearsa.');
    EXCEPTION 
        WHEN OTHERS THEN NULL;
    END;

    FOR i IN v_tabele.FIRST .. v_tabele.LAST LOOP
        FOR t IN (SELECT table_name FROM user_tables WHERE table_name = v_tabele(i)) LOOP
            BEGIN
                EXECUTE IMMEDIATE 'DROP TABLE ' || v_tabele(i) || ' CASCADE CONSTRAINTS';
                dbms_output.put_line('- Tabel sters: ' || v_tabele(i));
            EXCEPTION
                WHEN OTHERS THEN 
                    dbms_output.put_line('! Eroare la stergere ' || v_tabele(i));
            END;
        END LOOP;
    END LOOP;

    COMMIT;
    dbms_output.put_line('>>> CURATENIE COMPLETA EFECTUATA CU SUCCES! <<<');
END;