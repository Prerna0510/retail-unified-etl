import pandas as pd
from textblob import TextBlob
from pathlib import Path

print("[sample] starting")

p = Path("data/curated/reviews.parquet")
print("[sample] parquet exists:", p.exists())

df = pd.read_parquet(p)
print("[sample] total rows in reviews.parquet:", len(df))

sample = df.head(1000).copy()
sample['review_text'] = sample.get('review_text', "").fillna("")

# compute sentiment
print("[sample] computing sentiment for first 1000 rows...")
sample['sentiment_polarity'] = sample['review_text'].apply(lambda t: TextBlob(str(t)).sentiment.polarity if t else 0.0)

# save
out = Path("data/curated/reviews_enriched_sample.parquet")
sample.to_parquet(out, index=False)

print("[sample] saved sample enriched:", out, "rows:", len(sample))
print(sample[['review_text','sentiment_polarity']].head().to_string())

print("[sample] done")
