"""Streamlit UI for RepoChat — Chat with any GitHub repo."""

from __future__ import annotations

import json
import sys
import os

import streamlit as st
import requests

# Ensure parent dir is importable
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

API_BASE = os.getenv("REPOCHAT_API_URL", "http://localhost:8000")

st.set_page_config(page_title="RepoChat", page_icon="", layout="wide")
st.title("RepoChat — Chat with any GitHub repo")


# ─── Sidebar ───────────────────────────────────────────────────────────────────

with st.sidebar:
    st.header("Repositories")

    # Add new repo
    repo_url = st.text_input("GitHub repo URL", placeholder="https://github.com/user/repo")
    if st.button("Clone & Index", disabled=not repo_url):
        with st.spinner("Cloning and indexing..."):
            try:
                resp = requests.post(f"{API_BASE}/repos", json={"url": repo_url}, timeout=10)
                resp.raise_for_status()
                st.success(f"Started indexing: {resp.json()['name']}")
                st.rerun()
            except Exception as e:
                st.error(f"Error: {e}")

    st.divider()

    # List repos
    try:
        repos = requests.get(f"{API_BASE}/repos", timeout=5).json()
    except Exception:
        repos = []

    if not repos:
        st.info("No repos indexed yet. Paste a URL above to get started.")

    selected_repo = None
    for repo in repos:
        status_icon = {"indexed": "", "indexing": "...", "cloning": "...", "error": ""}.get(repo["status"], "?")
        if st.button(f"{status_icon} {repo['name']} ({repo['status']})", key=f"repo_{repo['id']}", use_container_width=True):
            selected_repo = repo
        # Delete button
        if st.button("Delete", key=f"del_{repo['id']}", type="secondary"):
            try:
                requests.delete(f"{API_BASE}/repos/{repo['id']}", timeout=5)
                st.rerun()
            except Exception as e:
                st.error(str(e))


# ─── Main Chat ─────────────────────────────────────────────────────────────────

if selected_repo:
    if selected_repo["status"] != "indexed":
        st.info(f"Repo is currently {selected_repo['status']}... Please wait.")
        if st.button("Refresh"):
            st.rerun()
    else:
        st.subheader(f"Chatting with: {selected_repo['name']}")
        st.caption(f"{selected_repo['file_count']} files, {selected_repo['chunk_count']} chunks indexed")

        # Initialize session state
        if "session_id" not in st.session_state or st.session_state.get("repo_id") != selected_repo["id"]:
            st.session_state.messages = []
            st.session_state.session_id = None
            st.session_state.repo_id = selected_repo["id"]

        # Display chat history
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
                if msg.get("sources"):
                    with st.expander(f"Sources ({len(msg['sources'])})"):
                        for src in msg["sources"]:
                            st.code(
                                f"File: {src['file_path']}\n"
                                f"Function: {src.get('function_name', 'N/A')}\n"
                                f"Lines: {src['start_line']}-{src['end_line']}\n"
                                f"Score: {src.get('score', 0):.2f}",
                                language="text",
                            )
                            st.code(src["content"], language="python")

        # Chat input
        if question := st.chat_input("Ask about this codebase..."):
            st.session_state.messages.append({"role": "user", "content": question})
            with st.chat_message("user"):
                st.markdown(question)

            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    try:
                        resp = requests.post(
                            f"{API_BASE}/repos/{selected_repo['id']}/chat",
                            json={"message": question, "session_id": st.session_state.session_id},
                            timeout=120,
                        )
                        resp.raise_for_status()
                        data = resp.json()

                        st.markdown(data["answer"])
                        st.session_state.session_id = data["session_id"]

                        if data.get("sources"):
                            with st.expander(f"Sources ({len(data['sources'])})"):
                                for src in data["sources"]:
                                    st.code(
                                        f"File: {src['file_path']} > {src.get('function_name', 'N/A')} "
                                        f"(lines {src['start_line']}-{src['end_line']}, score: {src.get('score', 0):.2f})",
                                        language="text",
                                    )
                                    st.code(src["content"], language="python")

                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": data["answer"],
                            "sources": data.get("sources", []),
                        })

                    except Exception as e:
                        st.error(f"Error: {e}")

else:
    st.info("Select a repository from the sidebar, or paste a GitHub URL to get started.")
    st.markdown("""
    ### How to use
    1. Paste any GitHub repo URL in the sidebar
    2. Wait for indexing to complete
    3. Start asking questions about the code!

    ### Example questions
    - "What does the main function do?"
    - "Find all authentication-related code"
    - "Explain the database schema"
    - "What are the API endpoints?"
    - "Find potential security issues"
    """)
