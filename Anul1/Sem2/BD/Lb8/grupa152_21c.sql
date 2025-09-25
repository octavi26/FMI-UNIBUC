-- LABORATOR 6 -- SAPTAMANA 9

select last_name, department_name, salary
from employees e join departments d on (e.department_id = d.department_id)
where commission_pct is not null
and (select commission_pct from employees where employee_id = e.manager_id) is null;
