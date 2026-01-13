# -*- coding: utf-8 -*-
import streamlit as st

def init_state():
    ss = st.session_state
    if "requests" not in ss:
        ss["requests"] = []
        ss["next_id"] = 1

def apply_request(name: str, role: str, note: str):
    init_state()
    ss = st.session_state
    req = {
        "id": ss["next_id"],
        "name": name or "匿名",
        "role": role,
        "note": note,
        "status": "pending"
    }
    ss["requests"].append(req)
    ss["next_id"] += 1

def approve_request(request_id: int):
    init_state()
    for r in st.session_state["requests"]:
        if r["id"] == request_id:
            r["status"] = "approved"
            break

def get_requests():
    init_state()
    return st.session_state["requests"]