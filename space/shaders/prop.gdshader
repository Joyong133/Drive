shader_type spatial;
render_mode unshaded,cull_disabled;
#include "land.gdshaderinc"
uniform float sway=0.0; uniform float glow=1.0; uniform float fade_d=500.0; varying vec3 v_w; varying vec3 v_n; varying vec4 v_c;
void vertex(){ // COLOR.a: 발광 (1=없음 0=최대)
	vec3 o=(MODEL_MATRIX*vec4(0,0,0,1)).xyz; float ph=dot(NORMAL,vec3(0.4))*0.0+float(INSTANCE_ID)*1.7; float b=sway*max(VERTEX.y,0.0)*0.045; VERTEX.x+=sin(u_t*1.3+ph)*b; VERTEX.z+=cos(u_t*1.05+ph*1.3)*b*0.7;
	float d=distance(CAMERA_POSITION_WORLD,o); VERTEX*=smoothstep(fade_d,fade_d*0.82,d);
	v_w=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; v_n=mat3(MODEL_MATRIX)*NORMAL; v_c=COLOR; }
void fragment(){ vec3 n=normalize(v_n); if(!FRONT_FACING) n=-n; vec3 cam=CAMERA_POSITION_WORLD; float d=distance(cam,v_w); vec3 dir=(v_w-cam)/d; vec3 c=v_c.rgb*v_c.rgb; vec3 back=u_suncol.rgb*max(-dot(n,u_sun),0.0)*0.35*sway; vec3 o=c*(land_light(v_w,n)+back); o+=c*(1.0-v_c.a)*glow*(1.6+0.4*sin(u_t*1.2+v_w.x*0.3)); ALBEDO=land_fog(o,d,dir); }
