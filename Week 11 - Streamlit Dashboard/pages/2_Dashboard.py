"""
pages/2_Dashboard.py - Week 11: numbers and charts about the data.

Question (Step 5 exercise): Which magnitude type (mag_type) has the highest average value,
and how do the counts and averages change when filtering by a value range?
"""

import streamlit as st

from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login

st.set_page_config(page_title="Dashboard", layout="wide")
require_login()

st.title("Dashboard")
conn = connect_database()
try:
    df = get_all_records(conn)
except Exception:
    st.info("The database has no data yet. Run `python load_data.py` in the terminal first.")
    conn.close()
    st.stop()
conn.close()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

# choose what to look at
text_columns = list(df.select_dtypes(exclude="number").columns)
number_columns = [c for c in df.select_dtypes("number").columns if c != "row_id"]

default_cat = text_columns.index("mag_type") if "mag_type" in text_columns else 0
default_val = number_columns.index("mag") if "mag" in number_columns else 0

category = st.sidebar.selectbox("Group by (text column)", text_columns, index=default_cat)
value = st.sidebar.selectbox("Measure (number column)", number_columns, index=default_val)

# filter by category
choices = sorted(df[category].dropna().unique())
chosen = st.sidebar.multiselect(f"Show these {category} values", choices, default=choices)
df = df[df[category].isin(chosen)].dropna(subset=[value])

# extra filter: value range slider (Step 5 exercise)
if not df.empty:
    low, high = float(df[value].min()), float(df[value].max())
    if low < high:
        val_range = st.sidebar.slider(f"Filter {value} range", low, high, (low, high))
        df = df[df[value].between(*val_range)]

if df.empty:
    st.warning("No rows match these filters.")
    st.stop()

# headline numbers (including highest-average category for Step 5 exercise)
avg_by_category = df.groupby(category)[value].mean()
top_category = avg_by_category.idxmax()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Rows", len(df))
c2.metric(f"Average {value}", round(df[value].mean(), 2))
c3.metric(f"Highest {value}", round(float(df[value].max()), 2))
c4.metric(f"Top {category} (avg {value})", str(top_category))

# charts
left, right = st.columns(2)
left.subheader(f"Rows per {category}")
left.bar_chart(df[category].value_counts())
right.subheader(f"Average {value} per {category}")
right.bar_chart(avg_by_category)

st.subheader(f"Every row: {value}")
st.line_chart(df[value].reset_index(drop=True))
