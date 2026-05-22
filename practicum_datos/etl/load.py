"""Carga de las tres tablas en PostgreSQL."""
from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine, text


def crear_engine(pg_url):
    return create_engine(pg_url, echo=False)


def ejecutar_ddl(engine, ddl_path):
    sql = Path(ddl_path).read_text(encoding="utf-8")
    with engine.begin() as conn:
        for s in sql.split(";"):
            if s.strip():
                conn.execute(text(s))
    print(f"[load] DDL ejecutado")


def cargar_tablas(engine, dim_ub, dim_inst, fact):
    dim_ub.to_sql("dim_ubicacion", engine, if_exists="append", index=False, method="multi", chunksize=1000)
    print(f"[load] dim_ubicacion: {len(dim_ub):,} filas")
    dim_inst.to_sql("dim_institucion", engine, if_exists="append", index=False, method="multi", chunksize=1000)
    print(f"[load] dim_institucion: {len(dim_inst):,} filas")
    fact.to_sql("fact_matricula", engine, if_exists="append", index=False, method="multi", chunksize=1000)
    print(f"[load] fact_matricula: {len(fact):,} filas")


def verificar_carga(engine):
    with engine.connect() as conn:
        for t in ["dim_ubicacion", "dim_institucion", "fact_matricula"]:
            n = conn.execute(text(f"SELECT COUNT(*) FROM {t}")).scalar()
            print(f"[load] {t}: {n:,}")