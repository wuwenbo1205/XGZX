"""新干中学东部运动区。卫星图约束外廓，场线、看台断面及器材按常见规格补足。"""
from math import cos, sin, pi, acos, asin, radians, hypot, atan2
from core import Batch, mat


OVAL = (137.8, 108.1, radians(8.1))
SOUTH = (-12, -303, pi)
COURTS = (230.2, -44.9, radians(-1.2))
STADIUM = '06B 县体育场'
SCHOOL = '05 运动区'


class Part(Batch):
    """Local axes x = across, y = along the pitch. Keep each part editable."""
    def __init__(self, name, origin, shift=(0,0)):
        x,y,a=origin
        dx,dy=shift
        loc=(x+cos(a)*dx-sin(a)*dy,y+sin(a)*dx+cos(a)*dy,0)
        prefix='县体育场 · ' if origin==OVAL else '校内田径场 · ' if origin==SOUTH else ''
        super().__init__(prefix+name,STADIUM if origin==OVAL else SCHOOL,loc,a)

    def line(self, x, y, z, x2, y2, w, m, h=.012):
        self.box((x+x2)*.5,(y+y2)*.5,z,hypot(x2-x,y2-y),w,h,m,atan2(y2-y,x2-x))

    def face(self, pts, m):
        self.poly(pts,m)

    def arc(self,x,y,z,r,w,m,a=0,b=2*pi,n=48):
        # Joined quads, no cracks in curves and no overlapping box ends.
        for k in range(n+1):
            t = a+(b-a)*k/n
            lo = (x+(r-w*.5)*cos(t),y+(r-w*.5)*sin(t),z)
            hi = (x+(r+w*.5)*cos(t),y+(r+w*.5)*sin(t),z)
            if k:
                self.face([p,q,hi,lo],m)
            p,q = lo,hi

    def disc(self,x,y,z,r,m,n=32):
        self.face([(x+r*cos(i*2*pi/n),y+r*sin(i*2*pi/n),z) for i in range(n)],m)

    def done(self, school_stand=False):
        if school_stand:
            # 校内看台纵向长约 81 m，中间 22 m 平台保持原宽，只收窄两侧彩阶。
            def wing(y):
                return y if abs(y)<=11.1 else (1 if y>0 else -1)*(11.1+(abs(y)-11.1)*29.4/48.9)
            self.v=[(47.1+(x-47.1)*.76,wing(y),z) for x,y,z in self.v]
        self.finish()


def running_track(origin):
    brick = mat('田径场 · 赤陶塑胶','BC493D')
    border = mat('田径场 · 暗红缓冲带','A23730')
    white = mat('田径场 · 象牙白','FFFAE8')
    start = mat('田径场 · 接力黄标','F2C457')
    edge = mat('田径场 · 排水边','C8BFA8')
    # 36.50 m inner radius + 30 cm measurement offset, two 84.39 m straights.
    r, d, lane = 36.5, 42.195, 1.22
    road = Part('01 椭圆跑道与缓冲带',origin)
    lines = Part('02 八道分道线与错位起跑线',origin)
    road.box(0,0,.066,94.2,2*d,.132,edge)
    road.box(0,0,.122,93.6,2*d,.045,border)
    road.box(0,0,.139,2*(r+8*lane),2*d,.025,brick)
    for sign in [-1,1]:
        a = 0 if sign==1 else pi
        road.arc(0,d*sign,.132,46.94,.32,edge,a,a+pi,96)
        road.face([(46.8*cos(a+i*pi/96),d*sign+46.8*sin(a+i*pi/96),.144) for i in range(97)],border)
        road.arc(0,d*sign,.1515,r+4*lane,8*lane,brick,a,a+pi,96)
        for i in range(96):
            t=a+i*pi/96
            t2=t+pi/96
            pt=(47.1*cos(t),d*sign+47.1*sin(t))
            qt=(47.1*cos(t2),d*sign+47.1*sin(t2))
            road.face([(*pt,0),(*qt,0),(*qt,.132),(*pt,.132)],edge)
        for i in range(9):
            radius = r+i*lane
            w=.145 if i in (0,8) else .085
            lines.arc(0,d*sign,.174,radius,w,white,a,a+pi,100)
            lines.box(radius*sign,0,.168,w,2*d,.012,white)
    # Extra straight for sprint starts, as visible next to the east stands.
    road.box(41.5,-56.25,.07,11.2,28.11,.14,border)
    road.box(41.5,50.0,.07,11.2,15.61,.14,border)
    for i in range(9):
        lines.box(r+lane*i,-55.3,.16,.083,26.2,.01,white)
        lines.box(r+lane*i,49.3,.16,.083,14.2,.01,white)
    for finish in [d,d-100,d-110]:
        lines.box(r+4*lane,finish,.177,8*lane,.16,.012,white)
    for i in range(8):
        R=r+i*lane
        if i>0:
            for sign in (1,-1):
                t=(2 if sign==1 else 1)*pi*(i*lane-.1)/(R+.2)
                x0,y0=R*cos(t),d+R*sin(t)
                x1,y1=(R+lane)*cos(t),d+(R+lane)*sin(t)
                lines.line(sign*x0,sign*y0,.179,sign*x1,sign*y1,.12,white)
        for y in [-37,-17,3,23]:
            lines.box(R+.25,y,.179,.39,.12,.012,start)
    if origin==OVAL:
        # 南半圆内的 H 形标记及双圈
        for radius in (10.2,11.8):
            lines.arc(0,-66.3,.174,radius,.12,white,n=64)
        for x in (-1.8,1.8):
            lines.box(x,-66.3,.169,.46,5.4,.012,white)
        lines.box(0,-66.3,.17,3.6,.46,.012,white)
    road.done()
    lines.done()


def pitch(origin):
    # 2025校园影像显示横向深浅绿条纹人造草坪，旧影像中的三角形草块已消失。
    grass = [mat('球场 · 草皮深','447B3D'),mat('球场 · 草皮浅','91BB43')]
    white = mat('球场 · 草坪划线','F9F7DF')
    steel = mat('球场 · 门柱','F5F6EA',rough=.42,metal=.18)
    string = mat('球场 · 尼龙网','DBDFD5')
    yellow = mat('球场 · 角旗','F9BF36')
    pitch = Part('03 足球场 · 草坪与比赛线',origin)
    goal = Part('04 足球场 · 球门和角旗',origin)
    if origin==SOUTH:
        for i in range(26):
            pitch.box(0,-54+108/26*(i+.5),.155,68.5,108/26,.026,grass[i%2])
    else:
        turf=[mat('县体育场 · 草坪深','537F43'),mat('县体育场 · 草坪浅','5A864A')]
        for i in range(16):
            pitch.box(0,-54+6.75*(i+.5),.155,68.5,6.75,.026,turf[i%2])
        for s in (-1,1):
            pitch.face([(s*2.3,59,.17),(s*25,59,.17),(s*5.8,72.0,.17)][::s],turf[0])
    z, w = .184,.16
    pitch.box(0,0,z,68,w,.012,white)
    pitch.arc(0,0,z+.01,9.15,w,white,n=72)
    pitch.disc(0,0,z+.013,.26,white)
    for s in (-1,1):
        pitch.box(s*34,0,z,w,105,.012,white)
        pitch.box(0,s*52.5,z,68,w,.012,white)
        for width,depth in [(40.32,16.5),(18.32,5.5)]:
            pitch.box(0,s*(52.5-depth),z,width,w,.012,white)
            for k in (-1,1):
                pitch.box(k*width*.5,s*(52.5-depth*.5),z,w,depth,.012,white)
        phi=acos(5.5/9.15)
        pitch.arc(0,s*41.5,z+.008,9.15,w,white,-s*pi/2-phi,-s*pi/2+phi,n=26)
        pitch.disc(0,s*41.5,z+.011,.24,white)
        for k in (-1,1):
            ang=atan2(-s,-k)
            pitch.arc(k*34,s*52.5,z+.01,1.0,w,white,ang-pi/4,ang+pi/4,n=14)
            x,y=k*34,s*52.5
            goal.beam((x,y,.168),(x,y,1.87),.035,steel)
            goal.face([(x,y,1.87),(x+.55,y+.23,1.68),(x,y,1.47)],yellow)
        front,back = s*52.5,s*54.25
        for x in (-3.66,3.66):
            goal.beam((x,front,.16),(x,front,2.61),.067,steel,10)
            goal.beam((x,back,.16),(x,back,2.32),.038,steel)
            goal.beam((x,front,2.61),(x,back,2.32),.04,steel)
            for j in range(1,6):
                goal.beam((x,front,.16+j*2.45/6),(x,back,.16+j*2.16/6),.014,string,4)
        goal.beam((-3.66,front,2.61),(3.66,front,2.61),.067,steel,10)
        for j in range(7):
            goal.beam((-3.66,back,.16+j*.36),(3.66,back,.16+j*.36),.016,string,4)
        for i in range(-10,11):
            x=i*7.32/22
            goal.beam((x,back,.16),(x,back,2.32),.014,string,4)
            goal.beam((x,front,2.61),(x,back,2.32),.014,string,4)
    pitch.done()
    goal.done()


def tribune(origin):
    south=origin==SOUTH
    stone=mat('看台 · 米白涂料','E6E2D5')
    fascia=mat('看台 · 灰白混凝土','B6B4AC')
    blue=mat('看台 · 天蓝座区','2789BC')
    gold=mat('看台 · 明黄座区','F4BF25')
    vermilion=mat('看台 · 朱红座区','C14A35')
    treads=mat('看台 · 踏步水泥','857E76')
    stair=mat('看台 · 走道','C9C5BA')
    dark=mat('看台 · 门窗','273A46')
    steel=mat('看台 · 金属构件','63727B',rough=.51,metal=.35)
    roof=mat('校内看台 · 白色顶棚','F1F0E7') if south else mat('县体育场 · 红棕顶棚','884235')
    red=mat('看台 · 绛色横幅','B83C2F')
    b=Part('05 西看台 · 彩色台阶' if south else '05 东看台 · 台阶与疏散廊道',origin,shift=(0,0 if south else -2))
    b.box(57.55,0,.075,20.9,120,.15,fascia)
    for s in (-1,1):
        y=s*35
        b.box(58.5,y,.84,17.6,47.8,1.38,stone)
        b.box(49.68,y,.29,.17,47.8,.24,fascia)
        b.box(49.66,y,1.52,.24,47.8,.12,fascia)
        for j in range(12):
            top=1.53+(j+1)*.39
            x=51.95+j*.96
            if south:
                for i,col in enumerate((gold,vermilion,blue)):
                    b.box(x,s*(11.1+47.8*(i+.5)/3),1.53+.5*(top-1.53),.96,47.8/3,top-1.53,col)
            else:
                b.box(x,y,1.53+.5*(top-1.53),.96,47.8,top-1.53,treads)
                b.box(x-.46,y,top-.022,.04,47.8,.046,fascia)
                for pos in (12.25,34.6,57.6):
                    b.box(x-.24,pos*s,top-.17,.48,1.65,.4,stair)
                    b.box(x+.24,pos*s,top+.015,.48,1.65,.03,stair)
        b.box(65.145,y,3.87,4.31,47.8,4.68,fascia)
        if south:
            b.box(67.2,y,6.35,.22,47.8,.28,stone)
            b.box(67.2,y,7.25,.085,47.8,.095,steel)
            for i in range(97):
                b.box(67.2,s*(11.1+i*47.8/96),6.86,.04,.038,.85,steel)
        else:
            b.box(67.2,y,6.73,.22,47.8,1.04,stone)
            b.box(67.2,y,7.25,.34,47.8,.095,fascia)
            for yy in (21.9,46.6):
                b.box(61.58,s*yy,5.03,.08,3.8,1.64,dark)
                for k in [-1,1]:
                    b.box(61.32,s*yy+k*1.98,5.6,3.35,.18,1.46,stone)
                b.box(61.5,s*yy,6.31,3.63,4.15,.28,stone)
        for yy in (11.3,58.8):
            b.beam((51,s*yy,2.5),(63,s*yy,7.24),.054,steel)
            for i in range(6):
                x=51+2.4*i
                b.beam((x,s*yy,1.52+.948*i),(x,s*yy,2.5+.948*i),.04,steel)
    for s in (-1,1):
        for i in range(8):
            t=.15+1.38*(i+1)/8
            b.box(47.13+(i+.5)*.315,s*23,t/2,.317,5.5,t,stair)
    b.done(south)
    c=Part('06 主席台 · 白色雨棚' if south else '06 主席台 · 红棕雨棚',origin,shift=(0,0 if south else -2))
    c.box(58.5,0,2.58,17.6,22.2,4.86,stone)
    c.box(49.64,0,1.54,.26,5.22,2.81,dark)
    for i in range(-2,3):
        c.box(49.46,i*.96,1.54,.12,.09,2.8,steel)
    c.box(49.32,0,3.08,1.04,6,.24,fascia)
    c.box(49.64,0,3.68,.19,5.41,.98,red)
    for sign in (-1,1):
        c.box(49.45,sign*7.186,.84,2.31,6.084,1.38,stone)
        for i in range(18):
            h=(i+1)*.193
            c.box(49.45,sign*(4.3+.338*i),1.53+.5*h,2.31,.338,h,stair)
        c.beam((48.32,4.14*sign,2.58),(48.32,10.23*sign,6.05),.058,steel)
        for j in range(7):
            c.beam((48.32,sign*(4.14+j*1.015),1.5+j*.578),(48.32,sign*(4.14+j*1.015),2.58+j*.578),.045,steel)
        c.box(49.45,sign*10.66,2.58,2.31,.88,4.86,stone)
    for i in range(4):
        c.box(58.6+i*1.56,0,5.01+.16*(i+1),1.56,21.6,.32*(i+1),fascia)
    c.box(64.51,0,7.65,5.56,22.2,5.3,stone)
    if south:
        c.box(61.7,0,8.22,.18,20.9,3.7,dark)
        for j in range(-5,6):
            c.box(61.56,j*2.08,8.22,.14,.08,3.7,steel)
    else:
        for j in range(-2,3):
            c.box(61.7,j*4.5,7.68,.18,1.14,2.75,dark)
        c.box(53.5,0,9.64,.16,17.9,.79,red)
        for y in (-8.8,8.8):
            c.beam((53.5,y,9.98),(53.5,y,10.52),.033,steel)
    c.box(51.3,0,5.53,.21,21.6,1.1,stone)
    c.box(51.3,0,6.09,.35,21.6,.07,fascia)
    c.box(59.7,0,10.62,16.1,23.6,.22,roof)
    c.box(51.62,0,10.32,.28,23.6,.84,roof)
    rib=fascia if south else mat('县体育场 · 屋面板肋','6C302B')
    for i in range(-11,12):
        c.box(59.7,i,10.76,16,.052,.06,rib)
    for j in (-10.4,-5.2,0,5.2,10.4):
        if abs(j)>10:
            c.box(54.2,j,7.76,.29,.29,5.5,stone)
        c.beam((51.78,j,10.48),(67.5,j,10.48),.082,steel)
        c.beam((51.78,j,10.48),(61.8,j,9.53),.08,steel)
        for i in range(10):
            c.beam((51.78+i,j,10.48),(52.78+i,j,10.48-.095*(i+1)),.041,steel)
            c.beam((52.78+i,j,10.48-.095*(i+1)),(52.78+i,j,10.48),.041,steel)
    c.done(south)


def basketball():
    clay=mat('篮球场 · 红胶','BC4D59')
    green=mat('篮球场 · 水绿面层','319786')
    hard=mat('篮球场 · 宽边','D6B9AD')
    white=mat('篮球场 · 标线','FFF5DF')
    painted=mat('篮球场 · 篮架','CA3B33',rough=.52,metal=.22)
    base=mat('篮球场 · 海绵包角','354F9E')
    post=mat('篮球场 · 护网立柱','28514C')
    orange=mat('篮球场 · 篮圈','F1602E')
    b=Part('篮球场 · 两排场地边界',COURTS)
    for row in range(2):
        midx,midy=(0,-15.5) if row==0 else (-8.715,15.5)
        total=6-row
        b.box(midx,midy,.056,total*17.43,31,.112,hard)
        b.box(midx,midy,.109,total*17.43-.56,30.73,.023,clay)
        for col in range(total):
            x=midx+(col-(total-1)*.5)*17.43
            name=('南排' if row==0 else '北排')+str(col+1)
            court=Part('篮球场 · '+name,COURTS,(x,midy))
            court.box(0,0,.123,15.31,28.32,.02,green)
            court.disc(0,0,.142,1.8,clay)
            court.arc(0,0,.153,1.8,.096,white)
            court.box(0,0,.147,15,.1,.01,white)
            for s in (-1,1):
                court.box(7.5*s,0,.147,.1,28,.01,white)
                court.box(0,14*s,.147,15,.1,.01,white)
                court.box(0,11.1*s,.136,4.9,5.8,.012,clay)
                court.box(0,8.2*s,.147,4.9,.1,.01,white)
                for k in (-1,1):
                    court.box(k*2.45,s*11.1,.147,.1,5.8,.01,white)
                    court.box(k*6.6,s*12.505,.147,.1,2.99,.01,white)
                court.arc(0,s*8.2,.153,1.8,.1,white)
                angle=asin(6.60/6.75)
                court.arc(0,s*12.425,.153,6.75,.11,white,-s*pi/2-angle,-s*pi/2+angle)
                # Backboard, braced extension, rim and net.
                court.box(0,14.88*s,.43,1.52,1.15,.62,base)
                court.box(0,14.99*s,1.83,.17,.21,3.34,painted)
                court.box(0,13.95*s,3.41,.17,2.12,.17,white)
                court.beam((0,15*s,2.17),(0,s*13.07,3.41),.082,white)
                court.box(0,12.83*s,3.60,1.8,.091,1.05,white)
                court.box(0,12.76*s,3.4,.60,.052,.48,painted)
                court.box(0,12.73*s,3.4,.51,.04,.39,white)
                court.box(0,12.69*s,3.18,.13,.18,.053,orange)
                court.arc(0,12.425*s,3.18,.225,.05,orange,n=16)
                for j in range(6):
                    c,t=cos(j*pi/3),sin(j*pi/3)
                    court.beam((.225*c,12.425*s+.225*t,3.18),(.13*c,12.425*s+.13*t,2.82),.012,white,n=4)
            court.done()
    b.done()
    fence=Part('篮球场 · 围网骨架',COURTS)
    corners=[(-52.19,-30.87),(52.19,-30.87),(52.19,0),(34.76,0),(34.76,30.87),(-52.19,30.87)]
    for i, (x,y) in enumerate(corners):
        x2,y2=corners[(i+1)%len(corners)]
        n=round(hypot(x2-x,y2-y)/3.5)
        for j in range(n):
            x0,y0=x+(x2-x)*j/n,y+(y2-y)*j/n
            fence.box(x0,y0,2.03,.078,.078,3.84,post)
            if i in (0,4,5) and j==n//2:
                continue
            for h in (.34,2.16,3.95):
                fence.line(x0,y0,h,x0+(x2-x)/n,y0+(y2-y)/n,.05,post,h=.05)
    fence.done()


def build():
    for origin in (SOUTH,OVAL):
        running_track(origin)
        pitch(origin)
        tribune(origin)
    basketball()
