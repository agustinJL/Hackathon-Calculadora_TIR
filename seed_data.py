"""
seed_data.py
Popula las tablas de la base de datos con los datos de referencia:
  - FLUJOS_RENTA_FIJA: flujos de cada bono
  - DATOS_RENTA_FIJA: metadata de cada bono (ticker, fecha_emision, valor_nominal)
  - HISTORICO_TC: tipo de cambio Dólar MEP al 2026-03-27
"""
import sqlite3

DB_PATH = 'calculadora.db'

# ─────────────────────────────────────────────
# 1. DATOS DE BONOS
# Incluye Lecaps (moneda 80) y soberanos USD (moneda 2)
# ─────────────────────────────────────────────

bonos = [
    # ── LECAPS ──────────────────────────────────
    {
        "ticker": "S17A6",
        "moneda": 80,
        "valor_nominal": 1000,
        "fecha_emision": "2025-12-15",
        "flujos": [{"fecha": "2026-04-17", "flujo_fondos": 1101.3}]
    },
    {
        "ticker": "S30A6",
        "moneda": 80,
        "valor_nominal": 1000,
        "fecha_emision": "2025-09-30",
        "flujos": [{"fecha": "2026-04-30", "flujo_fondos": 1274.9}]
    },
    {
        "ticker": "S29Y6",
        "moneda": 80,
        "valor_nominal": 1000,
        "fecha_emision": "2025-05-30",
        "flujos": [{"fecha": "2026-05-29", "flujo_fondos": 1320.4}]
    },
    {
        "ticker": "S31L6",
        "moneda": 80,
        "valor_nominal": 1000,
        "fecha_emision": "2026-01-30",
        "flujos": [{"fecha": "2026-07-31", "flujo_fondos": 1176.8}]
    },
    {
        "ticker": "S31G6",
        "moneda": 80,
        "valor_nominal": 1000,
        "fecha_emision": "2025-11-10",
        "flujos": [{"fecha": "2026-08-31", "flujo_fondos": 1270.6}]
    },
    {
        "ticker": "S30O6",
        "moneda": 80,
        "valor_nominal": 1000,
        "fecha_emision": "2025-10-31",
        "flujos": [{"fecha": "2026-10-30", "flujo_fondos": 1352.8}]
    },
    {
        "ticker": "S30N6",
        "moneda": 80,
        "valor_nominal": 1000,
        "fecha_emision": "2025-12-15",
        "flujos": [{"fecha": "2026-11-30", "flujo_fondos": 1298.9}]
    },
    {
        "ticker": "S15Y6",
        "moneda": 80,
        "valor_nominal": 1000,
        "fecha_emision": "2026-03-16",
        "flujos": [{"fecha": "2026-05-15", "flujo_fondos": 1051.8}]
    },
    {
        "ticker": "S30S6",
        "moneda": 80,
        "valor_nominal": 1000,
        "fecha_emision": "2026-03-16",
        "flujos": [{"fecha": "2026-09-30", "flujo_fondos": 1175.4}]
    },
    # ── SOBERANOS USD ────────────────────────────
    {
        "ticker": "AL30D",
        "moneda": 2,
        "valor_nominal": 100,
        "fecha_emision": "2020-09-04",
        "flujos": [
            {"fecha": "2021-09-04", "flujo_fondos": 0.125},
            {"fecha": "2022-03-04", "flujo_fondos": 0.25},
            {"fecha": "2022-09-04", "flujo_fondos": 0.25},
            {"fecha": "2023-03-04", "flujo_fondos": 0.25},
            {"fecha": "2023-09-04", "flujo_fondos": 0.25},
            {"fecha": "2024-03-04", "flujo_fondos": 0.375},
            {"fecha": "2024-09-04", "flujo_fondos": 0.375},
            {"fecha": "2025-03-04", "flujo_fondos": 8.708333},
            {"fecha": "2025-09-04", "flujo_fondos": 8.677083},
            {"fecha": "2026-03-04", "flujo_fondos": 8.645833},
            {"fecha": "2026-09-04", "flujo_fondos": 8.614583},
            {"fecha": "2027-03-04", "flujo_fondos": 8.583333},
            {"fecha": "2027-09-04", "flujo_fondos": 8.552083},
            {"fecha": "2028-03-04", "flujo_fondos": 8.770833},
            {"fecha": "2028-09-04", "flujo_fondos": 8.697917},
            {"fecha": "2029-03-04", "flujo_fondos": 8.625},
            {"fecha": "2029-09-04", "flujo_fondos": 8.552083},
            {"fecha": "2030-03-04", "flujo_fondos": 8.479167},
            {"fecha": "2030-09-04", "flujo_fondos": 8.40625},
        ]
    },
    {
        "ticker": "AL29D",
        "moneda": 2,
        "valor_nominal": 100,
        "fecha_emision": "2020-09-04",
        "flujos": [
            {"fecha": "2021-07-09", "flujo_fondos": 0.847222},
            {"fecha": "2022-01-09", "flujo_fondos": 0.5},
            {"fecha": "2022-07-09", "flujo_fondos": 0.5},
            {"fecha": "2023-01-09", "flujo_fondos": 0.5},
            {"fecha": "2023-07-09", "flujo_fondos": 0.5},
            {"fecha": "2024-01-09", "flujo_fondos": 0.5},
            {"fecha": "2024-07-09", "flujo_fondos": 0.5},
            {"fecha": "2025-01-09", "flujo_fondos": 10.5},
            {"fecha": "2025-07-09", "flujo_fondos": 10.45},
            {"fecha": "2026-01-09", "flujo_fondos": 10.4},
            {"fecha": "2026-07-09", "flujo_fondos": 10.35},
            {"fecha": "2027-01-09", "flujo_fondos": 10.3},
            {"fecha": "2027-07-09", "flujo_fondos": 10.25},
            {"fecha": "2028-01-09", "flujo_fondos": 10.2},
            {"fecha": "2028-07-09", "flujo_fondos": 10.15},
            {"fecha": "2029-01-09", "flujo_fondos": 10.1},
            {"fecha": "2029-07-09", "flujo_fondos": 10.05},
        ]
    },
]

# ─────────────────────────────────────────────
# 2. TIPO DE CAMBIO
# moneda 2 = Dólar MEP, cotización al 2026-03-27
# ─────────────────────────────────────────────
TC_MEP = [
    (2, "2026-03-27", 1416.30)
]


def seed(db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    flujos_ok = 0
    datos_ok = 0

    for bono in bonos:
        ticker = bono["ticker"]
        moneda = bono["moneda"]
        valor_nominal = bono["valor_nominal"]
        fecha_emision = bono["fecha_emision"]

        # ── FLUJOS_RENTA_FIJA ──────────────────────
        for f in bono["flujos"]:
            try:
                cursor.execute(
                    "INSERT OR REPLACE INTO FLUJOS_RENTA_FIJA (ticker, fecha, flujo_fondos, moneda) VALUES (?, ?, ?, ?)",
                    (ticker, f["fecha"], f["flujo_fondos"], moneda)
                )
                flujos_ok += 1
            except sqlite3.Error as e:
                print(f"  [ERROR flujo] {ticker} {f['fecha']}: {e}")

        # ── DATOS_RENTA_FIJA ───────────────────────
        try:
            cursor.execute(
                "INSERT OR REPLACE INTO DATOS_RENTA_FIJA (ticker, fecha_emision, valor_nominal) VALUES (?, ?, ?)",
                (ticker, fecha_emision, valor_nominal)
            )
            datos_ok += 1
        except sqlite3.Error as e:
            print(f"  [ERROR datos] {ticker}: {e}")

    # ── HISTORICO_TC ───────────────────────────────
    tc_ok = 0
    for moneda, fecha, cotizacion in TC_MEP:
        try:
            cursor.execute(
                "INSERT OR REPLACE INTO HISTORICO_TC (moneda, fecha, cotizacion_cierre) VALUES (?, ?, ?)",
                (moneda, fecha, cotizacion)
            )
            tc_ok += 1
        except sqlite3.Error as e:
            print(f"  [ERROR TC] moneda={moneda} fecha={fecha}: {e}")

    conn.commit()
    conn.close()

    print(f"\n✓ FLUJOS_RENTA_FIJA : {flujos_ok} registros insertados/actualizados")
    print(f"✓ DATOS_RENTA_FIJA  : {datos_ok} registros insertados/actualizados")
    print(f"✓ HISTORICO_TC      : {tc_ok} registros insertados/actualizados")
    print("\nListo. HISTORICO_PX se carga por separado con update_prices.py + PDF IAMC.")


if __name__ == '__main__':
    seed()
