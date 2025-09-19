from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import json, uuid, os
from typing import Optional
from openpyxl import load_workbook

app = FastAPI()

# Allow cross-origin requests from your frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve generated Excel files
app.mount("/files", StaticFiles(directory="."), name="files")

# ---------------- Configuration ---------------- #
KB_PATH = "knowledge_base.json"
TEMPLATE_PATH = "revenue_forecast_with_costs.xlsx"

# <<< EDIT THESE COORDINATES TO MATCH YOUR TEMPLATE >>> #
EXCEL_MAP = {
    "large_customers": {
        "start_row": 8,  # Row where first month of Large customers starts
        "columns": {
            "Month": 2,
            "Sales_Persons": 3,
            "New_Customers": 4,
            "Total_Customers": 5,
            "Revenue": 6,
            "Revenue_MN": 7,
        }
    },
    "smb_customers": {
        "start_row": 30,  # Row where first month of SMB customers starts
        "columns": {
            "Month": 2,
            "New_Customers": 3,
            "Total_Customers": 4,
            "Revenue": 5,
            "Revenue_MN": 6,
        }
    },
    "totals": {
        "start_row": 60,  # Row where totals start
        "columns": {
            "Total_Revenue": 8,
            "Total_Revenue_MN": 9,
        }
    }
}
# ----------------------------------------------------- #

# Validate files
if not os.path.isfile(KB_PATH):
    raise RuntimeError(f"Knowledge base file not found at {KB_PATH}")
if not os.path.isfile(TEMPLATE_PATH):
    raise RuntimeError(f"Excel template file not found at {TEMPLATE_PATH}")

with open(KB_PATH, "r") as f:
    kb = json.load(f)

@app.get("/")
def home():
    return {"message": "Finance AI Backend is running ✅"}

# ---------------- Forecast helpers ---------------- #
def parse_segments(query: str):
    q = (query or "").lower()
    segments = []
    if "large" in q:
        segments.append("large_customers")
    if "smb" in q or "short" in q or "small" in q:
        segments.append("smb_customers")
    if not segments:
        segments = ["large_customers", "smb_customers"]
    return segments

def forecast_segment(seg_key, months):
    seg = kb[seg_key]
    results = []
    total_clients = seg.get("initial_customers", 0)
    avg_revenue = seg.get("revenue_per_customer", seg.get("avg_revenue_per_customer", 0))
    churn_rate = seg.get("churn_rate_per_month", 0)
    sales_persons = seg.get("initial_sales_persons", 1)
    accounts_per_person = seg.get("accounts_signed_per_sales_person", 1)
    marketing_spend = seg.get("marketing_spend_per_month", 0)
    cac = seg.get("cac", 1)
    conversion_rate = seg.get("conversion_rate", 0)

    for month in range(1, months + 1):
        if seg_key == "large_customers":
            hires = seg.get("sales_hire_rate_per_month", 0)
            if month > 1:
                sales_persons += hires
            new_clients = sales_persons * accounts_per_person
        else:
            enquiries = marketing_spend / (cac or 1)
            new_clients = int(enquiries * conversion_rate)

        churned = int(total_clients * churn_rate)
        total_clients = total_clients + new_clients - churned
        revenue = total_clients * avg_revenue

        results.append({
            "Month": month,
            "Sales_Persons": sales_persons,
            "New_Customers": new_clients,
            "Churned": churned,
            "Total_Customers": total_clients,
            "Revenue": revenue,
            "Revenue_MN": round(revenue / 1_000_000, 2)
        })
    return results

# ---------------- Excel writing ---------------- #
def write_forecast_excel_from_template(forecasts, months):
    wb = load_workbook(TEMPLATE_PATH)
    ws = wb.active

    # Large + SMB blocks
    for seg_key in ["large_customers", "smb_customers"]:
        if seg_key not in forecasts:
            continue
        seg_data = forecasts[seg_key]
        map_info = EXCEL_MAP[seg_key]
        start_row = map_info["start_row"]
        cols = map_info["columns"]

        for i, row_data in enumerate(seg_data):
            row = start_row + i
            for field, col in cols.items():
                if field in row_data:
                    ws.cell(row=row, column=col, value=row_data[field])

    # Totals
    total_info = EXCEL_MAP["totals"]
    total_start = total_info["start_row"]
    total_cols = total_info["columns"]

    for month in range(1, months + 1):
        total_revenue = 0
        if "large_customers" in forecasts:
            total_revenue += forecasts["large_customers"][month - 1]["Revenue"]
        if "smb_customers" in forecasts:
            total_revenue += forecasts["smb_customers"][month - 1]["Revenue"]
        row = total_start + month - 1
        ws.cell(row=row, column=total_cols["Total_Revenue"], value=total_revenue)
        ws.cell(row=row, column=total_cols["Total_Revenue_MN"], value=round(total_revenue / 1_000_000, 2))

    filename = f"forecast_{uuid.uuid4().hex[:8]}.xlsx"
    wb.save(filename)
    return filename

# ---------------- API Endpoints ---------------- #
@app.get("/forecast")
def forecast(query: Optional[str] = "both"):
    try:
        months = kb["general"]["forecast_horizon_months"]
        segments = parse_segments(query)
        forecasts = {}
        for seg_key in segments:
            forecasts[seg_key] = forecast_segment(seg_key, months)
        return {"forecasts": forecasts}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/generate_excel")
def generate_excel(query: Optional[str] = "both"):
    try:
        months = kb["general"]["forecast_horizon_months"]
        segments = parse_segments(query)
        forecasts = {}
        for seg_key in segments:
            forecasts[seg_key] = forecast_segment(seg_key, months)
        filename = write_forecast_excel_from_template(forecasts, months)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    download_url = f"http://127.0.0.1:8000/files/{filename}"
    return {"download_link": download_url, "filename": filename}
