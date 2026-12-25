
# 🌙 Zippto Night Owl
### Are Late-Night Orders Making or Losing Money?

## Project Overview

This project analyzes Zippto's food delivery orders to understand the profitability of late-night operations.

The analysis focuses on orders placed between 12:00 AM and 4:00 AM IST and compares night performance with daytime performance.

## Objectives

- Analyze night versus day order performance.
- Compare Average Order Value (AOV).
- Evaluate on-time delivery performance.
- Calculate contribution margin per order.
- Identify cities with the weakest night profitability.
- Analyze customer repeat behavior.
- Evaluate the free-delivery experiment.

## Tools and Technologies

- Python
- Pandas
- NumPy
- DuckDB
- Plotly
- Streamlit
- Google Colab
- GitHub

## Project Files

| File | Description |
|---|---|
| app.py | Streamlit dashboard application |
| dashboard_orders.csv | Cleaned delivered orders since launch |
| dashboard_refunds.csv | Refund transaction data |
| dashboard_stores.csv | Store information |
| dashboard_rider_cost.csv | Hourly rider costs |
| dashboard_experiment.csv | Experiment assignments |
| requirements.txt | Python dependencies |

## Business Findings

| Metric | Result |
|---|---:|
| Delivered orders after cleaning | 316,981 |
| Duplicate rows removed | 3,702 |
| Raw UTC timestamp rows | 102,224 |
| Night order share | 16.89% |
| Night AOV | ₹475.08 |
| Day AOV | ₹575.30 |
| Night on-time delivery | 80.31% |
| Day on-time delivery | 66.58% |
| Night contribution margin/order | -₹21.52 |
| Day contribution margin/order | ₹97.17 |
| Night repeat rate | 85.72% |
| Night refund rate | 2.72% |
| Day refund rate | 1.81% |
| Free-delivery experiment lift | 14.86% |

## Key Insights

1. Night orders contribute negatively to profitability, while day orders generate positive contribution margin.
2. Hyderabad has the most negative night contribution margin per order at approximately ₹52.14 loss.
3. Night customers show strong repeat behavior.
4. Free delivery increased average night orders per assigned user by 14.86%, but profitability must be evaluated before expanding the offer.

## How to Run the Dashboard

Install dependencies:

```bash
pip install -r requirements.txt
