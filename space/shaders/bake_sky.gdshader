shader_type canvas_item;
render_mode blend_disabled,unshaded;
#include "common.gdshaderinc"
uniform sampler2D mw : filter_linear_mipmap,repeat_enable; uniform mat3 gal; uniform float seed=0.0; uniform float mwgain=1.0; uniform float neb=0.0; uniform vec3 n1 : source_color; uniform vec3 n2 : source_color; uniform vec3 n3 : source_color; uniform vec3 nd=vec3(0,0,1); uniform float spread=0.6; uniform vec3 mwtint : source_color=vec3(1.0);
void fragment(){
	float lo=(UV.x-0.5)*TAU, la=UV.y*PI; vec3 p=vec3(sin(la)*cos(lo),cos(la),-sin(la)*sin(lo)); vec3 g=gal*p;
	vec2 uv=vec2(0.5-atan(g.y,g.x)*0.159155,acos(clamp(g.z,-1.0,1.0))*0.31831); vec3 c=textureLod(mw,uv,0.0).rgb; c=max(c-0.02,0.0)*mwgain*mwtint; 
	if(neb>0.0){ vec3 w=p*2.2+seed; vec3 q=w+1.3*vec3(fbm(w+3.0,5),fbm(w+13.0,5),fbm(w+31.0,5)); float a=fbm(q*1.4,7); float b=ridge(q*1.7+5.0,7); float dk=fbm(q*2.6+50.0,6); float mk=smoothstep(1.0-spread,1.0,dot(p,normalize(nd))*0.5+0.5+(a-0.5)*0.5);
		float d1=smoothstep(0.42,0.85,a)*mk; float d2=pow(b,2.4)*mk*1.7; vec3 nc=n1*d1*1.1+n2*d2*(0.35+d1)+n3*pow(d1,3.0)*2.2; nc*=mix(1.0,0.12,smoothstep(0.48,0.66,dk)*0.95); c=c*(1.0-0.5*d1*neb)+nc*neb; }
	c+=(h31(vec3(FRAGCOORD.xy,seed))-0.5)/170.0; COLOR=vec4(max(c,0.0),1.0);
}
