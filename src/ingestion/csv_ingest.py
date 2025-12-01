# src/ingestion/csv_ingest.py
"""
Simple CSV ingestion:
- reads a CSV file (path provided as arg)
- normalizes column names
- parses common date columns (best-effort)
- writes a parquet file to data/curated/transactions.parquet
Usage:
  python src/ingestion/csv_ingest.py data/raw/transactions.csv
"""
import sys
from pathlib import Path
import pandas as pd
from src.utils.config import CURATED_DIR

def ingest_transactions(csv_path: str):
    csv_path = Path(r"C:\Users\PrernaGupta\Downloads\python\projects\retail-unified-etl\data\raw\SampleSuperstore.csv")
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV not found: {csv_path}")

    # Read CSV with pandas (safe defaults)
    df = pd.read_csv(csv_path, low_memory=False)

    # 1) Normalize column names: strip whitespace and keep original case
    df.columns = [c.strip() for c in df.columns]

    # 2) Parse common date columns (if present) - best effort
    for candidate in ("Order Date", "OrderDate", "order_date", "order date"):
        if candidate in df.columns:
            df[candidate] = pd.to_datetime(df[candidate], errors="coerce")

    # 3) Optional: create canonical column names if helpful
    # We'll keep original columns but add a lowercase map for downstream use
    df = df.rename(columns={c: c.strip() for c in df.columns})

    # Ensure curated path exists
    CURATED_DIR.mkdir(parents=True, exist_ok=True)

    # Output path (parquet)
    out_path = CURATED_DIR / "transactions.parquet"
    # Write parquet (pyarrow backend)
    df.to_parquet(out_path, index=False)

    print(f"[ingest] Saved transactions -> {out_path} (rows={len(df)})")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python src/ingestion/csv_ingest.py path/to/transactions.csv")
        sys.exit(1)
    ingest_transactions(sys.argv[1])
