shader_type spatial;
// 불이 들어오는 플라스틱 단추
render_mode ambient_light_disabled;
uniform vec3 color : source_color=vec3(0.3,0.8,1.0); uniform float press=0.0; varying vec3 v_p;
void vertex(){ v_p=VERTEX; }
void fragment(){ float r=length(v_p.xz)/0.65; float f=pow(1.0-clamp(dot(normalize(NORMAL),normalize(VIEW)),0.0,1.0),3.0); ALBEDO=color*0.25; ROUGHNESS=0.22; SPECULAR=0.6; EMISSION=color*(0.20+0.42*(1.0-smoothstep(0.0,0.95,r))+0.55*smoothstep(0.80,0.92,r)*(1.0-smoothstep(0.92,1.0,r))+press*1.6)+f*0.10; }
