global uniform mat4 u_frame;
uniform vec3 p_dir = vec3(0,0,-1);  // 천체 방향 (항성계 좌표)
uniform float theta = 0.1;          // 덮을 각반경
varying vec3 v_dir;
void cel_basis(vec3 p,out vec3 a,out vec3 b){ a=normalize(cross(p,abs(p.y)<0.9?vec3(0,1,0):vec3(1,0,0))); b=cross(a,p); }
vec4 cel_project(vec3 d,mat4 view,mat4 proj){
	vec4 c=proj*vec4(mat3(view)*(mat3(u_frame)*d)*4000.0,1.0); c.z=-c.w*0.9999998; return c;
}
vec3 cel_dir(vec3 v){ vec3 a,b; cel_basis(p_dir,a,b); float t=v.x*theta; return cos(t)*p_dir+sin(t)*(cos(v.y)*a+sin(v.y)*b); }
