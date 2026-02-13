import pandas as pd
import numpy as np
import shap
import joblib
import os
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, OneHotEncoder, LabelEncoder
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from sklearn.metrics import classification_report, f1_score
from sklearn.pipeline import Pipeline


DATA_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'ObesityDataSet_raw_and_data_sinthetic.csv')
MODELS_DIR = os.path.join(os.path.dirname(__file__), '..', 'models')
OS_TYPE = 'windows'


os.makedirs(MODELS_DIR, exist_ok=True)

def load_data(path):
    print(f"Loading data from {path}...")
    df = pd.read_csv(path)
    return df

def preprocess_and_feature_engineering(df):
    print("Preprocessing and Feature Engineering...")
    
    df['BMI'] = df['Weight'] / (df['Height'] ** 2)

    

    numerical_features = ['Age', 'Height', 'Weight', 'BMI', 'FCVC', 'NCP', 'CH2O', 'FAF', 'TUE']
    categorical_features = ['Gender', 'family_history_with_overweight', 'FAVC', 'CAEC', 'SMOKE', 'SCC', 'CALC', 'MTRANS']
    
    X = df.drop('NObeyesdad', axis=1)
    y = df['NObeyesdad']
    
    return X, y, numerical_features, categorical_features

def build_pipeline(numerical_features, categorical_features, model_type='rf'):
    numeric_transformer = StandardScaler()


    categorical_transformer = OneHotEncoder(handle_unknown='ignore', sparse_output=False)


    preprocessor = ColumnTransformer(

        transformers=[
            ('num', numeric_transformer, numerical_features),
            ('cat', categorical_transformer, categorical_features)
        ])
    
    if model_type == 'rf':
        clf = RandomForestClassifier(n_estimators=100, random_state=42)
    elif model_type == 'xgb':
        clf = XGBClassifier(use_label_encoder=False, eval_metric='mlogloss', random_state=42)
    else:
        raise ValueError("Invalid model type")

    pipeline = Pipeline(steps=[('preprocessor', preprocessor),

                               ('classifier', clf)])
    
    return pipeline

def train_and_evaluate(X_train, X_test, y_train, y_test, numerical_features, categorical_features):
    results = {}
    
    le = LabelEncoder()

    y_train_encoded = le.fit_transform(y_train)
    y_test_encoded = le.transform(y_test)
    
    joblib.dump(le, os.path.join(MODELS_DIR, 'label_encoder.joblib'))

    
    print("\nTraining Random Forest...")

    rf_pipeline = build_pipeline(numerical_features, categorical_features, 'rf')
    rf_pipeline.fit(X_train, y_train_encoded)
    y_pred_rf = rf_pipeline.predict(X_test)
    f1_rf = f1_score(y_test_encoded, y_pred_rf, average='macro')
    print(f"Random Forest Macro F1: {f1_rf:.4f}")
    results['rf'] = {'model': rf_pipeline, 'f1': f1_rf}
    
    print("\nTraining XGBoost...")

    xgb_pipeline = build_pipeline(numerical_features, categorical_features, 'xgb')
    xgb_pipeline.fit(X_train, y_train_encoded)
    y_pred_xgb = xgb_pipeline.predict(X_test)
    f1_xgb = f1_score(y_test_encoded, y_pred_xgb, average='macro')
    print(f"XGBoost Macro F1: {f1_xgb:.4f}")
    results['xgb'] = {'model': xgb_pipeline, 'f1': f1_xgb}
    
    best_model_name = max(results, key=lambda k: results[k]['f1'])

    best_pipeline = results[best_model_name]['model']
    print(f"\nBest Model: {best_model_name.upper()} with F1: {results[best_model_name]['f1']:.4f}")
    
    return best_pipeline, X_train, y_train_encoded

def train_shap_explainer(pipeline, X_train, numerical_features, categorical_features):
    preprocessor = pipeline.named_steps['preprocessor']

    X_train_transformed = preprocessor.transform(X_train)
    
    ohe = preprocessor.named_transformers_['cat']

    ohe_feature_names = ohe.get_feature_names_out(categorical_features)
    feature_names = numerical_features + list(ohe_feature_names)
    
    model = pipeline.named_steps['classifier']
    
    explainer = shap.TreeExplainer(model)

    
    print("Saving artifacts...")

    joblib.dump(pipeline, os.path.join(MODELS_DIR, 'best_model.joblib'))
    joblib.dump(explainer, os.path.join(MODELS_DIR, 'shap_explainer.joblib'))
    joblib.dump(feature_names, os.path.join(MODELS_DIR, 'feature_names.joblib')) # Save feature names for lookup
    
    print("Artifacts saved successfully.")

if __name__ == "__main__":
    try:
        df = load_data(DATA_PATH)

        
        X, y, num_feats, cat_feats = preprocess_and_feature_engineering(df)

        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

        
        best_pipeline, X_train_final, y_train_final = train_and_evaluate(X_train, X_test, y_train, y_test, num_feats, cat_feats)

        
        train_shap_explainer(best_pipeline, X_train, num_feats, cat_feats)

        
        print("\nPipeline completed successfully!")
        
    except Exception as e:
        print(f"An error occurred: {e}")
        import traceback
        traceback.print_exc()
