from palette import *
import classroom
import random
rng=random.Random(823)
def windows(b,x,y,z,w,h,side,main=None,split=3):
    b.box(x,y,z,w+.26,.18,h+.22,milk)
    b.box(x,y+side*.103,z,w+.06,.11,h+.05,deep)
    b.box(x,y+side*.165,z,w,.025,h,main or rng.choice(glass))
    for i in range(1,split): b.box(x-w/2+w*i/split,y+side*.192,z,.054,.044,h,iron)
    b.box(x,y+side*.195,z+h*.26,w,.065,.05,sill)
    b.box(x,y+side*.104,z-h/2-.095,w+.34,.41,.112,sill)
def rail(b,x,y,z,w,typ=0):
    b.box(x,y,z+1.12,w,.102,.105,iron)
    b.box(x,y,z+.15,w,.08,.083,iron)
    for p in pts(x-w*.5,x+w*.5,int(w/.25)):
        b.box(p,y,z+.62,.036,.04,.97,iron)
def rectroof(b,w,d,z,m=roof):
    b.box(0,0,z,w+.64,d+.6,.26,m)
    for s in [-1,1]:
        b.box(0,s*d*.5,z+.42,w+.2,.18,.67,sill)
        b.box(s*w*.5,0,z+.42,.18,d,.67,sill)
        b.box(0,s*d*.5,z+.81,w+.36,.29,.12,milk)
        b.box(s*w*.5,0,z+.81,.29,d,.12,milk)
def annex_roof(b,x,y,z,w,d):
    b.box(x,y,z+.78,w,d,1.56,grey)
    b.box(x,y,z+1.63,w+.58,d+.54,.24,wall)
    b.box(x,y,z+1.77,w-.28,d-.28,.12,sill)
    for s in (-1,1):
        b.box(x,y+s*d*.5,z+.88,w*.65,.1,.53,deep)
        for k in range(3): b.box(x,y+s*(d*.5+.08),z+.68+k*.2,w*.67,.17,.06,iron)
def school(i,x,y,w,rev=False):
    d=13.8 if i<3 else 11.5
    f=3.86;H=5*f+.32;side=-1 if rev else 1
    name=['教学楼 · 北排','教学楼 · 中排','教学楼 · 南排','南运动场北楼'][i]
    b=Batch(name+' | 主楼',A,(x,y,0))
    balcony=Batch(name+' | 外廊与梯间',A,(x,y,0))
    r=Batch(name+' | 屋面与天窗',A,(x,y,0))
    b.box(0,0,.23,w+2,d+3,.46,sand)
    n=round(w/4.1);dx=w/n
    if i==1:
        # Hollow out one three-bay module on the courtyard side at ground level.
        middle=1.5*dx
        for sign in (-1,1):
            b.box(sign*(w/2+middle)*.5,-1.12,H/2,w*.5-middle,d-2.24,H,grey)
        b.box(0,-1.12,(H+4.1)*.5,2*middle,d-2.24,H-4.1,grey)
        classroom.build(x,y-1.12,dx)
    else:
        b.box(0,-1.12*side,H/2,w,d-2.24,H,wall if rev else grey)
    if i<3: classroom.corridor(name,x,y,w,n,i)
    for k in range(5):
        z=.32+f*k
        b.box(0,0,z,w+.38,d+.39,.33,wall)
        b.box(0,-side*(d/2+.1),z+.45,w,.16,.43,sill)
        for j in range(n):
            u=(j+.5)*dx-w/2
            front=side*(d/2-2.24)
            if i==1 and k==0 and j in (14,15,16):
                continue
            if j%3==0:
                b.box(u,front,z+1.48,1.38,.17,2.78,deep)
                b.box(u,front+side*.1,z+1.26,1.2,.05,2.28,glass[3])
                b.box(u,front+side*.15,z+1.70,.07,.08,1.17,sill)
            else: windows(b,u,front,z+2.12,dx*.7,1.88,side)
            windows(b,u,-side*d/2,z+2.11,dx*.70,2,-side)
            if not rev and (k!=0 or j%3!=1):
                b.box(u+.86,-side*(d/2+.37),z+.70,.95,.6,.71,sill)
                b.beam((u+.7,-side*(d/2+.69),z+.70),(u+.7,-side*(d/2+.72),z+.70),.254,iron,12)
        if k:
            balcony.box(0,side*(d/2-.08),z+.6,w,.22,1.08,wall)
            balcony.box(0,side*(d/2-.08),z+1.17,w,.29,.09,sill)
            balcony.box(0,side*(d/2+.05),z+.1,w,.08,.14,grey)
        for s in (-1,1):
            b.box(s*(w/2+.035),0,z+1.96,.12,d*.16,2,glass[2])
            b.box(s*(w/2+.07),0,z+2.35,.15,d*.16,.08,wall)
    for j in range(n+1):
        u=j*dx-w/2
        if j%2==0 or j==n:
            balcony.box(u,side*(d/2-.12),H/2,.5,.62,H,wall)
            b.box(u,-side*(d/2+.10),H/2,.21,.28,H,sill)
    for s in (-1,1):
        u=s*(w/2-2.45)
        balcony.box(u,side*(d/2-1.12),H/2,4.9,2.55,H+.29,wall)
        balcony.box(u,side*(d/2+.2),H/2,.87,.15,H-2,grey)
        for j in range(5):
            balcony.box(u,side*(d/2+.3),j*f+2.28,.69,.1,1.76,glass[3])
    if not rev:
        sx=w*.28*(-1 if i==1 else 1)
        for s in (-1,1):
            balcony.box(sx+4.54*s,-d/2-1.1,H*.5,1.12,2.7,H+.73,amber)
        for k in range(5):
            z=.32+k*f
            balcony.box(sx,-d/2-1.25,z,8.45,2.85,.32,grey)
            if k:rail(balcony,sx,-d/2-2.63,z,8)
        balcony.box(sx,-d/2-1.34,H,10.47,3.23,.37,tile)
        balcony.box(0,-d/2-1.3,4.08,11.9,3,.31,wall)
        balcony.box(0,-d/2-2.77,4.02,11.62,.19,.61,deep)
        for s in (-1,1):balcony.box(s*5.07,-d/2-2.18,2,.52,.54,4,wall)
    r.box(0,0,H,w+.42,d+.4,.25,roof)
    if not rev:
        for j in range(n+1):
            u=j*dx-w/2
            r.box(u,0,H+1.06,.18,d,2.02,deep)
        r.box(0,0,H+2.13,w+2,d+2,.27,deep)
        r.box(0,0,H+2.32,w+1.7,d+1.6,.13,roof)
        for j in range(n*2):
            r.box((j+.5)*dx/2-w/2,0,H+2.409,.054,d+1.62,.053,iron)
        for j in range(0,n,2):
            u=(j+1)*dx-w/2
            if abs(u)<3.5 or j%8==6:continue
            r.box(u,0,H+2.52,5.52,7.5,.26,sill)
            for t in range(4):
                r.box(u-1.89+1.26*t,0,H+2.676,1.06,6.86,.10,panel)
        for s in (-1,1):
            r.disk(s*(w/2-5),0,H+2.4,2.69,.6,wall)
            r.disk(s*(w/2-5),0,H+3,2.36,.04,iron)
            r.disk(s*(w/2-5),0,H+3.04,1.96,.04,sill)
        annex_roof(r,0,1,H+2.45,7.3,5)
    else:
        rectroof(r,w,d,H)
        for s in (-1,1):annex_roof(r,w*.37*s,0,H,6.2,4)
        for j,t in enumerate('团结奋进求实创新'):
            u=(j-3.5)*5.55+(-2.1 if j<4 else 2.1)
            r.box(u,-d/2,H+1.11,.13,.28,1.6,iron)
            label(t,(x+u,y-d/2-.21,H+1.48),1.66,1.77,red,A,font='simhei.ttf',depth=.16)
    for obj in [b,balcony,r]:obj.finish()

def bridge(a,b,idx,d=4.4,low=False):
    x,y=a;u,v=b;w=hypot(x-u,y-v)
    k=Batch('连廊 %02d · 开敞式'%idx,A,((x+u)/2,(y+v)/2,0),atan2(v-y,u-x))
    n=ceil(w/7)
    for s in (-1,1):
        for j in range(n+1):
            k.box(-w/2+j*w/n,s*(d/2-.25),9.94,.42,.43,19.78,wall)
    for j in range(2 if low else 1,6):
        z=.32+j*3.86
        k.box(0,0,z,w+.1,d+.36,.32,sill if j<5 else roof)
        for s in (-1,1):
            k.box(0,s*d/2,z-.24,w,.34,.39,wall)
            if j<5:rail(k,0,s*d/2,z,w)
            else:k.box(0,s*d/2,z+.16,w,.23,.39,wall)
    k.finish()

def residence(i,x,y,w,d,n):
    b=Batch('生活区 · 楼栋 %02d'%i,D,(x,y,0))
    H=n*3.32+.32;cells=round(w/3.85)
    b.box(0,0,.22,w+2,d+2,.42,sand)
    b.box(0,.76,H/2,w,d-1.52,H,wall)
    for j in range(n):
        z=.32+j*3.32
        b.box(0,0,z,w+.53,d+.58,.23,sill)
        b.box(0,-d/2,z+.56,w,.18,.88,grey)
        b.box(0,-d/2,z+1.06,w,.22,.11,milk)
        for t in pts(-w/2,w/2,cells):
            windows(b,t,d/2,z+1.82,2.17,1.8,1,split=2)
            b.box(t,-d/2+1.47,z+1.38,2.9,.14,2.68,rng.choice(glass))
            b.box(t,-d/2+1.37,z+1.47,.08,.12,2.78,iron)
    for j in range(cells+1):
        u=j*w/cells-w/2
        b.box(u,-d/2+.68,H/2,.19,1.6,H,wall)
    for s in (-1,1):
        b.box(s*w/2,0,H/2,.16,5,H,grey)
        for j in range(n):
            b.box(s*(w/2+.12),0,j*3.32+2.1,.18,1.58,1.83,glass[3])
        u=s*w*.28
        b.box(u,d/2,H/2,4.9,1.64,H,tile)
        b.box(u,d/2+.86,H/2,2.3,.2,H-1,glass[3])
        b.box(u,d/2+1,3.2,5.4,2.92,.37,sill)
        annex_roof(b,u,2,H,5.4,6.9)
    rectroof(b,w,d,H)
    for j in range(5):b.box(0,-4+j*2,H+.2,w-.2,.15,.12,sill)
    b.finish()

def dining():
    b=Batch('食堂 · 连窗大厅',D,(126,-208,0))
    w=94;d=38;H=11.25
    b.box(0,0,.32,d+3,w+3,.55,sand)
    b.box(0,0,H/2,d,w,H,grey)
    for s in (-1,1):
        for z in (2.9,8.42):
            for j in pts(-w/2+2,w/2-2,15):
                b.box(s*(d/2+.08),j,z,.23,5.38,3.18,glass[rng.randrange(1,4)])
                for t in pts(-2.8,2.8,5):b.box(s*(d/2+.21),j+t,z,.15,.075,3.26,sill)
                b.box(s*(d/2+.24),j,z+.86,.13,5.45,.09,milk)
                b.box(s*(d/2+.31),j,z-1.72,.64,5.9,.18,sill)
            for j in pts(-d/2+1,d/2-1,6):windows(b,j,s*w/2,z,5.29,3.18,s)
        b.box(s*(d/2),0,5.66,.86,w,.21,wall)
        for y in (-35,4,36):
            b.box(s*(d/2+.55),y,5.95,1.18,4.08,11.78,wall)
        b.box(0,s*(w/2+.98),5.25,25,3.44,.34,wall)
        for i in range(-2,3):
            b.box(i*5.6,s*(w/2+2.18),2.74,.52,.52,5.3,wall)
    rectroof(b,d,w,H)
    for i in range(24):b.box(-17.25+i*1.5,0,H+.16,.068,w,.084,sill)
    for y in (-36,0,36):
        annex_roof(b,10,y,H,8,7)
        annex_roof(b,-12,y,H,5,6)
        for i in range(4):
            b.box(i*2-5,y,H+.55,1.72,3,.94,iron)
            b.disk(i*2-5,y,H+1.03,.62,.08,deep,16)
    b.finish()
def build():
    for i,(x,y,w) in enumerate([(-45,-45.4,137),(-25,-94.4,127),(-3,-144,122),(10,-186,99)]):school(i,x,y,w,i==3)
    for j,(a,b) in enumerate([((-108,-45),(-84,-94)),((-84,-94),(-60,-144)),((-60,-144),(-37,-186)),((-5,-45),(-5,-94)),((13,-94),(13,-144)),((34,-144),(34,-186)),((-110,-43),(-139,-13))]):
        bridge(a,b,j+1,4.8 if j<3 or j==6 else 7.2,j==6)
    for j,(x,y,w,d,n) in enumerate([(191,-132,67,14,6),(191,-168,67,14,6),(263,-105,67,13,5),(263,-133,68,14,6),(263,-168,68,14,6),(181,-262,53,11,3)]):
        residence(j+1,x,y,w,d,n)
    dining()

