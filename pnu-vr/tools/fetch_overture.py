import sys, json, concurrent.futures as cf
import pyarrow.fs as fs, pyarrow.dataset as ds, pyarrow.compute as pc, os
from shapely import wkb
from shapely.geometry import mapping
rel='2026-12-16.0'
W,S,E,N=map(float,os.environ.get('BBOX','129.0660,35.2255,129.0935,35.2435').split(',')); PRE=os.environ.get('PRE','ov')      # 먼 풍경: BBOX=129.02,35.185,129.14,35.285 PRE=far
proxy=os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy')
s3=fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=proxy,tls_ca_file_path='/root/.ccr/ca-bundle.crt') if 'tls_ca_file_path' in fs.S3FileSystem.__init__.__doc__ or True else None
def get(theme,typ):
    d=ds.dataset(f'overturemaps-us-west-2/release/{rel}/theme={theme}/type={typ}/',filesystem=s3,format='parquet')
    b=ds.field('bbox')
    flt=(pc.field('bbox','xmin')<E)&(pc.field('bbox','xmax')>W)&(pc.field('bbox','ymin')<N)&(pc.field('bbox','ymax')>S)
    t=d.to_table(filter=flt)
    feats=[]
    for r in t.to_pylist():
        g=wkb.loads(r.pop('geometry')); r.pop('bbox',None)
        feats.append({'type':'Feature','geometry':mapping(g),'properties':r})
    json.dump({'type':'FeatureCollection','features':feats},open(f'data/{PRE}_{typ}.geojson','w'),ensure_ascii=False,default=str)
    return typ,len(feats)
if __name__=='__main__':
    jobs=[tuple(a.split('/')) for a in sys.argv[1:]]
    with cf.ThreadPoolExecutor(3) as ex:
        for f in cf.as_completed([ex.submit(get,*j) for j in jobs]):
            try: print(f.result(),flush=True)
            except Exception as e: print('ERR',repr(e)[:400],flush=True)
