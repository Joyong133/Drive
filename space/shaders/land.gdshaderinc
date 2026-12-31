global uniform vec3 u_sun; global uniform vec4 u_suncol : source_color; global uniform vec4 u_fogcol : source_color; global uniform float u_fog; global uniform vec4 u_amb : source_color;
global uniform vec3 u_lamp_pos; global uniform vec3 u_lamp_dir; global uniform float u_lamp; global uniform float u_t;
// w: 월드 위치, n: 월드 법선 -> 태양 + 하늘빛 + 헤드램프
vec3 land_light(vec3 w,vec3 n){
	vec3 l=u_amb.rgb*(0.65+0.35*n.y)+u_suncol.rgb*max(dot(n,u_sun),0.0);
	vec3 q=w-u_lamp_pos; float d=length(q); q/=max(d,0.01); float s=smoothstep(0.80,0.97,dot(q,u_lamp_dir)); l+=vec3(1.0,0.96,0.88)*u_lamp*(s*3.2+0.06)*(0.35+0.65*max(dot(n,-q),0.0))/(1.0+d*d*0.006); return l;
}
vec3 land_fog(vec3 c,float d,vec3 dir){ float f=1.0-exp(-d*u_fog); vec3 fc=u_fogcol.rgb*(1.0+0.6*pow(max(dot(dir,u_sun),0.0),8.0)); return mix(c,fc,f); }
