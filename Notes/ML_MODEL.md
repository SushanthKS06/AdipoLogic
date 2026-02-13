# ML Model — Complete Technical Documentation

## Table of Contents
- [Overview](#overview)
- [Dataset](#dataset)
- [Feature Engineering](#feature-engineering)
- [Model Architecture](#model-architecture)
- [Training Pipeline](#training-pipeline)
- [Model Selection](#model-selection)
- [Explainability (SHAP)](#explainability-shap)
- [Saved Artifacts](#saved-artifacts)
- [Inference Pipeline](#inference-pipeline)
- [Risk Score Computation](#risk-score-computation)
- [Rule Engine Post-Processing](#rule-engine-post-processing)

---

## Overview

The system uses a **supervised multi-class classification** model to predict obesity risk levels based on 16 health and lifestyle features. The model is trained using a scikit-learn `Pipeline` that bundles preprocessing (scaling + encoding) with the classifier. A **SHAP TreeExplainer** provides per-prediction feature importance for interpretability.

**Key Design Decision**: The ML model handles ONLY classification. Natural-language explanations and personalized plans are generated separately by the LLM (Groq/Llama3).

---

## Dataset

**File**: `data/ObesityDataSet_raw_and_data_sinthetic.csv`

- **Source**: UCI Machine Learning Repository — "Estimation of Obesity Levels"
- **Rows**: ~2,111 (mix of real survey data and SMOTE-generated synthetic samples)
- **Target Column**: `NObeyesdad` (Nivel de Obesidad / Obesity Level)

### Target Classes (7 classes)

| Class | Description |
|-------|-------------|
| `Insufficient_Weight` | BMI < 18.5 |
| `Normal_Weight` | BMI 18.5–24.9 |
| `Overweight_Level_I` | BMI 25.0–27.4 |
| `Overweight_Level_II` | BMI 27.5–29.9 |
| `Obesity_Type_I` | BMI 30.0–34.9 |
| `Obesity_Type_II` | BMI 35.0–39.9 |
| `Obesity_Type_III` | BMI ≥ 40 |

### Feature Columns

| Feature | Type | Description | Range/Values |
|---------|------|-------------|--------------|
| `Gender` | Categorical | Biological sex | Male, Female |
| `Age` | Numerical | Age in years | > 0, < 120 |
| `Height` | Numerical | Height in meters | 0.5–3.0 |
| `Weight` | Numerical | Weight in kilograms | 10–500 |
| `family_history_with_overweight` | Categorical | Family history of overweight | yes, no |
| `FAVC` | Categorical | Frequent high-calorie food consumption | yes, no |
| `FCVC` | Numerical | Frequency of vegetable consumption | 1–3 |
| `NCP` | Numerical | Number of main meals | 1–4 |
| `CAEC` | Categorical | Food between meals | no, Sometimes, Frequently, Always |
| `SMOKE` | Categorical | Smoking status | yes, no |
| `CH2O` | Numerical | Daily water consumption (liters) | 1–3 |
| `SCC` | Categorical | Calories consumption monitoring | yes, no |
| `FAF` | Numerical | Physical activity frequency (days/week) | 0–3 |
| `TUE` | Numerical | Time using technology devices (hours) | 0–2 |
| `CALC` | Categorical | Alcohol consumption | no, Sometimes, Frequently, Always |
| `MTRANS` | Categorical | Transportation used | Automobile, Motorbike, Bike, Public_Transportation, Walking |

---

## Feature Engineering

### Engineered Feature: BMI
```python
df['BMI'] = df['Weight'] / (df['Height'] ** 2)
```
BMI is calculated as a new numerical feature and added to the feature set. This is the ONLY feature engineering step.

### Feature Split
```python
numerical_features = ['Age', 'Height', 'Weight', 'BMI', 'FCVC', 'NCP', 'CH2O', 'FAF', 'TUE']
categorical_features = ['Gender', 'family_history_with_overweight', 'FAVC', 'CAEC', 'SMOKE', 'SCC', 'CALC', 'MTRANS']
```

- **9 numerical features** → StandardScaler
- **8 categorical features** → OneHotEncoder

---

## Model Architecture

The model is a **scikit-learn Pipeline** with two stages:

```
Pipeline
├── Step 1: preprocessor (ColumnTransformer)
│   ├── num: StandardScaler → [Age, Height, Weight, BMI, FCVC, NCP, CH2O, FAF, TUE]
│   └── cat: OneHotEncoder(handle_unknown='ignore', sparse_output=False)
│             → [Gender, family_history, FAVC, CAEC, SMOKE, SCC, CALC, MTRANS]
│
└── Step 2: classifier
    ├── Option A: RandomForestClassifier(n_estimators=100, random_state=42)
    └── Option B: XGBClassifier(eval_metric='mlogloss', random_state=42)
```

### Why a Pipeline?
- **No data leakage**: Scaler is fit only on training data
- **Reproducibility**: Entire preprocessing + prediction in one serializable object
- **Feature name tracking**: ColumnTransformer preserves feature names post-transformation

---

## Training Pipeline

**File**: `scripts/train_model.py`

### Step-by-step execution:

```
1. load_data(path)
   └── Reads CSV into DataFrame

2. preprocess_and_feature_engineering(df)
   ├── Computes BMI
   ├── Defines numerical and categorical feature lists
   └── Splits X (features) and y (target: NObeyesdad)

3. train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
   └── 80/20 split with stratification to preserve class balance

4. train_and_evaluate(X_train, X_test, y_train, y_test, ...)
   ├── LabelEncoder.fit_transform(y_train) → encodes target to integers
   ├── Trains Random Forest Pipeline
   │   └── Evaluates Macro F1-score
   ├── Trains XGBoost Pipeline
   │   └── Evaluates Macro F1-score
   ├── Compares models → selects best by Macro F1
   └── Saves label_encoder.joblib

5. train_shap_explainer(best_pipeline, X_train, ...)
   ├── Transforms X_train through preprocessor
   ├── Extracts OneHotEncoder feature names
   ├── Combines: numerical_features + OHE_feature_names → full feature list
   ├── Creates SHAP TreeExplainer(classifier)
   └── Saves: best_model.joblib, shap_explainer.joblib, feature_names.joblib
```

### Target Encoding
```python
le = LabelEncoder()
y_train_encoded = le.fit_transform(y_train)  # Strings → integers
y_test_encoded = le.transform(y_test)
```
The LabelEncoder maps class names to integer indices (e.g., `Normal_Weight` → 3). It is saved and used at inference time to convert predictions back to human-readable class names.

---

## Model Selection

| Model | Algorithm | Key Hyperparameters |
|-------|-----------|---------------------|
| Random Forest | Ensemble of decision trees | `n_estimators=100`, `random_state=42` |
| XGBoost | Gradient-boosted trees | `eval_metric='mlogloss'`, `random_state=42` |

**Selection Criteria**: Macro F1-score (weighted equally across all 7 classes)

```python
best_model_name = max(results, key=lambda k: results[k]['f1'])
```

The best-performing model is saved to `models/best_model.joblib`.

---

## Explainability (SHAP)

### What is SHAP?
SHAP (SHapley Additive exPlanations) assigns each feature a value indicating its contribution to pushing the prediction result from the base (average) prediction to the actual prediction.

### How it works in this system:

1. **TreeExplainer** is used (optimized for tree-based models like RF and XGB)
2. At inference time, the preprocessed data is transformed through the pipeline's `preprocessor`
3. SHAP values are computed for the **predicted class** specifically
4. Features are ranked by **absolute SHAP value** (descending)
5. **Top 7 features** are returned to the frontend for visualization

### SHAP Value Handling:
```python
# For multi-class: shap_values can be a list (one array per class) or 3D array
if isinstance(shap_values, list):
    class_shap_values = shap_values[prediction_idx]
else:
    if len(shap_values.shape) == 3:
        class_shap_values = shap_values[:, :, prediction_idx]
    else:
        class_shap_values = shap_values
```

### Output Format:
```json
[
    {"name": "BMI", "value": 0.2345},
    {"name": "Weight", "value": 0.1892},
    {"name": "FAVC_yes", "value": 0.0823},
    ...
]
```

### Explanation String:
```python
explanation = f"The model predicts this class primarily because of: {top_3_features}."
```

---

## Saved Artifacts

All artifacts are saved in the `models/` directory using `joblib`:

| File | Content | Size |
|------|---------|------|
| `best_model.joblib` | Complete sklearn Pipeline (preprocessor + classifier) | ~624 KB |
| `shap_explainer.joblib` | SHAP TreeExplainer instance | ~3.2 MB |
| `feature_names.joblib` | List of feature names after OneHotEncoding | ~463 B |
| `label_encoder.joblib` | LabelEncoder mapping classes ↔ integers | ~608 B |

---

## Inference Pipeline

**File**: `backend/app/services/ml_service.py` — Class `MLService`

### Flow:

```
UserInput (API request)
    │
    ▼
MLService.preprocess(input_data)
    ├── Convert to DataFrame
    ├── Compute BMI = weight / height²
    ├── Rename columns to match training format:
    │     age → Age, gender → Gender, family_history → family_history_with_overweight, etc.
    └── Return DataFrame
    │
    ▼
MLService.predict(input_data)
    ├── Get prediction index: model.predict(df)[0]
    ├── Decode: label_encoder.inverse_transform([idx]) → class name
    ├── Get probabilities: model.predict_proba(df)[0]
    ├── Build class_probabilities dict: {class_name: probability}
    ├── Compute risk_score: sum of probabilities for Overweight_* and Obesity_* classes
    └── Return (predicted_class, risk_score, class_probabilities, df)
    │
    ▼
MLService.explain(df)
    ├── Transform data: preprocessor.transform(df)
    ├── Compute SHAP values: explainer.shap_values(X_transformed)
    ├── Extract values for predicted class
    ├── Sort features by |SHAP value| descending
    ├── Return top 7 features + explanation string
    └── Return (top_features, explanation)
```

### Column Rename Mapping (Input → Training):
```python
rename_map = {
    'age': 'Age',
    'gender': 'Gender',
    'height': 'Height',
    'weight': 'Weight',
    'family_history': 'family_history_with_overweight',
    'favc': 'FAVC',
    'fcvc': 'FCVC',
    'ncp': 'NCP',
    'caec': 'CAEC',
    'smoke': 'SMOKE',
    'ch2o': 'CH2O',
    'scc': 'SCC',
    'faf': 'FAF',
    'tue': 'TUE',
    'calc': 'CALC',
    'mtrans': 'MTRANS'
}
```

---

## Risk Score Computation

The risk score is NOT a separate model output. It is computed deterministically from the class probabilities:

```python
risk_classes = [c for c in class_names if 'Overweight' in c or 'Obesity' in c]
risk_score = sum(class_probabilities[c] for c in risk_classes)
```

This means **risk_score** = P(Overweight_Level_I) + P(Overweight_Level_II) + P(Obesity_Type_I) + P(Obesity_Type_II) + P(Obesity_Type_III).

**Range**: 0.0 (no risk) to 1.0 (certain risk)

---

## Rule Engine Post-Processing

**File**: `backend/app/services/rule_engine.py`

After the LLM generates a workout plan, the Rule Engine applies deterministic safety constraints:

| Rule | Condition | Action |
|------|-----------|--------|
| **High BMI Safety** | `BMI ≥ 35` | Removes exercises containing keywords: `jump`, `sprint`, `burpee`, `hiit`, `running`, `rope`. Adds `Walking (Low Impact)` and `Swimming (Low Impact)` as replacements. |
| **Beginner Focus** | `FAF < 1` (low physical activity) | Sets workout duration to `15-20 minutes` |
| **Age Adjustment** | `Age > 45` | Adds intensity adjustment warning |

All rule violations generate warning strings that are appended to the personalized plan's `habit_nudges` as safety notes.
