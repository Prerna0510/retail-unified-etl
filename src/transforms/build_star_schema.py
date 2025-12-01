# src/transforms/build_star_schema.py
"""
Build a simple star schema from curated/parquet inputs:
- inputs: data/curated/transactions.parquet and data/curated/reviews.parquet (reviews optional)
- outputs: dim_product.parquet, dim_customer.parquet, fact_sales.parquet
Run:
  python -m src.transforms.build_star_schema
"""
from pathlib import Path
import pandas as pd
from src.utils.config import CURATED_DIR

def _first_match(cols, candidates):
    for c in candidates:
        if c in cols:
            return c
    return None

def build_star_schema():
    CURATED_DIR.mkdir(parents=True, exist_ok=True)
    tx_path = CURATED_DIR / "transactions.parquet"
    if not tx_path.exists():
        raise FileNotFoundError(f"transactions parquet not found: {tx_path}")

    tx = pd.read_parquet(tx_path)
    # normalize column names map (keep originals in df but create convenience mapping)
    cols = list(tx.columns)
    lower_map = {c.lower().strip(): c for c in cols}

    # helper to find the actual column name by trying common variants
    def find_name(cands):
        for cand in cands:
            cand_l = cand.lower()
            if cand_l in lower_map:
                return lower_map[cand_l]
        return None

    # identify key columns heuristically
    order_id_col = find_name(["order id","order_id","orderid","order"])
    order_date_col = find_name(["order date","order_date","orderdate","date"])
    cust_id_col = find_name(["customer id", "customer_id", "cust id", "cust_id","customerid", "Customer ID"])
    cust_name_col = find_name(["customer name", "customer_name", "name","Customer Name"])
    prod_id_col = find_name(["product id","product_id","productid","sku","asin"])
    prod_name_col = find_name(["product name","product_name","title","item name"])
    category_col = find_name(["category","product category","subcategory","sub-category","category name"])
    sales_col = find_name(["sales","revenue","amount","price"])
    qty_col = find_name(["quantity","qty"])

    # BUILD dim_product
    prod_cols = [c for c in (prod_id_col, prod_name_col, category_col) if c]
    if prod_cols:
        dim_product = tx[prod_cols].drop_duplicates().rename(columns={
            prod_id_col: "product_id",
            prod_name_col: "product_name",
            category_col: "category"
        })
    else:
        dim_product = pd.DataFrame(columns=["product_id","product_name","category"])

    # BUILD dim_customer
    # BUILD dim_customer (use real customer id/name if present; otherwise create synthetic ones)
    # try to detect customer id / name using common variants
    cust_cols = []
    cust_id_candidate = find_name([
        "customer id", "customer_id", "cust id", "cust_id",
        "customerid", "Customer ID"
    ])
    cust_name_candidate = find_name([
        "customer name", "customer_name", "name",
        "Customer Name"
    ])

    if cust_id_candidate:
        # we have a real customer id (and maybe name)
        cols_to_use = [cust_id_candidate]
        if cust_name_candidate:
            cols_to_use.append(cust_name_candidate)
        dim_customer = tx[cols_to_use].drop_duplicates().rename(columns={
            cust_id_candidate: "customer_id",
            **({cust_name_candidate: "customer_name"} if cust_name_candidate else {})
        })
    else:
        # fallback: synthesize a customer dimension from location fields (City+State+Postal Code)
        city_col = find_name(["city","City"])
        state_col = find_name(["state","State"])
        postal_col = find_name(["postal code","postal_code","zip","Zip","Postal Code"])
        if city_col or state_col or postal_col:
            # build synthetic id and name
            def make_cust_row(r):
                city = str(r.get(city_col, "")).strip() if city_col else ""
                state = str(r.get(state_col, "")).strip() if state_col else ""
                postal = str(r.get(postal_col, "")).strip() if postal_col else ""
                cust_id = "|".join([v for v in [city, state, postal] if v]) or "unknown"
                cust_name = ", ".join([v for v in [city, state] if v]) or cust_id
                return {"customer_id": cust_id, "customer_name": cust_name}
            # create a DataFrame of unique location combinations
            loc_df = tx[[c for c in [city_col, state_col, postal_col] if c]].drop_duplicates()
            # map each row to synthetic id/name
            cust_rows = [make_cust_row(row) for _, row in loc_df.iterrows()]
            dim_customer = pd.DataFrame(cust_rows)[["customer_id","customer_name"]]
        else:
            # final fallback: empty customer table with canonical columns
            dim_customer = pd.DataFrame(columns=["customer_id","customer_name"])


    # BUILD fact_sales (include additional contextual columns for analytics)
    fact_cols = []
    col_renames = {}

    # core dims / metrics we want
    if order_id_col:
        fact_cols.append(order_id_col); col_renames[order_id_col] = "order_id"
    if order_date_col:
        fact_cols.append(order_date_col); col_renames[order_date_col] = "order_date"
    if cust_id_col:
        fact_cols.append(cust_id_col); col_renames[cust_id_col] = "customer_id"
    if prod_id_col:
        fact_cols.append(prod_id_col); col_renames[prod_id_col] = "product_id"

    # always include sales/quantity if present
    if sales_col:
        fact_cols.append(sales_col); col_renames[sales_col] = "sales"
    if qty_col:
        fact_cols.append(qty_col); col_renames[qty_col] = "quantity"

    # include useful contextual columns if present in the transactions file
    # (these let us later group/visualize without joining on product_id)
    for ctx in ["Category", "category", "Sub-Category", "Sub Category", "Product Name", "Product", "City", "State", "Postal Code"]:
        if ctx in tx.columns and ctx not in fact_cols:
            fact_cols.append(ctx)

    if fact_cols:
        fact_sales = tx[fact_cols].copy().rename(columns=col_renames)
        # parse dates if available
        if "order_date" in fact_sales.columns:
            fact_sales["order_date"] = pd.to_datetime(fact_sales["order_date"], errors="coerce")
        # canonicalize ids to string
        for idcol in ("order_id","customer_id","product_id"):
            if idcol in fact_sales.columns:
                fact_sales[idcol] = fact_sales[idcol].astype(str)
    else:
        fact_sales = pd.DataFrame(columns=["order_id","order_date","customer_id","product_id","sales","quantity"])


    # Save outputs
    dim_product.to_parquet(CURATED_DIR / "dim_product.parquet", index=False)
    dim_customer.to_parquet(CURATED_DIR / "dim_customer.parquet", index=False)
    fact_sales.to_parquet(CURATED_DIR / "fact_sales.parquet", index=False)

    print(f"[transform] dim_product rows={len(dim_product)}")
    print(f"[transform] dim_customer rows={len(dim_customer)}")
    print(f"[transform] fact_sales rows={len(fact_sales)}")
    return dim_product, dim_customer, fact_sales

if __name__ == "__main__":
    build_star_schema()
