
import streamlit as st


def show_study_room(room_code, username):

    if "focus_mode" not in st.session_state:
        st.session_state.focus_mode = False

    if not st.session_state.focus_mode:

        # Part 1 - Study Room Welcome

        st.title("UniStud")
        st.subheader("United in Focus")

        st.divider()

        st.success("Study session begins!")

        st.write("Room Code:", room_code)
        st.write(f"Hi, {username}!")

        st.divider()

        # Part 2 - Individual Goal Setting

        if "study_goal" not in st.session_state:
            st.session_state.study_goal = ""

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

        # Part 3 - Member List

        st.header("Room Members")

        if "members" not in st.session_state:
            st.session_state.members = [username]

        for member in st.session_state.members:
            st.write(member)

        st.divider()

        # Part 4 - Study Status

        st.header("Study Status")

        if "member_status" not in st.session_state:
            st.session_state.member_status = {
                username: "Yet to Begin"
            }

        status = st.selectbox(
            "Update Your Status",
            ["Yet to Begin", "Studying", "Completed"]
        )

        st.session_state.member_status[username] = status

        st.write("Your Status:", status)

        st.divider()

        # Part 5 - Goal Tracker

        st.header("Goal Tracker")

        if "goal_completed" not in st.session_state:
            st.session_state.goal_completed = False

        st.write("Your Goal:", st.session_state.study_goal)

        completed = st.checkbox("Mark Goal as Completed")

        st.session_state.goal_completed = completed

        if completed:
            st.success("Goal Completed!")

        st.divider()

        # Part 6 - Overall Room Progress

        st.header("Room Progress")

        total_members = len(st.session_state.members)

        completed_goals = sum(
            1 for member in st.session_state.members
            if st.session_state.member_status.get(member) == "Completed"
        )

        if total_members > 0:
            progress = completed_goals / total_members

            st.write(
                f"{completed_goals} out of {total_members} goals completed."
            )

            st.progress(progress)

        st.divider()

        # Part 7 - Focus Mode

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

        st.write("Your Goal:", st.session_state.study_goal)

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

