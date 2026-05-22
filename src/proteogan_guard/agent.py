import argparse
from pathlib import Path
import joblib, pandas as pd
from .features import seq_features
from .labels import derive_labels
from .utils import load_config, read_fasta
def score(config_path,input_path,output):
    cfg=load_config(config_path); records=read_fasta(input_path); obj=joblib.load(cfg['paths']['model_path']); lines=['# ProteoGAN-Guard Agent Report','','## Clinical-use boundary','','This report is for research triage and expert review only. It is not clinical advice, therapeutic design certification, or a wet-lab synthesis recommendation.','']
    for name,seq in records:
        row={'accession':name,'protein_name':name,'sequence':seq}; row.update(seq_features(seq)); row.update(derive_labels(row,cfg)); df=pd.DataFrame([row]); pred=pd.Series(obj['model'].predict(df[obj['feature_columns']].apply(pd.to_numeric,errors='coerce'))[0],index=obj['label_columns']); active=[c.replace('label_','') for c,v in pred.items() if int(v)==1]; rule=[c.replace('label_','') for c in ['label_noncanonical_residue_present','label_stop_or_gap_present'] if int(row.get(c,0))==1]
        lines += [f'## Sequence: {name}','',f'- Length: {row["length"]}',f'- Hydrophobic fraction: {row["hydrophobic_fraction"]:.3f}',f'- Charged fraction: {row["charged_fraction"]:.3f}',f'- Net charge proxy: {row["net_charge_proxy"]}',f'- Low-complexity fraction: {row["low_complexity_fraction"]:.3f}',f'- Cysteine fraction: {row["cysteine_fraction"]:.3f}',f'- N-linked glycosylation motif count: {row["glyco_motif_count"]}','','### Predicted triage labels',''] + ([f'- {a}' for a in active] or ['- none']) + ['', '### Rule-only safety flags',''] + ([f'- {a}' for a in rule] or ['- none']) + ['', '### Recommended review','','Review flagged sequences with domain experts and experimental assays before any downstream therapeutic or manufacturing decision.','']
    Path(output).parent.mkdir(parents=True,exist_ok=True); Path(output).write_text('\n'.join(lines)); print('[agent] Wrote',output)
def main():
    p=argparse.ArgumentParser(); sub=p.add_subparsers(dest='cmd'); s=sub.add_parser('score'); s.add_argument('--config',default='configs/default.yaml'); s.add_argument('--input',required=True); s.add_argument('--output',default='results/example_agent_report.md'); a=p.parse_args(); score(a.config,a.input,a.output) if a.cmd=='score' else p.print_help()
if __name__=='__main__': main()
