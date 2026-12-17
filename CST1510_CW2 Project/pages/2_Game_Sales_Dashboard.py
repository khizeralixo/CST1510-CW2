
import streamlit as st

from app_model.db import connect_database
from app_model.game import GameStats
from app_model.records import get_all_records
from app_model.session import require_login

st.set_page_config(page_title="Game Sales Dashboard", layout="wide")
require_login()

st.title("Video Game Sales Dashboard 🎮")
conn = connect_database()
try:
    df = get_all_records(conn)
except Exception:
    st.info("The database has no data yet. Run `python load_data.py` in the terminal first.")
    conn.close()
    st.stop()

conn.close()

if df.empty:
    st.info("the database is empty. Run 'python load_data.py' in the terminal first.")
    st.stop()

# choose what to look at

text_columns = [c for c in df.select_dtypes(exclude="number").columns]
number_columns = [c for c in df.select_dtypes("number").columns if c != "row_id"]

category = st.sidebar.selectbox("Group by (text column)", text_columns, index=text_columns.index("Genre") if "Genre" in text_columns else 0)
value = st.sidebar.selectbox("Measure (number column)", number_columns, index=number_columns.index("Global_Sales") if "Global_Sales" in number_columns else 0)

# filter 

choices = sorted(df[category].dropna().unique())
chosen = st.sidebar.multiselect(f"Show these {category} values", choices, default=choices[:10])
df = df[df[category].isin(chosen)].dropna(subset = [value])

if df.empty:
    st.warning("No rows match these filters.")
    st.stop()

# I added a year slider so the user is able to filter games by release era.

min_y, max_y = int(df["Year"].min()), int(df["Year"].max())
year_range = st.sidebar.slider("Release Year", min_y, max_y, (2000, max_y))
df = df[(df["Year"] >= year_range[0]) & (df["Year"] <= year_range[1])]

# headline numbers using GameStats class

stats = GameStats(df)
c1, c2, c3 = st.columns(3)
c1.metric("Total Games", stats.total_games())
c2.metric("Average Global Sales (M)", stats.average_sales())
c3.metric("Top Selling Game", stats.top_game_name())


# Charts

left, right = st.columns(2)
left.subheader(f"Games per {category}")
left.bar_chart(df[category].value_counts())

right.subheader(f"Average {value} per {category}")
right.bar_chart(df.groupby(category)[value].mean())

st.subheader(f"Sales Trend: {value}")
st.line_chart(df.groupby("Year")[value].sum())

# i will also be adding a section where sales split by region are marked in different 
#visuals to allow for better sight of data comparison

regions = ["NA_Sales", "EU_Sales", "JP_Sales", "Other_Sales"]
st.subheader(f"Regional Sales by {category}")
st.bar_chart(df.groupby(category)[regions].sum())

