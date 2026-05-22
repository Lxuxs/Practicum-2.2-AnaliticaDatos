"""Orquestador ETL: Extract → Transform → Load."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import config
from etl.extract import extract
from etl.transform import transform
from etl.load import crear_engine, ejecutar_ddl, cargar_tablas, verificar_carga


def run():
    print("=" * 60)
    print("ETL · AMIE-MINEDUC → PostgreSQL")
    print("=" * 60)

    print("\n>>> EXTRACT")
    df = extract(config.DATA_PATH)

    print("\n>>> TRANSFORM")
    dim_ub, dim_inst, fact = transform(df)

    print("\n>>> LOAD")
    engine = crear_engine(config.PG_URL)
    ejecutar_ddl(engine, Path(config.SQL_DIR) / "create_tables.sql")
    cargar_tablas(engine, dim_ub, dim_inst, fact)
    verificar_carga(engine)

    print("\n" + "=" * 60)
    print("ETL completado.")
    print("=" * 60)


if __name__ == "__main__":
    run()