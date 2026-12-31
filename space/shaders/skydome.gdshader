shader_type spatial;
render_mode unshaded,cull_disabled,depth_draw_never,blend_mix,skip_vertex_transform;
#include "celestial.gdshaderinc"
uniform sampler2D sky : source_color,repeat_enable,filter_linear; uniform float gain=1.0;
void vertex(){ v_dir=cel_dir(VERTEX); POSITION=cel_project(v_dir,VIEW_MATRIX,PROJECTION_MATRIX); }
void fragment(){ vec3 s=normalize(v_dir); ALBEDO=textureLod(sky,vec2(atan(-s.z,s.x)*0.15915494+0.5,acos(clamp(s.y,-1.0,1.0))*0.31830989),0.0).rgb*gain; }
