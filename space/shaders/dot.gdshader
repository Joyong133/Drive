shader_type spatial;
render_mode unshaded,cull_disabled,depth_draw_never,blend_add,skip_vertex_transform;
#include "celestial.gdshaderinc"
uniform vec3 color : source_color=vec3(1.0); uniform float gain=1.0; varying float v_r;
void vertex(){ v_r=VERTEX.x; v_dir=cel_dir(VERTEX); POSITION=cel_project(v_dir,VIEW_MATRIX,PROJECTION_MATRIX); }
void fragment(){ ALBEDO=mix(color,vec3(1.0),exp(-v_r*v_r*20.0)*0.6)*exp(-v_r*v_r*6.0)*gain; }
