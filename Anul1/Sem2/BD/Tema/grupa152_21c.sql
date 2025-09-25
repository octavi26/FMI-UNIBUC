-- LABORATOR 8 -- TEMA

-- Ex 1 c)
select e.first_name || ' ' || e.last_name as employee_name, e.salary, e.department_id, d.department_name, dept_stats.avg_salary, dept_stats.num_employees
from employees e join (select department_id, avg(salary) as avg_salary, count(*) as num_employees
                       from employees
                       group by department_id
                       ) dept_stats on e.department_id = dept_stats.department_id
                 join departments d on e.department_id = d.department_id
where e.salary > dept_stats.avg_salary;

-- Ex 3
select e.first_name || ' ' || e.last_name as employee_name, e.salary, e.department_id
from employees e join (select department_id, min(salary) as min_salary
                       from employees
                       group by department_id
                       ) dept_min on e.department_id = dept_min.department_id
                                  and e.salary = dept_min.min_salary;
                                  
-- Ex 5 b)
select e.employee_id, e.last_name, e.first_name, count(s.employee_id) as numar_subalterni
from employees e left join employees s on s.manager_id = e.employee_id
group by e.employee_id, e.last_name, e.first_name
order by numar_subalterni desc;

-- Ex 6
select l.location_id, l.street_address, l.city, l.state_province, l.country_id
from locations l
where l.location_id in (select d.location_id
                        from departments d
                        );



