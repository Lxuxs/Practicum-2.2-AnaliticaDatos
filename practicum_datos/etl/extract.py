"""Extracción del dataset AMIE-MINEDUC (XLSX o CSV)."""
from pathlib import Path
import pandas as pd


def extract_excel_historico(ruta):
    ruta = Path(ruta)
    if not ruta.exists():
        raise FileNotFoundError(f"No se encontró: {ruta}")
    df = pd.read_excel(ruta, sheet_name="Historico_Inicio", engine="openpyxl")
    print(f"[extract] Excel cargado: {df.shape[0]:,} filas × {df.shape[1]} columnas")
    return df


def extract_csv_anual(ruta):
    ruta = Path(ruta)
    if not ruta.exists():
        raise FileNotFoundError(f"No se encontró: {ruta}")
    df = pd.read_csv(ruta, sep=";", encoding="latin-1")
    print(f"[extract] CSV cargado: {df.shape[0]:,} filas × {df.shape[1]} columnas")
    return df


def extract(ruta):
    ruta = Path(ruta)
    if ruta.suffix.lower() in (".xlsx", ".xls"):
        return extract_excel_historico(ruta)
    elif ruta.suffix.lower() == ".csv":
        return extract_csv_anual(ruta)
    else:
        raise ValueError(f"Formato no soportado: {ruta.suffix}")