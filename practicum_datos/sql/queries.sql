-- P1: Ratio estudiantes/docente por provincia (2023-2024)
SELECT u.provincia,
       SUM(f.total_estudiantes) AS estudiantes,
       SUM(f.total_docentes)    AS docentes,
       ROUND(SUM(f.total_estudiantes)::numeric / NULLIF(SUM(f.total_docentes),0),1) AS ratio
FROM fact_matricula f
JOIN dim_institucion i USING (cod_amie)
JOIN dim_ubicacion   u USING (id_ubicacion)
WHERE f.anio_lectivo = '2023-2024'
GROUP BY u.provincia
ORDER BY ratio DESC;

-- P2: Brecha de género por nivel educativo (2023-2024)
SELECT i.nivel_educacion,
       SUM(f.estudiantes_f) AS mujeres,
       SUM(f.estudiantes_m) AS hombres,
       SUM(f.total_estudiantes) AS total,
       ROUND(100.0*SUM(f.estudiantes_f)/NULLIF(SUM(f.total_estudiantes),0),1) AS pct_mujeres
FROM fact_matricula f
JOIN dim_institucion i USING (cod_amie)
WHERE f.anio_lectivo = '2023-2024'
GROUP BY i.nivel_educacion
ORDER BY pct_mujeres;

-- P3: Evolución matrícula Loja 2015-2024
SELECT f.anio_lectivo,
       COUNT(DISTINCT f.cod_amie) AS instituciones,
       SUM(f.total_estudiantes)   AS estudiantes
FROM fact_matricula f
JOIN dim_institucion i USING (cod_amie)
JOIN dim_ubicacion   u USING (id_ubicacion)
WHERE u.provincia = 'LOJA' AND f.anio_lectivo >= '2015-2016'
GROUP BY f.anio_lectivo
ORDER BY 1;