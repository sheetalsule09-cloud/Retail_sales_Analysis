"""Retail Sales Analysis. Run with: python analysis.py"""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

ROOT = Path(__file__).resolve().parent
DATA_FILE = ROOT / "data" / "retail_sales.csv"
OUTPUT_DIR = ROOT / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)


def load_data():
    df = pd.read_csv(DATA_FILE)
    df["Order_Date"] = pd.to_datetime(df["Order_Date"], errors="coerce")
    df["Month"] = df["Order_Date"].dt.to_period("M").astype(str)
    # Illustrative estimate only: assumes a 20% profit margin.
    df["Profit_Estimate"] = df["Sales"] * 0.20
    return df


def print_kpis(df):
    revenue = df["Sales"].sum()
    orders = df["Order_ID"].nunique()
    print("\n========== RETAIL SALES SUMMARY ==========")
    print(f"Total revenue       : Rs. {revenue:,.2f}")
    print(f"Total orders        : {orders:,}")
    print(f"Units sold          : {df['Quantity'].sum():,}")
    print(f"Average order value : Rs. {revenue / orders:,.2f}" if orders else "Average order value : Rs. 0.00")
    print(f"Estimated profit*   : Rs. {df['Profit_Estimate'].sum():,.2f}")
    print("*Illustrative estimate based on an assumed 20% margin.")
    for column in ["Category", "Product", "City", "Sales_Channel"]:
        print(f"\nRevenue by {column}:")
        print(df.groupby(column)["Sales"].sum().sort_values(ascending=False).round(2))


def create_charts(df):
    sns.set_theme(style="whitegrid")

    monthly = df.groupby("Month", as_index=False)["Sales"].sum()
    plt.figure(figsize=(12, 5))
    sns.lineplot(data=monthly, x="Month", y="Sales", marker="o")
    plt.title("Monthly Revenue Trend")
    plt.xlabel("Month")
    plt.ylabel("Revenue (Rs.)")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "monthly_revenue.png", dpi=150)
    plt.close()

    for field, filename, title in [
        ("Category", "category_revenue.png", "Revenue by Product Category"),
        ("City", "city_revenue.png", "Revenue by City"),
    ]:
        summary = df.groupby(field, as_index=False)["Sales"].sum().sort_values("Sales", ascending=False)
        plt.figure(figsize=(9, 5))
        sns.barplot(data=summary, x=field, y="Sales")
        plt.title(title)
        plt.xlabel(field)
        plt.ylabel("Revenue (Rs.)")
        plt.xticks(rotation=25)
        plt.tight_layout()
        plt.savefig(OUTPUT_DIR / filename, dpi=150)
        plt.close()

    channel = df.groupby("Sales_Channel")["Sales"].sum()
    plt.figure(figsize=(6, 5))
    plt.pie(channel.values, labels=channel.index, autopct="%1.1f%%", startangle=90)
    plt.title("Revenue Share by Sales Channel")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "channel_share.png", dpi=150)
    plt.close()


def export_summary_tables(df):
    df.groupby("Category", as_index=False).agg(
        Total_Revenue=("Sales", "sum"), Units_Sold=("Quantity", "sum"),
        Orders=("Order_ID", "nunique")
    ).sort_values("Total_Revenue", ascending=False).to_csv(
        OUTPUT_DIR / "category_summary.csv", index=False
    )
    df.groupby("City", as_index=False).agg(
        Total_Revenue=("Sales", "sum"), Orders=("Order_ID", "nunique")
    ).sort_values("Total_Revenue", ascending=False).to_csv(
        OUTPUT_DIR / "city_summary.csv", index=False
    )


def main():
    if not DATA_FILE.exists():
        raise FileNotFoundError(f"Dataset not found: {DATA_FILE}")
    df = load_data()
    print("Dataset shape:", df.shape)
    print("\nMissing values:\n", df.isnull().sum())
    print("\nDuplicate rows:", df.duplicated().sum())
    print_kpis(df)
    create_charts(df)
    export_summary_tables(df)
    print(f"\nAnalysis complete. Charts and summary tables saved in: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
