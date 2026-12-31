shader_type spatial;
render_mode unshaded,cull_disabled,blend_mix,depth_draw_always;
#include "land.gdshaderinc"
uniform sampler2D detail : filter_linear_mipmap_anisotropic,repeat_enable; uniform vec3 col : source_color; uniform float lava=0.0; uniform vec2 off; varying vec3 v_w; varying vec2 v_p; varying mat3 v_m;
void vertex(){ v_p=VERTEX.xz+off; float a=exp(-length(VERTEX.xz)*0.006)*(1.0-lava*0.7); VERTEX.y+=(sin(v_p.x*0.21+u_t*0.9)+sin(v_p.y*0.17+u_t*0.7)+sin((v_p.x+v_p.y)*0.09-u_t*0.6))*0.13*a; v_w=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; v_m=mat3(MODEL_MATRIX); }
void fragment(){
	vec3 cam=CAMERA_POSITION_WORLD; float d=distance(cam,v_w); vec3 dir=(v_w-cam)/d; vec4 a=texture(detail,v_p*0.05+u_t*vec2(0.012,0.007)); vec4 b=texture(detail,v_p*0.017-u_t*vec2(0.004,0.006));
	if(lava>0.5){ float k=smoothstep(0.35,0.62,b.r*0.6+a.r*0.4); vec3 c=mix(vec3(1.0,0.42,0.06)*1.5,vec3(0.07,0.03,0.025),k); ALBEDO=land_fog(c,d,dir); ALPHA=1.0; }
	else { vec3 n=normalize(v_m*vec3((a.r-0.5)*0.9+(b.g-0.5)*0.8,1.6+d*0.01,(a.g-0.5)*0.9+(b.r-0.5)*0.8)); float f=pow(1.0-max(dot(-dir,n),0.0),4.0); vec3 sky=u_fogcol.rgb+u_amb.rgb*0.4; vec3 c=col*(u_amb.rgb+u_suncol.rgb*(0.12+0.4*max(u_sun.y,0.0))); c=mix(c,sky,clamp(f*0.85+0.06,0.0,1.0)); c+=u_suncol.rgb*pow(max(dot(reflect(dir,n),u_sun),0.0),160.0)*2.2; float foam=smoothstep(0.66,0.76,a.a*0.6+b.a*0.4)*exp(-d*0.01); c+=foam*0.35*(u_suncol.rgb+u_amb.rgb); ALBEDO=land_fog(c,d,dir); ALPHA=clamp(0.72+f*0.3+d*0.004,0.0,0.99); }
}
