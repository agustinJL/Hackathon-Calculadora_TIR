import argparse
import sqlite3
import pandas as pd
from datetime import datetime
import os

# Importamos la función de extracción que ya tienes
from pdf_extractor import extract_iamc_prices

def update_prices(pdf_path, date_str=None, db_path='calculadora.db'):
    """
    Lee un PDF del IAMC, extrae las cotizaciones y las guarda en la tabla HISTORICO_PX.
    """
    if not os.path.exists(pdf_path):
        print(f"Error: El archivo '{pdf_path}' no existe.")
        return

    # Determinamos la fecha a usar
    if date_str:
        try:
            # Validamos que sea el formato correcto para SQLite
            datetime.strptime(date_str, '%Y-%m-%d')
            fecha = date_str
        except ValueError:
            print("Error: Formato de fecha incorrecto. Use YYYY-MM-DD (ej: 2026-03-27).")
            return
    else:
        # Por defecto usamos la fecha actual del sistema
        fecha = datetime.now().strftime('%Y-%m-%d')
        print(f"Nota: No se indicó fecha, usando fecha de hoy: {fecha}")
        
    print(f"Extrayendo cotizaciones de '{pdf_path}'...")
    
    # Leer tickers desde la base de datos para no depender de listas hardcodeadas
    conn_read = sqlite3.connect(db_path)
    tickers_en_db = conn_read.execute("SELECT DISTINCT ticker FROM DATOS_RENTA_FIJA").fetchall()
    conn_read.close()
    tickers_lista = [r[0] for r in tickers_en_db]
    
    if not tickers_lista:
        print("Advertencia: No hay tickers en DATOS_RENTA_FIJA. Usando lista por defecto del extractor.")
        tickers_lista = None
    else:
        print(f"Buscando tickers: {tickers_lista}")
    
    df_precios = extract_iamc_prices(pdf_path, tickers_lista)
    
    if df_precios.empty:
        print("No se encontraron cotizaciones para los tickers de interés en el PDF.")
        return
        
    print(f"Se encontraron {len(df_precios)} cotizaciones. Guardando en la base de datos...")
    
    # Preparar los registros para insertarlos.
    # df_precios tiene ['ticker', 'precio_mercado']
    # HISTORICO_PX requiere (ticker, fecha, cotizacion_cierre)
    records = []
    for _, row in df_precios.iterrows():
        records.append((row['ticker'], fecha, row['precio_mercado']))
        
    # Conectar y guardar
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Usamos INSERT OR REPLACE por si ya existe un registro para ese ticker y fecha
        cursor.executemany('''
            INSERT OR REPLACE INTO HISTORICO_PX (ticker, fecha, cotizacion_cierre)
            VALUES (?, ?, ?)
        ''', records)
        
        conn.commit()
        print("¡Éxito! Cotizaciones guardadas en HISTORICO_PX:")
        for r in records:
            print(f" - {r[0]}: ${r[2]:.2f} (Fecha: {r[1]})")
            
    except sqlite3.Error as e:
        print(f"Error de SQLite al guardar en la base de datos: {e}")
    except Exception as e:
        print(f"Error inesperado al guardar: {e}")
    finally:
        conn.close()

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Scrapea el Informe Diario de IAMC en PDF y guarda las cotizaciones en SQLite.")
    parser.add_argument("pdf_path", help="Ruta al archivo PDF del informe diario IAMC. Ej: informe_diario.pdf")
    parser.add_argument("--fecha", "-f", help="Fecha de la cotización en formato YYYY-MM-DD (ej: 2026-03-27). Si no se provee, asume la de hoy.", default=None)
    parser.add_argument("--db", default="calculadora.db", help="Ruta de la base de datos SQLite (por defecto: calculadora.db)")
    
    args = parser.parse_args()
    update_prices(args.pdf_path, args.fecha, args.db)
