DROP TABLE IF EXISTS fact_matricula CASCADE;
DROP TABLE IF EXISTS dim_institucion CASCADE;
DROP TABLE IF EXISTS dim_ubicacion CASCADE;

CREATE TABLE dim_ubicacion (
    id_ubicacion    INTEGER       NOT NULL,
    provincia       VARCHAR(80)   NOT NULL,
    cod_provincia   INTEGER       NOT NULL,
    canton          VARCHAR(120)  NOT NULL,
    cod_canton      INTEGER       NOT NULL,
    parroquia       VARCHAR(120)  NOT NULL,
    zona            VARCHAR(20),
    regimen_escolar VARCHAR(40),
    CONSTRAINT pk_dim_ubicacion PRIMARY KEY (id_ubicacion)
);

CREATE TABLE dim_institucion (
    cod_amie            VARCHAR(20)   NOT NULL,
    nombre_institucion  VARCHAR(255)  NOT NULL,
    sostenimiento       VARCHAR(40),
    modalidad           VARCHAR(40),
    jornada             VARCHAR(40),
    area                VARCHAR(20),
    nivel_educacion     VARCHAR(40),
    id_ubicacion        INTEGER       NOT NULL,
    CONSTRAINT pk_dim_institucion PRIMARY KEY (cod_amie),
    CONSTRAINT fk_dim_institucion_ubicacion
        FOREIGN KEY (id_ubicacion) REFERENCES dim_ubicacion (id_ubicacion)
);

CREATE TABLE fact_matricula (
    id_matricula       INTEGER       NOT NULL,
    cod_amie           VARCHAR(20)   NOT NULL,
    anio_lectivo       VARCHAR(10)   NOT NULL,
    total_estudiantes  INTEGER       NOT NULL DEFAULT 0,
    estudiantes_f      INTEGER       NOT NULL DEFAULT 0,
    estudiantes_m      INTEGER       NOT NULL DEFAULT 0,
    total_docentes     INTEGER       NOT NULL DEFAULT 0,
    docentes_f         INTEGER       NOT NULL DEFAULT 0,
    docentes_m         INTEGER       NOT NULL DEFAULT 0,
    ratio_est_docente  NUMERIC(8,2),
    CONSTRAINT pk_fact_matricula PRIMARY KEY (id_matricula),
    CONSTRAINT uq_fact_amie_anio UNIQUE (cod_amie, anio_lectivo),
    CONSTRAINT fk_fact_matricula_institucion
        FOREIGN KEY (cod_amie) REFERENCES dim_institucion (cod_amie),
    CONSTRAINT ck_estudiantes_no_neg CHECK (total_estudiantes >= 0),
    CONSTRAINT ck_docentes_no_neg    CHECK (total_docentes    >= 0)
);