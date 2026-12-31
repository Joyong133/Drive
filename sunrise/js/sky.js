// 하늘: 산란 LUT → 구름 파노라마(조금씩 나눠 그림) → 돔, 해(오메가 모양), 별, 달, 금성
import * as THREE from 'three';
import * as A from './astro.js';
import * as atmo from './atmo.js';

const D = Math.PI / 180;
export const SUN_SCALE = 4.2; // 수평선의 해는 눈에 더 커 보인다. 실제 0.53°를 이만큼 키워 그린다.
export const SKY_SAMPLE = /* glsl */`
uniform sampler2D uSky,uPano;uniform vec3 uSunD;uniform float uSunAz;
vec2 skyUV(vec3 d){float el=asin(clamp(d.y,0.,1.));float az=atan(d.x,-d.z)-uSunAz;az=abs(mod(az+PI,2.*PI)-PI);
 return vec2(sqrt(az/PI),sqrt(el/(.5*PI)))*vec2(127./128.,95./96.)+vec2(.5/128.,.5/96.);}
vec2 panoUV(vec3 d){float az=atan(d.x,-d.z)/PI;float a=abs(az);a=a*2.6/(1.+1.6*a);return vec2(.5+.5*sign(az)*a,sqrt(clamp(asin(clamp(d.y,0.,1.))/(.5*PI),0.,1.)));}
vec3 skyBase(vec3 d){return texture2D(uSky,skyUV(d)).rgb;}
vec3 skyAt(vec3 d,float lod){vec4 c=textureLod(uPano,panoUV(d),lod);return skyBase(d)*(1.-c.a)+c.rgb;}
`;
const FS = 'varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}';
const NOISE = /* glsl */`
varying vec2 vUv;
vec2 h2(vec2 p){p=vec2(dot(p,vec2(127.1,311.7)),dot(p,vec2(269.5,183.3)));return fract(sin(p)*43758.5453);}
float gn(vec2 p,float n){vec2 i=floor(p),f=fract(p),u=f*f*f*(f*(f*6.-15.)+10.);
 #define G(o) dot(h2(mod(i+o,n))*2.-1.,f-o)
 return mix(mix(G(vec2(0,0)),G(vec2(1,0)),u.x),mix(G(vec2(0,1)),G(vec2(1,1)),u.x),u.y);}
float wo(vec2 p,float n){vec2 i=floor(p),f=fract(p);float d=9.;for(int y=-1;y<2;y++)for(int x=-1;x<2;x++){vec2 o=vec2(x,y);vec2 r=o+h2(mod(i+o,n)+7.)-f;d=min(d,dot(r,r));}return sqrt(d);}
float fb(vec2 p,float n){float s=0.,a=.5;for(int i=0;i<6;i++){s+=a*gn(p,n);p*=2.;n*=2.;a*=.52;}return s;}
void main(){vec2 p=vUv;
 vec2 w=vec2(fb(p*4.,4.),fb(p*4.+vec2(2.,1.),4.));
 float a=fb(p*4.+w*.35,4.)*1.1+.5;
 float cell=1.-wo(p*14.+w*1.2,14.);float cell2=1.-wo(p*30.+w*2.,30.);
 float b=cell*.62+cell2*.3+fb(p*16.,16.)*.35;
 float c=fb(p*32.,32.)*.9+.5;
 vec2 q=vec2(p.x*3.,p.y*18.)+vec2(w.y*2.4,w.x*3.);float e=0.,am=.55;float nx=3.,ny=18.;
 for(int i=0;i<5;i++){vec2 k=q;vec2 ii=floor(k);e+=am*(1.-abs(gn(k,18.))*2.2);q*=2.;am*=.5;}
 gl_FragColor=vec4(clamp(a,0.,1.),clamp(b,0.,1.),clamp(c,0.,1.),clamp(e*.62*smoothstep(.35,.75,a+w.x*.5),0.,1.));}`;

const SKYLUT = /* glsl */`varying vec2 vUv;uniform vec3 uSunTrue,uSunD;uniform float uE,uSunAz;${atmo.GLSL}
void main(){vec2 u=clamp((vUv-vec2(.5/128.,.5/96.))/vec2(127./128.,95./96.),0.,1.);
 float az=u.x*u.x*PI,el=max(u.y*u.y*.5*PI,.0035);float c0=cos(el);
 vec3 d=vec3(c0*sin(az),sin(el),c0*cos(az));vec3 s=vec3(0.,uSunTrue.y,sqrt(1.-uSunTrue.y*uSunTrue.y)),sd=vec3(0.,uSunD.y,sqrt(1.-uSunD.y*uSunD.y));
 float r=RG+.02,mu=d.y,len=-r*mu+sqrt(r*r*(mu*mu-1.)+RT*RT);
 float c=dot(d,sd),pr=3./(16.*PI)*(1.+c*c),g=.78,pm=3./(8.*PI)*((1.-g*g)*(1.+c*c))/((2.+g*g)*pow(1.+g*g-2.*g*c,1.5));
 vec3 L=vec3(0.),od=vec3(0.);const int N=30;
 for(int i=0;i<N;i++){float a=float(i)/float(N),b=float(i+1)/float(N);a*=a;b*=b;float t=len*(a+b)*.5,dt=len*(b-a);
  vec3 p=vec3(0.,r,0.)+d*t;float rr=length(p),h=rr-RG;float m=dot(p,s)/rr;
  float R=exp(-h/8.),M=exp(-h/1.2),O=max(0.,1.-abs(h-25.)/15.);
  vec3 ex=(BR*R+(BMS+BMA)*M+BO*O)*dt,Tr=exp(-od-ex*.5);od+=ex;
  L+=Tr*((BR*R*pr+BMS*M*pm)*sunTrans(h,m)+(BR*R+BMS*M)*multi(h,m))*dt;}
 gl_FragColor=vec4((L+vec3(1.1e-6,1.6e-6,3.e-6))*uE,1.);}`;

const PANO = /* glsl */`varying vec2 vUv;uniform sampler2D uN;uniform vec3 uSunTrue,uUp,uEast;uniform float uE,uTm,uSeed,uAl;
${atmo.GLSL}${SKY_SAMPLE}
float den(vec2 p,float h,float cov,out float lo){vec2 q=p+vec2(uTm*.011,uTm*.004);
 vec4 a=texture2D(uN,q/46.),b=texture2D(uN,q.yx/11.+.37);
 float base=a.r*.72+b.g*.42+.1*(texture2D(uN,q/3.1).b-.5);lo=base;
 float prof=smoothstep(0.,.25,h)*smoothstep(1.,.35,h);
 return clamp((base-(1.-cov))*2.6,0.,1.)*prof;}
void main(){float x=vUv.x*2.-1.,a=abs(x);a=a/(2.6-1.6*a);float az=sign(x)*a*PI,el=max(vUv.y*vUv.y*.5*PI,.002);
 vec3 d=vec3(cos(el)*sin(az),sin(el),-cos(el)*cos(az));
 float r=RG,se=d.y;vec3 col=vec3(0.);float T=1.,D0=0.;float eld=degrees(el);
 float daz=degrees(abs(mod(az-uSunAz+PI,2.*PI)-PI));
 float ph=dot(d,uSunD);float fwd=.55+1.9*pow(max(ph,0.),6.)+3.*pow(max(ph,0.),60.);
 // 중층운(3km): 얇은 양떼구름
 float t0=-r*se+sqrt(r*r*se*se+2.*r*3.+9.),t1=-r*se+sqrt(r*r*se*se+2.*r*3.55+3.55*3.55);
 float cov=.355+.07*sin(az*1.7+1.)+.04*sin(az*4.3);cov-=.26*exp(-daz*daz/300.)*smoothstep(17.,5.,eld);cov-=.12*smoothstep(35.,80.,eld);cov+=.05*smoothstep(26.,9.,abs(eld-14.));
 float jit=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233))+uSeed)*43758.5453);
 const int N=9;float dt=(t1-t0)/float(N);
 vec3 sh=normalize(vec3(uSunTrue.x,max(uSunTrue.y,.02),uSunTrue.z));float lo;
 vec3 st=vec3(0.);
 for(int i=0;i<N;i++){float t=t0+(float(i)+jit)*dt;vec3 p=vec3(0.,r,0.)+d*t;float rr=length(p);float h=(rr-RG-3.)/.55;
  float de=den(p.xz,h,cov,lo);if(de>.003){
   if(D0==0.){D0=t;st=sunTrans(3.3,dot(p,uSunTrue)/rr);}
   float l=0.,q;l+=den(p.xz+sh.xz*.22,h+.05,cov,q)*.3;l+=den(p.xz+sh.xz*.7,h+.12,cov,q)*.6;l+=den(p.xz+sh.xz*1.7,h+.2,cov,q)*1.;
   float ext=de*3.2*min(dt,.35);
   vec3 li=st*(exp(-l*3.1)*.8+exp(-l*.7)*.22)*(1.-.55*exp(-de*5.))*fwd*.30*uE+mix(uUp*.5+uEast*.14,uUp*.95,clamp(h,0.,1.))*.8;
   float tr=exp(-ext);col+=T*(1.-tr)*li;T*=tr;if(T<.03)break;}}
 vec3 sky=skyBase(d);
 vec3 Ta=exp(-(BR*.62+vec3(.0022))*max(D0,0.));col=col*Ta+sky*(1.-Ta)*(1.-T);float al=1.-T;
 // 권운(9km)
 float tc=-r*se+sqrt(r*r*se*se+2.*r*9.+81.);vec3 pc=vec3(0.,r,0.)+d*tc;vec2 q=pc.xz+vec2(uTm*.03,uTm*.008);
 float ca=cos(.5),sa=sin(.5);q=mat2(ca,sa,-sa,ca)*q;
 float c1=texture2D(uN,q/vec2(150.,150.)).a,c2=texture2D(uN,q/vec2(52.,52.)+.21).a;float ci=smoothstep(.42,1.1,c1*.8+c2*.45)*.5;ci*=smoothstep(1.,6.,eld)*(1.-.7*exp(-daz*daz/200.)*smoothstep(14.,5.,eld));
 vec3 sc=sunTrans(9.,dot(pc,uSunTrue)/length(pc));vec3 Tc=exp(-(BR*.42+vec3(.001))*tc);
 vec3 lc=(sc*fwd*.26*uE+uUp*.6)*Tc+sky*(1.-Tc);
 col+=T*ci*lc;al=1.-T*(1.-ci);
 // 수평선에 낮게 깔린 먼 띠구름
 float bn=texture2D(uN,vec2(az*1.1+uTm*2e-5,eld*.16)).r*.6+texture2D(uN,vec2(az*3.3,eld*.42+.3)).b*.4;
 float bk=smoothstep(.5,.64,bn+.10*smoothstep(3.,14.,daz)-.05)*smoothstep(.55,1.1,eld)*smoothstep(4.6,2.2,eld)*(.35+.45*smoothstep(3.,12.,daz));
 vec3 bc=mix(sky*.42+uUp*.10,sky*1.15,smoothstep(.62,.5,bn));col=col*(1.-bk)+bc*bk;al=1.-(1.-al)*(1.-bk);
 gl_FragColor=vec4(min(col,vec3(60.)),al)*vec4(1.);gl_FragColor=vec4(gl_FragColor.rgb,gl_FragColor.a);}`;

const DOME_V = 'varying vec3 vD;void main(){vD=position;vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.);gl_Position=p.xyww;gl_Position.z*=.9999995;}';
export const GLARE = /* glsl */`uniform vec3 uSunCol;uniform float uVis;
vec3 glare(vec3 d){float c=clamp(dot(d,uSunD),-1.,1.);float th=degrees(acos(c));return uSunCol*uVis*(.13*exp(-th*th/4.)+.045*exp(-th/3.)+.011*exp(-th/11.));}`;
const DOME_F = /* glsl */`varying vec3 vD;uniform float uAt,uEc,uAc,uTm;${atmo.GLSL}${SKY_SAMPLE}${GLARE}
float R(float a){return 1./tan(radians(a+7.31/(a+4.4)))/60.;}
void main(){vec3 d=normalize(vD);vec3 dd=d;dd.y=max(d.y,0.);
 vec4 c=textureLod(uPano,panoUV(dd),0.);vec3 b=skyBase(dd);vec3 col=b*(1.-c.a)+c.rgb;
 float el=degrees(asin(d.y)),az=degrees(atan(d.x,-d.z)-uSunAz);
 // 해 원반: 굴절로 납작해지고, 수면 위 더운 공기층에 비친 상이 붙어 오메가(Ω) 모양이 된다
 float ea=uAc+(el-uEc)/${SUN_SCALE.toFixed(2)};float f=.075;float wob=.006*sin(ea*75.+uTm*.05)+.004*sin(ea*151.-uTm*.08);
 float eb=ea<f?2.*f-ea:ea;float et=eb-R(eb);float dx=(az+wob*exp(-ea*ea*6.)*2.)*cos(radians(el))/${SUN_SCALE.toFixed(2)};float dy=et-uAt;
 float rr=sqrt(dx*dx+dy*dy)/.2667;
 if(rr<1.15&&el>-.05){float fw=fwidth(rr);float m=1.-smoothstep(1.-fw,1.+fw,rr);
  vec3 T=sunTrans(.012,sin(radians(max(eb,.02))));float mx=max(T.r,1e-4);vec3 ch=T/mx;ch=pow(ch,vec3(.8));
  float mu=sqrt(max(0.,1.-min(rr*rr,1.)));vec3 ld=pow(vec3(mu),vec3(.35,.45,.6))*.75+.25;
  float cl=1.-c.a;cl=mix(.12,1.,cl*cl);
  col+=ch*ld*(7.+60.*T.g)*m*cl*(.35+.65*smoothstep(-.02,.12,ea));}
 col+=glare(d);
 float n=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
 gl_FragColor=vec4(col,1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 gl_FragColor.rgb+=(n-.5)/200.;}`;

export function createSky(renderer, scene, starBuf, size = [3072, 640]) {
  atmo.init();
  const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); quad.frustumCulled = false;
  const qs = new THREE.Scene(); qs.add(quad); const qc = new THREE.Camera();
  const rt = (w, h, o = {}) => new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false, ...o });
  const nt = rt(512, 512, { type: THREE.UnsignedByteType, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, minFilter: THREE.LinearMipmapLinearFilter, generateMipmaps: true });
  const lut = rt(128, 96), PW = size[0], PH = size[1];
  const pano = rt(PW, PH, { wrapS: THREE.RepeatWrapping, minFilter: THREE.LinearMipmapLinearFilter });
  const U = {
    uT: { value: atmo.texT }, uM: { value: atmo.texM }, uSky: { value: lut.texture }, uPano: { value: pano.texture }, uN: { value: nt.texture },
    uSunD: { value: new THREE.Vector3() }, uSunTrue: { value: new THREE.Vector3() }, uSunAz: { value: 0 }, uSunCol: { value: new THREE.Vector3() }, uVis: { value: 0 },
    uE: { value: 1 }, uUp: { value: atmo.env.up }, uEast: { value: atmo.env.east }, uTm: { value: 0 }, uSeed: { value: 0 }, uAl: { value: 1 }, uAt: { value: -10 }, uEc: { value: 0 }, uAc: { value: 0 },
  };
  const mk = (f, o) => new THREE.ShaderMaterial({ vertexShader: FS, fragmentShader: f, uniforms: U, depthTest: false, depthWrite: false, toneMapped: false, ...o });
  const mN = mk(NOISE), mL = mk(SKYLUT), mP = mk(PANO, { transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.ConstantAlphaFactor, blendDst: THREE.OneMinusConstantAlphaFactor, blendAlpha: 1 });
  const draw = (m, t, sc) => {
    const old = renderer.getRenderTarget(), xr = renderer.xr.enabled, ac = renderer.autoClear, sh = renderer.shadowMap.autoUpdate;
    renderer.xr.enabled = false; renderer.autoClear = false; renderer.shadowMap.autoUpdate = false;
    if (sc) { t.scissorTest = true; t.scissor.set(...sc); } else t.scissorTest = false;
    quad.material = m; renderer.setRenderTarget(t); renderer.render(qs, qc);
    renderer.setRenderTarget(old); renderer.xr.enabled = xr; renderer.autoClear = ac; renderer.shadowMap.autoUpdate = sh;
  };
  draw(mN, nt);

  const dome = new THREE.Mesh(new THREE.SphereGeometry(10, 48, 32), new THREE.ShaderMaterial({ vertexShader: DOME_V, fragmentShader: DOME_F, uniforms: U, side: THREE.BackSide, depthWrite: false }));
  dome.frustumCulled = false; dome.renderOrder = 50; scene.add(dome);

  // 별
  const S = new Float32Array(starBuf), n = S.length / 4, pos = new Float32Array(n * 3), dat = new Float32Array(n * 4);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('d', new THREE.BufferAttribute(dat, 4));
  const v = new THREE.Vector3();
  for (let i = 0; i < n; i++) {
    const t = Math.max(-0.3, Math.min(1.8, S[i * 4 + 3])), m = S[i * 4];
    const c = new THREE.Color().setRGB(1, 1, 1).lerp(t > 0.6 ? new THREE.Color(1, 0.62, 0.35) : new THREE.Color(0.55, 0.72, 1), Math.min(1, Math.abs(t - 0.6) / 1.1) * 0.8);
    dat.set([c.r, c.g, c.b, m], i * 4);
  }
  const stars = new THREE.Points(g, new THREE.ShaderMaterial({
    uniforms: { ...U, uPx: { value: 1 }, uClock: { value: 0 } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: /* glsl */`attribute vec4 d;uniform float uPx,uClock,uE;varying vec3 vC;${atmo.GLSL}${SKY_SAMPLE}
     void main(){vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position*10.,1.);gl_Position=p.xyww;gl_Position.z*=.9999994;
      float cl=textureLod(uPano,panoUV(position),0.).a;float ex=pow(clamp(position.y,.01,1.),.5);
      float f=pow(2.512,-d.w)*uE*4.2e-5*(1.-cl)*(1.-cl)*smoothstep(0.,.35,position.y+.05);
      f*=1.+.55*(1.-ex)*sin(uClock*(7.+fract(d.w*91.)*9.)+d.w*700.)+.12*sin(uClock*11.+d.w*300.);
      float s=clamp(1.5+1.5*log2(1.+f),1.6,7.);gl_PointSize=s*uPx;vC=d.rgb*f*(3.4/s);if(position.y<0.)gl_Position=vec4(2.,2.,2.,1.);}`,
    fragmentShader: 'varying vec3 vC;void main(){vec2 q=gl_PointCoord*2.-1.;float r=dot(q,q);gl_FragColor=vec4(vC*(exp(-r*5.)+.12*exp(-r*1.5))*smoothstep(1.,.6,r),1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}',
  })); stars.frustumCulled = false; stars.renderOrder = 51; scene.add(stars);

  // 금성(샛별)·화성·목성·달
  const orb = (f, px) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ uniforms: { ...U, uC: { value: new THREE.Vector3(1, 1, 1) }, uL: { value: new THREE.Vector3() }, uClock: stars.material.uniforms.uClock }, transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, vertexShader: 'varying vec2 vQ;varying vec3 vP;void main(){vQ=position.xy;vec3 w=mat3(modelMatrix)*position;vP=normalize(modelMatrix[3].xyz);vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(modelMatrix[3].xyz+w,1.);gl_Position=p.xyww;gl_Position.z*=.9999993;}', fragmentShader: `varying vec2 vQ;varying vec3 vP;uniform vec3 uC,uL;uniform float uE,uClock;uniform sampler2D uN;${atmo.GLSL}${SKY_SAMPLE}${f}` })); m.scale.setScalar(px); m.frustumCulled = false; m.renderOrder = 52; scene.add(m); return m; };
  const planetF = `void main(){float r=length(vQ);float cl=1.-textureLod(uPano,panoUV(vP),0.).a;float a=atan(vQ.y,vQ.x);
   float s=exp(-r*r*900.)*14.+exp(-r*26.)*1.6+exp(-r*7.)*.16*(1.+.6*cos(a*4.+.4)*exp(-r*5.));s*=1.+.05*sin(uClock*9.);
   gl_FragColor=vec4(uC*s*uE*cl*cl*smoothstep(1.,.5,r),0.);
   #include <tonemapping_fragment>
   #include <colorspace_fragment>
   gl_FragColor.a=0.;}`;
  const venus = orb(planetF, 0.55), mars = orb(planetF, 0.3), jup = orb(planetF, 0.42);
  venus.material.uniforms.uC.value.set(1, 0.97, 0.88).multiplyScalar(2.2e-3); mars.material.uniforms.uC.value.set(1, 0.55, 0.32).multiplyScalar(5e-5); jup.material.uniforms.uC.value.set(1, 0.93, 0.8).multiplyScalar(2.6e-4);
  const moon = orb(`void main(){float r=length(vQ)*5.;float cl=1.-textureLod(uPano,panoUV(vP),0.).a;vec3 o=vec3(0.);float al=0.;
   if(r<1.){vec3 n=vec3(vQ*5.,sqrt(1.-r*r));vec2 q=n.xy*.5/(1.+.35*n.z);float m=texture2D(uN,q*.55+.13).r,h=texture2D(uN,q*1.7+.4).g,h2=texture2D(uN,q*4.).b;
    float alb=mix(.5,1.,smoothstep(.42,.62,m))*(.82+.3*h)*(.9+.2*h2);float li=smoothstep(-.03,.22,dot(n,uL))*(.55+.45*max(dot(n,uL),0.));
    float aa=smoothstep(1.,.97,r);o=vec3(1.,.96,.88)*alb*(li*9e-3+3.5e-5)*uE*aa;al=aa*.0;}
   float g=length(vQ);o+=vec3(1.,.95,.85)*(exp(-max(g-.2,0.)*9.)*1.1e-4+exp(-max(g-.2,0.)*3.5)*3.e-5)*uE*smoothstep(1.,.5,g);
   gl_FragColor=vec4(o*cl*cl,al);
   #include <tonemapping_fragment>
   #include <colorspace_fragment>
   gl_FragColor.a=al;}`, 10 * Math.tan(0.26 * 2.2 * D) * 5);

  const TX = 12, TY = 4, order = []; for (let i = 0; i < TX * TY; i++) order.push((i * 29) % (TX * TY));
  let k = 0, lutT = 0, first = true;
  const st = { alt: -10, app: -10, disp: -10, vis: 0, dir: U.uSunD.value, trueDir: U.uSunTrue.value, light: new THREE.Vector3(), az: 118 };
  const inv = new THREE.Quaternion();
  const api = {
    U, lut, pano, state: st, env: atmo.env, dome, stars,
    setTime(ms, force) {
      const s = A.sun(ms); st.alt = s.alt; st.az = s.az;
      const app = s.alt + A.refrTrue(Math.max(s.alt, -1.9)); st.app = app;
      const kk = 2.6, e = app + (SUN_SCALE - 1) * kk * Math.tanh(app / kk); st.disp = e;
      A.dir(s.alt, s.az, st.trueDir); A.dir(e, s.az, st.dir); U.uSunAz.value = (s.az - A.SITE.heading) * D; U.uAt.value = s.alt; U.uEc.value = e; U.uAc.value = app;
      st.vis = THREE.MathUtils.smoothstep(app, -0.24, 0.30);
      if (force || performance.now() - lutT > 160) {
        lutT = performance.now(); atmo.update(st.trueDir, s.alt); U.uE.value = atmo.env.exposure; draw(mL, lut);
        const t = atmo.env.sunT, m = Math.max(t.x, 1e-4);
        U.uSunCol.value.set(1, Math.pow(t.y / m, 0.8), Math.pow(t.z / m, 0.8)).multiplyScalar(3.2 + 26 * t.y);
        st.light.copy(t).multiplyScalar(atmo.env.exposure * 0.62);
      }
      U.uVis.value = st.vis; U.uTm.value = ((ms / 1000) % 86400) - 79000;
      // 별과 달
      if (force || (k & 31) === 0) {
        for (let i = 0; i < n; i++) { const h = A.altAz(S[i * 4 + 1] * 15, S[i * 4 + 2], ms); A.dir(h.alt, h.az, v); pos[i * 3] = v.x; pos[i * 3 + 1] = v.y; pos[i * 3 + 2] = v.z; }
        g.attributes.position.needsUpdate = true;
        const mo = A.moon(ms); A.dir(mo.alt, mo.az, v); moon.position.copy(v).multiplyScalar(10); moon.lookAt(0, 0, 0);
        moon.updateMatrixWorld(); inv.copy(moon.quaternion).invert(); moon.material.uniforms.uL.value.copy(st.trueDir).applyQuaternion(inv);
        for (const [m, nm] of [[venus, 'venus'], [mars, 'mars'], [jup, 'jupiter']]) { const p = A.planet(nm, ms); A.dir(p.alt, p.az, v); m.position.copy(v).multiplyScalar(10); m.lookAt(0, 0, 0); m.visible = p.alt > 0; }
      }
    },
    renderClouds(full, tiles = 1) {
      const w = PW / TX, h = PH / TY; U.uSeed.value = (U.uSeed.value + 1.618) % 97;
      if (full || first) { mP.blendAlpha = 1; draw(mP, pano); for (let i = 1; i < 5; i++) { U.uSeed.value += 3.1; mP.blendAlpha = 1 / (i + 1); draw(mP, pano); } first = false; api.mips(); return; }
      mP.blendAlpha = 0.3;
      for (let i = 0; i < tiles; i++) { const q = order[k % order.length]; draw(mP, pano, [(q % TX) * w, ((q / TX) | 0) * h, w, h]); k++; if (k % order.length === 0) api.mips(); }
    },
    mips() { const gl = renderer.getContext(), t = renderer.properties.get(pano.texture).__webglTexture; if (t) { renderer.state.activeTexture(gl.TEXTURE0); renderer.state.bindTexture(gl.TEXTURE_2D, t); gl.generateMipmap(gl.TEXTURE_2D); renderer.state.unbindTexture(); } },
  };
  // 파노라마 밉맵 단계는 직접 만든다
  pano.texture.generateMipmaps = true; draw(mP, pano); pano.texture.generateMipmaps = false;
  stars.userData.px = stars.material.uniforms.uPx;
  return api;
}
