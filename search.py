import re
import pandas as pd

#col the user is allowed to sort by
SORTABLE = ["risk_score", "price_index", "contract_end_date"]


#extract a number from a value or return None.
def _num(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        
        #if value is text try finding number inside it
        if isinstance(value, str):
            match = re.search(r"-?\d+(?:\.\d+)?", value)
            if match:
                return float(match.group())
        return None


#apply filters extracted by LLM to supplier data
def apply_filters(df, f):
    warnings = []
    out = df.copy() #created copy so original is not changed

    # filter suppliers by region and category
    if f.get("region"):
        out = out[out["region"].str.lower() == str(f["region"]).lower()]
    if f.get("category"):
        out = out[out["category"].str.lower() == str(f["category"]).lower()]

    #extract min and max risk scores
    min_risk, max_risk = _num(f.get("min_risk")), _num(f.get("max_risk"))
    if min_risk is not None:
        out = out[out["risk_score"] > min_risk]
    if max_risk is not None:
        out = out[out["risk_score"] < max_risk]

    # convert requested date range into proper date
    after = pd.to_datetime(f.get("expires_after"), errors="coerce")
    before = pd.to_datetime(f.get("expires_before"), errors="coerce")

    if pd.notna(after) or pd.notna(before):
        # suppliers with no date can't be placed in any time range
        unknown = out[out["contract_end_date"].isna()]
        if len(unknown) > 0:
            warnings.append(
                f"{len(unknown)} supplier(s) matching the other filters have no "
                f"contract end date, so they could not be checked: "
                f"{', '.join(unknown['supplier_name'])}."
            )
        out = out[out["contract_end_date"].notna()]

        # the requested range may go past what the data covers
        data_end = df["contract_end_date"].max()
        if pd.notna(before) and before > data_end:
            warnings.append(
                f"The data only has contract end dates up to {data_end.date()}, "
                f"but the question covers dates up to {before.date()}."
            )

        # Keep suppliers whose contracts end on or after the starting date
        if pd.notna(after):
            out = out[out["contract_end_date"] >= after]
        if pd.notna(before):
            out = out[out["contract_end_date"] <= before]

    # sort matching suppliers if useer requests
    sort_by = f.get("sort_by")
    if sort_by in SORTABLE:
        ascending = str(f.get("sort_order", "desc")).lower() == "asc"
        out = out.sort_values(sort_by, ascending=ascending)
    limit = _num(f.get("limit"))
    if limit:
        out = out.head(int(limit))

    return out, warnings