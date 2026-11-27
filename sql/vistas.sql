-- Se puede ejecutar varias veces: empieza borrando lo anterior.
DROP MATERIALIZED VIEW IF EXISTS mv_precio_relativo CASCADE;

-- Precio relativo de cada registro: precio / mediana de su presentación en su mes
-- (sin marca) o de su presentación y marca en su mes (con marca).
-- Es materializada: se calcula una vez y se consulta rápido.
CREATE MATERIALIZED VIEW mv_precio_relativo AS
WITH ok AS (
    SELECT * FROM canasta WHERE NOT es_sospechoso
),
med_sin AS (
    SELECT canasta, presentacion, periodo,
           percentile_cont(0.5) WITHIN GROUP (ORDER BY precio) AS med_sin
    FROM ok GROUP BY canasta, presentacion, periodo
),
med_con AS (
    SELECT canasta, presentacion, marca, periodo,
           percentile_cont(0.5) WITHIN GROUP (ORDER BY precio) AS med_con
    FROM ok GROUP BY canasta, presentacion, marca, periodo
)
SELECT ok.*,
       ok.precio / med_sin.med_sin AS rel_sin_marca,
       ok.precio / med_con.med_con AS rel_con_marca
FROM ok
JOIN med_sin USING (canasta, presentacion, periodo)
JOIN med_con USING (canasta, presentacion, marca, periodo);

CREATE INDEX ix_mv_cadena ON mv_precio_relativo (cadena_comercial);
CREATE INDEX ix_mv_estado ON mv_precio_relativo (estado);
CREATE INDEX ix_mv_periodo ON mv_precio_relativo (periodo);

-- Ranking por MES (equivale a resultados/tablas/ranking_*_mensual.csv)
CREATE VIEW v_ranking_cadena_mensual AS
WITH pp AS (
    SELECT cadena_comercial, periodo, canasta,
           percentile_cont(0.5) WITHIN GROUP (ORDER BY rel_sin_marca) AS sin_marca,
           percentile_cont(0.5) WITHIN GROUP (ORDER BY rel_con_marca) AS con_marca
    FROM mv_precio_relativo GROUP BY cadena_comercial, periodo, canasta
),
agg AS (
    SELECT cadena_comercial, periodo, avg(sin_marca) AS i_sin, avg(con_marca) AS i_con,
           count(*) AS productos
    FROM pp GROUP BY cadena_comercial, periodo
),
t AS (
    SELECT cadena_comercial, periodo, count(DISTINCT nombre_comercial) AS tiendas
    FROM mv_precio_relativo GROUP BY cadena_comercial, periodo
)
SELECT cadena_comercial, periodo,
       round(((i_sin - 1) * 100)::numeric, 1) AS vs_sin_marca,
       round(((i_con - 1) * 100)::numeric, 1) AS vs_con_marca,
       productos, tiendas
FROM agg JOIN t USING (cadena_comercial, periodo)
WHERE tiendas >= 5 AND productos >= 20;

CREATE VIEW v_ranking_estado_mensual AS
WITH pp AS (
    SELECT estado, periodo, canasta,
           percentile_cont(0.5) WITHIN GROUP (ORDER BY rel_sin_marca) AS sin_marca,
           percentile_cont(0.5) WITHIN GROUP (ORDER BY rel_con_marca) AS con_marca
    FROM mv_precio_relativo GROUP BY estado, periodo, canasta
),
agg AS (
    SELECT estado, periodo, avg(sin_marca) AS i_sin, avg(con_marca) AS i_con,
           count(*) AS productos
    FROM pp GROUP BY estado, periodo
),
t AS (
    SELECT estado, periodo, count(DISTINCT nombre_comercial) AS tiendas
    FROM mv_precio_relativo GROUP BY estado, periodo
)
SELECT estado, periodo,
       round(((i_sin - 1) * 100)::numeric, 1) AS vs_sin_marca,
       round(((i_con - 1) * 100)::numeric, 1) AS vs_con_marca,
       productos, tiendas
FROM agg JOIN t USING (estado, periodo)
WHERE tiendas >= 5 AND productos >= 20;

-- Ranking de ENERO A MARZO por año (equivale a ranking_*.csv)
CREATE VIEW v_ranking_cadena_trimestre AS
WITH pp AS (
    SELECT cadena_comercial, anio, canasta,
           percentile_cont(0.5) WITHIN GROUP (ORDER BY rel_sin_marca) AS sin_marca,
           percentile_cont(0.5) WITHIN GROUP (ORDER BY rel_con_marca) AS con_marca
    FROM mv_precio_relativo WHERE mes <= 3
    GROUP BY cadena_comercial, anio, canasta
),
agg AS (
    SELECT cadena_comercial, anio, avg(sin_marca) AS i_sin, avg(con_marca) AS i_con,
           count(*) AS productos
    FROM pp GROUP BY cadena_comercial, anio
),
t AS (
    SELECT cadena_comercial, anio, count(DISTINCT nombre_comercial) AS tiendas
    FROM mv_precio_relativo WHERE mes <= 3 GROUP BY cadena_comercial, anio
)
SELECT cadena_comercial, anio,
       round(((i_sin - 1) * 100)::numeric, 1) AS vs_sin_marca,
       round(((i_con - 1) * 100)::numeric, 1) AS vs_con_marca,
       productos, tiendas
FROM agg JOIN t USING (cadena_comercial, anio)
WHERE tiendas >= 5 AND productos >= 20;

CREATE VIEW v_ranking_estado_trimestre AS
WITH pp AS (
    SELECT estado, anio, canasta,
           percentile_cont(0.5) WITHIN GROUP (ORDER BY rel_sin_marca) AS sin_marca,
           percentile_cont(0.5) WITHIN GROUP (ORDER BY rel_con_marca) AS con_marca
    FROM mv_precio_relativo WHERE mes <= 3
    GROUP BY estado, anio, canasta
),
agg AS (
    SELECT estado, anio, avg(sin_marca) AS i_sin, avg(con_marca) AS i_con,
           count(*) AS productos
    FROM pp GROUP BY estado, anio
),
t AS (
    SELECT estado, anio, count(DISTINCT nombre_comercial) AS tiendas
    FROM mv_precio_relativo WHERE mes <= 3 GROUP BY estado, anio
)
SELECT estado, anio,
       round(((i_sin - 1) * 100)::numeric, 1) AS vs_sin_marca,
       round(((i_con - 1) * 100)::numeric, 1) AS vs_con_marca,
       productos, tiendas
FROM agg JOIN t USING (estado, anio)
WHERE tiendas >= 5 AND productos >= 20;
-- ===== Cambio de precio: misma tienda, presentación y marca =====
DROP MATERIALIZED VIEW IF EXISTS mv_precio_tienda_mes CASCADE;
DROP MATERIALIZED VIEW IF EXISTS mv_precio_tienda_q1 CASCADE;

-- Precio mediano de cada tienda, presentación y marca en cada mes
CREATE MATERIALIZED VIEW mv_precio_tienda_mes AS
SELECT nombre_comercial, canasta, presentacion, marca, periodo,
       percentile_cont(0.5) WITHIN GROUP (ORDER BY precio) AS precio
FROM canasta
WHERE NOT es_sospechoso
GROUP BY nombre_comercial, canasta, presentacion, marca, periodo;
CREATE INDEX ix_ptm_periodo ON mv_precio_tienda_mes (periodo);

-- Lo mismo, pero con todo enero-marzo de cada año
CREATE MATERIALIZED VIEW mv_precio_tienda_q1 AS
SELECT nombre_comercial, canasta, presentacion, marca, anio,
       percentile_cont(0.5) WITHIN GROUP (ORDER BY precio) AS precio
FROM canasta
WHERE NOT es_sospechoso AND mes <= 3
GROUP BY nombre_comercial, canasta, presentacion, marca, anio;
CREATE INDEX ix_ptq_anio ON mv_precio_tienda_q1 (anio);

-- Cambio entre dos meses cualesquiera: SELECT * FROM cambio_precio('2026-01', '2026-03');
CREATE OR REPLACE FUNCTION cambio_precio(p0 text, p1 text)
RETURNS TABLE (canasta text, pares bigint, mediana numeric, p25 numeric, p75 numeric)
LANGUAGE sql STABLE AS $$
    SELECT t.canasta,
           count(*),
           round((percentile_cont(0.5) WITHIN GROUP (ORDER BY t.c))::numeric, 1),
           round((percentile_cont(0.25) WITHIN GROUP (ORDER BY t.c))::numeric, 1),
           round((percentile_cont(0.75) WITHIN GROUP (ORDER BY t.c))::numeric, 1)
    FROM (SELECT a.canasta, (b.precio / a.precio - 1) * 100 AS c
          FROM mv_precio_tienda_mes a
          JOIN mv_precio_tienda_mes b
               USING (nombre_comercial, canasta, presentacion, marca)
          WHERE a.periodo = p0 AND b.periodo = p1) t
    GROUP BY t.canasta
    ORDER BY 3
$$;

-- Cambio anual de enero-marzo 2025 a enero-marzo 2026
CREATE VIEW v_cambio_anual_q1 AS
SELECT canasta,
       count(*) AS pares,
       round((percentile_cont(0.5) WITHIN GROUP (ORDER BY c))::numeric, 1) AS mediana,
       round((percentile_cont(0.25) WITHIN GROUP (ORDER BY c))::numeric, 1) AS p25,
       round((percentile_cont(0.75) WITHIN GROUP (ORDER BY c))::numeric, 1) AS p75
FROM (SELECT a.canasta, (b.precio / a.precio - 1) * 100 AS c
      FROM mv_precio_tienda_q1 a
      JOIN mv_precio_tienda_q1 b
           USING (nombre_comercial, canasta, presentacion, marca)
      WHERE a.anio = 2025 AND b.anio = 2026) t
GROUP BY canasta;