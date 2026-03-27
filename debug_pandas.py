import pandas as pd
import openpyxl
from datetime import date

# Read using pandas (which can handle OLE2)
print("=== Reading with pandas ===")
try:
    df = pd.read_excel("F:/Google Drive/yourhour_data/YourHour Usage Data Sheet.xlsx")
    print(f"Columns: {list(df.columns)}")
    print(f"\nShape: {df.shape}")
    print(f"\nLast 10 rows:")
    print(df.tail(10))
    print(f"\nDate column unique values (last 20):")
    print(df["Date"].unique()[-20:])
except Exception as e:
    print(f"Error: {e}")

# Also try pandas on converted file
print("\n\n=== Reading converted file with pandas ===")
df2 = pd.read_excel(
    "F:/Google Drive/yourhour_data/YourHour Usage Data Sheet.converted.xlsx"
)
print(f"Shape: {df2.shape}")
print(f"\nLast 10 rows:")
print(df2.tail(10))
print(f"\nDate column unique values (last 20):")
print(df2["Date"].unique()[-20:])
