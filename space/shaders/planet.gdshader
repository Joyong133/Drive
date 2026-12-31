shader_type spatial;
render_mode unshaded,cull_disabled,depth_draw_never,blend_mix,skip_vertex_transform;
#include "celestial.gdshaderinc"
uniform sampler2D tex_a : source_color,repeat_enable,filter_linear_mipmap;   // rgb 색, a 물(반사)
uniform sampler2D tex_b : repeat_enable,filter_linear_mipmap;                // r 구름 g 높이 b 야간/용암 발광
uniform sampler2D detail : repeat_enable,filter_linear_mipmap;
uniform sampler2D ring_tex : source_color,repeat_disable,filter_linear_mipmap;
uniform float dist = 10.0;       // 중심거리 / 반지름
uniform mat3 rot;                // 항성계 -> 천체 고정 좌표
uniform vec3 sun_dir = vec3(1,0,0);
uniform vec3 sun_col : source_color = vec3(1.0);
uniform vec3 atm_col : source_color = vec3(0.4,0.6,1.0);
uniform float atm = 0.0;         // 대기 밀도 0..1.5
uniform float atm_h = 0.02;
uniform float bump = 1.0;
uniform float tex_w = 2048.0;
uniform vec3 emis_col : source_color = vec3(1.0,0.75,0.4);
uniform float cloud_shift = 0.0;
uniform vec2 ring_r = vec2(0.0);
uniform vec3 ring_n = vec3(0,1,0);
uniform float fade = 1.0;
uniform float gas = 0.0;
void vertex(){ v_dir=cel_dir(VERTEX); POSITION=cel_project(v_dir,VIEW_MATRIX,PROJECTION_MATRIX); }
vec2 sph(vec3 l){ return vec2(atan(-l.z,l.x)*0.15915494+0.5, acos(clamp(l.y,-1.0,1.0))*0.31830989); }
void fragment(){
	vec3 d=normalize(v_dir); float c=dot(d,p_dir); vec3 pe=(d-p_dir*c)*dist; float b2=dot(pe,pe);
	vec3 col=vec3(0.0); float a=0.0; float inside=smoothstep(1.0+atm_h*2.0,1.0,dist);
	if(b2<1.0 && c>0.0){
		float t=dist*c-sqrt(max(1.0-b2,0.0)); vec3 n=normalize(d*t-p_dir*dist); vec3 l=rot*n; vec2 uv=sph(l);
		float nv=max(-dot(n,d),0.0); float lod=log2(max(t*0.0009/max(nv,0.15)*tex_w*0.159,1.0));
		vec4 ta=textureLod(tex_a,uv,lod); vec4 tb=textureLod(tex_b,uv,lod);
		float near=smoothstep(0.6,0.02,dist-1.0)*(1.0-gas);
		if(near>0.01){ vec2 du=uv*vec2(2.0,1.0); float k=textureLod(detail,du*24.0,max(lod-1.0,0.0)).r*textureLod(detail,du*131.0+0.3,max(lod+1.0,0.0)).r*4.0; ta.rgb*=mix(1.0,k,near*(1.0-ta.a)*0.8); }
		vec2 e=vec2(1.5/tex_w,0.0);
		float hx=textureLod(tex_b,uv+e,lod).g-textureLod(tex_b,uv-e,lod).g; float hy=textureLod(tex_b,uv+e.yx*2.0,lod).g-textureLod(tex_b,uv-e.yx*2.0,lod).g;
		vec3 east=normalize(vec3(l.z,0.0,-l.x)+vec3(0.00001,0,0)); vec3 south=cross(east,l);
		vec3 ln=normalize(l-bump*(east*hx+south*hy)*6.0); vec3 bn=normalize(ln*rot);
		float s0=dot(n,sun_dir); float s=dot(bn,sun_dir); float day=smoothstep(-0.02-atm*0.12,0.12+atm*0.1,s0);
		float lit=max(s,0.0)*smoothstep(-0.05,0.08,s0); lit=mix(lit,day*(0.35+0.65*max(s0,0.0)),clamp(atm*0.45+gas*0.5,0.0,0.8));
		if(ring_r.y>0.0){ float dn=dot(sun_dir,ring_n); float q=-dot(n,ring_n)/(abs(dn)<0.001?0.001:dn); if(q>0.0){ float rr=length(n+sun_dir*q); float u=(rr-ring_r.x)/(ring_r.y-ring_r.x); if(u>0.0&&u<1.0) lit*=1.0-0.8*texture(ring_tex,vec2(u,0.5)).a; } }
		vec3 sc=mix(vec3(1.0),vec3(1.0,0.55,0.3),smoothstep(0.35,0.0,s0)*clamp(atm,0.0,1.0)*0.7)*sun_col;
		col=ta.rgb*lit*sc*1.25;
		col+=sc*pow(max(dot(reflect(-sun_dir,n),-d),0.0),60.0)*ta.a*0.7*day;
		float cl=textureLod(tex_b,uv+vec2(cloud_shift,0.0),lod).r*(1.0-gas); vec3 cc=vec3(0.95,0.97,1.0)*sc*(0.04+day*(0.3+0.75*max(s0,0.0)));
		col+=emis_col*tb.b*(1.0-day*(1.0-gas))*(1.0-cl*0.8)*1.3;
		col=mix(col,cc,cl*0.92);
		float rim=pow(1.0-nv,3.0); vec3 ac=mix(atm_col,vec3(1.0,0.45,0.2),smoothstep(0.3,-0.1,s0)*0.6)*sun_col;
		col=mix(col,ac*day,clamp(atm*(0.10+0.9*rim),0.0,0.92)); a=1.0;
	}else if(atm>0.0){
		float h=(c>0.0?sqrt(b2):dist)-1.0; vec3 q=normalize(c>0.0?pe:-p_dir); float s0=dot(q,sun_dir);
		float g=exp(-max(h,0.0)/atm_h*2.2)*atm; float day=smoothstep(-0.25,0.2,s0);
		col=mix(atm_col,vec3(1.0,0.5,0.25),smoothstep(0.25,-0.2,s0)*0.8)*sun_col*(0.35+day); a=clamp(g*day*1.3,0.0,1.0);
	}else discard;
	ALBEDO=col; ALPHA=a*fade;
}
