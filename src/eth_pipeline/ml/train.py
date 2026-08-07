import json, subprocess
from datetime import datetime,timezone
from pathlib import Path
import joblib
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from .evaluate import evaluate
def chronological_split(df):
    a=int(len(df)*.7); b=int(len(df)*.85); return df.iloc[:a],df.iloc[a:b],df.iloc[b:]
def train_model(df,features,model_type="logistic_regression"):
    train,val,test=chronological_split(df.dropna(subset=["target"])); estimator=HistGradientBoostingClassifier(random_state=42) if model_type=="hist_gradient_boosting" else LogisticRegression(max_iter=1000,class_weight="balanced",random_state=42)
    model=Pipeline([("impute",SimpleImputer(strategy="median")),("scale",StandardScaler()),("model",estimator)])
    model.fit(train[features],train.target); pred=model.predict(test[features]); prob=model.predict_proba(test[features]); metrics=evaluate(test.target,pred,prob,list(model.classes_)); metrics["majority_baseline_accuracy"]=float((test.target==train.target.mode()[0]).mean()); return model,metrics,(train,val,test)
def save_artifact(model,features,metrics,settings,training_start,training_end):
    now=datetime.now(timezone.utc); version=now.strftime("%Y%m%dT%H%M%SZ"); settings.model_dir.mkdir(parents=True,exist_ok=True); path=settings.model_dir/f"eth-direction-{version}.joblib"; joblib.dump(model,path)
    try: commit=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()
    except (OSError,subprocess.CalledProcessError): commit=None
    meta={"model_version":version,"algorithm":settings.model_type,"features":features,"feature_version":1,"training_start":str(training_start),"training_end":str(training_end),"neutral_threshold":settings.neutral_threshold_pct,"horizon":settings.prediction_horizon_minutes,"metrics":metrics,"git_commit":commit,"created_at":now.isoformat()}; path.with_suffix(".json").write_text(json.dumps(meta,indent=2,default=str)); return path,meta

