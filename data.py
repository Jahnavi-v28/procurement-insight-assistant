import pandas as pd

#col names in csv file
COLUMNS = ["supplier_name", "category", "region", "risk_score",
           "price_index", "contract_end_date", "notes"]

#reads file and prepared supplier data
def load_suppliers(path="suppliers.csv"):
    rows = [] #store supplier records
    with open(path, encoding="utf-8") as f:
        next(f)  # skip the header line
        for line in f:
            line = line.strip()
            if not line:
                continue
            # split on the first 6 commas only; everything left is the notes
            rows.append(line.split(",", 6))

    #convert supplier records to pandas df
    df = pd.DataFrame(rows, columns=COLUMNS)
    df["notes"] = df["notes"].str.strip().str.rstrip(",")
    
    #text to numbers
    df["risk_score"] = pd.to_numeric(df["risk_score"])
    df["price_index"] = pd.to_numeric(df["price_index"])
    
    #contract dates to proper date format, invalid dates are treated are missing values
    df["contract_end_date"] = pd.to_datetime(df["contract_end_date"], errors="coerce")
    df.insert(0, "id", range(1, len(df) + 1))  # row id, used for citations
    return df


if __name__ == "__main__":
    df = load_suppliers()
    print(df.shape)
    print(df.dtypes)
    print(df.head(6).to_string())
    print("Missing dates:", df["contract_end_date"].isna().sum())
    print("Earliest:", df["contract_end_date"].min().date(),
          "Latest:", df["contract_end_date"].max().date())
    print("Already expired as of 2026-12-17:",
          (df["contract_end_date"] < "2026-12-17").sum())
    print("Expiring 2026-12-17 to 2027-06-17:",
          df[(df.contract_end_date >= "2026-12-17") & (df.contract_end_date <= "2027-06-17")].supplier_name.tolist())