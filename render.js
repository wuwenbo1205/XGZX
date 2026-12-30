// Static architecture in spatial tiles. Trees share meshes, with per-instance selection.
class CampusGL{
 constructor(canvas,model,raw,ao){
  this.canvas=canvas;const gl=this.gl=canvas.getContext('webgl2',{antialias:true,alpha:false,depth:true,powerPreference:'high-performance'});
  if(!gl)throw Error('此浏览器未开启 WebGL 2');
  const shader=(kind,text)=>{
    const p=gl.createShader(kind);gl.shaderSource(p,text);gl.compileShader(p);
    if(!gl.getShaderParameter(p,gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(p));return p;
  };
  function program(vs,fs){
    const p=gl.createProgram();gl.attachShader(p,shader(gl.VERTEX_SHADER,vs));gl.attachShader(p,shader(gl.FRAGMENT_SHADER,fs));gl.linkProgram(p);
    if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p));
    const uniforms={};for(let i=0;i<gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);i++){
      const info=gl.getActiveUniform(p,i);uniforms[info.name]=gl.getUniformLocation(p,info.name)
    }
    return {p,u:uniforms}
  }
  this.object=program(landscapeVS,landscapeFS);this.sun=program(landscapeVS,depthFS);this.sky=program(horizonVS,horizonFS)
  const tex=(unit)=>{const t=gl.createTexture();gl.activeTexture(gl.TEXTURE0+unit);gl.bindTexture(gl.TEXTURE_2D,t);for(let a of [gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER])gl.texParameteri(gl.TEXTURE_2D,a,gl.LINEAR);return t}
  tex(0);let rnd=24116;const noise=new Uint8Array(65536);for(let i=0;i<noise.length;i++){rnd=(1664525*rnd+1013904223)>>>0;noise[i]=rnd>>>24}
  gl.texImage2D(gl.TEXTURE_2D,0,gl.R8,256,256,0,gl.RED,gl.UNSIGNED_BYTE,noise);gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR)
  tex(2);gl.pixelStorei(gl.UNPACK_ALIGNMENT,1);gl.texImage2D(gl.TEXTURE_2D,0,gl.R8,1401,1776,0,gl.RED,gl.UNSIGNED_BYTE,ao)
  const depth=tex(1);this.size=Math.min(2048,gl.getParameter(gl.MAX_TEXTURE_SIZE));
  gl.texImage2D(gl.TEXTURE_2D,0,gl.DEPTH_COMPONENT24,this.size,this.size,0,gl.DEPTH_COMPONENT,gl.UNSIGNED_INT,null);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_COMPARE_FUNC,gl.LEQUAL);
  this.fb=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,this.fb);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,depth,0);
  gl.drawBuffers([gl.NONE]);gl.readBuffer(gl.NONE)
  if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error('阴影缓冲不可用')
  gl.bindFramebuffer(gl.FRAMEBUFFER,null)
  function geometry(r,plants=0){
    const vao=gl.createVertexArray();gl.bindVertexArray(vao)
    const bind=(attr,size,type,normalized,step,offset)=>{gl.enableVertexAttribArray(attr);gl.vertexAttribPointer(attr,size,type,normalized,step,offset)}
    gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,new Uint8Array(raw,r.offset,r.n*16),gl.STATIC_DRAW)
    bind(0,3,gl.FLOAT,false,12,0);bind(1,4,gl.UNSIGNED_BYTE,true,4,r.n*12)
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint8Array(raw,r.offset+r.n*16,r.t*12),gl.STATIC_DRAW)
    let inst=null;
    if(plants){
      inst=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,inst);gl.bufferData(gl.ARRAY_BUFFER,plants*32,gl.DYNAMIC_DRAW)
      bind(2,4,gl.FLOAT,false,32,0);bind(3,4,gl.FLOAT,false,32,16);gl.vertexAttribDivisor(2,1);gl.vertexAttribDivisor(3,1)
    }
    gl.bindVertexArray(null)
    const box=new C3.Box3(new C3.Vector3(...r.box.slice(0,3)),new C3.Vector3(...r.box.slice(3)))
    return {vao,inst,box,near:r.t*3,far:r.far*3,dyn:plants?new Float32Array(plants*8):null}
  }
  this.static=model.sections.map(s=>geometry(s));this.trees=model.forest.map(f=>({hi:geometry(f.hi,f.poses.length),lo:geometry(f.lo,f.poses.length),poses:f.poses}))
  this.frustum=new C3.Frustum();this.bound=new C3.Sphere();this.view=new C3.PerspectiveCamera(60,1,.095,1130);this.view.up.set(0,0,1)
  this.orbit=new C3.OrthographicCamera(-400,400,250,-250,1,3000);this.orbit.up.set(0,0,1)
  this.illum=new C3.OrthographicCamera(-90,90,90,-90,5,2200);this.illum.up.set(0,0,1)
  this.vp=new C3.Matrix4();this.lightVP=new C3.Matrix4();this.direction=new C3.Vector3();this.last=null
  this.mode=0;this.pulse=0;this.fly=false;this.minimal=!!gl.getExtension('WEBGL_debug_renderer_info')&&/swiftshader|llvmpipe/i.test(gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL))
  this.quality=this.minimal?.74:1
  this.trail=program(header+`
   layout(location=0) in vec4 mark;
   uniform mat4 VP;
   out float tone;
   void main(){tone=mark.w;gl_Position=VP*vec4(mark.xyz,1.);}`,
   header+`
   in float tone; out vec4 pixel;
   void main(){pixel=vec4(mix(vec3(.12,.26,.245),vec3(1.,.817,.327),tone),1.);}`)
  this.pathCount=0
  this.trailVAO=gl.createVertexArray();gl.bindVertexArray(this.trailVAO)
  this.trailBuf=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,this.trailBuf)
  gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,4,gl.FLOAT,false,16,0)
  gl.bindVertexArray(null)
  gl.disable(gl.CULL_FACE);gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL)
 }
 path(verts){
   const gl=this.gl
   gl.bindBuffer(gl.ARRAY_BUFFER,this.trailBuf);gl.bufferData(gl.ARRAY_BUFFER,verts,gl.DYNAMIC_DRAW)
   this.pathCount=verts.length/4
 }
 resize(){
   const d=Math.min(window.devicePixelRatio||1,1.75,Math.sqrt(3100000/(innerWidth*innerHeight)))*(this.resting?1:this.quality)
   const w=Math.round(innerWidth*d),h=Math.round(innerHeight*d)
   if(this.canvas.width!==w||this.canvas.height!==h){this.canvas.width=w;this.canvas.height=h}
 }
 drawWorld(shader,mat,position,shadow=false){
   const {gl,frustum,bound}=this
   gl.useProgram(shader.p);const u=shader.u
   gl.uniformMatrix4fv(u.VP,false,mat.elements)
   frustum.setFromProjectionMatrix(mat)
   gl.uniform1i(u.canopy,0)
   for(const s of this.static){
     if(!frustum.intersectsBox(s.box))continue
     const far=(this.fly&&this.span>310)||s.box.distanceToPoint(position)>(shadow?65:111)
     gl.bindVertexArray(s.vao);gl.drawElements(gl.TRIANGLES,far?s.far:s.near,gl.UNSIGNED_INT,0)
   }
   gl.uniform1i(u.canopy,1)
   const dist=this.minimal?24:52
   for(const {lo,hi,poses} of this.trees){
     let l=0,h=0;
     for(const p of poses){
       bound.center.set(p[0],p[1],p[2]+p[7]*.5);bound.radius=p[7]*.89
       if(!frustum.intersectsSphere(bound))continue
       const m=bound.center.distanceToSquared(position)
       if(!this.fly && m>105000)continue
       if(!this.fly && m<dist*dist && (!shadow||m<625))hi.dyn.set(p,8*h++)
       else lo.dyn.set(p,8*l++)
     }
     for(const [r,k] of [[hi,h],[lo,l]])if(k){
       gl.bindVertexArray(r.vao);gl.bindBuffer(gl.ARRAY_BUFFER,r.inst);gl.bufferSubData(gl.ARRAY_BUFFER,0,r.dyn,0,8*k)
       gl.drawElementsInstanced(gl.TRIANGLES,r.near,gl.UNSIGNED_INT,0,k)
     }
   }
   gl.bindVertexArray(null)
 }
 render(params,clock){
   const {gl,canvas,direction,view,orbit,illum,lightVP,vp}=this
   this.resize();const ratio=canvas.width/canvas.height
   this.fly=params.fly;this.span=params.span
   const c=this.fly?orbit:view,focus=new C3.Vector3(params.x,params.y,params.z)
   const {yaw,pitch,span,time}=params
   const forward=new C3.Vector3(Math.sin(yaw)*Math.cos(pitch),Math.cos(yaw)*Math.cos(pitch),Math.sin(pitch))
   if(this.fly){
     orbit.left=-span/2;orbit.right=span/2;orbit.top=span/ratio*.5;orbit.bottom=-orbit.top
     c.position.copy(focus).addScaledVector(forward,-1350)
     c.lookAt(focus)
   }else{
     c.fov=ratio<1?76:63;c.aspect=ratio;c.position.copy(focus);c.lookAt(focus.clone().add(forward))
   }
   c.updateMatrixWorld();c.updateProjectionMatrix();vp.multiplyMatrices(c.projectionMatrix,c.matrixWorldInverse)
   direction.set(...[[.52,-.69,.83],[-.32,.2,1.25],[-.87,-.52,.35]][time]).normalize()
   const range=this.fly?Math.min(1090,Math.max(300,span/ratio*1.85,span*1.45)):186
   if(!this.last||this.last.distanceTo(focus)>range*.146||this.mode!==time||this.range!==range){
     this.mode=time;this.range=range;this.last=focus.clone()
     illum.left=illum.bottom=-range*.5;illum.top=illum.right=range*.5
     illum.position.copy(focus).addScaledVector(direction,1090);illum.lookAt(focus);illum.updateMatrixWorld();illum.updateProjectionMatrix()
     lightVP.multiplyMatrices(illum.projectionMatrix,illum.matrixWorldInverse)
     gl.bindFramebuffer(gl.FRAMEBUFFER,this.fb);gl.viewport(0,0,this.size,this.size);gl.clear(gl.DEPTH_BUFFER_BIT)
     gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(1.45,2)
     this.drawWorld(this.sun,lightVP,focus,true)
     gl.disable(gl.POLYGON_OFFSET_FILL);gl.bindFramebuffer(gl.FRAMEBUFFER,null)
   }
   gl.viewport(0,0,canvas.width,canvas.height);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT)
   const setup=shader=>{
     gl.useProgram(shader.p);const u=shader.u
     gl.uniform3fv(u.eye,c.position.toArray());gl.uniform3fv(u.lightDir,direction.toArray());gl.uniform1i(u.randomMap,0)
     gl.uniform1f(u.dusk,Number(time===2));gl.uniform1f(u.noon,Number(time===1));gl.uniform1f(u.zoomed,Number(this.fly));gl.uniform1f(u.cycle,clock)
     return u
   }
   const sky=setup(this.sky)
   gl.uniformMatrix4fv(sky.invVP,false,vp.clone().invert().elements)
   gl.depthMask(false);gl.drawArrays(gl.TRIANGLES,0,3);gl.depthMask(true)
   const u=setup(this.object)
   gl.uniform1i(u.sunMap,1);gl.uniform1i(u.occlusion,2);gl.uniform1f(u.shadowSpan,range);gl.uniformMatrix4fv(u.sunVP,false,lightVP.elements)
   this.drawWorld(this.object,vp,focus)
   if(!this.fly&&this.pathCount){
     gl.useProgram(this.trail.p);gl.uniformMatrix4fv(this.trail.u.VP,false,vp.elements)
     gl.bindVertexArray(this.trailVAO);gl.drawArrays(gl.TRIANGLES,0,this.pathCount)
     gl.bindVertexArray(null)
   }
 }
 point(x,y,z){
    const v=new C3.Vector3(x,y,z).applyMatrix4(this.vp)
    return [(v.x+1)*innerWidth/2,(1-v.y)*innerHeight/2]
 }
}

