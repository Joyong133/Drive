shader_type spatial;
// 채취물. COLOR rgb=색 a=1-물들임 / UV=(광택,투과) / UV2=(발광,재질) / CUSTOM0=(u,v,-,차폐)
// 재질: 0 기본 1 나이테 2 수정 3 돌 4 잎 5 조개 6 나무껍질 7 젤리 8 유리병 9 꽃잎
render_mode unshaded,cull_disabled;
#include "land.gdshaderinc"
uniform sampler2D detail : filter_linear_mipmap,repeat_enable;
uniform vec3 tint : source_color=vec3(1.0); uniform vec3 glowc : source_color=vec3(0.45,0.9,1.0); uniform float inn=0.0; uniform float hot=0.0;
uniform vec3 pull=vec3(0.0); uniform float wind=0.0; uniform float gsz=1.0; uniform float glint=0.0;
varying vec3 v_p; varying vec3 v_n; varying vec3 v_w; varying vec4 v_c; varying vec4 v_k; varying vec3 v_uv;
void vertex(){
	v_p=VERTEX; v_c=COLOR; v_k=vec4(UV,UV2); v_uv=vec3(CUSTOM0.xy*CUSTOM0.xy*4.0*0.25,CUSTOM0.a); v_uv.xy=CUSTOM0.xy;
	vec3 o=MODEL_MATRIX[3].xyz; float h=max(VERTEX.y,0.0); float q=h*h*6.0; VERTEX+=pull*q; VERTEX.xz+=vec2(sin(u_t*1.7+o.x*3.0+o.z),cos(u_t*1.4+o.z*3.0))*wind*q*0.35;
	v_n=normalize(mat3(MODEL_MATRIX)*NORMAL); v_w=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz;
}
float line(float x,float w){ float f=fwidth(x)+1e-5; float d=abs(fract(x-0.5)-0.5); return (1.0-smoothstep(w-f,w+f,d))*clamp(0.35/f,0.0,1.0); }
void fragment(){
	vec3 n=normalize(v_n); vec3 cam=CAMERA_POSITION_WORLD; float d=distance(cam,v_w); vec3 dir=(v_w-cam)/d; if(dot(n,dir)>0.0) n=-n;
	float ty=floor(v_k.w+0.5); float gl=v_k.x; float tr=v_k.y; float em=v_k.z; float ao=v_uv.z; vec3 c=v_c.rgb*v_c.rgb; float ti=1.0-v_c.a; c=mix(c,c*tint*1.35,ti); vec3 gc=mix(vec3(1.0),glowc,0.75);
	vec2 dp=vec2(v_p.x+v_p.z*0.7,v_p.y+v_p.z*0.45); float t1=texture(detail,dp*9.0).r; float t2=texture(detail,dp*31.0+0.3).r;
	c*=mix(1.0,0.72+0.56*mix(t1,t2,0.5),0.75);
	if(ty==4.0){ float m=abs(v_uv.y-0.5)*2.0; float ve=line(v_uv.x*9.0-m*1.6,0.045)*step(0.05,m); float mid=1.0-smoothstep(0.03,0.09,m); c*=1.0+0.55*mid+0.32*ve; c*=1.0-0.22*smoothstep(0.75,1.0,m); gl*=0.6+0.8*t2; }
	else if(ty==9.0){ float s=sin(v_uv.y*52.0+t1*3.0); c*=1.0+0.09*s*(1.0-v_uv.x*0.5); c=mix(c*vec3(1.0,0.93,0.72),c,smoothstep(0.0,0.35,v_uv.x)); }
	else if(ty==1.0){ float r=v_uv.x*11.0+0.55*(t1-0.5)+0.10*sin(v_uv.y*18.85); float g=0.5+0.5*cos(r*6.2832); c*=mix(1.06,0.60,pow(g,3.0)*clamp(0.6/(fwidth(r)+0.2),0.0,1.0)); c=mix(c*vec3(0.80,0.62,0.48),c,smoothstep(0.02,0.35,v_uv.x)); float cr=line(v_uv.y*7.0+0.02*sin(v_uv.x*30.0),0.012)*smoothstep(0.1,0.3,v_uv.x)*step(0.5,texture(detail,vec2(floor(v_uv.y*7.0+0.5)*0.17,0.4)).r); c*=1.0-0.55*cr; if(v_uv.x>0.93) c*=vec3(0.45,0.38,0.34); }
	else if(ty==6.0){ float b=texture(detail,vec2(v_uv.x*1.6,v_uv.y*5.0)).r; float b2=texture(detail,vec2(v_uv.x*5.0,v_uv.y*17.0)).r; c*=0.45+1.15*b*b2+0.35*b; n=normalize(n+(vec3(b2,b,1.0-b2)-0.5)*0.7); float lm=smoothstep(0.62,0.72,t1); c=mix(c,vec3(0.10,0.15,0.05),lm*0.35); }
	else if(ty==3.0){ n=normalize(n+(vec3(t2,t1,1.0-t2)-0.5)*0.55*(1.0-gl)); gl*=0.4+0.9*t2; }
	else if(ty==5.0){ float g=line(v_uv.x*13.0+t1*0.4,0.10); c*=1.0-0.20*g; gl*=0.8+0.3*t1; }
	vec3 l=land_light(v_w,n); vec3 sun=u_suncol.rgb; vec3 am=u_amb.rgb; vec3 L=u_sun;
	if(inn>0.5){ L=normalize(vec3(0.2,1.0,0.25)); sun=vec3(0.75,0.73,0.70); am=vec3(0.32,0.33,0.36); l=am*(0.65+0.35*n.y)+sun*(0.25+0.75*max(dot(n,L),0.0)); }
	if(ty==4.0) l+=am*0.45+sun*0.16; // 잎은 얇아서 그늘도 밝다
	vec3 h=normalize(L-dir); vec3 rf=reflect(dir,n); float nv=max(-dot(n,dir),0.0); float fr=pow(1.0-nv,4.0); vec3 env=am*(0.9+0.7*rf.y)+(inn>0.5?vec3(0.5)*smoothstep(0.85,0.95,rf.y):u_fogcol.rgb*0.5*(1.0-abs(rf.y)));
	float ns=max(dot(n,h),0.0); vec3 sp=sun*(pow(ns,14.0+gl*110.0)*gl*(0.5+gl*1.1)+pow(ns,9.0)*0.05)*smoothstep(-0.05,0.1,dot(n,L));
	vec3 back=sun*(max(-dot(n,L),0.0)*0.55+pow(max(dot(dir,L),0.0),4.0)*0.8)*tr; vec3 o;
	if(ty==2.0){ // 수정/얼음: 안쪽 굴절 흉내
		vec3 q=refract(dir,n,0.72); float in1=texture(detail,vec2(q.x+v_p.x*7.0,q.y+v_p.y*5.0)).r; float in2=0.5+0.5*sin(dot(q,vec3(9.0,13.0,7.0))+v_p.y*30.0); vec3 deep=c*(am*1.1+sun*(0.18+0.75*pow(max(dot(q,L),0.0),3.0)))*(0.35+1.1*in1*in2+0.35*tr); float fc=0.62+0.75*pow(0.5+0.5*dot(n,normalize(L+vec3(0.3,0.6,0.1))),2.0); o=mix(c*l*0.75,deep*1.55,tr)*fc*mix(0.45,1.0,ao)+mix(c,vec3(1.0),0.35)*env*(0.16+1.1*fr)*gl+sp*1.8+c*gc*em*(1.2+1.6*in2*(1.0-v_uv.x));
	} else if(ty==7.0){ // 젤리 열매: 속이 비치는 씨
		vec3 q=refract(dir,n,0.75); float core=smoothstep(0.90,0.985,nv-0.05*sin(atan(n.z,n.x)*3.0+v_uv.x)); float th=pow(nv,1.5); vec3 body=c*(am*1.1+sun*(0.30*max(dot(n,L),0.0)+0.25)); float focus=pow(max(dot(-q,-L)*0.5+0.5,0.0),6.0); o=mix(body*1.35,body*vec3(0.55,0.42,0.50),th*0.6)+c*sun*focus*0.9; o=mix(o,c*c*0.16+0.01,core*0.8); o=o*mix(0.6,1.0,ao)+env*(0.06+0.9*fr)+sp*1.8+c*gc*em*2.0; o+=am*0.35*smoothstep(0.55,0.62,rf.y)*smoothstep(0.72,0.66,rf.y);
	} else if(ty==8.0){ // 시료병: 아래는 내용물, 위는 빈 유리
		float lv=0.61+0.012*sin(v_p.x*200.0+u_t*2.0); float f=step(v_uv.x,lv); vec3 fill=tint*(0.55+0.75*t2)*(am+sun*(0.25+0.6*max(dot(n,L),0.0))); vec3 gls=(am*0.35+u_fogcol.rgb*0.10+c*0.02); o=mix(gls,fill,f)+vec3(1.0)*am*0.6*line((v_uv.x-lv)*1.0+0.5+0.5,0.008); o+=env*(0.10+1.1*fr)+sp*2.2;
	} else o=c*(l*mix(0.30,1.0,ao)+back*mix(0.5,1.0,ao))+env*fr*(0.12+gl*0.75)*mix(0.4,1.0,ao)+sp*mix(0.3,1.0,ao)+env*gl*gl*0.10;
	o+=mix(c,vec3(1.0),0.25)*gc*em*(1.5+0.45*sin(u_t*1.6+v_w.x*2.0))*(ty==2.0||ty==7.0?0.0:1.0);
	if(glint>0.0){ float w=fract(v_w.x*0.045+v_w.z*0.06+v_w.y*0.5-u_t*0.21); o+=vec3(1.0,0.97,0.86)*glint*(0.22+0.60*pow(1.0-nv,1.5))*smoothstep(0.86,0.94,w)*(1.0-smoothstep(0.94,1.0,w))*(0.35+0.65*max(am.g*2.0,0.4)); } // 스쳐 가는 반짝임
	if(hot>0.001){ float s=pow(1.0-nv,2.0); o+=vec3(0.35,0.95,1.0)*(0.10+0.9*s)*hot*(0.75+0.25*sin(u_t*6.0)); }
	ALBEDO=inn>0.5?land_tone(o):land_fog(o,d,dir);
}
