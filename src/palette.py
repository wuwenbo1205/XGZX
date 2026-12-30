from core import *
wall=mat('瓷面 · 暖象牙','f0eee4',grain=.05)
milk=mat('白色喷涂铝板','fffff8',.37,.12)
grey=mat('暖灰墙砖','b9b8b0',grain=.09)
deep=mat('深灰铝合金','344953',.39,.35)
iron=mat('阳极氧化银','96a7aa',.34,.45)
sill=mat('横向腰线 · 瓷白','dddcd1')
roof=mat('防水混凝土','9fa6a5',grain=.18)
tile=mat('古铜陶板','c27b54',grain=.08)
amber=mat('楼梯间 · 杏黄陶板','e5a56c')
panel=mat('屋面格栅','657577',.58,.2)
glass=[mat('映天 · 玻璃%02d'%i,c,.22,.32,em=.035) for i,c in enumerate(['376076','537d8c','6b97a5','456e80','335566','7f9da4'])]
blue=mat('青蓝玻璃幕墙','449397',.18,.38,em=.06)
gold=mat('鎏金 · 校名字','edbb55',.34,.62,em=.12)
red=mat('朱红','bc3924',.52)
slate=mat('灰蓝沥青','667584',grain=.14,freq=1.4)
pave=mat('浅灰蓝铺地','9cabb2',grain=.10,freq=.9)
sand=mat('路缘与条石','d0cabb',grain=.11)
basalt=mat('深灰石材','4f5353',grain=.22)
brick=mat('赤陶铺地','bd6953',grain=.13)
lawn=mat('草地 · 春夏','93ac64',grain=.29,freq=.30)
leaf=mat('树池 · 麦冬','627f42',grain=.30,freq=1.8)
soil=mat('覆土','715241',grain=.20)
terrace=mat('广场石板 · 米色','d9ceba',grain=.09)
A='02 教学楼与连廊'
R='03 环楼与行政区'
D='04 食堂与学生公寓'
G='01 南门与钟塔'
W='01B 西北校门'
P='08 道路与景观'
S='09 地台与外街'
def at(base,theta,x,y,z):
    return (base[0]+x*cos(theta)-y*sin(theta),base[1]+x*sin(theta)+y*cos(theta),z)
def pts(a,b,n):
    for i in range(n):
        t=(i+.5)/n
        yield a+(b-a)*t

