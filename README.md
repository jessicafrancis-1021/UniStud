# 🐥 UniStud: United in Focus

A study-room website where students join private or public rooms, set goals and share a Pomodoro timer, with a Focus Buddy to help them stay on track.

**Team Twilink:** Daisy Sharon and Jessica (CSE-A, 1st Year)

## Problem
Students studying on their own often get distracted, feel isolated and lack accountability.

## Features
- **Private rooms** with a room code and invite link
- **Public rooms** that anyone can browse and join
- **Shared Pomodoro timer** (controlled by the host in public rooms)
- **Goals, statuses and group progress**
- **Focus Buddy:** welcomes you back after you switch tabs and notices inactivity
- **Growing chick:** egg, hatchling, chick, champion
- **Room garden:** completed sessions plant flowers
- **"I'm stuck" board** and **teach-back breaks**
- **Mood check-in**, **focus report card** and **Focus Mode**
- **Colour picker** inside rooms

## Tech Stack
Python, Streamlit, JavaScript, HTML, CSS and SVG

## Run Locally
```bash
pip install -r requirements.txt
streamlit run app.py
```
To study with friends on the same network, open the **Network URL** shown in the terminal and share the invite link created there.

## How to Use
1. Enter your name.
2. Create a room, join with a code or pick a public room.
3. Set your goal and mood.
4. Start the shared timer and study.

Tip: choose **Demo (1/1)** for one-minute sessions.

## Limitations
- Rooms and progress are stored in memory, so they are cleared when the app restarts.
- There are no user accounts, and refreshing the page means joining again.

## Future Scope
Logins, a database for saved progress and a mobile version.
