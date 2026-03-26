"""
Mental Stability Checker System - Flask Backend
================================================
Run instructions:
    pip install flask
    python app.py

Then open: http://localhost:5000
"""

from flask import Flask, render_template, request, jsonify, session
from abc import ABC, abstractmethod
import os

app = Flask(__name__)
app.secret_key = "mental_stability_secret_key_2024"


# =============================================================================
# ABSTRACT BASE CLASS — defines the interface every checker must implement
# =============================================================================

class MentalChecker(ABC):
    """
    Abstract class that enforces a common interface for mental health evaluation.
    All subclasses must implement collect_data(), analyze_state(), give_feedback().
    """

    @abstractmethod
    def collect_data(self, form_data: dict) -> dict:
        """Parse and validate raw form input into a structured data dict."""
        pass

    @abstractmethod
    def analyze_state(self, data: dict) -> dict:
        """Compute a mental stability score from structured data."""
        pass

    @abstractmethod
    def give_feedback(self, analysis: dict) -> dict:
        """Return a label, emoji, description, and tips based on the analysis."""
        pass


# =============================================================================
# DERIVED CLASS 1 — StabilityAnalyzer
# Responsible for scoring the user's responses
# =============================================================================

class StabilityAnalyzer(MentalChecker):
    """
    Converts user responses into a numeric score (0–100).
    Higher score = more stable mental state.
    """

    # Score tables: each option maps to a point value
    SCORE_MAP = {
        "mood":    {"happy": 30, "neutral": 15, "sad": 0},
        "stress":  {"low": 25, "medium": 12, "high": 0},
        "sleep":   {"good": 25, "average": 12, "poor": 0},
        "energy":  {"high": 20, "normal": 10, "low": 0},
    }

    def collect_data(self, form_data: dict) -> dict:
        """Extract and normalize the four assessment fields from POST data."""
        return {
            "mood":   form_data.get("mood", "neutral").lower().strip(),
            "stress": form_data.get("stress", "medium").lower().strip(),
            "sleep":  form_data.get("sleep", "average").lower().strip(),
            "energy": form_data.get("energy", "normal").lower().strip(),
        }

    def analyze_state(self, data: dict) -> dict:
        """Sum up the score across all four dimensions."""
        score = 0
        for field, value in data.items():
            # Safely look up the value; default to 0 if unrecognised
            score += self.SCORE_MAP.get(field, {}).get(value, 0)

        return {
            "score": score,
            "inputs": data,
        }

    def give_feedback(self, analysis: dict) -> dict:
        """StabilityAnalyzer delegates feedback to FeedbackSystem."""
        # This class focuses only on scoring; feedback is handled separately
        return analysis


# =============================================================================
# DERIVED CLASS 2 — FeedbackSystem
# Responsible for translating a score into human-readable results
# =============================================================================

class FeedbackSystem(MentalChecker):
    """
    Takes an analysis dict and produces a complete result:
    label, emoji, description, colour class, and personalised tips.
    """

    # Tier boundaries (score out of 100)
    STABLE_MIN    = 70
    MODERATE_MIN  = 40

    # Tips are selected based on individual responses for personalisation
    TIPS_LIBRARY = {
        "sad_mood": [
            "Try journaling your thoughts for 10 minutes today.",
            "Reach out to a friend or loved one — connection helps.",
            "Watch or read something that usually makes you smile.",
        ],
        "high_stress": [
            "Practice box breathing: inhale 4s → hold 4s → exhale 4s → hold 4s.",
            "Take a 5-minute walk outside — even brief movement lowers cortisol.",
            "Write down the top 3 things causing stress and tackle just one today.",
        ],
        "poor_sleep": [
            "Avoid screens 1 hour before bed tonight.",
            "Keep a consistent sleep schedule — same wake time every day.",
            "Try a short body-scan meditation before sleeping.",
        ],
        "low_energy": [
            "Drink a full glass of water right now — dehydration causes fatigue.",
            "Do 10 jumping jacks to boost circulation quickly.",
            "Eat a small balanced snack: protein + complex carb.",
        ],
        "general_stable": [
            "Keep up your current routine — consistency is powerful.",
            "Celebrate small wins — acknowledge what you did well today.",
            "Share your positive energy with someone around you.",
        ],
    }

    def collect_data(self, form_data: dict) -> dict:
        """FeedbackSystem accepts an analysis dict, not raw form data."""
        return form_data  # pass-through; real collection done by StabilityAnalyzer

    def analyze_state(self, data: dict) -> dict:
        """Determine the result tier based on numeric score."""
        score = data.get("score", 0)

        if score >= self.STABLE_MIN:
            tier = "stable"
        elif score >= self.MODERATE_MIN:
            tier = "moderate"
        else:
            tier = "high_stress"

        return {**data, "tier": tier}

    def give_feedback(self, analysis: dict) -> dict:
        """Build the full result payload including label, emoji, tips."""
        tier   = analysis.get("tier", "moderate")
        inputs = analysis.get("inputs", {})
        score  = analysis.get("score", 0)

        # --- Result label / emoji / description ---
        tier_info = {
            "stable": {
                "label":       "Stable",
                "emoji":       "😊",
                "description": "You're in a good mental space right now. Keep nurturing your wellbeing!",
                "color_class": "result-stable",
            },
            "moderate": {
                "label":       "Moderate Stress",
                "emoji":       "😐",
                "description": "You're managing, but some areas could use attention. Small changes go a long way.",
                "color_class": "result-moderate",
            },
            "high_stress": {
                "label":       "High Stress",
                "emoji":       "😟",
                "description": "You're under significant stress. It's important to pause, breathe, and seek support.",
                "color_class": "result-high",
            },
        }

        result_meta = tier_info.get(tier, tier_info["moderate"])

        # --- Personalised tips based on user's answers ---
        tips = []

        if inputs.get("mood") == "sad":
            tips.extend(self.TIPS_LIBRARY["sad_mood"])

        if inputs.get("stress") == "high":
            tips.extend(self.TIPS_LIBRARY["high_stress"])

        if inputs.get("sleep") == "poor":
            tips.extend(self.TIPS_LIBRARY["poor_sleep"])

        if inputs.get("energy") == "low":
            tips.extend(self.TIPS_LIBRARY["low_energy"])

        # Always include at least general tips
        if not tips or tier == "stable":
            tips.extend(self.TIPS_LIBRARY["general_stable"])

        # Deduplicate and limit to 4 tips
        seen = set()
        unique_tips = []
        for tip in tips:
            if tip not in seen:
                seen.add(tip)
                unique_tips.append(tip)
        unique_tips = unique_tips[:4]

        return {
            **result_meta,
            "score":  score,
            "tips":   unique_tips,
            "inputs": inputs,
        }


# =============================================================================
# ORCHESTRATOR — wires the two classes together
# =============================================================================

class MentalHealthService:
    """
    High-level service used by Flask routes.
    Uses StabilityAnalyzer to score and FeedbackSystem to format results.
    """

    def __init__(self):
        self.analyzer  = StabilityAnalyzer()
        self.feedback  = FeedbackSystem()

    def process(self, form_data: dict) -> dict:
        """End-to-end pipeline: raw form → structured data → score → feedback."""
        structured = self.analyzer.collect_data(form_data)
        analysis   = self.analyzer.analyze_state(structured)
        with_tier  = self.feedback.analyze_state(analysis)
        result     = self.feedback.give_feedback(with_tier)
        return result


# =============================================================================
# FLASK ROUTES
# =============================================================================

service = MentalHealthService()


@app.route("/")
def index():
    """Landing page."""
    return render_template("index.html")


@app.route("/check")
def check():
    """Assessment form page."""
    return render_template("check.html")


@app.route("/submit", methods=["POST"])
def submit():
    """
    Receives form data (JSON or form-encoded), processes it,
    stores result in session, and returns JSON for the frontend.
    """
    # Support both JSON and standard form submissions
    if request.is_json:
        form_data = request.get_json()
    else:
        form_data = request.form.to_dict()

    result = service.process(form_data)

    # Persist result in session so /result page can read it
    session["result"] = result

    return jsonify({"status": "ok", "result": result})


@app.route("/result")
def result():
    """Result page — reads from session data set by /submit."""
    result_data = session.get("result", None)
    if not result_data:
        # If someone visits /result directly without a session, redirect home
        from flask import redirect, url_for
        return redirect(url_for("index"))
    return render_template("result.html", result=result_data)


@app.route("/api/result")
def api_result():
    """Optional JSON endpoint for the result — used by script.js if needed."""
    result_data = session.get("result", {})
    return jsonify(result_data)


# =============================================================================
# ENTRY POINT
# =============================================================================

if __name__ == "__main__":
    # debug=True enables auto-reload during development
    app.run(debug=True, port=5000)
