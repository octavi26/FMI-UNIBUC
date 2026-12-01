-- Baza de date conține informații critice despre clienți în tabelul UTILIZATORI. Ștergerea
-- accidentală a acestui tabel ar duce la pierderea iremediabilă a conturilor și istoricului.
-- Se cere implementarea unui trigger LDD la nivel de schemă care să acționeze automat înainte
-- de ștergerea (DROP) tabelului UTILIZATORI. Trigger-ul trebuie să creeze o copie de siguranță
-- numită UTILIZATORI_BACKUP care să conțină toate înregistrările existente, asigurând recuperarea
-- datelor chiar dacă tabelul original este eliminat.

create or replace trigger trg_backup_utilizatori
    before drop on schema
declare
    pragma autonomous_transaction;
begin
    if ora_dict_obj_name = 'UTILIZATORI' then

        begin
            execute immediate 'drop table UTILIZATORI_BACKUP cascade constraints';
        exception
            when others then null;
        end;

        execute immediate 'create table UTILIZATORI_BACKUP as select * from UTILIZATORI';

        dbms_output.put_line('BACKUP EXECUTAT: Datele clientilor au fost salvate in UTILIZATORI_BACKUP.');

        commit;
    end if;
end;

-- EXEMPLU DE UTILIZARE

drop table UTILIZATORI cascade constraints;
select * from UTILIZATORI_BACKUP;