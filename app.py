"""Chat page. Run: streamlit run app.py"""

import os

import streamlit as st
from anthropic import AnthropicError

from assistant.answer import Assistant, ask_claude, quote

st.set_page_config(page_title="Policy assistant", page_icon="📘")
st.title("Policy assistant")

with st.sidebar:
    st.header("Settings")
    has_key = bool(os.getenv("ANTHROPIC_API_KEY"))
    use_claude = st.toggle("Write answers with Claude", value=False, disabled=not has_key)
    if not has_key:
        st.caption("Set ANTHROPIC_API_KEY to turn this on. Without it you see the policy text.")
    st.caption("The policies belong to a made-up company.")


@st.cache_resource
def assistant(claude: bool) -> Assistant:
    return Assistant(write=ask_claude if claude else quote)


if "chat" not in st.session_state:
    st.session_state.chat = []

question = st.chat_input("Ask about leave, travel, insurance or IT")
if question:
    try:
        answer = assistant(use_claude).ask(question)
        st.session_state.chat.append((question, answer))
    except (RuntimeError, AnthropicError):
        st.error("The answer could not be written. Try again, or turn Claude off.")

if not st.session_state.chat:
    st.write("Answers come only from the company policies, with the source.")
for q, a in st.session_state.chat:
    with st.chat_message("user"):
        st.write(q)
    with st.chat_message("assistant"):
        st.write(a.answer)
        if a.source:
            st.caption(f"Source: {a.source}")
