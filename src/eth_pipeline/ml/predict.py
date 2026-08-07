import json, joblib
def load_artifact(path): return joblib.load(path),json.loads(path.with_suffix(".json").read_text())
def predict_probabilities(model,row):
    values=model.predict_proba(row)[0]; return {str(c):float(values[i]) for i,c in enumerate(model.classes_)}

