#version 330 core
uniform sampler2D A,B;
uniform vec2 size;
uniform float time,phase,ghost,fade,beat;
uniform int style,reverseFlow;
in vec2 uv;
out vec4 pixel;
float hash(vec2 p) {return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float noise(vec2 p) {
 vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
}
float mist(vec2 p) {return .59*noise(p)+.28*noise(2.1*p+vec2(5,9))+.13*noise(4.6*p+vec2(9,2));}
vec3 sampleColor(sampler2D lens,vec2 p,vec2 split) {
 p=clamp(p,.001,.999);
 return vec3(texture(lens,clamp(p+split,.001,.999)).r,texture(lens,p).g,texture(lens,clamp(p-split,.001,.999)).b);
}
void main(){
 float e=clamp(phase,0.,1.);float t=time*.18;vec2 q=uv;
 float cloud=mist(q*vec2(4.7,2.5)+vec2(t*.7,-t*.30));
 vec2 center=vec2(.50+sin(t*.21)*.046,.49+cos(t*.39)*.039);
 vec2 d=(q-center)*vec2(size.x/size.y,1.);float r=length(d);
 float pressure=sin(3.14159*e);
 vec2 flow=vec2(sin(q.y*10.+t*1.7+cloud*4.),cos(q.x*11.-t+cloud*5.));
 if(style==3 && ghost>0. && ((time>78. && time<86.) || (time>96. && time<107.))){
  // The tunnel portrait moves into the left of frame; the trees open on its right.
  // Preserve facial detail while the border refracts across the empty lead room.
  float g=smoothstep(0.,.83,ghost);
  float cut=mix(1.26,.50,g)+.076*(cloud-.50)+.007*sin(12.*q.y+t);
  float w=smoothstep(cut-.13,cut+.10,q.x);
  vec2 pa=q+vec2(.216*g,0.),pb=q-vec2(.224*g,0.);
  float seam=exp(-18.*abs(q.x-cut))*g;
  vec3 left=sampleColor(A,pa+seam*flow*.003,vec2(seam*.0007,0.));
  vec3 right=sampleColor(B,pb-seam*flow*.002,vec2(-seam*.0007,0.));
  vec3 fused=mix(pow(left,vec3(2.15)),pow(right,vec3(2.15)),w);
  fused+=vec3(.019,.010,.034)*seam*(.28+.72*cloud);
  pixel=vec4(pow(max(fused,vec3(0.)),vec3(1./2.15))*fade,1.);return;
 }
 if(style==3){
  vec3 c=texture(A,uv).rgb,other=texture(B,clamp(uv+.0027*flow*ghost,.001,.999)).rgb;
  float y=dot(other,vec3(.2126,.7152,.0722)),cy=dot(c,vec3(.2126,.7152,.0722));
  vec3 tint=mix(other,vec3(.67,.55,.94)*y,.28);
  float veil=(.40+.60*smoothstep(.16,.82,cloud))*(1.-.66*smoothstep(.35,.9,cy));
  c=1.-(1.-c)*(1.-clamp(tint*ghost*veil*1.45,0.,.95));
  pixel=vec4(c*fade,1);return;
 }
 float field,edge,feather;vec2 dir=flow;
 if(style==1){
  field=r+.085*(cloud-.5)+.015*sin(7.*atan(d.y,d.x)+time*.55);edge=mix(-.32,1.84,e);feather=.16;
  dir=normalize(d+.0001)*vec2(size.y/size.x,1.)+.19*flow;
 }else if(style==2){
  field=q.y+.046*sin(12.*q.x+2.6*t+cloud*7.)+.23*(cloud-.5);edge=mix(-.35,1.39,e);feather=.15;
  dir=vec2(.32*sin(26.*q.y+t),1.)*sin(51.*q.y+2.1*t+cloud*6.);
 }else{
  float side=reverseFlow==1?1.-q.x:q.x;field=.83*side+.17*q.y+.36*(cloud-.5);
  edge=mix(-.46,1.46,e);feather=.24;
 }
 float z=edge-field,w=smoothstep(-feather,feather,z);
 float rim=exp(-abs(z)/(style==1?.047:.087))*pressure;
 vec2 refraction=dir*rim*(style==2?.012:.009);
 vec2 ca=refraction*.24;
 vec3 a=sampleColor(A,q+refraction*w,ca),b=sampleColor(B,q-refraction*(1.-w),-ca);
 vec3 linear=mix(pow(max(a,0.),vec3(2.15)),pow(max(b,0.),vec3(2.15)),w);
 vec3 silver=mix(vec3(.21,.105,.36),vec3(.48,.25,.10),smoothstep(.37,.73,cloud));
 linear+=silver*rim*(.048+.037*beat);
 if(style==1){
  float outer=exp(-abs(z-.082)/.009);
  linear+=vec3(.19,.10,.23)*outer*(.055+.045*cloud)*pressure;
 }
 pixel=vec4(pow(max(linear,0.),vec3(1./2.15))*fade,1.);
}
