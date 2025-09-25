-- LABORATOR 3 -- SAPTAMANA 4

select last_name, job_id, salary,
    case
        when job_id = 'ST_CLERK' then salary*1.5
        else salary
    end
from employees;




--      INTERSECTIA
--      Sa se ia angajatii care lucreaza intr un departament

-- Conditia de JOIN scrisa in caluza WHERE -- Standard sql3
select employee_id, department_name, emp.department_id
from employees emp, departments dep
where emp.department_id = dep.department_id;

-- Conditia de JOIN scrisa in caluza JOIN/ON -- Exact la fel
select employee_id, department_name, emp.department_id
from employees emp JOIN departments dep
ON emp.department_id = dep.department_id;

-- Conditia de JOIN scrisa in caluza JOIN/USING -- Daca aceac oloana are acelasi nume
select employee_id, department_name, emp.department_id
from employees emp JOIN departments dep
USING (department_id);

--      EXERCITII


-- Deficit de informatie -> Punem (+) unde lipseste ceva
select employee_id, department_name, dep.department_id
from employees emp JOIN departments dep
ON emp.department_id (+) = dep.department_id;

-- Deficit de informatie -> Punem RIGHT/LEFT unde lipseste ceva
select employee_id, department_name, dep.department_id
from employees emp RIGHT JOIN departments dep
ON emp.department_id = dep.department_id;

select jobs.job_id, job_title, department_name
from jobs join employees on jobs.job_id = employees.job_id
          join departments on employees.department_id = departments.department_id
where employees.department_id = 30;

select last_name, department_name, location_id
from employees emp JOIN departments dep ON emp.department_id = dep.department_id
where commission_pct is not null;

select last_name, job_title, department_name
from employees e JOIN jobs j        on e.job_id = j.job_id
                 JOIN departments d on e.department_id = d.department_id
                 JOIN locations l   on d.location_id = l.location_id
where lower(city) = 'oxford';

select emp1.last_name "Nume Angajat", emp1.department_id "Codul Departamentului", emp2.last_name "Coleg de departament"
from employees emp1 JOIN employees emp2 ON emp1.department_id = emp2.department_id
where emp1.last_name < emp2.last_name;











