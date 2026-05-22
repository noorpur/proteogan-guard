import argparse
from pathlib import Path
import joblib, numpy as np, pandas as pd, torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset
from sklearn.metrics import pairwise_distances
from sklearn.preprocessing import StandardScaler
from .labels import MODEL_LABEL_COLUMNS
from .modeling import build_feature_matrix
from .utils import load_config, set_seed
class Generator(nn.Module):
    def __init__(self,z,h,out): super().__init__(); self.net=nn.Sequential(nn.Linear(z,h),nn.LeakyReLU(.2),nn.Linear(h,h),nn.LeakyReLU(.2),nn.Linear(h,out))
    def forward(self,z): return self.net(z)
class Discriminator(nn.Module):
    def __init__(self,inp,h): super().__init__(); self.net=nn.Sequential(nn.Linear(inp,h),nn.LeakyReLU(.2),nn.Linear(h,h),nn.LeakyReLU(.2),nn.Linear(h,1),nn.Sigmoid())
    def forward(self,x): return self.net(x)
def train_gan(config_path):
    cfg=load_config(config_path); seed=int(cfg['project']['seed']); set_seed(seed); torch.manual_seed(seed); df=pd.read_csv(cfg['paths']['feature_table']); X,cols=build_feature_matrix(df); X=X.apply(pd.to_numeric,errors='coerce').fillna(X.median(numeric_only=True)); scaler=StandardScaler(); Xs=scaler.fit_transform(X).astype('float32')
    zdim=int(cfg['gan']['latent_dim']); h=int(cfg['gan']['hidden_dim']); G=Generator(zdim,h,Xs.shape[1]); D=Discriminator(Xs.shape[1],h); optg=torch.optim.Adam(G.parameters(),lr=float(cfg['gan']['lr'])); optd=torch.optim.Adam(D.parameters(),lr=float(cfg['gan']['lr'])); loss=nn.BCELoss(); loader=DataLoader(TensorDataset(torch.tensor(Xs)),batch_size=int(cfg['gan']['batch_size']),shuffle=True)
    for _ in range(int(cfg['gan']['epochs'])):
        for (real,) in loader:
            b=real.shape[0]; ones=torch.ones((b,1)); zeros=torch.zeros((b,1)); fake=G(torch.randn(b,zdim)).detach(); dl=loss(D(real),ones)+loss(D(fake),zeros); optd.zero_grad(); dl.backward(); optd.step(); fake=G(torch.randn(b,zdim)); gl=loss(D(fake),ones); optg.zero_grad(); gl.backward(); optg.step()
    ns=int(cfg['gan']['synthetic_samples'])
    with torch.no_grad(): fake_scaled=G(torch.randn(ns,zdim)).numpy()
    fake=scaler.inverse_transform(fake_scaled); syn=pd.DataFrame(fake,columns=cols); model_obj=joblib.load(cfg['paths']['model_path']); pred=pd.DataFrame(model_obj['model'].predict(syn[model_obj['feature_columns']].apply(pd.to_numeric,errors='coerce')),columns=model_obj['label_columns']); pd.concat([syn,pred],axis=1).to_csv(cfg['paths']['synthetic_features'],index=False)
    dist=pairwise_distances(fake_scaled,Xs); real_prev=df[MODEL_LABEL_COLUMNS].mean(); fake_prev=pred[MODEL_LABEL_COLUMNS].mean(); audit={'n_real':len(df),'n_synthetic':ns,'nearest_neighbor_distance_mean':float(dist.min(axis=1).mean()),'nearest_neighbor_distance_min':float(dist.min(axis=1).min()),'mean_abs_feature_mean_shift_scaled':float(np.mean(abs(Xs.mean(axis=0)-fake_scaled.mean(axis=0)))),'mean_abs_feature_std_shift_scaled':float(np.mean(abs(Xs.std(axis=0)-fake_scaled.std(axis=0)))),'mean_abs_label_prevalence_shift':float(np.mean(abs(real_prev.values-fake_prev.values)))}
    for label in MODEL_LABEL_COLUMNS: audit[f'real_prev__{label}']=float(real_prev[label]); audit[f'synthetic_prev__{label}']=float(fake_prev[label])
    pd.DataFrame([audit]).to_csv(cfg['paths']['gan_audit'],index=False); Path(cfg['paths']['gan_path']).parent.mkdir(parents=True,exist_ok=True); torch.save({'generator':G.state_dict(),'feature_columns':cols,'config':cfg},cfg['paths']['gan_path']); joblib.dump(scaler,cfg['paths']['scaler_path']); print('[gan] Wrote',cfg['paths']['gan_audit']); print(pd.DataFrame([audit]).round(4).to_string(index=False))
def main():
    p=argparse.ArgumentParser(); p.add_argument('--config', default='configs/default.yaml'); args=p.parse_args(); train_gan(args.config)
if __name__=='__main__': main()
