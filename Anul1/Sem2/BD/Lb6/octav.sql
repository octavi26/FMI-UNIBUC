-- LABORATOR 4 -- SAPTAMANA 7

-- 13
update emp_ora
set job_id = 'SA_REP'
where department_id = 80 and commission_pct is not null;

select * from emp_ora;

rollback;

-- 14
update emp_ora
set;

-- 15
delete from dep_ora;

rollback;
