# 🎛️ Olist E-Commerce — Interactive Executive BI Dashboard

An interactive business intelligence web application built with **Python**, **Streamlit**, **Plotly**, and **SQLite**. Designed for executive stakeholders and operations managers, this dashboard transforms ~100,000 raw e-commerce transactions into dynamic, filterable insights covering revenue growth, logistics SLA performance, product category profitability, and customer retention modeling.

---
1. Install Streamlit: pip install streamlit plotly
2. Execute Streamlit in dashboard.py terminal: streamlit run notebook/dashboard_app.py
3. Will open a localhost with interactive dashboard analytics results. 


## 🎯 Dashboard Purpose & Key Features

While static reports summarize historical metrics, this application allows decision-makers to slice data dynamically and test business scenarios in real time:

1. **Dynamic Business Slicing (Sidebar Filters):**
   * Filter all KPIs and charts simultaneously by **Brazilian State (`customer_state`)** and **Top 15 Product Categories**.
2. **Real-Time Executive KPI Cards:**
   * Tracks **Net GMV**, **Delivered Orders**, **Average Ticket Size**, **On-Time Delivery Rate (SLA %)**, and **Average Customer Review Score** dynamically based on active filters.
3. **Interactive Visual Modules:**
   * **Monthly Order Seasonality:** Area chart tracking sustained YoY expansion and the November 2017 Black Friday peak.
   * **Logistics SLA vs. Customer Satisfaction:** Compares average star ratings across delivery tiers (*On-Time/Early*, *1–3 Days Late*, and *>3 Days Critical Delay*) to highlight the 3-day satisfaction cliff.
   * **Top 10 Categories by GMV:** Horizontal bar breakdown of core revenue drivers.
4. **Customer Retention & LTV What-If Simulator:**
   * Interactive slider allowing stakeholders to simulate the incremental revenue impact of lifting Olist's baseline **3.0% repeat-purchase rate** (leveraging the validated **$260.05** repeat-buyer LTV vs. **$137.96** one-time buyer LTV).

---

## 🏗️ Technical Architecture

* **Data Layer (`data/olist.db`):** Connects directly to the local SQLite relational database using `sqlite3`, executing an optimized multi-table `JOIN` query across `orders`, `customers`, `order_items`, `products`, and `order_reviews`.
* **Performance Caching (`@st.cache_data`):** Caches query results in memory after initial load so filter changes and slider interactions respond instantaneously without re-querying disk storage.
* **Visualization Engine (`Plotly Express`):** Renders responsive, hover-enabled charts with custom corporate color palettes.

---

## 🚀 Local Installation & Execution

### Prerequisites
* Python **3.9+** installed on your machine.
* The populated `data/olist.db` SQLite database inside the project directory.

### Step-by-Step Setup

1. **Clone the repository and navigate to the project root:**
   ```bash
   git clone [https://github.com/juanbourbotte/olist-sql-business-analytics.git](https://github.com/your-username/olist-sql-business-analytics.git)
   cd olist-sql-business-analytics