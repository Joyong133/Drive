shader_type spatial;
render_mode unshaded,cull_back;
#include "land.gdshaderinc"
uniform sampler2D detail : filter_linear_mipmap_anisotropic,repeat_enable;
uniform vec3 c0 : source_color; uniform vec3 c1 : source_color; uniform vec3 c2 : source_color; uniform vec3 c3 : source_color; uniform vec3 cs : source_color;
uniform vec4 wflat=vec4(0,1,0,0); uniform vec4 wsteep=vec4(1,0,0,0); uniform vec4 whigh=vec4(1,0,0,0); uniform vec4 bands=vec4(0.0,30.0,120.0,300.0); uniform float sea=-9999.0; uniform float glow=0.0; uniform vec3 glowc : source_color=vec3(1.0,0.3,0.05); uniform float snow=0.0;
varying vec3 v_w; varying vec3 v_l; varying vec3 v_n; varying vec3 v_wn; varying vec3 v_tx; varying vec3 v_tz;
void vertex(){ v_w=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; v_l=vec3(UV.x,VERTEX.y,UV.y); v_n=NORMAL; v_wn=mat3(MODEL_MATRIX)*NORMAL; v_tx=MODEL_MATRIX[0].xyz; v_tz=MODEL_MATRIX[2].xyz; }
void fragment(){
	vec3 n=normalize(v_n); vec3 cam=CAMERA_POSITION_WORLD; float d=distance(cam,v_w); vec3 dir=(v_w-cam)/d;
	vec2 p=v_l.xz; vec4 t0=texture(detail,p*0.23); vec4 t1=texture(detail,p*0.031+0.37); vec4 t2=texture(detail,p*0.0037+0.11); vec4 ts=texture(detail,vec2(p.x+p.y,v_l.y*1.3)*0.11);
	float big=t2.r+t2.g-1.0; float h=v_l.y+big*30.0+(t1.r-0.5)*12.0; float st=smoothstep(0.80,0.62,n.y+(t1.r-0.5)*0.25);
	float b1=smoothstep(bands.x,bands.y,h); float b2=smoothstep(bands.y,bands.z,h); float b3=smoothstep(bands.z,bands.w,h);
	vec3 c=mix(mix(mix(c0,c1,b1),c2,b2),c3,b3); vec4 w=mix(mix(wflat,whigh,b2),wsteep,st); c=mix(c,cs,st*0.85);
	float near=exp(-d*0.02); float k=dot(mix(vec4(0.5),t0,near*0.75+0.25),w)*dot(t1,w)*4.0; float kt=dot(ts,vec4(1,0,0,0))*2.0; k=mix(k,k*0.5+kt*0.5*dot(t1,w)*2.0,st);
	c*=k*(1.05+big*0.5); if(snow>0.0){ float s=smoothstep(0.75,0.9,n.y)*smoothstep(0.35,0.65,t1.g+big*0.5+snow-0.5); c=mix(c,vec3(0.9,0.94,1.0)*(0.8+0.4*t0.a),s); }
	float wet=smoothstep(sea+1.6,sea+0.1,v_l.y+(t1.g-0.5)); c*=1.0-0.45*wet;
	// 디테일 법선: 밝기 기울기로 요철
	vec3 wn=normalize(v_wn); float nb=exp(-d*0.045); if(nb>0.03){ float h0=dot(t0,w); vec2 g=vec2(dot(texture(detail,(p+vec2(0.035,0.0))*0.23),w)-h0,dot(texture(detail,(p+vec2(0.0,0.035))*0.23),w)-h0); wn=normalize(wn-(v_tx*g.x+v_tz*g.y)*1.6*nb); }
	vec3 o=c*land_light(v_w,wn);
	if(glow>0.0){ float cr=abs(t1.r-0.5)+abs(texture(detail,p*0.012+0.7).r-0.5); float g=smoothstep(0.075,0.0,cr)*smoothstep(40.0,2.0,v_l.y-sea); o+=glowc*g*glow*(0.7+0.3*sin(u_t*0.8+p.x*0.1)); }
	ALBEDO=land_fog(o,d,dir);
}
