"""人行高度可见的校园生活小品。按模型比例补配，非现场实测。"""
import random
from palette import *

GROUP = '11 校园生活'
ink = mat('校道 · 墨绿搪瓷', '175653', .46, .21)
shade = mat('校道 · 铸铁灰', '293b40', .53, .29)
mint = mat('校道 · 晒白绿', '8ab9a3')
canopy = mat('校道 · 蓝绿阳光板', '629996', .32, .24)
gum = mat('校道 · 橡胶', '233136')
paint = mat('校道 · 蜂蜜黄', 'f4b03d', .42)
paint2 = mat('校道 · 瓷青', '3b829a', .43)
paper = mat('校道 · 海报纸', 'fff6dc')
pink = mat('校道 · 蔷薇', 'ed6572')
poppy = mat('校道 · 朱槿', 'c33339')
woody = mat('校道 · 竹色', 'bb8759')
green = mat('校道 · 花叶', '417a4c')
citron = mat('校道 · 叶芽', '91bb54')
inlay = mat('校道 · 立缘石', 'b6b8ae')
fontface = {}


def glyph(char):
    """留正面字模，避免在 Web 端为每个小字生成成百上千个倒角面。"""
    if char not in fontface:
        c = bpy.data.curves.new('校道字模', 'FONT')
        c.font = bpy.data.fonts.load(os.path.join(os.environ.get('WINDIR','C:/Windows'),
                                                 'Fonts','simhei.ttf'), check_existing=True)
        c.body = char
        c.resolution_u = 2
        o = bpy.data.objects.new('字模', c)
        col(GROUP).objects.link(o)
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
        m = e.to_mesh()
        m.calc_loop_triangles()
        vs = [(v.co.x, v.co.y) for v in m.vertices]
        xl, yl = [min(p[k] for p in vs) for k in range(2)]
        xh, yh = [max(p[k] for p in vs) for k in range(2)]
        size = max(xh-xl, yh-yl, .8)
        vs = [((x-(xl+xh)/2)/size, (y-(yl+yh)/2)/size) for x,y in vs]
        fs = [tuple(t.vertices) if t.normal.z >= 0 else tuple(t.vertices)[::-1]
              for t in m.loop_triangles]
        fontface[char] = vs, fs
        e.to_mesh_clear()
        bpy.data.objects.remove(o,do_unlink=True)
        bpy.data.curves.remove(c)
    return fontface[char]


def text(b, caption, x, y, z, h, color=milk, spacing=1.25):
    for i,ch in enumerate(caption):
        vs,fs = glyph(ch)
        u = x+h*(i-(len(caption)-1)*.5)*spacing
        b.mesh([(u+h*px,y,z+h*pz) for px,pz in vs],fs,color)


def labelbar(b,x,y,z,w,h,m):
    b.poly([(x+dx*w/2,y,z+dz*h/2) for dx,dz in [(-1,-1),(1,-1),(1,1),(-1,1)]],m)


def pointer(b,x,y,z,a):
    d = .235
    for shape in [[(-.085,-.42),(.085,-.42),(.085,.24),(-.085,.24)],
                  [(-.48,.07),(-.36,-.05),(0,.282),(0,.54)],
                  [(0,.282),(.36,-.05),(.48,.07),(0,.54)]]:
        b.poly([(x+(u*cos(a)+v*sin(a))*d,y,z+(v*cos(a)-u*sin(a))*d) for u,v in shape],paper)


def sign(name,x,y,yaw,rows):
    b = Batch('双柱指路牌 · '+name,GROUP,(x,y,0),yaw)
    b.box(0,0,.148,2.03,.62,.17,grey)
    for s in (-1,1):
        b.box(s*.864,0,.32,.187,.18,.45,shade)
        b.box(s*.864,0,1.47,.087,.084,2.69,ink)
        b.box(s*.864,0,2.826,.096,.105,.043,paint)
    b.box(0,.009,2.705,1.72,.1,.055,woody)
    for j,(caption,direction) in enumerate(rows):
        z = 2.408-.486*j
        b.box(0,0,z,1.596,.094,.438,ink)
        b.box(-.772,-.02,z,.052,.077,.438,paint if j==0 else mint)
        text(b,caption,-.147,-.055,z,.214)
        pointer(b,.528,-.055,z,radians(direction))
    return b.finish()


def notice(x,y,angle,title):
    b=Batch('校园橱窗 · '+title,GROUP,(x,y,0),angle)
    for sign in (-1,1):
        b.box(sign*2.27,0,.206,.35,.51,.26,grey)
        b.box(sign*2.27,0,1.41,.125,.14,2.49,ink)
        b.beam((sign*2.27,0,2.15),(sign*2.27,-.38,2.52),.034,shade,5)
    b.box(0,-.08,2.59,5.02,.94,.132,ink)
    b.box(0,-.552,2.56,5.02,.04,.045,paint)
    b.box(0,.045,1.58,4.5,.18,1.79,ink)
    b.box(0,-.046,1.434,4.35,.044,1.36,wall)
    b.box(0,-.098,.726,4.54,.296,.046,shade)
    text(b,title,0,-.055,2.254,.166,spacing=1.5)
    for s in (-1,1):
        b.box(s*1.42,-.064,2.245,1.39,.041,.018,woody)
    for j,m in enumerate([paint2,poppy,ink,paint,green,paint2]):
        u = (j-2.5)*.694
        labelbar(b,u+.02,-.077,1.405,.618,1.094,grey)
        labelbar(b,u,-.083,1.427,.615,1.094,paper)
        labelbar(b,u,-.087,1.845,.615,.26,m)
        if j in (1,4):
            # 简化校报插图，田径场与连廊
            labelbar(b,u,-.09,1.536,.49,.24,mint)
            for t in range(5):
                labelbar(b,u-.18+t*.089,-.093,1.504,.025,.155,paper)
            labelbar(b,u,-.096,1.61,.435,.059,wall)
        else:
            for k in range(2):
                labelbar(b,u-.126+k*.244,-.09,1.535,.212,.21,m if k else mint)
                labelbar(b,u-.126+k*.244,-.094,1.535,.087,.04,paper)
        for k in range(5):
            labelbar(b,u-(.055 if k==4 else 0),-.09,1.344-.084*k,
                     .361 if k==4 else .468,.018,iron if k else shade)
        labelbar(b,u,-.1,1.845,.304,.032,paper)
    for off in (-2.17,0,2.17):
        b.box(off,-.117,1.427,.047,.062,1.37,iron)
    b.finish()


def wheel(b,x,y,z):
    # 八面窄胎轮廓，亮银轮圈和交叉辐条
    for rad,thickness,half,m in [(.323,.022,.024,gum),(.295,.012,.016,iron)]:
        n=16
        vs=[]
        for i in range(n):
            a=tau*i/n
            for dx,r in [(-half,rad-thickness),(-half,rad+thickness),
                         (half,rad+thickness),(half,rad-thickness)]:
                vs.append((x+dx,y+r*cos(a),z+r*sin(a)))
        fs=[]
        for k in range(n):
            for j in range(4):
                p,q=k*4,(k+1)%n*4
                fs.append((p+j,q+j,q+(j+1)%4,p+(j+1)%4))
        b.mesh(vs,fs,m)
    for i in range(6):
        a=pi*i/6
        for d in [-1,1]:
            b.poly([(x+.009*s,y+.298*s*cos(a)-.005*f*sin(a),z+.298*s*sin(a)+.005*f*cos(a))
                    for s,f in [(-1,-d),(1,-d),(1,d),(-1,d)]],iron)
    b.beam((x-.067,y,z),(x+.067,y,z),.034,iron,6)


def bike(b,x,y,color,delta):
    def tube(a,c,m=color,r=.019):b.beam((x+a[0],y+a[1],a[2]),(x+c[0],y+c[1],c[2]),r,m,5)
    z=.515
    for v in (-.524,.524):wheel(b,x,y+v,z)
    drive=(0,0,.473)
    seat=(0,-.16,.985+delta)
    head=(0,.354,.944)
    rear=(0,-.524,z)
    tube(rear,drive)
    tube(rear,seat)
    tube(drive,seat,r=.027)
    tube(seat,head,r=.024)
    tube(drive,head,r=.026)
    for sign in (-1,1):
        tube((sign*.041,.524,z),head,r=.017)
    tube(head,(0,.316,1.247),iron,.018)
    tube((-.278,.316,1.246),(.278,.316,1.246),iron,.014)
    for s in (-1,1):
        tube((.155*s,.316,1.246),(.285*s,.316,1.246),gum,.024)
    tube(seat,(0,-.183,1.094+delta),iron,.017)
    b.box(x,y-.189,1.107+delta,.155,.236,.06,gum)
    b.beam((x-.049,y,.473),(x+.062,y,.473),.085,shade,8)
    tube((.062,0,.473),(.062,-.524,z),shade,.026)
    b.box(x+.107,y-.124,.502,.117,.061,.032,iron)
    tube((.066,0,.473),(.066,-.124,.502),iron,.014)
    b.box(x,y-.627,.874,.069,.031,.034,red)
    b.box(x,y-.44,.86,.152,.415,.033,shade)
    tube(rear,(0,-.586,.846),iron,.018)
    tube(rear,(0,-.31,.846),iron,.018)
    tube((0,.02,.512),(-.163,.15,.154),shade,.013)


def shelter(x,y,a,n):
    b=Batch('自行车棚 · 弧顶',GROUP,(x,y,0),a)
    w=n*.969+1.4
    b.box(0,0,.102,w,2.78,.126,inlay)
    for s in (-1,1):
        u=s*(w*.5-.19)
        b.box(u,.968,.224,.265,.272,.25,grey)
        b.box(u,.968,1.419,.112,.112,2.589,ink)
        b.beam((u,.968,1.78),(u,-.75,2.644),.052,ink,6)
        b.box(u,.969,.855,.162,.163,.125,paint)
    # 折弧板共享侧边，仰看时中间不会漏出天空。
    vertices=[]
    for j in range(9):
        d=-1.49+j*.3725
        z=2.797-.109*d*d
        for dz in (-.018,.018):
            for s in (-1,1):
                vertices.append((s*(w+.31)/2,d,z+dz))
        b.box(0,d,z+.008,w+.386,.055,.066,sill)
    faces=[]
    for i in range(0,32,4):
        faces.extend([(i,i+4,i+5,i+1),(i+2,i+3,i+7,i+6),
                      (i,i+2,i+6,i+4),(i+1,i+5,i+7,i+3)])
    faces.extend([(0,1,3,2),(32,34,35,33)])
    b.mesh(vertices,faces,canopy)
    for j in range(n+1):
        u=(j-n/2)*.968
        b.box(u,0,.173,.052,2.2,.013,milk)
        if j%2==0:
            for v in (-1,1):b.beam((u,0,2.754),(u,1.412*v,2.538),.028,ink,5)
    b.box(0,.772,.407,w-.22,.069,.062,iron)
    for j in range(n):
        if j==2:continue
        bike(b,(j+.5-n/2)*.968,-.154+.069*(j%3),
             [paint,paint2,mint,red,grey,ink,wall][j%7],(j%3-1)*.034)
    b.finish()


def bin_pair(x,y,a):
    b=Batch('双投口分类箱',GROUP,(x,y,0),a)
    b.box(0,0,.145,1.198,.566,.123,shade)
    b.box(0,0,.682,1.116,.442,.988,ink)
    for i,m in enumerate([paint2,green]):
        u=(i-.5)*.539
        b.box(u,-.231,.619,.47,.035,.774,m)
        b.box(u,-.234,1.026,.392,.068,.153,shade)
        b.box(u,-.274,1.119,.419,.099,.026,iron)
        labelbar(b,u,-.267,.602,.139,.135,wall)
        labelbar(b,u,-.275,.602,.078,.085,m)
    b.box(0,-.048,1.21,1.207,.565,.06,sill)
    b.finish()


def flowers(b,x,y,z,r,shadecolor,seed):
    # 花瓣、花蕊和两片折叶组成一簇四季草花
    a0=seed*tau
    for i in range(4):
        a=a0+i*pi*.5
        cs,sn=cos(a),sin(a)
        def atp(u,v,w):return x+(u*cs-v*sn)*r,y+(u*sn+v*cs)*r,z+r*w
        b.poly([atp(.03,0,.07),atp(.56,-.41,.18),atp(1,0,.55),atp(.56,.41,.18)],shadecolor)
        if i%2==0:
            b.poly([atp(.01,0,-1.48),atp(.8,-.52,-.86),atp(1.6,0,-.03),atp(.88,.4,-.77)],
                   green if i==0 else citron)
    b.poly([(x+r*.32*cos(i*pi/2),y+r*.32*sin(i*pi/2),z+r*.18) for i in range(4)],paint)
    b.poly([(x-r*.096,y,z-2*r),(x+r*.096,y,z-2*r),(x+r*.096,y,z),(x-r*.096,y,z)],green)


def bed(x,y,w,a=0,variety=0):
    rng=random.Random(f'{x}/{y}')
    b=Batch('季花 · 组合树池',GROUP,(x,y,0),a)
    b.box(0,0,.275,w,.883,.373,grey)
    b.box(0,0,.426,w+.084,.984,.115,sand)
    b.box(0,0,.492,w-.145,.805,.073,soil)
    b.box(0,0,.564,w-.197,.771,.118,green)
    for i in range(max(4,round(w/.83))):
        u=-w*.5+.41+i*.83
        if u<=w*.5-.22:b.box(u,-.444,.288,.014,.027,.194,basalt)
    colors=[[pink,poppy,poppy,wall],[paint,amber,wall,paint],[pink,wall,poppy,pink]][variety%3]
    for i in range(3):
        for t in pts(-w*.5+.142,w*.5-.142,max(4,int(w*5))):
            r=rng.uniform(.074,.123)
            flowers(b,t+rng.uniform(-.042,.042),(i-1)*.244+rng.uniform(-.057,.057),
                    .599+1.49*r,r,rng.choice(colors),rng.random())
    b.finish()


def security():
    b=Batch('南校门 · 门厅与岗亭饰面',GROUP,(69,-383,0))
    b.box(9.17,1,.153,11.88,5.564,.177,basalt)
    b.box(-7,0,.129,2.59,1.93,.141,basalt)
    for j in (-1,1):
        b.box(4.81+j*.134,-1.999,1.617,.024,.082,.587,iron)
    b.box(4.81,-2.062,.155,2.627,.927,.137,grey)
    b.box(4.81,-2.176,.233,2.05,.546,.027,shade)
    # 门卫室的侧窗与背窗给穿过大门后回看留出细部。
    for k in range(3):
        u=6.07+k*3.24
        b.box(u,3.654,1.973,2.699,.113,1.907,sill)
        b.box(u,3.722,1.972,2.473,.063,1.766,glass[1])
        for off in (-.653,0,.653):b.box(u+off,3.775,1.973,.044,.068,1.765,iron)
        b.box(u,3.754,2.453,2.43,.065,.054,sill)
        b.box(u,3.747,1.012,2.77,.34,.114,grey)
    for s in (-1,1):
        f=9.17+s*5.8
        b.box(f+s*.049,.829,1.963,.109,2.25,1.994,sill)
        b.box(f+s*.105,.829,1.977,.069,2.091,1.82,glass[2])
        b.box(f+s*.164,.829,2.43,.095,2.153,.045,iron)
        b.box(f+s*.144,.829,1.018,.306,2.27,.099,grey)
        for j in range(9):b.box(f+s*.171,.829+(j-4)*.232,1.973,.055,.029,1.806,iron)
    # 伸缩门底部导轨、小轮与轮罩
    for j in range(4):
        u=-5.4+.546*j
        b.beam((u,.118,.236),(u,.259,.236),.142,gum,9)
        b.beam((u,.103,.236),(u,.118,.236),.075,iron,9)
    for u in (-4.78,2.69):
        b.box(u,-.02,.121,1.38,.085,.075,iron)
    for u in (-15.5,-13.22,-10.95,-8.68,-4.539,2.575,7.04,10.8,14.8):
        b.disk(u,-4.04,.061,.183,.117,grey,10)
        b.disk(u,-4.04,.178,.086,.582,shade,10)
        b.disk(u,-4.04,.76,.087,.087,paint,10)
        b.disk(u,-4.04,.847,.081,.103,iron,10)
    b.finish()
    b=Batch('西北门 · 门亭窗线和铝板',GROUP,(-66.6,116.6,0),radians(-135))
    for s in (-1,1):
        u=15.7*s
        b.box(u,0,.121,5.06,4.52,.151,basalt)
        for t in (-1,1):
            for j in (-1,1):
                b.box(u+j*1.145,t*2.134,1.973,.075,.075,2.173,iron)
                b.box(u+t*2.384,j*1.004,1.973,.082,.068,2.134,iron)
            for h in (1.009,2.57,2.954):
                b.box(u,t*2.151,h,4.85,.107,.062,iron)
                b.box(u+t*2.416,0,h,.086,4.195,.062,iron)
        for x in (-3.07,-1.638,0,1.638,3.07):
            b.box(u+x,0,5.16,.131,6.35,.172,iron)
    b.finish()


def borders():
    b=Batch('南道 · 透水铺装与排水',GROUP)
    for x0 in (53.38,83.51):
        for y0,y1 in [(-378,-367),(-343,-330),(-324,-295)]:
            b.line((x0,y0),(x0,y1),.134,.392,.116,inlay)
            for y in pts(y0,y1,max(1,int((y1-y0)/2.3))):
                b.box(x0,y,.195,.39,.043,.022,grey)
    for x in (53.68,83.2):
        for y in (-373,-334,-317,-298):
            b.box(x,y,.099,.354,1.198,.061,shade)
            for t in pts(-.51,.51,9):b.box(x,y+t,.134,.282,.042,.016,iron)
    for x in (67,72):
        for y in (-292,-277):
            b.box(x,y,.129,2.764,.334,.035,iron)
            for i in range(14):b.box(x+(i-6.5)*.186,y,.154,.074,.286,.024,shade)
    for x in (66.15,92.73):
        for y0,y1 in [(-251,-234),(-227,-213)]:
            b.line((x,y0),(x,y1),.132,.224,.104,inlay)
    b.finish()


def dining_entrance():
    # 南北两面均在原建筑的雨棚和五根柱子之后。仅为外观门厅。
    for y,a in ((-255,0),(-161,pi)):
        b=Batch('学生食堂 · 入口雨棚与玻璃门',GROUP,(126,y,0),a)
        b.box(0,-.467,2.838,11.5,.94,4.5,wall)
        b.box(0,-.995,4.438,11.25,.2,1.08,ink)
        b.box(0,-1.13,3.982,11.38,.085,.046,paint)
        text(b,'学生食堂',0,-1.119,4.47,.643,spacing=1.58)
        for s in (-1,1):
            labelbar(b,s*3.85,-1.119,4.47,2.35,.042,woody)
            x=2.8*s
            b.box(x,-.962,2.201,5.158,.17,3.136,shade)
            for k in range(4):
                u=x+1.23*(k-1.5)
                b.box(u,-1.051,2.02,1.184,.078,2.628,glass[3])
                b.box(u,-1.066,3.552,1.186,.049,.344,glass[2])
                b.box(u,-1.102,2.171,1.184,.018,.075,mint)
                b.box(u,-1.108,.762,1.184,.052,.166,iron)
                if k in (1,2):
                    h=x+(1 if k==2 else -1)*.164
                    b.box(h,-1.231,1.75,.043,.044,.768,iron)
                    for t in (1.445,2.053):b.box(h,-1.168,t,.032,.141,.04,iron)
        for k in range(3):
            d=2.9-.344*k
            b.box(0,-d,.15+k*.157,11.97,.361,.146,sill)
            b.box(0,-d-.106,.232+k*.157,11.97,.028,.024,iron)
        b.box(0,-1.67,.537,11.94,.998,.124,sand)
        for x in (-8,8):
            b.box(x,-1.26,.671,.86,.728,.71,brick)
            b.box(x,-1.26,1.04,.959,.837,.084,amber)
            b.box(x,-1.26,1.085,.831,.713,.044,soil)
            for j in range(18):
                a=tau*j/18
                def fr(rad,side,z):return (x+rad*cos(a)-side*sin(a),-1.26+rad*sin(a)+side*cos(a),z)
                b.poly([fr(0,0,1.09),fr(.29,-.1,1.39),fr(.53,0,1.45+.262*sin(4*a)),
                        fr(.27,.094,1.44)],citron if j%3==0 else green)
        b.finish()


def athletics_equipment():
    # 保持跑道无障碍，在场边配运动员坐凳、训练锥和跨栏器材。
    b=Batch('田径场 · 场边训练器材',GROUP)
    for cy in (-284,-315):
        for t in (-1,1):
            b.box(39.05,cy+t*1.45,.34,.57,.235,.432,grey)
            b.box(39.24,cy+t*1.45,.744,.075,.133,.72,ink)
        for i in range(4):b.box(38.838+.134*i,cy,.61,.119,3.86,.093,woody)
        for i in range(2):b.box(39.229,cy,.894+.157*i,.064,3.87,.13,woody)
        for i in range(3):
            y=cy+2.76+.49*i
            b.box(38.36,y,.128,.342,.342,.071,shade)
            b.beam((38.36,y,.158),(38.36,y,.464),.129,red,9,.063)
            b.beam((38.36,y,.464),(38.36,y,.554),.063,wall,9,.044)
            b.beam((38.36,y,.554),(38.36,y,.664),.044,red,9,.022)
    for k in range(4):
        y=-310+1.21*k
        for s in (-1,1):
            b.box(41.4+s*.561,y,.589,.042,.051,.903,iron)
            b.box(41.4+s*.561,y+.317,.129,.072,.738,.081,paint2)
        b.box(41.4,y,1.026,1.269,.058,.089,milk)
        for i in (-2,-1,0,1,2):
            b.box(41.4+i*.234,y,1.027,.113,.068,.091,paint2)
    b.finish()


def build():
    security()
    borders()
    dining_entrance()
    athletics_equipment()
    shelter(85.12,-355,-pi/2,7)
    shelter(52.61,-340,pi/2,6)
    for x,y,w,a,v in [
        (57.11,-384.08,5.76,0,0),(77.45,-385.61,4.07,0,1),(82.23,-385.61,4.48,0,0),
        (85.22,-375,3.2,pi/2,1),(52.71,-375,3.43,pi/2,0),
        (78.58,-275.29,5.54,pi/2,0),(89.07,-272.33,3.95,0,1),
        (58.52,-202.9,3.42,pi/2,2),(109.44,-258,4.65,0,0),
        (136.44,-258,4.67,0,1),(-61,-32,4.5,0,2),(-29,-32,4.48,0,2),
        (-8.92,-108.9,3.69,0,0),(-37.2,-60.4,3.65,0,1),
    ]:bed(x,y,w,a,v)
    for t in (-1,1):
        x,y,_=at((-66.6,116.6),radians(-135),3.4*t,-1.824,0)
        bed(x,y,5.32,radians(-135),0 if t>0 else 1)
    for x,y,a in [(85.2,-347, -pi/2),(51.3,-313,pi/2),(97.3,-225,-pi/2),
                  (66.52,-183,pi/2),(99.3,-155,-pi/2),(48.4,-105,pi/2),
                  (-65.9,-32,pi),(-24.31,-60.4,0),(164.8,-77.9,0)]:
        bin_pair(x,y,a)
    sign('操场东侧',56,-285,0,[('教学区',0),('田径场',-90),('食堂',90)])
    sign('教学区口',66.75,-197,0,[('教学区',-45),('篮球场',45),('环形楼',0)])
    sign('西北门内',-39.28,77,pi,[('升旗广场',0),('教学区',0),('环形楼',-45)])
    sign('篮球场南',163,-90,-pi/2,[('篮球场',-45),('宿舍区',45),('食堂',90)])
    notice(-30,-60.7,0,'校园风采')
    notice(94.7,-218,-pi/2,'校园公告')
