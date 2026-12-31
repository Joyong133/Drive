shader_type spatial;
render_mode unshaded,cull_back;
#include "land.gdshaderinc"
uniform sampler2DArray ra : filter_linear_mipmap_anisotropic,repeat_enable; uniform sampler2DArray rn : filter_linear_mipmap_anisotropic,repeat_enable;
uniform vec3 tint : source_color=vec3(0.5); uniform vec3 ground : source_color=vec3(0.5); uniform float dust=0.4; uniform float snow=0.0; uniform float gloss=0.0; uniform float fade_d=430.0; uniform vec2 range=vec2(0.0,1e9);
varying vec3 v_w; varying vec3 v_n; varying vec3 v_t; varying vec3 v_b; varying vec3 v_up; varying float v_h; varying flat vec2 v_l;
void vertex(){
	vec3 o=(MODEL_MATRIX*vec4(0,0,0,1)).xyz; float d=distance(CAMERA_POSITION_WORLD,o); float sc=length(MODEL_MATRIX[0].xyz); float fd=min(fade_d,60.0+sc*420.0); float s=smoothstep(fd,fd*0.8,d)*step(range.x,d)*step(d,range.y); v_h=VERTEX.y*sc; VERTEX*=s;
	v_w=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; v_n=mat3(MODEL_MATRIX)*NORMAL; v_t=mat3(MODEL_MATRIX)*TANGENT; v_b=mat3(MODEL_MATRIX)*BINORMAL; v_up=normalize(VIEW_MATRIX[0].xyz*0.0+vec3(0.0,1.0,0.0)); v_l=vec2(floor(UV2.x+0.5),0.80+0.4*fract(float(INSTANCE_ID)*0.618)); }
void fragment(){
	vec3 cam=CAMERA_POSITION_WORLD; float d=distance(cam,v_w); vec3 dir=(v_w-cam)/d; vec3 a=texture(ra,vec3(UV,v_l.x)).rgb; vec3 m=texture(rn,vec3(UV,v_l.x)).xyz; vec2 q=m.xy*2.0-1.0;
	vec3 n=normalize(v_n); n=normalize(n+(normalize(v_t)*q.x+normalize(v_b)*q.y)*1.25); vec3 c=a*a*4.0*tint*v_l.y; float up=n.y;
	c=mix(c,ground*(0.75+0.5*a.g),dust*smoothstep(0.55,0.95,up)); c=mix(ground*0.8,c,smoothstep(-0.02,0.28,v_h+a.r*0.12-0.05)); if(snow>0.0) c=mix(c,vec3(0.82,0.88,0.96),smoothstep(0.55,0.75,up+snow*0.25-0.2));
	vec3 o=c*land_light(v_w,n)*(0.35+0.65*m.z)*(0.55+0.45*smoothstep(-0.1,0.5,v_h)); if(gloss>0.0) o+=gloss*u_suncol.rgb*pow(max(dot(reflect(dir,n),u_sun),0.0),24.0)*0.5;
	ALBEDO=land_fog(o,d,dir); }
