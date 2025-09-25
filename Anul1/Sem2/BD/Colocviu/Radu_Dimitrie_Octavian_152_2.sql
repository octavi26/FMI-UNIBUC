-- Radu
-- Dimitrie Octavian
-- Grupa 152
-- Nr 2

select * from institutie;
select * from tarif_curs;
select * from student_inscriere;
select * from institutie_facilitate;
select * from inscriere;
select * from student;
select * from curs;

-- 1
select unique inst.id "Cod institutie", inst.denumire "Denumirea institutiei", std.nume || ' ' || std.prenume "Nume Student",
              curs.id "Cod curs", insc.data_inscriere "Data inscriere", tf.tarif
from student std left join student_inscriere std_insc on std.id = std_insc.id_student
                 left join inscriere insc on std_insc.id_inscriere = insc.id
                 left join curs on insc.id_curs = curs.id
                 left join institutie inst on curs.id_institutie = inst.id
                 left join tarif_curs tf on tf.id_curs = curs.id and insc.data_inscriere < tf.data_start
where tf.data_end is not null or insc.id is null;

-- 2                    
with curs_loc as (select curs.id id, ins.localitate localitate
                  from curs join institutie ins on curs.id_institutie = ins.id),
     curs_std as (select unique cl.id id_curs, std.id id_student
                  from curs_loc cl left join inscriere ins on ins.id_curs = cl.id
                                   left join student_inscriere std_ins on std_ins.id_inscriere = ins.id
                                   left join student std on std.id = std_ins.id_student
                  where std.localitate_domiciliu = cl.localitate
                  or std.id is null),
     curs_nr as (select curs_std.id_curs id_curs, count(curs_std.id_student) nr
                 from curs_std
                 group by curs_std.id_curs),
     inst_curs as (select unique ins.id id_institutie, curs.id id_curs, curs_nr.nr nr
                   from institutie ins join curs on ins.id = curs.id_institutie
                                       join curs_nr on curs_nr.id_curs = curs.id),
     inst_curs_max as (select id_institutie, max(nr) mx
                       from inst_curs
                       group by id_institutie),
     inst_curs_final as (select ic.id_institutie, ic.id_curs, icm.mx
                         from inst_curs ic join inst_curs_max icm on ic.id_institutie = icm.id_institutie
                         where icm.mx = ic.nr)
select id_institutie, denumire, id_curs, localitate, mx "Numar inscrieri"
from inst_curs_final icf join institutie ins on icf.id_institutie = ins.id;

-- 3
with inst_std as (select unique ins.id, count(std_insc.id_student) nr_std
                  from institutie ins join curs on curs.id_institutie = ins.id
                                      join inscriere insc on insc.id_curs = curs.id
                                      join student_inscriere std_insc on std_insc.id_inscriere = insc.id
                  group by ins.id),
     inst_min as (select id
                  from inst_std
                  where nr_std = (select min(nr_std)
                                  from inst_std)),
     inst_min_fac as (select id_facilitate
                      from institutie_facilitate
                      where id_institutie in (select * from inst_min)),
     inst_nrfac as (select id_institutie, count(id_facilitate) nr
                    from institutie_facilitate
                    where id_facilitate in (select * from inst_min_fac)
                    group by id_institutie)
-- select * from inst_min_fac; -- Facilitatile institutiei cu numar minim de studenti != 0
-- select * from inst_nrfac; -- Numarul de facilitati in comun cu facilitatile institutiei
                             -- cu nr minim de studenti pentru fiecare institutie
select id, denumire
from institutie ins
where (select nr from inst_nrfac where id_institutie = ins.id) = (select count(*) from inst_min_fac);

-- 4
CREATE TABLE NUMAR_FACILITATI_INSTITUTIE (
cod_institutie NUMBER,
nume_institutie VARCHAR(50),
numar_facilitati NUMBER
);

delete NUMAR_FACILITATI_INSTITUTIE;

select * from fin;
insert into NUMAR_FACILITATI_INSTITUTIE
(cod_institutie, nume_institutie, numar_facilitati)
select inst.id, inst.denumire, (select count(id_facilitate)
                                from institutie_facilitate
                                where id_institutie = inst.id)
from institutie inst;

commit;

select * from NUMAR_FACILITATI_INSTITUTIE;









