import streamlit as st
import pandas as pd
import sqlite3
import yfinance as yf
import io
import datetime
from database import setup_database
from finance_math import calcular_tir, calcular_costo_amortizado

# Set UI
st.set_page_config(page_title="Calculadora MVP Bonos", layout="wide")

st.title("Calculadora de TIR y Costo Amortizado - Títulos Públicos")

# Initialize DB on load
@st.cache_resource
def init_db():
    setup_database('calculadora.db')
init_db()

conn = sqlite3.connect('calculadora.db', check_same_thread=False)

tab1, tab2 = st.tabs(["Batch Processing", "Explorador"])

with tab1:
    st.header("Procesamiento Batch")
    
    hoy = datetime.date.today()
    fecha_valuacion = st.date_input("Fecha de Valuación", max_value=hoy, format="DD/MM/YYYY")
    
    if fecha_valuacion > hoy:
        st.error("Error: La fecha de valuación no puede ser posterior al día de hoy.")
        st.stop()
    
    excel_file = st.file_uploader("Subir Cartera (.xlsx)", type=['xlsx'])
    st.markdown("El excel debe tener las siguientes columnas: `Ticker`, `Fecha Compra`, `Valor Nominal`, `Precio Compra`, `Saldo Contable`")
    
    if excel_file is not None and st.button("Procesar"):
        df_cartera = pd.read_excel(excel_file)
        
        # Normalizar nombres de columnas: quitar espacios y aplicar Title Case
        df_cartera.columns = [str(c).strip().title() for c in df_cartera.columns]
        
        # Validar que estén todas las columnas obligatorias
        cols_req = ['Ticker', 'Fecha Compra', 'Valor Nominal', 'Precio Compra', 'Saldo Contable']
        cols_faltantes = [c for c in cols_req if c not in df_cartera.columns]
        if cols_faltantes:
            st.error(f"El Excel no tiene las siguientes columnas requeridas: {cols_faltantes}\n\nColumnas encontradas: {list(df_cartera.columns)}")
            st.stop()
        
        resultados = []
        for idx, row in df_cartera.iterrows():
            ticker       = row['Ticker']
            fecha_compra = str(row['Fecha Compra']).split()[0]
            precio_compra= float(row['Precio Compra'])
            saldo_contable = float(row['Saldo Contable'])
            valor_nominal  = float(row['Valor Nominal'])
            
            # Obtener flujos de la DB
            df_flujos = pd.read_sql(
                f"SELECT fecha, flujo_fondos FROM FLUJOS_RENTA_FIJA WHERE ticker = '{ticker}' ORDER BY fecha",
                conn
            )
            
            # Obtener precio de mercado (Valor Razonable)
            df_px = pd.read_sql(
                f"SELECT cotizacion_cierre FROM HISTORICO_PX WHERE ticker = '{ticker}' AND fecha <= '{fecha_valuacion}' ORDER BY fecha DESC LIMIT 1",
                conn
            )
            precio_vr = float(df_px['cotizacion_cierre'].iloc[0]) if not df_px.empty else None
            
            # Si no hay precio en DB, intentar yfinance
            if precio_vr is None:
                try:
                    hist = yf.Ticker(f"{ticker}.BA").history(period="1d")
                    if not hist.empty:
                        precio_vr = float(hist['Close'].iloc[-1])
                except Exception:
                    precio_vr = None
            # ── VN base e MONEDA del instrumento (de DATOS_RENTA_FIJA) ──────────
            df_datos_bono = pd.read_sql(
                f"SELECT valor_nominal, moneda FROM DATOS_RENTA_FIJA WHERE ticker = '{ticker}'", conn
            )
            vn_base = float(df_datos_bono['valor_nominal'].iloc[0]) if not df_datos_bono.empty else 1.0
            moneda  = int(df_datos_bono['moneda'].iloc[0])          if not df_datos_bono.empty else 80

            factor_escala = valor_nominal / vn_base

            # ── Tipo de cambio a la fecha de valuación ──────────────────────────
            # Moneda 80 (ARS) → TC = 1. Otros → buscar en HISTORICO_TC.
            if moneda == 80:
                tc = 1.0
            else:
                df_tc = pd.read_sql(
                    f"SELECT cotizacion_cierre FROM HISTORICO_TC WHERE moneda = {moneda} AND fecha = '{fecha_valuacion}'",
                    conn
                )
                tc = float(df_tc['cotizacion_cierre'].iloc[0]) if not df_tc.empty else 1.0

            # Precio input es "por 1 VN" → escalar a "por VN_base" para matchear flujos
            precio_compra_scaled = precio_compra * vn_base

            # Precio_VR de DB es "por 1 VN" → escalar igual
            precio_vr_scaled = precio_vr * vn_base if precio_vr is not None else None

            # ── Cálculo de TIR ─────────────────────────────────────────────────
            tna              = None
            freq             = None
            precio_ca_scaled = None

            if not df_flujos.empty:
                res_tir = calcular_tir(df_flujos, precio_compra_scaled, fecha_compra)
                tna          = res_tir['tna']
                freq         = res_tir['frecuencia']
                tasa_periodo = res_tir['tasa_periodo']

                precio_ca_scaled = calcular_costo_amortizado(
                    tasa_periodo, freq, df_flujos, str(fecha_valuacion), fecha_compra
                )

            # Precio_CA en output: "por 1 VN", moneda de origen
            precio_ca = precio_ca_scaled / vn_base if precio_ca_scaled is not None else None

            # ── Valuaciones en ARS (aplicando TC) ──────────────────────────────
            valuacion_ca_ars = precio_ca_scaled * factor_escala * tc if precio_ca_scaled is not None else None
            valuacion_vr_ars = precio_vr_scaled * factor_escala * tc if precio_vr_scaled is not None else None
            dif_contable     = valuacion_ca_ars - saldo_contable       if valuacion_ca_ars is not None else None

            resultados.append({
                "Ticker":           ticker,
                "Fecha Compra":     fecha_compra,
                "Valor Nominal":    int(valor_nominal),
                "Precio Compra":    precio_compra,
                "Saldo Contable":   saldo_contable,
                "TIR (TNA %)":      round(tna * 100, 2)          if tna           is not None else None,
                "Capitalización":   freq,
                "TC":               round(tc, 2),
                "Precio_CA":        round(precio_ca, 6)           if precio_ca     is not None else None,
                "Precio_VR":        round(precio_vr, 6)           if precio_vr     is not None else None,
                "Valuacion_CA":     round(valuacion_ca_ars, 2)    if valuacion_ca_ars is not None else None,
                "Valuacion_VR":     round(valuacion_vr_ars, 2)    if valuacion_vr_ars is not None else None,
                "Dif_con_Conta":    round(dif_contable, 2)        if dif_contable  is not None else None,
            })
            
        df_res = pd.DataFrame(resultados)
        st.dataframe(df_res)
        
        # Download Excel
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
            df_res.to_excel(writer, index=False, sheet_name='Resultados')
        st.download_button(
            label="Descargar Resultados en Excel",
            data=output.getvalue(),
            file_name="resultados_valuacion.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )


with tab2:
    st.header("Explorador de Flujos")
    
    tickers_db = pd.read_sql("SELECT DISTINCT ticker FROM FLUJOS_RENTA_FIJA", conn)['ticker'].tolist()
    
    if not tickers_db:
        st.warning("No hay datos en la DB para explorar. Primero poblala con información de bonos.")
    else:
        sel_ticker = st.selectbox("Seleccionar Ticker", tickers_db)
        
        # Traer valor nominal de DATOS_RENTA_FIJA
        df_datos = pd.read_sql(
            f"SELECT valor_nominal, fecha_emision FROM DATOS_RENTA_FIJA WHERE ticker = '{sel_ticker}'",
            conn
        )
        if not df_datos.empty:
            vn = df_datos['valor_nominal'].iloc[0]
            fe = df_datos['fecha_emision'].iloc[0]
            col1, col2 = st.columns(2)
            col1.metric("Valor Nominal (VN)", f"{int(vn):,}")
            col2.metric("Fecha de Emisión", fe)
        
        df_flujos_sel = pd.read_sql(
            f"SELECT fecha, flujo_fondos FROM FLUJOS_RENTA_FIJA WHERE ticker = '{sel_ticker}' ORDER BY fecha",
            conn
        )
        
        if not df_flujos_sel.empty:
            st.subheader("Flujos de Fondos")
            st.dataframe(df_flujos_sel, width='content')
        else:
            st.info("Sin flujos registrados para este ticker.")

