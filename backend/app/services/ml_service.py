import joblib
import pandas as pd
import numpy as np
import shap
from app.core.config import settings
from app.schemas.input import UserInput

class MLService:
    def __init__(self):
        self.model = None
        self.explainer = None
        self.feature_names = None
        self.label_encoder = None
        self.load_artifacts()

    def load_artifacts(self):
        print("Loading ML artifacts...")
        self.model = joblib.load(settings.MODEL_PATH)
        self.explainer = joblib.load(settings.SHAP_PATH)
        self.feature_names = joblib.load(settings.FEATURE_NAMES_PATH)
        self.label_encoder = joblib.load(settings.LABEL_ENCODER_PATH)
        print("Artifacts loaded.")

    def preprocess(self, input_data: UserInput):
        data = input_data.dict()
        df = pd.DataFrame([data])
        

        df['BMI'] = df['weight'] / (df['height'] ** 2)
        

        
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
        df = df.rename(columns=rename_map)
        

        return df

    def predict(self, input_data: UserInput):
        df = self.preprocess(input_data)
        

        prediction_idx = int(self.model.predict(df)[0])
        predicted_class = str(self.label_encoder.inverse_transform([prediction_idx])[0])
        

        probs = self.model.predict_proba(df)[0]
        class_names = self.label_encoder.classes_
        class_probabilities = {str(name): float(prob) for name, prob in zip(class_names, probs)}
        

        risk_classes = [c for c in class_names if 'Overweight' in c or 'Obesity' in c]
        risk_score = float(sum(class_probabilities[str(c)] for c in risk_classes))

        return predicted_class, risk_score, class_probabilities, df

    def explain(self, df):

        preprocessor = self.model.named_steps['preprocessor']
        X_transformed = preprocessor.transform(df)
        

        shap_values = self.explainer.shap_values(X_transformed)
        

        prediction_idx = int(self.model.predict(df)[0])
        

        if isinstance(shap_values, list):
            class_shap_values = shap_values[prediction_idx]
        else:

            if len(shap_values.shape) == 3:
                class_shap_values = shap_values[:, :, prediction_idx]
            else:
                class_shap_values = shap_values
            

        instance_shap = class_shap_values[0]
        

        feature_importance = list(zip(self.feature_names, [float(v) for v in instance_shap]))
        

        sorted_features = sorted(feature_importance, key=lambda x: abs(x[1]), reverse=True)
        

        top_features = [{"name": f[0], "value": round(f[1], 4)} for f in sorted_features[:7]]
        

        explanation = f"The model predicts this class primarily because of: {', '.join([f['name'] for f in top_features[:3]])}."
        
        return top_features, explanation

ml_service = MLService()

