import sqlite3
conn = sqlite3.connect('calculadora.db')
conn.execute("INSERT OR REPLACE INTO HISTORICO_TC (moneda, fecha, cotizacion_cierre) VALUES (2, '2026-03-26', 1401.28)")
conn.commit()
print("TC 26/03/2026 insertado: USD MEP = 1401.28")
for r in conn.execute("SELECT moneda, fecha, cotizacion_cierre FROM HISTORICO_TC ORDER BY fecha").fetchall():
    print(r)
conn.close()
