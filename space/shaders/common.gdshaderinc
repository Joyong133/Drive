// 공용 노이즈 / 조명 함수
float h31(vec3 p){ p=fract(p*0.1031); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z); }
float vnoise(vec3 p){
	vec3 i=floor(p), f=fract(p); f=f*f*(3.0-2.0*f);
	return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),
		mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y),f.z);
}
float fbm(vec3 p,int o){ float a=0.5,s=0.0; for(int i=0;i<o;i++){ s+=a*vnoise(p); p=p*2.03+17.1; a*=0.5; } return s; }
float ridge(vec3 p,int o){ float a=0.5,s=0.0; for(int i=0;i<o;i++){ float n=1.0-abs(vnoise(p)*2.0-1.0); s+=a*n*n; p=p*2.07+9.7; a*=0.5; } return s; }
