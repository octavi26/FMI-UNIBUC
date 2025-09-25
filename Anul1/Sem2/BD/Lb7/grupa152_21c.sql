-- LABORATOR 5 -- SAPTAMANA 8

--11
CREATE TABLE DEPARTAMENTE_ora
      ( cod_dep number(2),
        nume varchar2(15) constraint nume_ang not null,
        cod_director number(4)
       );
       
--12
insert into departamente_ora
values(10, 'Administrativ', 100);


insert into departamente_ora
values(20, 'Proiectare', 101);


insert into departamente_ora
values(30, 'Programare');

--13
alter table departamente_ora
add constraint pkey_dep primary key(cod_dep);

--14
drop table angajati_ora

create table angajati_ora
    (cod_ang number(4) constraint pkey_ang primary key,
     nume varchar2(20) constraint nume_ang not null,
     prenume varchar2(20),
     email char(15) unique,
     data_ang date default sysdate,
     job varchar2(10),
     cod_sef number(4) constraint sef_ang references angajati_ora(cod_ang), -- cheie externa
     salariu number(8, 2) constraint salariu_ang not null,
     cod_dep number(2) constraint fk_ang_dept
                       references departamente_ora(cod_dep),
                       constraint cod_poz check(cod_dep > 0),
     comision number(2,2),
     constraint 
     );