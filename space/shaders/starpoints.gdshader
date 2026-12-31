shader_type spatial;
render_mode unshaded,cull_disabled,depth_draw_never,blend_add,skip_vertex_transform;
global uniform mat4 u_frame; global uniform float u_t;
uniform vec3 obs; uniform float gain=1.0; uniform float px=1.0; uniform float twinkle=0.0; uniform float stretch=0.0;
varying vec3 v_c;
void vertex(){ // VERTEX=위치(pc), UV2.x=절대등급, COLOR=색
	vec3 r=VERTEX-obs; float d=max(length(r),0.0001); float m=UV2.x+5.0*log(d)/2.302585-5.0; float f=pow(10.0,-0.4*(m-2.2));
	float tw=1.0+twinkle*sin(u_t*(3.0+fract(VERTEX.x*7.3)*6.0)+VERTEX.y*50.0)*0.4;
	float s=clamp(pow(f,0.28)*3.1,1.6,9.0); v_c=COLOR.rgb*clamp(pow(f,0.5)*1.5,0.0,1.6)*gain*tw; if(d<0.02||m>8.0) v_c=vec3(0.0);
	POSITION=PROJECTION_MATRIX*vec4(mat3(VIEW_MATRIX)*(mat3(u_frame)*(r/d))*4000.0,1.0); POSITION.z=-POSITION.w*0.9999998; POINT_SIZE=s*px; if(v_c.x+v_c.y+v_c.z<0.02) POSITION=vec4(2.0,2.0,-1.0,1.0);
}
void fragment(){ vec2 p=POINT_COORD*2.0-1.0; float r=dot(p,p); float g=exp(-r*3.5)*smoothstep(1.0,0.6,r); ALBEDO=mix(v_c,vec3(dot(v_c,vec3(0.4))),exp(-r*9.0)*0.6)*g*1.5; }
