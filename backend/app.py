"""
Meal Plan Analyzer — Backend
-----------------------------
Flow:
  1. User submits goals (calories, diet type, allergies) via POST /api/generate-plan
  2. We ask Gemini ONLY to pick meal names + portions from our known food list
     (fast, cheap, and avoids hallucinated nutrition numbers)
  3. We compute exact macros locally from nutrition_data.py (instant, no API call)
  4. Frontend renders the plan + macro chart

Run locally:
  pip install -r requirements.txt
  set GEMINI_API_KEY in .env (copy .env.example)
  python app.py
"""

import os
import json
import time
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
import google.generativeai as genai

from nutrition_data import get_food, list_foods_by_diet, FOOD_DB

load_dotenv()

app = Flask(__name__)
CORS(app)  # allow the Next.js/static frontend to call this API from another origin

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

model = genai.GenerativeModel("gemini-flash-latest") if GEMINI_API_KEY else None

# Simple in-memory cache: identical requests return instantly on repeat.
# Swap for Redis in production if you need it to persist across restarts/instances.
_cache = {}


def cache_key(payload: dict) -> str:
    return json.dumps(payload, sort_keys=True)


def build_prompt(calories: int, diet: str, meals_per_day: int, allergies: list, goal: str) -> str:
    available = list_foods_by_diet(diet)
    allergy_str = ", ".join(allergies) if allergies else "none"
    return f"""You are a meal planning assistant. Choose foods ONLY from this exact list
(do not invent new foods): {available}

Build a {meals_per_day}-meal daily plan totaling approximately {calories} kcal.
Goal: {goal}. Diet type: {diet}. Allergies to avoid: {allergy_str}.

Respond with STRICT JSON only, no markdown, no explanation, in this exact shape:
{{
  "meals": [
    {{"name": "Breakfast", "items": [{{"food": "oats", "grams": 80}}, {{"food": "banana", "grams": 100}}]}},
    {{"name": "Lunch", "items": [...]}},
    ...
  ]
}}
"""


def compute_macros(items: list) -> dict:
    """Local, deterministic macro calculation — no LLM call, near-zero latency."""
    totals = {"kcal": 0, "protein": 0, "carbs": 0, "fat": 0}
    resolved_items = []
    for item in items:
        food = get_food(item.get("food", ""))
        grams = item.get("grams", 0)
        if not food:
            continue
        factor = grams / 100
        macros = {
            "kcal": round(food["kcal"] * factor, 1),
            "protein": round(food["protein"] * factor, 1),
            "carbs": round(food["carbs"] * factor, 1),
            "fat": round(food["fat"] * factor, 1),
        }
        for k in totals:
            totals[k] += macros[k]
        resolved_items.append({"food": item["food"], "grams": grams, **macros})
    totals = {k: round(v, 1) for k, v in totals.items()}
    return {"items": resolved_items, "totals": totals}


@app.route("/api/foods", methods=["GET"])
def foods():
    """Expose the known food list — useful for the frontend's manual swap dropdown."""
    diet = request.args.get("diet", "any")
    return jsonify({"foods": list_foods_by_diet(diet)})


@app.route("/api/generate-plan", methods=["POST"])
def generate_plan():
    data = request.get_json(force=True)
    calories = data.get("calories", 2000)
    diet = data.get("diet", "any")
    meals_per_day = data.get("mealsPerDay", 3)
    allergies = data.get("allergies", [])
    goal = data.get("goal", "maintenance")

    key = cache_key(data)
    if key in _cache:
        cached = _cache[key]
        cached["cached"] = True
        return jsonify(cached)

    if not model:
        return jsonify({"error": "GEMINI_API_KEY not set on server"}), 500

    prompt = build_prompt(calories, diet, meals_per_day, allergies, goal)

    start = time.time()
    try:
        response = model.generate_content(
            prompt,
            generation_config={"response_mime_type": "application/json"},
        )
        raw = response.text
        plan_data = json.loads(raw)
    except Exception as e:
        return jsonify({"error": f"Generation failed: {str(e)}"}), 500
    gen_time = round(time.time() - start, 2)

    # Enrich each meal with locally computed macros (fast, accurate, deterministic)
    day_totals = {"kcal": 0, "protein": 0, "carbs": 0, "fat": 0}
    for meal in plan_data.get("meals", []):
        result = compute_macros(meal.get("items", []))
        meal["items"] = result["items"]
        meal["totals"] = result["totals"]
        for k in day_totals:
            day_totals[k] += result["totals"][k]

    day_totals = {k: round(v, 1) for k, v in day_totals.items()}

    result = {
        "meals": plan_data.get("meals", []),
        "dayTotals": day_totals,
        "targetCalories": calories,
        "genTimeSeconds": gen_time,
        "cached": False,
    }
    _cache[key] = result
    return jsonify(result)


@app.route("/api/swap-meal-item", methods=["POST"])
def swap_meal_item():
    """
    Swap a single food item without regenerating the whole plan via Gemini.
    This is the endpoint that makes the "swap without full rebuild" UX fast —
    it's pure local computation, no AI call at all.
    """
    data = request.get_json(force=True)
    new_food = data.get("food")
    grams = data.get("grams", 100)

    if not get_food(new_food):
        return jsonify({"error": f"'{new_food}' not in known food list"}), 400

    result = compute_macros([{"food": new_food, "grams": grams}])
    return jsonify(result["items"][0])


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "geminiConfigured": bool(GEMINI_API_KEY)})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
