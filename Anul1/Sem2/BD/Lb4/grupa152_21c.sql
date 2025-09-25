-- LABORATOR 3 -- SAPTAMAN 5

-- 9.
select emp.last_name "Nume Angajat", to_char(emp.hire_date, 'month YYYY') "Luna si an", emp.department_id "Departament Angajay",
        gates.last_name "Nume Gates", gates.department_id "Departament Gates",
        case when emp.commission_pct is null then 'Nu castiga comision'
             else to_char(emp.commission_pct)
        end "Comision Angajat"
from employees emp join employees gates on (emp.department_id = gates.department_id)
where initcap(gates.last_name) = 'Gates' and
      initcap(emp.last_name) != 'Gates' and
      lower(emp.last_name) like ('%a%')
order by lower(emp.last_name);

-- 10
select emp.last_name, job_title, city, country_name
from employees emp join employees king on (emp.manager_id = king.employee_id)
                   join departments dep on (emp.department_id = dep.department_id)
                   join jobs job on (emp.job_id = job.job_id)
                   join locations loc on (dep.location_id = loc.location_id)
                   join countries co on (loc.country_id = co.country_id)
where initcap(king.last_name) = 'King';


-- 1
select id_utilizator, nume, id_postare, continut
from utilizatori left join postari on id_utilizator = id_user
order by data_postarii desc nulls last;

-- 2
select id_utilizator, nume, continut, to_char(data_postarii, 'dd.mm.yyyy') "DATA"
from utilizatori join postari on (id_utilizator = id_user)
                 join prieteni on id_utilizator = id_user2 
where to_char(data_postarii, 'mm.yyyy') = '03.2024' and
      id_user1 = 1 and
      id_user2 in (select id_user1
                   from prieteni
                   where id_user2 = 1);











