import pickle,glob,os; from common import *; from meshlib import save
g=pickle.load(open(f'{CACHE}/ground.pkl','rb')); E=f'{WORK}/export/ground'
for f in glob.glob(E+'/*.bin'): os.remove(f)
for (i,j),d in g['ch'].items(): save(f'{E}/g_{i}_{j}.bin',d,dict(kind='ground'))
for k,d in g['met'].items(): save(f'{E}/m_{k}.bin',d,dict(kind='ground'))
print(len(g['ch']),'chunks',sum(len(d['pos']) for d in g['ch'].values()),'verts')
