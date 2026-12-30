import html
import math
import secrets
import threading
import time
import streamlit as st


# UniStud - Study Rooms + Focus Buddy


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


# ---------- Colour theme chosen by each user ----------
CHICK = ('<svg xmlns="http://www.w3.org/2000/svg" width="90" height="90" viewBox="0 0 100 100"><circle cx="50" cy="56" r="34" fill="#ffd966"/>'
         '<circle cx="39" cy="48" r="4" fill="#3b2d63"/><circle cx="61" cy="48" r="4" fill="#3b2d63"/>'
         '<path d="M43 58h14l-7 9z" fill="#f29b38"/><circle cx="30" cy="61" r="6" fill="#ffb3b3"/>'
         '<circle cx="70" cy="61" r="6" fill="#ffb3b3"/></svg>')


def apply_theme():
    st.sidebar.title("UniStud")
    accent = st.sidebar.color_picker("Choose your colour", "#6D52BE", key="accent")
    r, g, b = (int(accent[i:i + 2], 16) for i in (1, 3, 5))
    # Dark text on light colours, white text on dark colours
    on_accent = "#1f1f1f" if r * 299 + g * 587 + b * 114 > 150000 else "#ffffff"
    css = """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;800&display=swap');
    .stApp {background: color-mix(in srgb, ACCENT 8%, white); color:#2f2a3d; font-family:Nunito,sans-serif;}
    header[data-testid="stHeader"] {background: transparent;}
    section[data-testid="stSidebar"] {background: color-mix(in srgb, ACCENT 16%, white);}
    h1, h2, h3, [data-testid="stMetricValue"] {color: color-mix(in srgb, ACCENT 60%, black) !important;}
    .stButton button {background: ACCENT !important; color: ONTEXT !important; border:none; border-radius:14px;}
    .stButton button:disabled {opacity:.45;}
    [data-testid="stMetric"] {background:white; border-radius:22px; padding:20px; text-align:center;
        border:2px solid color-mix(in srgb, ACCENT 40%, white);}
    [data-testid="stMetricValue"] {font-size:80px; font-weight:800; justify-content:center;}
    [data-testid="stMetricLabel"] {justify-content:center;}
    [data-testid="stProgress"] [role="progressbar"] > div > div > div {background: ACCENT !important;}
    button[role="tab"][aria-selected="true"] {color: color-mix(in srgb, ACCENT 60%, black) !important;}
    [data-testid="stCheckbox"] label[data-selected="true"] > div:not([data-testid]) {background-color: ACCENT !important;}
    .stMainBlockContainer {max-width:1100px; padding-top:3rem;}
    .stMainBlockContainer h1 {font-size:32px;}
    .st-key-timer_card, .st-key-goal_card, .st-key-members_card {background:white; border-radius:22px;
        padding:24px; box-shadow:0 8px 24px color-mix(in srgb, ACCENT 14%, transparent);}
    .st-key-timer_card {background:linear-gradient(145deg, color-mix(in srgb, ACCENT 18%, white), white);}
    .st-key-timer_card [data-testid="stMetric"] {background:transparent; border:none; padding:0;}
    .st-key-room_card {background:white; border-radius:14px; padding:14px;}
    .st-key-buddy_card {background:#fff6d6; border-radius:22px; padding:18px; align-items:center; text-align:center;}
    .st-key-buddy_card #fb-status {border:none !important; padding:0 !important;}
    </style>
    """
    st.html(css.replace("ACCENT", accent).replace("ONTEXT", on_accent))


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
        for key, m in list(room["members"].items()):
            if time.time() - m["seen"] > 300:
                del room["members"][key]
        if room["host"] not in room["members"]:
            room["host"] = next(iter(room["members"]))
    members = list(room["members"].values())
    done = sum(m["done"] for m in members)
    colours = {"Studying": "#e3d9fb", "On a Break": "#ffefc2",
               "Completed": "#d5f1df", "Yet to Begin": "#ececec"}
    rows = "".join(
        f'<div style="display:flex;gap:12px;padding:12px 0;border-top:1px solid #eee">'
        f'<b style="width:110px">{html.escape(m["name"])}</b>'
        f'<span style="flex:1">{"✅ " if m["done"] else ""}{html.escape(m["goal"] or "-")}</span>'
        f'<span style="background:{colours[m["status"]]};border-radius:99px;padding:2px 12px">'
        f'{m["status"]}</span></div>' for m in members)
    with st.container(key="members_card"):
        st.html(
            f'<div style="display:flex;justify-content:space-between"><b style="font-size:20px">'
            f'Room members ({len(members)})</b><span>{done} of {len(members)} goals done</span></div>'
            f'<div style="height:10px;background:#eee;border-radius:9px;margin:14px 0">'
            f'<div style="height:10px;border-radius:9px;background:#58b985;'
            f'width:{100 * done / len(members)}%"></div></div>{rows}')


@st.fragment(run_every=1)
def timer_panel(code):
    room = store["rooms"][code]
    timer = room["timer"]
    advance_timer(timer)
    # Private: everyone controls the timer. Public: only the host does.
    locked = not room["private"] and room["host"] != st.session_state.uid
    st.markdown("**FOCUS SESSION**", text_alignment="center")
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
    with st.container(key="buddy_card"):
        st.image(CHICK, width=90)
        st.markdown("**Focus Buddy**")
        focus_buddy(st.session_state.buddy_enabled, st.session_state.idle_limit)
    with st.expander("Buddy settings"):
        st.session_state.buddy_enabled = st.toggle(
            "Enable Focus Buddy", value=st.session_state.buddy_enabled, key="buddy_on")
        options = [30, 60, 90, 120, 180]
        st.session_state.idle_limit = st.selectbox(
            "Remind me after", options, index=options.index(st.session_state.idle_limit),
            format_func=lambda x: f"{x} seconds", key="buddy_limit")


def room_page(code):
    room = store["rooms"][code]
    with store["lock"]:
        me = room["members"].setdefault(st.session_state.uid, new_member())

    with st.sidebar:
        with st.container(key="room_card"):
            st.text(room["name"])
            kind = "Private" if room["private"] else "Public"
            st.caption(f"{kind} room · {room['subject']}")
        st.caption("Room code")
        st.code(code, language=None)
        st.caption("Invite link")
        st.code(f"{st.context.url.split('?')[0]}?room={code}", language=None)
        buddy_panel()
        if st.button("Leave Room", width="stretch"):
            leave_room()
            st.rerun()

    title, focus = st.columns([3, 1], vertical_alignment="center")
    title.title(f"Hi {st.session_state.username}, let's focus!")
    label = "Exit Focus Mode" if st.session_state.focus_mode else "Enter Focus Mode"
    if focus.button(label, width="stretch"):
        st.session_state.focus_mode = not st.session_state.focus_mode
        st.rerun()

    if st.session_state.focus_mode:
        st.success(f"Lock in. Tune out. Your goal: {me['goal'] or '-'}")
        heartbeat(code)
        with st.container(key="timer_card"):
            timer_panel(code)
        return

    left, right = st.columns(2)
    with left, st.container(key="timer_card", height="stretch"):
        timer_panel(code)
    with right, st.container(key="goal_card", height="stretch"):
        st.subheader("My goal")
        me["goal"] = st.text_input("What are you working on?", value=me["goal"],
                                   key=f"goal_{code}", max_chars=80).strip()
        me["status"] = st.selectbox("Status", STATUSES, key=f"status_{code}",
                                    index=STATUSES.index(me["status"]))
        me["done"] = st.checkbox("Mark goal as completed", value=me["done"], key=f"done_{code}")
    members_panel(code)


@st.fragment(run_every=10)
def heartbeat(code):
    with store["lock"]:
        store["rooms"][code]["members"].setdefault(st.session_state.uid, new_member())["seen"] = time.time()


# ---------- Run ----------
for key, value in {"uid": secrets.token_hex(8), "username": "", "room": None,
                   "focus_mode": False, "buddy_enabled": True, "idle_limit": 60}.items():
    st.session_state.setdefault(key, value)

apply_theme()

if st.session_state.room in store["rooms"]:
    room_page(st.session_state.room)
else:
    lobby()