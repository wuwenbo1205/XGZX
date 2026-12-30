"use strict";
const $=id=>document.getElementById(id);
const pack=JSON.parse($('data').textContent);$('data').remove()
const paths={
 school:'M3 21h18 M5 21V9l7-5 7 5v12 M9 21v-6h6v6 M12 4V1h5v2h-5 M11 10h2',
 walk:'M15 5a1.8 1.8 0 1 0-.001-3.6A1.8 1.8 0 0 0 15 5 M5 12l2-4 5-1 3 4 4 1 M12 7l-2 7 4 2 1 5 M10 14l-2 4-4 3',
 orbit:'M2 9l10-5 10 5-10 5z M2 13l10 5 10-5 M2 17l10 5 10-5',
 sun:'M17 12a5 5 0 1 1-10 0 5 5 0 1 1 10 0 M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.6 1.6M17.4 17.4 19 19 M5 19l1.6-1.6M17.4 6.6 19 5',
 sunset:'M2 17h20M6 21h12M17 14a5 5 0 1 0-10 0M12 3v2M4 6l2 2M20 6l-2 2M2 13h2m16 0h2',
 gallery:'M3 4h18v16H3z M3 17l6-6 4 4 3-3 5 5 M16 8a1.3 1.3 0 1 1-.001 0',
 help:'M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0 M9 9c.2-4.4 7.4-3.4 5.8.4C14 11.3 12 11 12 14 M12 17v.4',
 expand:'M4 9V4h5M15 4h5v5M4 15v5h5M15 20h5v-5',
 right:'M5 12h14 M13 6l6 6-6 6',map:'M2 5l6-2 8 3 6-2v15l-6 2-8-3-6 2z M8 3v15M16 6v15',
 pin:'M12 22s8-8.4 8-13a8 8 0 1 0-16 0c0 4.6 8 13 8 13 M15 9a3 3 0 1 1-6 0 3 3 0 0 1 6 0',
 target:'M20 12a8 8 0 1 1-16 0 8 8 0 0 1 16 0 M12 1v5m0 12v5M1 12h5m12 0h5 M12 12v.01',
 fast:'M5 12l7-7 7 7M5 19l7-7 7 7',close:'M5 5l14 14M19 5 5 19',
 mouse:'M5 9a7 7 0 1 1 14 0v6a7 7 0 1 1-14 0z M12 6v4'
}
function svg(name){return '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="'+paths[name]+'"/></svg>'}
for(const el of document.querySelectorAll('[data-icon]'))el.insertAdjacentHTML('afterbegin',svg(el.dataset.icon))
document.querySelector('.logo').innerHTML=svg('school')
const wrap=n=>String(n).padStart(2,'0')
const stops=[
 ['南校门',69,-401,1,7,69,-383,9],
 ['南运动场',26,-302,-59,3,-12,-303,2],
 ['西看台',-70,-321,60,1,-65,-318,9],
 ['钟塔',66,-296,34,18,86,-266,30],
 ['学生食堂',130,-272,-9,9,126,-208,13],
 ['教学楼连廊',-55,-66,101,11,-45,-56,22],
 ['105 样板教室',-20.9,-95.52,-90,-4,-25,-95,22],
 ['环形楼',24,-40,90,13,88,-40,22],
 ['篮球场',228,-43,124,1,228,-43,3],
 ['升旗广场',-44,36,180,6,-45,4,2],
 ['西北校门',-85,134,134,3,-67,117,4],
 ['学生公寓',205,-151,56,10,235,-143,22]
]
const labels=stops.map(s=>s[0])
const fovRad=Math.PI/180,limit=(x,m,M)=>Math.min(M,Math.max(m,x))
const keys=new Set(),stick={x:0,y:0}
let pace=false,game=null,field=null,dirty=true,focus=0,joy=null,toNotice,toHints
const cam={fly:false,yaw:0,pitch:0,x:69,y:-401,z:1.72,span:900,time:0}
const student={x:69,y:-401,yaw:0,pitch:0,ground:.08,h:1.62,stride:0}
const mapCoords=(x,y)=>[(.5+(x-62.5)/607.152)*100,(.5-(y+89.5)/758.94)*100]
const mini=$('miniImage'),scene=$('scene')
$('mapImage').src=mini.src=pack.map
const uiOpen=()=>$('panel').open||$('gallery').open
function signal(s,t=1800){$('notice').textContent=s;$('notice').classList.add('visible');clearTimeout(toNotice);toNotice=setTimeout(()=>$('notice').classList.remove('visible'),t)}
function hint(){
  $('hints').innerHTML=cam.fly?'<span>'+svg('mouse')+'拖动旋转</span><span>滚轮缩放</span><span>点击地点进入</span>':'<span><kbd>W A S D</kbd> 移动</span><span>'+svg('mouse')+'拖动环视</span><span><kbd>Shift</kbd> 快走</span>'
  clearTimeout(toHints);$('hints').classList.remove('hide')
}
function hideSoon(){if(toHints)return;toHints=setTimeout(()=>$('hints').classList.add('hide'),4800)}
function altitude(x,y){
  const {x:ox,y:oy,w,h,step}=pack.grid
  const px=Math.round((x-ox)/step),py=Math.round((y-oy)/step)
  if(px<0||px>=w||py<0||py>=h)return 255
  return field[py*w+px]
}
function nearest(x,y){
 if(altitude(x,y)!==255)return [x,y]
 for(let k=1;k<=90;k++)for(let i=0;i<k*7;i++){
   const a=i*6.283/(k*7),px=x+k*.2*Math.sin(a),py=y+k*.2*Math.cos(a)
   if(altitude(px,py)!==255)return [px,py]
 }
 return [69,-401]
}
function position(){
 updateGuide();refreshSeat()
 let best=Infinity
 const s=student
 for(let n=0;n<stops.length;n++){
   const site=stops[n],r=Math.min(Math.hypot(site[1]-s.x,site[2]-s.y),Math.hypot(site[5]-s.x,site[6]-s.y))
   if(r<best){best=r;focus=n}
 }
 if(s.x<-18&&s.x>-32&&s.y<-89.6&&s.y>-102)focus=6
 else if(focus===6)focus=5
 if(s.x<36&&s.x>-62&&s.y<-213&&s.y>-393)focus=1
 if(s.x<-61&&s.x>-76&&s.y<-263&&s.y>-344)focus=2
 let label=labels[focus]
 if(s.y>17&&s.x>76)label='县体育场'
 else if(s.y>70&&s.x>3)label='县体育馆'
 else if(s.y>-377&&s.y<-299&&s.x>48)label='南门大道'
 else if(s.y>-205&&s.y<-80&&s.x>60&&s.x<100)label='文化广场'
 else if(s.y>74&&s.y<105&&s.x<5)label='入口广场'
 $('place').textContent=cam.fly?'校园全景':label
 $('eyebrow').textContent=cam.fly?'鸟瞰模式':'当前位置'
 const [mx,my]=mapCoords(s.x,s.y)
 const w=$('mini').clientWidth*5.4
 for(const el of [mini,$('miniLine')]){
   el.style.width=w+'px';el.style.transform='translate('+(-mx)+'%,'+(-my)+'%)'
 }
 $('miniLine').style.height=(w*1.25)+'px'
 document.body.style.setProperty('--bearing',s.yaw+'rad');$('here').style.left=mx+'%';$('here').style.top=my+'%'
}
function stopMove(){
 keys.clear();stick.x=stick.y=0;joy=null;drag=null;document.querySelector('#stick i').style.transform='none'
}
function fly(enabled){
 if(!game)return
 stopMove();document.exitPointerLock?.();cam.fly=enabled
 document.body.classList.toggle('fly',enabled)
 for(const el of [$('walk'),$('aerial')]){let on=(el.id==='aerial')===enabled;el.classList.toggle('active',on);el.setAttribute('aria-pressed',on)}
 if(enabled){
  autoWalk(false)
  const portrait=innerWidth<innerHeight
  Object.assign(cam,{x:62,y:-81,z:2,yaw:portrait?-.115:-1.064,pitch:portrait?-1.28:-.92,span:portrait?Math.max(592,800*innerWidth/innerHeight):Math.max(820,558*innerWidth/innerHeight)})
 }
 else Object.assign(cam,{x:student.x,y:student.y,z:student.ground+student.h,yaw:student.yaw,pitch:student.pitch})
 $('travel').lastElementChild.hidden=enabled
 hint();toHints=0;position();dirty=true
}
function go(i,quiet=false){
 if(!game)return
 $('panel').close()
 clearGuide();if(seat)standUp()
 clearTimeout(toNotice);$('notice').classList.remove('visible')
 let [name,x,y,a,p]=stops[i]
 if(!i&&innerWidth<innerHeight*.78){y=-410;a=-2.6;p=3}
 ;[x,y]=nearest(x,y)
 Object.assign(student,{x,y,yaw:a*fovRad,pitch:p*fovRad,ground:altitude(x,y)*.04,stride:0})
 fly(false);focus=i
 if(!quiet)signal(name+(i===6?' · 室内为示意复原':''));scene.focus({preventScroll:true})
}
function tick(delta){
 if(!game||uiOpen())return false
 const pressed=k=>Number(keys.has(k))
 let x=pressed('KeyD')-pressed('KeyA')+stick.x,y=pressed('KeyW')-pressed('KeyS')-stick.y
 const turn=pressed('ArrowRight')-pressed('ArrowLeft'),tilt=pressed('ArrowUp')-pressed('ArrowDown')
 let magnitude=Math.hypot(x,y)
 if(automatic){
  if(!magnitude&&!turn&&!tilt)return followPath(delta)
  autoWalk(false)
 }
 if(!magnitude&&!turn&&!tilt)return false
 if(!cam.fly&&seat&&magnitude){standUp();return true}
 if(cam.fly){
   cam.yaw+=(turn||x)*delta*1.24
   cam.pitch=limit(cam.pitch+(tilt||y)*delta,-1.54,-.34);return true
 }
 const s=student
 s.yaw+=turn*delta*1.52;s.pitch=limit(s.pitch+tilt*delta*1.26,-1.36,1.39)
 if(magnitude>1){x/=magnitude;y/=magnitude}
 const speed=(keys.has('ShiftLeft')||keys.has('ShiftRight')||pace)?5.4:2.18
 const steps=Math.max(1,Math.ceil(delta*speed/.075))
 const dx=(Math.cos(s.yaw)*x+Math.sin(s.yaw)*y)*delta*speed/steps,dy=(Math.cos(s.yaw)*y-Math.sin(s.yaw)*x)*delta*speed/steps
 const before=[s.x,s.y];let height=altitude(s.x,s.y)
 for(let i=0;i<steps;i++){
   let z=altitude(s.x+dx,s.y)
   if(z<255&&Math.abs(height-z)<=13){s.x+=dx;height=z}
   z=altitude(s.x,s.y+dy)
   if(z<255&&Math.abs(height-z)<=13){s.y+=dy;height=z}
 }
 s.stride+=Math.hypot(s.x-before[0],s.y-before[1])
 Object.assign(cam,{x:s.x,y:s.y,yaw:s.yaw,pitch:s.pitch})
 hideSoon();return true
}
let then=0,renderedAt=-10,fpsHistory=0,lastStep=0,lastMove=-1000;
function frame(t){
 const delta=Math.min(.12,(t-then)*.001);then=t
 if(document.hidden||uiOpen()||!game)return
 const moved=tick(delta)
 if(moved)dirty=true
 if(!cam.fly){
   let floor=seat ? .496 : .04*altitude(student.x,student.y)
   student.ground+=(floor-student.ground)*(1-Math.exp(-16*delta))
   const bob=student.stride!==lastStep&&!matchMedia('(prefers-reduced-motion: reduce)').matches?Math.sin(student.stride*6.8)*.016:0;lastStep=student.stride
   const next=student.h+student.ground+bob
   if(Math.abs(cam.z-next)>.001){cam.z=next;dirty=true}
 }
 if(dirty)lastMove=t
 const resting=t-lastMove>230
 if(!dirty&&game.resting===resting&&(game.minimal||cam.fly||t-renderedAt<128))return
 game.resting=resting
 if(moved&&!game.minimal&&delta>.042){fpsHistory++;if(fpsHistory>15&&game.quality>.69){game.quality=Math.max(.68,game.quality-.12);fpsHistory=0}}
 else if(fpsHistory>0)fpsHistory--
 if(dirty)position()
 game.render(cam,t*.001)
 if(cam.fly){
   const seen=[]
   for(const b of $('flight').children){
    const k=Number(b.dataset.i),s=stops[k],[x,y]=game.point(s[5],s[6],s[7])
    const hide=seen.some(p=>Math.abs(x-p[0])<(innerWidth<650?67:107)&&Math.abs(y-p[1])<39)||y<95||y>innerHeight-74||x<35||x>innerWidth-35
    b.hidden=hide;if(hide)continue
    b.style.left=x+'px';b.style.top=y-12+'px';seen.push([x,y])
   }
 }
 renderedAt=t;dirty=false
}
function loop(t){frame(t);requestAnimationFrame(loop)}
function readyDialog(){
 stopMove();document.exitPointerLock?.()
}
function panel(page){
 readyDialog()
 const map=page==='map'
 $('panel').className=map?'':'narrow';$('places').hidden=!map;$('tips').hidden=map;$('ways').hidden=!map
 $('title').textContent=map?'前往地点':page==='light'?'校园光照':'漫游操作'
 $('overline').textContent=map?'CAMPUS MAP':page==='light'?'DAYLIGHT':'CONTROLS'
 if(map){
   chooseWay(!!guidance)
   for(const el of document.querySelectorAll('#places button'))el.classList.toggle('selected',+el.dataset.i===(guidance?guidance.i:focus))
 }else if(page==='light'){
   $('tips').innerHTML='<div id="modeList"></div><p>选择模拟时段，查看同一位置的光线与树影变化。</p>'
   for(const [i,desc] of ['清晨','正午','傍晚'].entries()){
    const b=document.createElement('button');b.textContent=desc;b.className=cam.time===i?'selected':''
    b.onclick=()=>{cam.time=i;$('day').innerHTML=svg(i===2?'sunset':'sun');$('panel').close();dirty=true;signal(desc)};$('modeList').append(b)
   }
 }else{
  $('tips').innerHTML=[['移动','W A S D  /  左侧摇杆'],['环视','拖动画面或使用方向键'],['快走','按住 Shift  /  双箭头'],['锁定视线','按 F，Esc 解锁'],['前往地点','按 M 打开地图'],['自动步行','开启步行引导后按 G'],['就座或起身','在 105 内按 E 或点屏幕按钮'],['返回南门','按 R'],['鸟瞰','拖动旋转，滚轮或双指缩放']].map(r=>'<div class="row"><b>'+r[0]+'</b><span>'+r[1]+'</span></div>').join('')+
   '<p>在地图中先选「步行引导」，再选 105 样板教室。跟着金色箭头走，或点「自动走」。手动移动或转向可随时接管。点 × 结束引导。</p><p>依据公开影像近似建模。教室、牌示、树木、出入口和陈设含示意补建，仅用于虚拟游览。图集保留了旧版渲染和参考链接。</p>'
 }
 $('panel').showModal()
}
for(const [i,s] of stops.entries()){
 for(const where of ['stops','dots','flight']){
   if(where==='flight'&&[2,7].includes(i))continue
   const b=document.createElement('button');b.dataset.i=i;b.onclick=()=>where!=='flight'&&walkChoice?startGuide(i):go(i);b.title=s[0]
   if(where==='dots'){
     const [x,y]=mapCoords(s[5],s[6]);b.style.top=y+'%';b.style.left=x+'%';b.textContent=wrap(i+1);b.setAttribute('aria-label',s[0])
   }else if(where==='flight')b.textContent=s[0]
   else b.innerHTML='<span>'+wrap(i+1)+'</span>'+s[0]+svg('right')
   $(where).append(b)
 }
}
for(const dialog of document.querySelectorAll('dialog')){
 dialog.querySelector('.exit').onclick=()=>dialog.close()
 dialog.addEventListener('click',e=>{if(e.target===dialog&&dialog=== $('panel'))dialog.close()})
 dialog.addEventListener('close',()=>{dirty=true;stopMove();scene.focus({preventScroll:true})})
}
async function inflate(str){
 const bytes=Uint8Array.fromBase64?Uint8Array.fromBase64(str):Uint8Array.from(atob(str),c=>c.charCodeAt(0))
 return new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
}
async function gallery(){
 readyDialog()
 $('gallery').showModal()
 if(!$('album').srcdoc)$('album').srcdoc=new TextDecoder().decode(await inflate(pack.album))
}
$('guideMe').onclick=()=>chooseWay(true);$('direct').onclick=()=>chooseWay(false)
$('sit').onclick=sitDown;$('cancel').onclick=clearGuide
$('follow').onclick=()=>autoWalk(!automatic)
for(const id of ['openMap','mini','goto'])$(id).onclick=()=>panel('map')
$('walk').onclick=()=>fly(false);$('aerial').onclick=()=>fly(true)
$('day').onclick=()=>panel('light');$('help').onclick=()=>panel('help');$('photos').onclick=gallery
$('forward').onclick=()=>go((focus+1)%stops.length)
$('expand').onclick=async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen()}catch{signal('当前窗口不支持全屏')}}
$('dash').onclick=()=>{pace=!pace;$('dash').classList.toggle('active',pace);signal(pace?'快走':'步行')}
$('lock').onclick=async()=>{try{if(!document.pointerLockElement)await scene.requestPointerLock();else document.exitPointerLock()}catch{signal('请拖动画面环视')}}
document.onpointerlockchange=()=>{$('lock').classList.toggle('active',!!document.pointerLockElement);if(document.pointerLockElement)signal('移动鼠标环视 · Esc 解锁')}
function zoom(k){if(cam.fly){cam.span=limit(cam.span*k,95,Math.max(1280,800*innerWidth/innerHeight));dirty=true}}
$('closer').onclick=()=>zoom(.8);$('farther').onclick=()=>zoom(1.25)
scene.onwheel=e=>{if(cam.fly){e.preventDefault();zoom(Math.exp(limit(e.deltaY*.0012,-.38,.38)))}}
addEventListener('keydown',e=>{
 if(uiOpen()||!game||e.ctrlKey||e.altKey||e.metaKey)return
 if(['KeyW','KeyS','KeyA','KeyD','ArrowLeft','ArrowRight','ArrowUp','ArrowDown','ShiftLeft','ShiftRight'].includes(e.code)){keys.add(e.code);e.preventDefault();return}
 if(e.repeat)return
 if(e.code==='KeyE'&&!cam.fly)sitDown()
 if(e.code==='KeyG'&&guidance&&!cam.fly)autoWalk(!automatic)
 if(e.code==='KeyM')panel('map')
 if(e.code==='KeyR')go(0)
 if(e.code==='KeyF'&&!cam.fly)$('lock').click()
 if(e.code==='Escape'&&cam.fly)fly(false)
})
addEventListener('keyup',e=>keys.delete(e.code))
addEventListener('blur',stopMove)
document.addEventListener('visibilitychange',()=>{stopMove();dirty=true})
addEventListener('resize',()=>{dirty=true})
const pointers=new Map()
function gap(){const [a,b]=pointers.values();return Math.hypot(a.x-b.x,a.y-b.y)}
function turnBy(dx,dy,follow=false){
  if(automatic&&(Math.abs(dx)+Math.abs(dy))>1)autoWalk(false)
  let factor=follow?.0021:(Math.min(1.3,900/innerWidth)*.0046)
  if(cam.fly){cam.yaw+=dx*.005;cam.pitch=limit(cam.pitch-dy*.005,-1.53,-.28)}
  else{
    student.yaw+=dx*factor*(follow?1:-1);student.pitch=limit(student.pitch+dy*factor*(follow?-1:1),-1.42,1.42)
    cam.yaw=student.yaw;cam.pitch=student.pitch
  }
  dirty=true;hideSoon()
}
document.addEventListener('mousemove',e=>{if(document.pointerLockElement===scene&&!cam.fly)turnBy(e.movementX,e.movementY,true)})
scene.onpointerdown=e=>{if(document.pointerLockElement)return;scene.setPointerCapture(e.pointerId);pointers.set(e.pointerId,{x:e.clientX,y:e.clientY})}
scene.onpointermove=e=>{
 const p=pointers.get(e.pointerId);if(!p||document.pointerLockElement)return
 const before=pointers.size===2?gap():0,dx=e.clientX-p.x,dy=e.clientY-p.y;p.x=e.clientX;p.y=e.clientY
 if(pointers.size===1)turnBy(dx,dy)
 if(pointers.size===2&&cam.fly&&before>1&&gap()>1)zoom(before/gap())
}
scene.onlostpointercapture=scene.onpointerup=scene.onpointercancel=e=>pointers.delete(e.pointerId)
const pad=$('stick')
function moveStick(e){
 if(joy!==e.pointerId)return
 const r=pad.getBoundingClientRect();let x=e.clientX-r.left-r.width/2,y=e.clientY-r.top-r.height/2,L=Math.max(1,Math.hypot(x,y)/(r.width*.32))
 x/=L;y/=L;stick.x=x/(r.width*.32);stick.y=y/(r.width*.32);pad.firstElementChild.style.transform='translate('+x+'px,'+y+'px)'
}
pad.onpointerdown=e=>{joy=e.pointerId;pad.setPointerCapture(joy);moveStick(e)}
pad.onpointermove=moveStick
pad.onlostpointercapture=pad.onpointerup=pad.onpointercancel=e=>{if(joy===e.pointerId){joy=null;stick.x=stick.y=0;pad.firstElementChild.style.transform='none'}}
function unavailable(e){
 console.error(e);document.body.classList.remove('ready')
 $('loader').innerHTML='<strong>实时场景暂时不可用</strong><span>请开启浏览器硬件加速，或使用新版 Edge / Chrome</span><button>浏览原版图集</button><button>重新加载</button>'
 $('loader').querySelector('button').onclick=gallery;$('loader').lastChild.onclick=()=>location.reload()
}
scene.addEventListener('webglcontextlost',e=>{e.preventDefault();game=null;unavailable('context lost')})
async function init(){
 const [raw,heights,ao]=await Promise.all([inflate(pack.geo),inflate(pack.floor),inflate(pack.ao)])
 field=new Uint8Array(heights);game=new CampusGL(scene,pack.layout,raw,new Uint8Array(ao))
 pack.geo=pack.floor=pack.ao=pack.layout=null
 go(0,true);frame(performance.now())
 document.body.classList.add('ready')
 if(matchMedia('(pointer:coarse)').matches)signal('左手移动 · 右手拖动环视',3400)
 requestAnimationFrame(loop)
}
init().catch(unavailable)

