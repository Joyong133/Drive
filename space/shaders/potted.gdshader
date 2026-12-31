shader_type spatial;
render_mode cull_disabled,ambient_light_disabled;
uniform sampler2D tex : source_color,filter_linear_mipmap; uniform vec3 fill : source_color=vec3(0.60,0.57,0.53);
global uniform vec4 u_amb : source_color; varying vec3 v_l;
void vertex(){ v_l=fill*(0.55+0.45*NORMAL.y)*(0.45+0.55*smoothstep(0.0,0.4,VERTEX.y))+u_amb.rgb*0.3; }
void fragment(){ vec4 t=texture(tex,UV); if(t.a<0.5) discard; ALBEDO=t.rgb; ROUGHNESS=0.55; EMISSION=t.rgb*v_l; }
