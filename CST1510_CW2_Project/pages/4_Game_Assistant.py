# I built the Game Assistant page so logged in users can ask the AI about
# video game data, or anything related to it

import os
import streamlit as st

from app_model.ai import AI_PROVIDER, ask_ai
from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login

st.set_page_config(page_title="Game Assistant 🤖", layout = "wide")
require_login()

# I check the environment variables first, then .streamlit/secrets.toml so my key stays private.

def find_api_key():
    key = os.environ.get("AI_API_KEY")
    if key:
        return key
    try:
        return st.secrets["AI_API_KEY"]
    except Exception:
        return None

st.title("Game Assistant")
st.caption(f"Provider: {AI_PROVIDER}")


api_key = find_api_key()
if not api_key:
    st.info(
        "This page needs an API key .\n\n"
        "1. Get a free key at console.groq.com (or use an OpenAI key).\n"
        "2. Add 'AI_API_KEY = \"your-key\"' inside '.streamlit/secrets.toml'.\n"
        "3. Restart the app"
    )
    st.stop()

# I connect the SQLite and load the video game records for AI
# to summarize.

conn = connect_database()
df = get_all_records(conn)
conn.close()
if df.empty:
    st.info("The database is empty. Run 'python load_data.py' first.")
    st.stop()

    # I store the chat history in session_state so messages stay on
    # screen across all reruns.

if "chat" not in st.session_state:
    st.session_state["chat"] = []

for message in st.session_state["chat"]:
    with st.chat_message(message["role"]):
        st.write(message["content"])


# I send the user's question to the AI and save both the question and reply to the chat.

question = st.chat_input("Ask a question about the video game data")
if question:
    with st.chat_message("user"):
        st.write(question)
    with st.spinner("Thinking..."):
        answer = ask_ai(question, df, api_key, st.session_state["chat"])
    with st.chat_message("assistant"):
        st.write(answer)
    st.session_state["chat"] += [
        {"role": "user", "content": question},
        {"role": "assistant", "content": answer},
    ]

    if st.session_state["chat"] and st.button("Clear chat"):
        st.session_state["chat"] = []
        st.rerun()