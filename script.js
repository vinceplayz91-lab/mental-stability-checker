/**
 * Mental Stability Checker System — script.js
 * Handles: multi-step form navigation, form submission, result animations
 */

/* ============================================================
   MULTI-STEP FORM LOGIC (check.html)
   ============================================================ */

// Track which question (1-4) is currently visible
let currentQuestion = 1;
const TOTAL_QUESTIONS = 4;

// Field names in order (matches data-question attributes)
const FIELDS = ["mood", "stress", "sleep", "energy"];

/**
 * Show the given question block and hide the others.
 * Updates progress bar and navigation button visibility.
 */
function showQuestion(num) {
  document.querySelectorAll(".question-block").forEach((block) => {
    block.classList.remove("active");
  });

  const target = document.querySelector(`.question-block[data-question="${num}"]`);
  if (target) {
    target.classList.add("active");
  }

  // Update progress bar (25% per question)
  const bar = document.getElementById("progressBar");
  const label = document.getElementById("progressLabel");
  if (bar)   bar.style.width = `${(num / TOTAL_QUESTIONS) * 100}%`;
  if (label) label.textContent = `Question ${num} of ${TOTAL_QUESTIONS}`;

  // Toggle Back / Next / Submit buttons
  const btnBack   = document.getElementById("btnBack");
  const btnNext   = document.getElementById("btnNext");
  const btnSubmit = document.getElementById("btnSubmit");

  if (btnBack)   btnBack.style.display   = num > 1 ? "inline-flex" : "none";
  if (btnNext)   btnNext.style.display   = num < TOTAL_QUESTIONS ? "inline-flex" : "none";
  if (btnSubmit) btnSubmit.style.display = num === TOTAL_QUESTIONS ? "inline-flex" : "none";

  currentQuestion = num;
}

/**
 * Validate that the current question has a selection.
 * Returns true if valid, false if not (and shows inline error).
 */
function validateCurrent() {
  const fieldName = FIELDS[currentQuestion - 1];
  const selected  = document.querySelector(`input[name="${fieldName}"]:checked`);
  const errorEl   = document.getElementById(`error-${fieldName}`);

  if (!selected) {
    if (errorEl) errorEl.classList.remove("hidden");
    return false;
  }

  if (errorEl) errorEl.classList.add("hidden");
  return true;
}

/** Move to the next question (with validation). */
function nextQuestion() {
  if (!validateCurrent()) return;
  if (currentQuestion < TOTAL_QUESTIONS) {
    showQuestion(currentQuestion + 1);
  }
}

/** Move to the previous question. */
function prevQuestion() {
  if (currentQuestion > 1) {
    showQuestion(currentQuestion - 1);
  }
}

/* ── Radio card: clear error as soon as user picks an option ── */
document.querySelectorAll('input[type="radio"]').forEach((radio) => {
  radio.addEventListener("change", () => {
    const errorEl = document.getElementById(`error-${radio.name}`);
    if (errorEl) errorEl.classList.add("hidden");
  });
});

/* ── Form submission ── */
const form = document.getElementById("mentalForm");
if (form) {
  form.addEventListener("submit", async (e) => {
    e.preventDefault();

    // Validate the last question before submitting
    if (!validateCurrent()) return;

    // Collect all answers
    const formData = {};
    FIELDS.forEach((field) => {
      const checked = document.querySelector(`input[name="${field}"]:checked`);
      if (checked) formData[field] = checked.value;
    });

    // Show loading spinner on submit button
    const submitText    = document.getElementById("submitText");
    const submitSpinner = document.getElementById("submitSpinner");
    const btnSubmit     = document.getElementById("btnSubmit");

    if (submitText)    submitText.classList.add("hidden");
    if (submitSpinner) submitSpinner.classList.remove("hidden");
    if (btnSubmit)     btnSubmit.disabled = true;

    try {
      // POST to Flask backend
      const response = await fetch("/submit", {
        method:  "POST",
        headers: { "Content-Type": "application/json" },
        body:    JSON.stringify(formData),
      });

      if (!response.ok) {
        throw new Error(`Server error: ${response.status}`);
      }

      const data = await response.json();

      if (data.status === "ok") {
        // Redirect to result page (session data already set server-side)
        window.location.href = "/result";
      } else {
        throw new Error("Unexpected response from server.");
      }
    } catch (err) {
      console.error("Submission error:", err);
      alert("Something went wrong. Please try again.");

      // Restore button state
      if (submitText)    submitText.classList.remove("hidden");
      if (submitSpinner) submitSpinner.classList.add("hidden");
      if (btnSubmit)     btnSubmit.disabled = false;
    }
  });
}

/* ── Initialise form to question 1 on page load ── */
if (document.getElementById("mentalForm")) {
  showQuestion(1);
}

/* ============================================================
   RESULT PAGE ANIMATIONS (result.html)
   ============================================================ */

/**
 * Animate the SVG score ring using stroke-dashoffset.
 * Full circle circumference = 2π × r = 2π × 52 ≈ 326.73
 */
function animateRing() {
  const ring = document.getElementById("ringProgress");
  if (!ring) return;

  const score          = parseInt(ring.dataset.score, 10) || 0;
  const circumference  = 326.73;
  const offset         = circumference - (score / 100) * circumference;

  // Small delay so the CSS transition is visible after page paint
  requestAnimationFrame(() => {
    setTimeout(() => {
      ring.style.strokeDashoffset = offset;
    }, 300);
  });
}

/* Run on result page load */
if (document.getElementById("ringProgress")) {
  animateRing();

  // Stagger tip items with a fade-in
  document.querySelectorAll(".tip-result-item").forEach((item, index) => {
    item.style.opacity   = "0";
    item.style.transform = "translateX(-10px)";
    item.style.transition = `opacity .4s ease ${0.6 + index * 0.12}s, transform .4s ease ${0.6 + index * 0.12}s`;

    requestAnimationFrame(() => {
      setTimeout(() => {
        item.style.opacity   = "1";
        item.style.transform = "translateX(0)";
      }, 100);
    });
  });
}

/* ============================================================
   GENERAL UX HELPERS
   ============================================================ */

/** Smooth scroll for any in-page anchor links */
document.querySelectorAll('a[href^="#"]').forEach((anchor) => {
  anchor.addEventListener("click", (e) => {
    const target = document.querySelector(anchor.getAttribute("href"));
    if (target) {
      e.preventDefault();
      target.scrollIntoView({ behavior: "smooth" });
    }
  });
});
