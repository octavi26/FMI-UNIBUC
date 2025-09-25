-- LABORATOR 9 -- SAPTAMANA 13


-- 8
select employee_id
from works_on e
where project_id in (select project_id from project where project_manager=102)
minus
select employee_id
from works_on e
where project_id not in (select project_id from project where project_manager=102);

-- 9 a)
select employee_id
from works_on e
where (select count(project_id)
       from works_on
       where employee_id = 200
       and project_id in (select project_id from works_on where employee_id = e.employee_id))
    = (select count(project_id)
       from works_on
       where employee_id = 200);
       
-- 2. S? se listeze informa?ii despre proiectele la care au participat to?i angaja?ii care au de?inut
-- alte 2 posturi în firm?.
with ang as (select employee_id
             from job_history
             group by employee_id
             having count(job_id) >= 2),
     pr as (select project_id
            from works_on
            where employee_id in (select * from ang)
            group by project_id
            having count(employee_id) = (select count(*) from ang))
select *
from project
where project_id in (select * from pr);
       
       
       
       
       
       
       
       