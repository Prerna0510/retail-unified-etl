# src/enrichment/sentiment_fast.py
"""
Fast sentiment enrichment using VADER.
Usage:
  python -m src.enrichment.sentiment_fast         # default batch 100k
  python -m src.enrichment.sentiment_fast --batch 50000
"""
from pathlib import Path
import argparse
import pandas as pd
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from src.utils.config import CURATED_DIR

def add_sentiment_fast(batch_size: int = 100000):
    CURATED_DIR.mkdir(parents=True, exist_ok=True)
    rev_path = CURATED_DIR / "reviews.parquet"
    if not rev_path.exists():
        raise FileNotFoundError(f"reviews parquet not found: {rev_path}")

    print(f"[enrich_fast] reading: {rev_path}")
    df = pd.read_parquet(rev_path)
    n = len(df)
    print(f"[enrich_fast] total rows: {n}")

    # ensure review_text column
    text_col = "review_text" if "review_text" in df.columns else None
    if not text_col:
        for alt in ("review","text","reviewText","body"):
            if alt in df.columns:
                text_col = alt
                break
    if not text_col:
        print("[enrich_fast] no text column found, creating empty review_text")
        df["review_text"] = ""
        text_col = "review_text"
    else:
        # ensure string type and fill na
        df[text_col] = df[text_col].fillna("").astype(str)
        if text_col != "review_text":
            df["review_text"] = df[text_col]

    analyzer = SentimentIntensityAnalyzer()

    # prepare result column
    results = [0.0] * n

    # process in batches to avoid huge temporary lists
    for start in range(0, n, batch_size):
        end = min(start + batch_size, n)
        batch_texts = df["review_text"].iloc[start:end].tolist()
        # compute compound scores
        batch_scores = []
        for t in batch_texts:
            if not t:
                batch_scores.append(0.0)
            else:
                vs = analyzer.polarity_scores(t)
                batch_scores.append(vs.get("compound", 0.0))
        results[start:end] = batch_scores
        print(f"[enrich_fast] processed rows {start}-{end} ({end}/{n})")

    df["sentiment_polarity"] = results
    out = CURATED_DIR / "reviews_enriched.parquet"
    df.to_parquet(out, index=False)
    print(f"[enrich_fast] saved -> {out} (rows={len(df)})")
    return df

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--batch", type=int, default=100000, help="Batch size for processing (default 100000)")
    args = parser.parse_args()
    add_sentiment_fast(batch_size=args.batch)
