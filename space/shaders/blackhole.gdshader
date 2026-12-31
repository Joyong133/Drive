shader_type spatial;
render_mode unshaded,cull_disabled,depth_draw_never,blend_mix,skip_vertex_transform;
#include "celestial.gdshaderinc"
#include "common.gdshaderinc"
global uniform float u_t;
uniform float dist=50.0; // 슈바르츠실트 반지름 단위
uniform sampler2D sky : source_color,repeat_enable,filter_linear; uniform vec3 disk_n=vec3(0.25,0.95,0.15); uniform float disk=1.0; uniform vec3 disk_col : source_color=vec3(1.0,0.6,0.25); uniform float fade=1.0;
void vertex(){ v_dir=cel_dir(VERTEX); POSITION=cel_project(v_dir,VIEW_MATRIX,PROJECTION_MATRIX); }
void fragment(){
	vec3 d=normalize(v_dir); float c=dot(d,p_dir); vec3 pr=(d-p_dir*c)*dist; float b=length(pr);
	float R=16.0; vec3 pos; // 구 R 경계에서부터 적분
	if(dist>R){ if(b>=R||c<0.0) discard; pos=d*(dist*c-sqrt(R*R-b*b))-p_dir*dist; } else pos=-p_dir*dist;
	vec3 v=d; vec3 h=cross(pos,v); float h2=dot(h,h); vec3 col=vec3(0.0); float tr=1.0; bool cap=false; vec3 dn=normalize(disk_n); vec3 e1=normalize(cross(dn,vec3(1,0,0.1))); vec3 e2=cross(dn,e1);
	for(int i=0;i<44;i++){
		float r=length(pos); if(r<1.0){cap=true;break;} if(r>R+0.5&&dot(pos,v)>0.0) break;
		float st=clamp(r*0.16,0.06,1.6); vec3 np=pos+v*st; float a=dot(pos,dn),bq=dot(np,dn);
		if(a*bq<0.0&&disk>0.0){ vec3 q=mix(pos,np,a/(a-bq)); float rr=length(q); if(rr>2.6&&rr<11.0){
			float ph=atan(dot(q,e2),dot(q,e1)); float w=ph+u_t*2.2/pow(rr,1.5)*2.5; float n=vnoise(vec3(cos(w)*rr*1.6,sin(w)*rr*1.6,rr*3.0))*0.55+vnoise(vec3(rr*9.0,3.0,cos(w)*2.0))*0.45;
			float den=smoothstep(2.6,3.3,rr)*smoothstep(11.0,6.0,rr)*(0.25+1.1*n); vec3 tv=normalize(cross(dn,q)); float dop=pow(1.0+0.45*dot(tv,-v),3.0);
			vec3 dc=mix(vec3(1.0,0.95,0.85),disk_col,smoothstep(2.8,7.0,rr))*dop*(4.2/rr)*1.1; float al=clamp(den*0.9,0.0,1.0)*disk; col+=tr*al*dc; tr*=1.0-al; } }
		v+=-1.5*h2*np/pow(dot(np,np),2.5)*st; pos=np; if(tr<0.03) break;
	}
	if(!cap){ vec3 s=normalize(v); vec2 uv=vec2(atan(-s.z,s.x)*0.159155+0.5,acos(clamp(s.y,-1.0,1.0))*0.31831); col+=tr*textureLod(sky,uv,0.0).rgb; vec3 g=floor(s*180.0); float st=h31(g); col+=tr*step(0.9985,st)*0.8*smoothstep(0.5,0.1,length(fract(s*180.0)-0.5)); }
	float edge=dist>R?smoothstep(R,R*0.8,b):1.0; ALBEDO=col; ALPHA=edge*fade;
}
