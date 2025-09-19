import pandas as pd
import random

# -------- Forecast function (copy from your earlier code) --------
def forecast_revenue_costs(months=12, salespeople=5):
    large_customer_revenue = 16667
    smb_customer_revenue = 5000
    smb_conversion_rate = 0.45
    smb_cac = 1500
    marketing_spend = 200000
    sales_salary = 8000
    infra_cost = 50000

    records = []
    total_large_customers = 0
    total_smb_customers = 0

    for month in range(1, months + 1):
        new_large_customers = sum(random.randint(1, 2) for _ in range(salespeople))
        total_large_customers += new_large_customers

        smb_leads = salespeople * 10
        new_smb_customers = int(smb_leads * smb_conversion_rate)
        total_smb_customers += new_smb_customers

        revenue_large = total_large_customers * large_customer_revenue
        revenue_smb = total_smb_customers * smb_customer_revenue
        total_revenue = revenue_large + revenue_smb

        cost_marketing = marketing_spend
        cost_cac = new_smb_customers * smb_cac
        cost_salaries = salespeople * sales_salary
        cost_infra = infra_cost
        total_costs = cost_marketing + cost_cac + cost_salaries + cost_infra

        net_profit = total_revenue - total_costs

        records.append({
            "Month": month,
            "Total Revenue": total_revenue,
            "Total Costs": total_costs,
            "Net Profit": net_profit
        })

    df = pd.DataFrame(records)
    return df


# -------- Query function --------
def answer_query(query, df):
    query = query.lower()
    
    if "profit" in query:
        return f"Total Net Profit after {len(df)} months = {df['Net Profit'].sum():,.0f}"
    elif "revenue" in query:
        return f"Total Revenue after {len(df)} months = {df['Total Revenue'].sum():,.0f}"
    elif "cost" in query:
        return f"Total Costs after {len(df)} months = {df['Total Costs'].sum():,.0f}"
    elif "month" in query:
        words = query.split()
        for w in words:
            if w.isdigit():
                month = int(w)
                return df.loc[df["Month"] == month, ["Total Revenue", "Net Profit"]].to_string(index=False)
    else:
        return "Sorry, I don’t understand this query yet."


# -------- Main Program --------
if __name__ == "__main__":
    df = forecast_revenue_costs(months=12, salespeople=5)

    print(answer_query("What is profit after 12 months?", df))
    print(answer_query("Show month 6 revenue", df))
    print(answer_query("What are total costs after 12 months?", df))
