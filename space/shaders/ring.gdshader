shader_type spatial;
render_mode unshaded,cull_disabled,depth_draw_never,blend_mix,skip_vertex_transform;
global uniform mat4 u_frame;
uniform sampler2D ring_tex : source_color,repeat_disable,filter_linear_mipmap_anisotropic;
uniform vec3 p_dir; uniform float dist; uniform vec2 ring_r; uniform mat3 rot; uniform vec3 sun_dir; uniform vec3 sun_col : source_color=vec3(1.0);
varying vec3 v_p; varying float v_u;
void vertex(){ // VERTEX: x=0..1 반경, y=각도
	float r=mix(ring_r.x,ring_r.y,VERTEX.x); vec3 l=vec3(cos(VERTEX.y),0.0,sin(VERTEX.y))*r; v_p=l*rot; v_u=VERTEX.x;
	vec3 w=p_dir*dist+v_p; float s=100.0/max(dist,1.0);
	POSITION=PROJECTION_MATRIX*vec4(mat3(VIEW_MATRIX)*(mat3(u_frame)*w)*s,1.0); POSITION.z=-POSITION.w*0.9999998;
}
void fragment(){
	vec3 w=p_dir*dist+v_p; float t=length(w); vec3 d=w/t; float c=dot(d,p_dir); vec3 pe=(d-p_dir*c)*dist; float b2=dot(pe,pe);
	if(b2<1.0&&c>0.0&&t>dist*c-sqrt(1.0-b2)) discard;
	vec4 k=texture(ring_tex,vec2(v_u,0.5)); float sb=dot(v_p,sun_dir); vec3 sp=v_p-sun_dir*sb; float sh=sb<0.0?smoothstep(0.97,1.02,length(sp)):1.0;
	float grain=0.9; ALBEDO=k.rgb*sun_col*(0.05+1.05*sh)*grain; ALPHA=k.a*0.95;
}
