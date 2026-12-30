from pathlib import Path
import openpyxl

RAW = Path("data/raw")
files = sorted(RAW.glob("*.xlsx"))
print(f"Found {len(files)} xlsx files:")
for f in files:
    wb = openpyxl.load_workbook(f, read_only=True)
    ws = wb.active
    rows = ws.iter_rows(values_only=True)
    hdr = list(next(rows))
    cnt = sum(1 for _ in rows)
    wb.close()
    print(f"  {f.name:35s} | rows={cnt:7d} | cols={len(hdr):2d}")