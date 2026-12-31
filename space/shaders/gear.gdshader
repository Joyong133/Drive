shader_type spatial;
// 장갑(관절 16개 스키닝)과 손에 든 공구. CUSTOM0 = 뼈a/255, 뼈b/255, b의 비중, 차폐
render_mode cull_back,ambient_light_disabled;
#include "boxmap.gdshaderinc"
uniform sampler2DArray hull : filter_linear_mipmap_anisotropic,repeat_enable; uniform vec3 accent : source_color=vec3(0.95,0.5,0.15); uniform bool skin=false; uniform float side=1.0; uniform vec4 b[48];
uniform vec3 fill : source_color=vec3(0.78,0.77,0.75); uniform float inn=1.0; global uniform vec4 u_amb : source_color;
varying vec3 v_p; varying vec3 v_n; varying mat3 v_m; varying vec4 v_c; varying float v_ao; varying vec2 v_t; varying flat vec2 v_l;
void vertex(){
	v_p=VERTEX; v_n=NORMAL; v_c=vec4(pow(COLOR.rgb,vec3(2.2)),1.0-COLOR.a); v_ao=CUSTOM0.a; v_l=UV2; v_t=UV; mat3 R=mat3(1.0);
	if(skin){ int i=int(CUSTOM0.x*255.0+0.5)*3; int j=int(CUSTOM0.y*255.0+0.5)*3; vec4 r0=mix(b[i],b[j],CUSTOM0.z); vec4 r1=mix(b[i+1],b[j+1],CUSTOM0.z); vec4 r2=mix(b[i+2],b[j+2],CUSTOM0.z); vec4 p=vec4(VERTEX,1.0); VERTEX=vec3(dot(r0,p),dot(r1,p),dot(r2,p)); R=transpose(mat3(r0.xyz,r1.xyz,r2.xyz)); NORMAL=normalize(R*NORMAL); }
	v_m=mat3(MODEL_MATRIX)*R;
}
void fragment(){
	float L=floor(v_l.x+0.5); vec3 c=mix(v_c.rgb,accent,step(0.5,v_c.a));
	if(L>101.5){ ALBEDO=vec3(0.0); ROUGHNESS=1.0; SPECULAR=0.0; EMISSION=c*1.4; }
	else {
		vec3 n=normalize(v_n); float ro=0.45; float k=v_l.y;
		if(L>29.5){ // 장갑: 부위별 색을 화소마다 계산 (경계가 매끈하다)
			vec3 q=vec3(v_p.x*side,v_p.yz); float w=fwidth(q.z)+0.0003; float cuff=smoothstep(0.0700-w,0.0700+w,q.z); float dk=max(smoothstep(0.24,0.30,v_t.y)*(1.0-cuff),smoothstep(2.45,2.50,v_t.x)); vec2 jd=abs(vec2(v_t.x-1.0,v_t.x-2.0)); float band=smoothstep(0.13,0.10,min(jd.x,jd.y*0.8))*step(-0.5,v_t.x); float seam=smoothstep(0.03,0.012,abs(abs(min(jd.x,jd.y*0.8))-0.06))*step(-0.5,v_t.x);
			vec2 pl=abs(q.xz-vec2(-0.001,0.0045))-vec2(0.0215,0.0275); float plate=smoothstep(0.0006,-0.0006,max(max(pl.x,pl.y),0.0172-q.y)); float ka=9.0; ka=min(ka,length((q-vec3(-0.026,0.0125,-0.029))/vec3(0.0088,0.0062,0.0092))); ka=min(ka,length((q-vec3(-0.003,0.0155,-0.033))/vec3(0.0088,0.0062,0.0092))); ka=min(ka,length((q-vec3(0.018,0.0125,-0.027))/vec3(0.0088,0.0062,0.0092))); ka=min(ka,length((q-vec3(0.037,0.0075,-0.019))/vec3(0.0088,0.0062,0.0092))); float kn=smoothstep(1.06,0.98,ka);
			float r1=smoothstep(0.0045+w,0.0045-w,abs(q.z-0.0805)); float r2=smoothstep(0.0050+w,0.0050-w,abs(q.z-0.0975)); float r3=smoothstep(0.1135-w,0.1135+w,q.z); float ins=step(0.104,q.z)*smoothstep(0.0405,0.0395,length(q.xy+vec2(0.0,0.002)));
			vec3 g=vec3(0.018,0.019,0.023); c=mix(c,vec3(0.06,0.062,0.072),band); c=mix(c,g,dk); c=mix(c,c*0.35,seam*(1.0-dk)); c=mix(c,vec3(0.075,0.08,0.095),plate); c=mix(c,accent,max(kn,r2*cuff)); c=mix(c,g,max(r1,r3)*cuff); c=mix(c,vec3(0.030,0.031,0.036),ins); L=dk+kn+plate>0.5?4.0:3.0; k=L==4.0?24.0:(band>0.5?30.0:14.0);
		}
		if(L<8.5){ vec3 T,B; vec4 t=box_tex(hull,L,v_p,n,k,T,B); vec2 m=t.xy*2.0-1.0; float d=1.0-smoothstep(0.5,1.6,length(VERTEX)); n=normalize(n+(T*m.x+B*m.y)*(0.35+0.45*d)); ro=t.z; c*=mix(1.0,t.w*1.12,0.8); }
		vec3 W=normalize(v_m*n); NORMAL=normalize(mat3(VIEW_MATRIX)*W); float f=pow(1.0-clamp(dot(NORMAL,normalize(VIEW)),0.0,1.0),4.0); vec3 l=(fill*inn*(0.60+0.40*W.y)+u_amb.rgb*(1.0-0.8*inn)*(0.65+0.35*W.y))*v_ao; ALBEDO=c; ROUGHNESS=ro; SPECULAR=0.45; METALLIC=0.0; EMISSION=c*l+l*(0.02+0.18*f*(1.0-ro)); AO=v_ao; AO_LIGHT_AFFECT=0.35;
	}
}
