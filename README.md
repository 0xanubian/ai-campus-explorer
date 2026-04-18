# 🎓 AI Campus Explorer

A smart chatbot that helps students navigate campus buildings and discover events — powered by **Google Gemini 1.5 Flash** and **Flask**.

---

## 📁 Project Structure

```
AI_Campus_Explorer/
├── app.py                  # Flask backend + Gemini API logic
├── campus_data.json        # Campus buildings & events dataset
├── requirements.txt        # Python dependencies
├── templates/
│   └── index.html          # Chatbot frontend UI
└── static/
    └── style.css           # Dark modern styling
```

---

## 🚀 Setup & Run

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Set your Gemini API key
Get your key from: https://makersuite.google.com/app/apikey

**Linux / macOS:**
```bash
export GEMINI_API_KEY="your_api_key_here"
```

**Windows (CMD):**
```cmd
set GEMINI_API_KEY=your_api_key_here
```

**Windows (PowerShell):**
```powershell
$env:GEMINI_API_KEY="your_api_key_here"
```

### 3. Run the server
```bash
python app.py
```

### 4. Open in browser
```
http://localhost:5000
```

---

## 💬 Example Queries

| Query | What it returns |
|-------|----------------|
| Where is the library? | Location, description, Maps link |
| Where are the computer labs? | CS Block info + Maps link |
| What events are happening today? | Random event at a random venue |
| Where is the canteen? | Canteen info + Maps link |
| Where is the girls hostel? | South Hostel info |
| Tell me about Tech Fest | Event description + venue |

---

## ⚙️ How It Works

1. Student types a question in the chat UI
2. JavaScript `fetch()` sends it to `/chat` (POST)
3. Flask checks if it's an **event query** (keywords like "event", "today", "workshop")
4. If yes → picks a **random event** + **random event-allowed building**
5. Full context is sent to **Gemini 1.5 Flash** with a campus-specific system prompt
6. Gemini returns a helpful, formatted response
7. JavaScript renders the reply with Maps links as clickable buttons

---

## 🔒 Safety

The system prompt restricts the bot to **campus-only queries**. Off-topic questions (general knowledge, coding help, etc.) get the response: *"This assistant only answers campus-related questions."*
