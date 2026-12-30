import math
import secrets
import threading
import time
import streamlit as st


# ---------------------------------------------------------
# UniStud - Study Rooms + Focus Buddy
# Install:
#   pip install --upgrade streamlit
# Run:
#   streamlit run app.py
# ---------------------------------------------------------


def focus_buddy(enabled, idle_limit):
    """Runs Focus Buddy in the browser, so it reacts as soon as you return."""
    page = """
    <div id="fb-status" style="padding:14px;border-radius:10px;border:1px solid #e0b15a;">
        Focus Buddy is starting...
    </div>
    <script>
    (() => {
        window.fbConfig = {enabled: __ENABLED__, idleLimit: __LIMIT__};
        if (window.fbState) return;

        const s = window.fbState = {awaySince: null, lastActive: Date.now(), lastAway: 0};

        const popup = (text) => {
            document.getElementById("fb-popup")?.remove();
            const box = document.createElement("div");
            box.id = "fb-popup";
            box.textContent = "🐥 " + text + "  ✖";
            box.style.cssText = "position:fixed;top:80px;right:20px;z-index:999999;" +
                "max-width:320px;padding:18px;border-radius:14px;cursor:pointer;" +
                "background:#fff4c7;color:#4a3410;font-size:16px;" +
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
                s.lastAway = Math.round((Date.now() - s.awaySince) / 1000);
                s.awaySince = null;
                s.lastActive = Date.now();
                popup("Welcome back! You were away for " + s.lastAway +
                      " seconds. Let's get back to your goal!");
            }

            const el = document.getElementById("fb-status");
            if (!el) return;
            const idle = Math.floor((Date.now() - s.lastActive) / 1000);
            let msg = "Focus Buddy is with you! Keep going, one step at a time.";
            if (!on) msg = "Focus Buddy is paused.";
            else if (s.awaySince) msg = "You left the study page. I'll wait here!";
            else if (idle >= window.fbConfig.idleLimit)
                msg = "Still there? No activity for " + idle + " seconds.";
            if (on && s.lastAway) msg += " (Last time away: " + s.lastAway + " seconds)";
            if (el.textContent !== msg) el.textContent = msg;
        };

        document.addEventListener("visibilitychange", check);
        window.addEventListener("blur", check);
        window.addEventListener("focus", check);
        ["mousemove", "mousedown", "keydown", "scroll", "wheel", "touchstart"].forEach(
            (name) => document.addEventListener(
                name, () => { s.lastActive = Date.now(); }, {capture: true, passive: true})
        );
        setInterval(check, 1000);
    })();
    </script>
    """
    page = page.replace("__ENABLED__", "true" if enabled else "false")
    page = page.replace("__LIMIT__", str(int(idle_limit)))
    st.html(page, unsafe_allow_javascript=True)


PRESETS = {
    "Quick Focus (15/3)": (15, 3),
    "Classic Pomodoro (25/5)": (25, 5),
    "Extended Focus (40/10)": (40, 10),
    "Deep Work (50/10)": (50, 10),
    "Extended Deep Work (90/30)": (90, 30),
}
STATUSES = ["Yet to Begin", "Studying", "On a Break", "Completed"]


# ---------- Shared data: every visitor sees the same rooms ----------
@st.cache_resource
def get_store():
    return {"rooms": {}, "lock": threading.RLock()}


store = get_store()


def phase_seconds(timer):
    focus, short = PRESETS[timer["preset"]]
    return {"Focus": focus, "Short Break": short, "Long Break": 20}[timer["phase"]] * 60


def reset_timer(timer, preset):
    timer.update(preset=preset, phase="Focus", running=False, end=None, sessions=0)
    timer["remaining"] = phase_seconds(timer)


def advance_timer(timer):
    """Moves to the next phase when time runs out."""
    with store["lock"]:
        while timer["running"] and time.time() >= timer["end"]:
            if timer["phase"] == "Focus":
                timer["sessions"] += 1
                timer["phase"] = "Long Break" if timer["sessions"] % 4 == 0 else "Short Break"
            else:
                timer["phase"] = "Focus"
            timer["end"] += phase_seconds(timer)
        if timer["running"]:
            timer["remaining"] = math.ceil(timer["end"] - time.time())


def new_member():
    return {"name": st.session_state.username, "goal": "", "done": False,
            "status": STATUSES[0], "seen": time.time()}


def join_room(code):
    with store["lock"]:
        store["rooms"][code]["members"][st.session_state.uid] = new_member()
    st.session_state.room = code
    st.session_state.focus_mode = False


def create_room(name, subject, private):
    with store["lock"]:
        code = secrets.token_hex(3).upper()
        while code in store["rooms"]:
            code = secrets.token_hex(3).upper()
        timer = {}
        reset_timer(timer, "Classic Pomodoro (25/5)")
        store["rooms"][code] = {"name": name, "subject": subject, "private": private,
                                "host": st.session_state.uid, "members": {}, "timer": timer}
    join_room(code)


def leave_room():
    with store["lock"]:
        room = store["rooms"].get(st.session_state.room)
        if room:
            room["members"].pop(st.session_state.uid, None)
    st.session_state.room = None
    st.query_params.clear()


def online(room):
    return [m for m in list(room["members"].values()) if time.time() - m["seen"] < 300]


# ---------- Home page ----------
def lobby():
    st.title("UniStud")
    st.subheader("United in Focus")
    name = st.text_input("Your name", value=st.session_state.username, max_chars=30).strip()
    st.session_state.username = name
    if not name:
        st.info("Enter your name to create or join a room.")

    invite = st.query_params.get("room", "").upper()
    if invite in store["rooms"]:
        st.success(f"You've been invited to **{store['rooms'][invite]['name']}**")
        if st.button("Accept invitation", type="primary", disabled=not name):
            join_room(invite)
            st.rerun()

    create, private, public = st.tabs(["Create a Room", "Join with Code", "Public Rooms"])

    with create:
        kind = st.radio("Room type", ["Private", "Public"], horizontal=True)
        room_name = st.text_input("Room name", placeholder="Exam Prep Squad", max_chars=40)
        subject = st.text_input("Subject or theme", placeholder="Python", max_chars=30)
        if st.button("Create Room", disabled=not name):
            if room_name.strip():
                create_room(room_name.strip(), subject.strip() or "General", kind == "Private")
                st.rerun()
            st.warning("Please enter a room name.")

    with private:
        code = st.text_input("Room code", max_chars=6).strip().upper()
        if st.button("Join Room", disabled=not name):
            if code in store["rooms"]:
                join_room(code)
                st.rerun()
            st.error("No room found with that code.")

    with public:
        public_list(name)


@st.fragment(run_every=5)
def public_list(name):
    search = st.text_input("Search by room name or subject").lower()
    rooms = [(c, r) for c, r in list(store["rooms"].items())
             if not r["private"] and search in (r["name"] + " " + r["subject"]).lower()]
    if not rooms:
        st.write("No public rooms yet. Create the first one!")
    for code, room in rooms:
        with st.container(border=True):
            st.text(room["name"])
            st.caption(f"{room['subject']} · {len(online(room))} studying")
            if st.button("Join", key=f"join_{code}", disabled=not name):
                join_room(code)
                st.rerun()


# ---------- Inside a room ----------
@st.fragment(run_every=2)
def members_panel(code):
    room = store["rooms"][code]
    uid = st.session_state.uid
    with store["lock"]:
        room["members"].setdefault(uid, new_member())["seen"] = time.time()
        # Remove people who closed the tab more than 5 minutes ago
        for key, m in list(room["members"].items()):
            if time.time() - m["seen"] > 300:
                del room["members"][key]
        if room["host"] not in room["members"]:
            room["host"] = next(iter(room["members"]))
    members = list(room["members"].values())
    st.header(f"Room Members ({len(members)})")
    st.dataframe(
        [{"Name": m["name"], "Status": m["status"], "Goal": m["goal"] or "-",
          "Done": "✅" if m["done"] else "⬜"} for m in members],
        hide_index=True, width="stretch")
    done = sum(m["done"] for m in members)
    st.progress(done / len(members), text=f"{done} of {len(members)} goals completed")


@st.fragment(run_every=1)
def timer_panel(code):
    room = store["rooms"][code]
    timer = room["timer"]
    advance_timer(timer)
    # Private: everyone controls the timer. Public: only the host does.
    locked = not room["private"] and room["host"] != st.session_state.uid
    st.header("Shared Pomodoro Timer")
    if locked:
        st.caption("The room host controls this timer.")

    key = f"preset_{code}"
    st.session_state[key] = timer["preset"]
    st.selectbox("Pomodoro style", list(PRESETS), key=key,
                 disabled=locked or timer["running"],
                 on_change=lambda: reset_timer(timer, st.session_state[key]))

    minutes, seconds = divmod(timer["remaining"], 60)
    st.metric(timer["phase"], f"{minutes:02d}:{seconds:02d}")
    st.progress(max(0.0, min(1.0, 1 - timer["remaining"] / phase_seconds(timer))))

    start, pause, reset = st.columns(3)
    if start.button("Start / Resume", disabled=locked or timer["running"], width="stretch"):
        with store["lock"]:
            timer.update(running=True, end=time.time() + timer["remaining"])
        st.rerun()
    if pause.button("Pause", disabled=locked or not timer["running"], width="stretch"):
        with store["lock"]:
            advance_timer(timer)
            timer.update(running=False, end=None)
        st.rerun()
    if reset.button("Reset", disabled=locked, width="stretch"):
        reset_timer(timer, timer["preset"])
        st.rerun()
    st.write("Completed focus sessions:", timer["sessions"])


def buddy_panel():
    st.header("🐣 Focus Buddy")
    st.session_state.buddy_enabled = st.toggle(
        "Enable Focus Buddy", value=st.session_state.buddy_enabled)
    options = [30, 60, 90, 120, 180]
    st.session_state.idle_limit = st.selectbox(
        "Remind me after this much inactivity", options,
        index=options.index(st.session_state.idle_limit),
        format_func=lambda x: f"{x} seconds")
    focus_buddy(st.session_state.buddy_enabled, st.session_state.idle_limit)


def room_page(code):
    room = store["rooms"][code]
    with store["lock"]:
        me = room["members"].setdefault(st.session_state.uid, new_member())

    st.title("Focus Mode" if st.session_state.focus_mode else "UniStud")
    st.text(f"{room['name']} · {room['subject']}")

    if st.session_state.focus_mode:
        st.success("Lock in. Tune out.")
        st.text(f"Your goal: {me['goal'] or '-'}")
        if st.button("Exit Focus Mode"):
            st.session_state.focus_mode = False
            st.rerun()
    else:
        if room["private"]:
            st.write("🔒 Private room. Share this code or link only with friends.")
            st.code(code, language=None)
            st.code(f"{st.context.url.split('?')[0]}?room={code}", language=None)
        else:
            st.write("🌍 Public room. Anyone can join.")
        if st.button("Leave Room"):
            leave_room()
            st.rerun()

        st.header("Your Goal and Status")
        me["goal"] = st.text_input("What are you working on today?", value=me["goal"],
                                   key=f"goal_{code}", max_chars=80).strip()
        me["status"] = st.selectbox("Your status", STATUSES, key=f"status_{code}",
                                    index=STATUSES.index(me["status"]))
        me["done"] = st.checkbox("Mark goal as completed", value=me["done"], key=f"done_{code}")
        members_panel(code)
        if st.button("Enter Focus Mode"):
            st.session_state.focus_mode = True
            st.rerun()

    if st.session_state.focus_mode:
        # Keeps you listed as online while the member table is hidden
        heartbeat(code)

    st.divider()
    timer_panel(code)
    st.divider()
    buddy_panel()


@st.fragment(run_every=10)
def heartbeat(code):
    with store["lock"]:
        store["rooms"][code]["members"].setdefault(st.session_state.uid, new_member())["seen"] = time.time()


# ---------- Run ----------
for key, value in {"uid": secrets.token_hex(8), "username": "", "room": None,
                   "focus_mode": False, "buddy_enabled": True, "idle_limit": 60}.items():
    st.session_state.setdefault(key, value)

if st.session_state.room in store["rooms"]:
    room_page(st.session_state.room)
else:
    lobby()