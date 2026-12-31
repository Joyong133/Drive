shader_type spatial;
render_mode unshaded,blend_add,depth_draw_never,cull_disabled;
global uniform float u_t; varying float v_a;
void vertex(){ float k=fract(VERTEX.x+u_t*0.22); float on=smoothstep(0.35,0.6,0.5+0.5*sin(u_t*0.35)); float a=VERTEX.y*TAU; float r=0.4+k*k*4.5*VERTEX.z; VERTEX=vec3(cos(a)*r,0.5+(k*2.0-k*k)*17.0*on,sin(a)*r); v_a=(1.0-k)*on; POINT_SIZE=clamp(260.0/length((MODELVIEW_MATRIX*vec4(VERTEX,1.0)).xyz)*(0.4+k),1.0,60.0); }
void fragment(){ float r=length(POINT_COORD-0.5)*2.0; ALBEDO=vec3(0.75,0.85,0.95)*v_a*0.22*smoothstep(1.0,0.0,r); }
