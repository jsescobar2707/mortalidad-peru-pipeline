-- Defunciones mensuales por departamento (para la página de calidad de datos)
CREATE TABLE IF NOT EXISTS fact_defunciones_mensual (
    anio            SMALLINT NOT NULL,
    mes             SMALLINT NOT NULL CHECK (mes BETWEEN 1 AND 12),
    departamento_id INT      NOT NULL REFERENCES dim_departamento (departamento_id),
    defunciones     INT      NOT NULL,
    PRIMARY KEY (anio, mes, departamento_id)
);

CREATE OR REPLACE VIEW vw_defunciones_mensual AS
SELECT
    f.anio,
    f.mes,
    MAKE_DATE(f.anio, f.mes, 1) AS fecha,
    f.departamento_id,
    d.departamento,
    f.defunciones
FROM fact_defunciones_mensual f
JOIN dim_departamento d USING (departamento_id);

ALTER TABLE fact_defunciones_mensual OWNER TO mortalidad_user;
ALTER VIEW  vw_defunciones_mensual   OWNER TO mortalidad_user;