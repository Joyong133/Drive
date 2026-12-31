shader_type spatial;
render_mode unshaded,blend_add,cull_disabled,depth_draw_never;
uniform vec3 tint : source_color=vec3(0.35,0.6,0.9);
void fragment(){ float f=pow(1.0-abs(dot(normalize(NORMAL),normalize(VIEW))),3.0); ALBEDO=tint*(0.008+f*0.10); }
