import argparse
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.metrics import f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from .labels import MODEL_LABEL_COLUMNS
from .modeling import build_feature_matrix, build_model
from .utils import load_config
LEAK=['length','hydrophobic_fraction','charged_fraction','net_charge_proxy','low_complexity_fraction','cysteine_fraction','longest_homopolymer','glyco_motif_count','instability_proxy']
def safe_stratify(y):
    target=y.astype(str).agg('_'.join,axis=1); counts=target.value_counts(); return None if len(counts)<2 or counts.min()<2 else target
def best_model(cfg):
    b=pd.read_csv(cfg['paths']['tuning_results']).iloc[0]; md=None if pd.isna(b['max_depth']) else int(b['max_depth']); return build_model(int(cfg['project']['seed']),int(b['n_estimators']),md,int(b['min_samples_leaf']))
def eval_split(Xtr,Xte,ytr,yte,cfg,name):
    m=best_model(cfg); m.fit(Xtr,ytr); pred=pd.DataFrame(m.predict(Xte),columns=MODEL_LABEL_COLUMNS,index=yte.index); s={'audit':name,'n_train':len(Xtr),'n_test':len(Xte),'micro_f1':f1_score(yte,pred,average='micro',zero_division=0),'macro_f1':f1_score(yte,pred,average='macro',zero_division=0),'sample_f1':f1_score(yte,pred,average='samples',zero_division=0)}; rows=[]
    for label in MODEL_LABEL_COLUMNS: rows.append({'audit':name,'label':label,'support':int(yte[label].sum()),'precision':precision_score(yte[label],pred[label],zero_division=0),'recall':recall_score(yte[label],pred[label],zero_division=0),'f1':f1_score(yte[label],pred[label],zero_division=0)})
    return s, rows, pred
def ci(y,pred,seed,n_boot=300):
    rng=np.random.default_rng(seed); vals=[]; n=len(y)
    for _ in range(n_boot):
        idx=rng.integers(0,n,size=n); vals.append(f1_score(y.iloc[idx],pred.iloc[idx],average='macro',zero_division=0))
    lo,mid,hi=np.percentile(vals,[2.5,50,97.5]); return {'macro_f1_ci_low':lo,'macro_f1_ci_mid':mid,'macro_f1_ci_high':hi}
def audit(config_path):
    cfg=load_config(config_path); seed=int(cfg['project']['seed']); df=pd.read_csv(cfg['paths']['feature_table']); X,_=build_feature_matrix(df); y=df[MODEL_LABEL_COLUMNS].astype(int); summaries=[]; per=[]; errs=[]
    Xtr,Xte,ytr,yte,itr,ite=train_test_split(X,y,df.index,test_size=float(cfg['model']['test_size']),random_state=seed,stratify=safe_stratify(y)); s,rows,p=eval_split(Xtr,Xte,ytr,yte,cfg,'random_stratified_holdout'); s.update(ci(yte.reset_index(drop=True),p.reset_index(drop=True),seed)); summaries.append(s); per+=rows
    meta=df.loc[ite,[c for c in ['accession','protein_name','length'] if c in df.columns]].reset_index(drop=True); yt=yte.reset_index(drop=True); pr=p.reset_index(drop=True)
    for i in range(len(yt)):
        for label in MODEL_LABEL_COLUMNS:
            if int(yt.loc[i,label])!=int(pr.loc[i,label]):
                row=meta.loc[i].to_dict(); row.update({'label':label,'actual':int(yt.loc[i,label]),'predicted':int(pr.loc[i,label])}); errs.append(row)
    order=df.sort_values('accession').index.tolist(); cut=int(.75*len(order)); tr,te=order[:cut],order[cut:]; s,rows,_=eval_split(X.loc[tr],X.loc[te],y.loc[tr],y.loc[te],cfg,'accession_order_holdout'); summaries.append(s); per+=rows
    ab=[c for c in LEAK if c in X.columns]; Xa=X.drop(columns=ab,errors='ignore'); Xtr,Xte,ytr,yte=train_test_split(Xa,y,test_size=float(cfg['model']['test_size']),random_state=seed,stratify=safe_stratify(y)); s,rows,_=eval_split(Xtr,Xte,ytr,yte,cfg,'leakage_feature_ablation'); s['removed_features']=';'.join(ab); summaries.append(s); per+=rows
    pd.DataFrame(summaries).to_csv(cfg['paths']['overfit_audit_summary'],index=False); pd.DataFrame(per).to_csv(cfg['paths']['overfit_audit_per_label'],index=False); pd.DataFrame(errs).to_csv(cfg['paths']['error_audit'],index=False); print('[overfit-audit] Wrote',cfg['paths']['overfit_audit_summary']); print(pd.DataFrame(summaries).round(3).to_string(index=False))
def main():
    p=argparse.ArgumentParser(); p.add_argument('--config', default='configs/default.yaml'); args=p.parse_args(); audit(args.config)
if __name__=='__main__': main()
