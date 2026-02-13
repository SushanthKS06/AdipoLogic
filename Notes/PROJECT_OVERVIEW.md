# Obesity Risk Prediction & Personalization System — Project Overview

## Table of Contents
- [Architecture](#architecture)
- [Directory Structure](#directory-structure)
- [Backend](#backend)
- [Frontend](#frontend)
- [ML Training Pipeline](#ml-training-pipeline)
- [Data](#data)
- [Infrastructure & DevOps](#infrastructure--devops)

---

## Architecture

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│   Frontend   │────▶│   Backend    │────▶│  PostgreSQL  │
│  (React/Vite)│     │  (FastAPI)   │     │     (DB)     │
└──────────────┘     └──────┬───────┘     └──────────────┘
                           │
                    ┌──────┴───────┐
                    │   ML Model   │
                    │ (Scikit/XGB) │
                    └──────┬───────┘
                           │
                    ┌──────┴───────┐
                    │  Groq LLM    │
                    │(Llama3-70b)  │
                    └──────────────┘
```

**Hybrid Design**: Deterministic ML model + Rule Engine for risk classification, LLM (Groq) solely for natural-language personalization plans.

---

## Directory Structure

```
Obesity_Tracker/
├── .env                          # Environment variables (API keys, DB config)
├── README.md                     # Project readme
├── docker-compose.yml            # Docker orchestration (db + backend)
├── train_in_docker.bat           # Windows batch script to train model in Docker
│
├── data/
│   └── ObesityDataSet_raw_and_data_sinthetic.csv   # Training dataset (~2K rows)
│
├── models/
│   ├── best_model.joblib         # Trained sklearn Pipeline (best of RF/XGB)
│   ├── feature_names.joblib      # Feature names post-encoding
│   ├── label_encoder.joblib      # LabelEncoder for target classes
│   └── shap_explainer.joblib     # SHAP TreeExplainer for model interpretability
│
├── scripts/
│   └── train_model.py            # End-to-end ML training pipeline
│
├── backend/
│   ├── Dockerfile                # Python 3.11-slim based container
│   ├── requirements.txt          # Python dependencies
│   └── app/
│       ├── __init__.py
│       ├── main.py               # FastAPI app entry point
│       ├── api/                   # API layer
│       ├── core/                  # App configuration
│       ├── db/                    # Database setup
│       ├── models/                # SQLAlchemy ORM models
│       ├── schemas/               # Pydantic request/response schemas
│       └── services/              # Business logic services
│
├── frontend/
│   ├── index.html                # HTML entry point
│   ├── package.json              # Node dependencies
│   ├── vite.config.js            # Vite dev server config
│   ├── tailwind.config.js        # TailwindCSS theme config
│   ├── postcss.config.js         # PostCSS config
│   └── src/
│       ├── main.jsx              # React entry point
│       ├── App.jsx               # Root component with app routing
│       ├── index.css             # Global styles
│       ├── api/
│       │   └── client.js         # Axios HTTP client
│       └── components/
│           ├── InputForm.jsx         # Health data input form
│           ├── ResultsDashboard.jsx  # Prediction results with charts
│           ├── PersonalizedPlan.jsx  # Diet/workout/habit plan display
│           └── FeedbackForm.jsx      # User feedback modal
│
└── Notes/                        # This documentation folder
```

---

## Backend

### Entry Point — `backend/app/main.py`
| Item | Description |
|------|-------------|
| **FastAPI app** | Creates the FastAPI instance with title and OpenAPI URL |
| `root()` | `GET /` — Health check, returns `{"message": "Obesity Risk Prediction API is running"}` |
| **CORS** | Allows all origins (development config) |
| **Routers** | Mounts `predict`, `personalize`, and `feedback` routers under `/api/v1` |
| **DB Init** | Calls `Base.metadata.create_all(bind=engine)` to auto-create tables |

---

### Core — `backend/app/core/config.py`

#### Class: `Settings(BaseSettings)`
Central configuration using Pydantic BaseSettings.

| Field | Type | Description |
|-------|------|-------------|
| `PROJECT_NAME` | `str` | `"Obesity Risk Prediction System"` |
| `API_V1_STR` | `str` | `"/api/v1"` |
| `DATABASE_URL` | `str` | PostgreSQL connection string (from env) |
| `MODEL_PATH` | `str` | Path to `best_model.joblib` |
| `SHAP_PATH` | `str` | Path to `shap_explainer.joblib` |
| `FEATURE_NAMES_PATH` | `str` | Path to `feature_names.joblib` |
| `LABEL_ENCODER_PATH` | `str` | Path to `label_encoder.joblib` |
| `GROQ_API_KEY` | `str` | Groq API key for LLM (from env) |

**Inner class**: `Config` — `case_sensitive = True`

**Singleton**: `settings = Settings()` — Instantiated at module level.

---

### Database — `backend/app/db/`

#### `base.py`
- Exports `Base = declarative_base()` — the SQLAlchemy declarative base for all models.

#### `session.py`
- `engine` — SQLAlchemy engine created with `pool_pre_ping=True`.
- `SessionLocal` — Session factory with `autocommit=False`, `autoflush=False`.

---

### ORM Models — `backend/app/models/`

#### `all_models.py`
Registry that imports all models so they are registered with `Base.metadata` before `create_all`.
Exports: `User`, `Assessment`, `Prediction`, `PersonalizedPlan`, `Feedback`.

#### `user.py` — Class: `User(Base)`
| Column | Type | Notes |
|--------|------|-------|
| `id` | Integer | Primary key, indexed |
| `username` | String | Unique, indexed, nullable |
| `created_at` | DateTime | Server-default `now()` |

#### `assessment.py` — Class: `Assessment(Base)`
| Column | Type | Notes |
|--------|------|-------|
| `id` | Integer | Primary key |
| `user_id` | Integer | FK → `users.id`, nullable |
| `created_at` | DateTime | Server-default |
| `age` | Integer | User age |
| `gender` | String | Male/Female |
| `height` | Float | In meters |
| `weight` | Float | In kg |
| `bmi` | Float | Computed BMI |
| `family_history` | String | Overweight family history |
| `favc` | String | High caloric food consumption |
| `fcvc` | Float | Vegetable consumption frequency |
| `ncp` | Float | Number of main meals |
| `caec` | String | Food between meals |
| `smoke` | String | Smoking status |
| `ch2o` | Float | Daily water consumption |
| `scc` | String | Calorie monitoring |
| `faf` | Float | Physical activity frequency |
| `tue` | Float | Technology usage time |
| `calc` | String | Alcohol consumption |
| `mtrans` | String | Transportation mode |

**Relationships**: `predictions` (one-to-one → Prediction), `personalized_plan` (one-to-one → PersonalizedPlan)

#### `prediction.py` — Class: `Prediction(Base)`
| Column | Type | Notes |
|--------|------|-------|
| `id` | Integer | Primary key |
| `assessment_id` | Integer | FK → `assessments.id` |
| `predicted_class` | String | Obesity classification |
| `risk_score` | Float | Aggregated risk score |
| `class_probabilities` | JSON | Dict of class → probability |
| `top_features` | JSON | List of SHAP feature dicts |
| `explanation` | String | Human-readable explanation |

**Relationship**: `assessment` (back_populates `predictions`)

#### `plan.py` — Class: `PersonalizedPlan(Base)`
| Column | Type | Notes |
|--------|------|-------|
| `id` | Integer | Primary key |
| `assessment_id` | Integer | FK → `assessments.id` |
| `created_at` | DateTime | Server-default |
| `diet_plan` | JSON | LLM-generated diet plan |
| `workout_plan` | JSON | LLM-generated workout plan |
| `habit_nudges` | JSON | Behavioral change suggestions |

**Relationship**: `assessment` (back_populates `personalized_plan`)

#### `feedback.py` — Class: `Feedback(Base)`
| Column | Type | Notes |
|--------|------|-------|
| `id` | Integer | Primary key |
| `assessment_id` | Integer | FK → `assessments.id` |
| `followed_plan` | Boolean | Whether user followed the plan |
| `comments` | String | User comments, nullable |
| `created_at` | DateTime | Server-default |

**Relationship**: `assessment` (→ Assessment)

---

### Schemas — `backend/app/schemas/`

#### `input.py` — Pydantic request models

| Schema | Fields | Purpose |
|--------|--------|---------|
| `UserInput` | `age`, `gender`, `height`, `weight`, `family_history`, `favc`, `fcvc`, `ncp`, `caec`, `smoke`, `ch2o`, `scc`, `faf`, `tue`, `calc`, `mtrans` | Input for `/predict` endpoint |
| `PersonalizationInput` | `assessment_id`, `user_preferences`, `allergies`, `food_type`, `time_available`, `budget`, `region` | Input for `/personalize` endpoint |
| `FeedbackInput` | `assessment_id`, `followed_plan`, `comments` | Input for `/feedback` endpoint |

All fields have Pydantic validators (Field constraints with regex patterns, min/max values).

#### `response.py` — Pydantic response models

| Schema | Fields | Purpose |
|--------|--------|---------|
| `ShapFeature` | `name`, `value` | Single SHAP feature importance entry |
| `PredictionResponse` | `assessment_id`, `bmi`, `predicted_class`, `risk_score`, `class_probabilities`, `top_features`, `explanation`, `warnings` | Response from `/predict` |
| `DietPlan` | `breakfast`, `lunch`, `dinner`, `snacks` | Structured diet plan |
| `WorkoutPlan` | `frequency`, `exercises`, `duration` | Structured workout plan |
| `PersonalizationResponse` | `assessment_id`, `diet_plan`, `workout_plan`, `habit_nudges`, `safety_disclaimer` | Response from `/personalize` |

#### `all_schemas.py` — Additional/alternate Pydantic schemas
Contains `AssessmentBase`, `AssessmentCreate`, `AssessmentResponse`, `PredictionResponse`, `PlanResponse`, `FeedbackCreate`, `FeedbackResponse` — some are alternate definitions for different API needs.

---

### Services — `backend/app/services/`

#### `ml_service.py` — Class: `MLService`

| Method | Signature | Description |
|--------|-----------|-------------|
| `__init__` | `(self)` | Initializes model, explainer, feature_names, label_encoder to `None`, then calls `load_artifacts()` |
| `load_artifacts` | `(self)` | Loads all 4 joblib artifacts (model, SHAP explainer, feature names, label encoder) from disk |
| `preprocess` | `(self, input_data: UserInput) → DataFrame` | Converts input to DataFrame, computes BMI, renames columns to match training data format |
| `predict` | `(self, input_data: UserInput) → tuple` | Runs prediction pipeline: preprocess → predict class → get probabilities → compute risk score. Returns `(predicted_class, risk_score, class_probabilities, df)` |
| `explain` | `(self, df) → tuple` | Uses SHAP TreeExplainer on the preprocessed data. Extracts top 7 contributing features sorted by absolute SHAP value. Returns `(top_features, explanation)` |

**Singleton**: `ml_service = MLService()`

#### `llm_service.py` — Class: `LLMService`

| Method | Signature | Description |
|--------|-----------|-------------|
| `__init__` | `(self)` | Initializes Groq client if API key exists; sets `self.available` flag |
| `generate_plan` | `(self, input_data: PersonalizationInput, prediction_data: dict) → dict` | Sends structured prompt to Groq LLM (llama3-70b-8192) to generate personalized diet, workout, habits, and safety disclaimer. Falls back to `_get_fallback_plan()` if LLM unavailable |

**Module-level function**: `_get_fallback_plan(bmi, predicted_class, risk_score, food_type)` — Generates a comprehensive deterministic fallback plan based on BMI category when LLM is unavailable (120+ lines of rule-based plan generation).

**Singleton**: `llm_service = LLMService()`

#### `personalization.py` — Class: `PersonalizationService`

| Method | Signature | Description |
|--------|-----------|-------------|
| `__init__` | `(self)` | Creates Groq client with API key |
| `generate_plan` | `(self, assessment_data, prediction_data, constraints) → dict` | Calls Groq API with JSON response format. Returns dict with `diet_plan`, `workout_plan`, `habit_suggestions`, `safety_disclaimer` |
| `_construct_prompt` | `(self, assessment, prediction, constraints) → str` | Builds the LLM prompt with user profile, constraints, and output format specification |

**Singleton**: `personalization_service = PersonalizationService()`

#### `rule_engine.py` — Class: `RuleEngine`

| Method | Signature | Description |
|--------|-----------|-------------|
| `apply_rules` | `(bmi, age, faf, workout_plan) → tuple` | Static method. Applies safety rules: (1) BMI ≥ 35 → removes high-impact exercises, (2) FAF < 1 → reduces workout duration, (3) Age > 45 → adjusts intensity. Returns `(modified_workout_plan, warnings_list)` |

**Singleton**: `rule_engine = RuleEngine()`

---

### API Endpoints — `backend/app/api/endpoints/`

#### `predict.py`
| Function | Route | Description |
|----------|-------|-------------|
| `get_db()` | — | Dependency that yields a database session |
| `predict()` | `POST /api/v1/predict` | Accepts `UserInput`, runs ML prediction + SHAP explanation, saves Assessment and Prediction to DB, returns `PredictionResponse` |

#### `personalize.py`
| Function | Route | Description |
|----------|-------|-------------|
| `get_db()` | — | Dependency that yields a database session |
| `personalize()` | `POST /api/v1/personalize` | Accepts `PersonalizationInput`, retrieves Assessment + Prediction from DB, calls LLM for plan generation, applies Rule Engine safety filters, saves PersonalizedPlan to DB, returns `PersonalizationResponse` |

#### `feedback.py`
| Function | Route | Description |
|----------|-------|-------------|
| `get_db()` | — | Dependency that yields a database session |
| `submit_feedback()` | `POST /api/v1/feedback` | Accepts `FeedbackInput`, verifies assessment exists, saves Feedback to DB, returns success status |

#### `api.py`
Aggregates all endpoint routers into a single `api_router` with tag-based grouping.

---

## Frontend

**Tech Stack**: React 18 + Vite + TailwindCSS + Chart.js + Axios + Lucide Icons

### `src/main.jsx`
React DOM entry point — renders `<App />` into the root element.

### `src/index.css`
Imports TailwindCSS base, components, and utilities.

### `src/App.jsx` — Component: `App`
Root component managing the multi-phase flow:
- **State**: `predictionData`, `planData`
- **Phase 1** (no data): Shows intro hero text + `<InputForm />`
- **Phase 2** (prediction done): Shows `<ResultsDashboard />` with "Start Over" button
- **Phase 3** (plan generated): Shows `<PersonalizedPlan />` with "Back to Results" and "Print Plan" buttons
- **Always** (when prediction exists): Shows floating `<FeedbackForm />` button

### `src/api/client.js`
| Export | Description |
|--------|-------------|
| `client` | Axios instance with `baseURL` from `VITE_API_URL` or `http://localhost:8000/api/v1` |
| `predictRisk(data)` | POST to `/predict`, returns response data |
| `generatePlan(data)` | POST to `/personalize`, returns response data |

### `src/components/InputForm.jsx` — Component: `InputForm`
| Feature | Description |
|---------|-------------|
| **Props** | `onResult` — callback receiving prediction data |
| **State** | `formData` (16 health fields), `loading`, `error` |
| `handleChange(e)` | Updates formData state from input events |
| `handleSubmit(e)` | Validates, calls `predictRisk()`, passes result to `onResult` |
| **UI** | Multi-field form with dropdowns, sliders, radio buttons for all health inputs |

### `src/components/ResultsDashboard.jsx` — Component: `ResultsDashboard`
| Feature | Description |
|---------|-------------|
| **Props** | `data` (prediction response), `onPlanGenerated` callback |
| **Sub-components** | `BMIGauge({ bmi })`, `RiskMeter({ score })` |
| `generate()` | Calls `generatePlan()` API, passes result to `onPlanGenerated` |
| **Charts** | Doughnut chart (class probabilities), Bar chart (SHAP feature importance), Radar chart (lifestyle factors) |
| **UI** | BMI gauge, risk score radial, classification badge, explanation text, charts dashboard |

### `src/components/PersonalizedPlan.jsx` — Component: `PersonalizedPlan`
| Feature | Description |
|---------|-------------|
| **Props** | `plan` — personalization response data |
| **Sections** | Nutrition Plan (meal cards), Workout Routine (exercises list, warm-up, cool-down), Daily Nudges (habits), Safety First (disclaimer) |
| **Meal labels map** | Maps meal keys to emoji labels and colors |

### `src/components/FeedbackForm.jsx` — Component: `FeedbackForm`
| Feature | Description |
|---------|-------------|
| **Props** | `assessmentId` |
| **State** | `isOpen`, `followedPlan`, `comments`, `submitted`, `loading` |
| `handleSubmit(e)` | Posts feedback to `/feedback` endpoint |
| **UI** | Floating action button → modal with yes/no toggle, text area, submit button |

---

## ML Training Pipeline

See **[ML_MODEL.md](ML_MODEL.md)** for full details.

**File**: `scripts/train_model.py`

| Function | Description |
|----------|-------------|
| `load_data(path)` | Reads CSV dataset |
| `preprocess_and_feature_engineering(df)` | Adds BMI feature, separates X/y, defines numerical/categorical feature lists |
| `build_pipeline(num_feats, cat_feats, model_type)` | Creates sklearn Pipeline with ColumnTransformer (StandardScaler + OneHotEncoder) + classifier (RF or XGB) |
| `train_and_evaluate(X_train, X_test, y_train, y_test, ...)` | Trains RF and XGB, compares Macro F1 scores, selects best model |
| `train_shap_explainer(pipeline, X_train, ...)` | Creates SHAP TreeExplainer, saves all artifacts to `models/` directory |

---

## Data

### `data/ObesityDataSet_raw_and_data_sinthetic.csv`
- ~2,111 rows of obesity-related health data
- Contains 17 features + 1 target (`NObeyesdad`)
- Mix of real and synthetically generated data
- Target classes: `Insufficient_Weight`, `Normal_Weight`, `Overweight_Level_I`, `Overweight_Level_II`, `Obesity_Type_I`, `Obesity_Type_II`, `Obesity_Type_III`

---

## Infrastructure & DevOps

### `.env`
| Variable | Value |
|----------|-------|
| `GROQ_API_KEY` | Groq API key for LLM access |
| `POSTGRES_USER` | `user` |
| `POSTGRES_PASSWORD` | `password` |
| `POSTGRES_DB` | `obesity_db` |
| `DATABASE_URL` | `postgresql://user:password@db/obesity_db` |

### `docker-compose.yml`
| Service | Image | Port | Description |
|---------|-------|------|-------------|
| `db` | `postgres:15-alpine` | 5432 | PostgreSQL database with persistent volume |
| `backend` | Built from `./backend` | 8000 | FastAPI app with mounted models directory |

Both services share a `backend-network` bridge network.

### `backend/Dockerfile`
- Base: `python:3.11-slim`
- Installs `libgomp1` (required by XGBoost)
- Installs Python dependencies from `requirements.txt`
- Runs: `uvicorn app.main:app --host 0.0.0.0 --port 8000`

### `backend/requirements.txt`
Key dependencies: `pandas`, `numpy`, `scikit-learn`, `xgboost`, `shap`, `fastapi`, `uvicorn`, `sqlalchemy`, `psycopg2-binary`, `pydantic`, `groq`, `joblib`, `pydantic-settings`

### `frontend/package.json`
Key dependencies: `react 18`, `react-dom`, `axios`, `chart.js`, `react-chartjs-2`, `lucide-react`, `react-router-dom`, `tailwind-merge`, `clsx`

### `train_in_docker.bat`
Windows batch script that builds the backend Docker image and runs `train_model.py` inside the container with proper volume mounts.
