shader_type canvas_item;
render_mode blend_disabled,unshaded;
#include "common.gdshaderinc"
uniform int pass_id=0; uniform int kind=0; uniform float seed=0.0; uniform vec3 c0 : source_color; uniform vec3 c1 : source_color; uniform vec3 c2 : source_color; uniform vec3 c3 : source_color; uniform float sea=0.0; uniform float cloud=0.0; uniform float ice=0.0; uniform float crater=0.5;
// kind 0 암석 1 사막 2 지구형 3 얼음 4 용암 5 가스 6 독성/정글 7 수정 8 얼음균열(유로파) 9 유황(이오) 10 얼음거성
float craters(vec3 p,float sc,float den){ vec3 q=p*sc; vec3 i=floor(q); float h=0.0; for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)for(int z=-1;z<=1;z++){ vec3 c=i+vec3(float(x),float(y),float(z)); float k=h31(c+seed); if(k>den) continue; vec3 o=c+0.5+0.6*(vec3(h31(c+3.1),h31(c+7.7),h31(c+11.3))-0.5); float r=0.18+0.32*h31(c+23.0); float d=length(q-o)/r; if(d<1.6) h+=(d<1.0?mix(-0.9,0.45,smoothstep(0.35,1.0,d)):0.45*smoothstep(1.6,1.0,d))*r; } return h; }
float height(vec3 p){
	vec3 w=p+0.35*vec3(fbm(p*1.7+seed,3),fbm(p*1.7+seed+9.0,3),fbm(p*1.7+seed+21.0,3)); float h=fbm(w*1.8+seed*1.3,7);
	if(kind==2||kind==6) h=h*0.85+0.28*ridge(w*3.2+seed,5)*smoothstep(0.42,0.62,h);
	else if(kind==1) h=h*0.7+0.3*ridge(w*2.4+seed,5);
	else if(kind==7) h=h*0.5+0.5*ridge(w*5.0+seed,4);
	else if(kind==4) h=h*0.8+0.2*(1.0-ridge(w*2.6+seed,5));
	else h=h*0.85+0.1*ridge(w*4.0+seed,5);
	if(crater>0.0) h+=crater*(craters(p,3.0,0.35)*0.30+craters(p+5.0,8.0,0.4)*0.22+craters(p+9.0,21.0,0.45)*0.13);
	return clamp(h,0.0,1.0);
}
void fragment(){
	float lo=(UV.x-0.5)*TAU, la=UV.y*PI; vec3 p=vec3(sin(la)*cos(lo),cos(la),-sin(la)*sin(lo)); float lat=abs(p.y); vec4 o=vec4(0.0);
	if(kind==5||kind==10){ // 가스 행성: 휘감기는 띠와 소용돌이
		float am=kind==10?0.25:1.0; vec3 q=p*vec3(2.0,1.0,2.0)+seed; float t1=fbm(q*2.0,5)-0.5; float t2=fbm(vec3(p.x*6.0,p.y*18.0,p.z*6.0)+seed+t1*4.0,5)-0.5;
		vec3 sp=normalize(vec3(cos(seed*3.0),-0.38,sin(seed*3.0))); vec3 dl=p-sp; dl.y*=1.9; float sd=length(dl); float storm=smoothstep(0.24,0.10,sd)*am; float sw=storm*3.0*sin(sd*60.0-atan(dl.y,dl.x*sp.z-dl.z*sp.x)*2.0)*0.12;
		float y=p.y*(kind==10?5.0:9.0)+t1*0.55*am+t2*0.42*am+sw; float b=vnoise(vec3(y*1.6,seed*5.0,2.0))*0.6+vnoise(vec3(y*4.3,seed*2.0,7.0))*0.4; float b2=vnoise(vec3(y*2.6+20.0,seed,1.0));
		vec3 c=mix(c0,c1,smoothstep(0.25,0.75,b)); c=mix(c,c2,smoothstep(0.5,0.9,b2)*0.8); c*=0.88+t2*0.7*am; c=mix(c,c3,storm*0.75*(0.7+0.3*sin(sd*70.0))); c*=1.0-0.25*pow(lat,6.0);
		o=pass_id==0?vec4(c,0.0):vec4(0.0,b*0.3+t2*0.2+0.4,0.0,1.0);
	}else{
		float h=height(p); float m=fbm(p*5.0+seed+40.0,5); float fine=fbm(p*40.0+seed,4); float water=0.0; vec3 c; float em=0.0;
		if(sea>0.0&&h<sea){ water=1.0; float dp=(sea-h)/sea; c=mix(c0*1.5,c0*0.55,smoothstep(0.0,0.35,dp)); if(kind==4){ water=0.0; em=smoothstep(0.0,0.25,dp)*(0.5+0.8*fine); c=c0; } }
		else { float e=(h-sea)/(1.0-sea); c=mix(c1,c2,smoothstep(0.12,0.45,e+(m-0.5)*0.5)); c=mix(c,c3,smoothstep(0.45,0.75,e+(fine-0.5)*0.2)); c*=0.72+0.56*fine;
			if(kind==2||kind==6){ float dry=smoothstep(0.12,0.35,lat)*smoothstep(0.62,0.42,lat); c=mix(c,vec3(0.72,0.60,0.40)*(kind==6?c2*1.6:vec3(1.0)),dry*smoothstep(0.42,0.62,m)*0.75); if(sea>0.0) c=mix(vec3(0.76,0.69,0.5),c,smoothstep(0.0,0.03,e)); }
			if(kind==4){ float cr=pow(ridge(p*6.0+seed,5),2.2); em=smoothstep(0.22,0.5,cr)*smoothstep(0.35,0.1,e); }
			if(kind==7) em=pow(ridge(p*9.0+seed,4),3.0)*0.6; }
		if(kind==8||kind==3){ float cr=ridge(p*3.4+seed+fbm(p*3.0,4)*1.2,6); float k=kind==8?1.0:0.5; c=mix(c,c0,smoothstep(0.60,0.85,cr)*k*0.8); }
		if(kind==9){ c=mix(c1,c2,smoothstep(0.35,0.65,m)); c=mix(c,c3,smoothstep(0.55,0.7,fbm(p*3.0+seed+60.0,5))); float v=craters(p,4.5,0.35); c=mix(c,c0,smoothstep(-0.05,-0.25,v)); em=smoothstep(-0.22,-0.3,v)*0.6; }
		float cap=smoothstep(1.0-ice*0.55,1.0-ice*0.55+0.06,lat+(m-0.5)*0.18+(h-0.5)*0.12); if(ice>0.0){ c=mix(c,vec3(0.92,0.95,1.0),cap); water*=1.0-cap; em*=1.0-cap; }
		float cw=fbm(p*vec3(2.2,3.6,2.2)+seed*2.0+0.9*fbm(p*3.0+seed+4.0,4),7); float cl=smoothstep(0.62-cloud*0.42,0.86-cloud*0.36,cw)*step(0.001,cloud);
		o=pass_id==0?vec4(c,water):vec4(cl,h<sea?sea:h,em,1.0);
	}
	COLOR=o;
}
