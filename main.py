from loader import load_expenses
from categories import apply_categories
from report import (
    export_cleaned_expenses,
    generate_chart,
    generate_html_report,
    generate_summary,
)

def main():
    print("--- Smart Expense Tracker ---\n")

    filepath = input("Enter path to your CSV file (or press Enter for sample): ").strip()
    if not filepath:
        filepath = "data/sample_expenses.csv"

    df = load_expenses(filepath)
    if df is None:
        return

    df = apply_categories(df)
    export_cleaned_expenses(df)

    summary = generate_summary(df)

    def fmt_amount(v):
        return "—" if v is None else f"{v:,.2f}"

    bc = summary.get("biggest_spending_category")
    bc_label = bc.title() if bc else "—"

    print("\n--- Summary ---")
    print(f"Total spent:                 {summary['total_spent']:,.2f}")
    print(f"Total income:                {summary['total_income']:,.2f}")
    print(f"Net balance:                 {summary['net_balance']:,.2f}")
    print(
        f"Biggest spending category:   {bc_label} "
        f"(total {summary['biggest_spending_category_total']:,.2f})"
    )
    print(f"Average daily spend:         {summary['avg_daily_spend']:,.2f}")
    print(f"Number of transactions:      {summary['num_transactions']}")
    print(f"Highest single expense:      {fmt_amount(summary.get('highest_single_expense'))}")
    print(f"Lowest expense:              {fmt_amount(summary.get('lowest_expense'))}")
    print(f"Expense transactions:        {summary['num_expense_transactions']}")
    print(f"Income transactions:         {summary['num_income_transactions']}")

    print("\n--- Top 5 expense transactions (by amount spent) ---")
    for rec in summary.get("top_five_expenses", []):
        desc = str(rec["description"]).title()
        cat = str(rec["category"]).title()
        sp = rec["spent"]
        print(f"  {sp:>12,.2f}  {cat:<14}  {desc}")

    print("\n--- Spending by category (expenses) ---")
    for category, amount in summary.get("spending_by_category", {}).items():
        print(f"  {category.title():<16} {amount:,.2f}")

    print("\n--- By month ---")
    for rec in summary.get("monthly_summary", []):
        print(
            f"  {rec['month_label']}:  "
            f"spent {rec['total_spent']:>12,.2f}  "
            f"income {rec['total_income']:>12,.2f}  "
            f"net {rec['net_balance']:>12,.2f}  "
            f"({rec['num_expense_transactions']} exp / {rec['num_income_transactions']} inc)"
        )

    generate_chart(df)
    generate_html_report(df, summary)

    print("\nDone! Open output/report.html in your browser to see your full report.")

if __name__ == "__main__":
    main()
