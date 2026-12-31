shader_type spatial;
render_mode unshaded,cull_disabled,depth_draw_never,blend_add,skip_vertex_transform;
global uniform mat4 u_frame; uniform vec3 obs; uniform vec4 color : source_color=vec4(0.2,0.45,0.8,0.5); uniform float metric=0.0; uniform float scale=1.0;
void vertex(){ vec3 r=VERTEX*scale-obs; vec3 w=mat3(u_frame)*normalize(r)*4000.0; POSITION=PROJECTION_MATRIX*vec4(mat3(VIEW_MATRIX)*w,1.0); POSITION.z=-POSITION.w*0.9999998; }
void fragment(){ ALBEDO=color.rgb*color.a; }
