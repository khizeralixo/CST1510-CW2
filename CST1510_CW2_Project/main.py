

import streamlit as st

from app_model.db import connect_database
from app_model.schema import create_user_table
from app_model.session import init_session, log_in, log_out
from app_model.users import get_user, login_user, register_user
from pathlib import Path
from app_model.records import count_records, load_csv

# I updated the app title, welcome text, and the menu names for my video game app.

st.set_page_config(page_title="The Game Vault 🕹️", layout="wide")
init_session()

conn = connect_database()
create_user_table(conn)

# I load vgsales.csv automatically if the records table is missing (like on Streamlit Cloud).

try:
    count_records(conn)
except Exception:
    csv_file = Path(__file__).parent / "DATA" / "vgsales.csv"
    if csv_file.exists():
        load_csv(conn, csv_file)


st.title("The Game Vault 🕹️")

if st.session_state["logged_in"]:
    st.subheader("Welcome Back!")
    st.success(f"You are logged in as **{st.session_state['username']}**!")
    st.write("Use the menu on the left to your leisure: **Game Library**, **Game Sales Dashboard**, **Manage Games**, and **Game Assistant**.")
    if st.button("Log out"):
        log_out()
        st.rerun()
else:
    st.write("Log in or register to continue 🔒")
    login_tab, register_tab = st.tabs(["Log in", "Register"])

    with login_tab:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in")
        if submitted:
            ok, message = login_user(conn, username, password)
            if ok:
                user = get_user(conn, username.strip())
                log_in(user[1], user[3])          # the username and role stored in the database
                st.rerun()
            else:
                st.error(message)

    with register_tab:
        with st.form("register_form"):
            new_name = st.text_input("Choose a username")
            new_password = st.text_input("Choose a password (8+ characters)", type="password")
            confirm = st.text_input("Confirm password", type="password")
            registered = st.form_submit_button("Register")
        if registered:
            if new_password != confirm:
                st.error("The two passwords do not match.")
            else:
                ok, message = register_user(conn, new_name, new_password)
                if ok:
                    st.success(message)
                else:
                    st.error(message)

conn.close()
