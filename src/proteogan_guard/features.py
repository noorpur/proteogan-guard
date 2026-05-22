from __future__ import annotations
import argparse, re
from collections import Counter
from pathlib import Path
import pandas as pd
from .labels import derive_labels
from .utils import load_config
AA='ACDEFGHIKLMNPQRSTVWY'; HYDRO=set('AILMFWVY'); CHARGED=set('DEKRH'); POS=set('KRH'); NEG=set('DE'); AROM=set('FWY'); LOW=set('AGPS')
MW={'A':89.09,'C':121.16,'D':133.10,'E':147.13,'F':165.19,'G':75.07,'H':155.16,'I':131.17,'K':146.19,'L':131.17,'M':149.21,'N':132.12,'P':115.13,'Q':146.15,'R':174.20,'S':105.09,'T':119.12,'V':117.15,'W':204.23,'Y':181.19}
def longest_run(seq):
    if not seq: return 0
    best=cur=1
    for a,b in zip(seq,seq[1:]):
        if a==b: cur+=1; best=max(best,cur)
        else: cur=1
    return best
def seq_features(seq):
    seq=str(seq).strip().upper(); n=len(seq); c=Counter(seq); canon=sum(c[a] for a in AA); den=max(n,1)
    d={'length':n,'canonical_fraction':canon/den,'stop_or_gap_count':c['*']+c['-'],'noncanonical_count':n-canon,
       'hydrophobic_fraction':sum(c[a] for a in HYDRO)/den,'charged_fraction':sum(c[a] for a in CHARGED)/den,
       'positive_fraction':sum(c[a] for a in POS)/den,'negative_fraction':sum(c[a] for a in NEG)/den,
       'net_charge_proxy':sum(c[a] for a in POS)-sum(c[a] for a in NEG),'aromatic_fraction':sum(c[a] for a in AROM)/den,
       'cysteine_fraction':c['C']/den,'proline_fraction':c['P']/den,'glycine_fraction':c['G']/den,
       'low_complexity_fraction':sum(c[a] for a in LOW)/den,'longest_homopolymer':longest_run(seq),
       'glyco_motif_count':len(re.findall(r'N[^P][ST]', seq)),'molecular_weight_proxy':sum(MW.get(a,0.0) for a in seq)}
    d['instability_proxy']=d['hydrophobic_fraction']*.45+d['low_complexity_fraction']*.25+d['aromatic_fraction']*.15+min(d['longest_homopolymer']/20.0,1.0)*.15
    for aa in AA: d[f'aa_{aa}_fraction']=c[aa]/den
    return d
def build(config_path):
    cfg=load_config(config_path); raw=pd.read_csv(cfg['paths']['raw_uniprot_tsv'], sep='\t')
    rows=[]
    for _,r in raw.iterrows():
        seq=str(r.get('Sequence',''))
        if not seq or seq=='nan': continue
        row={'accession':str(r.get('Entry','')),'protein_name':str(r.get('Protein names','')),'sequence':seq}
        row.update(seq_features(seq)); row.update(derive_labels(row,cfg)); rows.append(row)
    df=pd.DataFrame(rows); out=Path(cfg['paths']['feature_table']); out.parent.mkdir(parents=True, exist_ok=True); df.to_csv(out,index=False)
    print(f'[features] Wrote {len(df):,} protein feature rows to {out}')
def main():
    p=argparse.ArgumentParser(); p.add_argument('--config', default='configs/default.yaml'); args=p.parse_args(); build(args.config)
if __name__=='__main__': main()
