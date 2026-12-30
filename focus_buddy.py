
import streamlit as st
import time
import math


def focus_buddy(enabled, idle_limit):
    page = """
    <div id="fb-status"
         style="padding:14px;border-radius:10px;
         border:1px solid #e0b15a;">
        Focus Buddy is starting...
    </div>

    <script>
    (() => {
        window.fbConfig = {
            enabled: __ENABLED__,
            idleLimit: __LIMIT__
        };

        if (window.fbState) return;

        const s = window.fbState = {
            awaySince: null,
            lastActive: Date.now(),
            lastAway: 0
        };

        const popup = (text) => {
            document.getElementById("fb-popup")?.remove();

            const box = document.createElement("div");
            box.id = "fb-popup";
            box.textContent = "🐥 " + text + " ✖";

            box.style.cssText =
                "position:fixed;top:80px;right:20px;" +
                "z-index:999999;max-width:320px;" +
                "padding:18px;border-radius:14px;" +
                "cursor:pointer;background:#fff4c7;" +
                "color:#4a3410;font-size:16px;" +
                "box-shadow:0 8px 24px rgba(0,0,0,.3);";

            box.onclick = () => box.remove();
            document.body.appendChild(box);

            setTimeout(() => box.remove(), 10000);
        };

        const check = () => {
            const on = window.fbConfig.enabled;

            if (!on) {
                s.awaySince = null;
                s.lastActive = Date.now();
                document.getElementById("fb-popup")?.remove();

            } else if (document.hidden || !document.hasFocus()) {
                if (!s.awaySince) s.awaySince = Date.now();

            } else if (s.awaySince) {
                s.lastAway = Math.round(
                    (Date.now() - s.awaySince) / 1000
                );

                s.awaySince = null;
                s.lastActive = Date.now();

                popup(
                    "Welcome back! You were away for " +
                    s.lastAway +
                    " seconds. Let's get back to your goal!"
                );
            }

            const el = document.getElementById("fb-status");
            if (!el) return;

            const idle = Math.floor(
                (Date.now() - s.lastActive) / 1000
            );

            let msg =
                "Focus Buddy is with you! Keep going, one step at a time.";

            if (!on) {
                msg = "Focus Buddy is paused.";
            } else if (s.awaySince) {
                msg = "You left the study page. I'll wait here!";
            } else if (idle >= window.fbConfig.idleLimit) {
                msg = "Still there? No activity for " + idle + " seconds.";
            }

            if (on && s.lastAway) {
                msg += " (Last time away: " + s.lastAway + " seconds)";
            }

            if (el.textContent !== msg) el.textContent = msg;
        };

        document.addEventListener("visibilitychange", check);
        window.addEventListener("blur", check);
        window.addEventListener("focus", check);

        ["mousemove", "mousedown", "keydown",
         "scroll", "wheel", "touchstart"].forEach(name => {
            document.addEventListener(
                name,
                () => { s.lastActive = Date.now(); },
                {capture: true, passive: true}
            );
        });

        setInterval(check, 1000);
    })();
    </script>
    """

    page = page.replace(
        "__ENABLED__", "true" if enabled else "false"
    )
    page = page.replace("__LIMIT__", str(int(idle_limit)))

    st.html(page, unsafe_allow_javascript=True)


def show_study_room(room_code, username):

    st.title("UniStud")
    st.subheader("United in Focus")

    st.divider()

    st.success("Study session begins!")
    st.write("Room Code:", room_code)
    st.write(f"Hi, {username}!")

    st.divider()

    # Individual Goal Setting
    st.header("Set Your Goal")

    goal = st.text_input(
        "What are you working on today?",
        placeholder="Example: Complete Chapter 3"
    )

    if st.button("Save Your Goal"):
        if goal.strip():
            st.session_state.study_goal = goal.strip()
            st.success("Saved!")
        else:
            st.warning("Please enter a goal.")

    st.divider()

    # Focus Buddy
    st.header("🐣 Focus Buddy")
    st.caption(
        "Your little companion helps you notice when you drift away."
    )

    col1, col2 = st.columns(2)

    with col1:
        st.markdown(
            """
            <div style="
                background:linear-gradient(135deg,#fff4c7,#ffe08a);
                padding:25px;
                border-radius:15px;
                text-align:center;
                color:#4a3410;">
                <div style="font-size:55px;">🐥</div>
                <b>YOUR FOCUS BUDDY</b>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:
        enabled = st.toggle(
            "Enable Focus Buddy",
            value=True,
            key="buddy_toggle"
        )

        idle_limit = st.selectbox(
            "Reminder interval",
            [30, 60, 90, 120, 180],
            index=1,
            format_func=lambda x: f"{x} seconds",
            key="buddy_idle_limit"
        )

    focus_buddy(enabled, idle_limit)

    st.caption(
        "This detects leaving this study page or inactivity on it. "
        "It does not identify which other website you opened or "
        "close other tabs."
    )


show_study_room("ABC123", "Student")
