shader_type spatial;
render_mode unshaded,blend_add,cull_disabled,depth_draw_never;
global uniform float u_t; uniform vec4 color : source_color=vec4(0.3,0.8,1.0,0.6);
void fragment(){ float f=0.35+0.65*pow(1.0-abs(dot(normalize(NORMAL),normalize(VIEW))),1.5); ALBEDO=color.rgb*color.a*f*(0.9+0.1*sin(u_t*40.0+FRAGCOORD.y*0.5)); }
