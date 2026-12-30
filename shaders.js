const header=`#version 300 es
precision highp float;
precision highp int;
`;
const landscapeVS=header+`
layout(location=0) in vec3 vert;
layout(location=1) in vec4 shade;
layout(location=2) in vec4 plant;
layout(location=3) in vec4 turn;
uniform mat4 VP;
uniform float cycle;
uniform bool canopy;
out vec3 P;
flat out vec3 C;
flat out int surf;
void main(){
  P=vert;
  C=shade.rgb;
  surf=int(shade.a*255.0+.5);
  if(canopy){
    P=plant.xyz+vec3(vert.x*vec2(plant.w,turn.x)+vert.y*turn.yz,vert.z*turn.w);
    float gust=sin(cycle*1.8+P.x*.5+P.y*.33);
    P.x+=gust*vert.z*vert.z*turn.w*.009;
    C*=.84+vert.z*.16;
  }
  gl_Position=VP*vec4(P,1.);
}`;
const depthFS=header+`void main(){}`;
const atmosphere=`
uniform sampler2D randomMap;
uniform vec3 lightDir, eye;
uniform float dusk,cycle,noon;
float noise2(vec2 p) {return texture(randomMap,p/256.).r;}
vec3 mist(){
   return mix(mix(vec3(.83,.904,.972),vec3(.78,.897,.976),noon),vec3(1.,.757,.537),dusk);
}
vec3 heavens(vec3 ray){
   float z=max(0.,ray.z);
   float sun=max(0.,dot(ray,lightDir));
   vec3 blue=mix(mix(vec3(.131,.502,.896),vec3(.07,.427,.806),noon),vec3(.26,.323,.603),dusk);
   vec3 sky=mix(mist(),blue,1.-exp(-z*3.15));
   vec2 p=ray.xy/(z+.065)*1.07+vec2(cycle*.007,0.);
   float t=.56*noise2(p)+.27*noise2(p*2.4)+.115*noise2(5.3*p)+.055*noise2(14.*p);
   float cloud=smoothstep(.54,.78,t)*smoothstep(.025,.29,z);
   sky=mix(sky,mix(vec3(1.,.994,.972),vec3(1.,.792,.616),dusk),cloud*.91);
   sky+=vec3(1.,.82,.52)*(pow(sun,16.)*.15+pow(sun,300.)*.39+smoothstep(.99958,.99984,sun));
   return sky;
}
`;
const landscapeFS=header+atmosphere+`
precision highp sampler2DShadow;
uniform sampler2DShadow sunMap;
uniform sampler2D occlusion;
uniform mat4 sunVP;
uniform float shadowSpan,zoomed;
in vec3 P;
flat in vec3 C;
flat in int surf;
out vec4 pixel;
float grid(vec2 at,float line){
  vec2 fw=fwidth(at);
  vec2 uv=abs(fract(at+.5)-.5);
  vec2 joint=1.-smoothstep(vec2(line),vec2(line)+fw,uv);
  joint*=1.-smoothstep(vec2(.025),vec2(.13),fw);
  return max(joint.x,joint.y);
}
float shadeSun(vec3 p,vec3 n){
  vec4 q=sunVP*vec4(p+n*(.033+shadowSpan*.00022),1.);
  vec3 uv=q.xyz*.5+.5;
  float edge=max(abs(uv.x-.5),abs(uv.y-.5));
  if(edge>=.5||uv.z>1.||uv.z<0.)return 1.;
  float r=1./float(textureSize(sunMap,0).x);
  uv.z-=.000024+shadowSpan*.00000014;
  float shadow=texture(sunMap,uv);
  shadow+=texture(sunMap,uv+vec3(r*.5,r,0.));
  shadow+=texture(sunMap,uv+vec3(-r,-r*.5,0.));
  shadow+=texture(sunMap,uv+vec3(-r*.5,r,0.));
  shadow+=texture(sunMap,uv+vec3(r,-r,0.));
  return mix(shadow*.2,1.,smoothstep(.426,.5,edge));
}
void main(){
  vec3 dp=P-eye;
  float dist=length(dp);
  vec3 ray=dp/dist;
  vec3 n=normalize(cross(dFdx(P),dFdy(P)));
  n*=dot(n,ray)>0.?-1.:1.;
  vec2 uv=abs(n.z)>.68?P.xy:abs(n.x)>.68?P.yz:P.xz;
  vec3 albedo=C;
  float d=clamp(dot(n,lightDir),0.,1.);
  float shadow=d>.005?shadeSun(P,n):0.;
  float ambient=clamp(.78+.13*n.z+.045*n.x,.60,.94);
  float surfaceLight=1.;
  if(P.z<1.7 && surf!=7){
    float cover=texture(occlusion,(P.xy+vec2(220.10,445.10))/vec2(560.2,710.2)).r;
    surfaceLight-=cover*.315*(1.-smoothstep(.16,1.7,P.z));
  }
  if(surf==7){
    float leaf=.7*noise2(P.xy*12.4+P.z*3.)+.3*noise2(uv*35.5);
    albedo*=.85+leaf*.31;
    ambient+=.045;
  }else if(surf==3){
    float blade=noise2(uv*29.+vec2(0,noise2(uv*2.7)*4.));
    albedo*=.766+.24*blade+noise2(uv*1.33)*.145+noise2(uv*.21)*.085;
  }else if(surf==2){
    vec2 t=uv*vec2(2.9,5.8);
    albedo*=(.976+.04*noise2(floor(t)*1.65))*(1.-.078*grid(t,.009));
  }else if(surf==4){
    vec2 t=uv*vec2(1.29,2.58);
    albedo*=(.921+noise2(floor(t)*1.85)*.10+noise2(uv*18.)*.055)*(1.-.19*grid(t,.006));
  }else if(surf==5 || surf==10){
    float grain=noise2(uv*28.78);
    albedo*=.79+.115*noise2(uv*.67)+.28*grain;
  }else if(surf==6||surf==8){
    albedo*=.92+.16*noise2(uv*vec2(9.,1.9));
  }
  vec3 skyLight=mix(vec3(.844,.949,1.068),vec3(.65,.673,.99),dusk);
  vec3 sunshine=mix(mix(vec3(1.08,.923,.714),vec3(1.,.977,.905),noon),vec3(1.32,.713,.351),dusk);
  vec3 color=albedo*(ambient*.834*skyLight+sunshine*(d*shadow*.575))*surfaceLight;
  // Indoors the lamps soften the blue daylight falloff under the upper floors.
  if(P.x>-31.01&&P.x<-18.99&&P.y<-89.74&&P.y>-101.29&&P.z<4.48){
    vec2 delta=mod(P.xy+vec2(25.,95.52)+vec2(1.735,1.65),vec2(3.47,3.3))-vec2(1.735,1.65);
    float pool=.12+.06*exp(-dot(delta,delta)*.86);
    color+=albedo*vec3(1.15,1.,.76)*pool*(.83+.17*n.z);
  }
  float rim=pow(max(0.,1.-abs(dot(n,ray))),3.);
  if(surf==1){
    vec3 refl=reflect(ray,n);
    vec3 env=mix(vec3(.20,.374,.365),mist(),smoothstep(-.24,.14,refl.z));
    env=mix(env,vec3(.23,.59,.82),smoothstep(.17,.9,refl.z));
    float curtain=smoothstep(.2,.7,noise2(vec2(uv.x*6.,8.)));
    color=mix(color,env*(.74+.12*curtain),.24+rim*.46);
    color+=vec3(1.,.9,.68)*pow(max(dot(refl,lightDir),0.),72.)*.68*shadow;
  }
  if(surf==9||surf==12){
    color+=sunshine*pow(max(dot(reflect(ray,n),lightDir),0.),22.)*shadow*.62;
    if(surf==9) color+=C*.22;
  }
  if(surf==13)color=vec3(1.,.974,.8);
  color=mix(vec3(dot(color,vec3(.299,.587,.114))),color,1.1);
  color=color*1.035-.016;
  color=mix(color,mist(),(1.-exp(-dist*(.00092+.0006*dusk)))*(1.-zoomed*.96));
  pixel=vec4(color,1.);
}`;
const horizonVS=header+`
out vec2 coord;
void main(){
  coord=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);
  gl_Position=vec4(coord,1.,1.);
}`;
const horizonFS=header+atmosphere+`
uniform mat4 invVP;
uniform float zoomed;
in vec2 coord;
out vec4 pixel;
void main(){
 if(zoomed>0.){
    pixel=vec4(vec3(.831,.868,.838)*(.989+coord.y*.04-.043*dot(coord,coord)),1.);return;
 }
 vec4 wp=invVP*vec4(coord,.95,1.);
 vec3 ray=normalize(wp.xyz/wp.w-eye);
 vec3 sky=heavens(ray);
 if(ray.z<.16){
    vec2 b=normalize(ray.xy);
    for(int j=0;j<3;j++){
      float i=float(j);
      vec2 uv=b*(7.+i*3.)+36.*i+eye.xy*.00092;
      float y=.026-i*.026+noise2(uv)*.079+noise2(uv*2.36)*.029+noise2(uv*9.)*.009;
      vec3 tint=mix(vec3(.41,.60,.656),vec3(.29,.495,.42),i*.5);
      sky=mix(sky,mix(tint,mist(),.637-i*.168),1.-smoothstep(y-.001,y+.001,ray.z));
    }
    sky=mix(sky,mix(vec3(.515,.638,.404),vec3(.419,.461,.322),dusk),1.-smoothstep(-.034,.006,ray.z));
 }
 pixel=vec4(sky,1.);
}`;
