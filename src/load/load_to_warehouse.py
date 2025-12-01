# src/load/load_to_warehouse.py
"""
Loader: reads curated parquet files and loads into DuckDB (local).
Usage:
  python -m src.load.load_to_warehouse --engine duckdb
  (Postgres support removed for this simple demo)
"""
from pathlib import Path
import pandas as pd
import duckdb
from src.utils.config import CURATED_DIR, WAREHOUSE_PATH

def load_duckdb():
    WAREHOUSE_PATH.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(WAREHOUSE_PATH))
    print("Connected to DuckDB:", WAREHOUSE_PATH)

    mappings = {
        "dim_product": "dim_product.parquet",
        "dim_customer": "dim_customer.parquet",
        "fact_sales": "fact_sales.parquet",
        # use reviews_enriched if present, otherwise reviews.parquet
        "reviews_enriched": "reviews_enriched.parquet",
        "reviews": "reviews.parquet"
    }

    for table, fname in mappings.items():
        path = CURATED_DIR / fname
        if not path.exists():
            # skip missing files silently but show a message
            # (we try both reviews names; one will be present)
            print(f"[load] skipping {table}; file not found: {path}")
            continue
        print(f"[load] Loading {path} into DuckDB table {table} ...")
        # create or replace the table by reading parquet
        con.execute(f"CREATE OR REPLACE TABLE {table} AS SELECT * FROM read_parquet('{str(path)}')")
        cnt = con.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
        print(f"[load] -> {table} rows: {cnt}")

    con.close()
    print("DuckDB load complete. DB file:", WAREHOUSE_PATH)

if __name__ == "__main__":
    # default behavior - load into duckdb
    load_duckdb()
