shader_type spatial;
// 외계 동물: 다리/목/날개를 정점 셰이더로 움직임. COLOR r=등 g=무늬 b=재질, UV=(목,꼬리), UV2=(다리,무릎), CUSTOM0=(다리 비중,,,차폐)
render_mode unshaded,cull_disabled;
#include "land.gdshaderinc"
uniform sampler2D detail : filter_linear_mipmap,repeat_enable;
uniform vec3 c_back : source_color; uniform vec3 c_belly : source_color; uniform vec3 c_mark : source_color; uniform vec3 c_glow : source_color; uniform vec3 c_horn : source_color=vec3(0.30,0.26,0.22); uniform float mark=1.0; uniform float fur=0.0;
uniform float ph=0.0; uniform float gait=0.0; uniform float hop=0.0; uniform float nod=0.0; uniform float turn=0.0; uniform float flap=0.3;
uniform vec4 pf=vec4(0.0,-0.4,-0.6,-0.4); uniform vec4 pb=vec4(0.0,0.4,-0.6,0.5); uniform vec2 pn=vec2(0.12,-0.5);
varying vec3 v_p; varying vec3 v_n; varying vec3 v_w; varying vec4 v_c; varying float v_ao;
vec2 rot(vec2 v,float a){ float c=cos(a); float s=sin(a); return vec2(c*v.x-s*v.y,s*v.x+c*v.y); }
void vertex(){
	v_p=VERTEX; vec3 p=VERTEX; vec3 n=NORMAL; float id=floor(UV2.x+0.5); float w=CUSTOM0.x; v_c=COLOR; v_ao=CUSTOM0.a;
	if(id>0.5&&id<4.5){
		bool hind=id>2.5; float side=mod(id+1.0,2.0); float f=ph*2.0+mix(PI*(hind?1.0-side:side),(hind?2.2:0.0)+side*0.35,hop); vec4 q=hind?pb:pf; float a=sin(f)*mix(0.42,0.85,hop)*gait; float k=max(cos(f),0.0)*0.95*gait*(hind?0.55:-1.0)*UV2.y;
		vec2 y=rot(p.yz-q.zw,k)+q.zw; p.yz=rot(y-q.xy,a*w)+q.xy; n.yz=rot(n.yz,k+a*w); p.y+=max(cos(f),0.0)*0.06*gait*w*(1.0-hop);
	} else if(id>8.5&&id<9.5){ float x=abs(p.x); float s=sin(ph*2.4-x*1.3); float h=flap*w*(0.45+w); p.y+=s*h; p.x*=1.0-0.10*w*w*(1.0-s)*flap*2.0; n=normalize(n+vec3(-sign(p.x)*cos(ph*2.4-x*1.3)*flap*0.8*w,0.0,0.0)); }
	else if(id>9.5){ float i=floor((id-10.0)*0.5); float sd=mod(id,2.0)*2.0-1.0; float f=ph*4.0+i*PI+(sd>0.0?PI:0.0); vec3 q=vec3(sd*0.2,-0.02,-0.3+0.3*i); float a=cos(f)*0.32*gait*w*sd; vec3 d=p-q; d.xz=rot(d.xz,a); n.xz=rot(n.xz,a); d.xy=rot(d.xy,max(-sin(f),0.0)*0.28*gait*sd*w); p=d+q; }
	if(UV.x>0.001){ float a=nod*UV.x; p.yz=rot(p.yz-pn,a)+pn; n.yz=rot(n.yz,a); float t=turn*UV.x; p.xz=rot(p.xz-vec2(0.0,pn.y),t)+vec2(0.0,pn.y); n.xz=rot(n.xz,t); }
	if(UV.y>0.001){ p.x+=sin(ph*1.4-UV.y*2.5)*0.16*UV.y; p.y+=sin(ph*0.9-UV.y*2.0)*0.06*UV.y; }
	VERTEX=p; NORMAL=n; v_n=normalize(mat3(MODEL_MATRIX)*n); v_w=(MODEL_MATRIX*vec4(p,1.0)).xyz;
}
void fragment(){
	vec3 n=normalize(v_n); vec3 cam=CAMERA_POSITION_WORLD; float d=distance(cam,v_w); vec3 dir=(v_w-cam)/d; if(dot(n,dir)>0.25) n=-n; vec3 an=abs(v_p); float b=v_c.b; vec3 o;
	if(b>0.8) o=c_glow*(1.1+0.5*sin(u_t*1.7+v_p.z*4.0));
	else {
		vec2 u=vec2(v_p.z+v_p.x*0.35,v_p.y+v_p.x*0.6); vec2 s=mix(vec2(1.3,1.3),vec2(1.6,0.5),fur); float t1=texture(detail,u*s).r; float t2=texture(detail,u*s*4.3+0.37).r; float k=smoothstep(0.35,0.65,v_c.g+(t1-0.5)*0.5)*mark;
		vec3 c=mix(c_belly,c_back,smoothstep(0.1,0.9,v_c.r+(t1-0.5)*0.4)); c=mix(c,c_mark,k); c*=mix(0.62,1.38,mix(t1,t2,0.6)); float gl=0.10; float sh=14.0;
		if(b>0.5){ c=vec3(0.006); gl=1.4; sh=90.0; } else if(b>0.2){ c=c_horn*mix(0.7,1.3,t2); gl=0.25; sh=26.0; }
		vec3 l=land_light(v_w,n); vec3 h=normalize(u_sun-dir); float sp=pow(max(dot(n,h),0.0),sh)*gl; float rim=pow(1.0-max(dot(n,-dir),0.0),3.0); o=c*l*mix(0.35,1.0,v_ao)+u_suncol.rgb*sp+u_amb.rgb*rim*(0.10+0.18*fur+gl*0.3)*v_ao; if(b>0.5&&b<0.8) o+=u_amb.rgb*0.25*smoothstep(0.2,0.9,n.y);
	}
	ALBEDO=land_fog(o,d,dir);
}
