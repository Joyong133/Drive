void vertex() {
	vec3 X = MODEL_MATRIX[0].xyz, Y = MODEL_MATRIX[1].xyz, Z = MODEL_MATRIX[2].xyz; float sx = length(X), sy = length(Y), sz = length(Z); ex = X / sx; ez = Z / sz; int row = 0; vec3 v = VERTEX; lu = UV2; ib = vec4(0.0); ia = vec4(0.0);
	int l = int(COLOR.r * 255.0 + 0.5), f = int(COLOR.g * 255.0 + 0.5), pi = int(COLOR.a * 255.0 + 0.5); op = vec4(COLOR.b * 255.0, 0.0, 0.0, 0.0);
#ifdef CORR
	wp = (MODEL_MATRIX * vec4(v, 1.0)).xyz; wn = NORMAL; row = int(COLOR.b * 255.0 + 0.5); ib = CUSTOM0; lp = vec3(CUSTOM0.x, v.y, 0.0);
#else
	vec4 ic = INSTANCE_CUSTOM;
#ifdef PROP
	wp = (MODEL_MATRIX * vec4(v, 1.0)).xyz; ia = ic; row = int(ic.z + 0.5); lp = v;
#elif defined(LEAF)
	wp = (MODEL_MATRIX * vec4(v, 1.0)).xyz; ia = ic; row = int(ic.x + 0.5) & 15; lp = v;
#elif defined(PANEL)
	bool u0 = ic.w < -0.5, u1 = ic.y < -0.5; ic.w = abs(ic.w); ic.y = abs(ic.y);          // 계단실 창이 층을 관통하면 층 높이의 걸레받이, 커튼 박스, 창턱을 숨긴다
	if (ic.w > 1023.5 && (int(ic.z + 0.5) & 15) != 15 && (l == 14 && v.z < -0.299 && (v.y < 0.1 || v.y > 3.57) || u0 && l == 17 || u1 && l == 0 && NORMAL.y < -0.5)) { v.y = 0.0; v.z = -0.28; }
	wp = (MODEL_MATRIX * vec4(v, 1.0)).xyz; ia = ic; int z = int(ic.z + 0.5); row = (z >> 4) & 15; op.y = float(z & 15); f = 1; lp = vec3(v.x * sx, v.y * sy, -v.z);
	if ((z & 15) != 15) { float q = QS[z >> 8]; bool neg = ic.x > 1023.5, nom = ic.y > 1023.5; float du = nom ? (abs(sz - 1.0) > 0.003 ? q * sx * sz : q) : q * sx; lu = vec2(ic.x - (neg ? 1024.0 : 0.0) + (neg ? -1.0 : 1.0) * v.x * du, nom ? ic.y - 1024.0 : ic.y + v.y * q * sy) / 1024.0; ib = vec4(nom ? (ic.w > 1023.5 ? 2.0 : 1.0) : 0.0, q / 1024.0, 2.7 + 2.16 * (sy - 1.0), sy); }          // ib: 높이를 라이트맵에 맞추는 법(1 방, 2 계단), 밀도, 천장 높이, 세로 배율
#else
	vec2 K = CUSTOM0.xy; float hy = zmode > 0.5 ? v.y * sy : v.y < 2.2 ? v.y : 2.2 + (v.y - 2.2) * (sy * 2.7 - 2.2) / 0.5;
	wp = MODEL_MATRIX[3].xyz + ex * (K.x * sx + v.x - K.x) + ez * (-K.y * sz + v.z + K.y) + vec3(0.0, hy, 0.0); ia = ic; row = int(ic.x + 0.5) & 15;
	lp = vec3(K.x + (v.x - K.x) / sx, hy, K.y + (-v.z - K.y) / sz); ib = vec4(sx, sy, sz, 0.0);
#endif
	wn = ex * NORMAL.x + vec3(0.0, NORMAL.y, 0.0) + ez * NORMAL.z;
#endif
	vec4 p = texelFetch(g_pal, ivec2(pi, row), 0); int ov = int(p.a * 255.0 + 0.5); tint = p.rgb * 2.0; lf = ivec2(ov > 0 && l < 100 ? ov - 1 : l, f);
	VERTEX = (VIEW_MATRIX * vec4(wp, 1.0)).xyz; NORMAL = (VIEW_MATRIX * vec4(wn, 0.0)).xyz;
}
void fragment() {
	vec3 vd = wp - CAMERA_POSITION_WORLD; float dist = length(vd); vd /= dist; vec3 N = normalize(wn); int l = lf.x, f = lf.y; vec3 c; float lampon = 1.0, sky = 1.0, sun = 0.0; vec2 L = vec2(0.15, 0.05); float refl = 0.0; vec3 rc = vec3(0.0);
#ifdef INNER
	lampon = ia.w; int sq = int(ia.y + 0.5); sun = float(sq & 15) / 15.0; sky = float((sq >> 4) & 63) / 63.0 * 1.4;
#endif
#ifdef PANEL
	{ int sq = int(ia.w + 0.5); sun = float(sq & 15) / 15.0; sky = float((sq >> 4) & 63) / 63.0 * 1.4; }
#endif
	if (f == 2) { c = LAMPC * 5.0 * mix(0.05, 1.0, lampon); }
	else {
		vec3 a; float rough = 0.6, metal = 0.0; vec3 n = N; float ao = 1.0;
		if (l >= 100) {
			if (f == 7 && l == 108) a = sign_tex(UV, int(op.x + 0.5), int(ia.y + 0.5));
			else if (f == 7 && l == 109) { int k = int(ia.y + 0.5) / 100; a = texture(da, vec3((float(k % 8) + UV.x) / 8.0, 0.5 + (float(k / 8) + 1.0 - UV.y) / 4.0, 9.0)).rgb; a *= a; }
			else { a = texture(da, vec3(UV.x, 1.0 - UV.y, float(l - 100))).rgb; a = a * a * (f == 3 ? vec3(1.0) : tint); }
		} else {
			a = surf(UV, l).rgb * tint; vec2 u = UV / SZ[l]; vec3 q = dist < 9.0 ? texture(tn, vec3(u, float(l))).rgb : textureLod(tn, vec3(u, float(l)), 3.0).rgb; rough = clamp(q.z, 0.08, 1.0); if (l == 0 || l == 8 || l == 18) rough = 1.0 - (1.0 - rough) * 0.2; metal = l == 13 ? 0.75 : 0.0; if (dist < 9.0) n = bump(N, wp, u, (q.xy * 2.0 - 1.0) * (l == 14 || l == 13 ? 0.3 : 1.0));
			if (N.y > 0.9) { float rs = textureLod(tn, vec3(u, float(l)), 5.0).z; if (l == 0 || l == 8 || l == 18) rs = 1.0 - (1.0 - rs) * 0.2; rough = clamp(mix(rs, rough, 0.15), 0.08, 1.0); n = normalize(mix(N, n, 0.4)); }      // 바닥 광택은 고르게(얼룩 방지)
		}
		a = min(a, vec3(0.92));
		// ---- 빛
		vec3 dsun = vec3(0.0);
#ifdef CORR
		if (ib.w > 2.5 && ib.w < 3.5) { L = lmpage(lu, ib.x); sky = ib.y; }
		else { float hz = sqrt(max(1.0 - N.y * N.y, 0.0)); bool en = ib.w > 0.5 && ib.w < 1.5; float lat = lu.x; vec3 k = vec3(en ? hz * sign(fract(lat) < 0.5 ? 1.0 : -1.0) : 0.0, en ? 0.0 : -hz * sign(lu.y), N.y); L.x = corrlamp(lat, max(ib.y, 1.0), lu.y, lp.y, ib.z, k) + 0.085 + 0.03 * (1.0 - abs(N.y)); L.y = lp.x; }
#elif defined(FRONT)
		{ int w = int(ia.w + 0.5); int wl = int(ia.x + 0.5) >> 4; L.y = float(wl) / 62.0 * 0.8; if ((w >> 6) >= 31) L.x = float(w & 63) / 63.0 * 0.62; else { float p = 3.2 + float(w & 63) / 63.0 * 1.6, hw = 0.8 + float(w >> 6) / 30.0 * 1.6; vec3 ln = vec3(dot(n, ex), -dot(n, ez), n.y); L.x = corrlamp(ia.z + lp.x * ib.x / p, p, hw + lp.z * ib.z, lp.y, ib.y * 2.7, vec3(ln.x, ln.y, ln.z)) + 0.10; } }
#elif defined(PANEL)
		{ float dep = -lp.z; // 안쪽으로 들어온 깊이
			if (int(op.y + 0.5) == 15) { float x = ia.x; bool neg = x > 15.5; if (neg) x -= 16.0; bool en = x > 7.5; if (en) x -= 8.0; int w = int(ia.y + 0.5); float p = 3.2 + float(w & 63) / 63.0 * 1.6, hw = 0.8 + float(w >> 6) / 30.0 * 1.6; float ni = -dot(n, ez); vec3 k; if (en) L.x = corrlamp(0.0, p, 0.2, lp.y, 2.6, vec3(abs(ni), 0.0, n.y)) * 0.7 + 0.10; else L.x = corrlamp(x + (neg ? -1.0 : 1.0) * lp.x / p, p, hw, lp.y, 2.6, vec3(0.0, -abs(ni), n.y)) + 0.10; L.y = 0.03; }
			else { vec2 u = lu; if (ib.x > 0.5) { float h = lp.y; h = ib.x > 1.5 ? h / ib.w : h < 2.2 ? h : min(2.2 + (h - 2.2) * 0.5 / max(ib.z - 2.2, 0.02), 2.7); u.y += h * ib.y; } L = lmpage(u, op.y); } }
#elif defined(PROP)
		L = lu * ia.xy; sky = 1.0;
#elif defined(LEAF)
		bool cab = ia.y > 0.5; bool lfd = ia.y > 1.5; L = lfd ? vec2(0.36, 0.0) : cab ? vec2(lu.x + lu.y * ia.w * 0.32, 0.0) : ia.zw; if (lfd) lampon = 0.62; vec3 cp = lfd ? vec3(ia.z * (0.475 * (1.0 + 0.95 * ia.w) - lp.x), lp.y, -0.04) : lp; float cs = lfd ? -ia.z : 1.0;
#else
		if (f == 0) { L = lmpage(lu, op.x); } else L = lu;
#endif
#ifdef CORR
		if (ib.w < 0.5 || ib.w > 1.5) { float e = abs(N.y) > 0.5 ? 1.35 - abs(lu.y) : 9.0; ao = abs(N.y) > 0.5 ? 1.0 - 0.30 * exp(-max(e, 0.0) * 5.0) : 1.0 - 0.34 * exp(-lp.y * 5.0) - 0.22 * exp(-max(ib.z - lp.y, 0.0) * 6.0); if (ib.w > 2.5 && ib.w < 3.5) ao = 1.0; }
#endif
#ifdef FRONT
		ao = 1.0 - 0.34 * exp(-lp.y * 5.0) - 0.22 * exp(-max(ib.y * 2.7 - lp.y, 0.0) * 6.0);
#endif
		vec3 ind = (LAMPC * (L.x * lampon) + WINC * (L.y * sky)) * ao;
#ifdef INNER
		{ // 창으로 들어온 햇빛: 자국 + 튕긴 빛
			int zz = int(ia.z + 0.5); float D = float(zz & 127) / 8.0, W = float(zz >> 7) * 4.0; vec3 s = vec3(dot(SUN, ex), SUN.y, -dot(SUN, ez)); 
			if (sun > 0.02 && s.z > 0.04 && zz > 0) { ind += vec3(1.25, 1.02, 0.78) * (L.y * sun * s.z * 1.3); float t = (D - 0.14 - lp.z) * ib.z / s.z; vec2 h = vec2(lp.x * ib.x + s.x * t, lp.y + s.y * t); float hh = lp.y + s.y * t; if (h.y < 3.3 && t > 0.0) { float bx = h.x / ib.x; if (bx > 0.0 && bx < W) { int ws = ((int(ia.x + 0.5) >> 4) & 31) + 32 * (int(ia.y + 0.5) >> 10); vec2 q = vec2(mod(bx, 4.0), hh); float b = 0.012 + t * 0.006; float m = max(hole(q, WHOLE[ws * 2], b), hole(q, WHOLE[ws * 2 + 1], b)); float cen = (WHOLE[ws * 2].x + WHOLE[ws * 2].y) * 0.5; m *= smoothstep(0.02, 0.02 + b * 2.0, abs(q.x - cen)); dsun = SUNL * (0.82 * m * sun * max(dot(n, SUN), 0.0)); } } }
		}
#endif
#ifdef PANEL
		{ float r = 1.0 - abs(dot(N, ez)); if (r > 0.5 && -lp.z < 0.31 && lp.z < 0.0) { ind += WINC * (0.30 * sky); } float fs = dot(SUN, ez); if (sun > 0.02 && fs > 0.03) { ind += vec3(1.25, 1.02, 0.78) * (L.y * sun * fs * 1.3); if (r > 0.5) dsun = SUNL * (0.7 * sun * max(dot(n, SUN), 0.0)) * smoothstep(0.0, 0.05, N.y + 0.2); } }
#endif
		if (f == 3) { c = a * 1.15 + ind * 0.02; }
#ifdef LEAF
		else if (cab && f == 6) c = cabrefl(cp, vec3(dot(reflect(vd, N), ex), reflect(vd, N).y, dot(reflect(vd, N), ez)), ia.w, vec2(0.006), 0.004) * vec3(0.86, 0.88, 0.87);
		else if (cab && l == 13) {                          // 헤어라인 스테인리스: 세로결, 가로로 퍼진 반사
			vec3 r = reflect(vd, N); vec3 rl = vec3(cs * dot(r, ex), r.y, cs * dot(r, ez)); float st = texture(ta, vec3(UV.x * 1.7, UV.y * 0.035, 13.0)).g - texture(ta, vec3(UV.x * 0.21, UV.y * 0.02, 13.0)).g; float nv = clamp(-dot(N, vd), 0.0, 1.0);
			vec3 al = min(tint, vec3(1.0)) * 0.58; vec3 F = al + (1.0 - al) * 0.6 * pow(1.0 - nv, 5.0); vec2 bl = abs(dot(N, ex)) > 0.5 ? vec2(0.22, 0.75) : vec2(0.75, 0.22);
			c = F * (ind * 0.17 + cabrefl(cp, rl, ia.w, bl, 0.30) * 0.62) * (1.0 + st * 1.8); if (lfd) c *= 0.30 + 0.70 * smoothstep(0.001, 0.004, abs(lp.x - 0.475));
		}
#endif
		else {
			vec3 v = -vd; float nv = max(dot(n, v), 0.0); vec3 f0 = mix(vec3(0.04), a, metal); vec2 e = envbrdf(rough, nv); vec3 r = reflect(vd, n); vec3 avg = ind * mix(0.75, 0.45 + 0.75 * smoothstep(-0.6, 0.9, r.y), 0.6);
#ifdef INNER
			float gl = smoothstep(0.64, 0.40, rough); if (N.y > 0.9 && gl > 0.0 && r.y > 0.02 && f == 0 && ia.z > 0.5) { // 바닥에 비친 등과 창(칸 배열을 아는 방만)
				vec3 av0 = avg;				float D = float(int(ia.z + 0.5) & 127) / 8.0; float t = (ib.y * 2.7 - lp.y) / r.y; vec3 rl = vec3(dot(r, ex) / ib.x, r.y, -dot(r, ez) / ib.z); float tw = rl.z > 0.001 ? (D - 0.2 - lp.z) / rl.z : 1e3; float b = 0.04 + rough * rough * min(t, tw) * 0.55;
				if (tw < t) { vec2 q = vec2(mod(lp.x + rl.x * tw, 4.0), lp.y + rl.y * tw); avg = mix(avg, WINC * (1.9 * sky), hole(q, vec4(0.4, 3.6, 0.9, 2.68 - b), b)); }
				else { vec2 q = vec2(lp.x + rl.x * t, lp.z + rl.z * t); float m = max(boxblur(vec2(mod(q.x, 4.0) - 2.0, q.y - D * 0.28), vec2(0.6, 0.15), b), boxblur(vec2(mod(q.x, 4.0) - 2.0, q.y - D * 0.72), vec2(0.6, 0.15), b)); avg += LAMPC * (5.0 * lampon * m * min(1.0, 0.15 / b)); }
				avg = mix(av0, avg, gl);
			}
#endif
#ifdef CORR
			float gl = smoothstep(0.64, 0.40, rough); if (N.y > 0.9 && gl > 0.0 && r.y > 0.01 && ib.w > 3.5) { // 복도 바닥 반사
				vec3 av0 = avg;				float ln = mod(ib.w - 4.0, 256.0); float fl = floor((ib.w - 4.0) / 256.0); float p = ib.y; float s0 = UV.x; vec2 ds = vec2(dFdx(s0), dFdy(s0)); vec3 dx = dFdx(wp), dy = dFdy(wp); vec2 tt = vec2(dFdx(lu.y), dFdy(lu.y)); float dt = dx.x * dy.z - dx.z * dy.x; vec2 rs = vec2((dy.z * r.x - dy.x * r.z), (-dx.z * r.x + dx.x * r.z)) / (abs(dt) < 1e-12 ? 1e-12 : dt); float vs = dot(ds, rs), vt = dot(tt, rs); 
				float t = (ib.z - lp.y) / r.y; float hw = 1.25; float tw = abs(vt) > 1e-3 ? (hw * sign(vt) - lu.y) / vt : 1e3; float te = vs > 0.0 ? (ln - s0) / vs : -s0 / min(vs, -1e-4); float b = 0.03 + rough * rough * min(min(t, tw), te) * 0.45;
				if (t < tw && t < te) { vec2 q = vec2((fract((s0 + vs * t) / p) - 0.5) * p, lu.y + vt * t); avg += LAMPC * (5.0 * boxblur(q, vec2(0.6, 0.15), b) * min(1.0, 0.15 / b)); }
				else if (te < tw) { bool w = vs > 0.0 ? fl > 1.5 : mod(fl, 2.0) > 0.5; if (w) avg = mix(avg, WINC * 2.2, hole(vec2(lu.y + vt * te, lp.y + r.y * te), vec4(-0.85, 0.85, 0.85, 2.68 - b), b)); }
				avg = mix(av0, avg, gl);
			}
#endif
			vec3 sp = (f0 * e.x + e.y) * avg * 1.1; c = a * (1.0 - metal) * (ind + dsun) + sp + f0 * dsun * sunspec(n, v, max(rough, 0.25)) * 0.8;
		}
	}
	ALBEDO = tonemap(c);
}
