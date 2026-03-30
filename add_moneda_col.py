import sqlite3

conn = sqlite3.connect('calculadora.db')

# Ver schema actual
cols = [r[1] for r in conn.execute("PRAGMA table_info(DATOS_RENTA_FIJA)").fetchall()]
print("Columnas actuales:", cols)

# Agregar columna moneda si no existe
if 'moneda' not in cols:
    conn.execute("ALTER TABLE DATOS_RENTA_FIJA ADD COLUMN moneda INTEGER")
    print("Columna 'moneda' agregada.")
else:
    print("Columna 'moneda' ya existe.")

# Poblar: USD → moneda=2, ARS (Lecaps S__) → moneda=80
# Bonos soberanos USD
usd_tickers = ['AL29D', 'AL30D']
for t in usd_tickers:
    conn.execute("UPDATE DATOS_RENTA_FIJA SET moneda = 2 WHERE ticker = ?", (t,))

# Lecaps y bonos en pesos
ars_tickers = ['S17A6','S30A6','S29Y6','S31L6','S31G6','S30O6','S30N6','S15Y6','S30S6']
for t in ars_tickers:
    conn.execute("UPDATE DATOS_RENTA_FIJA SET moneda = 80 WHERE ticker = ?", (t,))

conn.commit()

# Verificar
rows = conn.execute("SELECT ticker, moneda, valor_nominal FROM DATOS_RENTA_FIJA ORDER BY moneda, ticker").fetchall()
print("\nDATOS_RENTA_FIJA actualizado:")
for r in rows:
    print(r)

conn.close()
