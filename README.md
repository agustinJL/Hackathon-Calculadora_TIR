# Calculadora de Bonos Argentinos 🇦🇷

Aplicación web para el cálculo de **TIR (Tasa Interna de Retorno)** y **Costo Amortizado** de bonos públicos argentinos.

## Características

- 📊 Cálculo de TIR (XIRR) para bonos con fechas de flujos irregulares
- 💹 Cálculo de costo amortizado según normas contables
- 📄 Extracción automática de precios desde informes PDF de IAMC
- 💾 Base de datos SQLite local para persistencia de datos
- 🌐 Interfaz web interactiva con Streamlit
- 📁 Procesamiento de carteras en formato Excel

## Estructura del Proyecto

```
calculadora_bonos/
├── app.py              # Aplicación Streamlit (interfaz web)
├── finance_math.py     # Funciones de matemática financiera (XIRR, costo amortizado)
├── database.py         # Gestión de la base de datos SQLite
├── pdf_extractor.py    # Extractor de precios desde PDFs de IAMC
├── update_prices.py    # Actualización de precios de mercado
├── seed_data.py        # Datos iniciales / seed de bonos
├── insert_tc.py        # Inserción de tipos de cambio
├── load_data_example.py # Ejemplo de carga de datos
├── add_moneda_col.py   # Migración: columna de moneda
└── ejemplo_flujos.xlsx # Ejemplo de cartera en Excel
```

## Instalación

```bash
# Clonar el repositorio
git clone https://github.com/agustinJL/calculadora_bonos.git
cd calculadora_bonos

# Crear entorno virtual
python -m venv .venv
.venv\Scripts\activate  # Windows

# Instalar dependencias
pip install streamlit pandas openpyxl pdfplumber scipy
```

## Uso

```bash
# Inicializar la base de datos con datos de ejemplo
python seed_data.py

# Ejecutar la aplicación
streamlit run app.py
```

## Dependencias Principales

- `streamlit` — Interfaz web
- `pandas` — Manipulación de datos
- `openpyxl` — Lectura de archivos Excel
- `pdfplumber` — Extracción de texto de PDFs
- `scipy` — Optimización numérica para XIRR

## Contexto

Proyecto orientado al análisis de bonos soberanos argentinos (ej. AL30, GD30, AL35, etc.) con cotización en pesos y dólares MEP/CCL.

---
*Desarrollado para análisis de renta fija en el mercado argentino.*
