import openpyxl

wb = openpyxl.load_workbook(
    "F:/Google Drive/yourhour_data/YourHour Usage Data Sheet.xlsx", read_only=True
)
ws = wb["Raw Data"]

headers = next(ws.iter_rows(min_row=1, max_row=1, values_only=True))
print("=== Headers ===")
print(headers)

print("\n=== First 5 data rows ===")
for row in ws.iter_rows(min_row=2, max_row=6, values_only=True):
    print(row)

print("\n=== Checking for 2026 dates ===")
count = 0
for row in ws.iter_rows(min_row=2, values_only=True):
    if row[1]:  # row_date
        if hasattr(row[1], "date"):
            row_date = row[1].date()
        else:
            row_date = str(row[1])
        if "2026" in str(row_date):
            print(f"Found 2026: {row}")
            count += 1
            if count > 10:
                break

print(f"\nTotal 2026 rows found: {count}")

print("\n=== Last 5 rows ===")
all_rows = list(ws.iter_rows(min_row=2, values_only=True))
for row in all_rows[-5:]:
    print(row)
wb.close()
