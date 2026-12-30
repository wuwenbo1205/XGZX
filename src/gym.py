"""新干县体育馆及南附房。北立面与屋顶据实景拟合，侧、背立面推定。"""
from math import sin, cos, pi, radians
from core import Batch, mat, label

GROUP = '06A 县体育馆'
CENTER = (39.0, 134.2, 0)
YAW = radians(2.8)


def build():
    white = mat('体育馆 · 银白铝板', 'e1e3df', .42, .16)
    alu = mat('体育馆 · 铝板阴线', 'aab8c0', .44, .23)
    edge = mat('体育馆 · 深灰立缝', '687786', .48, .26)
    skin = mat('体育馆 · 灰米石材', 'c6bdb0', grain=.065, freq=1.8)
    plinth = mat('体育馆 · 深灰板岩', '696865', grain=.10)
    steps = mat('体育馆 · 赤褐石阶', '936e5e', grain=.085)
    nosing = mat('体育馆 · 石阶边缘', 'ac8974')
    stone = mat('体育馆 · 花岗石扶壁', '846555', grain=.065)
    dark = mat('体育馆 · 窗洞', '283e48')
    frame = mat('体育馆 · 铝合金窗框', '9ea8a3', .35, .50)
    glass = [mat('体育馆 · 玻璃 %d' % i, c, .21, .28)
             for i, c in enumerate(('579193', '417b80', '416a74', '528487'))]
    name = mat('体育馆 · 红铜馆名', 'a53028', .39, .19)
    blue = mat('体育馆 · 蓝灰金属屋面', '567aa3', .48, .25, .035, .55)
    seam = mat('体育馆 · 直立锁边', '7592b2', .38, .30)
    light = mat('体育馆 · 采光带', 'adc9d1', .26, .26)
    annex = mat('体育馆 · 附房屋面', '475457', .45, .16)
    red = mat('体育馆 · 附房南檐', '854f48', .52, .14)

    # 前厅。北面设两排分格窗，玻璃门外的矩形石框支撑六个独立馆名字。
    b = Batch('体育馆 ｜ 主体及围护', GROUP, CENTER, YAW)
    b.box(0, 0, 5.78, 44, 62, 11.56, skin)
    b.box(0, 0, 2.12, 46.6, 64, 4.24, plinth)
    b.box(0, 0, 4.22, 47.3, 64.8, .20, white)
    b.box(0, 33.78, 2.15, 46.54, 4.7, 4.30, skin)
    b.box(0, 33.8, 4.24, 46.9, 4.8, .16, skin)
    for i in range(-30, 31):
        b.box(i*.716, 31.003, 7.86, .018, .019, 7.1, plinth)
    for i in range(1, 11):
        b.box(0, 31.003, 4.32+i*.645, 43.98, .018, .018, plinth)

    def window(x, y, z, w, h, count, a=0, door=False):
        # 玻璃、阴影缝及窗框，局部 +Y 指向室外。
        def piece(u, v, t, width, depth, height, m):
            b.box(x+u*cos(a)-v*sin(a), y+u*sin(a)+v*cos(a),
                  z+t, width, depth, height, m, a)
        piece(0, .054, 0, w+.12, .112, h+.11, dark)
        for i in range(count):
            u = -w/2 + w*(i+.5)/count
            c = dark if door else glass[(i+int(abs(x+y)))%4]
            piece(u, .113, 0, w/count-.046, .034, h-.034, c)
        for i in range(count+1):
            piece(-w/2+w*i/count, .136, 0, .063, .085, h+.05,
                  white if door else frame)
        piece(0, .143, -h/2, w+.17, .147, .07, white)
        piece(0, .143, h/2, w+.17, .12, .065, frame)
        if door or h>1.65:
            piece(0, .15, h*.17, w, .053, .055, white if door else frame)

    for s in (-1, 1):
        for x,w,n in [(2.14,3.35,4), (6.44,3.25,4), (10.78,3.3,4),
                      (15.66,4.4,5), (19.95,1.8,2)]:
            window(x*s,31,10.21,w,1.23,n)
        for x,w,n in [(7.09,2.82,4), (11.51,1.68,2), (19.93,1.75,2)]:
            window(x*s,31,6.42,w,1.94,n)
        b.box(s*9.46,31.36,6.23,.58,.73,3.82,white)
        # 侧、背面按正面开间及窗高延续。
        for i in range(10):
            y = -27.9+6.2*i
            b.box(22.08*s,y-3.06,7.91,.40,.33,7.17,white)
            for z in (6.31,10.14):
                window(22*s,y,z,4.86,1.63,5,-s*pi/2)
            isdoor = i in (1,4,5,8)
            window(23.3*s,y,1.61 if isdoor else 2.43,3.57,
                   3.00 if isdoor else 1.39,4,-s*pi/2,isdoor)
            if isdoor:
                b.box(24.44*s,y,3.32,2.41,4.62,.17,alu)
                b.box(24.38*s,y,.154,2.33,4.42,.29,skin)
        for i in range(4):
            for z in (6.38,10.12):
                window(s*(2.7+5.4*i),-31,z,4.05,1.5,5,pi)
    window(0,31,5.53,5.28,2.42,6,door=True)
    window(0,31,7.35,5.28,.89,6)
    b.box(0,31.37,8.08,19.5,.79,.55,white)
    b.box(0,31.52,8.46,14.1,.07,.07,edge)
    b.box(0,31.52,8.87,14.1,.07,.05,edge)
    for i in range(6):
        x = (2.5-i)*2.64
        b.box(x,31.52,8.82,.048,.075,1.02,edge)
    b.finish()
    for i, char in enumerate('新干县体育馆'):
        x = (2.5-i)*2.64
        y = 31.64
        pos = (CENTER[0]+x*cos(YAW)-y*sin(YAW), CENTER[1]+x*sin(YAW)+y*cos(YAW), 8.93)
        label(char, pos, .88, .91, name, GROUP, yaw=pi+YAW, font='simhei.ttf', depth=.11)

    # 三组石阶、两座中央花池式分隔带及斜扶手。
    b = Batch('体育馆 ｜ 三联大台阶', GROUP, CENTER, YAW)
    base, rise, start, end = .12, 4.20, 36.18, 44.60
    for x, w in [(-10.74,9.22), (0,10.2), (10.74,9.22)]:
        for i in range(24):
            top = base+rise*(24-i)/24
            d = (end-start)/24
            y = start+d*(i+.5)
            b.box(x,y,top*.5,w,d+.008,top,steps)
            b.box(x,y+.47*d,top-.021,w,.046,.044,nosing)

    def ramp(x, w, low, high, m):
        pts = [(start, low+rise if low else 0), (end, low), (end, high), (start, high+rise)]
        b.mesh([(u,y,z) for u in (x-w/2,x+w/2) for y,z in pts],
               [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),
                (2,3,7,6),(3,0,4,7)],m)
    for s in (-1,1):
        for x, w in ((5.61,1.06), (15.71,.80)):
            ramp(s*x,w,0,.72,stone)
            ramp(s*x,w+.075,.72,.82,nosing)
            for j in range(7):
                t = j/6
                y = start+(end-start)*t
                z = .80+rise*(1-t)
                b.beam((s*x,y,z),(s*x,y,z+.37),.035,frame)
            b.beam((s*x,start,5.37),(s*x,end,1.17),.047,frame)
        b.box(20.55*s,33.32,3.04,8.86,6.2,6.08,plinth)
        b.box(20.55*s,33.32,6.10,8.91,6.24,.095,edge)
        b.box(25.12*s,34.03,3.38,.71,7.92,6.76,plinth)
        for k in range(16):
            b.box((16.62+.51*k)*s,36.39,6.54,.031,.032,.88,edge)
        for z in (6.5,6.98):
            b.box(20.48*s,36.39,z,7.86,.036,.035,edge)
    b.finish()

    # 横向微拱，周圈银白封檐，三道偏南的条形天窗。
    b = Batch('体育馆 ｜ 银檐与蓝灰拱顶', GROUP, CENTER, YAW)
    b.box(0,0,11.757,55.88,77.88,.58,alu)
    b.box(0,0,12.88,55.54,77.54,1.64,white)
    b.box(0,0,11.82,56.09,78.09,.68,white)
    b.box(0,0,13.76,56.09,78.09,.62,white)
    for s in (-1,1):
        for i in range(1,23):
            b.box(-28+i*56/23,39.045*s,12.77,.028,.032,2.58,alu)
        for i in range(1,32):
            b.box(28.045*s,-39+i*78/32,12.77,.032,.028,2.58,alu)
        b.box(0,39.05*s,12.17,56,.04,.058,edge)
        b.box(28.05*s,0,12.17,.04,78,.058,edge)
    def height(x):
        return 14.11 + 1.25*(1-(x/27.2)**2)
    for i in range(80):
        l, r = -27.2+i*.68, -27.2+(i+1)*.68
        b.poly([(l,-38.2,height(l)),(r,-38.2,height(r)),
                (r,38.2,height(r)),(l,38.2,height(l))],blue)
        b.box(l,0,height(l)+.019,.041,76.42,.052,seam)
        for s in (-1,1):
            y = 38.2*s
            panel = [(l,y,14.06),(r,y,14.06),(r,y,height(r)+.07),(l,y,height(l)+.07)]
            b.poly(panel if s<0 else panel[::-1],white)
    for s in (-1,1):
        b.box(27.36*s,0,14.155,.36,76.78,.22,white)
        b.box(0,38.46*s,14.14,55.2,.52,.19,white)
    for x in (-10.65,1.20,13.05):
        z = height(x)
        b.box(x,-3.2,z+.12,3.52,56.2,.45,edge)
        b.box(x,-3.2,z+.36,3.21,56.0,.11,light)
        for dx in (-1.57,0,1.57):
            b.box(x+dx,-3.2,z+.44,.14 if dx else .087,56.14,.20,white)
        for i in range(29):
            b.box(x,-31.2+i*2,z+.44,3.23,.15 if i%4==0 else .055,.15,white)
    b.finish()

    # 南侧附房与主馆留出通道，屋脊沿东西向。
    b = Batch('体育馆 ｜ 南附房', GROUP, (47.5,76.3,0), YAW)
    b.box(0,0,3.64,48.5,26.2,7.28,skin)
    b.box(0,0,.57,48.69,26.4,1.13,plinth)
    for s in (-1,1):
        b.box(0,13.28*s,6.94,49.4,.5,.30,white)
        for i in range(10):
            x = -21.6+4.8*i
            window(x,13.11*s,4.88,3.91,2.30,4,0 if s>0 else pi)
            if i in (1,5,8):
                window(x,13.11*s,1.63,3.4,2.99,4,0 if s>0 else pi,True)
                b.box(x,13.51*s,3.22,4.1,1.11,.11,white)
            b.box(x-2.4,13.13*s,3.59,.22,.26,7.14,white)
        for i in range(5):
            window(s*24.26,-10.0+i*5,4.8,3.91,2.37,4,-s*pi/2)
        side = [(s*24.25,-13.1,7.28),(s*24.25,13.1,7.28),(s*24.25,-6,8.79)]
        b.poly(side if s>0 else side[::-1],skin)
    for y1, z1, y2, z2, m in [(-14,7.24,-6,8.84,red),(-6,8.84,14,7.24,annex)]:
        b.poly([(-25,y1,z1),(25,y1,z1),(25,y2,z2),(-25,y2,z2)],m)
        for j in range(65):
            x = -25+50*j/64
            b.beam((x,y1,z1),(x,y2,z2),.039,edge,5)
    for y, z in [(-14,7.24),(-6,8.84),(14,7.24)]:
        b.box(0,y,z-.016,50.12,.21,.17,alu)
    b.finish()
