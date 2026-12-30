import streamlit as st
import time
import math


def show_study_room(room_code, username):

    # PART 1 - SETUP

    defaults = {
        "focus_mode": False,
        "study_goal": "",
        "members": [username],
        "member_status": {username: "Yet to Begin"},

        # Pomodoro settings
        "pomodoro_preset": "Classic Pomodoro (25/5)",
        "focus_duration": 25,
        "break_duration": 5,
        "long_break_duration": 20,

        # Timer settings
        "timer_phase": "Focus",
        "timer_running": False,
        "timer_remaining": 1500,
        "timer_end_time": None,
        "completed_sessions": 0
    }

    for key, value in defaults.items():

        if key not in st.session_state:
            st.session_state[key] = value

    # PART 2 - STUDY ROOM WELCOME

    if not st.session_state.focus_mode:

        st.title("UniStud")
        st.subheader("United in Focus")

        st.divider()

        st.success("Study session begins!")

        st.write("Room Code:", room_code)
        st.write(f"Hi, {username}!")

        st.divider()
        
        # PART 3 - INDIVIDUAL GOAL SETTING
        
        st.header("Set Your Goal")

        goal = st.text_input(
            "What are you working on today?",
            placeholder="Example: Complete Chapter 3",
            key="goal_input"
        )

        if st.button("Save Your Goal"):

            if goal.strip():

                st.session_state.study_goal = goal.strip()
                st.success("Saved!")

            else:

                st.warning("Please enter a goal.")

        st.divider()

        # PART 4 - MEMBER LIST

        st.header("Room Members")

        for member in st.session_state.members:

            st.write(member)

        st.divider()

        # PART 5 - STUDY STATUS


        st.header("Study Status")

        status = st.selectbox(
            "Update Your Status",
            ["Yet to Begin", "Studying", "Completed"],
            key="status"
        )

        st.session_state.member_status[username] = status

        st.write("Your Status:", status)

        st.divider()

        # PART 6 - GOAL TRACKER

        st.header("Goal Tracker")

        st.write(
            "Your Goal:",
            st.session_state.study_goal
        )

        if st.checkbox("Mark Goal as Completed", key="done"):

            st.success("Goal Completed!")

        st.divider()

        # PART 7 - ROOM PROGRESS AND FOCUS MODE

        st.header("Room Progress")

        total_members = len(st.session_state.members)

        completed_goals = sum(
            1 for member in st.session_state.members
            if st.session_state.member_status.get(member) == "Completed"
        )

        if total_members > 0:

            st.write(
                f"{completed_goals} out of "
                f"{total_members} goals completed."
            )

            st.progress(completed_goals / total_members)

        st.divider()

        st.header("Focus Mode")

        st.write("Lock in. Tune out.")

        if st.button("Enter Focus Mode"):

            st.session_state.focus_mode = True
            st.rerun()

    else:

        st.title("Focus Mode")

        st.success("You've Entered Focus Mode!")

        st.subheader("Lock in. Tune out.")

        st.divider()

        st.write(
            "Your Goal:",
            st.session_state.study_goal
        )

        st.write(
            "Your Status:",
            st.session_state.member_status.get(
                username, "Yet to Begin"
            )
        )

        st.divider()

        if st.button("Exit Focus Mode"):

            st.session_state.focus_mode = False
            st.rerun()

    # PART 8 - POMODORO TIMER

    st.divider()

    st.header("Pomodoro Timer")

    st.write(
        "Choose your focus duration and start studying!"
    )

    # Timer presets

    presets = {
        "Quick Focus (15/3)": (15, 3),
        "Classic Pomodoro (25/5)": (25, 5),
        "Extended Focus (40/10)": (40, 10),
        "Deep Work (50/10)": (50, 10),
        "Extended Deep Work (90/30)": (90, 30)
    }

    
    # UPDATE TIMER PRESET
    
    def update_preset():

        selected = st.session_state.pomodoro_preset

        focus, short_break = presets[selected]

        st.session_state.focus_duration = focus
        st.session_state.break_duration = short_break

        st.session_state.timer_phase = "Focus"

        st.session_state.timer_remaining = focus * 60

        st.session_state.timer_running = False
        st.session_state.timer_end_time = None

        st.session_state.completed_sessions = 0

    # Timer selection

    st.selectbox(
        "Select your Pomodoro style",
        list(presets.keys()),
        key="pomodoro_preset",
        on_change=update_preset,
        disabled=st.session_state.timer_running
    )

    st.write(
        f"Focus Duration: {st.session_state.focus_duration} minutes"
    )

    st.write(
        f"Short Break: {st.session_state.break_duration} minutes"
    )

    st.write(
        f"Long Break: {st.session_state.long_break_duration} minutes"
    )

    # PART 9 - TIMER DISPLAY AND CONTROLS

    @st.fragment(run_every=1)
    def display_timer():

        # Calculate remaining time

        if st.session_state.timer_running:

            remaining = math.ceil(
                st.session_state.timer_end_time - time.time()
            )

            # Check whether current phase is completed

            if remaining <= 0:

                if st.session_state.timer_phase == "Focus":

                    st.session_state.completed_sessions += 1

                    # Long break after every four focus sessions

                    if st.session_state.completed_sessions % 4 == 0:

                        st.session_state.timer_phase = "Long Break"

                        duration = (
                            st.session_state.long_break_duration
                        )

                    else:

                        st.session_state.timer_phase = "Short Break"

                        duration = (
                            st.session_state.break_duration
                        )

                else:

                    # Break completed - return to focus

                    st.session_state.timer_phase = "Focus"

                    duration = (
                        st.session_state.focus_duration
                    )

                st.session_state.timer_remaining = duration * 60

                st.session_state.timer_end_time = (
                    time.time() + duration * 60
                )

                remaining = duration * 60

                st.toast(
                    f"{st.session_state.timer_phase} session started!"
                )

            st.session_state.timer_remaining = remaining

        else:

            remaining = st.session_state.timer_remaining

        # Convert seconds into minutes and seconds

        minutes = remaining // 60
        seconds = remaining % 60

        # TIMER APPEARANCE

        st.divider()

        st.caption("UniStud | YOUR PRODUCTIVITY TIMER")

        if st.session_state.timer_phase == "Focus":

            st.info("FOCUS TIME - Stay productive!")

            total_seconds = (
                st.session_state.focus_duration * 60
            )

        elif st.session_state.timer_phase == "Short Break":

            st.success("SHORT BREAK - Take some rest!")

            total_seconds = (
                st.session_state.break_duration * 60
            )

        else:

            st.success("LONG BREAK - You've earned it!")

            total_seconds = (
                st.session_state.long_break_duration * 60
            )

        # Actual countdown display using Streamlit

        st.metric(
            label=st.session_state.timer_phase,
            value=f"{minutes:02d}:{seconds:02d}"
        )

        # Progress bar

        progress = 1 - (remaining / total_seconds)

        progress = max(0.0, min(1.0, progress))

        st.progress(progress)

        st.caption("Lock in. Tune out.")

        # TIMER BUTTONS

        col1, col2, col3 = st.columns(3)

        with col1:

            if st.button(
                "Start / Resume",
                use_container_width=True,
                disabled=st.session_state.timer_running,
                key="timer_start"
            ):

                st.session_state.timer_end_time = (
                    time.time() +
                    st.session_state.timer_remaining
                )

                st.session_state.timer_running = True

                st.rerun()

        with col2:

            if st.button(
                "Pause",
                use_container_width=True,
                disabled=not st.session_state.timer_running,
                key="timer_pause"
            ):

                st.session_state.timer_remaining = max(
                    0,
                    math.ceil(
                        st.session_state.timer_end_time - time.time()
                    )
                )

                st.session_state.timer_running = False

                st.session_state.timer_end_time = None

                st.rerun()

        with col3:

            if st.button(
                "Reset",
                use_container_width=True,
                key="timer_reset"
            ):

                st.session_state.timer_running = False

                st.session_state.timer_end_time = None

                st.session_state.timer_phase = "Focus"

                st.session_state.timer_remaining = (
                    st.session_state.focus_duration * 60
                )

                st.session_state.completed_sessions = 0

                st.rerun()

        st.divider()

        # Completed sessions

        st.write(
            "Completed Focus Sessions:",
            st.session_state.completed_sessions
        )

        st.caption(
            "Long break after every four completed focus sessions."
        )

    # Display timer

    display_timer()


