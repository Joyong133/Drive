shader_type spatial;
render_mode unshaded,cull_disabled,depth_draw_never,blend_mix,skip_vertex_transform;
global uniform vec3 u_sun; global uniform vec4 u_suncol : source_color; global uniform float u_t;
uniform sampler2D detail : filter_linear_mipmap,repeat_enable; uniform sampler2D ctex : filter_linear_mipmap,repeat_enable; uniform mat3 to_local; uniform vec3 zen : source_color; uniform vec3 hor : source_color; uniform vec3 setc : source_color; uniform float dens=1.0; uniform float day=1.0; uniform float cloud=0.0; uniform vec2 off; uniform float alt=0.0; uniform float flash=0.0; uniform vec3 aur : source_color=vec3(0.2,1.0,0.6); uniform float aurora=0.0;
varying vec3 v_d;
void vertex(){ float t=VERTEX.x*PI; v_d=vec3(sin(t)*cos(VERTEX.y),cos(t),sin(t)*sin(VERTEX.y)); POSITION=PROJECTION_MATRIX*vec4(mat3(VIEW_MATRIX)*v_d*4000.0,1.0); POSITION.z=-POSITION.w*0.9999998; }
float h31x(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); }
void fragment(){
	vec3 d=normalize(v_d); vec3 l=to_local*d; float up=l.y; float sd=max(dot(d,u_sun),0.0); float h=exp(-max(up,0.0)*(4.0-dens*1.2)); float low=1.0-clamp((to_local*u_sun).y*3.0,0.0,1.0);
	vec3 c=mix(zen,hor,h); c=mix(c,setc,low*h*(0.25+0.75*pow(sd,3.0))); c+=setc*pow(sd,24.0)*0.5*(0.4+low)+u_suncol.rgb*pow(sd,350.0)*0.8; c*=day; float a=clamp(dens*(0.8+0.4*h)*1.12,0.0,1.0)*clamp(day*1.6,0.0,1.0); if(up<0.0) a=max(a,smoothstep(0.0,-0.02,up)*0.0);
	if(cloud>0.0&&up>0.01){ // 뭉게구름층 + 새털구름층
		vec3 sl=to_local*u_sun; vec2 q=l.xz/(up+0.10)*0.085+off; vec2 w=vec2(u_t*0.00035,u_t*0.0002); float cv=texture(ctex,q*0.23+w).g; float n=texture(ctex,q+w).r; float a4=texture(ctex,q*3.1+w*1.5).a; float th=0.96-cloud*0.62; float e=n*0.62+cv*0.42+a4*0.10; float k=smoothstep(th-0.06,th+0.16,e);
		float n2=texture(ctex,q+w+normalize(sl.xz+vec2(1e-4))*0.018).r*0.62+cv*0.42+a4*0.10; float lit=clamp(0.62+(e-n2)*3.2-(e-th)*0.55,0.12,1.15); float silver=pow(sd,6.0)*(1.0-k)*1.4; vec3 lc=mix(u_suncol.rgb*0.55,vec3(1.0)*day,0.45);
		vec3 cc=mix(hor*0.42*day,lc,lit)+setc*low*day*(0.35+0.5*lit)+u_suncol.rgb*silver*0.5+flash; float hz=smoothstep(0.01,0.16,up); k*=hz;
		float ci=smoothstep(0.55,0.95,texture(ctex,l.xz/(up+0.45)*vec2(0.075,0.06)+off*0.5+w*0.4).b)*0.30*hz*(1.0-k)*min(cloud*2.0,1.0); c=mix(c,mix(hor,vec3(1.0),0.6)*day+setc*low*day*0.4,ci); c=mix(c,cc,k); a=max(a,max(k,ci)*(0.30+0.70*clamp(day*2.0,0.0,1.0))); }
	if(aurora>0.0&&up>0.05){ vec2 q=l.xz/(up+0.25); float w=texture(detail,vec2(q.x*0.06+u_t*0.002,q.y*0.012)).r; float band=smoothstep(0.10,0.0,abs(w-0.5))*smoothstep(0.05,0.3,up)*smoothstep(0.95,0.5,up); float ray=0.5+texture(detail,vec2(q.x*0.5+u_t*0.01,q.y*0.03)).r; vec3 ac=mix(aur,vec3(0.7,0.25,1.0),clamp(up*1.4-0.2,0.0,1.0))*band*ray*aurora*(1.0-clamp(day*3.0,0.0,1.0)); c=mix(c,ac*1.6,clamp(band*aurora,0.0,1.0)*(1.0-clamp(day*3.0,0.0,1.0))); a=max(a,clamp(band*ray*0.7*aurora*(1.0-clamp(day*3.0,0.0,1.0)),0.0,1.0)); }
	ALBEDO=c+(h31x(FRAGCOORD.xy)-0.5)/200.0; ALPHA=a;
}
