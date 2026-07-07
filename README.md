# 📊 Business KPI Dashboard (Streamlit + Plotly)

An interactive, filterable dashboard for tracking **Revenue**, **Profit**,
**Customer Growth**, and **Monthly Trends** — built entirely with Streamlit
and Plotly, with a synthetic 2‑year sample dataset included so it runs
out of the box.

## Project Structure

```
kpi_dashboard/
├── app.py                 # Main Streamlit application
├── requirements.txt        # Python dependencies
├── data/
│   └── sample_data.csv     # Synthetic sample transaction data (auto-loaded)
└── README.md               # This file
```

## Features

- **Revenue KPI** — total revenue with period-over-period % change
- **Profit KPI** — total profit, profit margin, period-over-period % change
- **Customer growth** — new customers per month + cumulative growth chart
- **Monthly trends** — combined bar + line chart of revenue and profit
- **Interactive filters** (sidebar) — date range, region, product, customer segment
- **Plotly charts** — bar, line, area, pie, and bubble charts, all interactive
  (hover, zoom, pan)
- Raw filtered data table + CSV download

---

## Step-by-Step: Run Locally on macOS in VS Code

### 1. Install prerequisites (one-time setup)

Check if Python 3 is installed:
```bash
python3 --version
```
If not installed, install it via [python.org](https://www.python.org/downloads/) or Homebrew:
```bash
brew install python
```

Make sure VS Code has the **Python extension** installed (Extensions panel → search "Python" → Install, by Microsoft).

### 2. Unzip / place the project

Unzip the downloaded project and open the folder in VS Code:
```bash
cd ~/Downloads
unzip kpi_dashboard.zip
cd kpi_dashboard
code .
```
(`code .` opens the current folder in VS Code — enable it via
`Cmd+Shift+P` → "Shell Command: Install 'code' command in PATH" if it's not recognized.)

### 3. Create a virtual environment (recommended)

In the VS Code integrated terminal (`` Ctrl+` `` or Terminal → New Terminal):
```bash
python3 -m venv venv
source venv/bin/activate
```
Your terminal prompt should now show `(venv)`. In VS Code, select this
interpreter: `Cmd+Shift+P` → "Python: Select Interpreter" → choose the one
inside `venv/bin/python`.

### 4. Install dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 5. Run the Streamlit app

```bash
streamlit run app.py
```

### 6. View the output in your browser (localhost)

Streamlit will print something like:
```
  Local URL: http://localhost:8501
  Network URL: http://192.168.x.x:8501
```
It should also auto-open in your default browser. If not, manually visit:
```
http://localhost:8501
```

You'll see:
- Four KPI cards at the top (Revenue, Profit, Profit Margin, New Customers)
- A monthly Revenue/Profit trend chart
- New customers per month + cumulative growth charts
- Region / Product / Segment breakdown tabs with interactive Plotly charts
- A sidebar on the left with date range, region, product, and segment filters
- An expandable raw data table with a CSV download button

Changing any sidebar filter instantly recalculates every KPI and chart.

### 7. Stop the app

In the terminal, press `Control + C`.

### 8. Deactivate the virtual environment when done

```bash
deactivate
```

---

## Using Your Own Data

Replace `data/sample_data.csv` with your own file, keeping these columns
(or adjust `app.py`'s `load_data()` function to match your schema):

| column           | type                 | description                          |
|------------------|----------------------|---------------------------------------|
| `date`           | date (YYYY-MM-DD)    | transaction date                      |
| `customer_id`    | string               | unique customer identifier            |
| `region`         | string               | sales region                          |
| `product`        | string               | product / service name                |
| `segment`        | string               | customer segment (e.g. Enterprise)    |
| `revenue`        | float                | revenue for the transaction           |
| `cost`           | float                | cost associated with the transaction  |
| `profit`         | float                | revenue − cost                        |
| `is_new_customer`| boolean (True/False) | whether this was a new customer       |

## Troubleshooting

- **"streamlit: command not found"** → make sure your virtual environment
  is activated (`source venv/bin/activate`) before running the app.
- **Port already in use** → run on a different port:
  `streamlit run app.py --server.port 8502`
- **Blank/empty dashboard** → check that your filter selections (sidebar)
  actually match rows in the data; widen the date range or re-select all
  regions/products/segments.
