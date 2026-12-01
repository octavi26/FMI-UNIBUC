-- Echipa editoriala doreste un catalog detaliat al filmelor disponibile pe
-- platforma, organizat pe genuri, pentru a analiza distributia continutului.
-- Se cere o procedura care sa parcurga lista tuturor genurilor definite in
-- sistem. Pentru fiecare gen identificat, procedura trebuie sa caute si sa
-- listeze toate filmele asociate acelui gen (exclusiv filme, nu seriale),
-- afisand titlul, anul lansarii si durata. Daca un gen nu contine niciun film,
-- acest lucru trebuie mentionat explicit in raport.

create or replace procedure raport_catalog_filme_gen is
    cursor c_filme_by_gen (p_id_gen number) is
        select p.titlu, p.an_lansare, f.durata_minute
        from PRODUSE p
        join FILME f on p.id_produs = f.id_produs
        join PRODUSE_GENURI pg on p.id_produs = pg.id_produs
        where pg.id_gen = p_id_gen
        order by p.an_lansare desc;

    v_film c_filme_by_gen%rowtype;
begin
    dbms_output.put_line('RAPORT CATALOG FILME PE GENURI');
    dbms_output.put_line('========================================');

    for v_gen in (select id_gen, denumire from GENURI order by denumire) loop
        dbms_output.put_line(' ');
        dbms_output.put_line('Genul: ' || upper(v_gen.denumire));
        dbms_output.put_line('----------------------------------------');

        open c_filme_by_gen(v_gen.id_gen);
        loop
            fetch c_filme_by_gen into v_film;
            exit when c_filme_by_gen%notfound;

            dbms_output.put_line('   > ' || v_film.titlu ||
                                 ' (' || v_film.an_lansare || ') - ' ||
                                 v_film.durata_minute || ' min');
        end loop;

        if c_filme_by_gen%rowcount = 0 then
            dbms_output.put_line('   (Nu exista filme asociate acestui gen)');
        end if;

        close c_filme_by_gen;
    end loop;
end;

-- EXEMPLU DE UTILIZARE

begin
    raport_catalog_filme_gen;
end;