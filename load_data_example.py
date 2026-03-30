import pandas as pd
import sqlite3

def cargar_flujos_desde_excel(excel_path: str, db_path: str = 'calculadora.db'):
    """
    Función de ejemplo para cargar Cashflows desde un archivo Excel a la Base de Datos SQLite.
    
    El Excel debe tener las siguientes columnas exactas:
    - ticker (Ej: 'AL30D')
    - fecha (Ej: '2025-01-09' o formato fecha de Excel)
    - flujo_fondos (Ej: 2.0)
    - moneda (Ej: 2 para Dólares, 1 para Pesos)
    """
    print(f"Leyendo archivo: {excel_path}...")
    df = pd.read_excel(excel_path)
    
    # 1. Asegurar formato de fecha como string 'YYYY-MM-DD' para SQLite
    df['fecha'] = pd.to_datetime(df['fecha']).dt.strftime('%Y-%m-%d')
    
    # 2. Conectar a la base de datos
    conn = sqlite3.connect(db_path)
    
    try:
        # 3. Insertar datos en FLUJOS_RENTA_FIJA
        # if_exists='append' agrega las filas, 'replace' borra todo primero.
        # SQLite no hará un "Upsert" automático por defecto con to_sql, sino que fallará 
        # ante filas repetidas debido a la Primary Key compuesta (ticker, fecha, moneda).
        
        df.to_sql('FLUJOS_RENTA_FIJA', conn, if_exists='append', index=False)
        print(f"Éxito: Se cargaron {len(df)} nuevos registros a FLUJOS_RENTA_FIJA.")
        
    except sqlite3.IntegrityError:
        print("Error: Algunos registros ya existen en la base de datos para esas fechas y tickers (Violación de Llave Primaria).")
    except Exception as e:
        print(f"Error inesperado: {e}")
    finally:
        conn.close()

if __name__ == '__main__':
    # ========================================================
    # SCRIPT DE PRUEBA:
    # 1. Creo un DataFrame simulado para el bono AL30D
    # 2. Lo guardo temporalmente en 'ejemplo_flujos.xlsx'
    # 3. Lo inserto en la base de datos usando la función de arriba
    # ========================================================
    print("Creando Excel de prueba 'ejemplo_flujos.xlsx'...")
    ejemplo_df = pd.DataFrame({
        'ticker': ['AL30D', 'AL30D', 'AL30D', 'AL30D'],
        'fecha': ['2023-01-09', '2023-07-09', '2024-01-09', '2024-07-09'],
        'flujo_fondos': [2.0, 2.0, 2.0, 102.0],  # Intereses y capital al final
        'moneda': [2, 2, 2, 2] # 2 = Dólares, 1 = ARS (convención arbitraria)
    })
    
    # Guardamos el archivo
    ejemplo_df.to_excel('ejemplo_flujos.xlsx', index=False)
    
    # Ejecutamos la carga
    cargar_flujos_desde_excel('ejemplo_flujos.xlsx')
