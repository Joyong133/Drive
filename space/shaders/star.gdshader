shader_type spatial;
render_mode unshaded,cull_disabled,depth_draw_never,blend_premul_alpha,skip_vertex_transform;
#include "celestial.gdshaderinc"
#include "common.gdshaderinc"
global uniform float u_t;
uniform float dist=100.0; uniform vec3 color : source_color=vec3(1.0,0.9,0.7); uniform float ang=0.01; uniform float fade=1.0; uniform float glare=1.0;
uniform sampler2D surf : source_color,repeat_enable,filter_linear_mipmap;
void vertex(){ v_dir=cel_dir(VERTEX); POSITION=cel_project(v_dir,VIEW_MATRIX,PROJECTION_MATRIX); }
void fragment(){
	vec3 d=normalize(v_dir); float c=dot(d,p_dir); vec3 pr=d-p_dir*c; float s=length(pr); vec3 pe=pr*dist; float b2=dot(pe,pe); vec3 col=vec3(0.0); float a=0.0;
	float th=atan(s,c);
	if(b2<1.0&&c>0.0){
		float t=dist*c-sqrt(1.0-b2); vec3 n=normalize(d*t-p_dir*dist); float nv=max(-dot(n,d),0.0);
		vec2 uv=vec2(atan(n.z,n.x)*0.159155+u_t*0.0004,acos(clamp(n.y,-1.0,1.0))*0.31831);
		float lod=log2(max(t*0.0009*326.0/max(nv,0.2),1.0));
		float g=dot(textureLod(surf,uv,lod).rgb,vec3(0.5,0.4,0.1)); float cell=vnoise(n*38.0+vec3(0,u_t*0.12,0))*0.6+vnoise(n*90.0-vec3(u_t*0.2,0,0))*0.4;
		float detail_w=smoothstep(60.0,4.0,dist); float k=mix(1.0,(0.45+0.9*g)*(0.72+0.56*cell),detail_w);
		col=mix(color*color,vec3(1.0),0.35+0.45*nv)*mix(color,vec3(1.0),0.4*nv)*(0.45+0.75*nv)*k*1.1; a=1.0;
	}
	float r=sqrt(b2); vec3 ax,bx; cel_basis(p_dir,ax,bx); float ph=atan(dot(pr,bx),dot(pr,ax));
	float ray=0.75+0.5*vnoise(vec3(cos(ph)*5.0,sin(ph)*5.0,u_t*0.07+r*0.6));
	if(c>0.0&&r>1.0){ float co=exp(-(r-1.0)*2.6)*0.9*ray+0.10/(r*r)*ray; col+=color*co*smoothstep(400.0,30.0,dist)*smoothstep(0.0,0.45,c); }
	// 눈부심: 각크기가 작아도 항상 보이는 광채
	float ga=max(ang,0.004); float gl=0.0016/(th*th+0.0009)*0.09+exp(-th*th/(ga*ga*6.0+0.00002))*0.9; float sp=pow(abs(cos(ph*3.0)),60.0)*exp(-th*22.0)*0.22;
	col+=mix(color,vec3(1.0),0.45)*(gl+sp)*glare*smoothstep(theta,theta*0.5,th);
	ALBEDO=col*fade; ALPHA=a*fade;
}
