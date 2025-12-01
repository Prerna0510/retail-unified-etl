# Unified Retail ETL/ELT Pipeline (Structured + Unstructured Data)

This project showcases a complete **end‑to‑end Data Engineering pipeline** designed for real‑world enterprise scenarios. It integrates structured retail sales data (Superstore) and unstructured product reviews (Amazon Kindle Reviews), processes both through curated, enriched, and transformed layers, and loads the final output into a DuckDB analytics warehouse.

The project aligns with Data Engineer job descriptions requiring experience in ETL/ELT pipelines, unstructured data processing, Python, SQL, metadata governance, and enterprise data platforms.

---

## 🚀 **1. Project Overview**

This project implements a modern data pipeline with the following capabilities:

### **✔ Ingestion Layer**

* Ingest **CSV** sales data (`SampleSuperstore.csv`)
* Ingest **JSON** product review data (`reviews.json`)
* Store raw data under `/data/raw/`

### **✔ Curation Layer**

* Clean & standardize the raw data
* Write curated parquet files to `/data/curated/`

### **✔ Transformation Layer (Star Schema)**

Creates star-schema compatible tables:

* `fact_sales`
* `dim_customer`
* `dim_product`

### **✔ Enrichment Layer**

* NLP sentiment analysis using VADER
* Generates `reviews_enriched.parquet` with polarity scores

### **✔ Load Layer**

* Loads curated + enriched layers into **DuckDB warehouse** (`warehouse.duckdb`)
* Creates analytics-ready tables

### **✔ Analytics Layer**

* SQL queries for:

  * Sales by category
  * Sales by state
  * Sub-category trends
  * Review sentiment breakdown

---

## 🗂 **2. Folder Structure**

```
retail-unified-etl/
│
├── data/
│   ├── raw/
│   ├── curated/
│   └── warehouse.duckdb
│
├── src/
│   ├── ingestion/
│   │   ├── csv_ingest.py
│   │   └── json_ingest.py
│   │
│   ├── transforms/
│   │   └── build_star_schema.py
│   │
│   ├── enrichment/
│   │   ├── sentiment.py
│   │   └── sentiment_fast.py
│   │
│   ├── load/
│   │   └── load_to_warehouse.py
│   │
│   └── utils/
│       └── config.py
│
├── analytics/
│   ├── 01_sales_overview.sql
│   ├── 02_sales_by_category.sql
│   ├── 03_sales_by_state.sql
│   └── 04_top_subcategory.sql
│
└── notebooks/ (optional)
```

---

## ⚙️ **3. How to Run the Pipeline**

Ensure you are inside your virtual environment (`venv`).

### **Step 1 — Install dependencies**

```
pip install -r requirements.txt
```

### **Step 2 — Ingest Raw Data**

```
python -m src.ingestion.csv_ingest
python -m src.ingestion.json_ingest data/raw/reviews.json
```

### **Step 3 — Build Star Schema**

```
python -m src.transforms.build_star_schema
```

### **Step 4 — Run Sentiment Enrichment**

```
python -m src.enrichment.sentiment_fast
```

### **Step 5 — Load curated datasets into DuckDB Warehouse**

```
python -m src.load.load_to_warehouse
```

---

## 📊 **4. Running Analytics Queries**

You can run any SQL file using:

```
python -c "import duckdb; con = duckdb.connect('data/warehouse.duckdb'); \
print(con.execute(open('analytics/02_sales_by_category.sql').read()).fetchdf().to_string(index=False)); con.close()"
```

Queries included:

* `01_sales_overview.sql`
* `02_sales_by_category.sql`
* `03_sales_by_state.sql`
* `04_top_subcategory.sql`

---

## 🧠 **5. Technologies & Skills Demonstrated**

### **Data Engineering Skills**

* ETL/ELT pipeline development
* Handling structured (CSV) & unstructured (JSON/text) data
* Data modeling (Star Schema)
* Data cleaning & curation
* Metadata & directory governance

### **Tools & Tech**

* **Python 3.11**
* **DuckDB** (analytics warehouse)
* **Pandas** for transformation
* **VADER Sentiment Analysis**
* **Parquet** for columnar storage
* **VS Code** for development

---

## 📈 **6. Sample Insights Generated**

### **Sales**

* Top revenue categories and sub-categories
* State-level sales distribution
* Quantity vs. sales trends

### **Reviews & Sentiment**

* Average review sentiment per rating
* Distribution of sentiment polarity

These insights can be visualized in notebooks or dashboards.

---

## 📝 **7. Resume-Ready Project Summary**

**Developed a complete end-to-end ETL/ELT pipeline integrating structured sales data and unstructured product reviews. Implemented ingestion, curation, transformation (Star Schema), and NLP-based sentiment enrichment using Python. Built an analytics warehouse in DuckDB and created SQL query layer delivering business insights. Demonstrated strong data engineering, ETL design, Python, SQL, and unstructured data processing skills.**

---

## 📌 **8. Future Enhancements**

* Add Apache Kafka for real-time streaming ingestion
* Convert pipeline to Airflow DAG
* Deploy warehouse to cloud (AWS, IBM Cloud, etc.)
* Add dbt-style transformations
* Build dashboards using Power BI/Tableau

---

If you want, I can also generate:

* A professional project diagram
* A PDF summary for your resume
* A Jupyter notebook with visualizations
* GitHub badges & a polished project banner

Just tell me — I can produce it instantly!
