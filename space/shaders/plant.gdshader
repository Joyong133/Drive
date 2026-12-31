shader_type spatial;
render_mode unshaded,cull_disabled;
// UV2.x = 잎 배열 번호 + 물들임(소수부) · UV2.y = 바람 · COLOR = 색조, a: 발광(1=없음)
#include "land.gdshaderinc"
uniform sampler2DArray leaves : filter_linear_mipmap_anisotropic,repeat_enable;
uniform float fade_d=430.0; uniform vec2 range=vec2(0.0,1e9); uniform float gust=1.0; uniform vec3 gtint : source_color=vec3(1.0); uniform vec4 root : source_color=vec4(0.0);
varying vec3 v_w; varying vec3 v_n; varying vec4 v_c; varying flat vec2 v_l; varying float v_h;
void vertex(){
	vec3 o=(MODEL_MATRIX*vec4(0,0,0,1)).xyz; float d=distance(CAMERA_POSITION_WORLD,o); float ph=float(INSTANCE_ID)*1.7; float sc=length(MODEL_MATRIX[1].xyz);
	float s=smoothstep(fade_d,fade_d*0.8,d)*step(range.x,d)*step(d,range.y); v_h=VERTEX.y;
	float w=UV2.y*gust; vec3 a=vec3(sin(u_t*1.25+ph+VERTEX.x*0.6)+0.4*sin(u_t*3.1+VERTEX.z*2.0),0.35*sin(u_t*2.3+VERTEX.x*1.7),cos(u_t*1.05+ph*1.3+VERTEX.z*0.6))*w*0.10; VERTEX=(VERTEX+a)*s;
	v_w=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; v_n=mat3(MODEL_MATRIX)*NORMAL; float vr=fract(ph*0.618); v_c=COLOR; v_c.rgb*=0.86+0.28*vr; v_l=vec2(floor(UV2.x+0.001),fract(UV2.x+0.001)); }
void fragment(){
	vec3 cam=CAMERA_POSITION_WORLD; float d=distance(cam,v_w); vec3 dir=(v_w-cam)/d; vec3 n=normalize(v_n); vec3 tint=v_c.rgb*v_c.rgb; if(v_l.x>15.5&&v_l.x<19.5) tint=tint*0.85+0.05; vec3 o; float em=1.0-v_c.a;
	if(v_l.x>19.5){ if(!FRONT_FACING) n=-n; float f=pow(1.0-abs(dot(dir,n)),2.5); vec3 r=reflect(dir,n); vec3 l=land_light(v_w,n); o=tint*l*(0.55+0.45*n.y*0.5)+tint*em*(0.8+1.2*max(-dot(n,dir),0.0)+0.4*sin(u_t*1.1+v_w.x))+(u_fogcol.rgb+u_amb.rgb)*f*0.6+u_suncol.rgb*pow(max(dot(r,u_sun),0.0),50.0)*1.3+tint*u_suncol.rgb*pow(max(dot(dir,u_sun),0.0),3.0)*0.5; }
	else {
		vec4 t=texture(leaves,vec3(UV,v_l.x)); vec2 fw=fwidth(UV)*512.0; float lod=max(0.5*log2(max(dot(fw,fw),1e-6)),0.0);
		if(v_l.x<15.5&&t.a*(1.0+lod*0.28)<0.45) discard;
		vec3 c=t.rgb*t.rgb*vec3(1.55,1.75,1.7); c=mix(c*tint*(1.0+0.0*v_h),(dot(c,vec3(0.3,0.55,0.15))*3.6+0.02)*tint,v_l.y);
		if(root.a>0.0){ float hh=1.0-UV.y; if(hh<0.05+0.09*fract(sin(floor(UV.x*61.0)*12.9)*437.5)) discard; c=mix(root.rgb*0.40,c,smoothstep(0.02,0.42,hh))*mix(0.55,1.0,smoothstep(0.0,0.6,hh)); }
		if(v_l.x>15.5&&!FRONT_FACING) n=-n;
		float leaf=step(v_l.x,15.5); vec3 back=u_suncol.rgb*(pow(max(dot(dir,u_sun),0.0),4.0)*0.9+max(-dot(n,u_sun),0.0)*0.22)*leaf*vec3(1.0,1.05,0.7);
		o=c*(land_light(v_w,n)*mix(1.0,1.15,leaf)+u_amb.rgb*0.45+u_suncol.rgb*0.07+back)*gtint; o+=mix(c,tint*0.5,0.5)*em*(1.7+0.5*sin(u_t*1.2+v_w.x*0.3));
	}
	ALBEDO=land_fog(o,d,dir); }
