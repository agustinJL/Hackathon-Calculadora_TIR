import sqlite3

def setup_database(db_path='calculadora.db'):
    """
    Crea las 4 tablas con sus llaves primarias compuestas para la calculadora de bonos.
    """
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # 1. FLUJOS_RENTA_FIJA
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS FLUJOS_RENTA_FIJA (
            ticker TEXT,
            fecha TEXT,
            flujo_fondos REAL,
            moneda INTEGER,
            PRIMARY KEY (ticker, fecha, moneda)
        )
    ''')

    # 2. HISTORICO_TC
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS HISTORICO_TC (
            moneda INTEGER,
            fecha TEXT,
            cotizacion_cierre REAL,
            PRIMARY KEY (moneda, fecha)
        )
    ''')

    # 3. HISTORICO_PX
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS HISTORICO_PX (
            ticker TEXT,
            fecha TEXT,
            moneda INTEGER,
            cotizacion_cierre REAL,
            PRIMARY KEY (ticker, fecha)
        )
    ''')

    # 4. DATOS_RENTA_FIJA
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS DATOS_RENTA_FIJA (
            ticker TEXT,
            fecha_emision TEXT,
            valor_nominal REAL,
            moneda INTEGER,
            PRIMARY KEY (ticker, fecha_emision)
        )
    ''')

    conn.commit()
    conn.close()

if __name__ == '__main__':
    setup_database()
