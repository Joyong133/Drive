shader_type spatial;
// 소행성: 모델 굴곡 + 가까이서 보이는 두 단계 암석 질감
render_mode unshaded,cull_back;
#include "land.gdshaderinc"
#include "boxmap.gdshaderinc"
uniform sampler2DArray ta : filter_linear_mipmap_anisotropic,repeat_enable; uniform sampler2DArray tn : filter_linear_mipmap_anisotropic,repeat_enable;
varying vec3 v_p; varying vec3 v_n; varying vec3 v_w; varying vec4 v_c; varying flat float v_s;
void vertex(){ v_p=VERTEX; v_n=NORMAL; v_w=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; v_s=length(MODEL_MATRIX[0].xyz); float h=fract(float(INSTANCE_ID)*0.618); v_c=vec4(pow(COLOR.rgb,vec3(2.2))*mix(vec3(0.75,0.78,0.85),vec3(1.25,1.08,0.9),h),CUSTOM0.a); }
void fragment(){
	vec3 n=normalize(v_n); vec3 cam=CAMERA_POSITION_WORLD; float d=distance(cam,v_w); vec3 dir=(v_w-cam)/d; vec3 T,B; float k=1.6; float k2=v_s*0.11;
	vec3 a=box_tex(ta,7.0,v_p,n,k,T,B).rgb; vec4 t=box_tex(tn,7.0,v_p,n,k,T,B); vec3 c=v_c.rgb*a*a*4.0; vec3 m=(T*(t.x*2.0-1.0)+B*(t.y*2.0-1.0)); float ao=t.z;
	float f=1.0-smoothstep(150.0,700.0,d); if(f>0.01){ vec3 a2=box_tex(ta,3.0,v_p,n,k2,T,B).rgb; vec4 t2=box_tex(tn,5.0,v_p,n,k2,T,B); c*=mix(vec3(1.0),a2*a2*4.0,f*0.8); m+=(T*(t2.x*2.0-1.0)+B*(t2.y*2.0-1.0))*f; ao*=mix(1.0,t2.z,f); }
	n=normalize(n+m*1.2); vec3 W=normalize(mat3(MODEL_MATRIX)*n); vec3 l=land_light(v_w,W); ALBEDO=land_fog(c*l*mix(1.0,ao,0.7)*(0.45+0.55*v_c.a),d,dir);
}
