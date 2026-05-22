import argparse
from pathlib import Path
import pandas as pd
from .labels import LABEL_COLUMNS, MODEL_LABEL_COLUMNS
from .utils import load_config
def diagnose(config_path):
    cfg=load_config(config_path); df=pd.read_csv(cfg['paths']['feature_table']); n=len(df); rows=[]
    for label in LABEL_COLUMNS:
        pos=int(df[label].sum()); neg=n-pos; prev=pos/n if n else 0; ratio=neg/pos if pos else float('inf'); role='model_label' if label in MODEL_LABEL_COLUMNS else 'rule_only_safety_check'
        status='absent' if pos==0 else 'very_rare' if pos<10 else 'rare' if pos<30 else 'imbalanced' if (pos>.9*n or pos<.1*n) else 'represented'
        rows.append({'label':label,'role':role,'positives':pos,'negatives':neg,'prevalence':prev,'neg_to_pos_ratio':ratio,'status':status})
    out=pd.DataFrame(rows); Path(cfg['paths']['label_imbalance']).parent.mkdir(parents=True,exist_ok=True); out.to_csv(cfg['paths']['label_imbalance'],index=False); print('[diagnostics] Label imbalance'); print(out.round(4).to_string(index=False))
def main():
    p=argparse.ArgumentParser(); p.add_argument('--config', default='configs/default.yaml'); args=p.parse_args(); diagnose(args.config)
if __name__=='__main__': main()
