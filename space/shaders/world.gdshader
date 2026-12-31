shader_type spatial;
// 바깥 세계 구조물(정거장, 기지, 함선): 구운 차폐 + 창문 빛 + 태양/헤드램프 + 선체 질감
render_mode unshaded,cull_back;
#include "land.gdshaderinc"
#include "boxmap.gdshaderinc"
uniform sampler2DArray hull : filter_linear_mipmap_anisotropic,repeat_enable;
uniform vec3 accent : source_color=vec3(0.95,0.5,0.15); uniform float glow=1.0; uniform float exposure=1.0;
varying vec3 v_p; varying vec3 v_n; varying vec3 v_w; varying vec4 v_b; varying float v_acc; varying flat vec2 v_l; varying flat float v_ph;
void vertex(){ v_p=VERTEX; v_n=NORMAL; v_w=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; v_b=vec4(CUSTOM0.rgb*CUSTOM0.rgb*4.0,CUSTOM0.a); v_acc=1.0-COLOR.a; v_l=UV2; COLOR.rgb=pow(COLOR.rgb,vec3(2.2)); v_ph=floor(VERTEX.x*0.07+VERTEX.z*0.11)*0.37; }
void fragment(){
	vec3 c=mix(COLOR.rgb,accent,step(0.5,v_acc)); float L=floor(v_l.x+0.5); vec3 cam=CAMERA_POSITION_WORLD; float d=distance(cam,v_w); vec3 dir=(v_w-cam)/d; vec3 o;
	if(L>101.5&&L<102.5) o=c*1.1*glow;
	else if(L>102.5&&L<103.5) o=c*(0.08+3.0*smoothstep(0.75,0.9,sin(u_t*3.0+v_ph*6.28)));
	else {
		mat3 M=mat3(MODEL_MATRIX); vec3 n=normalize(v_n); float ro=0.5; float me=0.0; float ao=1.0;
		if(L<8.5){ vec3 T,B; vec4 t=box_tex(hull,L,v_p,n,v_l.y,T,B); vec2 m=t.xy*2.0-1.0; n=normalize(n+T*m.x+B*m.y); ro=t.z; ao=t.w; c*=mix(1.0,ao*1.12,0.85); me=L==5.0?0.7:0.1; }
		else if(L>103.5){ vec2 q=(abs(n.y)>0.5?v_p.xz:(abs(n.x)>0.5?v_p.zy:v_p.xy))*vec2(1.25,1.25); vec2 g=abs(fract(q)-0.5); vec2 w=fwidth(q)+0.02; vec2 e=smoothstep(0.5-w-0.02,vec2(0.5),g); float k=1.0-clamp(max(w.x,w.y)*2.0,0.0,1.0); c=mix(c,vec3(0.55),max(e.x,e.y)*0.45*k+0.10*(1.0-k)); ro=0.14; me=0.3; }
		vec3 W=normalize(M*n); float nl=max(dot(W,u_sun),0.0); vec3 l=land_light(v_w,W); l-=u_amb.rgb*(0.65+0.35*W.y)*(1.0-v_b.a);
		vec3 h=normalize(u_sun-dir); float p=exp2(9.0-ro*8.0); float s=pow(max(dot(W,h),0.0),p)*(p+4.0)*0.05*step(0.001,nl)*nl; vec3 F=mix(vec3(0.05),c,me);
		float fr=pow(1.0-max(dot(W,-dir),0.0),5.0)*(1.0-ro)*0.6; o=c*(l+v_b.rgb*glow)*(1.0-me*0.4)+u_suncol.rgb*F*s*v_b.a+(u_amb.rgb*1.4)*(F+fr)*(0.6+0.4*W.y)*v_b.a;
	}
	ALBEDO=land_fog(o*exposure,d,dir);
}
