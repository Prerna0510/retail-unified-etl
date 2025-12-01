from pathlib import Path

BASE = Path(__file__).resolve().parents[2]
RAW_DIR = BASE / "data" / "raw"
CURATED_DIR = BASE / "data" / "curated"
WAREHOUSE_PATH = BASE / "data" / "warehouse.duckdb"