CREATE OR REPLACE VIEW vw_tasas_departamento_anio AS
WITH base AS (
    SELECT
        d.departamento,
        f.anio,
        SUM(f.defunciones) AS defunciones,
        SUM(f.poblacion)   AS poblacion
    FROM fact_mortalidad f
    JOIN dim_departamento d USING (departamento_id)
    GROUP BY d.departamento, f.anio
),
tasas AS (
    SELECT
        departamento,
        anio,
        defunciones,
        poblacion,
        ROUND(defunciones::numeric / poblacion * 100000, 2) AS tasa_x100k,
        ROUND(
            SUM(defunciones) OVER (PARTITION BY anio)::numeric
            / SUM(poblacion) OVER (PARTITION BY anio) * 100000, 2
        ) AS tasa_nacional_x100k
    FROM base
)
SELECT
    departamento,
    anio,
    defunciones,
    poblacion,
    tasa_x100k,
    tasa_nacional_x100k,
    ROUND(tasa_x100k / tasa_nacional_x100k, 2) AS ratio_vs_nacional,
    RANK() OVER (PARTITION BY anio ORDER BY tasa_x100k DESC) AS ranking_anio,
    ROUND(
        (tasa_x100k - LAG(tasa_x100k) OVER (PARTITION BY departamento ORDER BY anio))
        / NULLIF(LAG(tasa_x100k) OVER (PARTITION BY departamento ORDER BY anio), 0) * 100, 1
    ) AS var_pct_vs_anio_anterior,
    (tasa_x100k / tasa_nacional_x100k) < 0.6 AS posible_subregistro
FROM tasas;