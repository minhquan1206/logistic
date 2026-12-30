from pathlib import Path
import sqlite3
import pandas as pd

RAW = Path("data/raw")
OUT = Path("data/output")
OUT.mkdir(parents=True, exist_ok=True)


def load_table(name: str) -> pd.DataFrame:
    path = RAW / f"{name}.xlsx"
    xls = pd.ExcelFile(path)
    return pd.read_excel(xls, sheet_name=xls.sheet_names[0])


def main():
    tables = {
        name: load_table(name)
        for name in [
            "customers",
            "drivers",
            "facilities",
            "routes",
            "loads",
            "trips",
            "trucks",
            "trailers",
            "delivery_events",
            "fuel_purchases",
            "maintenance_records",
            "safety_incidents",
            "driver_monthly_metrics",
            "truck_utilization_metrics",
        ]
    }

    # 1. Quick FK & row-count audit
    checks = [
        ("loads", "customer_id", "customers", "customer_id"),
        ("loads", "route_id", "routes", "route_id"),
        ("trips", "load_id", "loads", "load_id"),
        ("delivery_events", "load_id", "loads", "load_id"),
        ("delivery_events", "trip_id", "trips", "trip_id"),
        ("delivery_events", "facility_id", "facilities", "facility_id"),
        ("fuel_purchases", "trip_id", "trips", "trip_id"),
        ("fuel_purchases", "truck_id", "trucks", "truck_id"),
        ("fuel_purchases", "driver_id", "drivers", "driver_id"),
        ("maintenance_records", "truck_id", "trucks", "truck_id"),
        ("safety_incidents", "truck_id", "trucks", "truck_id"),
        ("safety_incidents", "driver_id", "drivers", "driver_id"),
        ("truck_utilization_metrics", "truck_id", "trucks", "truck_id"),
    ]
    print("=== FK AUDIT ===")
    for child, c_col, parent, p_col in checks:
        c_df, p_df = tables[child], tables[parent]
        if c_col in c_df.columns and p_col in p_df.columns:
            valid = set(p_df[p_col].dropna())
            s = c_df[c_col].dropna()
            orphans = int((~s.isin(valid)).sum())
            print(f"{child}.{c_col} -> {parent}.{p_col}: orphans={orphans}")

    # 2. Clean facilities coordinates & operating_hours flag
    fac = tables["facilities"].copy()
    for col in ("latitude", "longitude"):
        if col in fac.columns:
            s = pd.to_numeric(fac[col], errors="coerce")
            fac[f"{col}_clean"] = s.where(s.abs() <= 180, s / 10000.0)
    if "operating_hours" in fac.columns:
        fac["operating_hours_flag"] = fac["operating_hours"].apply(
            lambda x: "EXCEL_DATE_CORRUPTED" if "2026-" in str(x) else "OK"
        )
    tables["facilities_clean"] = fac

    # 3. Clean fuel price_per_gallon using total_cost / gallons when out of range
    fuel = tables["fuel_purchases"].copy()
    for col in ("gallons", "price_per_gallon", "total_cost"):
        if col in fuel.columns:
            fuel[col] = pd.to_numeric(fuel[col], errors="coerce")
    ppg = fuel["price_per_gallon"]
    bad = ppg.isna() | (ppg > 20) | (ppg < 1)
    calc_ppg = fuel["total_cost"] / fuel["gallons"].replace(0, pd.NA)
    fuel["price_per_gallon_clean"] = ppg.where(~bad, calc_ppg)
    fuel["price_anomaly_flag"] = bad.astype(int)
    tables["fuel_purchases_clean"] = fuel

    # 4. Load into SQLite for SQL & BI
    db_path = OUT / "logistics.db"
    conn = sqlite3.connect(db_path)
    for name, df in tables.items():
        df.to_sql(name, conn, if_exists="replace", index=False)
    conn.close()
    print(f"Saved SQLite DB: {db_path}")


if __name__ == "__main__":
    main()