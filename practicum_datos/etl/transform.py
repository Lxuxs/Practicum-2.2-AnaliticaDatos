"""Limpieza + construcción del modelo en estrella (3 tablas)."""
from typing import Tuple
import pandas as pd

RENAME = {
    "Anio_lectivo": "anio_lectivo", "Zona": "zona", "Provincia": "provincia",
    "Cod_Provincia": "cod_provincia", "Canton": "canton", "Cod_Canton": "cod_canton",
    "Parroquia": "parroquia", "Nombre_Institucion": "nombre_institucion",
    "AMIE": "cod_amie", "Tipo_Educacion": "nivel_educacion",
    "Sostenimiento": "sostenimiento", "Area": "area",
    "Regimen_Escolar": "regimen_escolar", "Modalidad": "modalidad", "Jornada": "jornada",
    "Docentes_Femenino": "docentes_f", "Docentes_Masculino": "docentes_m",
    "Total_Docentes": "total_docentes", "Estudiantes_Femenino": "estudiantes_f",
    "Estudiantes_Masculino": "estudiantes_m", "Total_Estudiantes": "total_estudiantes",
}
COLS_NUMERICAS = ["total_docentes", "docentes_f", "docentes_m",
                  "total_estudiantes", "estudiantes_f", "estudiantes_m"]


def renombrar_columnas(df):
    df = df.rename(columns=RENAME).copy()
    df["anio_lectivo"] = df["anio_lectivo"].astype(str).str.replace(" Inicio", "", regex=False).str.strip()
    for col in ("modalidad", "jornada"):
        if col not in df.columns:
            df[col] = None
    print(f"[transform] Columnas renombradas")
    return df


def imputar_nulos(df):
    n = df[COLS_NUMERICAS].isnull().sum().sum()
    df[COLS_NUMERICAS] = df[COLS_NUMERICAS].fillna(0).astype(int)
    print(f"[transform] Nulos imputados: {n:,}")
    return df


def eliminar_duplicados(df):
    antes = len(df)
    df = df.drop_duplicates(subset=["cod_amie", "anio_lectivo"], keep="last").copy()
    print(f"[transform] Duplicados eliminados: {antes - len(df)}")
    return df


def validar_consistencia(df):
    suma_e = df["estudiantes_f"] + df["estudiantes_m"]
    suma_d = df["docentes_f"] + df["docentes_m"]
    inc_e = (suma_e != df["total_estudiantes"]).sum()
    inc_d = (suma_d != df["total_docentes"]).sum()
    if inc_e > 0:
        df["total_estudiantes"] = suma_e
        print(f"[transform] {inc_e} totales estudiantes corregidos")
    if inc_d > 0:
        df["total_docentes"] = suma_d
        print(f"[transform] {inc_d} totales docentes corregidos")
    if inc_e == 0 and inc_d == 0:
        print("[transform] Consistencia OK")
    return df


def limpiar(df):
    df = renombrar_columnas(df)
    df = imputar_nulos(df)
    df = eliminar_duplicados(df)
    df = validar_consistencia(df)
    df["cod_amie"] = df["cod_amie"].astype(str).str.strip().str.upper()
    df["provincia"] = df["provincia"].astype(str).str.strip().str.upper()
    df["canton"] = df["canton"].astype(str).str.strip().str.upper()
    return df


def construir_dim_ubicacion(df):
    cols = ["provincia", "cod_provincia", "canton", "cod_canton",
            "parroquia", "zona", "regimen_escolar"]
    dim = df[cols].drop_duplicates().reset_index(drop=True)
    dim.insert(0, "id_ubicacion", range(1, len(dim) + 1))
    print(f"[transform] dim_ubicacion: {len(dim):,} filas")
    return dim


def construir_dim_institucion(df, dim_ub):
    cols = ["cod_amie", "anio_lectivo", "nombre_institucion", "sostenimiento",
            "modalidad", "jornada", "area", "nivel_educacion",
            "provincia", "cod_provincia", "canton", "cod_canton",
            "parroquia", "zona", "regimen_escolar"]
    dim = (df[cols].sort_values("anio_lectivo")
           .drop_duplicates(subset="cod_amie", keep="last").reset_index(drop=True))
    cols_merge = ["provincia", "cod_provincia", "canton", "cod_canton",
                  "parroquia", "zona", "regimen_escolar"]
    dim = dim.merge(dim_ub, on=cols_merge, how="left")
    if dim["id_ubicacion"].isnull().any():
        raise ValueError("Falló el merge con dim_ubicacion")
    dim = dim.drop(columns=["anio_lectivo"] + cols_merge)
    dim["id_ubicacion"] = dim["id_ubicacion"].astype(int)
    dim = dim[["cod_amie", "nombre_institucion", "sostenimiento", "modalidad",
               "jornada", "area", "nivel_educacion", "id_ubicacion"]]
    print(f"[transform] dim_institucion: {len(dim):,} filas")
    return dim


def construir_fact_matricula(df):
    cols = ["cod_amie", "anio_lectivo", "total_estudiantes", "estudiantes_f",
            "estudiantes_m", "total_docentes", "docentes_f", "docentes_m"]
    fact = df[cols].copy().reset_index(drop=True)
    # Calcular ratio_est_docente con manejo de división por cero
    fact["ratio_est_docente"] = fact.apply(
        lambda r: round(r["total_estudiantes"] / r["total_docentes"], 2)
        if r["total_docentes"] > 0 else None, axis=1)
    fact.insert(0, "id_matricula", range(1, len(fact) + 1))
    print(f"[transform] fact_matricula: {len(fact):,} filas")
    return fact


def transform(df) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    df = limpiar(df)
    dim_ub = construir_dim_ubicacion(df)
    dim_inst = construir_dim_institucion(df, dim_ub)
    fact = construir_fact_matricula(df)
    return dim_ub, dim_inst, fact