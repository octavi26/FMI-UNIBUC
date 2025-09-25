-- LABORATOR 8 -- SAPTAMANA 12

-- 4.

-- met1
select last_name, salary
from employees
where department_id in (select department_id
                        from employees
                        where salary = (select max(salary)
                                        from employees
                                        where department_id = 30
                                        )
                        );
                        
-- met2
select last_name, salary
from employees emp
where EXISTS (select 'exists'
              from employees
              where emp.department_id = department_id
              and salary = (select max(salary)
                            from employees
                            where department_id = 30
                            )
              );
              
-- 9.
with subord as (select employee_id, hire_date
                from employees
                where manager_id = (select employee_id
                                    from employees
                                    where lower(last_name||first_name) = 'stevenking')),
     vechime as (select employee_id
                 from subord
                 where hire_date = (select min(hire_date)
                                    from subord))
select employee_id, last_name || ' ' || first_name, hire_date
from employees
where employee_id in (select employee_id
                      from vechime);
                      
-- 12.
select 'Departamentul ' || d.department_name || ' este condus de ' || NVL(to_char(d.manager_id), 'nimeni') ||
       ' si ' || case when (select count(emmployee_id)
                            from employees
                            where department_id = d.department_id) = 0
                      then ' nu are angajati.'
                      else 'are numarul de salariati ' || (select count(emmployee_id)
                                                           from employees
                                                           where department_id = d.department_id)
                      end "Informatii Departamente"
from departments d;

-- 17
with data_emp as (select count(employee_id) count_emp
                  from employees
                  group by (to_char(hire_date, 'dd'))),
     mx as (select max(count_emp) mx
            from data_emp)
            
select last_name, to_char(hire_date, 'dd')
from employees emp
where (select mx
       from mx) = (select count(e.employee_id)
                   from employees e
                   where to_char(e.hire_date, 'dd') = to_char(emp.hire_date, 'dd'));





