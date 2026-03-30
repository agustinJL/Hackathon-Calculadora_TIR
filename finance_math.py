import pandas as pd
import numpy as np
from datetime import datetime


# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────

def _parse_date(d) -> datetime:
    if isinstance(d, datetime):
        return d
    if isinstance(d, str):
        return datetime.strptime(d[:10], "%Y-%m-%d")
    # pandas Timestamp o similar
    return pd.Timestamp(d).to_pydatetime()


def detectar_frecuencia(fechas: list) -> int:
    """
    Estima la frecuencia de pagos anuales a partir de las fechas de los flujos.
    Retorna un entero: 1 (anual), 2 (semestral), 4 (trimestral), 12 (mensual),
    o 365 (diario/bullet de corto plazo).
    Si solo hay un flujo, asume bullet y devuelve 1.
    """
    if len(fechas) <= 1:
        return 1

    fechas = sorted([_parse_date(f) for f in fechas])
    intervalos_dias = [(fechas[i+1] - fechas[i]).days for i in range(len(fechas)-1)]
    promedio = np.mean(intervalos_dias)

    if promedio <= 45:
        return 12      # mensual
    elif promedio <= 100:
        return 4       # trimestral
    elif promedio <= 200:
        return 2       # semestral
    else:
        return 1       # anual


def xirr(fechas: list, cashflows: list, guess: float = 0.10, max_iter: int = 1000,
         tol: float = 1e-8) -> float:
    """
    Calcula la XIRR (TIR con fechas exactas, base Act/365) via Newton-Raphson.
    Retorna la tasa efectiva anual que hace NPV = 0.
    """
    if len(fechas) != len(cashflows):
        raise ValueError("fechas y cashflows deben tener el mismo largo")

    fechas = [_parse_date(f) for f in fechas]
    t0 = fechas[0]
    # Fracción de año para cada flujo (Act/365)
    t = [(f - t0).days / 365.0 for f in fechas]

    r = guess
    for _ in range(max_iter):
        npv = sum(cf / (1 + r) ** ti for cf, ti in zip(cashflows, t))
        dnpv = sum(-ti * cf / (1 + r) ** (ti + 1) for cf, ti in zip(cashflows, t))
        if abs(dnpv) < 1e-12:
            break
        r_new = r - npv / dnpv
        if abs(r_new - r) < tol:
            return r_new
        r = r_new

    return r  # devolver el mejor estimado aunque no haya convergido


# ─────────────────────────────────────────────────────────────────────────────
# API pública
# ─────────────────────────────────────────────────────────────────────────────

def calcular_tir(flujos_df: pd.DataFrame, precio_compra: float,
                 fecha_compra: str) -> dict:
    """
    Calcula la TIR a partir de fechas exactas (XIRR, Act/365).
    Devuelve un dict con:
      - tea: tasa efectiva anual
      - tna: tasa nominal anual (= tasa_por_periodo * freq)
      - frecuencia: capitalización por año (1, 2, 4, 12)
      - tasa_periodo: tasa periódica implícita
    """
    flujos_df = flujos_df[flujos_df['fecha'] >= fecha_compra].sort_values('fecha').copy()

    if flujos_df.empty:
        return dict(tea=0.0, tna=0.0, frecuencia=1, tasa_periodo=0.0)

    fechas = [fecha_compra] + flujos_df['fecha'].tolist()
    cashflows = [-precio_compra] + flujos_df['flujo_fondos'].tolist()

    try:
        tea = xirr(fechas, cashflows)
    except Exception:
        tea = 0.0

    freq = detectar_frecuencia(flujos_df['fecha'].tolist())
    # tasa_por_periodo equivalente: (1+TEA)^(1/freq) - 1
    tasa_periodo = (1 + tea) ** (1 / freq) - 1 if tea > -1 else 0.0
    tna = tasa_periodo * freq

    return dict(tea=tea, tna=tna, frecuencia=freq, tasa_periodo=tasa_periodo)


def calcular_costo_amortizado(tasa_periodo: float, frecuencia: int,
                               flujos_df: pd.DataFrame, fecha_valuacion: str,
                               fecha_compra: str) -> float:
    """
    Calcula el precio a costo amortizado a la fecha de valuación.
    Descuenta los flujos futuros (estrictamente posteriores a fecha_valuacion)
    con la tasa periódica implícita de compra, usando el tiempo exacto en días
    convertido a número de períodos (Act/365 / (365/freq)).
    """
    flujos_futuros = flujos_df[flujos_df['fecha'] > fecha_valuacion].sort_values('fecha').copy()

    if flujos_futuros.empty or tasa_periodo <= 0:
        return 0.0

    t_ref = _parse_date(fecha_valuacion)
    dias_por_periodo = 365.0 / frecuencia

    precio = 0.0
    for _, row in flujos_futuros.iterrows():
        t_flujo = _parse_date(row['fecha'])
        dias = (t_flujo - t_ref).days
        n_periodos = dias / dias_por_periodo
        precio += row['flujo_fondos'] / (1 + tasa_periodo) ** n_periodos

    return precio
