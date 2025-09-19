import pandas as pd
import random

def forecast_revenue(months=12, salespeople=5):
    # Assumptions
    large_customer_revenue = 16500
    smb_customer_revenue = 5000
    smb_conversion_rate = 0.45
    smb_cac = 1500
    
    # Tracking results
    records = []
    total_large_customers = 0
    total_smb_customers = 0
    
    for month in range(1, months + 1):
        # Large customers (1-2 per salesperson per month)
        new_large_customers = sum(random.randint(1, 2) for _ in range(salespeople))
        total_large_customers += new_large_customers
        
        # SMB customers (assume each salesperson targets 10 SMB leads)
        smb_leads = salespeople * 10
        new_smb_customers = int(smb_leads * smb_conversion_rate)
        total_smb_customers += new_smb_customers
        
        # Revenues
        revenue_large = total_large_customers * large_customer_revenue
        revenue_smb = total_smb_customers * smb_customer_revenue
        total_revenue = revenue_large + revenue_smb
        
        records.append({
            "Month": month,
            "New Large Customers": new_large_customers,
            "Total Large Customers": total_large_customers,
            "New SMB Customers": new_smb_customers,
            "Total SMB Customers": total_smb_customers,
            "Revenue Large": revenue_large,
            "Revenue SMB": revenue_smb,
            "Total Revenue": total_revenue
        })
    
    # Convert to DataFrame (like Excel)
    df = pd.DataFrame(records)
    return df

# Run calculator
df = forecast_revenue(months=12, salespeople=5)

# Save to Excel
df.to_excel("revenue_forecast.xlsx", index=False)

print(df)
