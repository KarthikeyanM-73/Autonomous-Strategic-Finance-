import pandas as pd
import random

def forecast_revenue_costs(months=12, salespeople=5):
    # Assumptions
    large_customer_revenue = 16667
    smb_customer_revenue = 5000
    smb_conversion_rate = 0.45
    smb_cac = 1500
    marketing_spend = 200000
    sales_salary = 8000
    infra_cost = 50000

    # Tracking results
    records = []
    total_large_customers = 0
    total_smb_customers = 0

    for month in range(1, months + 1):
        # Customers
        new_large_customers = sum(random.randint(1, 2) for _ in range(salespeople))
        total_large_customers += new_large_customers

        smb_leads = salespeople * 10
        new_smb_customers = int(smb_leads * smb_conversion_rate)
        total_smb_customers += new_smb_customers

        # Revenues
        revenue_large = total_large_customers * large_customer_revenue
        revenue_smb = total_smb_customers * smb_customer_revenue
        total_revenue = revenue_large + revenue_smb

        # Costs
        cost_marketing = marketing_spend
        cost_cac = new_smb_customers * smb_cac
        cost_salaries = salespeople * sales_salary
        cost_infra = infra_cost
        total_costs = cost_marketing + cost_cac + cost_salaries + cost_infra

        # Profit
        net_profit = total_revenue - total_costs

        records.append({
            "Month": month,
            "New Large Customers": new_large_customers,
            "New SMB Customers": new_smb_customers,
            "Revenue Large": revenue_large,
            "Revenue SMB": revenue_smb,
            "Total Revenue": total_revenue,
            "Total Costs": total_costs,
            "Net Profit": net_profit
        })

    # Convert to DataFrame
    df = pd.DataFrame(records)

    # Add summary row
    summary = {
        "Month": "TOTAL",
        "New Large Customers": df["New Large Customers"].sum(),
        "New SMB Customers": df["New SMB Customers"].sum(),
        "Revenue Large": df["Revenue Large"].iloc[-1],
        "Revenue SMB": df["Revenue SMB"].iloc[-1],
        "Total Revenue": df["Total Revenue"].iloc[-1],
        "Total Costs": df["Total Costs"].sum(),
        "Net Profit": df["Net Profit"].sum()
    }
    df = pd.concat([df, pd.DataFrame([summary])], ignore_index=True)

    return df


if __name__ == "__main__":
    df = forecast_revenue_costs(months=12, salespeople=5)

    # Show on console
    print(df)

    # Save to Excel
    df.to_excel("revenue_forecast_with_costs.xlsx", index=False)
    print("\n✅ Excel file 'revenue_forecast_with_costs.xlsx' generated!")
