import argparse, itertools
from pathlib import Path
import pandas as pd
from sklearn.metrics import f1_score
from sklearn.model_selection import KFold
from .labels import MODEL_LABEL_COLUMNS
from .modeling import build_feature_matrix, build_model
from .utils import load_config, set_seed
def tune(config_path):
    cfg=load_config(config_path); seed=int(cfg['project']['seed']); set_seed(seed); df=pd.read_csv(cfg['paths']['feature_table']); X,_=build_feature_matrix(df); y=df[MODEL_LABEL_COLUMNS].astype(int)
    folds=min(int(cfg['model']['cv_folds']), max(2,len(df))); cv=KFold(n_splits=folds, shuffle=True, random_state=seed); rows=[]
    for n_est,max_depth,min_leaf in itertools.product(cfg['model']['n_estimators_grid'],cfg['model']['max_depth_grid'],cfg['model']['min_samples_leaf_grid']):
        vals=[]
        for tr,te in cv.split(X):
            m=build_model(seed,n_est,max_depth,min_leaf); m.fit(X.iloc[tr],y.iloc[tr]); pred=m.predict(X.iloc[te])
            vals.append({'micro_f1':f1_score(y.iloc[te],pred,average='micro',zero_division=0),'macro_f1':f1_score(y.iloc[te],pred,average='macro',zero_division=0),'sample_f1':f1_score(y.iloc[te],pred,average='samples',zero_division=0),'mean_label_accuracy':(pred==y.iloc[te].values).mean()})
        mean=pd.DataFrame(vals).mean().to_dict(); rows.append({'n_estimators':n_est,'max_depth':max_depth,'min_samples_leaf':min_leaf,**mean,'n_folds':folds})
    out=pd.DataFrame(rows).sort_values(['macro_f1','sample_f1','micro_f1'], ascending=False); Path(cfg['paths']['tuning_results']).parent.mkdir(parents=True,exist_ok=True); out.to_csv(cfg['paths']['tuning_results'],index=False); print('[tune] Best setting:'); print(out.head(1).round(3).to_string(index=False))
def main():
    p=argparse.ArgumentParser(); p.add_argument('--config', default='configs/default.yaml'); args=p.parse_args(); tune(args.config)
if __name__=='__main__': main()
