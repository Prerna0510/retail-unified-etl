# src/ingestion/json_ingest.py
"""
JSON ingestion for newline-delimited JSON or JSON arrays.
Usage:
  python -m src.ingestion.json_ingest data/raw/reviews
or
  python -m src.ingestion.json_ingest data/raw/reviews/sample.json
"""
import sys
import json
from pathlib import Path
import pandas as pd

# ensure project root on sys.path when run directly (safe guard)
REPO_ROOT = Path(__file__).resolve().parents[2]
import sys as _sys
_sys.path.insert(0, str(REPO_ROOT))

from src.utils.config import CURATED_DIR

def _flatten_obj(obj):
    # pick common amazon-like keys; safe-get many variants
    return {
        "review_id": obj.get("reviewerID") or obj.get("review_id") or obj.get("id"),
        "product_id": obj.get("asin") or obj.get("product_id") or obj.get("sku"),
        "review_text": obj.get("reviewText") or obj.get("review_text") or obj.get("text") or obj.get("body"),
        "rating": obj.get("overall") or obj.get("rating") or obj.get("stars"),
        "timestamp": obj.get("unixReviewTime") or obj.get("timestamp") or obj.get("time")
    }

def ingest_reviews(path_str):
    p = Path(path_str)
    if not p.exists():
        raise FileNotFoundError(f"{p} not found")

    records = []

    if p.is_file():
        files = [p]
    else:
        files = sorted([f for f in p.glob("**/*.json")])

    for f in files:
        text = f.read_text(encoding="utf8").strip()
        if not text:
            continue

        # Try newline-delimited JSON (each line a JSON object)
        if "\n" in text and text.lstrip().startswith("{"):
            with open(f, "r", encoding="utf8") as fh:
                for line in fh:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        obj = json.loads(line)
                    except json.JSONDecodeError:
                        # skip malformed line
                        continue
                    records.append(_flatten_obj(obj))
        else:
            # maybe it's a JSON array or single object
            try:
                obj = json.loads(text)
                if isinstance(obj, list):
                    for item in obj:
                        records.append(_flatten_obj(item))
                elif isinstance(obj, dict):
                    records.append(_flatten_obj(obj))
            except json.JSONDecodeError:
                # fallback: skip file if unparsable
                print(f"[warn] could not parse {f}; skipping")
                continue

    df = pd.DataFrame(records)
    # normalize timestamp if unix epoch present
    if "timestamp" in df.columns:
        df["timestamp"] = pd.to_datetime(df["timestamp"], unit="s", errors="coerce")

    CURATED_DIR.mkdir(parents=True, exist_ok=True)
    out = CURATED_DIR / "reviews.parquet"
    df.to_parquet(out, index=False)
    print(f"[ingest] Saved reviews -> {out} (rows={len(df)})")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python -m src.ingestion.json_ingest path/to/reviews_or_folder")
        sys.exit(1)
    ingest_reviews(sys.argv[1])
