import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.multioutput import MultiOutputClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from .labels import LABEL_COLUMNS
ID_COLUMNS=['accession','protein_name','sequence']
def build_feature_matrix(df:pd.DataFrame):
    X=df.drop(columns=[c for c in LABEL_COLUMNS+ID_COLUMNS if c in df.columns], errors='ignore').apply(pd.to_numeric, errors='coerce').dropna(axis=1, how='all')
    return X, list(X.columns)
def build_model(seed:int,n_estimators:int,max_depth,min_samples_leaf:int):
    rf=RandomForestClassifier(n_estimators=int(n_estimators),max_depth=max_depth,min_samples_leaf=int(min_samples_leaf),random_state=seed,class_weight='balanced_subsample',n_jobs=-1)
    return Pipeline([('imputer',SimpleImputer(strategy='median')),('scaler',StandardScaler()),('clf',MultiOutputClassifier(rf,n_jobs=-1))])
