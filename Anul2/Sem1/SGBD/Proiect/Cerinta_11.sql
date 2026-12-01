-- Pentru a asigura credibilitatea sistemului de recenzii, s-a decis limitarea posibilitatii de modificare
-- a notelor acordate anterior. Se cere implementarea unui trigger LMD la nivel de linie pe tabelul RECENZII.
-- Acesta trebuie sa permita utilizatorilor sa isi ajusteze nota doar cu o marja fina (maxim +/- 1 punct
-- fata de nota originala) pentru a corecta mici erori. Orice modificare radicala a notei (diferenta mai mare
-- de 1 punct) va fi considerata tentativa de manipulare a scorului si va fi blocata.

create or replace trigger trg_validare_modificare_nota
    before update of nota on RECENZII
    for each row
begin
    if abs(:new.nota - :old.nota) > 1 then
        raise_application_error(-20004, 'Anti-Frauda: Nota poate fi ajustata cu maxim 1 punct fata de valoarea initiala (' || :old.nota || ').');
    end if;
end;

-- EXEMPLU DE UTILIZARE

update RECENZII
set nota = 2
where id_recenzie = 1;