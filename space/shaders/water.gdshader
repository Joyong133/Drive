shader_type spatial;
render_mode unshaded,cull_disabled,blend_mix,depth_draw_always;
#include "land.gdshaderinc"
// 물: 세 겹 물결 법선, 프레넬 하늘 반사, 해 반짝임 길, 마루의 투과광. lava=1 이면 용암
uniform sampler2D detail : filter_linear_mipmap_anisotropic,repeat_enable; uniform vec3 col : source_color; uniform float lava=0.0; uniform vec2 off; varying vec3 v_w; varying vec2 v_p; varying mat3 v_m; varying float v_h; varying vec2 v_g;
void vertex(){ v_p=VERTEX.xz+off; float a=exp(-length(VERTEX.xz)*0.006)*(1.0-lava*0.7)*0.13; vec3 k=vec3(v_p.x*0.21+u_t*0.9,v_p.y*0.17+u_t*0.7,(v_p.x+v_p.y)*0.09-u_t*0.6); vec3 s=sin(k),c=cos(k); v_h=(s.x+s.y+s.z)*0.33; VERTEX.y+=(s.x+s.y+s.z)*a; v_g=vec2(c.x*0.21+c.z*0.09,c.y*0.17+c.z*0.09)*a; v_w=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; v_m=mat3(MODEL_MATRIX); }
void fragment(){
	vec3 cam=CAMERA_POSITION_WORLD; float d=distance(cam,v_w); vec3 dir=(v_w-cam)/d; vec4 a=texture(detail,v_p*0.05+u_t*vec2(0.012,0.007)); vec4 b=texture(detail,v_p*0.017-u_t*vec2(0.004,0.006));
	if(lava>0.5){ float k=smoothstep(0.35,0.62,b.r*0.6+a.r*0.4); vec3 c=mix(vec3(1.0,0.42,0.06)*1.5,vec3(0.07,0.03,0.025),k); ALBEDO=land_fog(c,d,dir); ALPHA=1.0; }
	else {
		vec4 e=texture(detail,v_p*0.21+u_t*vec2(-0.031,0.024)); vec4 g=texture(detail,v_p.yx*0.43+u_t*vec2(0.043,0.031)); float nr=smoothstep(60.0,6.0,d);
		vec2 sl=(a.rg-0.5)*0.34+(b.gr-0.5)*0.30+((e.rg-0.5)*0.34+(g.gr-0.5)*0.20)*mix(0.35,1.0,nr)+v_g*1.6; vec3 n=normalize(v_m*vec3(-sl.x,1.0+d*0.0016,-sl.y)); float ct=max(dot(-dir,n),0.0); float f=0.02+0.98*pow(1.0-ct,5.0); vec3 r=reflect(dir,n); float ry=clamp(dot(r,v_m[1]),0.0,1.0);
		vec3 hz=u_fogcol.rgb*(1.0+0.5*pow(max(dot(r,u_sun),0.0),6.0)); vec3 zn=u_amb.rgb*vec3(0.62,0.80,1.05)*0.8; vec3 sky=mix(hz,zn,pow(ry,0.55)); float cl=smoothstep(0.50,0.72,b.b*0.55+a.b*0.45); sky=mix(sky,hz+u_suncol.rgb*0.25,cl*0.25);
		float day=max(u_sun.y,0.0); vec3 c=col*(u_amb.rgb+u_suncol.rgb*(0.12+0.4*day)); c+=vec3(0.02,0.22,0.17)*(u_suncol.rgb*(0.15+day)+u_amb.rgb*0.3)*smoothstep(0.1,1.0,v_h+(a.r-0.5))*(0.15+0.35*pow(max(dot(dir,u_sun)*0.5+0.5,0.0),3.0));
		c=mix(c,sky,f); float sp=max(dot(r,u_sun),0.0); c+=u_suncol.rgb*(pow(sp,420.0)*5.0+pow(sp,60.0)*0.35); float fm=smoothstep(0.67,0.80,a.a*0.45+b.a*0.35+e.a*0.2)*smoothstep(0.0,0.8,v_h)*exp(-d*0.012); c+=fm*0.4*(u_suncol.rgb*0.6+u_amb.rgb);
		ALBEDO=land_fog(c,d,dir); ALPHA=clamp(0.52+f*0.6+d*0.0035+fm*0.3,0.0,0.99);
	}
}
