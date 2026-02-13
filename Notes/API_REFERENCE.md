# API Reference — Obesity Risk Prediction System

**Base URL**: `http://localhost:8000/api/v1`

---

## Endpoints

### 1. `POST /predict` — Obesity Risk Prediction

Accepts user health data, runs ML model inference + SHAP explanation, saves results to database.

#### Request Body (`UserInput`)

```json
{
    "age": 25,
    "gender": "Male",
    "height": 1.75,
    "weight": 80.0,
    "family_history": "yes",
    "favc": "yes",
    "fcvc": 2.0,
    "ncp": 3.0,
    "caec": "Sometimes",
    "smoke": "no",
    "ch2o": 2.0,
    "scc": "no",
    "faf": 1.0,
    "tue": 1.0,
    "calc": "Sometimes",
    "mtrans": "Public_Transportation"
}
```

| Field | Type | Validation | Description |
|-------|------|------------|-------------|
| `age` | int | 1–119 | User age |
| `gender` | string | `Male` or `Female` | Biological sex |
| `height` | float | 0.5–3.0 | Height in meters |
| `weight` | float | 10–500 | Weight in kg |
| `family_history` | string | `yes` or `no` | Family history of overweight |
| `favc` | string | `yes` or `no` | Frequent high-calorie food consumption |
| `fcvc` | float | 1–3 | Vegetable consumption frequency |
| `ncp` | float | 1–4 | Number of main meals |
| `caec` | string | `no`, `Sometimes`, `Frequently`, `Always` | Food between meals |
| `smoke` | string | `yes` or `no` | Smoking habit |
| `ch2o` | float | 1–3 | Daily water intake (liters) |
| `scc` | string | `yes` or `no` | Calorie monitoring |
| `faf` | float | 0–3 | Physical activity frequency |
| `tue` | float | 0–2 | Technology usage time (hours) |
| `calc` | string | `no`, `Sometimes`, `Frequently`, `Always` | Alcohol consumption |
| `mtrans` | string | `Automobile`, `Motorbike`, `Bike`, `Public_Transportation`, `Walking` | Transportation mode |

#### Response (`PredictionResponse`)

```json
{
    "assessment_id": 1,
    "bmi": 26.12,
    "predicted_class": "Overweight_Level_I",
    "risk_score": 0.72,
    "class_probabilities": {
        "Insufficient_Weight": 0.01,
        "Normal_Weight": 0.15,
        "Overweight_Level_I": 0.42,
        "Overweight_Level_II": 0.18,
        "Obesity_Type_I": 0.10,
        "Obesity_Type_II": 0.02,
        "Obesity_Type_III": 0.00
    },
    "top_features": [
        {"name": "BMI", "value": 0.2345},
        {"name": "Weight", "value": 0.1892},
        {"name": "FAVC_yes", "value": 0.0823},
        {"name": "family_history_with_overweight_yes", "value": 0.0712},
        {"name": "Age", "value": 0.0456},
        {"name": "FAF", "value": -0.0321},
        {"name": "CH2O", "value": -0.0198}
    ],
    "explanation": "The model predicts this class primarily because of: BMI, Weight, FAVC_yes.",
    "warnings": []
}
```

| Field | Type | Description |
|-------|------|-------------|
| `assessment_id` | int | Database ID for this assessment (used in personalization) |
| `bmi` | float | Computed BMI value |
| `predicted_class` | string | One of 7 obesity classes |
| `risk_score` | float | 0.0–1.0, sum of overweight/obesity probabilities |
| `class_probabilities` | dict | Probability for each of 7 classes |
| `top_features` | list | Top 7 SHAP features with importance values |
| `explanation` | string | Natural language explanation of top contributors |
| `warnings` | list | Safety warnings from rule engine |

**Status Codes**: `200 OK`, `422 Validation Error`, `500 Internal Server Error`

---

### 2. `POST /personalize` — Personalized Plan Generation

Retrieves assessment + prediction from DB, calls LLM to generate a personalized health plan, applies safety rules.

#### Request Body (`PersonalizationInput`)

```json
{
    "assessment_id": 1,
    "user_preferences": "I prefer home workouts",
    "allergies": "nuts, dairy",
    "food_type": "Vegetarian",
    "time_available": "30 mins/day",
    "budget": "moderate",
    "region": "India"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `assessment_id` | int | Yes | ID from previous `/predict` response |
| `user_preferences` | string | No | Free-text preferences |
| `allergies` | string | No | Comma-separated allergies |
| `food_type` | string | No | Veg, Non-Veg, Vegan |
| `time_available` | string | No | Available workout time |
| `budget` | string | No | Budget level |
| `region` | string | No | Geographical region (default: Global) |

#### Response (`PersonalizationResponse`)

```json
{
    "assessment_id": 1,
    "diet_plan": {
        "daily_calories": "1800-2000 kcal",
        "breakfast": "2 eggs scrambled + 1 slice whole wheat toast + 1/2 avocado + green tea (350 kcal)",
        "lunch": "Grilled chicken (150g) + brown rice (3/4 cup) + mixed salad (500 kcal)",
        "dinner": "Baked salmon (120g) + quinoa (3/4 cup) + roasted vegetables (450 kcal)",
        "snacks": "Greek yogurt (150g) + handful of almonds (200 kcal)",
        "hydration": "8-10 glasses of water, 2 cups green tea"
    },
    "workout_plan": {
        "frequency": "5 days/week",
        "exercises": [
            "Day 1: 30 min brisk walking + 15 min bodyweight squats (3x12)",
            "Day 2: 20 min cycling + 10 min plank variations",
            "Day 3: Rest / Light stretching",
            "Day 4: 25 min swimming + 10 min core exercises",
            "Day 5: 30 min yoga + 15 min resistance band workout"
        ],
        "duration": "30-45 minutes"
    },
    "habit_nudges": [
        "Practice mindful eating: chew slowly, avoid screens during meals",
        "Prep meals on Sunday to avoid unhealthy weekday choices",
        "Set phone reminders to drink water every 2 hours"
    ],
    "safety_disclaimer": "This plan is for informational purposes only and does not constitute medical advice. Consult your healthcare provider before starting any new diet or exercise program."
}
```

| Field | Type | Description |
|-------|------|-------------|
| `assessment_id` | int | Reference to the assessment |
| `diet_plan` | dict | Detailed meal plan with calories and portions |
| `workout_plan` | dict | Structured exercise schedule |
| `habit_nudges` | list | Behavioral change suggestions (may include safety notes from rule engine) |
| `safety_disclaimer` | string | Medical disclaimer |

**Status Codes**: `200 OK`, `404 Assessment Not Found`, `500 Internal Server Error`

---

### 3. `POST /feedback` — Submit User Feedback

Records whether the user followed their plan and any comments.

#### Request Body (`FeedbackInput`)

```json
{
    "assessment_id": 1,
    "followed_plan": true,
    "comments": "Lost 2kg this week, feeling great!"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `assessment_id` | int | Yes | Assessment to provide feedback for |
| `followed_plan` | bool | Yes | Whether user followed the plan |
| `comments` | string | No | Free-text feedback |

#### Response

```json
{
    "status": "success",
    "message": "Feedback submitted successfully"
}
```

**Status Codes**: `200 OK`, `404 Assessment Not Found`, `500 Internal Server Error`

---

### 4. `GET /` — Health Check

Root endpoint (no prefix).

#### Response
```json
{
    "message": "Obesity Risk Prediction API is running"
}
```

---

## Database Schema

```
┌──────────────┐     ┌──────────────┐     ┌──────────────────┐     ┌──────────────┐
│    users     │     │ assessments  │     │   predictions    │     │   feedback   │
├──────────────┤     ├──────────────┤     ├──────────────────┤     ├──────────────┤
│ id (PK)      │◄────│ user_id (FK) │     │ id (PK)          │     │ id (PK)      │
│ username     │     │ id (PK)      │◄────│ assessment_id(FK)│     │ assessment_id│
│ created_at   │     │ created_at   │     │ predicted_class  │     │ followed_plan│
│              │     │ age          │     │ risk_score       │     │ comments     │
│              │     │ gender       │     │ class_probs(JSON)│     │ created_at   │
│              │     │ height       │     │ top_features(JSON│     └──────────────┘
│              │     │ weight       │     │ explanation      │
│              │     │ bmi          │     └──────────────────┘
│              │     │ family_hist  │
│              │     │ favc...mtrans│     ┌──────────────────┐
│              │     │              │◄────│personalized_plans│
│              │     └──────────────┘     ├──────────────────┤
│              │                          │ id (PK)          │
│              │                          │ assessment_id(FK)│
│              │                          │ created_at       │
│              │                          │ diet_plan (JSON) │
│              │                          │ workout_plan(JSON│
│              │                          │ habit_nudges(JSON│
│              │                          └──────────────────┘
└──────────────┘
```

---

## Error Handling

All endpoints return structured error responses:

```json
{
    "detail": "Error description string"
}
```

| Code | Meaning |
|------|---------|
| 200 | Success |
| 404 | Assessment/Prediction not found |
| 422 | Validation error (invalid input data) |
| 500 | Internal server error (logged to backend) |

---

## How to Run

### With Docker (recommended):
```bash
docker-compose up
```
Backend: `http://localhost:8000`
Frontend: `http://localhost:5173` (run `npm run dev` in `frontend/`)

### Without Docker:
```bash
# Terminal 1: Start PostgreSQL locally
# Terminal 2: Backend
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# Terminal 3: Frontend
cd frontend
npm install
npm run dev
```
