// Walking guidance follows the same collision grid as the keyboard and touch controllers.
let guidance=null,automatic=false,walkChoice=false,seat=null
const dist2=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1])
const atStudent=()=>[student.x,student.y]
const directionTo=p=>Math.atan2(p[0]-student.x,p[1]-student.y)
function chooseWay(byFoot){
 walkChoice=byFoot
 for(const b of [$('direct'),$('guideMe')]){
  const on=(b.id==='guideMe')===byFoot
  b.classList.toggle('selected',on); b.setAttribute('aria-pressed',on)
 }
 $('overline').textContent=byFoot?'WALKING ROUTE':'CAMPUS MAP'
 $('title').textContent=byFoot?'步行前往':'前往地点'
}
function autoWalk(on){
 automatic=on&&!!guidance
 $('follow').textContent=automatic?'暂停':'自动走'
 $('follow').setAttribute('aria-pressed',!!automatic)
 if(automatic){stopMove();scene.focus({preventScroll:true})}
}
function clearGuide(){
 autoWalk(false);guidance=null
 $('guide').hidden=true;document.body.classList.remove('navigating')
 document.querySelector('#trace polyline').removeAttribute('points')
 document.querySelector('#miniLine polyline').removeAttribute('points')
 if(game)game.pathCount=0
 dirty=true
}
function planTo(i){
 const [,x,y]=stops[i]
 const fromGate=student.y<-383&&Math.abs(student.x-69)<4
 const via=fromGate?(i===6?[[69,-85],[-20.9,-85]]:i===2?[[69,-300],[-12,-300],[-12,-321]]:i>0?[[69,-377]]:[]):[]
 const target=nearest(x,y)
 let line=[atStudent()]
 for(const end of [...via,target]){
   const leg=campusRoute(field,pack.grid,...line.at(-1),...end)
   if(!leg){line=campusRoute(field,pack.grid,...atStudent(),...target);break}
   line.push(...leg.slice(1))
 }
 if(!line){clearGuide();signal('这里暂时没有可走的路线，可在地图中选择直接到达');return}
 const tail=new Float32Array(line.length)
 for(let k=line.length-2;k>=0;k--)tail[k]=tail[k+1]+dist2(line[k],line[k+1])
 guidance={i,line,tail,next:1,delay:0}
 $('guide').hidden=false;document.body.classList.add('navigating')
 $('destination').textContent=labels[i]
 layArrows(line)
 drawRoute()
 dirty=true
}
function startGuide(i){
 $('panel').close()
 clearGuide()
 if(seat)standUp()
 fly(false)
 planTo(i)
 scene.focus({preventScroll:true})
 if(guidance)signal('沿地面箭头走，或点「自动走」',2600)
}
function drawRoute(){
 const {line,next}=guidance
 const points=[atStudent(),...line.slice(next)].map(([x,y])=>mapCoords(x,y).map(v=>v.toFixed(3)).join(',')).join(' ')
 for(const id of ['trace','miniLine'])$(id).firstElementChild.setAttribute('points',points)
}
function distanceToLine(p,a,b){
 const u=b[0]-a[0],v=b[1]-a[1]
 const f=limit(((p[0]-a[0])*u+(p[1]-a[1])*v)/(u*u+v*v||1),0,1)
 return Math.hypot(p[0]-a[0]-u*f,p[1]-a[1]-v*f)
}
function updateGuide(){
 if(!guidance||cam.fly)return
 const g=guidance, p=atStudent(), {line,i}=g
 if(!automatic){
  while(g.next<line.length-1&&dist2(line[g.next],p)<.58)g.next++
  // Recalculate only when the walker departs from the line, never every frame.
  const d=distanceToLine(p,line[g.next-1],line[g.next])
  if(d>1.05 && performance.now()>g.delay){
    planTo(i)
    if(guidance)guidance.delay=performance.now()+680
    return
  }
 }
 const next=line[g.next], metres=dist2(next,p)+g.tail[g.next]
 if(metres<(automatic?.08:.82)){
  const arrived=automatic
  clearGuide()
  if(arrived){
   student.yaw=cam.yaw=stops[i][3]*fovRad
   student.pitch=cam.pitch=stops[i][4]*fovRad
  }
  signal('已到达 · '+labels[i]);return
 }
 $('meters').textContent=Math.ceil(metres)+' 米'
 $('needle').style.transform='rotate('+(directionTo(next)-student.yaw)+'rad)'
 if(!g.prev||dist2(p,g.prev)>.42){drawRoute();g.prev=p}
}
function followPath(dt){
 const g=guidance,s=student
 const target=g.line[g.next],p=atStudent()
 const gap=dist2(target,p)
 const turn=directionTo(target)-s.yaw
 const angle=Math.atan2(Math.sin(turn),Math.cos(turn))
 s.yaw+=limit(angle,-dt*2.52,dt*2.52)
 s.pitch+=(-.073-s.pitch)*(1-Math.exp(-5*dt))
 const fast=pace||keys.has('ShiftLeft')||keys.has('ShiftRight')
 let travel=Math.abs(angle)<.8?Math.min(dt*(fast?5.4:3.24),gap):0
 if(travel>0){
  const count=Math.ceil(travel/.06)
  let y0=altitude(s.x,s.y)
  for(let k=1;k<=count;k++){
   const mix=travel/gap*k/count
   const x=p[0]+(target[0]-p[0])*mix,y=p[1]+(target[1]-p[1])*mix
   const z=altitude(x,y)
   if(z===255||Math.abs(z-y0)>13){
    autoWalk(false);planTo(g.i);signal('已更新路线');return true
   }
   s.x=x;s.y=y;y0=z
  }
  s.stride+=travel
 }
 if(gap-travel<.00001&&g.next<g.line.length-1)g.next++
 Object.assign(cam,{x:s.x,y:s.y,yaw:s.yaw,pitch:s.pitch})
 return true
}
// World-space chevrons have real depth, so a wall or staircase can hide them.
function layArrows(line){
 const verts=[]
 let mark=.72
 for(let k=1;k<line.length;k++){
  const [x,y]=line[k-1],[ex,ey]=line[k],len=Math.hypot(ex-x,ey-y)
  if(len<.001)continue
  const f=(ex-x)/len,h=(ey-y)/len
  while(mark<len){
   const px=x+f*mark,py=y+h*mark
   const z=altitude(px,py)*.04+.074
   for(const layer of [0,1]){
    const width=layer?.227:.272,tip=layer?.21:.27,back=layer?.006:-.075
    const add=(u,v)=>verts.push(px+u*h+v*f,py-u*f+v*h,z+layer*.008,layer)
    for(const side of [-width,width]){
     add(0,tip);add(side,tip-.19);add(0,back)
     add(side,back-.19);add(side,tip-.19);add(0,back)
    }
   }
   mark+=1.92
  }
  mark-=len
 }
 game.path(new Float32Array(verts))
}
// A seated camera uses a real desk beside the central aisle. Keep the last
// clear standing spot so getting up never teleports the player into a chair.
function insideRoom(){
 return student.x>-30.83&&student.x<-19.12&&student.y>-101.03&&student.y<-89.78
}
function standUp(){
 if(!seat)return
 Object.assign(student,seat);seat=null
 document.body.classList.remove('seated')
 fly(false)
}
function sitDown(){
 if(seat){standUp();return}
 if(!insideRoom()||cam.fly||guidance)return
 seat={...student}
 const row=limit(Math.round((student.x+27.59)/1.159),0,5)
 const side=student.y>-95.52?1:-1
 Object.assign(student,{x:-27.59+row*1.159,y:-95.52+1.23*side,ground:.496,h:1.17,pitch:-.195,yaw:-Math.PI/2-side*.142})
 document.body.classList.add('seated')
 fly(false)
}
function refreshSeat(){
 $('sit').hidden=!seat&&!insideRoom()
 $('sit').lastElementChild.textContent=seat?'起身':'坐到课桌前'
}
