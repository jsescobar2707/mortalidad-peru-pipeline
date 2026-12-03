CREATE TABLE IF NOT EXISTS dim_departamento (
    departamento_id SMALLSERIAL PRIMARY KEY,
    departamento    VARCHAR(60) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS dim_sexo (
    sexo_id SMALLSERIAL PRIMARY KEY,
    sexo    VARCHAR(20) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS dim_anio (
    anio SMALLINT PRIMARY KEY
);

CREATE TABLE IF NOT EXISTS fact_mortalidad (
    departamento_id SMALLINT NOT NULL REFERENCES dim_departamento (departamento_id),
    anio            SMALLINT NOT NULL REFERENCES dim_anio (anio),
    sexo_id         SMALLINT NOT NULL REFERENCES dim_sexo (sexo_id),
    defunciones     INTEGER  NOT NULL CHECK (defunciones >= 0),
    poblacion       INTEGER  NOT NULL CHECK (poblacion > 0),
    PRIMARY KEY (departamento_id, anio, sexo_id)
);

CREATE OR REPLACE VIEW vw_tasas_mortalidad AS
SELECT
    d.departamento,
    f.anio,
    s.sexo,
    f.defunciones,
    f.poblacion,
    ROUND(f.defunciones::numeric / f.poblacion * 100000, 2) AS tasa_x100k
FROM fact_mortalidad f
JOIN dim_departamento d ON d.departamento_id = f.departamento_id
JOIN dim_sexo s         ON s.sexo_id = f.sexo_id;