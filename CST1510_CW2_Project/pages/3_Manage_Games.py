# I built the Manage page so logged-in users can add, edit, and delete games using my Game class

import pandas as pd
import streamlit as st

from app_model.db import connect_database
from app_model.game import Game
from app_model.records import add_record, delete_record, get_all_records, get_columns, update_record
from app_model.session import require_login

st.set_page_config(page_title="Manage", layout="wide")
require_login()

st.title("Manage Video Games 🎮")
conn = connect_database()

try:
    df = get_all_records(conn)
except Exception:
    st.info("The database has no data yet. Run `python load_data.py` in the terminal first.")
    conn.close()
    st.stop()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    conn.close()
    st.stop()

columns = get_columns(conn)
is_number = {c: pd.api.types.is_numeric_dtype(df[c]) for c in columns}

add_tab, edit_tab, delete_tab = st.tabs(["Add a Video Game", "Edit a value", "Delete a Video Game"])

with add_tab:
    with st.form("add_form"):
       name = st.text_input("Name")
       platform = st.text_input("Platform")
       year = st.number_input("Year", min_value=1970, max_value=2030, value=2020, step=1)
       genre = st.text_input("Genre")
       publisher = st.text_input("Publisher")
       global_sales = st.number_input("Global_Sales (millions)", min_value=0.0, value=0.5, step=0.1)

       if st.form_submit_button("Add game"):
           if not name.strip() or not platform.strip():
               st.error("Name and Platform are required.")
           else:
               game = Game(name, platform, year, genre, publisher, global_sales)
               add_record(conn, game.to_dict())
               st.success(f"Added '{game.name}' to the database.")

with edit_tab:
    row_id = st.number_input("row_id (shown on the Data page)", min_value=1, step=1, key="edit_id")
    column = st.selectbox("Column to change", columns, key="edit_col")
    if is_number[column]:
        new_value = st.number_input("New value", value=0.0, key="edit_number")
    else:
        new_value = st.text_input("New value", key="edit_text")
    if st.button("Save change"):
        if update_record(conn, int(row_id), column, new_value):
            st.success("Updated.")
        else:
            st.error("No row has that id.")

with delete_tab:
    delete_id = st.number_input("row_id of the row to delete", min_value=1, step=1, key="delete_id")
    sure = st.checkbox("Yes, delete it for good")
    if st.button("Delete row", disabled=not sure):
        if delete_record(conn, int(delete_id)):
            st.success("Deleted.")
        else:
            st.error("No row has that id.")

conn.close()
