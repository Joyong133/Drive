// 동해: 스펙트럼으로 만든 반복 파도(주기 10.7초)를 배열 텍스처에 굽고, 정점 변위와 법선에 같이 쓴다.
import * as THREE from 'three';
import * as atmo from './atmo.js';
import { SKY_SAMPLE } from './sky.js';
import { heightTexture, SEA, HM } from './land.js';

function fft(re, im, n, off, st) {
  for (let i = 1, j = 0; i < n; i++) { let b = n >> 1; for (; j & b; b >>= 1) j ^= b; j ^= b; if (i < j) { const a = off + i * st, c = off + j * st; let t = re[a]; re[a] = re[c]; re[c] = t; t = im[a]; im[a] = im[c]; im[c] = t; } }
  for (let l = 2; l <= n; l <<= 1) { const an = 2 * Math.PI / l, wr = Math.cos(an), wi = Math.sin(an); for (let i = 0; i < n; i += l) { let r = 1, q = 0; for (let j = 0; j < l / 2; j++) { const a = off + (i + j) * st, b = a + (l / 2) * st, x = re[b] * r - im[b] * q, y = re[b] * q + im[b] * r; re[b] = re[a] - x; im[b] = im[a] - y; re[a] += x; im[a] += y; const t = r * wr - q * wi; q = r * wi + q * wr; r = t; } } }
}
const fft2 = (re, im, n) => { for (let i = 0; i < n; i++) fft(re, im, n, i * n, 1); for (let i = 0; i < n; i++) fft(re, im, n, i, n); };
export async function bakeWaves(N, L, F, period, wind, amp, lo, hi, tick) {
  let s = 1234567; const rnd = () => { s = (s * 16807) % 2147483647; return s / 2147483647; }, gs = () => Math.sqrt(-2 * Math.log(rnd() + 1e-9)) * Math.cos(6.2831853 * rnd());
  const h0 = new Float32Array(N * N * 2), W = new Float32Array(N * N), KX = new Float32Array(N * N), KY = new Float32Array(N * N), w0 = 2 * Math.PI / period;
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const i = y * N + x, kx = 2 * Math.PI * (x < N / 2 ? x : x - N) / L, ky = 2 * Math.PI * (y < N / 2 ? y : y - N) / L, k = Math.hypot(kx, ky); KX[i] = kx; KY[i] = ky;
    if (k < lo || k > hi) continue;
    const Lw = wind * wind / 9.81, c = (kx * 0.35 + ky * 0.94) / k, P = Math.exp(-1 / (k * Lw) ** 2) / k ** 4 * (c * c * 0.85 + 0.15) * (c < 0 ? 0.25 : 1);
    const a = Math.sqrt(P / 2); h0[i * 2] = gs() * a; h0[i * 2 + 1] = gs() * a; W[i] = Math.max(1, Math.round(Math.sqrt(9.81 * k) / w0)) * w0;
  }
  const data = new Uint8Array(N * N * 4 * F); let sc = 0; const re = new Float32Array(N * N), im = new Float32Array(N * N), r2 = new Float32Array(N * N), i2 = new Float32Array(N * N);
  let sl = 0;
  for (let f = 0; f < F; f++) {
    const t = f / F * period;
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
      const i = y * N + x, j = ((N - y) % N) * N + ((N - x) % N), c = Math.cos(W[i] * t), q = Math.sin(W[i] * t);
      const a = h0[i * 2], b = h0[i * 2 + 1], d = h0[j * 2], e = h0[j * 2 + 1];
      const hr = a * c - b * q + d * c - e * q, hi2 = a * q + b * c - d * q - e * c; // h = h0 e^{iwt} + conj(h0(-k)) e^{-iwt}
      re[i] = hr; im[i] = hi2;
      // 기울기: ik·h 를 (x) + i(y) 로 묶는다
      const sxr = -KX[i] * hi2, sxi = KX[i] * hr, syr = -KY[i] * hi2, syi = KY[i] * hr; r2[i] = sxr - syi; i2[i] = sxi + syr;
    }
    fft2(re, im, N); fft2(r2, i2, N);
    if (!f) { let v = 0, g = 0; for (let i = 0; i < N * N; i++) { v += re[i] * re[i]; } sc = amp / Math.sqrt(v / (N * N)); for (let i = 0; i < N * N; i++) g += r2[i] * r2[i] + i2[i] * i2[i]; sl = Math.sqrt(g / (N * N)) * sc; }
    for (let i = 0; i < N * N; i++) { const o = (f * N * N + i) * 4; data[o] = 127.5 + 127.5 * Math.max(-1, Math.min(1, r2[i] * sc / (sl * 3))); data[o + 1] = 127.5 + 127.5 * Math.max(-1, Math.min(1, i2[i] * sc / (sl * 3))); data[o + 2] = 127.5 + 127.5 * Math.max(-1, Math.min(1, re[i] * sc / (amp * 3.4))); data[o + 3] = 255; }
    if (tick && (f & 7) === 7) await tick(f / F);
  }
  const t = new THREE.DataArrayTexture(data, N, N, F); t.format = THREE.RGBAFormat; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true;
  return { tex: t, L, F, period, slope: sl * 3, h: amp * 3.4, rms: sl };
}
export async function createOcean(scene, sky, tick) {
  const A = await bakeWaves(128, 61, 64, 10.7, 7.2, 0.17, 0.1, 6.5, tick), B = await bakeWaves(128, 13.7, 48, 6.1, 4.5, 0.026, 1.1, 24, tick);
  // 방사형 격자: 가까이는 촘촘하고 수평선까지
  const NA = 180, NR = 128, p = [], ix = [];
  for (let r = 0; r <= NR; r++) { const d = r === 0 ? 0.5 : 3.2 * Math.pow(9400, Math.pow(r / NR, 1.12)); for (let a = 0; a < NA; a++) { const t = a / NA * 2 * Math.PI; p.push(Math.sin(t) * d, 0, -Math.cos(t) * d); } }
  for (let r = 0; r < NR; r++) for (let a = 0; a < NA; a++) { const i = r * NA + a, j = r * NA + (a + 1) % NA; ix.push(i, j, i + NA, j, j + NA, i + NA); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setIndex(ix);
  const U = { ...sky.U, uA: { value: A.tex }, uB: { value: B.tex }, uH: { value: heightTexture() }, uClock: { value: 0 }, uAvg: { value: atmo.env.avg }, uSunL: { value: sky.state.light }, uFoam: { value: null } };
  const COMMON = /* glsl */`precision highp sampler2DArray;uniform sampler2DArray uA,uB;uniform sampler2D uH;uniform float uClock;
   #define LA ${A.L.toFixed(2)}
   #define LB ${B.L.toFixed(2)}
   float depthAt(vec2 p){vec2 u=p/${HM.toFixed(1)}+.5;float h=texture2D(uH,u).r;return ${SEA.toFixed(2)}-h;}
   vec3 wA(vec2 p,float b){float f=fract(uClock/${A.period})*${A.F}.,i=floor(f);vec3 a=TX(uA,vec3(p/LA,i),b).rgb,c=TX(uA,vec3(p/LA,mod(i+1.,${A.F}.)),b).rgb;return (mix(a,c,f-i)*2.-1.)*vec3(${A.slope.toFixed(4)},${A.slope.toFixed(4)},${A.h.toFixed(4)});}
   vec3 wB(vec2 p,float b){float f=fract(uClock/${B.period})*${B.F}.,i=floor(f);vec3 a=TX(uB,vec3(p/LB,i),b).rgb,c=TX(uB,vec3(p/LB,mod(i+1.,${B.F}.)),b).rgb;return (mix(a,c,f-i)*2.-1.)*vec3(${B.slope.toFixed(4)},${B.slope.toFixed(4)},${B.h.toFixed(4)});}
   // 너울 세 줄기
   vec3 sw(vec2 p,vec2 d,float L,float a,float ph){float k=6.2831853/L,w=sqrt(9.81*k),t=dot(p,d)*k-uClock*w+ph;return vec3(d*(a*k*cos(t)),a*sin(t));}
   vec3 swell(vec2 p){return sw(p,normalize(vec2(.12,1.)),63.,.26,0.)+sw(p,normalize(vec2(-.28,1.)),41.,.15,1.7)+sw(p,normalize(vec2(.45,.9)),27.,.085,4.1);}`;
  const mat = new THREE.ShaderMaterial({
    uniforms: U, transparent: true, depthWrite: true,
    vertexShader: /* glsl */`#define TX(s,p,b) textureLod(s,p,b)
${COMMON}varying vec3 vW;varying float vD,vH;
     void main(){vec4 w=modelMatrix*vec4(position,1.);float r=length(position.xz);float dp=depthAt(w.xz);float sh=smoothstep(-.2,2.6,dp);
      vec3 s=swell(w.xz);float fa=exp(-r/900.);float h=s.z*fa*mix(.35,1.,sh)+wA(w.xz,0.).z*exp(-r/160.)*sh;
      // 얕아지며 일어서는 파도
      float br=(1.-smoothstep(1.2,4.2,dp))*smoothstep(-.4,.9,dp);h+=max(s.z,0.)*br*1.1;
      w.y+=h;vH=h;vD=dp+h;vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
    fragmentShader: /* glsl */`#define TX(s,p,b) texture(s,p,b)
${COMMON}uniform vec3 uAvg,uUp,uSunL;uniform float uE,uTm;uniform sampler2D uN;varying vec3 vW;varying float vD,vH;${atmo.GLSL}${SKY_SAMPLE}uniform vec3 uSunCol;uniform float uVis;
     void main(){if(vD<-.12)discard;vec3 V=cameraPosition-vW;float d=length(V);V/=d;vec2 p=vW.xz;
      vec3 s=swell(p),a=wA(p,-.3),b=wB(p+vec2(uClock*.12,0.),-.3);float far=smoothstep(60.,700.,d);
      vec2 g=s.xy*exp(-d/2500.)+a.xy*mix(1.,.75,far)+b.xy*(1.-smoothstep(15.,140.,d))*1.15;
      g+=wB(p*.23+vec2(3.,uClock*.3),0.).xy*.55*smoothstep(20.,120.,d)*exp(-d/3000.);
      // 멀어질수록 픽셀 안에 뭉개진 잔파도를 거칠기로 돌려준다
      float var=.0016+.012*smoothstep(8.,400.,d);
      vec3 n=normalize(vec3(-g.x,1.,-g.y));float nv=max(dot(n,V),.0);
      vec3 R=reflect(-V,n);R.y=abs(R.y)+.10*sqrt(var)*6.*(1.-V.y);R=normalize(R);
      float F=.02+.98*pow(1.-clamp(nv,.0,1.),5.);F*=1./(1.+9.*sqrt(var)*pow(1.-V.y,8.));
      vec3 refl=skyAt(R,3.+2.*far);
      // 햇살 길: 가우스 기울기 분포로 해 반짝임 계산
      vec3 h=normalize(V+uSunD);vec2 q=-h.xz/max(h.y,.02)-g*.92;float vv=var*1.6+.0015;float pd=exp(-dot(q,q)/(2.*vv))/(6.283*vv);
      float Fh=.02+.98*pow(1.-max(dot(h,V),0.),5.);
      vec3 glit=uSunCol*uVis*min(pd*Fh/(4.*pow(h.y,4.)*max(V.y,.035)),34.)*.0125;
      // 물빛
      vec3 deep=vec3(.006,.030,.040)*(uAvg*2.2);float crest=smoothstep(-.1,.75,vH);
      float back=pow(max(dot(-V,uSunD),0.),4.);vec3 sss=vec3(.02,.115,.095)*(uAvg*1.1+uSunL*.5*back*uVis)*crest*1.3;
      vec3 shal=vec3(.05,.10,.09)*uAvg*exp(-max(vD,0.)*.7)*1.4;
      vec3 col=(deep+sss+shal)*(1.-F)+refl*F+glit;
      // 거품: 해안선을 따라 밀려왔다 쓸려 나감
      float nz=texture2D(uN,p/5.3+vec2(0.,uClock*.012)).g,n2=texture2D(uN,p/1.7-vec2(uClock*.02,0.)).b,n3=texture2D(uN,p/17.).r;
      float ph=vD*2.1+uClock*.62+n3*3.;float band=pow(.5+.5*sin(ph),6.)*(1.-smoothstep(.3,2.8,vD));
      float edge=1.-smoothstep(.0,.55+.5*n3,vD);float fo=max(edge*.95,band*.85);fo+=smoothstep(.36,.75,vH)*(1.-smoothstep(1.5,5.,vD))*.9;
      fo+=smoothstep(.50,.85,length(a.xy)*1.6+s.z*.35)*.22*exp(-d/260.)*smoothstep(.45,.7,n3);
      fo=smoothstep(.30,1.05,fo*(.35+nz*.75+n2*.45));
      vec3 fc=(uAvg*1.0+uSunL*uVis*.32*max(dot(n,uSunD)+.35,0.))*.85;col=mix(col,fc,clamp(fo,0.,1.)*.92);
      // 수평선 옅은 안개
      vec3 hz=skyBase(normalize(vec3(-V.x,.004,-V.z)));col=mix(col,hz,(1.-exp(-d/26000.))*.85);
      float n0=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
      gl_FragColor=vec4(col,smoothstep(-.12,.30,vD));
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
      gl_FragColor.rgb+=(n0-.5)/220.;}`,
  });
  const m = new THREE.Mesh(g, mat); m.position.y = SEA; m.frustumCulled = false; m.renderOrder = 60; scene.add(m);
  const sw = (x, z, dx, dz, L, a, ph, t) => { const l = Math.hypot(dx, dz), k = 6.2831853 / L; return a * Math.sin((x * dx + z * dz) / l * k - t * Math.sqrt(9.81 * k) + ph); };
  return { mesh: m, U, swellAt: (x, z, t) => sw(x, z, .12, 1, 63, .26, 0, t) + sw(x, z, -.28, 1, 41, .15, 1.7, t) + sw(x, z, .45, .9, 27, .085, 4.1, t) };
}
