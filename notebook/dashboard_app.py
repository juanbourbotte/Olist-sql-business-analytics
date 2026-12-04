import os
import sqlite3
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Olist E-Commerce | Executive BI Dashboard",
    page_icon="📊",
    layout="wide"
)

# Conexión directa a la base SQLite
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "data", "olist.db")

@st.cache_data
def load_base_data():
    conn = sqlite3.connect(DB_PATH)
    query = """
    SELECT 
        o.order_id,
        c.customer_unique_id,
        c.customer_state,
        strftime('%Y-%m', o.order_purchase_timestamp) AS purchase_month,
        COALESCE(NULLIF(p.product_category_name, ''), 'sin_categoria') AS category,
        oi.price,
        oi.freight_value,
        r.review_score,
        CASE 
            WHEN julianday(o.order_delivered_customer_date) <= julianday(o.order_estimated_delivery_date) THEN '1. A tiempo / Adelantado'
            WHEN julianday(o.order_delivered_customer_date) - julianday(o.order_estimated_delivery_date) <= 3 THEN '2. Retraso leve (1-3 días)'
            ELSE '3. Retraso crítico (>3 días)'
        END AS delivery_status
    FROM orders o
    JOIN customers c ON o.customer_id = c.customer_id
    JOIN order_items oi ON o.order_id = oi.order_id
    JOIN products p ON oi.product_id = p.product_id
    LEFT JOIN order_reviews r ON o.order_id = r.order_id
    WHERE o.order_status = 'delivered'
      AND o.order_delivered_customer_date != ''
      AND o.order_estimated_delivery_date != ''
      AND o.order_purchase_timestamp >= '2017-01-01'
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

df = load_base_data()

# --- SIDEBAR: FILTROS INTERACTIVOS ---
st.sidebar.header("🎛️ Filtros de Negocio")
selected_states = st.sidebar.multiselect(
    "Filtrar por Estado (UF):",
    options=sorted(df["customer_state"].unique()),
    default=[]
)
top_cats = df.groupby("category")["price"].sum().nlargest(15).index.tolist()
selected_cats = st.sidebar.multiselect(
    "Filtrar por Categoría (Top 15):",
    options=top_cats,
    default=[]
)

df_filtered = df.copy()
if selected_states:
    df_filtered = df_filtered[df_filtered["customer_state"].isin(selected_states)]
if selected_cats:
    df_filtered = df_filtered[df_filtered["category"].isin(selected_cats)]

# --- ENCABEZADO Y TARJETAS KPI ---
st.title("📊 Olist E-Commerce — Executive Business Intelligence")
st.markdown("Diagnóstico integral de ingresos (GMV), cumplimiento logístico (SLA), satisfacción y retención de clientes (2017–2018).")

total_gmv = df_filtered["price"].sum()
total_orders = df_filtered["order_id"].nunique()
avg_ticket = total_gmv / total_orders if total_orders > 0 else 0
avg_rating = df_filtered["review_score"].mean()
on_time_rate = (
    df_filtered[df_filtered["delivery_status"] == "1. A tiempo / Adelantado"]["order_id"].nunique()
    / total_orders * 100
) if total_orders > 0 else 0

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("GMV Neto", f"${total_gmv:,.0f}")
col2.metric("Pedidos Entregados", f"{total_orders:,}")
col3.metric("Ticket Promedio", f"${avg_ticket:,.2f}")
col4.metric("Entrega a Tiempo (SLA)", f"{on_time_rate:.1f}%")
col5.metric("Review Score Promedio", f"{avg_rating:.2f} ★")

st.divider()

# --- FILA 1: ESTACIONALIDAD E IMPACTO LOGÍSTICO ---
c1, c2 = st.columns((1.3, 1))

with c1:
    st.subheader("📈 Evolución Mensual de Pedidos")
    monthly = df_filtered.groupby("purchase_month")["order_id"].nunique().reset_index()
    fig_trend = px.area(
        monthly, x="purchase_month", y="order_id",
        labels={"purchase_month": "Mes", "order_id": "Pedidos Entregados"},
        color_discrete_sequence=["#1B365D"]
    )
    fig_trend.update_layout(margin=dict(l=10, r=10, t=10, b=10), height=340)
    st.plotly_chart(fig_trend, use_container_width=True)

with c2:
    st.subheader("🚚 Impacto del Retraso en la Calificación")
    sla = df_filtered.groupby("delivery_status").agg(
        orders=("order_id", "nunique"),
        avg_score=("review_score", "mean")
    ).reset_index()
    fig_sla = px.bar(
        sla, x="delivery_status", y="avg_score",
        text=sla["avg_score"].round(2),
        color="delivery_status",
        color_discrete_sequence=["#008080", "#F0AD4E", "#D9534F"],
        labels={"delivery_status": "Estado de Entrega", "avg_score": "Estrellas Promedio"}
    )
    fig_sla.update_traces(textposition="outside")
    fig_sla.update_layout(showlegend=False, yaxis_range=[0, 5.2], margin=dict(l=10, r=10, t=10, b=10), height=340)
    st.plotly_chart(fig_sla, use_container_width=True)

# --- FILA 2: TOP CATEGORÍAS Y SIMULADOR DE RETENCIÓN ---
c3, c4 = st.columns((1.3, 1))

with c3:
    st.subheader("🏆 Top 10 Categorías por GMV")
    cat_gmv = (
        df_filtered.groupby("category")["price"].sum()
        .nlargest(10).sort_values(ascending=True).reset_index()
    )
    fig_cat = px.bar(
        cat_gmv, x="price", y="category", orientation="h",
        labels={"price": "GMV ($)", "category": ""},
        color_discrete_sequence=["#008080"]
    )
    fig_cat.update_layout(margin=dict(l=10, r=10, t=10, b=10), height=350)
    st.plotly_chart(fig_cat, use_container_width=True)

with c4:
    st.subheader("💡 Simulador de Impacto: Retención de Clientes")
    st.caption("Actualmente solo el **3.0%** de los clientes repite compra, generando un LTV de **$260.05** vs. **$137.96** de compra única.")
    target_retention = st.slider("Simular nueva tasa de retención (%):", min_value=3.0, max_value=15.0, value=6.0, step=0.5)
    
    unique_users = df_filtered["customer_unique_id"].nunique()
    incremental_users = unique_users * ((target_retention - 3.0) / 100.0)
    incremental_gmv = incremental_users * (260.05 - 137.96)
    
    st.info(
        f"Aumentar la retención al **{target_retention:.1f}%** convertiría a **{incremental_users:,.0f}** compradores únicos en recurrentes, "
        f"generando **+${incremental_gmv:,.0f}** en ingresos incrementales."
    )