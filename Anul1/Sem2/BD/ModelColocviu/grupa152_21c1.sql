select * from clienti;
select * from comenzi;
select * from produs_comanda;
select * from recenzie_produs;
select * from produse_alimentare;
select* from meniu;

-- ex1
select com.id_comanda, clt.id_client, data, clt.nume, prd.nume, prd.pret
from clienti clt left join comenzi com on clt.id_client = com.id_client
                 left join produs_comanda prd_com on com.id_comanda = prd_com.id_comanda
                 left join produse_alimentare prd on prd_com.id_produs = prd.id_produs
order by com.id_comanda, prd.pret desc;

-- R:
SELECT c.ID_COMANDA, cl.ID_CLIENT, c.DATA, cl.NUME, p.NUME, p.PRET
FROM COMENZI c right JOIN CLIENTI cl ON c.ID_CLIENT = cl.ID_CLIENT
left JOIN PRODUS_COMANDA pc ON c.ID_COMANDA = pc.ID_COMANDA
left JOIN PRODUSE_ALIMENTARE p ON pc.ID_PRODUS = p.ID_PRODUS
ORDER BY c.ID_COMANDA asc, p.PRET DESC;

-- ex2
select com.id_comanda, data, ora, pret_total, (select sum(cantitate)
                                               from produs_comanda prd_com
                                               where prd_com.id_comanda = com.id_comanda) "TOTAL PRODUSE"
from comenzi com
where (select sum(cantitate)
       from produs_comanda prd_com
       where prd_com.id_comanda = com.id_comanda) >= 2;

-- R:
SELECT c.ID_COMANDA, c.DATA, c.ORA, c.PRET_TOTAL,
nr_prod.NUMAR_PRODUSE
FROM COMENZI c JOIN
(SELECT ID_COMANDA, count(ID_PRODUS) AS NUMAR_PRODUSE
FROM PRODUS_COMANDA
GROUP BY ID_COMANDA) nr_prod ON c.ID_COMANDA = nr_prod.ID_COMANDA
WHERE nr_prod.NUMAR_PRODUSE >= 2;

-- ex3
with counts as (select count(pret_total) C
                from comenzi
                group by id_client),
     mxp as (select max(C)
             from counts),
     id_clt as (select id_client
                from clienti
                where (select count(pret_total)
                       from comenzi
                       where id_client = clienti.id_client) = (select * from mxp)),
     com_1 as (select comenzi.id_comanda
               from comenzi join produs_comanda on comenzi.id_comanda = produs_comanda.id_comanda
               where cantitate = 1
               group by comenzi.id_comanda
               having count(comenzi.id_comanda) = 1),
     summ as (select sum(pret_total)
              from comenzi
              where id_comanda in (select * from com_1))
select id_client, nume, (select * from summ) "SUMA"
from clienti
where id_client in (select * from id_clt);

-- R:
-- subcerere pentru a afla numarul de comenzi pentru fiecare client
WITH ComenziPeClient AS (
SELECT ID_CLIENT, COUNT(DISTINCT ID_COMANDA) AS
NR_COMENZI
FROM COMENZI
GROUP BY ID_CLIENT
),

-- identificam clientul cu cele mai multe comenzi
ClientMaxComenzi AS (
SELECT ID_CLIENT
FROM ComenziPeClient
WHERE NR_COMENZI = (
SELECT MAX(NR_COMENZI)
FROM ComenziPeClient
)
),
-- selectam comenzile acelui client care au exact un singur produs
ComenziCuUnSingurProdus AS (
SELECT c.ID_COMANDA, c.ID_CLIENT, c.PRET_TOTAL
FROM COMENZI c JOIN ClientMaxComenzi cmc ON c.ID_CLIENT =
cmc.ID_CLIENT
JOIN PRODUS_COMANDA pc ON c.ID_COMANDA =
pc.ID_COMANDA
GROUP BY c.ID_COMANDA, c.ID_CLIENT, c.PRET_TOTAL
HAVING COUNT(pc.ID_PRODUS) = 1
)

-- agregam totalul comenzilor pentru acel client
SELECT cl.ID_CLIENT, cl.NUME, cl.PRENUME, SUM(cup.PRET_TOTAL)
AS SUMA_TOTALA
FROM ComenziCuUnSingurProdus cup JOIN CLIENTI cl ON cl.ID_CLIENT
= cup.ID_CLIENT
GROUP BY cl.ID_CLIENT, cl.NUME, cl.PRENUME;

-- ex4
with cltmnu as (select distinct clt.nume, mnu.titlu
                from clienti clt join comenzi com on clt.id_client = com.id_client
                                join produs_comanda prd_com on com.id_comanda = prd_com.id_comanda
                                join produse_alimentare prd on prd_com.id_produs = prd.id_produs
                                join meniu mnu on prd.id_meniu = mnu.id_meniu),
     cltmnu_select as (select nume
                       from cltmnu
                       where upper(titlu) = upper('Mic Dejun Clasic')),
     cltmnu_deselect as (select nume
                         from cltmnu
                         where upper(titlu) != upper('Mic Dejun Clasic'))
--select * from cltmnu;
select * from cltmnu_select
Minus
select * from cltmnu_deselect;

-- R:
-- Clientii care au comandat produse din meniul 'Mic Dejun Clasic'
SELECT DISTINCT c.ID_CLIENT
FROM COMENZI c JOIN PRODUS_COMANDA pc ON c.ID_COMANDA =
pc.ID_COMANDA
JOIN PRODUSE_ALIMENTARE p ON pc.ID_PRODUS =
p.ID_PRODUS
WHERE p.ID_MENIU = (SELECT ID_MENIU
FROM MENIU
WHERE UPPER(TITLU) = 'MIC DEJUN CLASIC'
)
MINUS
-- Clientii care au comandat produse din alte meniuri
SELECT DISTINCT c.ID_CLIENT
FROM COMENZI c
JOIN PRODUS_COMANDA pc ON c.ID_COMANDA = pc.ID_COMANDA
JOIN PRODUSE_ALIMENTARE p ON pc.ID_PRODUS = p.ID_PRODUS
WHERE p.ID_MENIU != (SELECT ID_MENIU
FROM MENIU
WHERE UPPER(TITLU) = 'MIC DEJUN CLASIC'
);

-- ex5
CREATE TABLE COMENZI_CLIENTI_PREMIUM (
id_comanda NUMBER,
data DATE,
ora VARCHAR2(8),
pret_total NUMBER(7,2),
id_client NUMBER,
nume_client VARCHAR2(50),
prenume_client VARCHAR2(50),
nume_produs VARCHAR2(100)
);

INSERT INTO COMENZI_CLIENTI_PREMIUM (
id_comanda, data, ora, pret_total,
id_client, nume_client, prenume_client,
nume_produs
)
SELECT c.ID_COMANDA, c.DATA, c.ORA, c.PRET_TOTAL,
cl.ID_CLIENT, cl.NUME, cl.PRENUME,
pa.NUME
FROM (
SELECT ID_COMANDA
FROM COMENZI
ORDER BY PRET_TOTAL DESC
FETCH FIRST 3 ROWS ONLY
) top_comenzi
JOIN COMENZI c ON c.ID_COMANDA = top_comenzi.ID_COMANDA
JOIN CLIENTI cl ON c.ID_CLIENT = cl.ID_CLIENT
JOIN PRODUS_COMANDA pc ON c.ID_COMANDA = pc.ID_COMANDA
JOIN PRODUSE_ALIMENTARE pa ON pc.ID_PRODUS = pa.ID_PRODUS;

-- ex6
with sums as (select id_client, (select sum(pret_total)
                                 from comenzi
                                 where id_client = clienti.id_client) S
              from clienti),
     med as (select sum(pret_total) / count(pret_total)
             from comenzi),
     clt_bun as (select id_client
                 from sums
                 where S > (select * from med)),
     com_cnt as (select id_comanda, (select sum(cantitate)
                                     from produs_comanda
                                     where id_comanda = comenzi.id_comanda) Cnt
                 from comenzi),
     clt_cnt as (select clt.id_client, sum(cnt) cnt
                 from clienti clt join comenzi com on clt.id_client = com.id_client
                                  join com_cnt on com_cnt.id_comanda = com.id_comanda
                 group by clt.id_client),
     clt_mnu as (select distinct clt.id_client, count(mnu.titlu) cnt_mnu
                 from clienti clt join comenzi com on clt.id_client = com.id_client
                                  join produs_comanda prd_com on com.id_comanda = prd_com.id_comanda
                                  join produse_alimentare prd on prd_com.id_produs = prd.id_produs
                                  join meniu mnu on prd.id_meniu = mnu.id_meniu
                 group by clt.id_client),
     clt_com_1 as (select id_client
                   from comenzi
                   group by id_client
                   having count(id_comanda) = 1)
select clt.id_client, nume || ' ' || prenume "NUME", clt_cnt.cnt "CANTITATE", S "SUMA", cnt_mnu "NUMAR MENIURI"
from clienti clt join clt_cnt on clt.id_client = clt_cnt.id_client 
                 join sums on clt.id_client = sums.id_client
                 join clt_mnu on clt.id_client = clt_mnu.id_client
where clt.id_client in (select * from clt_bun)
  and clt.id_client not in (select * from clt_com_1);
  
-- R:
select id_client
from comenzi
group by id_client
having sum(pret_total) > (select round(avg(pret_total))
from comenzi
)
and count(id_comanda) >=2;

-- cererea completa
SELECT cl.ID_CLIENT, cl.NUME, cl.PRENUME,
t2.NUMAR_TOTAL_PRODUSE,
t1.SUMA_TOTALA,
t2.MENIURI_DISTINCTE
FROM
(SELECT ID_CLIENT, SUM(PRET_TOTAL) AS SUMA_TOTALA,
COUNT(*) AS NR_COMENZI
FROM COMENZI
GROUP BY ID_CLIENT
HAVING COUNT(*) >= 2
) t1
JOIN
(SELECT c.ID_CLIENT,
SUM(pc.CANTITATE) AS NUMAR_TOTAL_PRODUSE,
COUNT(DISTINCT pa.ID_MENIU) AS MENIURI_DISTINCTE
FROM COMENZI c JOIN PRODUS_COMANDA pc ON
c.ID_COMANDA = pc.ID_COMANDA
JOIN PRODUSE_ALIMENTARE pa ON pc.ID_PRODUS =
pa.ID_PRODUS
GROUP BY c.ID_CLIENT
) t2
ON t1.ID_CLIENT = t2.ID_CLIENT

JOIN CLIENTI cl ON cl.ID_CLIENT = t1.ID_CLIENT

WHERE t1.SUMA_TOTALA > (SELECT AVG(PRET_TOTAL)
FROM COMENZI
)
ORDER BY t1.SUMA_TOTALA DESC;
             













