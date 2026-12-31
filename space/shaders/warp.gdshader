shader_type spatial;
render_mode unshaded,cull_disabled,depth_draw_never,blend_mix,skip_vertex_transform;
#include "common.gdshaderinc"
global uniform float u_t; uniform float amount=0.0; uniform float mode=0.0; uniform vec3 tint : source_color=vec3(0.25,0.5,1.0);
varying vec3 v_d;
void vertex(){ float t=VERTEX.x*PI; v_d=vec3(sin(t)*cos(VERTEX.y),sin(t)*sin(VERTEX.y),-cos(t)); POSITION=PROJECTION_MATRIX*vec4(mat3(VIEW_MATRIX)*v_d*4000.0,1.0); POSITION.z=-POSITION.w*0.9999998; }
void fragment(){
	vec3 d=normalize(v_d); float ph=atan(d.y,d.x); float s=max(length(d.xy),0.001); float z=-d.z/s; vec3 col; float a=amount;
	if(mode<0.5){ // 하이퍼스페이스 터널
		float tw=ph+z*0.18+u_t*0.25; vec3 q=vec3(cos(tw)*3.0,sin(tw)*3.0,z*0.8+u_t*5.0); float n=fbm(q,3); float st=vnoise(vec3(cos(tw)*22.0,sin(tw)*22.0,z*0.35+u_t*3.2)); st=pow(st,7.0)*2.6;
		col=tint*(0.12+n*n*1.7)+mix(tint,vec3(1.0),0.7)*st*(0.4+n); col+=vec3(0.75,0.88,1.0)*smoothstep(0.16,0.0,s)*step(d.z,0.0)*1.4; col*=smoothstep(-6.0,1.0,z)*0.8+0.2;
	}else{ // 대기권 진입 플라즈마
		vec3 q=vec3(cos(ph)*2.0,sin(ph)*2.0,z*1.2+u_t*4.0); float n=fbm(q*1.3,3); float f=smoothstep(0.32,0.75,n+0.10*z); col=mix(tint,vec3(1.0,0.9,0.7),f*f)*(0.4+f*1.4); a*=clamp(0.25+f*1.2+smoothstep(0.6,1.0,amount),0.0,1.0);
	}
	ALBEDO=col; ALPHA=clamp(a,0.0,1.0);
}
