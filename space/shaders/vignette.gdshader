shader_type spatial;
render_mode unshaded,depth_test_disabled,depth_draw_never,cull_disabled,skip_vertex_transform;
uniform float amt=0.0; uniform vec4 col : source_color=vec4(0,0,0,1); uniform float flood=0.0; varying vec2 v_p;
void vertex(){ v_p=VERTEX.xy*2.0; POSITION=PROJECTION_MATRIX*vec4(VERTEX.xy*3.2,-0.6,1.0); }
void fragment(){ float r=length(v_p); ALBEDO=col.rgb; ALPHA=max(flood,smoothstep(1.0-amt*0.62,1.25-amt*0.62,r)*step(0.01,amt)); }
