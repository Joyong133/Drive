shader_type spatial;
// 떠다니는 해파리: 반투명 종 + 물결치는 촉수
render_mode unshaded,cull_disabled,depth_draw_never,blend_mix;
#include "land.gdshaderinc"
uniform vec3 c_back : source_color; uniform vec3 c_glow : source_color; uniform float ph=0.0;
varying vec3 v_n; varying vec3 v_w; varying vec4 v_c; varying vec3 v_p;
void vertex(){
	vec3 p=VERTEX; v_c=COLOR; float w=UV.x; float r=length(p.xz); float s=sin(ph*1.5); if(w<0.05){ p.xz*=1.0+0.10*s*smoothstep(0.1,0.7,r); p.y+=0.07*s*smoothstep(0.75,0.2,r); }
	p.x+=sin(ph*1.1-w*4.0+p.z*2.0)*0.22*w; p.z+=cos(ph*0.9-w*3.6+p.x*2.0)*0.22*w; v_p=VERTEX; VERTEX=p; v_n=normalize(mat3(MODEL_MATRIX)*NORMAL); v_w=(MODEL_MATRIX*vec4(p,1.0)).xyz;
}
void fragment(){
	vec3 n=normalize(v_n); vec3 cam=CAMERA_POSITION_WORLD; float d=distance(cam,v_w); vec3 dir=(v_w-cam)/d; float fr=1.0-abs(dot(n,dir)); vec3 l=land_light(v_w,n)*0.5+u_amb.rgb*0.5+u_suncol.rgb*0.25; float g=0.6+0.4*sin(ph*1.5-v_p.y*3.0); float a=mix(0.16,0.85,fr*fr); vec3 o=c_back*l+c_glow*(0.10+0.5*fr*fr*fr)*g;
	if(v_c.b>0.7){ o=c_glow*1.5*g; a=0.95; } else if(v_c.b>0.2){ o=c_back*l*0.7+c_glow*0.35*g; a=0.75; } else if(v_c.g>0.35){ o=mix(c_back,vec3(1.0),0.4)*l+c_glow*0.15; a=0.55; } else { float rb=abs(sin(atan(v_p.z,v_p.x)*12.0)); o+=c_glow*0.35*g*smoothstep(0.93,1.0,rb)*smoothstep(0.15,0.5,length(v_p.xz)); a=min(a+0.25*smoothstep(0.93,1.0,rb),1.0); }
	ALBEDO=land_fog(o,d,dir); ALPHA=a;
}
