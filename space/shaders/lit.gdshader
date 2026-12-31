shader_type spatial;
// 실내의 움직이는 물체(로봇, 버튼, 장난감): 상수 실내광 + 태양
render_mode cull_disabled,ambient_light_disabled;
uniform vec3 fill : source_color=vec3(0.80,0.77,0.73); uniform vec3 fillc : source_color=vec3(0.42,0.47,0.55); uniform float lamp=1.0; uniform float lampc=1.0; uniform float split=0.6; uniform float rough=0.42; uniform float sky=0.25; uniform vec3 tint : source_color=vec3(1.0);
global uniform vec4 u_amb : source_color;
varying vec3 v_l;
void vertex(){ vec3 w=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; vec3 n=normalize((MODEL_MATRIX*vec4(NORMAL,0.0)).xyz); v_l=(w.z<split?fillc*lampc:fill*lamp)*(0.62+0.38*n.y+0.10*abs(n.x))+u_amb.rgb*sky; COLOR.rgb=pow(COLOR.rgb,vec3(2.2))*tint; }
void fragment(){ float f=pow(1.0-clamp(dot(normalize(NORMAL),normalize(VIEW)),0.0,1.0),4.0); ALBEDO=COLOR.rgb; ROUGHNESS=rough; SPECULAR=0.5; EMISSION=COLOR.rgb*v_l+v_l*(0.03+f*0.25); }
