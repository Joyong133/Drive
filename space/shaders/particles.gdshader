shader_type spatial;
render_mode unshaded,cull_disabled,depth_draw_never,blend_add,skip_vertex_transform;
// 카메라 주위 상자를 감싸 도는 입자: 우주먼지/눈/비/불씨/포자. VERTEX=0..1 난수, UV.x=꼬리(0/1)
uniform vec3 travel; uniform vec3 streak; uniform float box=40.0; uniform vec4 color : source_color=vec4(1.0); uniform float size=3.0; uniform float wob=0.0; uniform float line=0.0; uniform mat3 rot; global uniform float u_t; varying float v_a;
void vertex(){ vec3 c=INV_VIEW_MATRIX[3].xyz; vec3 lc=c*rot; vec3 q=VERTEX*box-travel; q+=wob*vec3(sin(u_t*0.7+VERTEX.y*40.0),sin(u_t*0.5+VERTEX.x*50.0),cos(u_t*0.6+VERTEX.z*30.0)); q=mod(q-lc,vec3(box))-box*0.5; float d=length(q); vec3 w=rot*(q+lc+streak*UV.x); vec4 v=VIEW_MATRIX*vec4(w,1.0); POSITION=PROJECTION_MATRIX*v; v_a=smoothstep(box*0.5,box*0.3,d)*smoothstep(0.4,1.5,d)*(1.0-UV.x*0.9); POINT_SIZE=clamp(size*8.0/max(-v.z,0.3),1.0,size*3.0); }
void fragment(){ vec2 p=POINT_COORD*2.0-1.0; ALBEDO=color.rgb*color.a*v_a*(line>0.5?1.0:smoothstep(1.0,0.3,dot(p,p))); }
