import pandas as pd
from datetime import datetime

# Read original .xls with pandas
df_orig = pd.read_excel("F:/Google Drive/yourhour_data/YourHour Usage Data Sheet.xlsx")
print("=== Original file (pandas) ===")
print(f"Date dtype: {df_orig['Date'].dtype}")
print(f"First 5 dates: {list(df_orig['Date'].head())}")

# Convert as main.py does
new_path = "F:/Google Drive/yourhour_data/YourHour Usage Data Sheet.converted.xlsx"
df_orig.to_excel(new_path, index=False, sheet_name="Raw Data")

# Read converted file
df_converted = pd.read_excel(new_path)
print("\n=== Converted file (pandas) ===")
print(f"Date dtype: {df_converted['Date'].dtype}")
print(f"First 5 dates: {list(df_converted['Date'].head())}")

# Now read with openpyxl (how fetch.py reads it)
import openpyxl

wb = openpyxl.load_workbook(new_path, read_only=True)
ws = wb["Raw Data"]
print("\n=== Converted file (openpyxl) ===")
headers = next(ws.iter_rows(min_row=1, values_only=True))
print(f"Headers: {headers}")
for row in ws.iter_rows(min_row=2, max_row=6, values_only=True):
    print(f"  row[1] = {row[1]} (type: {type(row[1]).__name__})")
wb.close()
