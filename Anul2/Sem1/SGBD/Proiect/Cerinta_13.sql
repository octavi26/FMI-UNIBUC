-- Conducerea platformei dorește implementarea unui pachet software centralizat, numit
-- pkg_gestiune_inteligenta, care să automatizeze analiza valorii financiare a clienților.
-- Se dorește segmentarea utilizatorilor în funcție de sumele cheltuite și notificarea lor automată.

-- a) Se vor defini structuri de date complexe: un tip de înregistrare (RECORD)
-- care să funcționeze ca o "Fișă a Clientului" (stocând email-ul, totalul investit și statusul VIP)
-- și o colecție de tip tabel indexat pentru gestionarea unei liste de mesaje de notificare.

-- b) Pachetul trebuie să conțină logica analitică implementată prin funcții care să calculeze
-- totalul cheltuielilor unui utilizator (bazat pe istoricul abonamentelor) și să determine
-- statusul acestuia ("CLIENT VIP" sau "CLIENT STANDARD") pe baza unui prag financiar stabilit.

-- c) Rezultatele vor fi procesate de proceduri care compilează un raport complet afișat în consolă
-- și o procedură care populează și afișează automat lista de notificări personalizate
-- (oferind reduceri pentru VIP-uri), simulând un sistem de CRM (Customer Relationship Management).

create or replace package pkg_gestiune_inteligenta is
    type t_fisa_client is record (
        mail   varchar2(100),
        total_cheltuit number,
        status_client  varchar2(20)
    );

    type t_lista_mesaje is table of varchar2(200) index by pls_integer;

    function get_total_cheltuit(p_id_user number) return number;
    function get_status_client(p_valoare number) return varchar2;

    procedure afiseaza_raport_client(p_id_user number);
    procedure trimite_notificari(p_id_user number);
end pkg_gestiune_inteligenta;

create or replace package body pkg_gestiune_inteligenta is

    function get_total_cheltuit(p_id_user number) return number is
        v_total number := 0;
    begin
        select nvl(sum(a.pret), 0)
        into v_total
        from ISTORIC_ACHIZITII i
        join ABONAMENTE a on i.id_abonament = a.id_abonament
        where i.id_utilizator = p_id_user;

        return v_total;
    end get_total_cheltuit;

    function get_status_client(p_valoare number) return varchar2 is
    begin
        if p_valoare >= 100 then
            return 'CLIENT VIP';
        else
            return 'CLIENT STANDARD';
        end if;
    end get_status_client;

    procedure afiseaza_raport_client(p_id_user number) is
        v_fisa t_fisa_client;
    begin
        select email
        into v_fisa.mail
        from UTILIZATORI
        where id_utilizator = p_id_user;

        v_fisa.total_cheltuit := get_total_cheltuit(p_id_user);
        v_fisa.status_client := get_status_client(v_fisa.total_cheltuit);

        dbms_output.put_line('=== FISA CLIENT: ' || v_fisa.mail || ' ===');
        dbms_output.put_line('Total Investit: ' || v_fisa.total_cheltuit || ' RON');
        dbms_output.put_line('Statut: ' || v_fisa.status_client);
    end afiseaza_raport_client;

    procedure trimite_notificari(p_id_user number) is
        v_mesaje t_lista_mesaje;
        v_status varchar2(20);
        v_total number;
    begin
        v_total := get_total_cheltuit(p_id_user);
        v_status := get_status_client(v_total);

        v_mesaje(1) := 'Bine ai revenit pe platforma!';

        if v_status = 'CLIENT VIP' then
            v_mesaje(2) := 'Ai deblocat o reducere de 10% pentru loialitate.';
        else
            v_mesaje(2) := 'Cumpara mai multe abonamente pentru a deveni VIP.';
        end if;

        dbms_output.put_line('--- NOTIFICARI ---');
        for i in v_mesaje.first .. v_mesaje.last loop
            dbms_output.put_line('Mesaj ' || i || ': ' || v_mesaje(i));
        end loop;
    end trimite_notificari;

end pkg_gestiune_inteligenta;

-- EXEMPLU DE UTILIZARE

begin
    delete from istoric_achizitii where id_utilizator = 999;
    delete from istoric_achizitii where id_utilizator = 1000;
    delete from recenzii where id_profil in (select id_profil from profile where id_utilizator = 999);
    delete from lista_urmarire where id_profil in (select id_profil from profile where id_utilizator = 999);
    delete from profile where id_utilizator = 999;
    delete from abonamente where id_abonament = 999;
    delete from utilizatori where id_utilizator = 999;
    commit;

    insert into utilizatori (id_utilizator, email, parola, data_inregistrare)
    values (999, 'vip.smart@test.ro', 'pass123', sysdate);

    insert into abonamente (id_abonament, nume_abonament, pret, calitate_video)
    values (999, 'standard hd', 50, 'hd');

    insert into istoric_achizitii (id_plata, id_utilizator, id_abonament, data_inceput, data_sfarsit, este_activ)
    values (999, 999, 999, sysdate-60, sysdate-30, 1);
    insert into istoric_achizitii (id_plata, id_utilizator, id_abonament, data_inceput, data_sfarsit, este_activ)
    values (1000, 999, 999, sysdate-365, sysdate-65, 0);
    commit;

    pkg_gestiune_inteligenta.afiseaza_raport_client(1);
    pkg_gestiune_inteligenta.trimite_notificari(1);
    pkg_gestiune_inteligenta.afiseaza_raport_client(999);
    pkg_gestiune_inteligenta.trimite_notificari(999);

    delete from istoric_achizitii where id_utilizator = 999;
    delete from recenzii where id_profil in (select id_profil from profile where id_utilizator = 999);
    delete from lista_urmarire where id_profil in (select id_profil from profile where id_utilizator = 999);
    delete from profile where id_utilizator = 999;
    delete from abonamente where id_abonament = 999;
    delete from utilizatori where id_utilizator = 999;
    commit;
end;