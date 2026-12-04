import os
import sqlite3
import pandas as pd

db_path = "data/olist.db"
output_dir = r"C:\Users\Usuario\Documents\olist-sql-business-analytics\outputs"
os.makedirs(output_dir, exist_ok=True)

archivos_sql = [
    ("sql/02_operational_and_sales_kpi.sql", "02_KPIs_Operativos.xlsx", [
        "1_Estado_Pedidos",
        "2_Metodos_Pago",
        "3_Satisfaccion_Reviews",
        "4_Top_Estados",
        "5_Estacionalidad_Mensual"
    ]),
    ("sql/03_advanced_business_analytics.sql", "03_Business_Analytics.xlsx", [
        "6_Top_Categorias",
        "7_Impacto_Retrasos",
        "8_Logistica_Estados",
        "9_Ranking_Sellers",
        "10_Retencion_LTV"
    ])
]

conn = sqlite3.connect(db_path)

for sql_file, excel_name, sheet_names in archivos_sql:
    if not os.path.exists(sql_file):
        print(f"Archivo no encontrado: {sql_file}")
        continue

    with open(sql_file, "r", encoding="utf-8") as f:
        queries = [b.strip() for b in f.read().split(";") if "SELECT" in b.upper()]

    excel_path = os.path.join(output_dir, excel_name)
    with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
        for i, query in enumerate(queries):
            sheet = sheet_names[i] if i < len(sheet_names) else f"Consulta_{i+1}"
            df = pd.read_sql_query(query, conn)
            df.to_excel(writer, sheet_name=sheet, index=False)
            print(f"Exportado [{excel_name}] -> Pestaña: {sheet} ({len(df)} filas)")

conn.close()
print("\nExportación completa finalizada.")