from __future__ import annotations
from pathlib import Path
import random, yaml
import numpy as np

def load_config(path):
    with open(path, 'r', encoding='utf-8') as f: return yaml.safe_load(f)
def set_seed(seed:int): random.seed(seed); np.random.seed(seed)
def read_fasta(path):
    records=[]; name=None; seqs=[]
    for line in Path(path).read_text().splitlines():
        line=line.strip()
        if not line: continue
        if line.startswith('>'):
            if name: records.append((name,''.join(seqs)))
            name=line[1:].strip() or 'sequence'; seqs=[]
        else: seqs.append(line)
    if name: records.append((name,''.join(seqs)))
    return records
