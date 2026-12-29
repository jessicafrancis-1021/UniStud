
import streamlit as st

st.set_page_config(
    page_title="uniStud",
    layout="centered"
)

st.title("UniStud")
st.subheader("United in Focus.")


st.divider()

st.header("Welcome to your study space")

name = st.text_input(
    "Enter your name",
    key="username",
    placeholder="Your name"
)

st.caption("The entered name will be visible to other members in the study room.")

if name:
    st.success(f"Welcome, {name}!")

st.subheader("Pick your mode!")

import random

if "active_mode" not in st.session_state:
    st.session_state.active_mode = None

if "room_code" not in st.session_state:
    st.session_state.room_code = None

warning_message = ""

col1, col2 = st.columns(2)

with col1:
    if st.button("Create a Study Room", use_container_width=True):
        if name.strip():
            st.session_state.active_mode = "create"
            st.session_state.room_code = str(random.randint(100000, 999999))
        else:
            warning_message = "Please enter your name"
            
with col2:
    if st.button("Join a Study Room", use_container_width=True):
        if name.strip():
            st.session_state.active_mode = "join"
            st.session_state.room_code = None
        else:
            warning_message = "Please enter your name"
            
if warning_message:
    st.warning(warning_message)

if st.session_state.active_mode == "create":
    st.success("Your study room has been created!")
    st.code(st.session_state.room_code)
    st.caption("Share this ROOM CODE with your friend!!")

elif st.session_state.active_mode == "join":
    st.subheader("Join Your Study Room")

    entered_code = st.text_input(
        "Enter the ROOM CODE shared by your friend!!",
        placeholder="Enter 6-digit room code"
    )

    if st.button("Join Room"):
        code = entered_code.strip()

        if not code:
            st.warning("Please enter a room code.")

        elif not code.isdigit() or len(code) != 6:
            st.warning("Please enter a valid 6-digit room code.")

        else:
            st.success("Connecting to your study room ...")