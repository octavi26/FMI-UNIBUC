-- LABORATOR 1 - SAPTAMAN - 2

-- 5. S? se listeze, cu ?i f?r? duplicate, codurile job-urilor din tabelul EMPLOYEES.

select * from employees;
SELECT DISTINCT job_id FROM employees;

-- 6. S? se afi?eze numele concatenat cu prenumele si cu job_id-ul, separate prin virgula ?i
--spatiu. Eticheta?i coloana “Detalii Angajat”.
--Obs: Operatorul de concatenare este “||”. ?irurile de caractere se specific? între apostrofuri
--(NU ghilimele, caz în care ar fi interpretate ca alias-uri).

select last_name || ' ' || first_name || ', ' || job_id "Detalii Angajat" from employees;

-- 7. S? se listeze numele ?i salariul angaja?ilor care câ?tig? mai mult de 2850.

select first_name, salary from employees where salary > 2850;

-- 8. S? se creeze o cerere pentru a afi?a numele angajatului ?i codul departamentului pentru
--angajatul având codul 104.

select first_name || ' -> ' || department_id "Angajat" from employees where employee_id = 104;

-- 9. S? se modifice cererea de la problema 7 pentru a afi?a numele ?i salariul angaja?ilor al
--c?ror salariu nu se afl? în intervalul [14000, 24000].
--Obs: Pentru testarea apartenen?ei la un domeniu de valori se poate utiliza operatorul [NOT]
--BETWEEN valoare1 AND valoare2.

--VARIANTA 1
select first_name, salary from employees where salary < 14000 OR salary > 24000;
--VARIANTA 2
select first_name, salary from employees where salary NOT BETWEEN 14000 AND 24000;

-- 10. S? se afi?eze numele, job-ul ?i data la care au început lucrul salaria?ii angaja?i între 20
--Februarie 1987 ?i 1 Mai 1989. Rezultatul va fi ordonat cresc?tor dup? data de început.

select last_name || ' ' || first_name "nume", job_id, hire_date
from employees
where hire_date between to_date('20-02-1987', 'DD-MM-YYYY') and to_date('02-05-1989', 'DD-MM-YYYY')
order by hire_date desc;

-- 11. S? se afi?eze numele salaria?ilor ?i codul departamentelor pentru toti angaja?ii din
--departamentele 10 ?i 30 în ordine alfabetic? a numelor.

SELECT last_name, department_id
FROM employees
WHERE department_id IN (10, 30)
ORDER BY last_name;

-- 12. S? se modifice cererea de la problema 11 pentru a lista numele ?i salariile angajatilor care
--câ?tig? mai mult de 1500 ?i lucreaz? în departamentul 10 sau 30. Se vor eticheta coloanele
--drept Angajat si Salariu lunar.

-- 13. Care este data curent?? Afi?a?i diferite formate ale acesteia.

select SYSDATE
from dual;

-- 14. S? se afi?eze numele ?i data angaj?rii pentru fiecare salariat care a fost angajat în 1987.
--Se cer 2 solu?ii: una în care se lucreaz? cu formatul implicit al datei ?i alta prin care se
--formateaz? data.

select last_name, hire_date from employees
where hire_date like '%87%';

select last_name, hire_date from employees
where to_char(hire_date, 'YY') = 87;

-- 15. S? se listeze numele tuturor angaja?ilor care au a treia liter? din nume ‘A’.

select last_name from employees
where upper(last_name) LIKE '__A%';

-- 16. S? se listeze numele tuturor angajatilor care au cel pu?in 2 litere ‘L’ în nume ?i lucreaz? în
--departamentul 30 sau managerul lor este 102.

select last_name from employees
where (upper(last_name) like '%L%L%' and department_id = 30) or manager_id = 102; 

-- 20. S? se afi?eze angaja?ii care au salariul între 5000 ?i 9000, iar prenumele (first_name) lor
--începe cu litera a sau m. Verificarea se va face utilizând liter? mica. De asemenea, se
--afi?eaz? doar acei angaja?i care au fost angaja?i într-un an par, iar luna lor de angajare
--coincide cu luna curent? (adic? luna în care ne afl?m în acest moment). Se vor afi?a:
--numele concatenat cu spa?iu, concatenat cu prenumele, salariul si data angaj?rii. Coloana
--pe care se afl? numele ?i prenumele se va numi Nume Complet. Rezultatele se vor ordona
--descresc?tor, în func?ie de data angaj?rii.

select first_name || ' ' || last_name "Nume COmplet", salary, hire_date from employees
where salary between 5000 and 9000
  and (lower(last_name) like 'a%' or upper(last_name) like 'm%')
  and mod(to_char(hire_date, 'YYYY'), 2) = 0
  and to_char(hire_date, 'MM') = to_char(SYSDATE, 'MM')
order by hire_date desc;

-- 21. Implementa?i query-ul care a generat urm?torul rezultat. Query-ul returneaz?, în total, 45
--de rânduri.

select last_name, salary, job_id, -to_char(hire_date, 'YYYY') + to_char(SYSDATE, 'YYYY') "Ani lucrati", to_char(hire_date, 'YYYY') "Anul angajarii" from employees
where upper(job_id) like '%CLERK'








