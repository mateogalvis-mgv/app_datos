from pathlib import Path
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Comparendos de Tránsito - Sevilla", layout="wide")

# 01. TÍTULO Y CONTEXTO
st.title("Exploración de Comparendos de Tránsito - Municipio de Sevilla")
st.write(
    """
    **Descripción:** Esta aplicación permite consultar los registros de comparendos de tránsito
    asociados al municipio de Sevilla (Valle del Cauca) para identificar cómo se distribuyen
    las infracciones y los valores registrados según el tipo de infracción o estado del proceso.
    """
)
st.markdown(
    "**Fuente de datos:** Portal Nacional de Datos Abiertos de Colombia — "
    "[Consultar Datos Abiertos](https://www.datos.gov.co/)"
)

st.divider()


# CARGA Y LIMPIEZA DE DATOS
@st.cache_data
def cargar_datos():
    carpeta = Path(__file__).parent
    archivos = list(carpeta.glob("*.csv"))

    if not archivos:
        st.error("No se encontró ningún archivo .csv dentro de la carpeta app_datos.")
        st.stop()

    df = pd.read_csv(archivos[0], dtype=str)
    df.columns = [c.strip() for c in df.columns]

    if "Valor" in df.columns:
        df["Valor_num"] = (
            df["Valor"]
            .astype(str)
            .str.replace("$", "", regex=False)
            .str.replace(",", "", regex=False)
            .str.strip()
        )
        df["Valor_num"] = pd.to_numeric(df["Valor_num"], errors="coerce").fillna(0)
    else:
        df["Valor_num"] = 0

    return df


df = cargar_datos()

col_infraccion = (
    "Infracciones Comparendo" if "Infracciones Comparendo" in df.columns else df.columns[3]
)
col_estado = next(
    (c for c in df.columns if "Estado" in c),
    col_infraccion,
)

# 02. TRES INDICADORES O MÉTRICAS
st.subheader("Indicadores generales")
col1, col2, col3 = st.columns(3)

total_comparendos = len(df)
infracciones_unicas = df[col_infraccion].nunique()
valor_total = df["Valor_num"].sum()

col1.metric("Total de comparendos", f"{total_comparendos:,}")
col2.metric("Tipos de infracción", f"{infracciones_unicas:,}")
col3.metric("Valor total registrado", f"${valor_total:,.0f} COP")

st.divider()

# 03. UNA AGRUPACIÓN Y SU GRÁFICO
st.subheader("Cantidad de comparendos por infracción (Top 10)")
agrupacion = (
    df.groupby(col_infraccion, as_index=False)
    .size()
    .rename(columns={"size": "Cantidad de comparendos"})
    .sort_values(by="Cantidad de comparendos", ascending=False)
    .head(10)
)

st.bar_chart(
    data=agrupacion.set_index(col_infraccion)["Cantidad de comparendos"],
    use_container_width=True,
)
st.caption(
    "Gráfico: Número de comparendos agrupados por código/tipo de infracción (10 más frecuentes)."
)

st.divider()

# 04. UN FILTRO Y UNA TABLA
st.subheader("Consulta detallada filtrada")

opciones = ["Todos"] + sorted(df[col_estado].dropna().unique().tolist())
seleccion = st.selectbox(f"Filtra por {col_estado}:", opciones)

if seleccion == "Todos":
    df_filtrado = df
else:
    df_filtrado = df[df[col_estado] == seleccion]

columnas_candidatas = [
    "Nro Comparendo",
    "Secretaria",
    "Placa",
    col_infraccion,
    "Valor",
    col_estado,
]
columnas_mostrar = [c for c in columnas_candidatas if c in df_filtrado.columns]

st.dataframe(
    df_filtrado[columnas_mostrar],
    hide_index=True,
    use_container_width=True,
)
