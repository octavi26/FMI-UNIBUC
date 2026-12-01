-- Se dorește implementarea unei funcționalități care să genereze un raport
-- complet de activitate pentru un anumit client. Raportul trebuie să prezinte
-- istoricul recent al sumelor plătite pentru abonamente (limitat la ultimele 5 tranzacții),
-- lista consolidată a tuturor titlurilor (filme sau seriale) salvate în listele
-- de urmărire de pe toate profilurile asociate contului, precum și o analiză
-- statistică a preferințelor, afișând numărul de titluri salvate pentru fiecare
-- gen în parte.

create or replace procedure raport_activitate_client(p_id_utilizator in number) is
    type t_istoric_plati is varray(5) of number(5,2);
    v_plati t_istoric_plati := t_istoric_plati();

    type t_lista_titluri is table of varchar2(150);
    v_titluri_watchlist t_lista_titluri := t_lista_titluri();

    type t_map_genuri is table of number index by varchar2(50);
    v_statistica_genuri t_map_genuri;

    v_email UTILIZATORI.email%type;
    v_idx varchar2(50);
begin
    select email into v_email
    from UTILIZATORI
    where id_utilizator = p_id_utilizator;

    dbms_output.put_line('Raport activitate pentru clientul: ' || v_email);
    dbms_output.put_line('--------------------------------------------------');

    for r in (
        select a.pret
        from ISTORIC_ACHIZITII ia
        join ABONAMENTE a on ia.id_abonament = a.id_abonament
        where ia.id_utilizator = p_id_utilizator
        order by ia.data_inceput desc
    ) loop
        if v_plati.count < 5 then
            v_plati.extend;
            v_plati(v_plati.last) := r.pret;
        end if;
    end loop;

    dbms_output.put_line('1. Istoric plati recente:');
    if v_plati.count = 0 then
        dbms_output.put_line('Nu exista plati inregistrate.');
    else
        for i in 1..v_plati.count loop
            dbms_output.put_line('   - Plata ' || i || ': ' || v_plati(i) || ' RON');
        end loop;
    end if;

    select p.titlu
    bulk collect into v_titluri_watchlist
    from PRODUSE p
    join LISTA_URMARIRE lu on p.id_produs = lu.id_produs
    join PROFILE pr on lu.id_profil = pr.id_profil
    where pr.id_utilizator = p_id_utilizator;

    dbms_output.put_line('2. Titluri in listele de urmarire:');
    if v_titluri_watchlist.count = 0 then
        dbms_output.put_line('Lista este goala.');
    else
        for i in 1..v_titluri_watchlist.count loop
            dbms_output.put_line('   - ' || v_titluri_watchlist(i));
        end loop;
    end if;

    for r in (
        select g.denumire
        from GENURI g
        join PRODUSE_GENURI pg on g.id_gen = pg.id_gen
        join LISTA_URMARIRE lu on pg.id_produs = lu.id_produs
        join PROFILE pr on lu.id_profil = pr.id_profil
        where pr.id_utilizator = p_id_utilizator
    ) loop
        if v_statistica_genuri.exists(r.denumire) then
            v_statistica_genuri(r.denumire) := v_statistica_genuri(r.denumire) + 1;
        else
            v_statistica_genuri(r.denumire) := 1;
        end if;
    end loop;

    dbms_output.put_line('3. Preferinte pe genuri:');
    if v_statistica_genuri.count = 0 then
        dbms_output.put_line('Nu exista date pentru statistica.');
    else
        v_idx := v_statistica_genuri.first;
        while v_idx is not null loop
            dbms_output.put_line('   Genul ' || v_idx || ': ' || v_statistica_genuri(v_idx) || ' titluri');
            v_idx := v_statistica_genuri.next(v_idx);
        end loop;
    end if;

exception
    when no_data_found then
        dbms_output.put_line('Clientul cu ID-ul specificat nu exista.');
    when others then
        dbms_output.put_line('A aparut o eroare: ' || sqlerrM);
end;

-- EXEMPLU DE UTILIZARE

begin
    raport_activitate_client(1);
    raport_activitate_client(3);
    raport_activitate_client(999);
end;