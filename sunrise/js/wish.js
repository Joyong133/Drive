// 소원: 한지에 쓰기 → 풍등에 담아 띄우기, 두 손 모아 빌기
import * as THREE from 'three';
const BRUSH = '"Nanum Brush Script","Gowun Batang",cursive', TXT = '"Gowun Batang",serif', TM = '#include <tonemapping_fragment>\n#include <colorspace_fragment>\n';
export class Panel {
  constructor(w, h, cw, ch) {
    this.c = document.createElement('canvas'); this.c.width = cw; this.c.height = ch; this.g = this.c.getContext('2d'); this.t = new THREE.CanvasTexture(this.c); this.t.colorSpace = THREE.SRGBColorSpace; this.t.anisotropy = 4; this.w = w; this.h = h;
    this.mesh = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: this.t, transparent: true, toneMapped: false, side: THREE.DoubleSide })); this.mesh.renderOrder = 120; this.mesh.userData.panel = this; this.buttons = []; this.hot = null; this.draw = () => {};
  }
  btn(x, y, w, h, label, act, o = {}) { const b = { x, y, w, h, label, act, ...o }; this.buttons.push(b); return b; }
  at(uv) { const x = uv.x * this.c.width, y = (1 - uv.y) * this.c.height; return { x, y, b: this.buttons.find((b) => x >= b.x && x <= b.x + b.w && y >= b.y && y <= b.y + b.h) || null }; }
  drawButtons(bg = '#fbf3e2', ink = '#33211d') { const g = this.g; for (const b of this.buttons) { g.fillStyle = b === this.hot ? '#e2542b' : b.fill || bg; g.beginPath(); g.roundRect(b.x, b.y, b.w, b.h, 16); g.fill(); g.fillStyle = b === this.hot || b.fill ? '#fff6e6' : ink; g.font = `${b.size || 34}px ${TXT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(typeof b.label === 'function' ? b.label() : b.label, b.x + b.w / 2, b.y + b.h / 2 + 2); } }
  redraw() { this.g.clearRect(0, 0, this.c.width, this.c.height); this.draw(this.g); this.t.needsUpdate = true; }
  setHot(b) { if (b !== this.hot) { this.hot = b; this.redraw(); return !!b; } return false; }
}
const PRESET = ['우리 가족 건강', '모두 행복하길', '시험 합격', '취업 성공', '좋은 인연', '돈 걱정 없는 해', '아프지 않기', '세계 평화'];
export function createWish(scene, sky, audio, h) { // h: { say, buzz, askKeyboard }
  const P = new Panel(1.06, 0.72, 1272, 864), PX = 40, PY = 40, PW = 620, PH = 784;
  const ink = document.createElement('canvas'); ink.width = PW; ink.height = PH; const ig = ink.getContext('2d'); let text = '', inked = false, last = null;
  const layout = (g, x, y, w, hh, s, max) => { // 붓글씨 줄바꿈
    let f = max; const wrap = () => { g.font = `${f}px ${BRUSH}`; const L = ['']; for (const wd of s.split(' ')) { const t = L[L.length - 1] ? L[L.length - 1] + ' ' + wd : wd; if (g.measureText(t).width <= w) L[L.length - 1] = t; else { let cur = L[L.length - 1] ? '' : L.pop() || ''; for (const ch of wd) { if (g.measureText(cur + ch).width > w) { L.push(cur); cur = ch; } else cur += ch; } L.push(cur); } } return L.filter(Boolean); }; let L = wrap(); while (L.length * f * 1.12 > hh && f > 30) { f -= 6; L = wrap(); }
    g.textAlign = 'center'; g.textBaseline = 'middle'; L.forEach((l, i) => g.fillText(l, x + w / 2, y + hh / 2 + (i - (L.length - 1) / 2) * f * 1.12)); };
  const fibers = document.createElement('canvas'); fibers.width = PW; fibers.height = PH; { const g = fibers.getContext('2d'); g.fillStyle = '#f7edd6'; g.fillRect(0, 0, PW, PH); for (let i = 0; i < 700; i++) { g.strokeStyle = `rgba(${150 + Math.random() * 60},${120 + Math.random() * 50},80,${Math.random() * 0.13})`; g.beginPath(); const x = Math.random() * PW, y = Math.random() * PH; g.moveTo(x, y); g.quadraticCurveTo(x + (Math.random() - .5) * 60, y + (Math.random() - .5) * 60, x + (Math.random() - .5) * 120, y + (Math.random() - .5) * 120); g.stroke(); } }
  P.draw = (g) => { g.fillStyle = 'rgba(34,20,26,.86)'; g.beginPath(); g.roundRect(0, 0, 1272, 864, 34); g.fill(); g.drawImage(fibers, PX, PY); g.drawImage(ink, PX, PY); g.fillStyle = '#231715'; if (text) layout(g, PX + 40, PY + 60, PW - 80, PH - 160, text, 150); else if (!inked) { g.fillStyle = 'rgba(80,50,40,.55)'; g.font = `62px ${BRUSH}`; g.textAlign = 'center'; g.fillText('여기에 손끝으로', PX + PW / 2, PY + 330); g.fillText('소원을 써 보세요', PX + PW / 2, PY + 400); } P.drawButtons(); };
  PRESET.forEach((s, i) => P.btn(700 + (i % 2) * 270, 40 + (i >> 1) * 96, 258, 82, s, () => { text = s; clearInk(); P.redraw(); }, { size: 30 }));
  const clearInk = () => { ig.clearRect(0, 0, PW, PH); inked = false; };
  P.btn(700, 442, 528, 90, '글자로 쓰기 (자판 · 음성)', () => h.askKeyboard(text, (v) => { text = v; P.redraw(); }));
  P.btn(700, 548, 258, 90, '지우기', () => { text = ''; clearInk(); P.redraw(); }); P.btn(970, 548, 258, 90, '닫기', () => api.close());
  P.btn(700, 668, 528, 156, '풍등에 담기', () => { if (!text && !inked) { h.say('소원을 먼저 적어 주세요'); return; } api.close(); makeLantern(); }, { fill: '#b8391f', size: 50 });
  P.mesh.visible = false; scene.add(P.mesh);
  const stroke = (x, y, pr) => { x -= PX; y -= PY; ig.strokeStyle = ig.fillStyle = 'rgba(26,16,16,.93)'; ig.lineCap = 'round'; const w = 9 + 15 * pr; if (last) { const d = Math.hypot(x - last.x, y - last.y); if (d < 1.5) return; const k = last.w + (Math.max(6, w - d * 0.12) - last.w) * 0.35; ig.lineWidth = k; ig.beginPath(); ig.moveTo(last.x, last.y); ig.lineTo(x, y); ig.stroke(); last = { x, y, w: k }; } else { ig.beginPath(); ig.arc(x, y, w * 0.4, 0, 7); ig.fill(); last = { x, y, w: w * 0.8 }; } inked = true; P.redraw(); };
  const inPaper = (x, y) => x > PX && x < PX + PW && y > PY && y < PY + PH;

  // ── 풍등 ──
  const prof = [[.2, 0], [.215, .02], [.24, .12], [.285, .3], [.31, .46], [.3, .6], [.24, .72], [.13, .785], [0, .8]].map(([a, b]) => new THREE.Vector2(a, b)), LG = new THREE.LatheGeometry(new THREE.SplineCurve(prof).getPoints(26), 44);
  const LV = 'varying vec3 vP,vN2,vV;void main(){vP=position;\n#ifdef USE_INSTANCING\nvec4 w=modelMatrix*instanceMatrix*vec4(position,1.);\n#else\nvec4 w=modelMatrix*vec4(position,1.);\n#endif\nvN2=normal;vV=cameraPosition-w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}';
  const uClock = { value: 0 }, uG = { value: 1 }, avg = { value: sky.env.avg }, sunL = { value: sky.state.light };
  const LF = (img) => `varying vec3 vP,vN2,vV;uniform float uClock,uG,uLit;uniform vec3 uAvg,uSunL;${img ? 'uniform sampler2D uW;' : ''}void main(){float a=atan(vP.x,vP.z);float rib=smoothstep(.985,1.,abs(cos(a*2.)))*.35;float fl=.9+.07*sin(uClock*11.+vP.y*4.)+.05*sin(uClock*23.);float y=vP.y/.8;
    vec3 g=mix(vec3(1.,.60,.20),vec3(1.,.27,.07),smoothstep(.0,.95,y))*(1.55*exp(-y*1.25)+.28)*fl*uLit*uG;vec3 c=(uAvg*.55+uSunL*.14)*vec3(1.,.9,.74)+g;c*=1.-rib;
    ${img ? 'float fa=abs(abs(a)-0.);float bk=step(1.5708,fa);float aa=bk>.5?(a>0.?a-PI2:a+PI2):a;vec2 u=vec2(aa/1.5+.5,(vP.y-.09)/.56);if(u.x>0.&&u.x<1.&&u.y>0.&&u.y<1.){float k=texture2D(uW,u).a;c*=1.-k*.93;}' : ''}
    if(!gl_FrontFacing)c*=1.25;gl_FragColor=vec4(c,1.);${'\n'}${TM}}`.replace(/PI2/g, '3.14159265');
  const flameM = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uClock, uG }, vertexShader: 'varying vec2 q;void main(){q=uv;vec4 c=modelViewMatrix*vec4(0.,.06,0.,1.);gl_Position=projectionMatrix*(c+vec4(position.x,position.y+.05,0.,0.));}', fragmentShader: 'varying vec2 q;uniform float uClock,uG;void main(){float x=(q.x-.5)*2.+sin(uClock*13.+q.y*6.)*.12*q.y;float b=smoothstep(mix(.55,.05,q.y),0.,abs(x))*smoothstep(1.,.3,q.y)*smoothstep(0.,.12,q.y);gl_FragColor=vec4(mix(vec3(1.,.25,.04),vec3(1.,.85,.5),b)*b*1.6,1.);}' });
  const haloM = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uG }, vertexShader: 'varying vec2 q;void main(){q=position.xy;vec4 c=modelViewMatrix*vec4(0.,.36,0.,1.);gl_Position=projectionMatrix*(c+vec4(position.xy*1.1,0.,0.));}', fragmentShader: 'varying vec2 q;uniform float uG;void main(){float d=length(q);gl_FragColor=vec4(vec3(1.,.42,.12)*exp(-d*d*9.)*.20*uG*smoothstep(1.,.6,d),1.);}' });
  const hoop = new THREE.MeshBasicMaterial({ color: 0x4a2a16 }), list = []; let cur = null;
  function makeLantern() {
    const c = document.createElement('canvas'); c.width = 512; c.height = 512; const g = c.getContext('2d'); if (inked) g.drawImage(ink, 0, 0, PW, PH, 256 - 200, 4, 400, 504); g.fillStyle = '#1a1010'; if (text) layout(g, 20, 10, 472, 480, text, 150);
    const t = new THREE.CanvasTexture(c); t.anisotropy = 4; const G = new THREE.Group(), uLit = { value: 0 };
    const b = new THREE.Mesh(LG, new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { uClock, uG, uLit, uW: { value: t }, uAvg: avg, uSunL: sunL }, vertexShader: LV, fragmentShader: LF(true) })); G.add(b); const r = new THREE.Mesh(new THREE.TorusGeometry(.2, .005, 6, 40).rotateX(Math.PI / 2), hoop); G.add(r); for (const k of [0, 1.5708]) { const w = new THREE.Mesh(new THREE.CylinderGeometry(.002, .002, .4, 4).rotateZ(Math.PI / 2).rotateY(k), hoop); G.add(w); }
    const f = new THREE.Mesh(new THREE.PlaneGeometry(.13, .2), flameM); f.renderOrder = 100; G.add(f); const ha = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), haloM); ha.renderOrder = 99; G.add(ha);
    h.front(G.position, 0.86, -0.82); G.userData = { b, uLit, st: 'wait', t: 0, v: new THREE.Vector3(), grab: null, off: new THREE.Vector3(), wish: text || '손으로 쓴 소원', tex: t }; b.userData.lantern = G; scene.add(G); list.push(G); cur = G; audio.whoosh(.3); audio.pluck(392, .2, .2); audio.pluck(587.3, .45, .2); h.say(h.vr() ? '풍등을 두 손으로 잡아 올렸다가 놓으면 날아가요' : '풍등을 누르면 하늘로 날아가요', 9);
    if (list.length > 10) { const o = list.shift(); scene.remove(o); o.userData.tex.dispose(); }
  }
  // 멀리서 함께 떠오르는 풍등들
  const NC = 70, cg = LG.clone(), CM = new THREE.InstancedMesh(new THREE.LatheGeometry(prof, 12), new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { uClock, uG, uLit: { value: 1 }, uAvg: avg, uSunL: sunL }, vertexShader: LV, fragmentShader: LF(false) }), NC); CM.frustumCulled = false; CM.visible = false; scene.add(CM); cg.dispose(); let cT = -1;
  const cs = Array.from({ length: NC }, (_, i) => { const a = (Math.random() * 2 - 1), n = Math.random(); return { x: a * (30 + 130 * n), z: -34 - 150 * n, d: 1 + Math.random() * 46, s: .9 + Math.random() * .5, w: .55 + Math.random() * .5, p: i }; }), m4 = new THREE.Matrix4(), qq = new THREE.Quaternion(), ee = new THREE.Euler(), sv = new THREE.Vector3(), pv = new THREE.Vector3();
  function release(G) { const u = G.userData; if (u.st === 'fly') return; u.st = 'fly'; u.t = 0; if (u.grab) u.v.copy(u.grab.vel || u.v).multiplyScalar(.5); u.grab = null; if (cT < 0) { cT = 0; CM.visible = true; } audio.whoosh(.35); [392, 440, 587.3, 659.3, 784].forEach((f, i) => audio.pluck(f, .15 + i * .22, .2)); h.say('소원이 하늘로 올라갑니다', 6); h.saved(u.wish); if (cur === G) cur = null; }

  // ── 두 손 모아 빌기 ──
  const NP = 260, pp = new Float32Array(NP * 3), pr = Array.from({ length: NP }, () => [Math.random(), Math.random(), Math.random()]), pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.BufferAttribute(pp, 3)); const uA = { value: 0 };
  const pts = new THREE.Points(pg, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uA }, vertexShader: 'void main(){vec4 m=viewMatrix*vec4(position,1.);gl_Position=projectionMatrix*m;gl_PointSize=clamp(13.*projectionMatrix[1][1]/max(-m.z,.25),2.,24.);}', fragmentShader: 'uniform float uA;void main(){vec2 q=gl_PointCoord*2.-1.;gl_FragColor=vec4(vec3(1.,.68,.28)*exp(-dot(q,q)*4.)*uA,1.);}' })); pts.frustumCulled = false; pts.renderOrder = 110; pts.visible = false; scene.add(pts);
  let pray = 0, burst = -1, cool = 0; const pc = new THREE.Vector3(), bc = new THREE.Vector3();
  const api = {
    panel: P, lanterns: list,
    open() { h.front(P.mesh.position, 0.78, -0.12); h.face(P.mesh); P.mesh.visible = true; document.fonts.load(`60px ${BRUSH}`, '소원').then(() => P.redraw()); P.redraw(); audio.pluck(587.3, 0, .2); },
    close() { P.mesh.visible = false; }, setText(s) { text = s; if (s) clearInk(); P.redraw(); }, get text() { return text; },
    // 판에 닿았을 때: down 순간이면 버튼, 누른 채 움직이면 글씨
    press(uv, down, pr2 = .5) { const q = P.at(uv); if (inPaper(q.x, q.y)) { if (text && down) { text = ''; } stroke(q.x, q.y, pr2); return true; } if (down && q.b) { audio.pluck(784, 0, .16); q.b.act(); return true; } return false; }, lift() { last = null; },
    hover(uv) { return P.setHot(uv ? P.at(uv).b : null); }, release, get waiting() { return cur; },
    update(t, dt, praying, center, E0) {
      uClock.value = t; uG.value = 0.42 + 0.58 * Math.min(1, Math.pow(E0 / 150, .5));
      for (const G of list) { const u = G.userData; u.t += dt; u.uLit.value += ((u.st === 'wait' ? .8 : 1) - u.uLit.value) * dt * 1.6;
        if (u.st === 'wait') { if (u.grab) { const k = Math.min(1, dt * 14); G.position.lerp(u.grab.target, k); u.t = 0; } else { G.position.y += Math.sin(t * 1.4) * .0006; if (u.t > 14) release(G); } G.rotation.z = Math.sin(t * .9) * .03; }
        else { const up = Math.min(1.05, .22 + u.t * .11), wz = -.55 * Math.min(1, u.t / 6) - Math.min(1.4, u.t * .02); u.v.y += (up - u.v.y) * dt * .9; u.v.x += (Math.sin(t * .37 + u.t * .1) * .25 - u.v.x) * dt * .6; u.v.z += (wz - u.v.z) * dt * .7; G.position.addScaledVector(u.v, dt); G.rotation.y += dt * .05 * Math.sin(t * .2); G.rotation.z = u.v.x * .16 + Math.sin(t * .8) * .035; G.rotation.x = u.v.z * .07; } }
      if (cT >= 0) { cT += dt; cs.forEach((c, i) => { const a = Math.max(0, cT - c.d); pv.set(c.x + Math.sin(a * .11 + c.p) * 3, -6.5 + a * c.w, c.z - a * .35); ee.set(0, i, Math.sin(t + i) * .05); const s = a > 0 ? c.s * Math.min(1, a) : 0; m4.compose(pv, qq.setFromEuler(ee), sv.setScalar(s)); CM.setMatrixAt(i, m4); if (a > 260) c.d = cT + Math.random() * 30; }); CM.instanceMatrix.needsUpdate = true; }
      cool -= dt; if (praying && cool <= 0 && burst < 0) { if (pray === 0) { audio.hush(true); h.say(sky.state.vis > .3 ? '떠오르는 해를 보며 소원을 빌어 보세요' : '두 손을 모으고 소원을 빌어 보세요', 5); } pray += dt / 4; pc.copy(center); h.buzz(.08 + pray * .25, 40); if (pray >= 1) { burst = 0; pray = 0; cool = 5; bc.copy(pc); audio.hush(false); audio.bell(.75); h.buzz(.9, 500); h.say('새해 소원이 해에게 닿았어요', 7); h.prayed(); } } else if (pray > 0) { pray = Math.max(0, pray - dt * .7); if (!pray) audio.hush(false); }
      if (burst >= 0) { burst += dt; if (burst > 6) burst = -1; } pts.visible = pray > 0 || burst >= 0;
      if (pts.visible) { const d = sky.state.dir; for (let i = 0; i < NP; i++) { const [a, b, c] = pr[i]; if (burst >= 0) { const e = burst * (1.2 + c * 2.4), sp = .15 + burst * .55; pp[i * 3] = bc.x + Math.cos(a * 6.28 + burst * 1.5) * sp * b + d.x * e * e; pp[i * 3 + 1] = bc.y + burst * (.35 + b * .5) + Math.sin(a * 6.28 + burst) * sp * .4 * b + d.y * e * e; pp[i * 3 + 2] = bc.z + Math.sin(a * 6.28 + burst * 1.5) * sp * b * .5 + d.z * e * e; } else { const u = (b + t * (.25 + .2 * c)) % 1, R = .5 * (1 - u) ** 1.5 * (.5 + c), an = a * 6.28 + u * 5; pp[i * 3] = pc.x + Math.cos(an) * R; pp[i * 3 + 1] = pc.y + (a - .5) * R + .03; pp[i * 3 + 2] = pc.z + Math.sin(an) * R; } } pg.attributes.position.needsUpdate = true; uA.value = burst >= 0 ? Math.max(0, 1 - burst / 6) * 1.1 : pray * .9; }
    },
  };
  return api;
}
