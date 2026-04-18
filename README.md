# Smart Expense Tracker

A Python tool that reads your bank statement CSV and generates a clean visual report showing exactly where your money is going.

## Problem it solves
Most people export bank statements as CSV files but have no easy way to understand their spending patterns. This tool automates the entire analysis in seconds.

## Features
- Reads any CSV bank export file
- Automatically categorises expenses (food, transport, shopping, bills, health, education)
- Generates spending summary with totals and averages
- Creates a bar chart of spending by category
- Outputs a clean HTML report you can open in any browser

## Tech stack
- Python
- pandas
- matplotlib

## How to run

1. Install dependencies:
```
pip install pandas matplotlib
```

2. Add your CSV file to the `data/` folder (must have `date`, `description`, `amount` columns)

3. Run:
```
python main.py
```

4. Open `output/report.html` in your browser

## Project structure
```
expense-tracker/
│
├── data/
│   └── sample_expenses.csv
├── output/
│   └── report.html
│   └── chart.png
├── main.py
├── tracker.py
├── categories.py
├── report.py
└── README.md
```

## Sample output
The report shows:
- Total spent
- Average daily spend
- Top spending category
- Full transaction table
- Bar chart of all categories
