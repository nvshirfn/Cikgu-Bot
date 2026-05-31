# Cikgu Bot — Year 6 Science AI Tutor

An AI-powered chatbot web app that helps Malaysian Year 6 primary school students learn Science in a fun and interactive way.

**Live Demo:** [https://cikgu-bot.onrender.com](https://cikgu-bot.onrender.com)

---

## Features

- **AI Chatbot** — Ask any Science question and get simple, easy-to-understand answers aligned with the Malaysian Year 6 Science syllabus
- **Science Quiz** — Generate multiple-choice questions on any topic and test your knowledge
- **Gamification** — Earn points, maintain daily streaks, and unlock badges as you learn
- **Leaderboard** — See the top 5 students ranked by points

## Gamification System

| Action | Points |
|---|---|
| Sending a chat message | +10 pts |
| Correct quiz answer | +20 pts |
| Daily streak bonus | +5 pts |

| Badge | Requirement |
|---|---|
| 🥉 Science Beginner | 100 points |
| 🥈 Science Explorer | 300 points |
| 🥇 Science Master | 600 points |

---

## Tech Stack

- **Backend** — Python, Flask, Flask-SQLAlchemy
- **AI** — OpenAI API (`gpt-4o-mini`)
- **Database** — SQLite
- **Frontend** — HTML, CSS, Vanilla JavaScript

---

## Setup

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
cd YOUR_REPO_NAME
```

### 2. Create and activate a virtual environment
```bash
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install flask flask-sqlalchemy openai python-dotenv
```

### 4. Configure your API key

Create an `app.env` file in the project root:
```
OPENAI_API_KEY=your-openai-api-key-here
```

### 5. Run the app
```bash
python CikguBot.py
```

Then open your browser and go to `http://127.0.0.1:5000`

---

## Topics Covered

- Scientific Process Skills
- Physical Science (forces, speed, air pressure)
- Life Science (human body systems, microorganisms)
- Materials Science (food preservation, waste management)
- Earth and Space Science (eclipses, solar system)
- Technology and Engineering
