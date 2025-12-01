# src/enrichment/sentiment.py
"""
Add sentiment polarity to reviews and save reviews_enriched.parquet

Usage:
  python -m src.enrichment.sentiment
"""
from pathlib import Path
from textblob import TextBlob
import pandas as pd
from src.utils.config import CURATED_DIR

def add_sentiment():
    CURATED_DIR.mkdir(parents=True, exist_ok=True)
    rev_path = CURATED_DIR / "reviews.parquet"
    if not rev_path.exists():
        raise FileNotFoundError(f"reviews parquet not found: {rev_path}")

    df = pd.read_parquet(rev_path)
    # Ensure review_text exists
    if "review_text" not in df.columns:
        # fallback: try common alternatives
        for alt in ("review","text","reviewText","body"):
            if alt in df.columns:
                df["review_text"] = df[alt].astype(str)
                break
        else:
            df["review_text"] = ""

    # Compute a simple polarity score (-1..1) using TextBlob
    df["sentiment_polarity"] = df["review_text"].fillna("").apply(lambda t: TextBlob(str(t)).sentiment.polarity if t else 0.0)

    out = CURATED_DIR / "reviews_enriched.parquet"
    df.to_parquet(out, index=False)
    print(f"[enrich] Saved enriched reviews -> {out} (rows={len(df)})")
    return df

if __name__ == "__main__":
    add_sentiment()
