import pandas as pd
import pdfplumber
import re

def extract_iamc_prices(pdf_path: str, tickers_interes: list = None) -> pd.DataFrame:
    """
    Extrae del "Informe Diario IAMC" en PDF las cotizaciones de títulos específicos.
    Busca la columna asociada a 'Cotización c/100 v.n.' manejando errores de celdas combinadas.
    Retorna un DataFrame con ['ticker', 'precio_mercado'].
    """
    if tickers_interes is None:
        tickers_interes = ["AL29D", "AL30D", "S17A6", "S30A6", "S29Y6", "S31L6", "S31G6", "S30O6", "S30N6", "S15Y6", "S30S6"]
    resultados = []
    
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                # Utilizamos una estrategia de parsing tratando de salvar celdas combinadas
                try:
                    table = page.extract_table(table_settings={
                        "vertical_strategy": "text", 
                        "horizontal_strategy": "text",
                        "intersection_tolerance": 20
                    })
                    
                    if table:
                        df_page = pd.DataFrame(table[1:], columns=table[0])
                        
                        # Buscar la columna objetivo
                        col_cotizacion = None
                        for col in df_page.columns:
                            if col and 'cotizaci' in str(col).lower() and ('100' in str(col)):
                                col_cotizacion = col
                                break
                        
                        if col_cotizacion:
                            for idx, row in df_page.iterrows():
                                row_str = " ".join([str(x) for x in row.values])
                                for ticker in tickers_interes:
                                    if ticker in row_str:
                                        # Parseo y limpieza de la cotizacion
                                        valor_crudo = str(row[col_cotizacion])
                                        if valor_crudo and valor_crudo.strip():
                                            try:
                                                # Limpiar puntos (miles) y cambiar coma por punto (decimal)
                                                valor_limpio = valor_crudo.replace('.', '').replace(',', '.')
                                                precio_float = float(valor_limpio)
                                                resultados.append({
                                                    'ticker': ticker,
                                                    'precio_mercado': precio_float
                                                })
                                            except ValueError:
                                                pass
                except Exception as e:
                    print(f"Error procesando tabla en página {page.page_number}: {e}")
                    
                # Plan B: Extracción mediante texto directo si hay fallas en detección de tabla estructurada
                try:
                    text = page.extract_text()
                    if text:
                        lines = text.split('\n')
                        for line in lines:
                            for ticker in tickers_interes:
                                if ticker in line and not any(r['ticker'] == ticker for r in resultados):
                                    # Intentar extraer numericos asumiendo formato común: TICKER ... precio ...
                                    # Esto es rudimentario y sirve de contingencia
                                    parts = re.split(r'\s+', line)
                                    # Buscar un posible formato de precio (ej. 10.500,25)
                                    for p in reversed(parts):
                                        if re.match(r'^\d{1,3}(\.\d{3})*(,\d+)?$', p):
                                            try:
                                                v = float(p.replace('.', '').replace(',', '.'))
                                                resultados.append({'ticker': ticker, 'precio_mercado': v})
                                                break
                                            except:
                                                continue
                except Exception as e_text:
                    print(f"Error en extración por texto fallback: {e_text}")
                    
    except Exception as e_main:
        print(f"Error abriendo PDF: {e_main}")
        
    df_result = pd.DataFrame(resultados)
    if not df_result.empty:
        df_result = df_result.drop_duplicates(subset=['ticker'], keep='first')
        
    return df_result

if __name__ == '__main__':
    # Test stub
    pass
