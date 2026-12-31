// 물체 좌표 상자 매핑: 질감 + 법선
vec4 box_tex(sampler2DArray s,float l,vec3 p,vec3 n,float k,out vec3 T,out vec3 B){
	vec3 dx=dFdx(p); vec3 dy=dFdy(p); vec3 a=abs(n); vec2 u,gx,gy;
	if(a.y>a.x&&a.y>a.z){ u=p.xz; gx=dx.xz; gy=dy.xz; T=vec3(1.0,0.0,0.0); B=vec3(0.0,0.0,-1.0); }
	else if(a.x>a.z){ u=p.zy; gx=dx.zy; gy=dy.zy; T=vec3(0.0,0.0,1.0); B=vec3(0.0,1.0,0.0); }
	else { u=p.xy; gx=dx.xy; gy=dy.xy; T=vec3(1.0,0.0,0.0); B=vec3(0.0,1.0,0.0); }
	vec2 f=vec2(k,-k); return textureGrad(s,vec3(u*f,l),gx*f,gy*f);
}
