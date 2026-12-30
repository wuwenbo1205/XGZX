"""可步入的中排样板教室。室内布置及房间编号为示意，不对应实际班级。"""
from palette import *
from random import Random


board=mat('教室 · 墨绿黑板','264d45',.85)
accent=mat('教室 · 孔雀绿烤漆','236560',.51,.16)
lower=mat('教室 · 青瓷墙裙','a5c9be')
oat=mat('教室 · 桦木饰面','dfb47a',grain=.08)
oak=mat('教室 · 木质封边','ac7245',grain=.08)
chalk=mat('教室 · 白粉笔','ebf2dc',em=.18)
lemon=mat('教室 · 黄粉笔','fde09d',em=.24)
floor=mat('教室 · 水磨石','d2cac1',grain=.10,freq=6)
tube=mat('教室 · 日光灯','fff7d7',em=2)
drape=mat('教室 · 湖蓝布帘','568696')
book=[mat('教室 · 书皮%02d'%i,c) for i,c in enumerate(['b46548','548198','dc9b58','75857d','6c8f69'])]
matte=mat('教室 · 软木板','bb9063')


def stroke(b,origin,axis,p,q,w,m):
    """A chalk line in a vertical plane; axis points to the right in the view."""
    dx=q[0]-p[0];dy=q[1]-p[1]
    scale=w*.5/hypot(dx,dy)
    def v(point,s):
        u=point[0]+s*dy*scale
        return origin[0]+axis[0]*u,origin[1]+axis[1]*u,origin[2]+point[1]-s*dx*scale
    b.poly([v(p,1),v(q,1),v(q,-1),v(p,-1)],m)


def number(b,x,y,z,num):
    """Glazed enamel number plate, readable from the north side."""
    b.box(x,y,z,.65,.068,.316,accent)
    b.box(x+.282,y+.035,z,.035,.018,.265,amber)
    for j,s in enumerate(str(num)):
        d=(j-1)*.154+.025
        for seg in ['abcdef','bc','abged','abgcd','fgbc','afgcd','afgedc','abc','abcdefg','abfgcd'][int(s)]:
            ends={'a':(-1,2,1,2),'b':(1,2,1,0),'c':(1,0,1,-2),'d':(1,-2,-1,-2),
                  'e':(-1,-2,-1,0),'f':(-1,0,-1,2),'g':(-1,0,1,0)}[seg]
            a,f,c,h=ends
            stroke(b,(x,y+.044,z),(-1,0),(d+a*.043,f*.045),(d+c*.043,h*.045),.019,milk)


def corridor(name,x,y,w,n,index):
    b=Batch(name+' | 门牌、五金与廊灯',A,(x,y,0))
    dx=w/n
    # Front edge sits over the raised .46 m plinth.
    for j in range(2):
        b.box(0,8.99-j*.39,.142+j*.065,w-9,1.23-j*.62,.144+j*.13,sand)
        b.box(0,9.57-j*.7,.225+j*.13,w-9,.057,.025,iron)
    b.box(0,7.059,.48,w-9,.092,.025,grey)
    b.box(0,4.716,3.72,w-10,.07,.148,accent)
    b.box(0,4.726,3.54,w-10,.055,.055,sill)
    for j in range(1,n-1):
        u=(j+.5)*dx-w*.5
        if j%2:
            b.box(u,5.79,3.966,1.53,.25,.095,iron)
            b.box(u,5.79,3.895,1.35,.19,.06,tube)
        if index==1 and j in (14,15,16):
            continue
        if j%3==0:
            # Ground-floor classroom door, inset transom, kick plate and pull.
            b.box(u,4.817,1.216,1.166,.065,1.389,accent)
            b.box(u,4.868,.664,1.102,.035,.165,iron)
            b.box(u,4.86,2.665,1.38,.083,.122,sill)
            b.box(u+.393,4.915,1.541,.065,.113,.205,iron)
            b.box(u+.314,4.998,1.569,.195,.046,.043,sill)
            number(b,u+.02,4.875,3.199,100+j//3)
        else:
            for s in (-1,1):
                b.box(u+s*dx*.7/6,4.903,2.177,.058,.068,.16,iron)
    b.finish()


def envelope(x,y,dx):
    b=Batch('样板教室 | 围护、门窗与推拉门',A,(x,y,.496))
    hw=1.5*dx
    b.box(0,0,-.008,hw*2,11.56,.016,floor)
    for j in range(-7,8):
        b.box(j*.8,0,.003,.009,11.5,.004,grey)
    for j in range(-7,8):
        b.box(0,j*.8,.003,hw*2,.01,.004,grey)
    for s in (-1,1):
        b.box(s*(hw-.064),0,1.75,.128,11.4,3.5,wall)
        b.box(s*(hw-.14),0,.597,.052,11.4,1.194,lower)
        b.box(s*(hw-.16),0,.069,.086,11.4,.138,panel)
        b.box(s*(hw-.159),0,1.204,.062,11.4,.058,accent)
    # Walls are genuinely open between window frames. Lintels do not span doorways at head height.
    for s in (-1,1):
        cy=5.674*s
        b.box(0,cy,3.18,hw*2,.212,.68,wall)
        for j in (-1,0,1):
            u=dx*j
            door=(s==1 and j!=0)
            w=1.72 if door else 3.14
            for k in (-1,1):
                v=u+k*(w+dx)*.25
                b.box(v,cy,1.42,(dx-w)*.5,.211,2.84,wall)
                b.box(v,cy-s*.114,.585,(dx-w)*.5,.025,1.17,lower)
                b.box(v,cy-s*.123,.065,(dx-w)*.5,.033,.13,panel)
            if door:
                for k in (-1,1):b.box(u+k*.831,cy,1.42,.082,.31,2.84,accent)
                b.box(u,cy,2.615,w,.14,.464,glass[3])
                b.box(u,cy,2.382,w,.31,.102,accent)
                b.box(u,cy,2.837,w,.285,.061,accent)
                b.box(u,cy-s*.168,.014,1.58,.077,.028,iron)
                for k in (-1,1):
                    pos=u+k*1.267
                    b.box(pos,cy-.174,1.18,.819,.081,2.326,accent)
                    b.box(pos,cy-.219,1.73,.64,.036,.901,glass[1])
                    b.box(pos,cy-.223,.167,.735,.046,.155,iron)
                    b.box(pos-k*.31,cy-.251,1.12,.052,.067,.242,sill)
                number(b,u,5.881,3.026,105)
            else:
                b.box(u,cy,.45,w,.21,.9,lower)
                b.box(u,cy,.082,w,.278,.164,panel)
                for height in [.94,2.479,2.818]:
                    b.box(u,cy,height,w+.08,.364 if height<1 else .172,.075,sill)
                for k in range(5):
                    b.box(u+(k-2)*w/4,cy,1.882,.06,.132,1.882,iron)
                if s==-1:
                    b.box(u,-5.372,3.037,w+.625,.067,.07,deep)
                    for k in (-1,1):
                        for l in range(5):
                            b.box(u+k*(1.297+l*.108),-5.33-.048*(l%2),1.9,.128,.132,2.285,drape if l%2 else book[1])
    b.finish()


def boardwork(x,y):
    b=Batch('样板教室 | 讲台、板书、时钟与展示栏',A,(x,y,.496))
    b.box(-5.275,0,.079,1.436,7.02,.158,oak)
    b.box(-5.275,0,.17,1.451,7.045,.048,oat)
    b.box(-4.93,0,.625,.571,1.418,.888,oat)
    b.box(-4.627,0,.676,.05,1.138,.473,oak)
    b.box(-4.93,0,1.09,.682,1.56,.079,oak)
    b.box(-4.93,0,1.133,.697,1.559,.025,oat)
    for s in (-1,1):
        b.box(-4.87,.148*s,1.17,.413,.293,.036,milk)
        for j in range(5):b.box(-5+j*.062,.149*s,1.192,.009,.208,.003,grey)
    # West wall faces east; heights are relative to the classroom floor.
    b.box(-5.921,0,1.778,.137,6.54,1.865,iron)
    b.box(-5.841,0,1.778,.067,6.394,1.733,board)
    b.box(-5.815,0,.856,.29,6.41,.06,sill)
    b.box(-5.784,-2.43,.933,.101,.243,.09,oak)
    for i in range(4):
        b.box(-5.728,.84+i*.118,.908,.031,.086,.036,lemon if i==1 else chalk)
    b.box(-5.76,0,2.878,.299,4.117,.172,sill)
    b.box(-5.701,0,2.761,.153,4.04,.062,tube)
    def lines(vertices,m=chalk,width=.019,x0=-5.791):
        for p,q in zip(vertices,vertices[1:]):
            stroke(b,(x0,0,0),(0,1),p,q,width,m)
    # Geometry exercise in chalk, right-angle mark and squares of the side lengths.
    lines([(-2.65,1.233),(-1.053,1.233),(-2.65,2.345),(-2.65,1.233)],lemon,.027)
    lines([(-2.65,1.38),(-2.51,1.38),(-2.51,1.233)])
    glyphs={
      'a':[(.82,.75),(.32,.82),(.09,.6),(.05,.26),(.27,.1),(.57,.16),(.79,.7),(.74,.12),(1,.21)],
      'b':[(.23,1.33),(.09,.16),(.33,.09),(.72,.29),(.8,.61),(.58,.8),(.35,.72),(.1,.31)],
      'c':[(.81,.66),(.55,.81),(.22,.68),(.08,.36),(.17,.11),(.54,.08),(.8,.26)],
      '2':[(.06,.75),(.28,.99),(.64,1),(.8,.76),(.68,.57),(.12,.05),(.88,.06)]}
    def write(c,u,v,r,m=chalk):
        lines([(u+p*r,v+q*r) for p,q in glyphs[c]],m,.023 if r>.2 else .016)
    for name,u,v in [('a',-1.92,1.013),('b',-2.951,1.67),('c',-1.86,1.923)]:write(name,u,v,.19)
    for j,name in enumerate('abc'):
        u=-.478+j*.992
        write(name,u,1.648,.299)
        write('2',u+.317,1.904,.145,lemon)
    lines([(.089,1.79),(.375,1.79)])
    lines([(.231,1.639),(.231,1.945)])
    for z in (1.735,1.859):lines([(1.043,z),(1.326,z)])
    lines([(-.55,1.446),(2.147,1.446)],lemon,.012)
    # Analog clock and printed class schedule
    b.beam((-6,0,3.101),(-5.828,0,3.101),.245,deep,24)
    b.beam((-5.825,0,3.101),(-5.811,0,3.101),.219,milk,24)
    for j in range(12):
        lines([(r*sin(j*pi/6),3.101+r*cos(j*pi/6)) for r in (.175,.205)],deep,.011)
    lines([(-.105,3.18),(0,3.101),(.146,3.183)],deep,.019)
    b.box(-5.925,-4.31,1.639,.119,1.116,1.208,accent)
    b.box(-5.835,-4.31,1.61,.079,.992,.99,milk)
    for i in range(6):lines([(-4.75+i*.176,1.155),(-4.75+i*.176,2.05)],iron,.009)
    for j in range(9):lines([(-4.75,1.161+j*.11),(-3.87,1.161+j*.11)],iron,.009)
    for i in range(5):
        for j in range(8):
            lines([(-4.72+i*.176,1.219+j*.11),(-4.614+i*.176,1.219+j*.11)],book[(i+3*j)%5],.043)
    b.box(5.903,0,1.82,.133,5.391,1.63,oak)
    b.box(5.81,0,1.82,.07,5.27,1.525,matte)
    for k in range(7):
        u=-2.233+.742*k
        b.box(5.746,u,1.803,.041,.585,.86,milk)
        b.box(5.72,u,2.19,.021,.585,.09,book[k%5])
        for v in range(6):b.box(5.718,u,1.548+v*.083,.027,.454-v%3*.084,.019,grey)
        b.box(5.696,u,2.196,.04,.054,.037,red)
    b.finish()


def notebook(b,u,v,j):
    # Exercise books open on the inside desks, with lines and geometry practice.
    paper=mat('练习本 · 象牙纸','FAF5DE')
    ruled=mat('练习本 · 蓝线','96B7C6')
    ink=mat('练习本 · 蓝黑','204769')
    b.box(u,v,.803,.275,.371,.006,book[(j+1)%5])
    for side in (-1,1):
        mid=v+side*.091
        b.box(u,mid,.812,.27,.18,.014,paper)
        for l in range(16):
            b.box(u-.095+.014*l,mid,.8196,.00072,.158,.00045,ruled)
        b.box(u-.11,mid,.82,.0014,.158,.0005,book[0])
        b.box(u-.119,mid-.053,.82,.005,.051,.0005,book[4])
    b.box(u,v,.818,.27,.0019,.001,matte)
    pts=[(u-.064,v-.137),(u+.01,v-.137),(u+.01,v-.035),(u-.064,v-.137)]
    for p,q in zip(pts,pts[1:]):b.line(p,q,.821,.0018,.0008,ink)
    for l in range(3):
        b.box(u-.08+l*.019,v+.072,.821,.0016,.083-.01*l,.0006,ink)
    b.arc(u+.045,v+.09,.821,.041,.0016,.0006,ink,n=32)
    b.line((u+.045,v+.049),(u+.045,v+.131),.821,.0016,.0006,ink)
    for a,c,r,m in [(0,.01,.002,iron),(.01,.108,.005,ink),(.108,.113,.0055,milk),(.113,.155,.0057,book[1])]:
        def point(t):return (u+.079-t*.93,v+.211+t*.31,.806)
        b.beam(point(a),point(c),r,m,8)
    b.box(u-.052,v+.263,.812,.038,.003,.003,iron,-.32)


def study(x,y):
    rng=Random(43)
    for j in range(6):
        b=Batch('样板教室 | 课桌椅 %02d 排'%(j+1),A,(x,y,.496))
        for k in range(8):
            u=-3.06+j*1.159
            v=(-4.48,-3.68,-2.03,-1.23,1.23,2.03,3.68,4.48)[k]
            b.box(u,v,.764,.492,.691,.041,oak)
            b.box(u,v,.79,.496,.695,.018,oat)
            b.box(u,v,.596,.419,.594,.033,panel)
            b.box(u-.198,v,.673,.037,.591,.145,iron)
            for t in (-1,1):
                b.box(u,v+t*.287,.411,.046,.041,.69,panel)
                b.box(u,v+t*.287,.039,.432,.051,.054,panel)
            p=u+rng.uniform(.445,.504)
            b.box(p,v,.464,.369,.4,.055,oat)
            for t in (-1,1):
                b.box(p,v+t*.157,.227,.041,.043,.44,iron)
                b.box(p,v+t*.157,.033,.372,.04,.043,panel)
                b.box(p+.168,v+t*.158,.653,.032,.028,.364,iron)
            b.box(p+.187,v,.796,.042,.381,.145,oak)
            if k in (3,4):
                notebook(b,u,v,j+k)
            elif rng.random()<.71:
                col=rng.choice(book);av=rng.uniform(-.15,.15)
                b.box(u,v+.078,.826,.235,.168,.041,milk,av)
                b.box(u,v+.078,.85,.239,.17,.012,col,av)
                if k%2==0:b.box(u+.027,v-.152,.817,.178,.018,.02,book[1],-.44)
        b.finish()
    b=Batch('样板教室 | 日光灯、吊扇与投影仪',A,(x,y,.496))
    for u in [-3.47,0,3.47]:
        for v in [-3.3,0,3.3]:
            b.box(u,v,3.386,.355,1.664,.151,sill)
            for t in (-1,1):b.box(u+t*.085,v,3.288,.087,1.543,.052,tube)
    for u in (-1.8,1.8):
        for v in (-1.815,1.815):
            b.disk(u,v,2.84,.038,.67,iron,6)
            b.disk(u,v,2.772,.138,.147,accent,10)
            for k in range(3):
                phi=k*2*pi/3+u
                b.box(u+.424*cos(phi),v+.424*sin(phi),2.8,.639,.147,.039,sill,phi)
    b.disk(-3,0,2.94,.046,.572,iron,8)
    b.box(-3,0,2.859,.383,.503,.171,wall)
    b.beam((-3.202,.13,2.85),(-3.227,.13,2.85),.06,deep,12)
    b.finish()


def build(x,y,dx):
    envelope(x,y,dx)
    boardwork(x,y)
    study(x,y)
