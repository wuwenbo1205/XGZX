"""校园树木。局部原点在地面，每种树形只构建一次网格。"""
from math import cos, sin, tau, hypot
from random import Random
from mathutils import Vector
from core import Batch, mat

_cache = {}
_palette = {}
_species = {
    # 名称，原型数，冠幅与树高之比，配色编号
    'broad': ('香樟', 9, .76, (0, 1, 2)),
    'spire': ('水杉', 5, .38, (3, 4)),
    'gold': ('秋叶', 4, .72, (5, 6)),
    'bush': ('庭院灌木', 6, 1.40, (0, 1, 2)),
}
_tones = [
    ('樟绿', '304f37 466b41 64854a 84a456 a4bb69'),
    ('新绿', '3c5934 5c763d 789248 98ac58 b7c975'),
    ('青绿', '2c5543 417259 598b62 7ba669 a1bd7a'),
    ('杉绿', '25463c 315d48 457556 608f64 84a873'),
    ('苍翠', '294b3a 386044 4d7750 6e9356 97ad66'),
    ('秋染', '895528 b3732e d99236 eeb54d fbd880'),
    ('银杏', '886925 b58d31 d5aa39 ecc754 f9df86'),
]
_up = Vector((0, 0, 1))


def _rad(a):
    return Vector((cos(a), sin(a), 0))


class _Crown:
    def __init__(self, kind, k):
        name, _, self.width, choices = _species[kind]
        self.name = f'{name} · {k+1:02d}'
        self.rng = Random(4321 + 101 * k + 1037 * list(_species).index(kind))
        self.rand = self.rng.uniform
        self.leaf_rng = Random(71917 + k + 101 * list(_species).index(kind))
        self.buds = []
        self.parts = {}
        tone = choices[k % len(choices)]
        if tone not in _palette:
            label, colors = _tones[tone]
            _palette[tone] = [mat(f'叶 · {label} {i+1}', col, rough=.88)
                              for i, col in enumerate(colors.split())]
        self.inks = _palette[tone]
        if 'bark' not in _palette:
            _palette['bark'] = mat('枝干 · 栗褐', '685143', rough=.93)
        self.wood = _palette['bark']

    def add(self, material, verts, faces):
        vs, fs = self.parts.setdefault(material, ([], []))
        offset = len(vs)
        vs.extend(verts)
        fs.extend(tuple(offset + i for i in face) for face in faces)

    def stem(self, path, radii, n):
        """沿弯曲的枝干放样，分叉处逐级减细。"""
        axis = (path[-1] - path[0]).normalized()
        x = axis.orthogonal().normalized()
        y = axis.cross(x)
        ring = [x*cos(i*tau/n) + y*sin(i*tau/n) for i in range(n)]
        vs = [p + d*r for p, r in zip(path, radii) for d in ring]
        fs = [tuple(reversed(range(n))), tuple(range(len(vs)-n, len(vs)))]
        for k in range(len(path)-1):
            for i in range(n):
                a, b = k*n+i, k*n+(i+1)%n
                fs.append((a, b, b+n, a+n))
        self.add(self.wood, vs, fs)

    def lobe(self, p, a, rx, ry, rz, shade, n=6, rings=3, sprays=3, lean=0):
        """不规则叶簇及外缘折叶。各纬圈相位和枝尖方向略有变化。"""
        f = self.rand
        u, v = _rad(a), _rad(a+tau/4)
        vs = [p - _up*rz]
        fs = []
        for j in range(rings):
            t = (j+1)*tau/(2*(rings+1))
            phase = f(-.4, .4)
            for i in range(n):
                ang = tau*(i + phase + f(-.19, .19))/n
                r = sin(t)*f(.77, 1.24)
                dz = -cos(t) + f(-.15, .15)
                vs.append(p + u*(rx*r*cos(ang) + lean*dz) + v*(ry*r*sin(ang)) + _up*(rz*dz))
        top = len(vs)
        vs.append(p + _up*rz + u*lean)
        for i in range(n):
            a1, b1 = 1+i, 1+(i+1)%n
            fs.append((0, b1, a1))
            for j in range(rings-1):
                fs.append((a1, b1, b1+n, a1+n))
                a1 += n
                b1 += n
            fs.append((a1, b1, top))
        self.add(self.inks[shade], vs, fs)
        # 独立采样朝外的芽点，不改变主枝和原有叶簇的随机序列。
        for tip in vs[1:]:
            d = (tip - p).normalized()
            radial = Vector((p.x, p.y, 0)).normalized()
            if radial.dot(d) > .04:
                score = self.leaf_rng.random() + .46 * radial.dot(d)
                self.buds.append((score, tip, d, shade, max(rx, ry, rz)))
        for idx in self.rng.sample(range(1, top), sprays):
            d = (vs[idx] - p).normalized()
            side = _up.cross(d).normalized()
            outward = d.cross(side)
            start = vs[idx] - .04*rx*d
            size = f(.18, .34)*max(rx, ry)
            tips, tris = [], []
            for j in range(3):
                fwd = (d + side*(j-1)*.83 + outward*f(-.55, .55)).normalized()
                along = size*f(.76, 1.2)*fwd
                cross = size*.25*outward.cross(fwd)
                mid = start + .45*along
                i = len(tips)
                tips.extend((start, mid-cross, start+along-outward*.16*size, mid+cross))
                tris.extend(((i, i+1, i+2), (i, i+2, i+3)))
            self.add(self.inks[shade+1], tips, tris)

    def broad(self, bush):
        f = self.rand
        tilt = _rad(f(0, tau))*f(.01, .065)
        def center(z):
            return _up*z + tilt*z
        trunk = [.0, .035, .27, .51, .76]
        self.stem([center(z) for z in trunk], [.032, .019, .014, .009, .003], 10)
        layers = ([(5, .38, .48), (3, .62, .29), (1, .74, .03)] if bush else
                  [(6, .49, .245), (5, .645, .20), (3, .78, .13), (1, .85, .025)])
        spin = f(0, tau)
        for level, (count, z, radial) in enumerate(layers):
            spin += 2.40
            for i in range(count):
                a = spin + tau*(i+f(-.15, .15))/count
                axis, side = _rad(a), _rad(a+tau/4)
                p = center(z+f(-.045, .045)) + axis*radial*f(.87, 1.12)
                base = center(z-f(.17, .25))
                knee = base.lerp(p, .48) + side*f(-.04, .04) - _up*.025
                self.stem([base, knee, p], [.009, .006, .002], 6)
                size = f(.24, .30) if bush else f(.125, .163)
                self.lobe(p, a, size, size*1.06, size*.94, min(2, level), 8, 4, 4)
                for j in (-1, 0, 1):
                    off = _rad(a+j*1.31+f(-.35, .35))*f(.62, .94)
                    q = p + size*(off + _up*f(-.24, .66))
                    self.stem([knee.lerp(p, .4), q], [.004, .001], 4)
                    tone = max(1, min(3, round(3.15*q.z+f(-.65, .65))))
                    r = size*f(.47, .76)
                    self.lobe(q, a+j, r, r*f(.81, 1.2), r*f(.85, 1.2), tone, lean=.19*r)

    def spire(self):
        f = self.rand
        self.stem([_up*z for z in (0, .04, .52, .985)], [.025, .016, .010, .002], 8)
        phase = f(0, tau)
        for j in range(10):
            h = .22 + j*.077
            width = .173*(1-j/10)**.76
            phase += 2.4
            count = 6 - j//4
            for i in range(count):
                a = phase + tau*(i+f(-.14, .14))/count
                u = _rad(a)
                p = _up*(h+f(-.021, .021))
                r = width*f(.8, 1.17)
                q = p + u*r*.73 + _up*f(-.01, .042)
                self.stem([p, q], [.004, .001], 4)
                tone = min(3, round(1+j*.21+f(-.72, .72)))
                self.lobe(p.lerp(q, .51), a, .56*r, .39*r, .05, max(0, tone-1),
                          n=6, rings=2, sprays=1, lean=-.14*r)
                self.lobe(q, a, .44*r, .33*r, .046, tone,
                          n=6, rings=3, sprays=2, lean=.15*r)
        self.lobe(_up*.957, 0, .026, .026, .065, 3)

    def fringe(self, radius, height):
        """在外缘铺扇形折叶，每株至多 180 簇，每簇 10 个三角面。"""
        f = self.leaf_rng.uniform
        # 与 export.simplify 对齐，保证每个新三角面到远景都会合并。
        xy = 5.6 * .5 * self.width / radius
        def cell(q):
            return (round(q.x * xy), round(q.y * xy), round(q.z * 5.6 / height))
        for _, tip, d, tone, scale in sorted(self.buds, key=lambda t: -t[0])[:180]:
            tangent = d.orthogonal().normalized()
            twist = f(0, tau)
            side = tangent * cos(twist) + d.cross(tangent) * sin(twist)
            normal = d.cross(side)
            size = min(scale * .54, height * .056)
            root = tip - d * (.065 * size)
            for j in range(-2, 3):
                a = j * .57 + f(-.18, .18)
                aim = (d*cos(a) + side*sin(a) + normal*f(-.45, .45)).normalized()
                length = size * f(.68, 1.18)
                end = root + aim * length - _up * (.17 * length)
                mid = root.lerp(end, .47) + normal * (.13 * length)
                wing = normal.cross(aim) * (length * f(.20, .35))
                blade = (root, mid-wing, end, mid+wing)
                if any(q.z > height or hypot(q.x, q.y) > radius for q in blade):
                    continue
                left, right = cell(root), cell(end)
                if left != right and any(cell(q) not in (left, right) for q in blade[1::2]):
                    continue
                ink = min(4, tone + self.leaf_rng.choice((0, 1, 1, 2)))
                self.add(self.inks[ink], blade, [(0, 1, 2), (0, 2, 3)])

    def finish(self):
        b = Batch(self.name, '07 林木')
        height = max(v.z for vs, _ in self.parts.values() for v in vs)
        radius = max(hypot(v.x, v.y) for vs, _ in self.parts.values() for v in vs)
        self.fringe(radius, height)
        s = .5*self.width/radius
        for material, (verts, faces) in self.parts.items():
            b.mesh([(v.x*s, v.y*s, v.z/height) for v in verts], faces, material)
        return b.finish()


def tree(x, y, h, kind='broad', z=0, seed=None):
    """以米为单位，重复使用同形树的网格，返回可单独移栽的对象。"""
    rng = Random(seed if seed is not None else f'{kind}|{x:.3f}|{y:.3f}')
    k = rng.randrange(_species[kind][1])
    key = (kind, k)
    if key not in _cache:
        crown = _Crown(kind, k)
        if kind == 'spire':
            crown.spire()
        else:
            crown.broad(kind == 'bush')
        ob = _cache[key] = crown.finish()
    else:
        proto = _cache[key]
        ob = proto.copy()
        proto.users_collection[0].objects.link(ob)
    ob.rotation_euler = (0, 0, rng.random()*tau)
    w = h*rng.uniform(.94, 1.08)
    ob.scale = (w, w*rng.uniform(.93, 1.04), h)
    ob.location = (x, y, z)
    return ob
