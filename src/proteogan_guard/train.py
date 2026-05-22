import argparse
from pathlib import Path
import joblib, pandas as pd
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from .labels import MODEL_LABEL_COLUMNS
from .modeling import build_feature_matrix, build_model
from .utils import load_config
def safe_stratify(y):
    target=y.astype(str).agg('_'.join,axis=1); counts=target.value_counts(); return None if len(counts)<2 or counts.min()<2 else target
def train(config_path):
    cfg=load_config(config_path); df=pd.read_csv(cfg['paths']['feature_table']); X,feature_cols=build_feature_matrix(df); y=df[MODEL_LABEL_COLUMNS].astype(int)
    Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=float(cfg['model']['test_size']),random_state=int(cfg['project']['seed']),stratify=safe_stratify(y))
    best=pd.read_csv(cfg['paths']['tuning_results']).iloc[0]; max_depth=None if pd.isna(best['max_depth']) else int(best['max_depth'])
    model=build_model(int(cfg['project']['seed']),int(best['n_estimators']),max_depth,int(best['min_samples_leaf'])); model.fit(Xtr,ytr); pred=pd.DataFrame(model.predict(Xte),columns=MODEL_LABEL_COLUMNS,index=yte.index)
    per=[]
    for label in MODEL_LABEL_COLUMNS: per.append({'label':label,'support':int(yte[label].sum()),'accuracy':accuracy_score(yte[label],pred[label]),'precision':precision_score(yte[label],pred[label],zero_division=0),'recall':recall_score(yte[label],pred[label],zero_division=0),'f1':f1_score(yte[label],pred[label],zero_division=0)})
    perdf=pd.DataFrame(per); metrics=pd.DataFrame([{'n_rows':len(df),'n_train':len(Xtr),'n_test':len(Xte),'n_labels':len(MODEL_LABEL_COLUMNS),'micro_f1':f1_score(yte,pred,average='micro',zero_division=0),'macro_f1':f1_score(yte,pred,average='macro',zero_division=0),'sample_f1':f1_score(yte,pred,average='samples',zero_division=0),'mean_label_accuracy':perdf['accuracy'].mean(),'stratified_split_used':safe_stratify(y) is not None,'best_n_estimators':int(best['n_estimators']),'best_max_depth':max_depth,'best_min_samples_leaf':int(best['min_samples_leaf'])}])
    Path(cfg['paths']['model_path']).parent.mkdir(parents=True,exist_ok=True); joblib.dump({'model':model,'feature_columns':feature_cols,'label_columns':MODEL_LABEL_COLUMNS,'config':cfg},cfg['paths']['model_path']); metrics.to_csv(cfg['paths']['metrics_path'],index=False); perdf.to_csv(cfg['paths']['per_label_metrics_path'],index=False); print('[train] Saved model to',cfg['paths']['model_path']); print(metrics.round(3).to_string(index=False)); print(perdf.round(3).to_string(index=False))
def main():
    p=argparse.ArgumentParser(); p.add_argument('--config', default='configs/default.yaml'); args=p.parse_args(); train(args.config)
if __name__=='__main__': main()
