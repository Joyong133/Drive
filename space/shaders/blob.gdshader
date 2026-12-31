shader_type spatial;
render_mode unshaded,cull_disabled,depth_draw_never,blend_mix;
// 접지 그림자: 해 반대쪽으로 늘어나는 부드러운 타원. 기저 x=반지름, y=높이(지면 법선)
#include "land.gdshaderinc"
uniform sampler2D detail : filter_linear_mipmap,repeat_enable; uniform float strength=0.72; uniform float fade_d=95.0; uniform float air=0.0;
varying vec2 v_q; varying float v_a; varying vec2 v_s;
void vertex(){
	vec3 o=MODEL_MATRIX[3].xyz; float r=length(MODEL_MATRIX[0].xyz); float H=length(MODEL_MATRIX[1].xyz); vec3 up=MODEL_MATRIX[1].xyz/max(H,1e-4); float d=distance(CAMERA_POSITION_WORLD,o);
	float el=dot(u_sun,up); vec3 a=u_sun-up*el; a=length(a)>0.01?normalize(a):normalize(MODEL_MATRIX[0].xyz); vec3 b=cross(up,a); float L=min(H*length(u_sun-up*el)/max(el,0.12),3.2*H+r)*smoothstep(-0.02,0.12,el);
	float t=VERTEX.x*0.5+0.5; float k=smoothstep(fade_d,fade_d*0.6,d); vec3 w=o+(a*(r-(L+2.0*r)*t)+b*VERTEX.z*r+up*(0.05+0.02*r))*step(0.01,k); v_q=vec2(VERTEX.x,VERTEX.z); v_s=vec2((L+2.0*r)/(2.0*r),r); v_a=k*mix(0.55,1.0,smoothstep(0.0,0.2,el));
	POSITION=PROJECTION_MATRIX*VIEW_MATRIX*vec4(w,1.0); POSITION.z+=0.1*(0.06+0.008*d)/(d*d+0.05)*POSITION.w; }
void fragment(){ vec2 q=v_q; float x=(q.x*0.5+0.5)*2.0*v_s.x-1.0; float e=max(x-2.0*(v_s.x-1.0),-min(x,0.0)); float r=length(vec2(e,q.y)); float n=texture(detail,vec2(x,q.y)*v_s.y*0.11).r; float a=smoothstep(1.0,0.25,r+(n-0.5)*0.35)*(1.0-0.35*clamp(x/(2.0*v_s.x),0.0,1.0)); ALBEDO=vec3(0.0); ALPHA=clamp(a*v_a*strength,0.0,1.0); }
