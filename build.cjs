// Node.js, no package installation. Run from any directory.
const fs=require('node:fs'),path=require('node:path'),z=require('node:zlib');
process.chdir(__dirname)
const read=f=>fs.readFileSync(f,'utf8')
const gallery=read('data/gallery.html')
const meta=JSON.parse(read('data/grid.json')),height=fs.readFileSync('data/walk.bin');
const media=JSON.parse(gallery.split('const media=')[1].split(';const cache=')[0])
// A broad and a fine contact-occlusion mask from the 20 cm walkability field.
const W=(meta.w+1)>>1,H=(meta.h+1)>>1,mask=Buffer.alloc(W*H)
const accum=new Uint32Array((W+1)*(H+1))
for(let y=0;y<H;y++)for(let x=0,s=0;x<W;x++){
 const j=x+(W+1)*y;s+=height[2*y*meta.w+2*x]===255?1:0
 accum[j+W+2]=s+accum[j+1]
}
const get=(x,y)=>accum[Math.max(0,Math.min(H,y))*(W+1)+Math.max(0,Math.min(W,x))]
function sample(x,y,r){
 return (get(x+r+1,y+r+1)+get(x-r,y-r)-get(x-r,y+r+1)-get(x+r+1,y-r))/((r*2+1)**2)
}
for(let y=0;y<H;y++)for(let x=0;x<W;x++){
 mask[y*W+x]=Math.min(255,163*sample(x,y,1)+132*sample(x,y,4)+100*sample(x,y,10))
}
const blob={layout:JSON.parse(read('data/layout.json')),grid:meta}
for(let [k,b] of Object.entries({geo:fs.readFileSync('data/scene.bin'),floor:height,ao:mask,album:Buffer.from(gallery)})){
 blob[k]=z.gzipSync(b,{level:6}).toString('base64')
}
blob.map='data:image/webp;base64,'+media[2]
const html=read('shell.html').replace('/*THEME*/',()=>read('style.css'))
.replace('/*BUNDLE*/',()=>['/* '+read('vendor/LICENSE-three.txt')+' */',...['vendor/math','shaders','render','route','path','tour'].map(f=>read(f+'.js'))].join('\n;\n'))
.replace('<!--DATA-->',()=>JSON.stringify(blob))
const file='新干中学-3D漫游.html'
fs.writeFileSync(file,html)
console.log('OK',file,Math.round(Buffer.byteLength(html)/1048576*100)/100,'MiB')

