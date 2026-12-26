import json,sys,os,concurrent.futures as cf,requests
WORK=os.environ.get('PNU_WORK','/home/user/work')
S=requests.Session(); S.headers['User-Agent']='campus-vr-build/1.0'
def files(i):
    p=f'{WORK}/cache/phfiles/{i}.json'; os.makedirs(WORK+'/cache/phfiles',exist_ok=True)
    if not os.path.exists(p): open(p,'w').write(S.get(f'https://api.polyhaven.com/files/{i}',timeout=40).text)
    return json.load(open(p))
def dl(url,out):
    if os.path.exists(out) and os.path.getsize(out)>0: return out
    os.makedirs(os.path.dirname(out),exist_ok=True); r=S.get(url,timeout=120); r.raise_for_status(); open(out+'.t','wb').write(r.content); os.replace(out+'.t',out); return out
def tex(i,res='1k',maps=('Diffuse',),fmt='jpg'):
    f=files(i); o={}
    for m in maps:
        k=next((k for k in f if k.lower()==m.lower()),None)
        if not k: continue
        r=res if res in f[k] else sorted(f[k])[0]
        ff=fmt if fmt in f[k][r] else next(iter(f[k][r])); u=f[k][r][ff]['url']; o[m]=dl(u,f'{WORK}/assets/tex/{i}/{m}_{r}.{ff}')
    return o
if __name__=='__main__':
    ids=sys.argv[2:]; res=sys.argv[1]
    def one(i):
        try: return i,tex(i,res)
        except Exception as e: return i,repr(e)[:100]
    with cf.ThreadPoolExecutor(6) as ex:
        for i,r in ex.map(one,ids):
            if not isinstance(r,dict) or not r: print(i,r)
