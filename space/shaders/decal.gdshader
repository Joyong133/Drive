shader_type spatial;
// 데칼(100: 표지/포스터, 101: 발광 화면)
render_mode blend_mix,cull_back,depth_draw_never,ambient_light_disabled;
uniform sampler2D tex : source_color,filter_linear_mipmap_anisotropic;
uniform float lamp=1.0; uniform float lampc=1.0; uniform float split=0.6;
global uniform vec4 u_amb : source_color; global uniform vec4 u_suncol : source_color; global uniform float u_t;
varying vec3 v_b; varying float v_y; varying flat float v_l;
void vertex(){ v_l=UV2.x; v_y=VERTEX.y; v_b=CUSTOM0.rgb*CUSTOM0.rgb*4.0*(VERTEX.z<split?lampc:lamp)+(u_amb.rgb*1.3+u_suncol.rgb*0.05)*CUSTOM0.a; COLOR.rgb=pow(COLOR.rgb,vec3(2.2)); }
void fragment(){
	vec4 t=texture(tex,UV); vec3 c=t.rgb*COLOR.rgb;
	if(v_l>100.5){ ALBEDO=vec3(0.02); ROUGHNESS=0.25; EMISSION=c*(1.15+0.05*sin(v_y*900.0+u_t*5.0)); ALPHA=1.0; }
	else { ALBEDO=c; ROUGHNESS=0.55; EMISSION=c*v_b; ALPHA=t.a; }
}
