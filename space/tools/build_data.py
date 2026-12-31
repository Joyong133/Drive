"""HYG 별 카탈로그 + 별자리선 + 지표면 디테일 텍스처를 앱용으로 압축한다.
사용: python3 build_data.py <다운로드폴더> <assets폴더>"""
import csv,json,sys,struct,math
import numpy as np
from PIL import Image, ImageFilter
D,A=sys.argv[1:3]
KO={'Sirius':'시리우스','Canopus':'카노푸스','Arcturus':'아르크투루스','Vega':'베가 (직녀성)','Capella':'카펠라','Rigel':'리겔','Procyon':'프로키온','Achernar':'아케르나르','Betelgeuse':'베텔게우스','Hadar':'하다르','Altair':'알타이르 (견우성)','Aldebaran':'알데바란','Antares':'안타레스','Spica':'스피카','Pollux':'폴룩스','Fomalhaut':'포말하우트','Deneb':'데네브','Regulus':'레굴루스','Castor':'카스토르','Polaris':'폴라리스 (북극성)','Rigil Kentaurus':'센타우루스자리 알파 A','Toliman':'센타우루스자리 알파 B','Proxima Centauri':'프록시마 센타우리',"Barnard's Star":'바너드별','Bellatrix':'벨라트릭스','Mizar':'미자르','Alcor':'알코르','Dubhe':'두베','Merak':'메라크','Alkaid':'알카이드','Alioth':'알리오트','Megrez':'메그레즈','Phecda':'페크다','Mira':'미라','Algol':'알골','Alnitak':'알니타크','Alnilam':'알닐람','Mintaka':'민타카','Saiph':'사이프','Denebola':'데네볼라','Alcyone':'알키오네 (플레이아데스)','Ran':'란 (에리다누스자리 엡실론)',"Kapteyn's Star":'캅테인별','Acrux':'아크룩스','Mimosa':'미모사','Albireo':'알비레오','Shaula':'샤울라','Mirach':'미라크','Alpheratz':'알페라츠','Hamal':'하말','Elnath':'엘나트','Alhena':'알헤나','Adhara':'아다라','Wezen':'웨젠','Kochab':'코카브','Thuban':'투반','Schedar':'셰다르','Caph':'카프','Markab':'마르카브','Scheat':'셰아트','Enif':'에니프','Rasalhague':'라스알하게','Eltanin':'엘타닌','Atlas':'아틀라스','Electra':'엘렉트라','Maia':'마이아','Merope':'메로페'}
GR={'Alp':'α','Bet':'β','Gam':'γ','Del':'δ','Eps':'ε','Zet':'ζ','Eta':'η','The':'θ','Iot':'ι','Kap':'κ','Lam':'λ','Mu':'μ','Nu':'ν','Xi':'ξ','Omi':'ο','Pi':'π','Rho':'ρ','Sig':'σ','Tau':'τ','Ups':'υ','Phi':'φ','Chi':'χ','Psi':'ψ','Ome':'ω'}
e=math.radians(23.4392811); ce,se=math.cos(e),math.sin(e)
def conv(x,y,z): # 적도좌표 -> 황도좌표 -> Godot(Y=황도 북극)
    ey=ce*y+se*z; ez=-se*y+ce*z; return (x,ez,-ey)
rows=[]
for r in csv.DictReader(open(D+'/data/hyg.csv')):
    if r['proper']=='Sol': continue
    d=float(r['dist']); m=float(r['mag'])
    if d>=90000 or not(m<6.8 or d<25): continue
    x,y,z=conv(float(r['x']),float(r['y']),float(r['z'])); n=r['proper']
    cls='OBAFGKM'.find((r['spect'] or 'G')[0]); 
    if (r['spect'] or '').startswith('D'): cls=7
    ci=float(r['ci']) if r['ci'] else .6
    if cls<0: cls=0 if ci<-.2 else 1 if ci<0 else 2 if ci<.3 else 3 if ci<.58 else 4 if ci<.81 else 5 if ci<1.4 else 6
    if n: name=KO.get(n,n)
    elif r['bayer'] : 
        b=r['bayer'].split('-'); name=GR.get(b[0],b[0])+('-'+b[1] if len(b)>1 else '')+' '+r['con']
    elif r['flam']: name=r['flam']+' '+r['con']
    elif r['gl']: name=r['gl']
    elif r['hip']: name='HIP '+r['hip']
    else: name='HD '+r['hd']
    rows.append((x,y,z,float(r['absmag']),ci,cls,name,m,1 if n else 0,(r['spect'] or '').strip()))
rows.sort(key=lambda r:r[7])
with open(A+'/data/stars.bin','wb') as f:
    for r in rows: f.write(struct.pack('<6f',*r[:6]))
json.dump({'names':[r[6] for r in rows],'spec':[r[9][:8] for r in rows],'proper':[i for i,r in enumerate(rows) if r[8]]},open(A+'/data/star_names.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(rows),'stars')
P=np.array([r[:3] for r in rows]); U=P/np.linalg.norm(P,axis=1)[:,None]; bright=np.array([r[7] for r in rows])<6
seg=[]; worst=0
for f in json.load(open(D+'/data/lines.json'))['features']:
    for line in f['geometry']['coordinates']:
        ids=[]
        for ra,de in line:
            a,b=math.radians(ra),math.radians(de); v=np.array(conv(math.cos(b)*math.cos(a),math.cos(b)*math.sin(a),math.sin(b)))
            s=(U@v)*bright; i=int(np.argmax(s)); worst=max(worst,math.degrees(math.acos(min(1,s[i])))); ids.append(i)
        seg+= [k for p in zip(ids,ids[1:]) if p[0]!=p[1] for k in p]
print('constellation segs',len(seg)//2,'worst match deg',worst)
json.dump(seg,open(A+'/data/constellations.json','w'),separators=(',',':'))
# 디테일 텍스처: R=바위 G=모래 B=풀/이끼 A=눈  (평균 0.5로 정규화한 명암)
ch=[]
for n in ['aerial_rocks_02','aerial_sand','aerial_grass_rock','snow_02']:
    g=np.asarray(Image.open(f'{D}/ph/{n}.jpg').convert('L').resize((512,512),Image.LANCZOS)).astype(float)
    big=np.asarray(Image.fromarray(g.astype('uint8')).resize((32,32),Image.BOX).resize((512,512),Image.BICUBIC)).astype(float)
    g=g-.7*(big-big.mean()); g=(g-g.mean())/g.std()*.13+.5; ch.append((np.clip(g,0,1)*255).astype('uint8'))
Image.merge('RGBA',[Image.fromarray(c) for c in ch]).save(A+'/tex/detail.png')
m=Image.open(D+'/ph/metal_plate_02.jpg').convert('L').resize((512,512),Image.LANCZOS); m.save(A+'/tex/metal.png')
