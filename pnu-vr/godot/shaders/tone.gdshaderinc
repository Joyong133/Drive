// 공통: 조명 상수, 톤매핑, 대기 원근, 노멀맵, 반사. 색은 전부 선형, 라이트맵 단위는 E/pi.
const vec3 SUN = vec3(0.464817, 0.719340, 0.516232);
const vec3 SUNL = vec3(2.05, 1.9065, 1.681);
const vec3 SKYL = vec3(0.3666, 0.4253, 0.5882);
const vec3 HAZE = vec3(0.42, 0.50, 0.63);
global uniform float g_exposure;
// 엔진(Compatibility)은 ALBEDO 를 sRGB 로 보므로 톤매핑 뒤 sRGB 로 인코딩해서 내보낸다.
vec3 tonemap(vec3 c) {
	c *= g_exposure; float l = dot(c, vec3(0.2126, 0.7152, 0.0722)); c = mix(c * (1.0 + 0.85 * exp(-5.0 * l)), vec3(l), clamp(l * 0.055 - 0.04, 0.0, 0.35));      // 어두운 쪽을 들어 올린다(그늘에 적응한 눈)
	c = clamp((c * (2.51 * c + 0.03)) / (c * (2.43 * c + 0.59) + 0.14), 0.0, 1.0); vec3 q = sqrt(c); vec3 q2 = sqrt(q); return clamp(0.585122381 * q + 0.783140355 * q2 - 0.368262736 * sqrt(q2), 0.0, 1.0);
}
