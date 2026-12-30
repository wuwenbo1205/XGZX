from palette import *
from trees import tree
import random
rng=random.Random(202612)
rr=rng.uniform
def path(b,points,width,m,z=.056):
    for a,c in zip(points[:-1],points[1:]):
        b.line(a,c,z-.026,width,.052,m)
    for x,y in points[1:-1]:b.disk(x,y,z-.048,width*.5,.051,m,20)
def patch(b,pts,m,z=.04):b.slab(pts,.001,z-.001,m)
def plaza(b,x,y,w,d,m,z=.035):
    b.box(x,y,z*.5,w,d,z,m)
def edge(b,points,width,mat,z):
    for a,c in zip(points,points[1:]+points[:1]):b.line(a,c,z,width,.04,mat)
def row(a,b,n,h=7,kind='broad',jitter=.42):
    for t in pts(0,1,n):
        x=a[0]*(1-t)+t*b[0]+rr(-jitter,jitter);y=a[1]*(1-t)+t*b[1]+rr(-jitter,jitter)
        tree(x,y,h*rr(.85,1.16),kind if kind!='broad' or rr(0,1)<.94 else 'gold')
def grove(x,y,w,d,n,h=7):
    for j in range(n):
        tree(x+rr(-w,w)/2,y+rr(-d,d)/2,rr(.62,1.27)*h,rng.choices(['broad','spire','gold'],[83,13,4])[0])
def road(b,a,c,w,num):
    x,y=a;u,v=c;t=atan2(v-y,u-x);L=hypot(u-x,v-y)
    origin=((x+u)/2,(y+v)/2,0)
    def blk(l,f,wd,dep,m,h=.077):
        b.box(*at(origin,t,l,f,h),wd,dep,.012,m,t)
    b.line(a,c,.022,w+3,.068,sand)
    b.line(a,c,.041,w,.057,basalt)
    for off in (-.13,.13):blk(0,off,L,.105,gold)
    for s in [-1,1]:
        blk(0,s*(w/2-.43),L,.18,milk)
        for j in range(1,num):
            for k in pts(-L*.49,L*.49,round(L/9)):
                blk(k,s*j*w/2/num,4,.13,milk)
    for d in (-16,16):
        for v in pts(-w/2+1,w/2-1,int(w)):
            blk(d,v,3.7,.46,milk,.093)
def base():
    b=Batch('等高切片 · 校园与相邻街区',S)
    perimeter=[(-212,41),(3,258),(234,216),(245,78),(261,35),(314,16),(337,-54),(337,-107),(323,-168),(293,-212),(247,-253),(187,-288),(110,-301),(99,-306),(93,-437),(-117,-406),(-117,-362),(-95,-305),(-84,-205),(-79,-153),(-104,-99),(-137,-62),(-192,-34),(-212,-29)]
    side=mat('展台 · 浅层岩','e5dcca',grain=.05)
    core=mat('展台 · 深层','7f8980')
    b.slab(perimeter,-9.65,1.94,core)
    b.slab(perimeter,-7.71,7.2,side)
    b.slab(perimeter,-.51,.51,leaf,lawn)
    b.finish(.23)
    b=Batch('外街 · 金川南大道与南侧道路',S)
    road(b,(-197,44),(3,244),18,2)
    road(b,(6,247),(223,206),11,1)
    road(b,(-112,-396),(89,-425),15,2)
    b.finish()
    b=Batch('运动场 · 透水铺装与跳远池',P)
    p=[(-86,-326),(-76,-210),(-59,-203),(31,-203),(49,-214),(50,-380),(22,-398),(-91,-389)]
    patch(b,p,pave,.068);edge(b,p,.48,sand,.096)
    for y in [-244,-346]:
        plaza(b,42.2,y,7.3,36,brick,.099)
        for d in (-11,11):plaza(b,42.2,y+d,5.24,6.3,terrace,.12)
    patch(b,[(79,188),(165,195),(206,191),(222,61),(190,10),(139,5),(93,31),(71,125)],pave,.055)
    plaza(b,231,-45,121,70,pave,.047)
    for j in range(2):plaza(b,203+19*j,14,17.6,37.3,[brick,terrace][j])
    b.finish()
def paths():
    b=Batch('校园 · 主路和支路',P)
    path(b,[(-181,1),(-135,-46),(-107,-73),(-53,-187),(-44,-201),(55,-201),(61,-218),(61,-276),(87,-286),(155,-285),(206,-262),(247,-235),(294,-198),(320,-144),(321,-70),(310,-3),(226,0),(200,1),(144,18),(89,39),(35,54),(-49,102)],7.6,slate)
    path(b,[(-47,100),(-84,81),(-157,9),(-169,-10)],5,sand,.061)
    path(b,[(-60,62),(-105,17),(-116,6),(-127,-8)],4.6,pave,.046)
    path(b,[(-55,75),(-85,39),(-112,13)],2.4,terrace,.054)
    path(b,[(-145,-32),(-89,-48),(-19,-48),(31,-48),(56,-68),(88,-83),(154,-83),(279,-85),(316,-87)],6.3,pave,.053)
    path(b,[(18,-25),(35,-66),(51,-110),(65,-159),(66,-206)],10,slate,.066)
    path(b,[(152,-84),(151,-174),(152,-281)],6.6,pave,.066)
    for yy in (-118,-150,-184):
        path(b,[(150,yy),(291,yy),(311,yy+10)],5.4,terrace,.052)
    path(b,[(226,-86),(226,-181),(226,-236)],4.4,sand,.060)
    path(b,[(286,-78),(288,-182),(284,-208)],4.7,sand,.058)
    for x,y in [(-30,-70),(-6,-119)]:
        plaza(b,x,y,57,15,terrace,.038)
        path(b,[(x-41,y),(x+75,y)],3.8,pave,.054)
        for u in [x-14,x+9]:
            plaza(b,u,y,9.2,9.2,lawn,.087)
            b.arc(u,y,.087,3.1,.43,.044,sand)
            b.disk(u,y,.087,1.53,.3,leaf)
            tree(u,y,6.7,'broad')
    plaza(b,3,-166,114,24,brick,.039)
    path(b,[(-100,-87),(-44,-197)],4.1,terrace,.062)
    # west walk connecting old assembly plaza to the ring
    path(b,[(-86,137),(-45,99),(48,5)],12,pave,.063)
    path(b,[(-46,96),(52,-3)],5.35,brick,.071)
    path(b,[(-90.8,140.8),(-41,91)],37,pave,.055)
    b.disk(-45,98,.06,29.33,.029,pave,72)
    for start in [-2.83,-.49]:
        b.arc(-45,98,.092,22.88,10.36,.024,brick,start,start+1.92,40)
    b.arc(-45,98,.117,15.9,.45,.02,sand)
    b.disk(-45,98,.12,4.7,.17,grey)
    b.arc(-45,98,.293,3.3,.22,.04,wall)
    path(b,[(-45,89),(-45,6)],15.8,pave,.072)
    pl=[(-46,54),(-24,41),(-9,19),(-3,-7),(12,-31),(-95,-32),(-86,6),(-69,38)]
    patch(b,pl,pave,.081)
    for x in [-77,-14]:
        for y in [-13,10]:
            plaza(b,x,y,7.56,14.2,brick,.091)
            for j in (-1,1):b.box(x+j*3.23,y,.098,.1,13,.01,terrace)
    for v in range(9):
        b.box(-45,-29+v*7.55,.088,64-(v>6)*(v-6)*6,.038,.006,grey)
    path(b,[(0,-17),(26,-4),(51,-15)],6.3,pave,.077)
    b.disk(88,-40,.026,43.43,.049,slate,100)
    b.disk(88,-40,.05,36.72,.036,pave,100)
    b.arc(88,-40,.078,40.9,.126,.009,sand,0,pi*1.25)
    # planetary inlays connecting the south gate to the round court
    pl=[(30,-55),(44,-62),(161,-65),(152,-105),(122,-108),(98,-128),(96,-280),(68,-280),(68,-202),(62,-142)]
    patch(b,pl,slate,.075)
    plaza(b,77,-218,31,146,slate,.076)
    path(b,[(63,-235),(63,-376),(68,-404)],23,slate,.064)
    plaza(b,69,-348,31,92,slate,.078)
    patch(b,[(44,-377),(89,-376),(87,-416),(12,-404)],slate,.07)
    for x in [54.5,82.6,66.98,67.24]:
        b.box(x,-344,.087,.117,78,.012,milk if x<55 or x>80 else gold)
    for x in [59,63,72,76,80]:
        for y in pts(-376,-308,11):b.box(x,y,.091,.134,3.16,.012,milk)
    for x in pts(52,80,19):
        b.box(x,-394,.10,.7,6.6,.012,milk)
    sunflower=mat('行星 · 金黄','efb634')
    teal=mat('行星 · 冰蓝','85cbcb')
    for i,(x,y,r,m) in enumerate([(78,-92,3.63,brick),(101,-104,4.55,terrace),(86,-128,8.45,sunflower),(87,-166,2.47,wall),(82,-232,2.31,teal),(76,-181,1.2,brick),(113,-97,1.68,teal)]):
        b.disk(x,y,.083,r,.038,m,48)
        b.arc(x,y,.122,r*.86,.14,.017,sill)
        if r>3:b.arc(x,y,.136,r+.67,.12,.012,sand)
    for x in [78,89]:
        path(b,[(x,-251),(154-x,-140),(83,-86)],.11,sand,.11)
    for k in range(39):
        b.disk(rr(73,90),rr(-254,-86),.083,rr(.18,.53),.027,rng.choice([sill,teal,sand]),12)
    # northern forecourt and parking
    patch(b,[(4,236),(73,221),(51,153),(-3,151),(-25,199)],terrace,.062)
    for u in range(-1,8):
        b.box(u*8+2,195,.064,.45,55,.022,grey,-.055)
    for y in range(164,222,8):
        b.box(28,y,.067,57,.41,.023,grey,-.055)
    for j,(x,y) in enumerate([(16,202),(24,202),(32,202),(20,198),(28,198)]):b.arc(x,y,.085,4.45,.45,.014,[blue,basalt,red,gold,leaf][j])
    path(b,[(45,155),(71,214),(192,191),(212,169),(228,61)],6.2,slate)
    path(b,[(-36,132),(2,170),(13,99),(20,63)],5.7,pave)
    plaza(b,41,115,64,117,sand,.041)
    plaza(b,146,-42,38,66,slate,.08)
    for y in [-22,-43,-62]:
        for h in [-3,3]:
            for u in range(11):
                b.box(130+3*u,y+h,.096,.109,5.74,.018,sill)
            b.box(145,y,.098,30,.097,.018,sill)
    b.finish()

def lamp(b,x,y,a=0,large=False):
    h=7.5 if large else 4.6
    b.disk(x,y,.04,.24,.39,deep,10)
    b.beam((x,y,.36),(x,y,h),.108,iron,8,.074)
    for s in ([1,-1] if large else [1]):
        def po(d,z):return (x+s*d*cos(a),y+s*d*sin(a),z)
        b.beam(po(0,h-.64),po(.54,h+.25),.07,iron)
        b.beam(po(.54,h+.25),po(1.07,h+.47),.068,iron)
        b.box(*po(1.1,h+.52),1.17,.53,.109,iron,a)
        b.box(*po(1.1,h+.46),.97,.46,.08,milk,a)
def fence(b,a,c,h=1.68,net=False):
    x,y=a;u,v=c;t=atan2(v-y,u-x);L=hypot(u-x,v-y)
    b.line(a,c,h+.17,.116,.12,deep)
    b.line(a,c,.24,.3,.35,grey)
    for i in range(ceil(L/3)+1):
        k=i/ceil(L/3)
        b.box(x+(u-x)*k,y+(v-y)*k,h*.5+.16,.175,.175,h+.43,deep,t)
    for k in pts(0,1,round(L/.5)):
        b.box(x+(u-x)*k,y+(v-y)*k,h*.5+.18,.046,.05,h,iron,t)
def garden():
    b=Batch('路灯、旗台与场地围护',P)
    for y in pts(-370,-296,5):
        for x in (52,84):lamp(b,x,y,0,True)
    for y in pts(-255,-91,9):
        lamp(b,98,y,pi,True)
    for t in pts(.1,.96,9):
        lamp(b,-50+88*t,96-96*t,.78)
    for x in [-89,-64,-24,-2]:
        for y in [-26,28]:lamp(b,x,y,pi/2)
    for y in [-82,-118,-152,-185]:
        for x in [156,220,293]:lamp(b,x,y)
    for x in [-83,-40,-5,34,88]:lamp(b,x,-391,pi/2,True)
    for a,c in [((-180,4),(-80,103)),((-53,130),(10,192)),((-79,-211),(-87,-379)),((-88,-383),(51,-402)),((87,-396),(92,-296)),((36,-377),(36,-304)),((36,-296),(36,-284)),((36,-276),(36,-204)),((290,-85),(290,-18)),((235,53),(224,192))]:
        fence(b,a,c)
    for i in range(4):b.box(-45,-26,.18+.19*i,13-1.45*i,6.8-.95*i,.21,basalt)
    b.beam((-45,-26,.84),(-45,-26,18.55),.144,iron,14,.075)
    b.beam((-45,-26,18.54),(-45,-26,18.82),.14,gold,12)
    def flag(u,v):return (-45+u,-26+.21*sin(u*2.1)*u*.38,18.22-v-.032*u*u)
    for j in range(15):
        for k in range(6):
            b.poly([flag(u*3.56/15,v*2.36/6) for u,v in [(j,k),(j+1,k),(j+1,k+1),(j,k+1)]],red)
    for off in [-.012,.012]:
        for x,y,r,ang in [(.59,.59,.354,0),(1.18,.23,.118,-.45),(1.42,.47,.118,.23),(1.42,.83,.118,.01),(1.18,1.06,.118,-.18)]:
            vs=[]
            for j in range(10):
                a=tau*j/10+ang;u=r*(.39 if j%2 else 1)
                xx,yy,zz=flag(x+u*sin(a),y-u*cos(a))
                vs.append((xx,yy+off,zz))
            b.poly(vs,gold)
    # white open pergola on a triangular footprint near the plaza
    for a,c in [((9,9),(24,-1)),((24,-1),(11,-5)),((11,-5),(9,9))]:
        b.line(a,c,3.69,3.2,.24,wall)
        for t in pts(0,1,4):
            x=a[0]+t*(c[0]-a[0]);y=a[1]+t*(c[1]-a[1])
            b.disk(x,y,.01,.19,3.68,deep,10)
            b.disk(x,y,.15,.48,.24,grey,16)
    b.finish()
    b=Batch('绿篱与树池',P)
    for x in [48,88]:
        b.box(x,-338,.22,2.6,77,.39,leaf)
        row((x,-377),(x,-298),12,5.1)
    for x in [53,102]:
        row((x,-260),(x,-210),7,6.7)
    row((50,-366),(50,-298),30,1.3,'bush')
    for x in (40,47):
        row((x,-193),(x,-197),3,4.3,'spire')
    row((-68,-216),(-66,-254),7,4.3)
    row((-67,-352),(-68,-377),6,4.2)
    row((107,-281),(147,-281),8,6.3)
    for y in (-87,-116,-149,-181):
        row((157,y),(292,y),24,6)
    grove(189,-215,53,46,75,7.4)
    grove(266,-216,28,5,12,5)
    grove(208,-244,23,12,18,5)
    grove(119,-133,33,32,21)
    grove(186,-103,59,12,23,5.7)
    row((303,-169),(317,-60),28,8.6)
    row((314,-146),(327,-57),24,7.3,'spire')
    row((238,-231),(291,-193),16,8.2)
    row((165,-271),(214,-254),13,7)
    row((160,-80),(289,-80),32,7.4)
    row((179,-8),(295,-8),26,7.4)
    row((297,-68),(295,-13),15,8.5)
    grove(170,-42,9,58,32,9)
    grove(119,2,44,8,12,4.4)
    for j in range(3):
        row((-45+j*5,84+j*4),(28+j*6,10+j*6),18,7+j*.7)
        row((-83-4*j,109-3*j),(-166-4*j,28-3*j),20,8)
    row((-4,152),(2,93),10,6)
    for y in [133,145,157]:row((-32,y),(-9,y+17),6,5)
    row((67,188),(131,203),13,6.8)
    row((132,203),(203,194),15,6.3)
    row((209,185),(227,66),24,7)
    row((58,224),(202,195),20,5.1)
    row((68,176),(77,91),13,5)
    row((119,15),(183,-2),14,5.3)
    row((0,57),(17,74),6,6.9)
    row((-115,-28),(-148,-14),11,7)
    row((-88,-17),(-85,15),6,7.2)
    row((-79,15),(-56,48),7,6.6)
    row((-56,51),(-57,72),5,6)
    row((-33,71),(-34,49),5,6)
    row((-29,46),(-8,19),7,6.2)
    row((-7,14),(1,-11),6,6.7)
    row((16,-22),(30,-33),5,6.5)
    row((-106,-18),(-79,20),9,7)
    row((-161,21),(-98,78),16,6)
    grove(-17,77,16,18,12,5.6)
    for a,beta in [(-.13,1.17),(1.94,2.83),(3.51,4.03)]:
        for t in pts(a,beta,8):tree(88+45*cos(t),-40+44*sin(t),rr(4.2,6.8))
    for k,(x,y) in enumerate([(-30,-70),(-6,-119)]):
        for s in (-1,1):
            if not k and s<0:
                for a,c,n in [(-73.5,-31.5,8),(-26.5,-23.4,1),(-18.4,-10.5,2)]:
                    row((a,-82),(c,-82),n,5.8)
                    b.box((a+c)/2,-82,.31,c-a,1.7,.50,leaf)
                for cx in (-29.1,-20.9):plaza(b,cx,-78,3.2,14.2,sand,.077)
            else:
                row((x-42,y+12*s),(x+19,y+12*s),12,6.8)
                b.box(x-12,y+12*s,.31,63,1.7,.50,leaf)
        grove(x-44,y,10,12,6,6)
    row((-107,-62),(-46,-186),23,7.3)
    row((-118,-64),(-59,-188),23,6.2)
    row((37,-82),(49,-112),7,5)
    row((60,-139),(61,-182),8,6.3)
    for q in [(-14,23,-26,38),(-81,-20,-79,5),(-70,30,-60,41),(-37,74,-37,53)]:
        row(q[:2],q[2:],13,1.65,'bush')
    b.finish()
def build():
    base();paths();garden()

