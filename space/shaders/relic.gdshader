shader_type spatial;
// 코드 생성 구조물(유적, 난파선): 정점 색 + 돌/금속 질감. COLOR.a: 발광(1=없음)
render_mode unshaded,cull_disabled;
#include "land.gdshaderinc"
#include "boxmap.gdshaderinc"
uniform sampler2DArray ta : filter_linear_mipmap_anisotropic,repeat_enable; uniform sampler2DArray tn : filter_linear_mipmap_anisotropic,repeat_enable;
uniform float layer=7.0; uniform float metal=0.0; uniform float scale=0.22; uniform float glow=1.3; uniform float bump=1.1;
varying vec3 v_p; varying vec3 v_n; varying vec3 v_w; varying vec4 v_c;
void vertex(){ v_p=VERTEX; v_n=NORMAL; v_w=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; v_c=vec4(COLOR.rgb*COLOR.rgb,COLOR.a); }
void fragment(){
	vec3 n=normalize(v_n); if(!FRONT_FACING) n=-n; vec3 cam=CAMERA_POSITION_WORLD; float d=distance(cam,v_w); vec3 dir=(v_w-cam)/d; vec3 T,B; vec3 c=v_c.rgb*0.85+0.028; float ao; float ro=0.8;
	vec4 t=box_tex(tn,layer,v_p,n,scale,T,B); vec2 m=t.xy*2.0-1.0;
	if(metal>0.5){ ao=t.w; ro=t.z; c*=mix(1.0,ao*1.12,0.9); } else { vec3 a=box_tex(ta,layer,v_p,n,scale,T,B).rgb; ao=t.z; c*=a*a*4.0*mix(1.0,ao,0.8); }
	n=normalize(n+(T*m.x+B*m.y)*bump); vec3 W=normalize(mat3(MODEL_MATRIX)*n); float gr=0.45+0.55*smoothstep(-0.3,1.6,v_p.y); vec3 l=land_light(v_w,W)*mix(gr,1.0,max(dot(W,u_sun),0.0)*0.6);
	vec3 h=normalize(u_sun-dir); float s=pow(max(dot(W,h),0.0),exp2(8.0-ro*6.0))*(1.0-ro)*0.6; vec3 o=c*l+u_suncol.rgb*s*(0.1+metal*0.3); o+=v_c.rgb*(1.0-v_c.a)*glow*(1.6+0.4*sin(u_t*1.2+v_w.x*0.3)); ALBEDO=land_fog(o,d,dir);
}
