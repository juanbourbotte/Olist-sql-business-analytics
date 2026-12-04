# 📊 Olist E-Commerce: End-to-End SQL & Python Business Analytics

![SQL](https://img.shields.io/badge/SQL-SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![Python](https://img.shields.io/badge/Python-Pandas%20%7C%20Matplotlib%20%7C%20Seaborn-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Excel](https://img.shields.io/badge/Reporting-Automated%20Excel-217346?style=for-the-badge&logo=microsoft-excel&logoColor=white)

## 📌 Executive Summary & Objective

This project delivers an end-to-end business intelligence and data auditing analysis of **Olist**, the largest department store marketplace in Brazil. Using a relational database of **~100,000 real e-commerce orders (2016–2018)**, the objective of this portfolio project is to bridge technical data engineering rigor with actionable commercial strategy.

Specifically, the analysis answers core operational and growth questions:
1. **Data Integrity & Cleaning:** How reliable is the raw transactional data before computing KPIs?
2. **Revenue & Customer Behavior:** What drives GMV, payment preferences, and seasonal peaks?
3. **Logistics & Reputation:** What is the exact operational root cause behind negative customer reviews?
4. **Retention & Seller Risk:** Where are the biggest bottlenecks in customer lifetime value (LTV) and marketplace supply?

---

## 🗄️ Dataset & Relational Architecture

The dataset comprises **9 interconnected tables** covering the entire order lifecycle—from customer purchase and payment installments to seller fulfillment, freight costs, geolocation, and post-delivery reviews:

* **Core Transactional Tables:** `orders` (99,441 records), `order_items`, `order_payments`, `order_reviews`
* **Dimension Tables:** `customers`, `sellers`, `products`, `product_category_name_translation`, `geolocation`

### Data Auditing & Business Rules Applied
Before running business metrics, a comprehensive SQL integrity audit (`01_data_exploration.sql`) was executed to establish strict analytical rules:
* **True Revenue Definition:** Filtered strictly by `order_status = 'delivered'` (97.02% of total orders) to prevent canceled or unavailable orders from inflating Gross Merchandise Value (GMV).
* **True Customer Count:** Used `COUNT(DISTINCT customer_unique_id)` rather than `customer_id`, as Olist generates a new transactional `customer_id` for every single order.
* **Multi-Payment Deduplication:** Applied `COUNT(DISTINCT order_id)` on `order_payments` to avoid double-counting orders split across multiple vouchers or credit cards.
* **Null & Empty String Handling:** Standardized 610 uncategorized products using `COALESCE(NULLIF(product_category_name, ''), 'sin_categoria')`.

---

## 💡 Key Findings & Actionable Recommendations

### 1. Logistics SLA is the Primary Driver of Brand Reputation
* **Finding:** **92.01%** of orders arrive on or before the estimated delivery date, achieving an average review score of **4.29 / 5.0** (only **6.6%** 1-star reviews). However, once delivery delays exceed **3 days** (**5.24%** of orders), average satisfaction collapses to **1.94 stars**, with **63.14%** of buyers leaving a **1-star review**—accounting for nearly one-third of all detractors in the marketplace.
* **Recommendation:** Implement automated carrier alerts at the 48-hour delay mark and enforce stricter dispatch SLAs on high-volume sellers exceeding a 12% late-delivery threshold.

![Impact of Delivery Delays on Customer Satisfaction](outputs/02_impacto_retrasos_satisfaccion.png)

### 2. Credit Card Installments & Black Friday Seasonality Drive GMV
* **Finding:** Credit cards account for **75.24%** of orders and **78.34%** of total revenue ($12.54M), fueled by an average financing plan of **3.51 installments**, which lifts average ticket size to **$163.32** (vs. $145.03 for cash-based *boleto* payments). Seasonally, **November 2017 (Black Friday)** marked the all-time monthly peak with **7,289 delivered orders** (+62.8% MoM).
* **Recommendation:** Expand interest-free installment options on high-ticket categories like *Watches & Gifts* (`relogios_presentes`, $199.04 avg. price) ahead of Q4 peak demand.

![Monthly Order Seasonality](outputs/01_estacionalidad_mensual.png)

### 3. Top Product Categories & Pareto Revenue Concentration
* **Finding:** The Top 10 categories generate **62.43%** ($8.25M) of total marketplace GMV. *Health & Beauty* (`beleza_saude`) leads in total revenue ($1.23M), *Bed, Bath & Table* (`cama_mesa_banho`) leads in unit volume (10,953 items), and *Watches & Gifts* (`relogios_presentes`) drives the highest average ticket ($199.04).

![Top 10 Categories by GMV](outputs/03_top10_categorias_gmv.png)

### 4. Critical Retention Gap vs. High Repeat-Buyer LTV
* **Finding:** Olist operates on a heavily transactional acquisition model: **97.0%** of unique buyers (90,557 customers) make only **one purchase**, while just **3.0%** (2,801 customers) return. However, repeat buyers generate an average LTV of **$260.05**—**88.5% higher** than single-purchase customers ($137.96)—with an average repurchase cycle of **81.0 days**.
* **Recommendation:** Launch automated lifecycle remarketing campaigns and targeted discount vouchers between **days 60 and 85** post-delivery to capture second purchases before churn sets in.

![Customer Retention and LTV](outputs/04_retencion_ltv_clientes.png)

### 5. Geographic & Seller Concentration Risk
* **Finding:** **66.51%** of unique buyers are concentrated in Southeast Brazil (**SP: 41.92%**, **RJ: 12.88%**, **MG: 11.71%**). On the supply side, the **Top 10 sellers generate 19.5%** of consolidated GMV, with 9 out of 10 operating from São Paulo—creating long-haul shipping bottlenecks to northern states and operational risk among specific top sellers (e.g., Seller #5 averaging 3.35 stars and 13.46% late deliveries).

---

## 🛠️ Technical Stack & SQL Techniques

* **SQL (SQLite):** Multi-table `INNER`/`LEFT JOINs`, Common Table Expressions (`CTEs`), Date/Time manipulation (`julianday`, `strftime`), conditional aggregations (`CASE WHEN`), and **Window Functions** (`RANK() OVER`, `LAG() OVER`, running totals with `SUM() OVER`).
* **Python (`pandas`, `sqlite3`, `openpyxl`, `matplotlib`, `seaborn`):** Automated ETL/reporting pipeline that parses `.sql` scripts, executes analytical queries against the SQLite database, exports multi-tab Excel deliverables, and generates publication-ready charts.

---

## 📂 Repository Structure

```text
olist-sql-business-analytics/
│
├── data/
│   └── olist.db                                 # Relational SQLite database (9 tables)
│
├── sql/
│   ├── 01_data_exploration.sql                  # Schema audit, null/orphan checks, business rules
│   ├── 02_operational_and_sales_kpi.sql         # Order status, payment methods, reviews, geography, seasonality
│   └── 03_advanced_business_analytics.sql       # Category GMV, delay impact, seller Pareto, cohort retention
│
├── notebook/
│   ├── 01_EDA_SQL_toPy.py                       # Automated SQL execution & console validation
│   ├── 02_export_all_kpis.py                    # Automated multi-sheet Excel report generator
│   └── 03_generate_charts.py                    # Executive data visualization generator
│
├── outputs/
│   ├── 02_KPIs_Operativos.xlsx                  # Exported operational KPI tables
│   ├── 03_Business_Analytics.xlsx               # Exported advanced analytics tables
│   ├── 01_estacionalidad_mensual.png            # Monthly order growth & Black Friday peak
│   ├── 02_impacto_retrasos_satisfaccion.png     # Delivery SLA vs. Review Score & 1-Star rate
│   ├── 03_top10_categorias_gmv.png              # Top 10 categories by revenue (GMV)
│   └── 04_retencion_ltv_clientes.png            # One-time vs. Repeat customer LTV comparison
│
└── README.md


## 📂 How to reproduce
git clone [https://github.com/juanbourbotte/olist-sql-business-analytics.git](https://github.com/juanbourbotte/olist-sql-business-analytics.git)
cd olist-sql-business-analytics

Libraries requiered
pip install pandas openpyxl matplotlib seaborn

