import streamlit as st
st.title("Third page")
st.write("Visits from session_state:", st.session_state.get("visits", 0))