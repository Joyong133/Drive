shader_type spatial;
render_mode unshaded,cull_back;
#include "land.gdshaderinc"
// 스캔 소재 배열: a=상대 반사율(제곱근)+높이, n=법선xy+AO
uniform sampler2DArray ga : filter_linear_mipmap_anisotropic,repeat_enable; uniform sampler2DArray gn : filter_linear_mipmap_anisotropic,repeat_enable; uniform sampler2D detail : filter_linear_mipmap,repeat_enable;
uniform vec3 c0 : source_color; uniform vec3 c1 : source_color; uniform vec3 c2 : source_color; uniform vec3 c3 : source_color; uniform vec3 cs : source_color;
uniform vec4 lay=vec4(1,0,10,2); uniform float lays=6.0; uniform vec4 bands=vec4(0.0,30.0,120.0,300.0); uniform float sea=-9999.0; uniform float glow=0.0; uniform vec3 glowc : source_color=vec3(1.0,0.3,0.05); uniform float snow=0.0; uniform float gloss=0.0; uniform float bump=1.0; uniform float soft=0.0; uniform float patchy=0.5; uniform float crat=0.0;
varying vec3 v_w; varying vec3 v_l; varying vec3 v_n; varying vec3 v_wn; varying vec3 v_tx; varying vec3 v_ty; varying vec3 v_tz; varying float v_ao;
void vertex(){ v_w=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; v_l=vec3(UV.x,VERTEX.y,UV.y); v_n=NORMAL; v_wn=mat3(MODEL_MATRIX)*NORMAL; v_tx=MODEL_MATRIX[0].xyz; v_ty=MODEL_MATRIX[1].xyz; v_tz=MODEL_MATRIX[2].xyz; v_ao=UV2.x; }
void lyr(float l,vec2 uv,float w,vec3 col,vec3 tx,vec3 ty,inout vec3 c,inout vec3 nn,inout float ws){
	vec4 a=texture(ga,vec3(uv,l)); vec3 m=texture(gn,vec3(uv,l)).xyz; float k=w*exp2(a.a*6.0); c+=a.rgb*a.rgb*4.0*col*(0.25+0.75*m.z)*k; m.xy=m.xy*2.0-1.0; nn+=(tx*m.x+ty*m.y)*k; ws+=k; }
void lyr2(float l,vec2 p,float fz,float w,vec3 col,vec3 tx,vec3 ty,inout vec3 c,inout vec3 nn,inout float ws){
	if(w<0.03) return;
	if(fz<0.97) lyr(l,p*0.36,w*(1.0-fz),col,tx,ty,c,nn,ws);
	if(fz>0.03) lyr(l,vec2(p.y,-p.x)*0.047,w*fz,col,-ty,tx,c,nn,ws); }
vec2 crater(vec2 p,float s,float prob){ // 작은 충돌구: 기울기(xy)
	vec2 q=p/s,c=floor(q); vec3 r=fract(sin(vec3(dot(c,vec2(127.1,311.7)),dot(c,vec2(269.5,183.3)),dot(c,vec2(419.2,371.9))))*43758.5453); if(r.z>prob) return vec2(0.0); float R=0.12+0.24*fract(r.z*37.0)*fract(r.x*17.0+0.3); vec2 e=q-c-(R*1.35+r.xy*(1.0-2.7*R)); float d=length(e)/R; if(d>1.35) return vec2(0.0);
	float g=0.62*smoothstep(0.0,0.6,d)*(1.0-smoothstep(0.70,1.0,d))-0.26*smoothstep(0.86,1.06,d)*(1.0-smoothstep(1.06,1.35,d)); return -e/max(length(e),1e-3)*g; }
void fragment(){
	vec3 n=normalize(v_n); vec3 cam=CAMERA_POSITION_WORLD; float d=distance(cam,v_w); vec3 dir=(v_w-cam)/d; vec2 p=v_l.xz;
	vec4 t1=texture(detail,p*0.031+0.37); vec4 t2=texture(detail,p*0.0037+0.11);
	float big=t2.r+t2.g-1.0; float h=v_l.y+big*30.0+(t1.r-0.5)*12.0; float st=smoothstep(0.86,0.70,n.y+(t1.r-0.5)*0.22)*(1.0-soft);
	float b1=smoothstep(bands.x,bands.y,h); float b2=smoothstep(bands.y,bands.z,h); float b3=smoothstep(bands.z,bands.w,h);
	vec3 col=mix(mix(mix(c0,c1,b1),c2,b2),c3,b3); float fz=smoothstep(9.0,42.0,d);
	float pb=smoothstep(0.42,0.62,t1.g*0.6+t2.b*0.6+patchy-0.6); float fl=1.0-st;
	vec3 c=vec3(0.0),nn=vec3(0.0); float ws=0.0; float wl=(1.0-b1)*fl,wh=b2*fl,wm=max(fl-wl-wh,0.0);
	lyr2(lay.x,p,fz,wl,col,v_tx,-v_tz,c,nn,ws); lyr2(lay.y,p,fz,wm*(1.0-pb),col,v_tx,-v_tz,c,nn,ws); lyr2(lay.z,p,fz,wm*pb,mix(col,c2,0.35),v_tx,-v_tz,c,nn,ws); lyr2(lay.w,p,fz,wh,col,v_tx,-v_tz,c,nn,ws);
	if(st>0.03){ bool ax=abs(n.x)+(t1.b-0.5)*0.25>abs(n.z); vec2 q=ax?vec2(p.y,-v_l.y):vec2(p.x,-v_l.y); lyr2(lays,q*0.6,fz,st,cs,ax?v_tz:v_tx,v_ty,c,nn,ws); }
	c/=max(ws,1e-4); nn/=max(ws,1e-4); c=mix(c,mix(col,cs,st),max(soft,0.72*smoothstep(120.0,800.0,d)))*(1.0+big*0.55)*(0.86+0.28*t1.r);
	if(crat>0.0){ vec2 g=(crater(p,7.0,0.55)*smoothstep(220.0,60.0,d)+crater(p+3.7,2.3,0.6)*smoothstep(80.0,20.0,d)+crater(p+1.3,0.8,0.5)*smoothstep(26.0,8.0,d)*0.8)*fl; nn+=v_tx*g.x+v_tz*g.y; }
	vec3 wn=normalize(v_wn+nn*bump*(1.0-soft)); float up=dot(wn,v_ty);
	if(snow>0.0){ float s=smoothstep(0.72,0.9,up)*smoothstep(0.35,0.65,t1.g+big*0.5+snow-0.5); c=mix(c,vec3(0.82,0.88,0.96),s); }
	float wet=smoothstep(sea+1.6,sea+0.1,v_l.y+(t1.g-0.5)); c*=1.0-0.5*wet;
	vec3 o=c*land_light(v_w,wn)*v_ao;
	float gl=max(gloss,wet*0.8); if(gl>0.01){ vec3 r=reflect(dir,wn); float f=0.04+0.5*pow(1.0-max(dot(-dir,wn),0.0),5.0); o+=gl*(u_suncol.rgb*pow(max(dot(r,u_sun),0.0),42.0)*0.9+f*(u_fogcol.rgb+u_amb.rgb*0.5)*(0.5+0.5*dot(r,v_ty))); }
	if(glow>0.0){ float cr=abs(t1.r-0.5)+abs(texture(detail,p*0.012+0.7).r-0.5); float lw=smoothstep(40.0,2.0,v_l.y-sea); float g=smoothstep(0.075,0.0,cr)*lw; o+=(glowc*g+glowc*glowc*0.35*smoothstep(0.22,0.0,cr)*lw)*glow*(0.7+0.3*sin(u_t*0.8+p.x*0.1)); }
	if(sea>-9000.0&&glow<=0.0&&v_l.y<sea+1.5){ // 물가: 깊이별 흡수, 물결 무늬, 밀려드는 거품
		float dp=max(sea-v_l.y,0.0); vec2 q=p*0.11; float ca=1.0-abs(texture(detail,q+u_t*vec2(0.021,0.013)).r+texture(detail,q*1.37-u_t*vec2(0.017,0.023)).r-1.0)*5.0; o*=(1.0+1.1*max(ca,0.0)*exp(-dp*0.5)*smoothstep(0.05,0.5,dp)*smoothstep(90.0,20.0,d))*exp(-dp*vec3(0.62,0.20,0.14));
		float sw=sin(u_t*0.55+t2.r*22.0+t1.g*3.0)*0.22+0.10; float e=v_l.y-sea-sw; float ft=texture(detail,p*0.33+u_t*0.01).a*0.6+t1.a*0.4; float fo=max(smoothstep(0.09,0.0,abs(e)),0.55*smoothstep(-0.55,-0.02,e)*step(e,0.0))*smoothstep(0.40,0.62,ft+0.10*smoothstep(0.05,0.0,abs(e)))*smoothstep(260.0,120.0,d); o=mix(o,(u_suncol.rgb*(0.25+0.6*max(u_sun.y,0.0))+u_amb.rgb)*0.85,fo*0.85); }
	ALBEDO=land_fog(o,d,dir);
}
