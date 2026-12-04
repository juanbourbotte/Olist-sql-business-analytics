import os
import sqlite3
import pandas as pd

# 1. Definir rutas
db_path = "data/olist.db"
sql_path = "sql/01_data_exploration.sql"
output_dir = r"C:\Users\Usuario\Documents\olist-sql-business-analytics\outputs"
excel_path = os.path.join(output_dir, "01_EDA_resultados.xlsx")

# Crea la carpeta 'outputs' automáticamente si no existe
os.makedirs(output_dir, exist_ok=True)

# 2. Conectar y leer consultas
conn = sqlite3.connect(db_path)

with open(sql_path, "r", encoding="utf-8") as f:
    queries = [q.strip() for q in f.read().split(";") if q.strip()]

# 3. Ejecutar, mostrar en consola y exportar a Excel multi-hoja
with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
    for i, query in enumerate(queries, 1):
        print(f"\n--- Resultado Consulta {i} ---")
        df = pd.read_sql_query(query, conn)
        print(df.to_string(index=False))
        
        # Guardar cada tabla en una pestaña distinta del Excel
        sheet_name = f"Consulta_{i}"
        df.to_excel(writer, sheet_name=sheet_name, index=False)

conn.close()
print(f"\nArchivo Excel exportado con éxito en: {excel_path}")