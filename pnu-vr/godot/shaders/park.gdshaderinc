// 넉넉한터 지하주차장의 빛. 등은 격자로 매달려 있어서 바닥과 차에 비치는 등을 식으로 구한다. 수치는 blender/park.py, parkbake.py 와 같다
const vec2 PA0 = vec2(232.7, -129.8); const vec2 PUA = vec2(-0.32129, -0.94698); const vec2 PVB = vec2(0.94698, -0.32129);        // 운동장 좌표: a 남쪽, b 동쪽
const float PZH = 29.30; const float PHC = 3.75; const vec3 PLC = vec3(0.97, 1.0, 0.95); const vec2 PL0 = vec2(11.375, 102.9);              // 바닥 높이, 천장까지, 등 빛깔, 격자의 기준(간격 4.05 x 8.1 m)
uniform sampler2D pl : filter_linear_mipmap, repeat_disable;                      // 바닥 빛(제곱근 / 2)
uniform sampler2D pc : filter_linear_mipmap, repeat_disable;                      // 천장 빛
vec2 pab(vec2 xz) { vec2 d = vec2(xz.x, -xz.y) - PA0; return vec2(dot(d, PUA), dot(d, PVB)); }
vec2 puv(vec2 ab) { return (ab - vec2(-14.0, 17.0)) / 104.0; }
float pfloor(vec2 ab) { float s = texture(pl, puv(ab)).g; return s * s * 2.0; }
float pceil(vec2 ab) { float s = texture(pc, puv(ab)).g; return s * s * 2.0; }
// p 에서 r 쪽으로 비치는 것: 위로 가면 등과 천장, 아래로 가면 바닥. k: 번짐(거칠기)
vec3 parkenv(vec3 p, vec3 r, float k) {
	if (r.y < 0.02) return vec3(0.075, 0.085, 0.078);
	// 등보다 높이 있는 배관과 보에는 등이 비치지 않는다(below)
	float h = PZH + 2.90 - p.y; float below = step(0.03, h); h = max(h, 0.03); float t = h / r.y; vec2 q = pab(p.xz + r.xz * t); vec2 e = q - PL0; e -= vec2(4.05, 8.1) * floor(e / vec2(4.05, 8.1) + 0.5);
	float w = k * t / max(r.y, 0.05); float w2 = k * t; vec2 u = vec2(dot(r.xz * vec2(1.0, -1.0), PUA), dot(r.xz * vec2(1.0, -1.0), PVB)); float g = length(u) + 1e-4; u /= g;
	float al = abs(u.x) * w + abs(u.y) * w2, bl = abs(u.y) * w + abs(u.x) * w2;               // 등 그림자가 보는 방향으로 길게 번진다
	float x = smoothstep(0.62 + al, 0.62 - min(al, 0.55), abs(e.x)) , y = smoothstep(0.045 + bl, 0.045 - min(bl, 0.04), abs(e.y)); float en = 0.62 * 0.045 / ((0.62 + 0.5 * al) * (0.045 + 0.5 * bl));
	vec2 c = pab(p.xz + r.xz * (max(PZH + PHC - p.y, 0.0) / r.y)); return PLC * (x * y * en * 11.0 * exp(-t * 0.012) * below) + vec3(0.40, 0.42, 0.42) * pceil(c);
}
