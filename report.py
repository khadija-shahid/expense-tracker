import os
from datetime import datetime

import matplotlib.dates as mdates
import matplotlib.pyplot as plt

CHART_COLORS = [
    "#6b3d2e",
    "#8b6f47",
    "#a67c52",
    "#5c5346",
    "#9c7b63",
    "#7d5a4a",
    "#4a6751",
]

DEFAULT_BAR_CHART_PATH = "output/chart.png"
DEFAULT_PIE_CHART_PATH = "output/category_pie.png"
DEFAULT_DAILY_CHART_PATH = "output/daily_spending.png"
DEFAULT_CLEANED_CSV_PATH = "output/cleaned_expenses.csv"


def export_cleaned_expenses(df, output_path: str = DEFAULT_CLEANED_CSV_PATH) -> None:
    """
    Write cleaned, categorised rows to CSV with columns:
    Date, Description, Amount, Category
    """
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    export_df = df.copy()
    export_df["Date"] = export_df["date"].dt.strftime("%Y-%m-%d")
    export_df = export_df.rename(
        columns={
            "description": "Description",
            "amount": "Amount",
            "category": "Category",
        }
    )
    export_df = export_df[["Date", "Description", "Amount", "Category"]]
    export_df.to_csv(output_path, index=False)
    print(f"Cleaned data saved to {output_path}")


def _build_monthly_summary(df):
    """
    One row per calendar month in the data: spending, income, net, and txn counts.
    """
    if df.empty:
        return []
    periods = sorted(df["date"].dt.to_period("M").unique())
    rows = []
    for period in periods:
        mask = df["date"].dt.to_period("M") == period
        sub = df.loc[mask]
        exp_part = sub[sub["amount"] < 0]
        inc_part = sub[sub["amount"] > 0]
        spent = float(-exp_part["amount"].sum()) if not exp_part.empty else 0.0
        inc_amt = float(inc_part["amount"].sum()) if not inc_part.empty else 0.0
        month_label = datetime(period.year, period.month, 1).strftime("%b %Y")
        rows.append(
            {
                "month_key": str(period),
                "month_label": month_label,
                "total_spent": round(spent, 2),
                "total_income": round(inc_amt, 2),
                "net_balance": round(inc_amt - spent, 2),
                "num_expense_transactions": len(exp_part),
                "num_income_transactions": len(inc_part),
            }
        )
    return rows


def generate_summary(df):
    expenses = df[df["amount"] < 0].copy()
    income = df[df["amount"] > 0].copy()

    total_spent = float(-expenses["amount"].sum()) if not expenses.empty else 0.0
    total_income = float(income["amount"].sum()) if not income.empty else 0.0

    if not expenses.empty:
        daily_totals = expenses.groupby(expenses["date"].dt.normalize())["amount"].sum()
        avg_daily_spend = float(daily_totals.abs().mean())
    else:
        avg_daily_spend = 0.0

    if not expenses.empty:
        category_sums = expenses.groupby("category")["amount"].sum().abs()
        category_sums = category_sums.sort_values(ascending=False)
        spending_by_category = {
            str(cat): round(float(amt), 2) for cat, amt in category_sums.items()
        }
        biggest_spending_category = category_sums.index[0]
        biggest_spending_category_total = float(category_sums.iloc[0])
        spent_magnitudes = -expenses["amount"]
        highest_single_expense = float(spent_magnitudes.max())
        lowest_expense = float(spent_magnitudes.min())
    else:
        spending_by_category = {}
        biggest_spending_category = None
        biggest_spending_category_total = 0.0
        highest_single_expense = None
        lowest_expense = None

    net_balance = total_income - total_spent

    top_five_expenses: list[dict] = []
    if not expenses.empty:
        ranked = expenses.copy()
        ranked["spent"] = ranked["amount"].abs()
        ranked = ranked.sort_values("spent", ascending=False).head(5)
        for _, row in ranked.iterrows():
            top_five_expenses.append(
                {
                    "date": row["date"],
                    "description": row["description"],
                    "category": row["category"],
                    "amount": float(row["amount"]),
                    "spent": float(row["spent"]),
                }
            )

    monthly_summary = _build_monthly_summary(df)

    summary = {
        "total_spent": round(total_spent, 2),
        "total_income": round(total_income, 2),
        "net_balance": round(net_balance, 2),
        "biggest_spending_category": biggest_spending_category,
        "biggest_spending_category_total": round(biggest_spending_category_total, 2),
        "avg_daily_spend": round(avg_daily_spend, 2),
        "num_transactions": len(df),
        "highest_single_expense": (
            round(highest_single_expense, 2)
            if highest_single_expense is not None
            else None
        ),
        "lowest_expense": (
            round(lowest_expense, 2) if lowest_expense is not None else None
        ),
        "num_expense_transactions": len(expenses),
        "num_income_transactions": len(income),
        "spending_by_category": spending_by_category,
        "top_five_expenses": top_five_expenses,
        "monthly_summary": monthly_summary,
        "month_count": len(monthly_summary),
    }
    return summary

def _save_empty_chart_figure(message: str, path: str) -> None:
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.text(0.5, 0.5, message, ha="center", va="center", fontsize=12)
    ax.axis("off")
    plt.tight_layout()
    plt.savefig(path)
    plt.close()
    print(f"Chart saved to {path}")


def generate_chart(
    df,
    output_path: str = DEFAULT_BAR_CHART_PATH,
    pie_output_path: str = DEFAULT_PIE_CHART_PATH,
    daily_output_path: str = DEFAULT_DAILY_CHART_PATH,
):
    """
    Build category bar + pie charts and a daily spending-over-time line chart.
    Saved under output/ and referenced by the HTML report.
    """
    os.makedirs("output", exist_ok=True)
    expenses = df[df["amount"] < 0]

    if expenses.empty:
        _save_empty_chart_figure(
            "No expense rows (negative amounts) for bar chart.", output_path
        )
        _save_empty_chart_figure(
            "No expense rows for category distribution.", pie_output_path
        )
        _save_empty_chart_figure(
            "No expense rows for daily spending chart.", daily_output_path
        )
        return

    category_totals = (
        expenses.groupby("category")["amount"].sum().abs().sort_values(ascending=False)
    )
    n = len(category_totals)
    colors = CHART_COLORS[:n]

    # Bar chart — spending amount by category
    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(category_totals.index, category_totals.values, color=colors)
    ax.set_title(
        "Spending by Category (expenses only)",
        fontsize=14,
        fontweight="bold",
    )
    ax.set_xlabel("Category")
    ax.set_ylabel("Amount Spent")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    for bar, val in zip(bars, category_totals.values):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.5,
            f"{val:.2f}",
            ha="center",
            va="bottom",
            fontsize=9,
        )

    plt.tight_layout()
    plt.savefig(output_path)
    plt.close()
    print(f"Chart saved to {output_path}")

    # Pie chart — percentage distribution of spending across categories
    labels = [str(idx).replace("_", " ").title() for idx in category_totals.index]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.pie(
        category_totals.values,
        labels=labels,
        autopct="%1.1f%%",
        colors=colors,
        startangle=90,
        wedgeprops={"edgecolor": "white", "linewidth": 0.8},
    )
    ax.set_title(
        "Category distribution (% of total spending)",
        fontsize=14,
        fontweight="bold",
    )
    ax.axis("equal")
    plt.tight_layout()
    plt.savefig(pie_output_path)
    plt.close()
    print(f"Pie chart saved to {pie_output_path}")

    # Daily spending — group by calendar day, sum expense amounts, plot as positive totals
    daily_spend = (
        expenses.groupby(expenses["date"].dt.normalize())["amount"]
        .sum()
        .abs()
        .sort_index()
    )
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(
        daily_spend.index,
        daily_spend.values,
        color=CHART_COLORS[0],
        marker="o",
        linewidth=2,
        markersize=5,
    )
    ax.set_title(
        "Daily spending (expenses only)",
        fontsize=14,
        fontweight="bold",
    )
    ax.set_xlabel("Date")
    ax.set_ylabel("Amount spent")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m-%d"))
    fig.autofmt_xdate(rotation=35)
    plt.tight_layout()
    plt.savefig(daily_output_path)
    plt.close()
    print(f"Daily spending chart saved to {daily_output_path}")

def generate_html_report(df, summary, output_path="output/report.html"):
    os.makedirs("output", exist_ok=True)

    rows = ""
    for _, row in df.iterrows():
        rows += f"""
        <tr>
            <td>{row['date'].strftime('%Y-%m-%d')}</td>
            <td>{row['description'].title()}</td>
            <td>{row['category'].title()}</td>
            <td class="num">{row['amount']:.2f}</td>
        </tr>"""

    big_cat = summary.get("biggest_spending_category")
    top_cat_label = big_cat.title() if big_cat else "—"

    def fmt_optional(v):
        if v is None:
            return "—"
        return f"{v:.2f}"

    category_rows = ""
    for cat, amt in summary.get("spending_by_category", {}).items():
        category_rows += f"""
        <tr>
            <td>{cat.title()}</td>
            <td class="num">{amt:.2f}</td>
        </tr>"""

    top5_rows = ""
    for rec in summary.get("top_five_expenses", []):
        dt = rec["date"]
        date_str = dt.strftime("%Y-%m-%d") if hasattr(dt, "strftime") else str(dt)
        top5_rows += f"""
        <tr>
            <td>{date_str}</td>
            <td>{str(rec['description']).title()}</td>
            <td>{str(rec['category']).title()}</td>
            <td class="num">{rec['spent']:.2f}</td>
        </tr>"""

    monthly_rows = ""
    for rec in summary.get("monthly_summary", []):
        monthly_rows += f"""
        <tr>
            <td>{rec['month_label']}</td>
            <td class="num">{rec['total_spent']:.2f}</td>
            <td class="num">{rec['total_income']:.2f}</td>
            <td class="num">{rec['net_balance']:.2f}</td>
            <td class="num">{rec['num_expense_transactions']}</td>
            <td class="num">{rec['num_income_transactions']}</td>
        </tr>"""

    if not monthly_rows.strip():
        monthly_rows = (
            '<tr><td colspan="6" class="empty">No transactions to summarise by month.</td></tr>'
        )

    if not category_rows.strip():
        category_rows = (
            '<tr><td colspan="2" class="empty">No expense data for categories.</td></tr>'
        )
    if not top5_rows.strip():
        top5_rows = '<tr><td colspan="4" class="empty">No expense transactions.</td></tr>'
    if not rows.strip():
        rows = '<tr><td colspan="4" class="empty">No transactions loaded.</td></tr>'

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Expense report</title>
    <style>
        :root {{
            --bg: #e8e0d4;
            --paper: #fffdf8;
            --text: #1f1a16;
            --muted: #5a5248;
            --rule: #c4b8a6;
            --ink: #2c2218;
            --rust: #6b3d2e;
            --rust-deep: #4a2c24;
        }}
        * {{ box-sizing: border-box; }}
        html {{ scroll-behavior: smooth; }}
        body {{
            margin: 0;
            font-family: "Times New Roman", Times, "Liberation Serif", Georgia, "Noto Serif", serif;
            background: var(--bg);
            color: var(--text);
            line-height: 1.55;
            font-size: 1.02rem;
        }}
        .dashboard {{
            max-width: 1120px;
            margin: 0 auto;
            padding: 28px 22px 56px;
        }}
        .dashboard-header {{
            background: var(--paper);
            color: var(--ink);
            padding: 36px 40px 32px;
            margin-bottom: 32px;
            border: 1px solid var(--rule);
            border-top: 4px solid var(--rust-deep);
            box-shadow: 0 1px 3px rgba(20, 14, 10, 0.06);
        }}
        .dashboard-header h1 {{
            margin: 0 0 12px;
            font-size: 2rem;
            font-weight: 400;
            letter-spacing: 0.02em;
            color: var(--rust-deep);
            font-family: Georgia, "Times New Roman", Times, serif;
        }}
        .dashboard-header p {{
            margin: 0;
            max-width: 38rem;
            color: var(--muted);
            font-size: 1rem;
        }}
        .section {{
            background: var(--paper);
            padding: 26px 28px 30px;
            margin-bottom: 28px;
            border: 1px solid var(--rule);
            box-shadow: 0 1px 2px rgba(30, 22, 16, 0.04);
        }}
        .section-head {{
            margin-bottom: 18px;
            padding-bottom: 10px;
            border-bottom: 1px solid var(--rule);
        }}
        .section-title {{
            margin: 0 0 6px;
            font-size: 1.2rem;
            font-weight: 600;
            color: var(--rust-deep);
            letter-spacing: 0.03em;
        }}
        .section-title span {{ display: none; }}
        .section-desc {{
            margin: 0;
            font-size: 0.95rem;
            color: var(--muted);
        }}

        .summary-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(188px, 1fr));
            gap: 14px;
        }}
        .card {{
            background: #faf7f2;
            padding: 16px 14px;
            text-align: center;
            border: 1px solid var(--rule);
        }}
        .card h3 {{
            margin: 0;
            font-size: 0.78rem;
            font-weight: 600;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            color: var(--muted);
        }}
        .card .value {{
            margin: 10px 0 0;
            font-size: 1.35rem;
            font-weight: 600;
            color: var(--rust);
            font-variant-numeric: tabular-nums;
        }}
        .card .sub {{
            margin: 8px 0 0;
            font-size: 0.82rem;
            color: var(--muted);
            font-weight: normal;
            line-height: 1.3;
        }}

        .table-wrap {{
            overflow-x: auto;
            border: 1px solid var(--rule);
        }}
        table.data {{
            width: 100%;
            border-collapse: collapse;
            font-size: 0.95rem;
        }}
        table.data th {{
            background: var(--rust-deep);
            color: #f5f0e8;
            padding: 11px 12px;
            text-align: left;
            font-weight: 600;
            white-space: nowrap;
            border-bottom: 2px solid var(--rust);
        }}
        table.data td {{
            padding: 10px 12px;
            border-bottom: 1px solid var(--rule);
            vertical-align: top;
        }}
        table.data td.num {{
            text-align: right;
            font-variant-numeric: tabular-nums;
        }}
        table.data tr:nth-child(even) td {{ background: rgba(245, 240, 232, 0.45); }}
        table.data tr:last-child td {{ border-bottom: none; }}
        table.data td.empty {{
            text-align: center;
            color: var(--muted);
            font-style: italic;
            padding: 22px;
        }}

        .charts-row {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 18px;
            margin-bottom: 18px;
        }}
        @media (max-width: 860px) {{
            .charts-row {{ grid-template-columns: 1fr; }}
        }}
        .chart-panel {{
            border: 1px solid var(--rule);
            padding: 14px;
            background: #faf7f2;
        }}
        .chart-panel img {{
            display: block;
            width: 100%;
            height: auto;
        }}
        .chart-panel h4 {{
            margin: 0 0 10px;
            font-size: 0.88rem;
            font-weight: 600;
            color: var(--rust-deep);
            letter-spacing: 0.04em;
        }}
        .chart-full {{
            border: 1px solid var(--rule);
            padding: 14px;
            background: #faf7f2;
        }}
        .chart-full h4 {{
            margin: 0 0 10px;
            font-size: 0.88rem;
            font-weight: 600;
            color: var(--rust-deep);
        }}
        .chart-full img {{
            display: block;
            width: 100%;
            height: auto;
        }}
        footer.report-foot {{
            text-align: center;
            font-size: 0.85rem;
            color: var(--muted);
            margin-top: 12px;
            padding: 16px 12px;
            border-top: 1px solid var(--rule);
        }}

        .reveal {{
            opacity: 0;
            transform: translateY(1.25rem);
            transition: opacity 0.7s ease, transform 0.7s ease;
        }}
        .reveal.is-visible {{
            opacity: 1;
            transform: translateY(0);
        }}
        @media (prefers-reduced-motion: reduce) {{
            html {{ scroll-behavior: auto; }}
            .reveal {{
                opacity: 1;
                transform: none;
                transition: none;
            }}
        }}
    </style>
</head>
<body>
<main class="dashboard">
    <header class="dashboard-header reveal">
        <h1>Expense report</h1>
        <p>Overview of spending, income, categories, and trends. Expense rows use negative amounts;
        income uses positive amounts.</p>
    </header>

    <section class="section reveal" aria-labelledby="summary-heading">
        <div class="section-head">
            <h2 id="summary-heading" class="section-title"><span></span>Summary</h2>
            <p class="section-desc">Key totals and transaction counts at a glance.</p>
        </div>
        <div class="summary-grid">
            <div class="card"><h3>Total spent</h3><p class="value">{summary['total_spent']}</p></div>
            <div class="card"><h3>Total income</h3><p class="value">{summary['total_income']}</p></div>
            <div class="card"><h3>Net balance</h3><p class="value">{summary['net_balance']}</p>
                <p class="sub">income minus spending</p></div>
            <div class="card"><h3>Biggest spending category</h3><p class="value">{top_cat_label}</p>
                <p class="sub">total in category: {summary['biggest_spending_category_total']}</p></div>
            <div class="card"><h3>Average daily spend</h3><p class="value">{summary['avg_daily_spend']}</p>
                <p class="sub">expenses only</p></div>
            <div class="card"><h3>All transactions</h3><p class="value">{summary['num_transactions']}</p></div>
            <div class="card"><h3>Highest single expense</h3><p class="value">{fmt_optional(summary.get('highest_single_expense'))}</p></div>
            <div class="card"><h3>Lowest expense</h3><p class="value">{fmt_optional(summary.get('lowest_expense'))}</p>
                <p class="sub">smallest spending amount</p></div>
            <div class="card"><h3>Expense transactions</h3><p class="value">{summary['num_expense_transactions']}</p></div>
            <div class="card"><h3>Income transactions</h3><p class="value">{summary['num_income_transactions']}</p></div>
        </div>
    </section>

    <section class="section reveal" aria-labelledby="monthly-heading">
        <div class="section-head">
            <h2 id="monthly-heading" class="section-title"><span></span>Monthly summary</h2>
            <p class="section-desc">Spending, income, and net balance for each calendar month in this file
                ({summary.get("month_count", 0)} month{'s' if summary.get('month_count', 0) != 1 else ''}).</p>
        </div>
        <div class="table-wrap">
            <table class="data">
                <thead><tr><th>Month</th><th>Total spent</th><th>Total income</th><th>Net balance</th><th>Expense txns</th><th>Income txns</th></tr></thead>
                <tbody>{monthly_rows}</tbody>
            </table>
        </div>
    </section>

    <section class="section reveal" aria-labelledby="categories-heading">
        <div class="section-head">
            <h2 id="categories-heading" class="section-title"><span></span>Category totals</h2>
            <p class="section-desc">Total spending per category from expense transactions only.</p>
        </div>
        <div class="table-wrap">
            <table class="data">
                <thead><tr><th>Category</th><th>Total spent</th></tr></thead>
                <tbody>{category_rows}</tbody>
            </table>
        </div>
    </section>

    <section class="section reveal" aria-labelledby="top5-heading">
        <div class="section-head">
            <h2 id="top5-heading" class="section-title"><span></span>Top 5 expenses</h2>
            <p class="section-desc">Largest single expense amounts (absolute value).</p>
        </div>
        <div class="table-wrap">
            <table class="data">
                <thead><tr><th>Date</th><th>Description</th><th>Category</th><th>Spent</th></tr></thead>
                <tbody>{top5_rows}</tbody>
            </table>
        </div>
    </section>

    <section class="section reveal" aria-labelledby="charts-heading">
        <div class="section-head">
            <h2 id="charts-heading" class="section-title"><span></span>Charts</h2>
            <p class="section-desc">Visual breakdown of where and when money went.</p>
        </div>
        <div class="charts-row">
            <div class="chart-panel">
                <h4>Spending by category (bar)</h4>
                <img src="chart.png" alt="Bar chart: spending by category"/>
            </div>
            <div class="chart-panel">
                <h4>Category distribution (pie)</h4>
                <img src="category_pie.png" alt="Pie chart: percentage of spending by category"/>
            </div>
        </div>
        <div class="chart-full">
            <h4>Daily spending over time</h4>
            <img src="daily_spending.png" alt="Line chart: daily spending"/>
        </div>
    </section>

    <section class="section reveal" aria-labelledby="log-heading">
        <div class="section-head">
            <h2 id="log-heading" class="section-title"><span></span>Full transaction log</h2>
            <p class="section-desc">Every row from your loaded CSV after cleaning and categorisation.</p>
        </div>
        <div class="table-wrap">
            <table class="data">
                <thead><tr><th>Date</th><th>Description</th><th>Category</th><th>Amount</th></tr></thead>
                <tbody>{rows}</tbody>
            </table>
        </div>
    </section>

    <footer class="report-foot reveal">Charts are loaded from the same folder as this file.</footer>
</main>
<script>
(function () {{
  var reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var nodes = document.querySelectorAll(".reveal");
  if (reduced) {{
    for (var i = 0; i < nodes.length; i++) nodes[i].classList.add("is-visible");
    return;
  }}
  var io = new IntersectionObserver(
    function (entries) {{
      entries.forEach(function (entry) {{
        if (entry.isIntersecting) {{
          entry.target.classList.add("is-visible");
        }}
      }});
    }},
    {{ root: null, rootMargin: "0px 0px -8% 0px", threshold: 0.08 }}
  );
  for (var j = 0; j < nodes.length; j++) io.observe(nodes[j]);
}})();
</script>
</body>
</html>"""

    with open(output_path, "w") as f:
        f.write(html)
    print(f"Report saved to {output_path}")
