-- Precio relativo por cadena, enero-marzo de 2026, sin controlar marca
WITH ok AS (
    SELECT * FROM canasta
    WHERE NOT es_sospechoso AND mes <= 3 AND anio = 2026
),
med AS (
    SELECT canasta, presentacion, periodo,
           percentile_cont(0.5) WITHIN GROUP (ORDER BY precio) AS mediana
    FROM ok
    GROUP BY canasta, presentacion, periodo
),
rel AS (
    SELECT ok.cadena_comercial, ok.canasta, ok.nombre_comercial,
           ok.precio / med.mediana AS rel
    FROM ok
    JOIN med USING (canasta, presentacion, periodo)
),
por_producto AS (
    SELECT cadena_comercial, canasta,
           percentile_cont(0.5) WITHIN GROUP (ORDER BY rel) AS rel_producto
    FROM rel
    GROUP BY cadena_comercial, canasta
),
cadena AS (
    SELECT cadena_comercial, avg(rel_producto) AS indice, count(*) AS productos
    FROM por_producto
    GROUP BY cadena_comercial
),
tiendas AS (
    SELECT cadena_comercial, count(DISTINCT nombre_comercial) AS tiendas
    FROM rel
    GROUP BY cadena_comercial
)
SELECT cadena_comercial,
       round(((indice - 1) * 100)::numeric, 1) AS vs_sin_marca,
       productos, tiendas
FROM cadena
JOIN tiendas USING (cadena_comercial)
WHERE tiendas >= 5 AND productos >= 20
ORDER BY vs_sin_marca;