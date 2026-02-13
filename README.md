# Obesity Risk Prediction & Personalization System

A production-grade system for predicting obesity risk using Machine Learning (RF/XGBoost + SHAP) and generating personalized health plans using LLMs (Groq).

## 📂 Project Structure

- **`backend/`**: FastAPI application (ML inference, Rule Engine, LLM Integration).
- **`frontend/`**: React + TailwindCSS application.
- **`models/`**: Saved ML models and artifacts.
- **`data/`**: Dataset folder.
- **`scripts/`**: ML training pipeline.
- **`docker-compose.yml`**: Orchestration for Backend and Database.

## 🚀 Setup & Installation

### Prerequisites
- Docker & Docker Compose
- Node.js (v18+)
- Python (v3.9+)
- Groq API Key

### 1. Training the Model
If `models/` is empty, run the training pipeline:
```bash
cd backend
pip install -r requirements.txt
cd ..
python scripts/train_model.py
```
This generates `best_model.joblib`, `shap_explainer.joblib`, etc., in `models/`.

### 2. Running the Backend (Docker)
Create a `.env` file in root or set `GROQ_API_KEY` in environment.
```bash
# In root directory
export GROQ_API_KEY=your_key_here  # Linux/Mac
set GROQ_API_KEY=your_key_here     # Windows CMD
$env:GROQ_API_KEY="your_key_here"  # PowerShell

docker-compose up --build
```
Backend will be available at `http://localhost:8000`.
Swagger Documentation: `http://localhost:8000/docs`.

### 3. Running the Frontend
```bash
cd frontend
npm install
npm run dev
```
Access the web app at `http://localhost:5173`.

## 🛡️ Architecture Highlights
- **Hybrid System**: Deterministic Rules (Safety) + ML (Risk) + LLM (Personalization).
- **Explainability**: SHAP values explain *why* a risk class was predicted.
- **Safety**: Rule engine overrides LLM suggestions (e.g., blocking high-impact workouts for high BMI).
- **Stack**: FastAPI, PostgreSQL, React, Tailwind, Scikit-Learn/XGBoost, Groq.

## ⚠️ Disclaimer
This system is for educational/academic purposes only. It is **not** a medical device.
