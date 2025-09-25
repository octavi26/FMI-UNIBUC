-- TEMA LB 1

--1. (2p) S? se afi?eze numele, salariul, titlul jobului, codul ?i numele
--departamentului, id-ul loca?iei, ora?ul ?i ?ara în care lucreaz? angaja?ii
--condu?i direct de „hunoldalexander” ?i care au fost angaja?i între
--01-07-1991 ?i 28-02-1999. Pe ultima coloan? se va afi?a numele
--managerului (Hunold), concatenat cu spa?iu, concatenat cu prenumele s?u
--(Alexander). Coloana o s? se numeasc? Nume si Prenume Manager.

select to_char(emp.hire_date, 'dd-mm-yyyy'), emp.last_name, emp.salary, job.job_title, emp.department_id, dep.department_name, loc.location_id, loc.city, cnt.country_name, mng.last_name || ' ' || mng.first_name "Nume si Prenume Manager"
from employees emp join employees mng on (emp.manager_id = mng.employee_id)
                   join departments dep on (emp.department_id = dep.department_id)
                   join jobs job on (emp.job_id = job.job_id)
                   join locations loc on (dep.location_id = loc.location_id)
                   join countries cnt on (loc.country_id = cnt.country_id)
where lower(mng.last_name || mng.first_name) = 'hunoldalexander'
and emp.hire_date between to_date('01-07-1991', 'dd-mm-yyyy') and to_date('28-02-1999', 'dd-mm-yyyy');

--2. (3p) S? se listeze codul departamentului, numele departamentului ?i codul
--managerului de departament. În cazul în care un departament nu are
--manager, se va afi?a pe coloana respectiv?, în output, mesajul:
--“Departamentul <department_id> nu are manager” (ex: Departamentul
--120 nu are manager). Coloana se va numi “Manageri departamente”. De
--asemenea, în cadrul aceleia?i cereri, s? se afi?eze atât departamentele care
--au angajati, cât ?i cele f?r? angaja?i. În cazul în care un departament are
--angaja?i, se va afi?a ?i codul acestor angaja?i (o coloana unde se vor afi?a
--codurile de angaja?i pentru fiecare departament în parte). Dac? un
--departament nu are angaja?i, se va afi?a pe coloana respectiv?, în output,
--mesajul: “Departamentul nu are angaja?i”. Coloana se va numi “Angajati
--departamente”. În final, se vor afi?a 4 coloane: department_id,
--department_name, Angajati departamente, Manageri departamente.
--În acest caz, fiind mai multe rânduri returnate, ata?a?i un singur print
--screen care s? cuprind? toate cele 4 coloane, dar doar ultimele 25 de înregistr?ri.

select dep.department_id, dep.department_name,
       NVL(to_char(dep.manager_id), 'Departamentul ' || TO_CHAR(dep.department_id) || ' nu are manager') "Manageri departamente",
       NVL(to_char(emp.employee_id), 'Departamentul nu are angajati') "Angajati departamente"
from departments dep left join employees emp on (dep.department_id = emp.department_id);

--3. (3p) S? se afi?eze codul ?i numele angaja?ilor, codul departamentului,
--salariul ?i codul job-ului tuturor angaja?ilor care lucreaz? în departamente
--?i al c?ror salariu ?i comision coincid cu salariul ?i comisionul unui
--angajat din Oxford (scris exact a?a).

select last_name, department_id, salary, job_id
from employees
where department_id is not null
and to_char(salary) || ' ' || to_char(commission_pct) in (select to_char(salary) || ' ' || to_char(commission_pct)
                                                          from employees emp join departments dep on (emp.department_id = dep.department_id)
                                                                             join locations loc on (dep.location_id = loc.location_id)
                                                          where initcap(loc.city) = 'Oxford'
                                                          );

--4. (4p) S? se creeze tabelele urm?toare CAMPANIE_PNU ?i
--SPONSOR_PNU

CREATE TABLE SPONSOR_ORA (
  cod_sponsor NUMBER PRIMARY KEY,
  nume VARCHAR2(100) UNIQUE NOT NULL,
  email VARCHAR2(100) UNIQUE
);

CREATE TABLE CAMPANIE_ORA (
  cod_campanie NUMBER PRIMARY KEY,
  titlu VARCHAR2(200) NOT NULL,
  data_start DATE DEFAULT SYSDATE,
  data_end DATE NOT NULL,
  valoare NUMBER,
  cod_sponsor NUMBER,
  CONSTRAINT fk_sponsor FOREIGN KEY (cod_sponsor) REFERENCES SPONSOR_ORA(cod_sponsor),
  CONSTRAINT ck_data CHECK (data_end > data_start)
);

--5. (3p) S? se insereze în baza de date urm?toarele înregistr?ri, folosind, la
--alegere, metoda implicit? sau explicit?, precizând varianta aleas?.

insert into sponsor_ora (cod_sponsor, nume, email) values (10, 'CISCO', 'cisco@gmail.com');
insert into sponsor_ora (cod_sponsor, nume, email) values (20, 'KFC', NULL);
insert into sponsor_ora (cod_sponsor, nume, email) values (30, 'ADOBE', 'adobe@adobe.com');
insert into sponsor_ora (cod_sponsor, nume, email) values (40, 'BRD', NULL);
insert into sponsor_ora (cod_sponsor, nume, email) values (50, 'VODAFONE', 'vdf@gmail.com');
insert into sponsor_ora (cod_sponsor, nume, email) values (60, 'BCR', NULL);
insert into sponsor_ora (cod_sponsor, nume, email) values (70, 'SAMSUNG', NULL);
insert into sponsor_ora (cod_sponsor, nume, email) values (80, 'IBM', 'ibm@ibm.com');
insert into sponsor_ora (cod_sponsor, nume, email) values (90, 'OMV', NULL);
insert into sponsor_ora (cod_sponsor, nume, email) values (100, 'ENEL', NULL);

select * from sponsor_ora;

insert into campanie_ora (cod_campanie, titlu, data_start, data_end, valoare, cod_sponsor) 
values (1, 'CAMP1', sysdate, TO_DATE('20-06-2025', 'DD-MM-YYYY'), 1200, 10);
insert into campanie_ora (cod_campanie, titlu, data_start, data_end, valoare, cod_sponsor) 
values (2, 'CAMP2', sysdate, TO_DATE('25-07-2025', 'DD-MM-YYYY'), 3400, 20);
insert into campanie_ora (cod_campanie, titlu, data_start, data_end, valoare, cod_sponsor) 
values (3, 'CAMP3', sysdate, TO_DATE('10-06-2025', 'DD-MM-YYYY'), NULL, 30);
insert into campanie_ora (cod_campanie, titlu, data_start, data_end, valoare, cod_sponsor) 
values (4, 'CAMP4', sysdate, TO_DATE('20-06-2025', 'DD-MM-YYYY'), NULL, 40);
insert into campanie_ora (cod_campanie, titlu, data_start, data_end, valoare, cod_sponsor) 
values (5, 'CAMP5', sysdate, TO_DATE('05-06-2025', 'DD-MM-YYYY'), 2200, 50);
insert into campanie_ora (cod_campanie, titlu, data_start, data_end, valoare, cod_sponsor) 
values (6, 'CAMP6', sysdate, TO_DATE('15-08-2025', 'DD-MM-YYYY'), NULL, 60);
insert into campanie_ora (cod_campanie, titlu, data_start, data_end, valoare, cod_sponsor) 
values (7, 'CAMP7', sysdate, TO_DATE('02-09-2025', 'DD-MM-YYYY'), 5500, 70);
insert into campanie_ora (cod_campanie, titlu, data_start, data_end, valoare, cod_sponsor) 
values (8, 'CAMP8', sysdate, TO_DATE('10-10-2025', 'DD-MM-YYYY'), NULL, 20);
insert into campanie_ora (cod_campanie, titlu, data_start, data_end, valoare, cod_sponsor) 
values (9, 'CAMP9', sysdate, TO_DATE('10-06-2025', 'DD-MM-YYYY'), 4000, 30);
insert into campanie_ora (cod_campanie, titlu, data_start, data_end, valoare, cod_sponsor) 
values (10, 'CAMP10', sysdate, TO_DATE('25-09-2025', 'DD-MM-YYYY'), 3500, NULL);

select * from campanie_ora;

--6. (2p) S? se ?tearg? campaniile care vor expira înainte de data 01-07-2024.
--Se va ad?uga un print screen cu rezultatele r?mase în urma ?tergerii, dup?
--care se vor anula modific?rile.

-- am schimbat din 2024 in 2025 ca sa existe modificari
delete from campanie_ora
where data_end < to_date('01-07-2025', 'dd-mm-yyyy');

select * from campanie_ora; 

rollback;

--7. (3p) S? se modifice valoarea tuturor campaniilor, aplicându-se o majorare
--cu 25%. Dac? o campanie nu are valoare, atunci ea este o campanie
--caritabila ?i se va completa cu textul “Campanie Caritabila”. Se va ata?a
--în document un print cu valorile modificate (output-ul dup? rulare), dup?
--care se vor anula modific?rile.

update campanie_ora
set valoare = valoare * 1.25
where valoare is not null;

              
select cod_campanie, 
       titlu, 
       case 
           when valoare is null then 'Campanie Caritabila'
           else to_char(valoare)
       end as valoare_afisata
from campanie_ora;


rollback;

--8. (3p) S? se ?tearg? sponsorul 20 din baza de date. Explica?i, în cuvinte,
--pa?ii necesari pentru rezolvarea cu succes a cerin?ei. Dup? ?tergere,
--anula?i modific?rile.

--Pentru a sterge sponsorul 20, se verifica mai intai daca are
--campanii asociate in campanie_ora. Daca are, acestea trebuie
--sterse mai intai, altfel apare eroare la stergerea sponsorului.
--Apoi se sterge sponsorul si se da rollback pentru a reveni la
--starea initiala.
delete from campanie_ora where cod_sponsor = 20;
delete from sponsor_ora where cod_sponsor = 20;

select * from campanie_ora;

rollback;

--9. (2p) ?terge?i sponsorii care nu sponsorizeaz? nicio campanie. Dup?
--?tergere, realiza?i un print screen al output-ului (SELECT * FROM
--sponsor), dup? care salva?i modific?rile.

delete from sponsor_ora
where cod_sponsor not in (select distinct cod_sponsor from campanie_ora where cod_sponsor is not null);

select * from sponsor_ora;

commit;





























