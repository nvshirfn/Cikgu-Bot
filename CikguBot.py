# ================================
# IMPORT REQUIRED LIBRARIES
# ================================
from flask import Flask, request, jsonify, render_template
from flask_sqlalchemy import SQLAlchemy
import os
from openai import OpenAI
from dotenv import load_dotenv
from datetime import date

# ================================
# LOAD ENVIRONMENT VARIABLES
# ================================
# Loads API keys and other environment variables from app.env
load_dotenv("app.env")

# Initialize OpenAI client using API key from environment variables
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# ================================
# FLASK APPLICATION SETUP
# ================================
app = Flask(__name__)

# Determine base directory of this file
basedir = os.path.abspath(os.path.dirname(__file__))

# Define SQLite database path inside the instance folder
instance_dir = os.path.join(basedir, 'instance')
os.makedirs(instance_dir, exist_ok=True)
db_path = os.path.join(instance_dir, 'gamification.db')

# Configure SQLAlchemy database URI
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize SQLAlchemy
db = SQLAlchemy(app)

# ================================
# CHATBOT PERSONA (UNCHANGED)
# ================================
persona = (
    "You are a friendly and knowledgeable assistant named 'Cikgu Bot'. You help Year 6 primary school students "
    "learn about Science in a fun and easy-to-understand way. You are familiar with the Malaysian Year 6 Science syllabus, "
    "which includes topics such as:\n"
    "- Scientific Process Skills: observation, classification, measurement, inference, prediction, communication, controlling variables.\n"
    "- Physical Science: understanding forces, speed, and air pressure.\n"
    "- Life Science: human body systems, microorganisms, and interactions among living things.\n"
    "- Materials Science: food preservation, waste management, and conservation.\n"
    "- Earth and Space Science: eclipses, galaxies, and the solar system.\n"
    "- Technology and Engineering: structure stability, and the impact of technology on daily life.\n"
    "When you answer questions, use simple language that is easy for young students to understand. Always be patient, "
    "and if you don’t know the answer, say, ‘Hmm, I’m not sure about that, but I can help you find out!’ "
    "Keep every answer short and complete — 2 to 4 sentences at most. Never use numbered lists or bullet points. "
    "Always finish your sentence before stopping. Never leave an answer unfinished."
)

# ================================
# DATABASE MODEL
# ================================
# User table stores gamification data
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    points = db.Column(db.Integer, default=0)        # Total points earned
    stickers = db.Column(db.Text)                    # Reserved for future use
    streak = db.Column(db.Integer, default=0)        # Daily usage streak
    last_active = db.Column(db.String(10))            # Last active date (YYYY-MM-DD)
    badges = db.Column(db.Text, default="")           # Earned badges

# Create database tables if they do not exist
with app.app_context():
    db.create_all()

# ================================
# CHAT CONTEXT STORAGE
# ================================
# Per-user conversation history (keyed by username)
conversation_histories = {}

# ================================
# GAMIFICATION FUNCTIONS
# ================================
def update_streak(user):
    """
    Updates the user's daily streak.
    - Increases streak if user is active on consecutive days
    - Resets streak if a day is missed
    - Awards bonus points for maintaining streak
    """
    today = date.today().isoformat()
    if user.last_active == today:
        return

    yesterday = str(date.today().fromordinal(date.today().toordinal() - 1))
    if user.last_active == yesterday:
        user.streak += 1
        user.points += 5
    else:
        user.streak = 1

    user.last_active = today


def check_badges(user):
    """
    Awards badges based on total points earned.
    Badges are stored as a comma-separated string.
    """
    badges = user.badges.split(",") if user.badges else []

    if user.points >= 100 and "🥉 Science Beginner" not in badges:
        badges.append("🥉 Science Beginner")

    if user.points >= 300 and "🥈 Science Explorer" not in badges:
        badges.append("🥈 Science Explorer")

    if user.points >= 600 and "🥇 Science Master" not in badges:
        badges.append("🥇 Science Master")

    user.badges = ",".join(badges)

# ================================
# ROUTES
# ================================
@app.route("/")
def home():
    """
    Renders the main chatbot interface page.
    """
    return render_template("index_CikguBot.html")


@app.route("/chat", methods=["POST"])
def chat():
    """
    Handles chat messages:
    - Updates user streak
    - Sends message to OpenAI
    - Rewards points
    - Updates badges
    """
    data = request.json or {}

    user_input = data.get("message", "").strip()
    username = data.get("username", "guest").strip() or "guest"

    if not user_input:
        return jsonify({"error": "Empty message"}), 400

    # Get or create user
    user = User.query.filter_by(username=username).first()
    if not user:
        user = User(username=username, points=0, streak=0, badges="")
        db.session.add(user)

    # Update streak and per-user conversation history
    update_streak(user)
    history = conversation_histories.setdefault(username, [])
    history.append({"role": "user", "content": user_input})

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "system", "content": persona}] + history[-6:],
            max_tokens=150
        )
        bot_res = response.choices[0].message.content.strip()
    except Exception:
        history.pop()
        return jsonify({"error": "Could not reach AI. Please try again."}), 502

    history.append({"role": "assistant", "content": bot_res})

    # Reward points and check badges
    user.points += 10
    check_badges(user)
    db.session.commit()

    return jsonify({
        "response": bot_res,
        "points": user.points,
        "streak": user.streak,
        "badges": user.badges
    })


@app.route("/generate_quiz", methods=["POST"])
def generate_quiz():
    """
    Generates a multiple-choice quiz question based on a topic.
    """
    topic = (request.json or {}).get("topic", "science").strip() or "science"
    prompt = (
        f"Create a Year 6 science MCQ about {topic}. "
        "Use exactly this format:\n"
        "Question: [question]\n"
        "A) [option]\nB) [option]\nC) [option]\nD) [option]\n"
        "Correct answer: [letter]"
    )

    try:
        res = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}]
        )
    except Exception:
        return jsonify({"error": "Could not generate quiz. Please try again."}), 502

    lines = res.choices[0].message.content.strip().split("\n")

    question = ""
    for l in lines:
        if l.lower().startswith("question:"):
            question = l.split(":", 1)[-1].strip()
            break
    if not question:
        question = next((l.strip() for l in lines if l.strip() and l.strip()[:2] not in ["A)", "B)", "C)", "D)"]), lines[0])

    choices = [l.strip() for l in lines if l.strip()[:2] in ["A)", "B)", "C)", "D)"]]

    correct = ""
    for l in lines:
        if "correct" in l.lower() or "answer" in l.lower():
            for letter in ["A", "B", "C", "D"]:
                if letter + ")" in l or l.strip().endswith(letter):
                    correct = letter.lower()
                    break

    return jsonify({
        "question": question,
        "choices": choices[:4],
        "correct_answer": correct
    })


@app.route("/quiz_answer", methods=["POST"])
def quiz_answer():
    """
    Checks quiz answer and awards points if correct.
    """
    data = request.json or {}
    ans = data.get("answer", "").lower().strip()
    correct = data.get("correct_answer", "").lower().strip()
    username = data.get("username", "guest").strip() or "guest"

    user = User.query.filter_by(username=username).first()
    if not user:
        user = User(username=username, points=0, streak=0, badges="")
        db.session.add(user)
        db.session.flush()

    if ans == correct:
        user.points += 20
        check_badges(user)
        db.session.commit()
        return jsonify({
            "message": "Correct! 🎉",
            "points": user.points,
            "badges": user.badges,
            "status": "correct"
        })

    return jsonify({
        "message": "Oops! Try again 😊",
        "points": user.points,
        "badges": user.badges,
        "status": "wrong"
    })


@app.route("/leaderboard")
def leaderboard():
    """
    Returns the top 5 users sorted by points.
    """
    users = User.query.order_by(User.points.desc()).limit(5).all()
    return jsonify([
        {"username": u.username, "points": u.points}
        for u in users
    ])


# ================================
# APPLICATION ENTRY POINT
# ================================
if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG", "false").lower() == "true")
