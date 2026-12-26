uniform sampler2DArray ta : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray tn : filter_linear_mipmap_anisotropic, repeat_enable;
global uniform sampler2D g_pal : filter_nearest, repeat_disable;
varying vec3 wp; varying vec3 wn; varying vec2 lu; varying vec2 bp; varying vec2 sh; varying flat vec4 op; varying flat vec4 ic; varying flat vec3 tint; varying flat vec2 size; varying flat float sback;
void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; tint = texelFetch(g_pal, ivec2(int(COLOR.a * 255.0 + 0.5), 0), 0).rgb * 2.0;
#ifdef STATIC
	wn = NORMAL; lu = UV2; op = vec4(0.0); ic = vec4(0.0); sh = vec2(0.0); bp = vec2(0.0); size = vec2(4.0, 3.6); sback = 1.0;
#else
	vec3 X = MODEL_MATRIX[0].xyz, Y = MODEL_MATRIX[1].xyz, Z = MODEL_MATRIX[2].xyz; float bw = INSTANCE_CUSTOM.w >= 2048.0 ? 2.6 : 4.0;
	wn = normalize(X * (NORMAL.x / dot(X, X)) + Y * (NORMAL.y / dot(Y, Y)) + Z * (NORMAL.z / dot(Z, Z))); ic = INSTANCE_CUSTOM; bp = vec2(VERTEX.x / bw, VERTEX.y / 3.6);
	lu = (floor(ic.xy + 0.5) * 4.0 + clamp(bp, vec2(0.01), vec2(0.99)) * 16.0) / LMS; op = CUSTOM0; size = vec2(length(X) * bw, length(Y) * 3.6);
	vec3 s = vec3(dot(SUN, X) / dot(X, X), dot(SUN, Y) / dot(Y, Y), dot(SUN, Z) / dot(Z, Z)); sback = s.z > 0.01 ? 1.0 : 0.0; sh = VERTEX.xy + s.xy * (max(-VERTEX.z, 0.0) / max(s.z, 0.01));
#endif
}
void fragment() {
	vec3 vd = wp - CAMERA_POSITION_WORLD; float dist = length(vd); vd /= dist; vec3 N = normalize(wn); vec4 L = lmap(lu); float sun = L.a; vec3 ind = L.rgb; vec3 c;
	if (op.y > op.x) { vec4 e = vec4(sh.x - op.x, op.y - sh.x, sh.y - op.z, op.w - sh.y); float m = min(min(e.x, e.y), min(e.z, e.w)); sun *= smoothstep(-0.012, 0.012, m) * sback; ind *= 0.72; }
	int la = int(COLOR.r * 255.0 + 0.5);
	if (la == 255) c = glass(N, vd, bp, size, int(ic.z + 0.5), int(COLOR.g * 255.0 + 0.5), mod(ic.w, 256.0), ind, sun, false);
	else {
		vec3 a = texture(ta, vec3(UV, float(la))).rgb; vec3 q = texture(tn, vec3(UV, float(la))).rgb; a = a * a * tint; float metal = la == 11 || la == 12 || la == 13 ? 0.45 : 0.0;
#ifdef STATIC
		if (N.y > 0.7) a *= 0.72 + 0.5 * texture(noise, wp.xz * 0.045).r;
		else a = stain(a, wp, N, 0.0);
#else
		a = stain(a, wp, N, bp.y > 0.9 ? 1.0 : 0.0);
#endif
		vec3 n = dist < 40.0 ? bump(N, wp, UV, q.xy * 2.0 - 1.0) : N; c = lit(a, metal, clamp(q.z, 0.25, 1.0), n, -vd, ind, sun, clamp(ind.g * 1.6, 0.05, 0.9));
	}
	ALBEDO = tonemap(haze(c, vd, dist));
}
