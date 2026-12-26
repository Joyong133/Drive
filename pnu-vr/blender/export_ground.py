import pickle,glob,os; from common import *; from meshlib import save
g=pickle.load(open(f'{CACHE}/ground.pkl','rb')); E=f'{WORK}/export/ground'
for f in glob.glob(E+'/*.bin'): os.remove(f)
for (i,j),d in g['ch'].items(): save(f'{E}/g_{i}_{j}.bin',d,dict(kind='ground'))
def cut(d,cs):                                    # 부품을 192 m 묶음으로 나눈다(부품 = 이어진 삼각형 덩어리의 가운데)
    k=np.floor(d['pos'][d['idx']].mean(1)[:,:2]/cs).astype(int); u,inv=np.unique(k,axis=0,return_inverse=True); inv=inv.ravel()
    for i,q in enumerate(u): I=d['idx'][inv==i]; vi,I=np.unique(I,return_inverse=True); yield tuple(int(v) for v in q),{**{n:v[vi] for n,v in d.items() if n!='idx'},'idx':I.reshape(-1,3)}
def cat(L): o=np.cumsum([0]+[len(d['pos']) for d in L]); return {**{k:np.concatenate([d[k] for d in L]) for k in L[0] if k!='idx'},'idx':np.concatenate([d['idx']+a for d,a in zip(L,o)])}
M={}
for k,d in g['met'].items():
    for q,c in cut(d,192.): M.setdefault(('b' if k in ('bridges','ramps','rampx','tunnel') else 'p',*q),[]).append(c)
for (k,i,j),L in M.items(): save(f'{E}/{k}_{i}_{j}.bin',cat(L),dict(kind='ground'))          # b_: 다리(늘 보임)  p_: 현관·계단(가까울 때)
for (i,j),d in g['far'].items(): save(f'{E}/f_{i}_{j}.bin',d,dict(kind='ground'))
print(len(g['ch']),'chunks',sum(len(d['pos']) for d in g['ch'].values()),'verts')
