"""
AI Campus Explorer - Backend (app.py)
======================================
Flask server that:
1. Serves the chatbot UI
2. Loads campus_data.json
3. Connects to Google Gemini API
4. Handles /chat POST requests
5. Returns building info, maps links, and event suggestions
"""

import os
import json
import random
import datetime
import google.generativeai as genai
from flask import Flask, render_template, request, jsonify

# ─── App Setup ────────────────────────────────────────────────────────────────
app = Flask(__name__)

# ─── Load Campus Data ─────────────────────────────────────────────────────────
# Load the JSON file once at startup so every request can use it
DATA_FILE = os.path.join(os.path.dirname(__file__), "campus_data.json")

with open(DATA_FILE, "r") as f:
    campus_data = json.load(f)

buildings = campus_data["buildings"]       # list of building dicts
events    = campus_data["events"]          # list of event dicts

# Pre-filter buildings where events are allowed (used for random event assignment)
event_buildings = [b for b in buildings if b.get("events_allowed", False)]

# ─── Gemini API Setup ─────────────────────────────────────────────────────────
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")

if not GEMINI_API_KEY:
    print("⚠️  WARNING: GEMINI_API_KEY environment variable not set.")
    print("   Export it before running:  export GEMINI_API_KEY='your_key_here'")

genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-2.5-flash")

# ─── System Prompt ────────────────────────────────────────────────────────────
# This tells Gemini to stay on-topic and only answer campus-related queries.
# The campus data is injected here so Gemini has full context.
def build_system_prompt():
    buildings_summary = "\n".join(
        f"- {b['name']} ({b['type']}): {b['description']} | Maps: {b['maps_link']} | Events Allowed: {b['events_allowed']}"
        for b in buildings
    )
    return f"""You are AI Campus Explorer, a friendly and helpful assistant for students of this college campus.

Your ONLY job is to answer questions related to the campus — including:
  - Building locations (library, labs, canteen, hostels, admin block, departments, sports complex, etc.)
  - Campus events (tech fest, sports day, workshops, seminars, club meetings)
  - Facilities and services available on campus

If a user asks anything NOT related to campus (e.g., general knowledge, coding help, jokes, weather, etc.),
respond with exactly: "This assistant only answers campus-related questions."

CAMPUS BUILDINGS DATA:
{buildings_summary}

When answering location queries:
  - Clearly state the building name
  - Provide its description
  - Always include the Google Maps link on its own line prefixed with "📍 Google Maps:"
  - Keep answers clear, friendly, and concise

When answering event queries, the backend will inject real-time event info — just use the context provided.
Always be encouraging and helpful to students. Use relevant emojis to make responses friendly. 🎓
"""

# ─── Helper: Detect Event Query ────────────────────────────────────────────────
EVENT_KEYWORDS = ["event", "today", "happening", "schedule", "fest", "workshop",
                   "seminar", "sports", "club", "activity", "activities"]

def is_event_query(user_message: str) -> bool:
    """Returns True if the user is asking about campus events."""
    msg_lower = user_message.lower()
    return any(kw in msg_lower for kw in EVENT_KEYWORDS)

# ─── Helper: Build Event Context ───────────────────────────────────────────────
def get_random_event_context() -> str:
    """
    Picks a random event and a random event-allowed building.
    Returns a formatted string to inject into the Gemini prompt.
    """
    event    = random.choice(events)
    building = random.choice(event_buildings)
    today    = datetime.date.today().strftime("%A, %d %B %Y")

    return (
        f"Today is {today}.\n"
        f"The highlighted campus event is:\n"
        f"  Event Name: {event['name']}\n"
        f"  Description: {event['description']}\n"
        f"  Venue: {building['name']}\n"
        f"  Venue Description: {building['description']}\n"
        f"  📍 Google Maps: {building['maps_link']}\n"
    )

# ─── Routes ───────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    """Serve the main chatbot UI."""
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    """
    POST /chat
    Expects JSON: { "message": "user's message here" }
    Returns JSON: { "reply": "bot's response here" }
    """
    data = request.get_json()

    if not data or "message" not in data:
        return jsonify({"reply": "Invalid request. Please send a message."}), 400

    user_message = data["message"].strip()

    if not user_message:
        return jsonify({"reply": "Please type something to ask me! 😊"}), 400

    # Build the prompt parts
    system_prompt = build_system_prompt()

    # If the user is asking about events, inject live event context
    event_context = ""
    if is_event_query(user_message):
        event_context = f"\n\n[REAL-TIME EVENT INFO]\n{get_random_event_context()}"

    # Full prompt sent to Gemini
    full_prompt = (
        f"{system_prompt}"
        f"{event_context}"
        f"\n\nStudent's Question: {user_message}"
    )

    try:
        response = model.generate_content(full_prompt)
        reply = response.text.strip()
    except Exception as e:
        print(f"Gemini API Error: {e}")
        reply = "⚠️ Sorry, I couldn't connect to the AI service right now. Please check your GEMINI_API_KEY and try again."

    return jsonify({"reply": reply})


# ─── Run ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("🎓 AI Campus Explorer is starting...")
    print("   Open http://localhost:5000 in your browser")
    print("   Make sure GEMINI_API_KEY is set in your environment!\n")
    app.run(debug=True, host="0.0.0.0", port=5000)
