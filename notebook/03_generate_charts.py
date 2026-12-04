import os
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import seaborn as sns

# Configuración general de estilo ejecutivo
sns.set_theme(style="whitegrid", context="notebook")
plt.rcParams["font.sans-serif"] = "DejaVu Sans"
plt.rcParams["axes.edgecolor"] = "#CCCCCC"
plt.rcParams["axes.linewidth"] = 0.8

output_dir = r"C:\Users\Usuario\Documents\olist-sql-business-analytics\outputs"
excel_ops = os.path.join(output_dir, "02_KPIs_Operativos.xlsx")
excel_adv = os.path.join(output_dir, "03_Business_Analytics.xlsx")

# Paleta de colores consistente
NAVY = "#1B365D"
TEAL = "#008080"
CORAL = "#D9534F"
AMBER = "#F0AD4E"
SLATE = "#6C757D"

# ==============================================================================
# GRÁFICO 1: Evolución Mensual de Pedidos Entregados (Estacionalidad)
# ==============================================================================
df_season = pd.read_excel(excel_ops, sheet_name="5_Estacionalidad_Mensual")
# Filtramos desde 2017-01 para evitar el ruido visual de los 3 meses piloto de 2016
df_season_clean = df_season[df_season["purchase_month"] >= "2017-01"].copy()

fig, ax = plt.subplots(figsize=(11, 5))
ax.plot(
    df_season_clean["purchase_month"],
    df_season_clean["delivered_orders"],
    marker="o",
    linewidth=2.5,
    color=NAVY,
    markersize=6
)
ax.fill_between(
    df_season_clean["purchase_month"],
    df_season_clean["delivered_orders"],
    color=NAVY,
    alpha=0.1
)

# Destacar el pico histórico de Black Friday (2017-11)
bf_row = df_season_clean[df_season_clean["purchase_month"] == "2017-11"].iloc[0]
ax.scatter(["2017-11"], [bf_row["delivered_orders"]], color=CORAL, s=110, zorder=5)
ax.annotate(
    f"Pico Black Friday\n({bf_row['delivered_orders']:,} órdenes)",
    xy=("2017-11", bf_row["delivered_orders"]),
    xytext=("2017-08", bf_row["delivered_orders"] + 450),
    arrowprops=dict(arrowstyle="->", color=CORAL, lw=1.5),
    fontsize=10,
    fontweight="bold",
    color=CORAL
)

ax.set_title("Crecimiento Sostenido (+150% YoY) y Pico Estacional en Black Friday", fontsize=13, fontweight="bold", pad=15, loc="left")
ax.set_ylabel("Pedidos Entregados", fontsize=10, fontweight="bold")
ax.set_ylim(0, 8600)
ax.yaxis.set_major_formatter(ticker.StrMethodFormatter("{x:,.0f}"))
plt.xticks(rotation=45, ha="right")
sns.despine(top=True, right=True)
plt.tight_layout()
plt.savefig(os.path.join(output_dir, "01_estacionalidad_mensual.png"), dpi=300)
plt.close()

# ==============================================================================
# GRÁFICO 2: Impacto de los Retrasos Logísticos en Satisfacción y Detractores
# ==============================================================================
df_delay = pd.read_excel(excel_adv, sheet_name="7_Impacto_Retrasos")

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.8))
colors_delay = [TEAL, AMBER, CORAL]
labels_short = ["A tiempo /\nAdelantado\n(92.0%)", "Retraso leve\n1-3 días\n(2.8%)", "Retraso crítico\n> 3 días\n(5.2%)"]

# Subgráfico A: Review Score Promedio
bars1 = ax1.bar(labels_short, df_delay["avg_review_score"], color=colors_delay, width=0.55)
ax1.set_title("Calificación Promedio (1 a 5 ★)", fontsize=11.5, fontweight="bold", pad=12)
ax1.set_ylim(0, 5.2)
ax1.set_ylabel("Puntaje Promedio", fontsize=10)
for bar in bars1:
    h = bar.get_height()
    ax1.text(bar.get_x() + bar.get_width()/2, h + 0.12, f"{h:.2f} ★", ha="center", fontweight="bold", fontsize=10.5)

# Subgráfico B: % Reseñas de 1 Estrella
bars2 = ax2.bar(labels_short, df_delay["pct_1_star_reviews"], color=colors_delay, width=0.55)
ax2.set_title("Proporción de Reseñas de 1 Estrella (%)", fontsize=11.5, fontweight="bold", pad=12)
ax2.set_ylim(0, 75)
ax2.set_ylabel("% Detractores (1 ★)", fontsize=10)
for bar in bars2:
    h = bar.get_height()
    ax2.text(bar.get_x() + bar.get_width()/2, h + 1.8, f"{h:.1f}%", ha="center", fontweight="bold", fontsize=10.5)

fig.suptitle("Superar los 3 Días de Retraso Desploma la Satisfacción a 1.94 Estrellas", fontsize=13.5, fontweight="bold", y=1.02)
sns.despine(top=True, right=True)
plt.tight_layout()
plt.savefig(os.path.join(output_dir, "02_impacto_retrasos_satisfaccion.png"), dpi=300, bbox_inches="tight")
plt.close()

# ==============================================================================
# GRÁFICO 3: Top 10 Categorías por Facturación (GMV)
# ==============================================================================
df_cat = pd.read_excel(excel_adv, sheet_name="6_Top_Categorias").sort_values("total_gmv", ascending=True)

# Diccionario rápido para etiquetas legibles en el gráfico
cat_labels = {
    "beleza_saude": "Salud y Belleza",
    "relogios_presentes": "Relojes y Regalos",
    "cama_mesa_banho": "Cama, Mesa y Baño",
    "esporte_lazer": "Deportes y Ocio",
    "informatica_acessorios": "Informática y Accesorios",
    "moveis_decoracao": "Muebles y Decoración",
    "utilidades_domesticas": "Artículos del Hogar",
    "cool_stuff": "Cool Stuff / Regalos",
    "automotivo": "Automotriz",
    "brinquedos": "Juguetes"
}
df_cat["label"] = df_cat["category"].map(cat_labels).fillna(df_cat["category"])

fig, ax = plt.subplots(figsize=(10.5, 5.5))
bars = ax.barh(df_cat["label"], df_cat["total_gmv"] / 1e6, color=NAVY, height=0.65)
# Resaltar el Top 3 en Teal
for bar in bars[-3:]:
    bar.set_color(TEAL)

for bar, pct in zip(bars, df_cat["pct_total_gmv"]):
    w = bar.get_width()
    ax.text(w + 0.02, bar.get_y() + bar.get_height()/2, f"${w:.2f}M ({pct:.1f}%)", va="center", fontsize=9.5, fontweight="bold", color="#333333")

ax.set_title("El Top 10 de Categorías Concentra el 62.4% de la Facturación Total (GMV)", fontsize=12.5, fontweight="bold", pad=14, loc="left")
ax.set_xlabel("Facturación Neta - GMV (Millones USD / BRL)", fontsize=10, fontweight="bold")
ax.set_xlim(0, 1.52)
ax.xaxis.set_major_formatter(ticker.StrMethodFormatter("${x:.1f}M"))
sns.despine(top=True, right=True)
plt.tight_layout()
plt.savefig(os.path.join(output_dir, "03_top10_categorias_gmv.png"), dpi=300)
plt.close()

# ==============================================================================
# GRÁFICO 4: Retención de Clientes vs. Valor de Vida (LTV)
# ==============================================================================
df_ret = pd.read_excel(excel_adv, sheet_name="10_Retencion_LTV")

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5))
seg_labels = ["Compra Única\n(1 pedido)", "Cliente Recurrente\n(2+ pedidos)"]
colors_ret = [SLATE, TEAL]

# Subgráfico A: Proporción de clientes
bars_a = ax1.bar(seg_labels, df_ret["pct_customers"], color=colors_ret, width=0.5)
ax1.set_title("Distribución de la Base de Clientes (%)", fontsize=11.5, fontweight="bold", pad=12)
ax1.set_ylim(0, 112)
ax1.set_ylabel("% de Clientes Únicos", fontsize=10)
for bar, n_cust in zip(bars_a, df_ret["unique_customers"]):
    h = bar.get_height()
    ax1.text(bar.get_x() + bar.get_width()/2, h + 2.5, f"{h:.1f}%\n({n_cust:,})", ha="center", fontweight="bold", fontsize=10)

# Subgráfico B: LTV Promedio
bars_b = ax2.bar(seg_labels, df_ret["avg_ltv"], color=colors_ret, width=0.5)
ax2.set_title("Ingreso Promedio por Cliente - LTV ($)", fontsize=11.5, fontweight="bold", pad=12)
ax2.set_ylim(0, 310)
ax2.set_ylabel("LTV Promedio ($)", fontsize=10)
for bar in bars_b:
    h = bar.get_height()
    ax2.text(bar.get_x() + bar.get_width()/2, h + 7, f"${h:,.2f}", ha="center", fontweight="bold", fontsize=10.5)

fig.suptitle("Brecha de Retención: Solo el 3% Vuelve, pero Genera un LTV +88.5% Mayor", fontsize=13, fontweight="bold", y=1.02)
sns.despine(top=True, right=True)
plt.tight_layout()
plt.savefig(os.path.join(output_dir, "04_retencion_ltv_clientes.png"), dpi=300, bbox_inches="tight")
plt.close()

print("¡Los 4 gráficos ejecutivos se han guardado correctamente en la carpeta outputs/!")