shader_type spatial;
// 선체/객실/라운지: 구운 간접광(CUSTOM0) + 상자 매핑 질감(hull.webp) + 태양 그림자 + 천장등 반사
render_mode cull_back,ambient_light_disabled;
uniform sampler2DArray hull : filter_linear_mipmap_anisotropic,repeat_enable;
uniform vec3 accent : source_color=vec3(0.95,0.5,0.15);
uniform float lamp=1.0; uniform float lampc=1.0;       // 객실 / 조종실 조명
uniform float split=0.6;                                // 조종실 경계 z
uniform vec4 strip=vec4(2.13,0.80,0.04,99.0);           // 천장등: 높이, x, 반폭, 가운데 줄 숨김
uniform vec2 strip_z=vec2(0.86,5.0);
uniform float gloss=1.0;
global uniform vec4 u_amb : source_color; global uniform vec4 u_suncol : source_color;
varying vec3 v_p; varying vec3 v_n; varying vec3 v_v; varying vec3 v_b; varying float v_s; varying float v_acc; varying float v_in; varying flat vec2 v_l;
void vertex(){
	v_p=VERTEX; v_n=NORMAL; v_v=VERTEX-(inverse(MODEL_MATRIX)*vec4(CAMERA_POSITION_WORLD,1.0)).xyz; v_l=UV2; v_s=CUSTOM0.a; v_acc=1.0-COLOR.a; v_in=1.0-v_s;
	v_b=CUSTOM0.rgb*CUSTOM0.rgb*4.0*(VERTEX.z<split?lampc:lamp); COLOR.rgb=pow(COLOR.rgb,vec3(2.2));
}
void fragment(){
	vec3 c=mix(COLOR.rgb,accent,step(0.5,v_acc)); float L=floor(v_l.x+0.5);
	if(L>101.5){ ALBEDO=vec3(0.0); ROUGHNESS=1.0; SPECULAR=0.0; EMISSION=c*1.35*(v_p.z<split?max(lampc,0.35):max(lamp,0.35)); }
	else {
		vec3 n=normalize(v_n); vec3 dx=dFdx(v_p); vec3 dy=dFdy(v_p); vec3 a=abs(n); float ro=0.45; float me=0.0; float ao=1.0;
		if(L<8.5){
			vec2 u,gx,gy; vec3 T,B; float k=v_l.y;
			if(a.y>a.x&&a.y>a.z){ u=v_p.xz; gx=dx.xz; gy=dy.xz; T=vec3(1.0,0.0,0.0); B=vec3(0.0,0.0,-1.0); }
			else if(a.x>a.z){ u=v_p.zy; gx=dx.zy; gy=dy.zy; T=vec3(0.0,0.0,1.0); B=vec3(0.0,1.0,0.0); }
			else { u=v_p.xy; gx=dx.xy; gy=dy.xy; T=vec3(1.0,0.0,0.0); B=vec3(0.0,1.0,0.0); }
			vec4 t=textureGrad(hull,vec3(u*k*vec2(1.0,-1.0),L>7.5?0.0:L),gx*k*vec2(1.0,-1.0),gy*k*vec2(1.0,-1.0)); vec2 m=(t.xy*2.0-1.0)*(L==5.0?0.22:(L==7.0?0.45:1.0)); n=normalize(n+T*m.x+B*m.y); ro=t.z; ao=t.w; if(L>7.5){ ro=0.16+ro*0.12; n=normalize(mix(normalize(v_n),n,0.35)); } c*=mix(1.0,ao*1.12,0.85); me=L==5.0?0.75:(L==2.0?0.45:0.0);
		}
		vec3 r=reflect(normalize(v_v),n); float f=pow(1.0-clamp(dot(-normalize(v_v),n),0.0,1.0),5.0); vec3 F=mix(vec3(0.04),c,me)+(1.0-ro)*f*0.5; float s=0.0; vec3 dn=n-normalize(v_n); vec3 vb=(v_b+vec3(0.010,0.012,0.017)*v_in)*clamp(1.0+dn.y*0.9+(dn.x+dn.z)*0.25,0.35,1.7);
		if(r.y>0.03&&v_p.z>split){ float q=(strip.x-v_p.y)/r.y; vec2 h=v_p.xz+r.xz*q; float w=0.015+(ro*ro*1.1+length(fwidth(normalize(v_n)))*1.2+(L==5.0?0.06:0.0))*q; float d=min(abs(abs(h.x)-strip.y),abs(h.x)+strip.w)-strip.z; s=(1.0-smoothstep(-w*0.5,w,d))*smoothstep(strip_z.x-w,strip_z.x+w,h.y)*(1.0-smoothstep(strip_z.y-w,strip_z.y+w,h.y))*strip.z/(strip.z+w*0.55)*7.0*gloss*lamp; }
		float lum=dot(v_b,vec3(0.33)); s*=smoothstep(0.0,0.12,lum);
		vec3 sky=(u_amb.rgb*1.3+u_suncol.rgb*0.05)*v_s;
		ALBEDO=c; ROUGHNESS=clamp(ro,0.32,1.0); METALLIC=me*0.6; SPECULAR=0.5; NORMAL=normalize((VIEW_MATRIX*MODEL_MATRIX*vec4(n,0.0)).xyz);
		EMISSION=c*(vb+sky)*(1.0-me*0.35)+F*(vec3(1.0,0.87,0.72)*s+(v_b*0.7+sky)*(0.35+0.65*r.y*step(0.0,r.y))*mix(1.0,1.5,me)*ao);
	}
}
