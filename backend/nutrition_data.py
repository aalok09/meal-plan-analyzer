"""
Local nutrition dataset (per 100g unless noted).
In production, swap this for USDA FoodData Central (https://fdc.nal.usda.gov/api)
— it's free, has 400k+ foods, and removes the need to hardcode data.
Keeping it local/hardcoded here so the app has zero external dependency
for the core "compute macros" step, which is the main lever for response time.
"""

FOOD_DB = {
    "chicken breast":   {"kcal": 165, "protein": 31, "carbs": 0,  "fat": 3.6, "tags": ["non-veg", "high-protein"]},
    "paneer":           {"kcal": 265, "protein": 18, "carbs": 3,  "fat": 21,  "tags": ["veg", "high-protein"]},
    "tofu":             {"kcal": 76,  "protein": 8,  "carbs": 2,  "fat": 4.8, "tags": ["vegan", "veg", "high-protein"]},
    "eggs":             {"kcal": 155, "protein": 13, "carbs": 1.1,"fat": 11,  "tags": ["veg", "high-protein"]},
    "salmon":           {"kcal": 208, "protein": 20, "carbs": 0,  "fat": 13,  "tags": ["non-veg", "high-protein"]},
    "lentils (dal)":    {"kcal": 116, "protein": 9,  "carbs": 20, "fat": 0.4, "tags": ["vegan", "veg", "high-protein"]},
    "chickpeas":        {"kcal": 164, "protein": 9,  "carbs": 27, "fat": 2.6, "tags": ["vegan", "veg"]},
    "rice (cooked)":    {"kcal": 130, "protein": 2.7,"carbs": 28, "fat": 0.3, "tags": ["vegan", "veg", "carb"]},
    "brown rice":       {"kcal": 123, "protein": 2.7,"carbs": 26, "fat": 1,   "tags": ["vegan", "veg", "carb"]},
    "roti/chapati":     {"kcal": 297, "protein": 11, "carbs": 55, "fat": 4.2, "tags": ["vegan", "veg", "carb"]},
    "oats":             {"kcal": 389, "protein": 17, "carbs": 66, "fat": 7,   "tags": ["vegan", "veg", "carb"]},
    "sweet potato":     {"kcal": 86,  "protein": 1.6,"carbs": 20, "fat": 0.1, "tags": ["vegan", "veg", "carb"]},
    "broccoli":         {"kcal": 34,  "protein": 2.8,"carbs": 7,  "fat": 0.4, "tags": ["vegan", "veg", "veg-side"]},
    "spinach":          {"kcal": 23,  "protein": 2.9,"carbs": 3.6,"fat": 0.4, "tags": ["vegan", "veg", "veg-side"]},
    "mixed vegetables": {"kcal": 65,  "protein": 2.8,"carbs": 13, "fat": 0.3, "tags": ["vegan", "veg", "veg-side"]},
    "greek yogurt":     {"kcal": 59,  "protein": 10, "carbs": 3.6,"fat": 0.4, "tags": ["veg", "high-protein"]},
    "almonds":          {"kcal": 579, "protein": 21, "carbs": 22, "fat": 50,  "tags": ["vegan", "veg", "fat"]},
    "peanut butter":    {"kcal": 588, "protein": 25, "carbs": 20, "fat": 50,  "tags": ["vegan", "veg", "fat"]},
    "banana":           {"kcal": 89,  "protein": 1.1,"carbs": 23, "fat": 0.3, "tags": ["vegan", "veg", "fruit"]},
    "apple":            {"kcal": 52,  "protein": 0.3,"carbs": 14, "fat": 0.2, "tags": ["vegan", "veg", "fruit"]},
    "milk":             {"kcal": 42,  "protein": 3.4,"carbs": 5,  "fat": 1,   "tags": ["veg"]},
    "olive oil":        {"kcal": 884, "protein": 0,  "carbs": 0,  "fat": 100, "tags": ["vegan", "veg", "fat"]},
}

def get_food(name: str):
    return FOOD_DB.get(name.lower().strip())

def list_foods_by_diet(diet: str):
    """diet: 'vegan' | 'veg' | 'non-veg' | 'any'"""
    if diet == "any":
        return list(FOOD_DB.keys())
    return [name for name, data in FOOD_DB.items() if diet in data["tags"]]
