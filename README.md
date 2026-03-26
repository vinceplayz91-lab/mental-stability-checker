# 🧠 Mental Stability Checker System

A clean, modern mental health self-assessment web app built with **Python Flask** (backend) and **HTML/CSS/Vanilla JS** (frontend), using **Object-Oriented Programming** with a focus on **Abstraction**.

---

## 📁 Project Structure

```
mental_stability_checker/
├── app.py                  # Flask backend — OOP classes & routes
├── README.md
├── templates/
│   ├── index.html          # Landing page
│   ├── check.html          # Assessment form (multi-step)
│   └── result.html         # Result & tips page
└── static/
    ├── style.css           # All styles (calming blue/green theme)
    └── script.js           # Form logic, submission, animations
```

---

## 🚀 How to Run Locally

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/mental-stability-checker.git
cd mental-stability-checker
```

### 2. Install dependencies
```bash
pip install flask
```

### 3. Run the app
```bash
python app.py
```

### 4. Open in your browser
```
http://localhost:5000
```

---

## 🧩 OOP Architecture (app.py)

| Class | Type | Responsibility |
|-------|------|----------------|
| `MentalChecker` | Abstract Base Class | Defines `collect_data()`, `analyze_state()`, `give_feedback()` |
| `StabilityAnalyzer` | Derived | Parses form input → computes numeric score (0–100) |
| `FeedbackSystem` | Derived | Maps score → tier → label, emoji, personalised tips |
| `MentalHealthService` | Orchestrator | Wires both classes together; used by Flask routes |

---

## ✨ Features

- **4-question multi-step form** — Mood · Stress · Sleep · Energy
- **Animated score ring** (SVG) with score out of 100
- **3 result tiers** — Stable 😊 · Moderate Stress 😐 · High Stress 😟
- **Personalised tips** based on individual answers
- **Responsive layout** — works on mobile & desktop
- **Disclaimer** — clearly marked as non-medical

---

## ⚠️ Disclaimer

> This system is **not a medical diagnosis tool**. If you are experiencing serious mental health concerns, please consult a qualified healthcare professional.

---

## 🛠️ Tech Stack

- **Backend:** Python 3, Flask
- **Frontend:** HTML5, CSS3, Vanilla JavaScript
- **Fonts:** DM Serif Display, DM Sans (Google Fonts)
- **No database required** — session-based result storage
