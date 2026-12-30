from palette import *
from buildings import windows,rectroof,annex_roof
import random
from mathutils import Matrix
def radial(b,u,r,z,w,d,h,m):
    b.box(r*cos(u),r*sin(u),z,w,d,h,m,u+pi/2)
def ring():
    # annular courtyard, sector recesses on the west
    org=(88,-40,0)
    b=Batch('环形楼 · 分段内外墙',R,org)
    top=Batch('环形楼 · 放射屋架与天窗',R,org)
    gl=Batch('环形楼 · 中庭玻璃及檐柱',R,org)
    b.disk(0,0,.09,35.1,.38,sand,100)
    b.disk(0,0,.47,14.7,.12,terrace,80)
    for r in (3,5.8,9.9,12.7):b.arc(0,0,.59,r,.24,.034,basalt)
    b.disk(0,0,.614,1.6,.08,basalt)
    for i in range(12):radial(b,i*pi/6,9,.605,.18,11,.02,basalt)
    count=60
    for j in range(count):
        u=(j+.5)*tau/count
        r=32.95
        z0=.45
        if j in [27,28,29,30,31]:continue
        if j in [24,25,26,32,33]:r=31
        if 16<=j<=22:r=30.5
        levels=5 if not 16<=j<=23 else 4
        h=levels*3.93
        l=r*2*tan(pi/count)
        a=j*tau/count;t=(j+1)*tau/count
        k=r-14.8
        b.arc(0,0,z0,14.8+k/2,k,h,wall,a,t,2)
        for i in range(levels):
            z=z0+i*3.93
            radial(b,u,r-.04,z+.20,l+.01,.59,.37,sill)
            radial(b,u,r+.06,z+2.14,l-.49,.20,2.17,deep)
            radial(b,u,r+.17,z+2.14,l-.61,.05,2,glass[(i+j%4)%5])
            radial(b,u,r+.26,z+2.14,.072,.1,2.1,iron)
            radial(b,u,r+.18,z+2.65,l-.28,.11,.07,sill)
            radial(gl,u,14.71,z+2,1.5,.28,2.9,blue)
            radial(gl,u,14.14,z+.02,1.58,1.82,.22,sill)
            radial(gl,u,13.31,z+1.02,1.46,.12,.1,iron)
            radial(gl,u,13.29,z+.5,.067,.09,1.03,iron)
        radial(gl,a,r+.08,h/2,.29,.55,h+.5,wall)
        radial(gl,a,13.51,h/2,.26,.26,h,wall)
        top.arc(0,0,h+z0,14.8+k/2,k+1.9,.37,roof,a,t,2)
        top.arc(0,0,h+.82,r+.76,.22,.55,wall,a,t,2)
        top.arc(0,0,h+.82,14.04,.24,.63,wall,a,t,2)
        top.arc(0,0,h+.22,r+.34,.93,.16,deep,a,t,2)
        if j%2==1 and (j<14 or j>34):
            for radius in [21.56,27.65]:
                radial(top,u,radius,h+1.03,2.62,3.92,.54,sill)
                radial(top,u,radius,h+1.37,2.3,3.58,.16,panel)
                for g in (-.73,0,.73):radial(top,u,radius+g,h+1.48,2.32,.081,.12,iron)
        elif 15<=j<=23:
            radial(top,u,23.2,h+1.02,.19,16.5,.33,sill)
    # white radial pergola open to sky on inner court
    for j in range(12):
        u=pi/6*j
        radial(top,u,9.02,20.42,.39,11.8,.46,milk)
    for rad in [3.3,7.4,11.2,14]:top.arc(0,0,20.23,rad,.39,.51,milk)
    top.disk(0,0,20.24,3.35,.16,blue)
    for s in [-1,1]:
        y=9.28*s
        gl.box(-23.35,y,10.56,19.49,4.21,20.33,wall)
        gl.box(-23.49,y-s*2.21,10.56,17.38,.41,19.2,blue)
        gl.box(-33.18,y,10.41,.46,3.5,19.46,blue)
        for j in range(6):gl.box(-23.4,y-s*2.35,j*3.91+.85,19.2,.34,.24,sill)
        top.box(-23.5,y,20.91,20,4.73,.43,roof)
    gl.box(-24,0,17.8,8,15,5,grey)
    gl.box(-28.15,0,18.26,.48,12.7,3.82,deep)
    gl.box(-28.44,0,18.26,.13,12.1,3.45,red)
    # Display lettering is illustrative, facing west above the open passage.
    label('江西省新干中学',(59.451,-40,18.26),9.42,1.32,gold,R,yaw=-pi/2,depth=.092)
    for side in (-1,1):
        gl.box(-28.515,0,18.26+side*1.39,.035,11.52,.034,gold)
        for i in range(6):
            gl.box(-30.6+i*2.73,side*7.12,8.04,.122,.12,15.12,iron)
        gl.box(-24,side*6.95,15.18,7.56,.23,.11,milk)
    for j in range(4):gl.box(-22,0,.47+.092*j,6-j*.54,14,.09,grey)
    for obj in (b,gl,top):obj.finish()
def office():
    a=radians(43);org=(-124.5,21,0)
    b=Batch('行政区 · 双翼与端部圆厅',R,org,a)
    for s,ang in [(-1,.129),(1,-.129)]:
        c=Batch('行政区 · 长窗翼楼',R,org,a+ang)
        c.box(0,s*6.65,9.4,76,7.33,18.8,wall)
        c.box(0,s*6.65,.36,79,9,.58,sand)
        for k in range(5):
            z=k*3.68+.45
            for j in pts(-36,36,18):
                windows(c,j,s*10.32,z+1.91,3.25,2.23,s,glass[(k+int(j))%4],3)
                c.box(j,s*2.94,z+1.96,3.4,.12,2.25,glass[2])
            c.box(0,s*10.38,z,76,.29,.34,grey)
        c.box(0,s*6.65,18.99,77.6,8.6,.53,roof)
        for off in [-4,4]:c.box(0,s*6.65+off,19.44,77.47,.23,.52,wall)
        c.finish()
    b.box(-26,0,9.7,15,21.5,19.4,grey)
    b.box(-26,0,19.61,16.7,22.83,.48,sill)
    for x,r,h in [(-40,13.6,11.4),(39,7.81,22)]:
        b.disk(x,0,.16,r+.9,.35,sand)
        b.disk(x,0,.36,r,h,blue,64)
        for j in range(int(h/3.68)+1):b.disk(x,0,.41+j*3.6,r+.13,.71,wall,64)
        for j in range(32):
            t=j*pi/16
            b.box(x+r*cos(t),r*sin(t),h/2,.31,.29,h,wall,t)
        b.disk(x,0,h+.5,r+1,.43,milk,64)
        b.disk(x,0,h+1,r,.14,sill,64)
        if x>0:
            b.arc(x,0,h+1.1,5.4,.42,1.04,wall)
            b.disk(x,0,h+1.2,4.96,.34,blue)
    b.finish()
def clock():
    b=Batch('钟塔 · 四角立柱与百叶',G,(86,-266,0))
    m=mat('塔身 · 深铜','725542',.43,.38)
    c=mat('钟面 · 浅蓝','c9e4e8',.33,.16,em=.32)
    for i in range(4):b.box(0,0,.22+i*.20,10-i*.86,10-i*.86,.22,grey)
    b.box(0,0,14,3.93,3.93,27,deep)
    for s in (-1,1):
        for t in (-1,1):
            b.box(2.36*s,2.36*t,14.9,.82,.82,29.61,iron)
            b.box(2.36*s,2.36*t,15.01,.52,.97,29.76,sill)
    for i in range(4):
        a=i*pi/2
        def pos(r,offset,z):return (r*cos(a)-offset*sin(a),r*sin(a)+offset*cos(a),z)
        for j in range(45):
            z=6.91+j*.37
            radial(b,a,2.14,z,4.06,.43,.15,m)
        for off in (-1.21,1.21):
            b.box(*pos(2.27,off,12.95),.19,.19,20.76,iron,a)
        for z in (27.96,28.44,28.92):radial(b,a,2.13,z,4.24,.47,.26,m)
        radial(b,a,2.15,25.65,4.1,.29,4.13,sill)
        b.beam(pos(2.28,0,25.65),pos(2.37,0,25.65),1.95,deep,48)
        b.beam(pos(2.37,0,25.65),pos(2.4,0,25.65),1.86,c,48)
        for j in range(12):
            t=j*pi/6
            b.beam(pos(2.44,1.48*sin(t),25.65+1.48*cos(t)),pos(2.44,1.75*sin(t),25.65+1.75*cos(t)),.056,deep)
        b.beam(pos(2.47,0,25.65),pos(2.47,-.98,26.24),.089,deep)
        b.beam(pos(2.47,0,25.65),pos(2.47,1.24,26.41),.067,deep)
    b.finish(.026)
def gates():
    # South gate facing the avenue
    origin=(69,-383,0)
    b=Batch('南门 · 题名柱与值班室',G,origin)
    stone=mat('南门 · 米黄石材','e1cea7',grain=.083,freq=3)
    metal=mat('南门 · 灰绿金属','6b7976',.39,.37)
    b.box(-7,0,4.25,2.49,1.53,8.4,metal)
    b.box(-7.44,-.12,4.57,1.49,1.67,9,stone)
    b.box(-7.52,-.17,8.12,1,1.72,2.4,stone)
    b.box(-6.57,-.97,3.42,.23,.16,6.66,metal)
    b.box(-5.91,-.8,3.47,.47,.09,6.71,stone)
    for s in [-1,1]:
        x=11.55*s
        b.box(x,0,3,7.37,.52,.39,metal)
        b.box(x,0,1.67,7.41,.57,.21,metal)
        b.box(x,0,.48,7.5,.56,.45,grey)
        for u in pts(-3.61,3.61,30):b.box(x+u,-.04,1.9,.064,.24,2.56,iron)
        b.box(s*15.32,0,1.92,.65,.8,3.8,metal)
    b.box(9.17,1,2.3,11.6,5.21,4.34,stone)
    b.box(9.17,1,4.57,12.14,5.84,.32,metal)
    for j in range(1,8):b.box(9.17,-1.626,.18+j*.48,11.52,.04,.023,grey)
    for j in range(9):b.box(3.42+j*1.43,-1.634,2,.027,.04,3.77,grey)
    b.box(9.17,-1.77,4.02,12.14,.46,.99,metal)
    b.box(9.17,-2.024,4,11.66,.09,.77,mat('电子屏 · 砖红','8d3229'))
    b.box(4.81,-1.69,1.87,2.35,.28,3.36,deep)
    b.box(4.81,-1.85,2.13,1.92,.09,2.36,glass[2])
    b.box(4.81,-1.93,2.08,.067,.14,2.56,sill)
    for j in [7.77,10.51]:
        windows(b,j,-1.74,1.98,1.82,1.96,-1)
        for x in pts(j-.85,j+.85,10):b.box(x,-1.99,1.98,.039,.09,1.89,iron)
    b.beam((13.1,-1.62,2.02),(13.1,-1.85,2.02),1.02,metal,48)
    b.beam((13.1,-1.86,2.02),(13.1,-1.88,2.02),.92,glass[4],48)
    for j in range(-5,6):
        b.box(13.1+j*.151,-1.92,2.02,.04,.085,2*sqrt(.86-(j*.151)**2),iron)
    for j in range(12):
        x=-5.58+j*.179
        b.box(x,.38,1.02,.071,.58,1.79,deep)
        b.beam((x,.08,.46),(x+.51,.08,1.55),.042,iron)
        b.beam((x,.08,1.55),(x+.51,.08,.46),.042,iron)
        b.beam((x,.41,1.95),(x,.41,2.03),.079,gold)
    b.box(-3.45,.39,1.11,.48,.69,1.94,metal)
    b.finish(.018)
    for i,t in enumerate('江西省新干中学'):
        label(t,(61.56,-384.01,5.51-i*.711),.59,.626,gold,G)
    label('知识改变命运，奋斗成就未来',(78.17,-385.10,4.02),9.62,.484,mat('灯字','ffd283',.63,em=.26),G,font='simhei.ttf',depth=.024)
    # Stylised flying-book emblem
    b=Batch('南门 · 校标近似线稿',G,(61.56,-384.029,6.38))
    for j in range(27):
        a=radians(71+226*j/27);e=a+radians(226/27)
        b.beam((.33*cos(a),0,.3*sin(a)),(.33*cos(e),0,.3*sin(e)),.024,gold)
    for j in range(3):
        for s in (-1,1):
            b.beam((-.04,-.02,.05-.075*j),(-.04+s*.28,-.02,.165-.078*j),.034,gold)
    b.finish()
    # Northwest gate, facing NW normal. rotated local -Y towards NW
    a=radians(-135);pos=(-66.6,116.6,0)
    b=Batch('西北门 · 门石与雨棚',W,pos,a)
    garnet=mat('花岗岩 · 紫红','733934',.35,.1,grain=.28,freq=9)
    b.box(0,0,.32,12.62,2.28,.46,basalt)
    b.box(0,0,1.83,11.82,1.57,2.78,garnet)
    b.box(0,0,3.26,12.04,1.74,.14,garnet)
    for s in [-1,1]:
        x=s*15.7
        b.box(x,0,.52,4.94,4.3,.79,grey)
        b.box(x,0,1.97,4.69,4.2,2.14,glass[3])
        b.box(x,0,3.2,5.31,4.69,.4,deep)
        for dx in (-2.37,0,2.37):
            for dy in (-2.11,2.11):b.box(x+dx,dy,2.7,.16,.17,4.84,iron)
        b.box(x,0,5.34,8.9,6.66,.2,wall)
        for q in (-2.92,2.92):
            b.box(x,q,4.57,8.67,.1,.12,sill)
            for i in range(8):b.beam((x-4.32+i*1.08,q,4.61+.64*(i%2)),(x-3.24+i*1.08,q,5.25-.64*(i%2)),.061,sill)
        for j in range(14):
            xx=s*(12.91-j*.18)
            b.box(xx,0,1.02,.08,.49,1.64,iron)
            for dy in (-.24,.24):
                b.beam((xx,dy,.39),(xx+s*.5,dy,1.59),.04,deep)
                b.beam((xx,dy,1.59),(xx+s*.5,dy,.39),.04,deep)
    b.finish(.027)
    label('江 西 省 新 干 中 学',at(pos,a,0,-.825,2.02),9.96,1.41,gold,W,a)
    label('立 德 树 人',at(pos,a,0,.825,2.02),7.44,1.32,gold,W,a+pi)
def build():
    ring();office();clock();gates()

