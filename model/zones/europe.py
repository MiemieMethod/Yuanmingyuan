"""长春园西洋楼。坐标锚点用总图原像素，建筑内局部坐标以格为单位。
水池用有实体池底、侧壁的静水，水柱只用玻璃。各图证详 notes/europe.md。
"""
from math import sin, cos, pi, sqrt, hypot, atan2
from voxel import P

Q = 'smooth_quartz'
C = 'chiseled_quartz_block'
J = 'quartz_pillar'
S = 'smooth_sandstone'
K = 'cut_sandstone'
G = 'polished_diorite'
T = 'calcite'
Y = 'yellow_terracotta'
O = 'ochre_froglight'
M = 'mud_bricks'
D = 'dark_oak_planks'
R = 'red_nether_bricks'
V = 'purpur_block'
H = 'prismarine_bricks'
B = 'warped_planks'
F = 'birch_fence'
L = 'spruce_leaves[persistent=true]'
A = 'air'
W = 'water[level=0]'
JET = 'light_blue_stained_glass'
GL = 'cyan_stained_glass'
BR = 'waxed_exposed_copper'
AU = 'gold_block'
QT = 'smooth_quartz_slab'
CAP = 'cut_sandstone_slab'
PINK = 'polished_granite'
PAIR = (-1, 1)


class Site:
    """右手朝东，正面朝南。转向子坐标系时所有构件随动。"""
    def __init__(self, b, x, z, turn=0):
        self.b, self.x, self.z = b, x, z
        self.i = turn % 4
        self.a, self.c = ((1,0),(0,1),(-1,0),(0,-1))[self.i]

    def pos(self, u, v):
        return self.x+self.a*u-self.c*v, self.z+self.c*u+self.a*v

    def at(self, u, v, turn=0):
        return Site(self.b, *self.pos(u,v), self.i+turn)

    def set(self, x, y, z, state):
        a,c = self.pos(x,z)
        self.b.set(a,y,c,state)

    def get(self, x, y, z):
        a,c = self.pos(x,z)
        return self.b.get(a,y,c)

    def box(self, x, y, z, xx, yy, zz, state):
        a,c = self.pos(x,z)
        d,e = self.pos(xx,zz)
        self.b.fill(a,y,c,d,yy,e,state)

    def col(self,x,y,z,h,state):
        self.box(x,y,z,x,h,z,state)

    def line(self,x,y,z,xx,yy,zz,state):
        a,c = self.pos(x,z)
        d,e = self.pos(xx,zz)
        self.b.line(a,y,c,d,yy,e,state)

    def mark(self, name, x=0, z=0, y=69):
        a,c = self.pos(x,z)
        self.b.mark(name,a,y,c)

    def path(self,x,z,u,v,r=2,y=68,stone=G):
        if x==u or z==v:
            self.box(min(x,u)-r,y,min(z,v)-r,max(x,u)+r,y,max(z,v)+r,stone)
        else:
            for a,c in segment(x,z,u,v):
                self.box(a-r,y,c-r,a+r,y,c+r,stone)

    def disk(self,x,y,z,r,mat,rz=None,cut=0):
        rz = rz or r
        for j in range(-rz,rz+1):
            d = min(round(r*sqrt(1-(j/(rz+.28))**2)), r+rz-abs(j)-cut)
            self.box(x-d,y,z+j,x+d,y,z+j,mat)


def segment(x,z,u,v):
    n=max(abs(u-x),abs(v-z),1)
    for i in range(n+1):
        yield x+round((u-x)*i/n),z+round((v-z)*i/n)


def border(points):
    p=set(points)
    return {(x+u,z+v) for x,z in p for u,v in ((1,0),(-1,0),(0,1),(0,-1))}-p


def oval(x,z,r,d=None):
    d=d or r
    return {(x+i,z+j) for i in range(-r,r+1) for j in range(-d,d+1)
            if (i/(r+.28))**2+(j/(d+.28))**2<=1}


def pool(s,pts,y=68,rim=Q,high=False):
    for x,z in sorted(pts):
        s.set(x,y-1,z,'sea_lantern' if (x%9,z%9)==(0,0) else H)
        s.set(x,y,z,W)
    for x,z in sorted(border(pts)):
        s.col(x,y-1,z,y,rim)
        if high:
            s.set(x,y+1,z,QT)


def spray(s,x,z,h,u,v,k,arc=3):
    # 依抛物线两端的最大斜率取样，陡落段相邻采样高度差不超过一格。
    n=max(abs(u-x),abs(v-z),abs(k-h)+4*arc,2)
    for i in range(n+1):
        t=i/n
        y=round(h+(k-h)*t+4*t*(1-t)*arc)
        if not 48<=y<128:
            raise ValueError(f'水束超出分区高度范围 {s.pos(x,z)} {h} → {s.pos(u,v)} {k}')
        s.set(round(x+(u-x)*t),y,round(z+(v-z)*t),
              'white_stained_glass' if i==n-1 else JET)


def fountain(s,x,z,r=6,h=8):
    pool(s,oval(x,z,r),high=True)
    s.disk(x,68,z,2,G)
    s.col(x,69,z,71,J)
    s.disk(x,71,z,min(2,r-1),Q)
    s.set(x,72,z,'sea_lantern')
    for i in range(8):
        spray(s,x,z,73,x+round((r-1)*cos(i*pi/4)),z+round((r-1)*sin(i*pi/4)),69,h//3)
    s.col(x,73,z,69+h,JET)


def urn(s,x,y,z,stone=Q):
    for i,mat in enumerate((C,stone,'sandstone_wall',CAP)):
        s.set(x,y+i,z,mat)


def rail(s,x,z,u,v,y,mat=F,gap=6):
    for i,(a,c) in enumerate(segment(x,z,u,v)):
        if i%gap==0 or (a,c)==(u,v):
            s.col(a,y,c,y+1,C)
            s.set(a,y+2,c,QT)
        else:
            s.set(a,y,c,mat)
            s.set(a,y+1,c,CAP)


def cypress(s,x,z,h=10,y=69):
    # 未写地面交总装铺地。分区自身的浅池、明沟不得当成根基。
    if s.get(x,y-1,z) in (W,A) or any(s.get(x,y+i,z) not in (None,A) for i in range(3)):
        return
    for i in range(2,h+1):
        r=min(3,round((h-i)*.42)+1-(i%4==1)) if i<h else 0
        if r: s.disk(x,y+i,z,r,L)
        else: s.set(x,y+i,z,L)
    s.col(x,y,z,y+h-2,'spruce_log')


def parterre(s,x,z,r=7,d=4):
    pts=oval(x,z,r,d)
    for a,c in sorted(border(pts)):
        s.set(a,68,c,K)
        s.set(a,69,c,'oak_leaves[persistent=true]')
    for a,c in sorted(pts):
        s.set(a,68,c,'grass_block')
        if (a+c)%3==0:
            s.set(a,69,c,('poppy','cornflower','allium','white_tulip')[(a+2*c)%4])


def pillar(s,x,y,z,h,mat=J):
    s.col(x,y,z,y+h,mat)
    for k,m in ((0,G),(1,C),(h-2,C),(h-1,K),(h,Q)):
        s.set(x,y+k,z,m)


def arch(s,x,y,z,r,h,fill=A,trim=Q,thick=1):
    """开圆券、拱顶券石、锁石与两侧线脚。"""
    for dx in range(-r-1,r+2):
        dy=h-r+round(sqrt(max(0,r*r-dx*dx)))
        if abs(dx)<=r:
            s.box(x+dx,y,z-thick+1,x+dx,y+dy-1,z,fill)
        s.box(x+dx,y+dy,z,x+dx,y+dy+1,z,C if dx==0 else trim)
    for k in PAIR:
        s.col(x+k*(r+1),y,z,y+h-r,trim)
        s.set(x+k*(r+1),y+h-r,z,C)


def crest(s,x,y,z,r):
    for i in range(-r,r+1):
        h=round((1+cos(i*pi/r))*r/3)
        s.col(x+i,y,z,y+h,K)
        s.set(x+i,y+h+1,z,C if i%3==0 else Q)
    s.set(x,y+round(2*r/3),z,AU)
    if r>=6:
        for j in range(-r+2,r-1):
            # 翻卷莨苕、内嵌金边和中央扇贝
            a=round((1+cos(pi*j/r))*r/3)
            s.set(x+j,y+max(0,a-1),z,PINK)
            if abs(j)<=r//2:
                s.set(x+j,y+max(0,a-2),z,C if j%2 else Y)
        for k in PAIR:
            s.set(x+k*2,y+1,z,C)
            s.set(x+k*3,y,z,C)
        s.set(x,y+1,z,AU)
    urn(s,x,y+round(2*r/3)+2,z)


def facade(s,w,y,h,bays,doors=(),stone=S,trim=Q,span=None):
    """墙背 z=0，朝 +z。侧墙通过旋转局部坐标处理。"""
    s.box(-w,y,0,w,y+h-1,0,stone)
    for j,mat in ((0,K),(1,G),(h-2,K),(h-1,trim)):
        s.box(-w-1,y+j,1,w+1,y+j,1,mat)
    for i in range(bays+1):
        x=round(2*w*i/bays)-w
        pillar(s,x,y,1,h-1)
        if i==bays: break
        c=round(2*w*(i+.5)/bays)-w
        r=span or max(1,min(3,(w*2//bays-3)//2))
        door=i in doors
        base=y if door else y+2
        arch(s,c,base,1,r,y+h-3-base,A if door else GL,trim,2)
        if door:
            for k in PAIR:
                s.col(c+k*r,y,1,y+h-5,D)
                s.set(c+k*r,y+2,2,AU)
            s.set(c,y+h-4,1,O)
        else:
            s.box(c-r-1,y+1,1,c+r+1,y+1,1,trim)
            s.box(c-r,y+h-5,1,c+r,y+h-5,1,B)
            if r>1:
                s.col(c,y+2,1,y+h-4,B)
            s.set(c,y+h-2,1,C)
    for i in range(-w,w+1,3):
        s.set(i,y+h-2,2,C)


def floor(s,w,d,y,shape='wood'):
    s.box(-w,y,-d,w,y,d,D if shape=='wood' else G)
    if shape!='wood':
        for x in range(-w+1,w,2):
            for z in range(-d+1,d,2):
                s.set(x,y,z,Q if (x+z)%4 else K)
    else:
        for a in (2,3):
            for k in PAIR:
                s.box(-w+a,y,k*(d-a),w-a,y,k*(d-a),'birch_planks')
                s.box(k*(w-a),y,-d+a,k*(w-a),y,d-a,'birch_planks')


def storey(s,w,d,y,h,n,m,doors=((0,),(),(),()),stone=S,trim=Q):
    floor(s,w,d,y-1)
    for j in range(4):
        r=s.at(0,0,j)
        a,b,num=(w,d,n) if j%2==0 else (d,w,m)
        facade(r.at(0,b),a,y,h,num,doors[j],stone,trim)
    s.box(-w,y+h-1,-d,w,y+h-1,d,Q)
    for x in range(-w+3,w-1,6):
        s.box(x,y+h-2,-d+1,x,y+h-2,d-1,D)


def roof(s,w,d,y,rise=6,mat=R):
    """紫褐琉璃瓦，檐口、戗脊出翘，脊头镀金。"""
    n=min(w,d)
    for i in range(n+1):
        a=w-i
        c=d-i
        f=y+round(rise*(i/n)**1.55)
        prev=y+round(rise*(max(i-1,0)/n)**1.55)
        for k in PAIR:
            s.box(-a,prev,k*c,a,f,k*c,mat)
            s.box(k*a,prev,-c,k*a,f,c,mat)
            for j in PAIR:
                s.col(k*a,f,j*c,f+1+(i<2),Y if i else AU)
        if i==0:
            s.box(-a,y-1,-c,a,y-1,c,K)
    s.box(-a,f+1,-c,a,f+1,c,Y)
    for k in PAIR:
        s.set(k*a,f+2,k*c,AU)
        s.set(k*a,f+3,k*c,'lightning_rod[facing=up]')


def light(s,x,z,ceiling,drop=3):
    y=ceiling-drop
    s.col(x,y,z,ceiling-1,'chain')
    for i,j in ((0,0),(1,0),(-1,0),(0,1),(0,-1)):
        s.set(x+i,y,z+j,BR)
        s.set(x+i,y-1,z+j,O if i==j else 'lantern[hanging=true]')


def suite(s,x,y,z):
    """座床、嵌板、两侧几案。"""
    s.box(x-3,y,z-1,x+3,y,z+1,D)
    s.box(x-2,y+1,z,x+2,y+1,z+1,'red_wool')
    s.box(x-3,y+1,z-1,x+3,y+4,z-1,R)
    for k in PAIR:
        s.col(x+k*3,y+1,z-1,y+5,Y)
        s.box(x+k*3,y+1,z,x+k*3,y+1,z+1,M)
        s.set(x+k*4,y,z+1,'barrel')
        s.set(x+k*4,y+1,z+1,'potted_blue_orchid')
    s.set(x,y+3,z-1,AU)
    s.box(x-1,y,z+3,x+1,y,z+3,'dark_oak_slab[type=top]')
    s.set(x,y+1,z+3,'flower_pot')


def saloon(s,y,h,w,d):
    light(s,0,0,y+h-1)
    s.box(-w+4,y,-2,w-4,y,2,'red_carpet')
    s.box(-w+4,y,0,w-4,y,0,'yellow_carpet')
    for k in PAIR:
        s.box(k*(w-1),y,-d+2,k*(w-1),y+3,-d+4,'bookshelf')
        s.box(k*(w-1),y,d-2,k*(w-1),y+3,d-4,'bookshelf')
        s.box(k*(w-3),y,-1,k*(w-3),y+1,1,D)
        for i in (-1,1):
            s.set(k*(w-3),y+2,i,'potted_red_tulip')


def steps(s,x,z,y,count,r,stone=Q):
    """从 (x,z) 往北升，每格高一格，首阶方块顶 y+1。"""
    for j in range(count):
        s.box(x-r,y,z-j,x+r,y+j,z-j,stone)
        for k in PAIR:
            a=x+k*(r+1)
            s.col(a,y,z-j,y+j+1,K)
            s.set(a,y+j+2,z-j,C if j%3==0 else F)


def wall(s,x,z,u,v,h=7,mat=S):
    for i,(a,c) in enumerate(segment(x,z,u,v)):
        s.col(a,69,c,68+h,mat if i%9 else K)
        s.set(a,69,c,G)
        s.set(a,69+h,c,Y)
        s.set(a,70+h,c,CAP)
        if i%9==0:
            s.set(a,68+h,c,C)


def portal(s,r=4,h=11,mat=S,rise=0):
    y=69+rise
    w=r+4
    s.box(-w,y,-2,w,y+h+2,1,mat)
    arch(s,0,y,1,r,h,A,Q,4)
    for k in PAIR:
        pillar(s,k*(r+2),y,2,h+2)
        pillar(s,k*(r+2),y,-3,h+2)
        urn(s,k*(r+2),y+3+h,2)
    for z in (-2,1):
        crest(s,0,y+3+h,z,w)
    approach=1 if rise else 4
    s.path(0,-approach,0,approach,r-1,68+rise)


def octagon(s,r,y,h,levels=1,body=S,trim=Q,dome=False,open_sides=False):
    # 八角小楼每层四正门、斜面格窗。八棱鼓座上收顶。
    q=round(r*.42)
    for level in range(levels):
        b=y+level*h
        for z in range(-r,r+1):
            a=min(r,r+q-abs(z))
            s.box(-a,b-1,z,a,b-1,z,G)
            s.box(-a,b+h-1,z,a,b+h-1,z,Q)
            for k in PAIR:
                if abs(z)==r:
                    s.box(-a,b,z,a,b+h-2,z,body)
                elif abs(z)>q:
                    s.col(k*a,b,z,b+h-2,body)
                    s.col(k*a,b+2,z,b+h-4,GL if abs(z)%3 else B)
                else:
                    s.col(k*a,b,z,b+h-2,body)
        for i in range(4):
            u=s.at(0,0,i)
            arch(u,0,b,r,max(1,q-1),h-3,A if i!=2 or open_sides or levels>1 else GL,trim)
            for k in PAIR:
                pillar(u,k*q,b,r+1,h-1,trim)
        light(s,0,0,b+h-1)
    top=y+h*levels
    if dome:
        for j in range(r+1):
            a=round(sqrt(r*r-j*j))
            s.disk(0,top+j,0,a,V if j%3 else PINK)
            for i in range(8):
                s.set(round(a*cos(i*pi/4)),top+j+1,round(a*sin(i*pi/4)),BR)
        urn(s,0,top+r+1,0,AU)
    else:
        for a in range(r+1,-1,-1):
            j=top+round((r+1-a)*.55)
            for z in range(-a,a+1):
                w=min(a,a+round(a*.42)-abs(z))
                s.box(-w,j,z,w,j,z,R)
            for k in PAIR:
                for u in PAIR:
                    s.set(k*a,j+1,u*round(a*.42),Y)
                    s.set(k*round(a*.42),j+1,u*a,Y)
        urn(s,0,j+1,0,AU)


# 337-146 号《黄花阵地基图样》。在图版内转录折点，保留四角树池和
# 东西两侧迥异的断头路。线坐标经四边归一后投到 117 × 177 格场地。
_MAZE = """
147 1270 107 1270 107 1240 107 836 215 836 220 804 228 785 246 768 246 665 332 580 645 580 671 597 647 614 710 668 710 795 699 809 678 813 660 809 643 788 643 751 613 742 590 719 574 684
108 796 108 100 455 100 472 87 488 84
510 84 524 87 549 100 883 100 883 808
884 844 884 1239 884 1270 510 1270 510 1247 530 1233 542 1206 810 1206
147 1270 473 1270 473 1247 454 1234 437 1204 175 1204
146 132 845 132 845 204 674 204
146 136 146 373 420 373 437 349 466 332 498 326 530 332 557 349 576 373 851 373
176 171 358 171 364 180 364 231 355 238 146 238
146 204 328 204
176 274 358 274 364 281 364 333 357 339 182 339
146 307 326 307
812 172 645 172 638 178 638 230 644 238 884 238
850 274 645 274 638 281 638 332 645 340 850 340
884 306 671 306
399 373 399 408 142 408
143 441 425 441 446 420 477 405 518 405 551 419 577 442 656 442
520 405 850 405
705 442 883 442
262 477 412 477 431 497
580 477 727 477
278 513 391 513
599 513 706 513
465 547 242 547 242 506 209 475 174 475 143 506 143 547 169 582 212 582 280 627
527 550 742 550 742 509 779 476 820 476 847 507 847 549 819 585 779 585 746 624 746 772 765 790 776 816 771 848 746 873 746 982 661 1069 326 1069 297 1037 243 1085 243 1136 212 1165
847 549 847 806
108 557 178 654 178 748
109 796 184 796 192 769 212 749 212 622
144 671 144 796
245 768 235 779
218 836 226 857 250 875 250 980
465 614 345 614 280 682 280 777 292 794 314 804 334 799 351 782 355 751 380 745 408 722 425 683
465 648 362 648 314 695 314 771
529 614 644 614
529 648 622 648 678 691 678 782
453 686 450 705 429 744 389 775 389 873 425 894 447 932 457 966 417 966 403 925 375 900 355 893 355 868 343 851 321 843 299 848 284 864 284 951 340 1035 465 1035
541 686 548 719 572 753 610 773 610 862 575 884 552 913 542 966 580 966 591 926 610 902 642 891 645 866 661 845 678 839 700 849 712 871 712 963 647 1034 530 1034
678 813 678 839
317 874 317 944 359 1000 465 1000
679 874 679 948 632 1000 530 1000
300 976 245 1028 151 1028 108 1067
143 993 143 897 164 872 194 872 214 893 214 1028
176 906 176 1028
779 1025 779 893 800 868 816 838 813 792 782 755 782 624
814 624 814 740
814 1030 814 884
848 843 841 1229 834 1237 563 1237
208 1061 168 1061 141 1090 141 1227 149 1234 415 1234
142 1137 169 1166 327 1166
142 1166 169 1166
278 1104 699 1104
278 1137 420 1137
559 1137 706 1137
380 1170 441 1170 453 1155 471 1145 490 1141 510 1145 528 1156 539 1171 610 1171
659 1171 816 1171 841 1143
705 1069 740 1104 740 1143 769 1171
745 1037 775 1066 814 1066 843 1097
"""


def maze_shade(t):
    """第五幅四隅。单主干，外圈细支杆托起下垂树冠。树种与编架方式不详。"""
    oak='oak_leaves[persistent=true]'
    # 只在树下收边，不在门颈另围一圈花墙。
    for u in range(-6,7):
        for v in range(-6,7):
            a,c=sorted((abs(u),abs(v)))
            if c+a>9 or t.get(u,69,v) is not None:continue
            if c==6 or c+a==9:
                t.set(u,68,v,K if a%2 else G)
            elif c==5 or c+a==8:
                t.set(u,68,v,'gravel' if a%3 else S)
            elif c<=1:
                t.set(u,68,v,'rooted_dirt' if c==0 else 'coarse_dirt')
            elif c+a<=3:
                t.set(u,68,v,'mud_bricks' if c+a==3 else 'coarse_dirt')
    t.col(0,69,0,76,'oak_log')
    for turn in range(4):
        a=t.at(0,0,turn)
        a.box(0,74,1,0,74,3,'stripped_oak_log')
        a.box(1,75,1,3,75,1,'stripped_oak_log')
        a.box(3,75,2,3,75,3,'stripped_oak_log')
        for x,z in ((0,5),(3,3)):
            a.col(x,69,z,74,'oak_fence')
            a.set(x,68,z,G)
        a.box(-2,74,4,2,74,4,'oak_fence')
        for j in PAIR:
            a.set(j*3,74,4,'oak_fence')
        # 故宫第五幅南两隅，粗干两旁细杆从冠下直落墙后。借原挑头补八杆，
        # 与斜撑错一格，留出杆间通路。四角同法，杆数、根脚及北两隅细部推拟。
        for k in PAIR:
            a.set(2*k,73,4,'oak_fence')
            a.col(2*k,69,5,74,'oak_fence')
    for x in range(-7,8):
        for z in range(-7,8):
            a,c=sorted((abs(x),abs(z)))
            if c+a>10 or x*x+z*z>54:continue
            if x*x+z*z>38 and t.get(x,71,z) not in (A,None):continue
            y=77-(c>=4)-(c>=6 or c+a>=9)
            lo=75 if c<=3 else 74 if c<6 else 73+int((x+2*z)%4==0)
            for i in range(lo,y+1):
                if t.get(x,i,z) is None:
                    tip=(i==y and (2*x-z)%5==0) or (i==lo and c>=6 and (z+x)%3==0)
                    t.set(x,i,z,'azalea_leaves[persistent=true]' if tip else oak)


def crescent_inlay(s):
    """图79、221。沿月台后弧原脚做通顶嵌边，两翼短线用同高条石分缝。"""
    for x in range(-8,9):
        a=abs(x)
        z=65 if a<=3 else 64 if a<=6 else 63
        # 保持后缘平面与五个压顶位置。分层顺弧转折，转角仍在原格。
        if a in (0,4,8):
            m=C
        elif a==2:
            m='smooth_quartz_slab[type=top]'
        else:
            face='east' if (x>0)==(a in (3,7)) else 'west'
            m='smooth_quartz_stairs[facing='+face+',half=top]'
        s.set(x,70,z,m)
    # 池面一侧两肩的短线。保留旧脚高，不替西侧墙脚或东侧通道加槛。
    for k in PAIR:
        for a in (4,6):
            s.set(k*a,69,61,'polished_diorite_slab')
        s.set(k*2,69,61,G)


def maze_crescent(s):
    """图79黄签水池与月台。弧墙内的池有双瓣，南岸的台心向池口凸出。"""
    t=s.at(0,50)
    # 岸线内凹，留住两肩。另砌一圈矮沿，不越北侧弧墙。
    water={(x,z) for z,w,m in ((-3,1,0),(-2,3,0),(-1,5,0),(0,6,0),(1,6,0),(2,5,1),(3,4,2))
           for x in range(-w,w+1) if abs(x)>=m}
    # 承托内凹的池鼻及两侧护石。
    t.box(-1,67,2,1,67,4,Q)
    for x,z in sorted(water):
        t.set(x,67,z,H)
        t.set(x,68,z,W)
    for x,z in sorted(border(water)):
        t.col(x,67,z,68,Q if z<2 or abs(x)<2 else G)
        if t.get(x,69,z) is None:
            t.set(x,69,z,QT)
    for z in range(48,66):
        for x in range(-12,13):
            if s.get(x,69,z) is not None or s.get(x,68,z)!='packed_mud':continue
            if (z-55)**2+x*x>133:continue
            s.set(x,68,z,S if abs(x)<=2 else G if (x+z)%4 else K)
    # 月台中央及南侧凸缘，前口有一个较浅的内曲。两端分别设斜向踏石。
    for x in range(-10,11):
        a=abs(x)
        lo=(60,60,60,61,61,61,61,60,60,59,58)[a]
        hi=(65,65,65,65,64,64,64,63,63,62,61)[a]
        for z in range(lo,hi+1):
            s.set(x,68,z,G)
            # 图79西肩回墙与踏石相交。已有墙脚承托上层砖身，不能用半高踏石截断。
            if s.get(x,69,z) in ('stone_bricks',G) and s.get(x,70,z) not in (A,None):
                continue
            if (a<=8 and z==lo) or a==10:
                # 图221两端有横短线，按斜踏石边与侧带分色，未据此增高。
                s.set(x,69,z,'polished_diorite_slab' if a==10 and z in (58,61) else QT)
            else:
                s.set(x,69,z,Q if z==hi else C if a in (0,7) and z==lo+1 else K)
            if z==hi and a<=8:
                s.set(x,70,z,'sandstone_wall' if a%4==0 else 'birch_fence')
                if a in (0,4,8):s.set(x,71,z,QT)
    # 修缮图的台两端接矮墙，向池侧收足，不在台后通道中补台阶。
    for k in PAIR:
        for x,z in ((11,58),(11,59),(11,60),(11,61),(10,62),(9,63)):
            if s.get(x*k,69,z) is None:s.set(k*x,69,z,'polished_diorite_slab' if x<11 or z in (58,61) else QT)


def maze_tower_finish(s):
    """图79与第五幅。两股踏跺分别向东、西折上楼侧。楼身与水兽喷口位置不移。"""
    t=s.at(0,15)
    # 门内外高一格，前月台中央先收短阶，北门内侧窄道也能落脚。
    for x in range(-4,5):
        t.set(x,69,12,Q if abs(x)==4 else K if x else C)
        t.set(x,69,13,'smooth_quartz_stairs[facing=north]')
        # 北面隔道直墙不断。短阶离墙仅一格，沿墙向东西下，不凿穿墙身。
        if abs(x)<=1:t.set(x,69,-9,G)
        if abs(x)==2:
            t.set(x,69,-9,'smooth_quartz_stairs[facing='+('west' if x>0 else 'east')+']')
    for k in PAIR:
        face='east' if k>0 else 'west'
        for u in range(5,13):
            h=65+u
            for z in range(9,12):
                t.set(k*u,h,z,'smooth_quartz_stairs[facing='+face+']')
            for z in (8,12):
                t.set(k*u,h,z,Q)
                t.set(k*u,h+1,z,C if u in (5,12) else 'sandstone_wall' if u%2 else 'birch_fence')
                t.set(k*u,h+2,z,QT)
        # 第五幅两侧各一短栏。正看两头有望柱和小钮，中间三处束腰，上有压条
        # 转入斜栏。以盆形小块代顶钮，薄片收边，保留东月台观阵视线。
        for u in range(12,17):
            post=u in (12,16)
            t.set(k*u,78,12,C if post else 'birch_fence')
            t.set(k*u,79,12,'sandstone_wall' if post else 'white_carpet')
            t.set(k*u,80,12,'flower_pot' if post else A)
        for z in (-4,3):
            t.set(k*16,79,z,Q)
            t.set(k*16,80,z,'sandstone_wall')
            t.set(k*16,81,z,'cut_sandstone_slab')
        for z in range(4,12):
            t.set(k*16,78,z,'birch_fence')
            t.set(k*16,79,z,'white_carpet')
        # 短栏下的石框，外方、内心上部削两角。阵墙挡住下脚，
        # 只刻出可见的上段，阴线在原台身内退，楼梯与台前地面不动。
        for u in range(12,17):
            t.set(u*k,76,12,Q if u in (12,16) else 'smooth_quartz_slab[type=top]')
            if u in (12,16):
                for y in range(72,76):t.set(u*k,y,12,Q)
            else:
                for y in range(72,75):t.set(u*k,y,12,K)
                t.set(u*k,75,12,K if u==14 else
                      'smooth_sandstone_stairs[facing='+('east' if k*(14-u)>0 else 'west')+']')
        for z in range(-2,9):
            for x in (14,15):
                t.set(k*x,77,z,G if z%4==2 else Q)
        # 长圆花框内的花瓶，立在窗台前，留两边透亮。
        for i in range(-3,4):
            a=k*7+i
            if abs(i)==3:
                t.col(a,80,8,83,Q)
                t.set(a,79,8,'smooth_quartz_slab[type=top]')
                t.set(a,84,8,QT)
            if abs(i)==2:
                t.set(a,79,8,C)
                t.set(a,84,8,C)
            if abs(i)<=1:
                t.set(a,78,8,Q)
                t.set(a,85,8,C if not i else K)
        t.col(7*k,79,8,83,'sandstone_wall')
        t.set(7*k,81,8,C)
        t.set(7*k,83,8,'cut_sandstone_slab')
        for i in PAIR:
            t.set(k*7+i,80,8,A)
            t.set(k*7+i,83,8,A)
        t.set(k*11,83,9,'chiseled_sandstone')
        t.set(k*11,82,9,'sandstone_wall')
        # 第五幅，瓶框外下缘向两梢卷起，额上正花夹两小点。
        # 只补伸向外角的一端，靠亭顶遮住的一端不续刻。
        side='east' if k>0 else 'west'
        t.set(10*k,78,9,Q)
        t.set(10*k,79,9,'smooth_quartz_stairs[facing='+side+']')
        for a in (8,9):
            t.set(a*k,78,9,'smooth_quartz_slab[type=top]')
        t.set(7*k,84,9,'chiseled_sandstone')
        for a in (6,8):
            t.set(a*k,84,9,'smooth_quartz_slab')
        t.set(k*11,84,9,'smooth_quartz_stairs[half=top,facing=north]')
        t.set(k*11,83,10,'birch_button[face=wall,facing=south]')
    # 中间开间被亭顶挡住。保留旧窗的宽和高，细立棂让两侧长圆框中的瓶花更清楚。
    for x in range(-2,3):
        for y in range(79,84-abs(x)//2):
            t.set(x,y,7,'glass' if abs(x)!=1 else 'light_gray_stained_glass')
            if abs(x)==1:t.set(x,y,8,'birch_fence')
        t.set(x,78,8,K if x else C)
    for k in PAIR:
        t.set(k*6,82,8,'cut_sandstone_slab[type=top]')
        t.set(k*8,82,8,'cut_sandstone_slab[type=top]')
        t.set(k*7,84,8,Q)
        t.set(k*7,80,8,C)
        t.set(k*7,81,8,'sandstone_wall')
        t.set(k*7,82,8,'sandstone_wall')
        t.set(k*7,83,8,'chiseled_sandstone')
    # 正脊上卷端与瓦沟，按版画以隔垄表现。中段留原山花，檐外不加额。
    for u in range(-11,12,2):
        for k in PAIR:
            for i in (2,4,6,8):
                t.set(u,91-i//2,i*k,'red_nether_brick_slab')
            t.set(u,86,k*10,'red_nether_brick_slab')
            if abs(u)>=7:t.set(u,85,k*10,QT+'[type=top]')
    # 两层之间的腰线仅在中央门额上挑出，免与踏跺绊脚。
    for i in range(-3,4):
        t.set(i,77,9,Q if i%2 else C)
        t.set(i,77,10,'smooth_quartz_slab[type=top]')
    for k in PAIR:
        a=s.at(k*7,29)
        # 卧兽两耳、鬃毛、前爪与鼻。水束及眼扣仍在旧格。
        for i in PAIR:
            a.set(i,70,1,Q)
            a.set(i,71,0,'smooth_quartz_stairs[facing=south]')
            a.set(i,73,1,'cut_sandstone_slab')
            a.set(i,72,1,'chiseled_sandstone')
        a.set(0,72,1,Q)
        a.set(0,72,2,C)
        a.set(0,70,2,'smooth_sandstone_slab')
        a.set(0,72,-1,C)
        a.set(0,73,-1,'sandstone_wall')
        a.set(0,74,-1,'waxed_cut_copper_slab')


def maze_piers(s):
    """第五幅。矮墙开口处成对石柱墩，菠萝形顶饰，折铁扇向外靠边。"""
    for q,(x,z) in enumerate(((0,177),(-58,109),(0,0),(58,109))):
        t=s.at(x,z,q)
        # 西门、东门需退让内侧一格宽的折返，北口墙线本向北鼓出。
        v=2 if q==2 else 0
        a=t.at(0,v)
        for u in range(-2,3):
            # 门墩内侧的两格沿用原门洞净空，免得花墙端头多占一格回身处。
            for r in range(-2,2):
                if a.get(u,69,r) in ('stone_bricks',G):
                    a.col(u,69,r,71,A)
        for k in PAIR:
            for u in (3,4):
                a.col(k*u,69,0,73,S if u==4 else Q)
                a.set(k*u,69,0,G)
                a.set(k*u,74,0,K)
                a.set(k*u,75,0,Q)
                for w in (-1,1):
                    a.set(k*u,69,w,G)
                    a.set(k*u,70,w,Q)
                    a.set(k*u,74,w,QT+'[type=top]')
                    a.set(k*u,75,w,Q if u==4 else QT)
            a.col(4*k,71,1,73,K)
            a.set(k*4,73,1,C)
            a.set(k*4,71,1,'chiseled_sandstone')
            a.set(k*3,73,1,'quartz_pillar')
            a.set(k*5,74,0,QT+'[type=top]')
            a.set(k*5,75,0,QT)
            # 图中上下收尖的鳞片石饰与叶趺，压在曲脚之上。
            a.set(k*4,76,0,'sandstone_wall')
            a.set(k*4,77,0,'chiseled_sandstone')
            a.set(k*4,77,-1,'cut_sandstone_slab')
            a.set(k*4,76,1,Q)
            a.set(k*4,78,0,'sandstone_wall')
            # 收尖的鳞实上端留一窄棱，不再另加宽檐。
            a.set(k*4,77,1,'smooth_sandstone_slab')
            a.set(k*4,76,-1,QT+'[type=top]')
            a.set(k*3,76,0,QT)
            a.set(k*3,72,1,Q)
            a.set(k*5,71,0,C)
            a.set(k*5,72,0,QT)
            if q==1:
                # 图79西侧入口直墙接到两墩内脚。门洞仍宽五格，墩内留原两格深的墙脚。
                # 少这一步，南折墙和柱后会漏出一格，绕过西北整段回折。
                a.set(3*k,69,-2,G)
                a.set(3*k,70,-2,QT)
            # 侧门原画见两片铁花。游戏取敞门态，南口不跨接成券。
            if q!=2:
                for r in ((1,2,3) if q else (1,2)):
                    a.col(3*k,69,r,71+(r<3),'iron_bars')
                a.set(k*3,73,1,'dark_oak_fence')
                a.set(k*3,73,2,'dark_oak_fence')
            for u in range(1,4):
                for r in range(-2,2):
                    if a.get(u*k,68,r) in (None,'packed_mud',G):
                        a.set(u*k,68,r,S if u==2 else G)
        a.path(0,-2,0,1,1)
    # 第五幅。两门墩外侧各有小卷肩，面上分两块阴纹，下面另托一段短墙肩。
    for k in PAIR:
        a=s.at(0,177)
        f='west' if k>0 else 'east'
        a.set(k*5,73,0,'quartz_stairs[half=top,facing='+f+']')
        a.set(k*5,70,1,C)
        a.set(k*5,71,1,K)
        a.set(k*5,72,1,QT)
        a.set(k*5,69,1,G)
        a.set(k*4,72,1,Q)
        for h in (71,73):
            a.set(k*4,h,2,'stone_button[face=wall,facing=south]')
        a.set(k*4,76,1,'smooth_quartz_stairs[facing='+f+']')
        # 两瓣由石萼托起，中段最宽，收成单尖。南面正视图中宽度近及门柱。
        a.set(k*3,76,0,'smooth_quartz_stairs[facing='+('east' if k>0 else 'west')+']')
        a.set(k*3,77,0,'quartz_stairs[facing='+('east' if k>0 else 'west')+']')
    # 图五南口内一条长带撞上横向方砖。双侧短缝同向折回，过横带才入扇形小砖。
    for z in range(158,178):
        for x in range(-7,8):
            u=abs(x)
            if s.get(x,69,z) not in (A,None):continue
            if z<162 and (x*x+(z-166)**2>52 or u>6):continue
            if z>=168 and u>3:continue
            if z<165:
                m=G if (u+z)%3==0 else K if z%2 else S
            elif z<=167:
                m=Q if z==166 else K if (x+3)%4 else S
            elif not x:
                m=Q if z%3 else T
            elif u==1 or z==168:
                m=G
            elif u==2:
                m=K if z%2 else S
            else:
                m=G if z<173 else K
            s.set(x,68,z,m)


def maze_bridge(s):
    """图四、五。主桥由平列木板跨水，端头竖栅，外岸接卵石夹道和扇铺。"""
    for k in PAIR:
        for a in (184,191):
            s.col(4*k,61,a,67,'spruce_log')
    # 第四幅从北向南，桥板两道横缝。第五幅反看，只见靠阵的一头。
    # 三段纵铺，分格横带用端木色。图说有石桥之称，接岸用石，面材存疑。
    for z in range(178,219):
        if 182<=z<=194:
            for x in range(-5,6):
                board='stripped_oak_log[axis=z]'
                if z in (186,190):
                    board='oak_planks'
                s.set(x,68,z,D if abs(x)==5 else board)
        else:
            for x in range(-5,6):
                a=abs(x)
                m=K if z%3 else G
                if a==0:m=Q
                if a==3:m=S
                if a==4:m='gravel' if z%3 else 'andesite'
                if a==5:m=G
                if 195<=z<=206:
                    # 中间三列长板横缝对齐。石子带内外另见细边石。
                    if a<=1:m=(T if a==0 else Q) if (z-195)%3==0 else (Q if a==0 else T)
                    elif a==2:m=S if z%4 else K
                    elif a==3:m='andesite' if z%3 else 'gravel'
                    elif a==4:m='cobblestone' if z%4 else 'andesite'
                    else:m=G if z%4 else 'smooth_stone'
                s.set(x,68,z,m)
    # 第四幅南头，卵石夹道到桥板前被一条天然石带截住。第五幅回望北头，
    # 两肩也见露石。只换木面下两道露土，保留入水四桩，毛石不伸入明渠。
    for x in range(-5,6):
        if x:  # 中线原有浅色石与旧站位相邻。
            s.set(x,68,195,('andesite','tuff','stone','andesite','cobblestone')[(x+5)%5])
        for z in (183,192):
            s.set(x,67,z,('andesite','tuff','cobblestone','stone')[(x+z)%4])
            s.set(x,66,z,'tuff' if (x-z)%5<3 else 'stone')
    # 每帮十钮九格。三段各三格，窄格靠木栅立杆分开，宽格留透空。
    # 北端两卷脚与版四前景对应，端钮在横槛之上。南端由版五校回。
    for k in PAIR:
        x=k*5
        for j in range(13):
            z=182+j
            if j%4==2:
                s.set(x,69,z,'dark_oak_slab')
                s.set(x,70,z,'dark_oak_slab[type=top]')
            else:
                s.set(x,69,z,'dark_oak_fence' if j%4 else 'mud_brick_wall')
                s.set(x,70,z,'dark_oak_stairs[half=top,facing='+('east' if k>0 else 'west')+']')
                s.set(x,71,z,'flower_pot')
        for sign in PAIR:
            z=188+6*sign
            face='south' if sign<0 else 'north'
            s.set(x,70,z,'dark_oak_stairs[half=top,facing='+face+']')
            s.set(x,69,z+sign,'dark_oak_stairs[facing='+face+']')
            s.set(x,68,z+sign,G)
    # 依前景近岸的细石夹道，两侧折线沿门外弧形地坪收回。
    for v in range(0,12):
        for x in range(-12,13):
            a=abs(x)
            r=hypot(a,v*1.18)
            if r>12.5:continue
            # 第四幅。门槛前细密辐缝，三道同心扇铺之间错缝，外圈宽砖两面收边。
            # 保持原石坪外缘和标高。按各带半径合并细缝，不照画面透视硬定砖数。
            angle=atan2(a,v*1.18)/pi
            if r<4.25:
                m=('smooth_stone',G)[int(14*angle)%2]
            elif r<5.12 or 9.05<=r<9.95 or r>=11.6:
                m=K
            else:
                row=0 if r<6.38 else 1 if r<7.72 else 2 if r<9.05 else 3
                wedge=int((24+row*6)*angle+(row%2)*.5)
                m=(Q,T)[wedge%2] if row in (1,3) else (S,T)[wedge%2]
            s.set(x,68,218-v,m)
    # 阵南矮墙外双道卵石带与桥头路交接，不改两边水面和西端无栏板桥。
    for k in PAIR:
        for u in range(6,60):
            for z in range(178,181):
                if s.get(k*u,68,z) in ('packed_mud',None,G):
                    # 第五幅南墙脚内细外宽两道石子，夹一溜长方条石。
                    m=('gravel' if u%3 else 'andesite',G if u%4 else 'smooth_stone',
                       'cobblestone' if u%4 else 'andesite')[z-178]
                    s.set(k*u,68,z,m)
        # 取第五幅桥北两岸原高程上的石驳。西段留出小板桥既有石肩和低位岸路。
        for u in range(7,38 if k<0 else 55):
            if u%10 not in (3,4):
                s.set(k*u,67,182,('andesite','tuff','cobblestone','mossy_cobblestone')[u//2%4])
    # 图五两端的石子和条石都向北折，远处受墙遮挡，仅接角前可见的一小段。
    # 以到墙角的外距逐道转折，内道贴墙，中道错缝，外道与原地面等高。
    for k in PAIR:
        for n in range(59,62):
            for z in range(173,181):
                if z>=178 and n==59:
                    continue
                band=max(n-59,z-178)
                m=('gravel' if z%3 else 'andesite',G if z%4 else 'smooth_stone',
                   'cobblestone' if z%4 else 'andesite')[band]
                s.set(k*n,68,z,m)
    # 第五幅两翼墙趾各四处暗弧。仅在原实墙上压暗，洞深、用途均未明。
    for k in PAIR:
        for u in (11,24,37,51):
            if s.get(k*u,69,177) in ('stone_bricks',G):
                s.set(k*u,69,177,'polished_deepslate')
    # 第五幅近端，门台下两道石子带夹着横排条石，过桥口与两旁接通。
    # 铁扇与门墩底下沿用旧垫石。纵向桥板止于横带以南，桥口不另立门槛。
    for x in range(-5,6):
        u=abs(x)
        if u<3:
            s.set(x,68,178,'gravel' if u!=1 else 'andesite')
        if u!=3:
            s.set(x,68,179,G if u%2 else 'smooth_stone')
        s.set(x,68,180,'cobblestone' if u%3 else 'andesite')
        if u<5:
            s.set(x,68,181,G if u%2 else 'smooth_stone')
    # 第四幅近端可见下卷脚之上另有短回头。只做北端，南端背面未见。
    for k in PAIR:
        s.set(5*k,70,181,'dark_oak_stairs[half=top,facing=south]')
    # 小板桥东肩下临低一格的旧岸路，原落差整格。短坡向北归入石带，坡脚仍低。
    s.b.land(*s.pos(-45,182),*s.pos(-42,182),67)
    for x in range(-45,-41):
        s.set(x,67,182,G)
        s.set(x,68,181,'smooth_sandstone_stairs[facing=north]')


def maze_gate_trees(s):
    """第四幅桥南夹道。门外树形和疏密不一，右前有一小株。仅取大致分组。"""
    # 从桥上面向南，图右为西。主根留出两条卵石带及外门前的扇铺。
    for x,z,h,k in ((-8,200,6,1),(-15,213,8,1),(-20,208,10,-1),(-32,210,8,1),
                    (12,207,7,-1),(17,214,10,1),(26,209,9,1),(32,204,12,-1)):
        a=s.at(x,z)
        if a.get(0,68,0) in (W,A):continue
        a.set(0,68,0,'rooted_dirt')
        a.col(0,69,0,67+h,'oak_log')
        # 上下错开两侧枝梢。下部收空，让门的两翼分格从树间露出。
        for u,v,y,r in ((-k,0,h-4,1),(k,1,h-3,1),(0,0,h-1,1+(h>=9))):
            dx=u*(1+(h>=9))
            for i in range(abs(dx)+1):
                a.set(i*u,69+y,0,'oak_log')
            if v:a.set(dx,69+y,v,'oak_log')
            for m in range(-r,r+1):
                for n in range(-r,r+1):
                    for j in (-1,0,1):
                        if m*m+n*n+2*j*j>r*r+1:continue
                        if a.get(m+dx,69+y+j,n+v) is None:
                            a.set(m+dx,69+y+j,n+v,('oak' if x%3 else 'azalea')+'_leaves[persistent=true]')
    # 图幅之外少动原有界树。
    for k in PAIR:
        for u in (45,56):
            cypress(s,k*u,211,9)


def maze_garden_gate(s):
    """第四幅《花园门北面》。三圆珠、卷肩、扇花、双扇与前置蹲狮。"""
    t=s.at(0,220)
    for k in PAIR:
        # 图上门两边足以数出四堂，向墙角余段再见半堂。整段按五堂概括。
        for i in range(9,66):
            u=k*i
            v=(i-9)%12
            t.col(u,69,0,76,S)
            t.set(u,69,0,G)
            t.set(u,70,0,K)
            t.set(u,76,0,Q)
            t.set(u,77,0,CAP)
            if v in (0,11):
                t.col(u,71,-1,75,K)
                t.set(u,75,-1,C)
                t.set(u,71,-1,Q)
            elif i<65:
                edge=min(v,11-v)
                for y in range(71,76):
                    a=abs(y-73)
                    if a==2 or edge==1:t.set(u,y,0,K)
                    elif a+abs(v-5.5)<2.5:t.set(u,y,0,C if a==0 else T)
                    if edge==2 and a==1:t.set(u,y,0,'chiseled_sandstone')
        # 只在花园外门北面叠饰，原实墙不穿孔。向南看，右侧为西。
        # 图四每翼转角前四格。枝叶掩住的局部取邻格，转面不接着补。
        for bay in range(4):
            for v in range(12):
                x=k*(9+12*bay+v)
                t.set(x,76,-1,'smooth_sandstone_stairs[half=top,facing=south]')
                d=min(v,11-v)
                if d==0:continue
                # 四角收进，卷叶从双心横出，上下短瓣收窄。
                inside='east' if (v<=5)==(k>0) else 'west'
                if d==1:
                    t.set(x,72,-1,'smooth_sandstone_stairs[half=top,facing=south]')
                    t.set(x,73,-1,K)
                    t.set(x,74,-1,'smooth_sandstone_stairs[facing=south]')
                else:
                    t.set(x,71,-1,CAP+'[type=top]')
                    t.set(x,75,-1,CAP)
                    if d==2:
                        t.set(x,72,-1,QT)
                        t.set(x,74,-1,QT+'[type=top]')
                        t.set(x,73,-1,'sandstone_wall')
                    elif d==3:
                        t.set(x,73,-1,'smooth_sandstone_stairs[facing='+inside+']')
                    elif d==4:
                        t.set(x,72,-1,'smooth_quartz_stairs[facing='+inside+',half=top]')
                        t.set(x,74,-1,'smooth_quartz_stairs[facing='+inside+']')
                    else:
                        t.set(x,72,-1,'sandstone_wall')
                        t.set(x,73,-1,'chiseled_sandstone')
                        t.set(x,74,-1,'sandstone_wall')
        # 版四门扇下角的短立石各有一圈足、一段收分和小顶。原扇位及五格门道不变。
        t.set(3*k,69,-4,C)
        t.set(3*k,70,-4,'sandstone_wall')
        t.set(3*k,71,-4,QT)
        # 侧肩抬高，柱脚带方墩。以图中柱外侧线定位，正面朝北。
        for x in range(4,9):
            u=k*x
            t.box(u,69,-2,u,82,1,K if x in (4,8) else S)
            for z in (-3,2):
                if x==7:
                    t.col(u,69,z,82,J)
                    for y in (69,70,79,81,82):t.set(u,y,z,C if y in (70,79,81) else Q)
                if x==4:
                    t.col(u,69,z,77,Q)
                    t.set(u,76,z,C)
                    t.set(u,69,z,G)
                if x in (6,7,8):
                    t.set(u,80,z,Q)
                    t.set(u,82,z,Q)
                    t.set(u,83,z,QT)
                if x in (5,6):
                    t.set(u,78,z,K)
                    t.set(u,79,z,'chiseled_sandstone')
            if x==7:t.set(u,83,-2,C)
            if x in (6,7):
                t.set(u,84,-2,QT if x==6 else CAP)
        # 双扇各向内侧收起，保留四格进深和中心五格通路。门扇腰板、圆心及上方小方框。
        for z in range(-2,2):
            t.col(k*3,69,z,76,D)
            for y in (70,74,76):
                t.set(k*3,y,z,'stripped_dark_oak_log[axis=z]')
            for y in (71,72,73,75):
                if z in (-1,0):
                    t.set(k*3,y,z,'stripped_mangrove_log' if y!=72 else 'chiseled_polished_blackstone')
            if z in (-2,1):
                t.set(k*3,72,z,BR)
            elif z==-1:
                t.set(k*2,72,z,'dark_oak_button[face=wall,facing='+('west' if k>0 else 'east')+']')
        t.set(k*3,75,-3,BR)
        t.set(k*3,72,-3,C)
        # 两蹲狮朝向门中，蹲座、鬃、前胸及爪尾均从略。
        a=t.at(k*7,-5)
        a.box(-1,68,-1,1,68,1,G)
        a.box(-1,69,-1,1,69,1,QT)
        a.col(0,69,0,70,C)
        a.set(0,71,0,Q)
        a.set(0,72,0,T)
        a.set(0,73,0,'chiseled_sandstone')
        a.set(0,72,-1,K)
        a.set(0,73,-1,'smooth_sandstone_stairs[facing=south]')
        a.set(0,74,0,'smooth_quartz_slab')
        a.set(-k,72,0,C)
        a.set(0,70,-1,'smooth_sandstone_slab[type=top]')
        a.set(0,72,-2,'stone_button[face=wall,facing=north]')
        a.set(0,71,1,QT)
        a.set(0,72,1,'sandstone_wall')
        for i in PAIR:
            a.set(i,71,0,'smooth_quartz_stairs[facing='+('east' if i<0 else 'west')+']')
            a.set(i,72,0,Q if i==-k else QT)
            a.set(i,71,-1,'smooth_sandstone_stairs[facing=south]')
            a.set(i,70,-1,'smooth_sandstone_slab[type=top]')
            a.set(i,69,-1,S)
            a.set(i,70,0,QT+'[type=top]')
        a.set(-k,73,0,'smooth_sandstone_stairs[facing='+('east' if k>0 else 'west')+']')
    # 扇花处横枋上起两层拱券。放射卷叶只取走向和留隙。
    for x in range(-8,9):
        a=abs(x)
        y=77+(4,4,4,3,2,0,0,0,0)[a]
        top=(89,88,87,86,86,84,83,83,82)[a]
        if a<=4:
            t.box(x,77,-2,x,y,1,K)
            t.set(x,77,-3,Q)
            t.set(x,77,2,Q)
            if a<=3:
                for h in range(78,y+1):
                    t.set(x,h,-2,D if (h+a)%3 else BR)
                    t.set(x,h,1,'dark_oak_planks')
                if a==0:t.col(x,78,-3,80,C)
                if a==1:t.set(x,78,-3,K)
                if a==2:t.set(x,79,-3,C)
                if a==3:t.set(x,80,-3,K)
                if a==2:
                    t.set(x,78,-3,'cut_sandstone_slab')
                    t.set(x,80,-3,'cut_sandstone_slab')
                if a==1:
                    t.set(x,79,-3,'cut_sandstone_slab')
                    t.set(x,81,-3,C)
                if a==0:t.set(x,81,-3,'sandstone_wall')
        lo=y+1 if a<=4 else 83
        if lo<=top:t.box(x,lo,-2,x,top,1,S if a!=5 else K)
        for z in (-3,2):
            if a<=5:
                h=82-(0,0,0,1,2,3)[a]
                t.set(x,h,z,Q)
                t.set(x,h+1,z,K if x else C)
                if a in (2,3):
                    t.set(x,h,z-1 if z<0 else z+1,'smooth_quartz_slab[type=top]')
                if a in (1,3):t.set(x,h+2,z,C)
            if a<=4:
                t.set(x,top,z,Q)
                t.set(x,top-1,z,K if a in (1,4) else C)
            if a>4:
                t.set(x,83,z,QT if a==8 else C if a==7 else K)
        if a==5:
            t.set(x,85,-2,'smooth_quartz_slab')
            t.set(x,84,-3,QT)
        if a==4:
            t.set(x,85,-3,'smooth_quartz_stairs[facing=south,half=top]')
        if a==2:
            t.set(x,85,-3,'sandstone_wall')
            t.set(x,86,-3,C)
        if a in (3,4):
            # 高卷肩上两珠正对北面。外侧低卷头下留阴线，内肩稍低于正中顶珠。
            t.set(x,87,-3,'smooth_quartz_slab')
            if a==3:
                t.set(x,87,-3,'sandstone_wall')
                t.set(x,88,-3,AU)
                t.set(x,87,-2,QT)
        if a==5:
            t.set(x,85,-3,'smooth_quartz_stairs[facing='+('west' if x>0 else 'east')+']')
        if a in (6,7,8):
            t.set(x,84,-3,'smooth_quartz_slab' if a==8 else Q)
            if a!=8:
                t.set(x,85,-3,'sandstone_wall' if a==6 else 'smooth_quartz_slab')
                t.set(x,84,-4,'cut_sandstone_slab' if a==7 else 'cut_sandstone_slab[type=top]')
        if a==0:
            t.col(x,83,-4,84,C)
            t.set(x,82,-4,'sandstone_wall')
            t.set(x,85,-3,'chiseled_sandstone')
            t.set(x,86,-3,Q)
            t.set(x,89,-2,C)
            t.set(x,90,-2,'sandstone_wall')
            t.set(x,91,-2,AU)
    t.box(-3,68,-1,3,68,1,G)
    t.path(0,-2,0,3,2)


def maze_tower(s):
    """337-146号地样北头的洋楼。第五幅见两端楼栏、长圆框、卷脊和脊饰。"""
    # 阵北正楼与U形高台。上层从两边进入，下层留南北通路。
    t=s.at(0,15)
    s.box(-15,69,7,15,69,26,S)
    storey(t,11,7,70,8,3,3,((1,),(),(1,),()),K)
    storey(t,11,7,78,8,3,3,((),(1,),(),(1,)),S)
    for k in PAIR:t.set(2*k,72,9,'birch_button[face=wall,facing=south]')
    light(t,0,0,85,3)
    light(t,0,0,77,3)
    # 楼内按蓄水用途推拟石槽与铜管，槽面用玻璃，不另向总图索水。
    t.box(-6,78,-4,6,79,0,K)
    t.box(-5,79,-3,5,79,-1,'cyan_stained_glass')
    t.box(-5,80,-4,5,80,-4,QT)
    t.box(-5,80,0,5,80,0,QT)
    for k in PAIR:
        t.box(k*6,80,-4,k*6,80,0,QT)
        t.col(k*7,70,-2,79,BR)
        t.set(k*7,80,-2,'waxed_cut_copper_slab')
        t.box(k*7,76,-2,k*7,76,6,BR)
        t.col(k*7,70,6,76,BR)
        for z in (-3,3):
            pillar(t,4*k,70,z,6)
        # 台侧栏杆，三开间的东西门前为平段。两道阶由南面中间向外登。
        t.box(12*k,69,-4,16*k,77,12,K)
        t.box(12*k,77,-4,16*k,77,12,Q)
        t.box(12*k,78,-2,13*k,82,2,A)
        for z in (-4,3,12):
            pillar(t,16*k,69,z,8)
        for z in (-1,7):
            t.box(16*k,70,z-1,16*k,75,z+1,G)
            t.box(16*k,71,z,16*k,74,z,C)
        rail(t,16*k,-4,16*k,12,78,gap=8)
        rail(t,12*k,-4,16*k,-4,78)
        rail(t,13*k,12,16*k,12,78)
        for a in range(13,17):
            t.col(a*k,70,12,76,Q if a in (13,16) else S)
            for y in (70,76):t.set(a*k,y,12,C if a in (13,16) else Q)
            if a in (14,15):t.col(a*k,72,12,74,K)
        for a in range(5,13):
            j=65+a
            t.box(k*a,69,8,k*a,j,12,S)
            t.box(k*a,j,8,k*a,j,12,Q)
            for z in (8,12):
                t.set(k*a,j+1,z,C if a in (5,12) else 'sandstone_wall')
                t.set(k*a,j+2,z,QT)
        # 上层正面两长圆花框，下部短檐。画中内纹很小，只取瓶花轮廓。
        for x in range(-3,4):
            h=(3,3,2,1)[abs(x)]
            a=7*k+x
            t.col(a,78,7,85,S)
            t.col(a,79,8,84,A)
            if h>=2:
                t.col(a,82-h,7,81+h,'light_blue_stained_glass')
                t.set(a,81+h,8,C if x==0 else Q)
                t.set(a,82-h,8,Q)
            if abs(x)>=2:t.col(a,81-h//2,8,82+h//2,K if h==1 else Q)
        for dy,mat in enumerate((C,K,C,'sandstone_wall')):t.set(7*k,80+dy,8,mat)
        for i in PAIR:
            t.set(7*k+i,80,8,QT)
            t.set(7*k+i,83,8,C)
        t.box(4*k,78,9,10*k,78,9,QT)
        t.col(k*11,79,8,84,J)
        for y in (79,83,84):t.set(k*11,y,9,C)
        # 两座水兽夹南口。各设卧狮一、宝瓶一，小水束落在座前石盂。
        a=s.at(7*k,29)
        a.box(-2,68,-1,2,69,2,K)
        a.box(-1,70,-1,1,70,1,T)
        a.col(0,71,0,72,Q)
        a.box(-1,71,1,1,72,1,C)
        a.set(0,71,2,BR)
        a.set(0,72,2,K)
        for i in PAIR:
            a.set(i,70,2,QT)
            a.set(i,73,1,QT)
            a.set(i,71,-1,QT)
        a.set(0,71,-1,BR)
        a.set(0,72,-1,K)
        a.set(0,73,-1,'sandstone_wall')
        a.set(0,74,-1,'waxed_cut_copper_slab')
        for i in PAIR:
            a.set(i,72,2,'stone_button[face=wall,facing=south]')
            a.set(i,72,-1,QT)
        a.set(0,68,3,C)
        for i in PAIR:a.set(i,68,3,QT)
        spray(a,0,3,71,0,3,69,0)
    # 不作四面攒尖，长条瓦垄两端卷边，正中起小山花。
    for z in range(-9,10):
        y=90-abs(z)//2
        t.box(-12,y,z,12,y,z,R)
        if abs(z)%2 and abs(z)<9:t.box(-12,y-1,z,12,y-1,z,R)
        if z==0:t.box(-12,y+1,z,12,y+1,z,K)
        for k in PAIR:
            t.col(12*k,y,z,y+1,K)
            if abs(z)>=8:t.col(12*k,y+1,z,y+2,C)
    for k in PAIR:
        t.box(-12,85,k*9,12,85,k*9,Q)
        urn(t,12*k,92,0,BR)
    for x in range(-5,6):
        h=90-abs(x)//2
        t.col(x,86,9,h,K)
        t.set(x,h,10,Q if x else C)
        t.set(x,h-1,10,C if abs(x)>2 else S)
        if abs(x)<3:t.set(x,87,10,QT if x else C)
    screen_window(t,0,79,7,2,5)
    maze_tower_finish(s)


def garden_turns(s,xy):
    """337-146 黄花阵地基图样。转缝错半步，斜墙顶和侧面都不断。"""
    walls=set()
    corners=[]
    for row in _MAZE.strip().splitlines():
        it=iter(map(int,row.split()))
        pts=[xy(x,z) for x,z in zip(it,it)]
        for start,end in zip(pts,pts[1:]):
            line=list(segment(*start,*end))
            walls.update(line)
            for (x,z),(u,v) in zip(line,line[1:]):
                if u!=x and v!=z:
                    corners.append(((x,v),(u,z)))
    for a,c in corners:
        if a not in walls and c not in walls:
            walls.add(min((a,c),key=lambda p:(abs(p[0]),p[1])))
    # 两处南角花池的斜向收头与其后通长墙之间只剩尖缝，按花墙实角收住。
    for a,c in (((142,1137),(169,1166)),((841,1143),(816,1171))):
        x,z=xy(*a)
        for u,v in segment(x,z,*xy(*c)):
            walls.update((i,v) for i in range(min(u,x),max(u,x)+1))
    # 南口外墙与内券侧墩交接，不留一格深坑。
    for k in PAIR:
        walls.add((3*k,174))
    # 两排砖身与半格压顶。板心和脚砖分带，转折头另收线脚，不向外增厚。
    for x,z in sorted(walls):
        left=(x-1,z) in walls
        right=(x+1,z) in walls
        front=(x,z+1) in walls
        rear=(x,z-1) in walls
        side=left or right
        end=sum((left,right,front,rear))==1
        turn=side and (front or rear)
        u=x if side else z
        s.set(x,69,z,'stone_bricks' if u%6 else G)
        s.set(x,70,z,K if turn else (K,C,S,'chiseled_sandstone',S,C)[u%6])
        s.set(x,71,z,QT if turn else CAP)
        if end:
            # 图79与第五幅。折返的游离墙端多作圆收，下面整脚不移，半高处收细。
            # 墩边和池台接缝仍为直头。窄口不伸进通道。
            free=abs(x)<56 and 8<=z<=173 and not (abs(x)<14 and 45<z<66)
            s.set(x,69,z,G)
            s.set(x,70,z,'sandstone_wall' if free else 'chiseled_sandstone')
            s.set(x,71,z,QT)
    # 四角的树荫与阵道植物分开。主干、细架均留在原八折壁内。
    for x,z in ((-45,65),(45,65),(-46,153),(44,153)):
        maze_shade(s.at(x,z))
    planted=[]
    for x,z in sorted(walls,key=lambda p:(p[1],abs(p[0]),p[0])):
        if abs(x)>55 or z<=2 or z>174:continue
        # 北楼前弧墙的中央段被亭身遮住，植木沿左右直墙收头，留出看水兽的空隙。
        if abs(x)<19 and z<34 or abs(x)<13 and (z<53 or 96<=z<=124):continue
        if not ((x-1,z) in walls and (x+1,z) in walls and abs(x) in (6,18,32,46)
                or (x,z-1) in walls and (x,z+1) in walls and 66<z<152 and z%16==1):
            continue
        if any(abs(x-u)<5 and abs(z-v)<5 for u,v in planted):continue
        if any(s.get(x,y,z) not in (A,None) for y in range(72,79)):continue
        planted.append((x,z))
        s.set(x,71,z,C)
        s.col(x,72,z,74,'dark_oak_fence')
        s.set(x,73,z,'oak_leaves[persistent=true]')
        s.set(x,75,z,L)


def maze_round_steps(t):
    """图79、图221与第五幅。南面一座短踏跺，环阶分东西两路绕至北面。"""
    # 图79外径约22格，内圈约14格。半阶长短随转角离散，级数不作原图实数。
    for z in range(-10,11):
        for x in range(-10,11):
            a,c=abs(x),abs(z)
            if a*a+c*c>130:continue
            core=max(a,c)<=7 and a+c<=10
            edge=max(a,c)==10 or a+c>=15
            if core:
                t.col(x,69,z,71,G)
                t.set(x,72,z,Q)
                continue
            angle=atan2(a,z)*180/pi
            n=sum(angle>=step for step in (32,55,78,102,125,148))
            floor=69+n//2
            # 逐格同底升阶。向北的尽端只在圆台内汇合，外沿没有北面直梯。
            if floor>69:t.col(x,69,z,floor-1,G)
            t.set(x,floor,z,Q if n%2 else T if (a+c)%2 else Q)
            if not edge or (z==10 and a<=3):
                if n%2:t.set(x,floor+1,z,QT)
                continue
            y=floor+1
            if n%2:
                t.set(x,y,z,K)
                y+=1
            post=(a,z) in ((5,10),(9,6),(10,0),(9,-6),(5,-10),(3,-10))
            t.set(x,floor,z,K if (a+c)%2 else Q)
            if post:
                t.set(x,y,z,C)
                t.set(x,y+1,z,'sandstone_wall' if z>=0 else CAP)
            else:
                t.set(x,y,z,'birch_fence')
    # 337–146 南伸段宽约五格、深约四格。第五幅踏跺边有斜带，平台在柱前分流。
    for z in range(10,15):
        t.box(-2,68,z,2,68,z,G)
        t.box(-2,69,z,2,69,z,QT if z==14 else Q if z%2 else T)
        for k in PAIR:
            t.set(3*k,69,z,K)
            if z>10:
                t.set(3*k,70,z,C if z==11 else QT if z==14 else 'sandstone_wall')
                if z==11:t.set(3*k,71,z,CAP)
    # 南及斜面的实心浮雕座，栏下花板随阶向后隐去。东西两侧栏杆封在柱间。
    for k in PAIR:
        for a in range(4,7):
            z=10-a
            t.set(k*a,70,z,C if a==5 else K)
            t.set(k*a,71,z,'chiseled_sandstone' if a==5 else C)
            t.set(k*a,72,z,Q)
        for z in range(-2,3):
            t.set(7*k,73,z,'birch_fence' if z else 'sandstone_wall')
            if abs(z)==2:t.set(7*k,74,z,QT)
        for j in PAIR:
            for a in (4,5,6):
                z=j*(10-a)
                t.set(k*a,73,z,C if a==5 else 'birch_fence')
                if a==5:t.set(k*a,74,z,QT)
                if a<6:t.set(k*a,73,z-j,'birch_fence')
    for x in range(-3,4):
        t.set(x,73,7,'sandstone_wall' if x%2 else 'birch_fence')
        t.set(x,74,7,QT)


def maze_rotunda(t):
    """第五幅和图221。南踏跺分两股环阶，八柱支平枋，八面穹隆顶上起小亭。"""
    maze_round_steps(t)
    for j in range(4):
        a=t.at(0,0,j)
        a.box(-3,81,7,3,81,7,Q)
        a.box(-3,82,7,3,82,7,K)
        for k in PAIR:
            a.col(k*3,73,7,81,J)
            for y in (73,79,81):
                a.set(k*3,y,7,C)
            a.set(k*2,79,7,'smooth_quartz_slab[type=top]')
            a.set(k*2,80,7,K)
            a.set(k,80,7,QT+'[type=top]')
            a.set(k*2,82,7,C)
        a.set(0,81,7,C)
        a.set(0,82,7,C)
        for x in range(4,7):
            z=10-x
            a.set(x,81,z,Q)
            a.set(x,82,z,C if x==5 else K)
            if x!=5:a.set(x,80,z,'smooth_quartz_slab[type=top]')
        # 亭内沿枋的透空收边及脚下八角拼缝。露明构件均作近似。
        a.box(-3,81,6,3,81,6,K)
        a.box(-2,72,5,2,72,5,K)
        for k in PAIR:
            a.set(3*k,72,4,C)
            a.set(4*k,72,3,K)
            a.set(k*3,80,6,'quartz_pillar')
            a.set(k*2,81,6,C)
    # 八边短坡檐。檐下白石，瓦垄在斜面转折处加厚。
    for z in range(-9,10):
        for x in range(-9,10):
            a,c=sorted((abs(x),abs(z)))
            if c+a>12:continue
            r=max(c,(c+a)*.72)
            if r>7.6:
                t.set(x,82,z,Q if c!=9 else QT+'[type=top]')
            if 4.0<r<7.8:
                t.set(x,83,z,C if r>6 and (a+c)%2 else K)
            if 6.8<=r<=9:
                t.set(x,83,z,'nether_brick_slab' if c==9 else R)
                if c<9:t.set(x,84,z,'nether_brick_slab')
            if (c,a)==(9,3):
                t.set(x,83,z,C)
                t.set(x,84,z,CAP)
    # 穹面内侧按逐层收分留空，檐心内亮，顶部八个细棂。
    for i,r in enumerate((7,7,6,6,5,4,3)):
        for z in range(-r,r+1):
            for x in range(-r,r+1):
                a,c=sorted((abs(x),abs(z)))
                d=a+c
                if d>round(r*1.42): continue
                if c<r-1 and d<round(r*1.42)-1:continue
                m=BR if a==round(r*.42) and c>=r-1 else 'purpur_block'
                t.set(x,84+i,z,m if i else K)
    t.disk(0,90,0,2,Q)
    for k in PAIR:
        for x in (-1,1):
            t.col(k*x,91,2*k,92,'sandstone_wall')
            t.col(2*k,91,k*x,92,'sandstone_wall')
    t.disk(0,93,0,2,BR)
    t.set(0,94,0,C)
    t.set(0,95,0,AU)
    # 画上轴心有盘状花饰。结合原照明做悬花盘，避开原站位，不据此增喷泉。
    t.col(0,81,0,89,'chain')
    for j in range(4):
        a=t.at(0,0,j)
        a.set(0,80,1,BR)
        a.set(0,80,2,'cut_sandstone_slab[type=top]')
        a.set(1,80,1,QT)
        a.set(0,81,2,'sandstone_wall')
        a.set(0,79,1,'lantern[hanging=true]')
    t.set(0,80,0,C)
    t.set(0,79,0,O)
    t.set(0,78,0,'waxed_cut_copper_slab[type=top]')
    t.set(0,72,0,'quartz_bricks')
    maze_rotunda_finish(t)


def maze_rotunda_finish(t):
    """第五幅亭身，花券、环阶、短檐与穹面棱线。八柱的位置和中央站位不改。"""
    for turn in range(4):
        a=t.at(0,0,turn)
        # 拱券两端垂头，北面通环阶。斜面卷脸约成三折。
        for k in PAIR:
            a.set(k*3,74,7,Q)
            a.set(k*3,78,7,K)
            a.set(k*3,80,7,C)
            a.set(k*3,79,8,QT+'[type=top]')
            a.set(k*2,79,8,'smooth_quartz_slab[type=top]')
            a.set(k,80,8,'smooth_quartz_slab[type=top]')
            a.set(k*2,80,8,C)
            a.set(k*3,81,8,K)
            a.set(k*2,81,8,Q)
            a.set(k,81,8,Q)
            a.set(k*3,82,8,C)
            a.set(k*3,82,9,'smooth_quartz_slab[type=top]')
            # 檐角卷起，围脊略高于瓦面。四面正脊花饰集中于中段。
            a.set(k*3,84,8,C)
            a.set(k*3,85,8,'cut_sandstone_slab')
            a.set(k*2,84,7,'smooth_quartz_slab')
            a.set(k,84,7,Q)
            a.set(k,85,7,QT)
        a.set(0,81,8,C)
        a.set(0,80,8,'chiseled_sandstone')
        a.set(0,84,7,C)
        a.set(0,85,7,K)
        a.set(0,86,7,QT)
        for x in range(4,7):
            z=10-x
            a.set(x,79 if x!=5 else 80,z,'smooth_quartz_slab[type=top]')
            a.set(x,80 if x!=5 else 81,z,C if x==5 else Q)
            a.set(x,81,z+1,Q)
            a.set(x,82,z+1,'chiseled_sandstone' if x==5 else K)
        a.set(5,84,5,C)
        a.set(5,85,5,CAP)
        for y,r,q in ((86,6,2),(87,6,2),(88,5,2),(89,4,2),(90,3,1)):
            for k in PAIR:
                a.set(k*q,y,r,BR if (y+r)%3 else K)
        a.set(0,90,2,C)
        a.set(0,93,2,'waxed_cut_copper_slab')
        a.set(0,94,1,CAP)
        # 台前浮雕面和暗脚沿弧阶转折。
        a.box(-2,72,6,2,72,6,G)
        for k in PAIR:
            a.set(k*2,72,5,C)
    for x in range(-3,4):
        a=abs(x)
        t.set(x,69,7,K if a<=2 else Q)
        # 第五幅台座中央券下是框内浮花。围边留实，两肩退缝，夹出中央花心。
        t.set(x,70,7,C if not a else 'quartz_stairs[half=top,facing=north]' if a==1 else K if a==2 else Q)
        t.set(x,71,7,'chiseled_sandstone' if not a else 'quartz_stairs[facing=north]' if a==1 else K if a==2 else Q)
        t.set(x,72,7,Q)
        if a==1:t.set(x,74,7,A)
    # 轴心盘花在视线以上收尾，中心落脚点不动。
    t.set(0,78,0,BR)
    t.set(0,77,0,'sandstone_wall')
    t.set(0,76,0,'waxed_cut_copper_slab[type=top]')


def maze(b):
    s=Site(b,*P(939,380))
    def xy(u,v):
        return round((u-496)*117/778),round((v-98)*177/1172)
    s.box(-59,68,0,59,68,177,'packed_mud')
    garden_turns(s,xy)
    # 亭下中央石铺地。南门内铺缝随门墩完成。
    for z in range(94,138):
        for x in range(-14,15):
            if hypot(x,z-110)>13 and (abs(x)>2 or z<122):continue
            if s.get(x,69,z) is not None:continue
            s.set(x,68,z,G if abs(x)<=1 else S if (x+z)%4 else K)
    # 圆亭原站位与外径不动。
    x,z=xy(496,824)
    maze_rotunda(s.at(x,z))
    s.mark('万花阵·中心圆亭',0,z,73)
    # 北面月台、弧池和尽端三间小楼
    maze_crescent(s)
    crescent_inlay(s)
    maze_tower(s)
    maze_piers(s)
    maze_bridge(s)
    maze_garden_gate(s)
    maze_gate_trees(s)
    for a,c,u,v in ((-72,-6,-65,191),(65,-6,72,191),(-64,184,64,191)):
        b.water(*s.pos(a,c),*s.pos(u,v))
    s.mark('万花阵·南门',0,180)


def cascade_stairs(s,base,landing,run,rise,bend=0,width=6,water=False):
    """以正立面为基线，中央平台向两侧落地。bend 控制出挑。"""
    end=landing+run
    for j in range(end+1):
        t=max(0,(j-landing)/run)
        dz=round(bend*sin(pi*t/2))
        y=68+rise-round(rise*t)
        for k in PAIR:
            x=k*j
            s.box(x,68,base+dz,x,y,base+dz+width,S)
            s.box(x,y,base+dz,x,y,base+dz+width,Q)
            for edge in (base+dz,base+dz+width):
                if j<landing and edge==base: continue
                s.set(x,y+1,edge,C if j%4==0 else F)
                s.set(x,y+2,edge,K if j%4==0 else CAP)
                if water and edge>base+dz and j>landing:
                    s.col(x,max(68,y-1),edge+1,y,Q)
                    s.set(x,y+1,edge+1,JET)
                    if j%4==0:
                        s.set(x,y+3,edge,O)
                        s.set(x,y+4,edge,CAP)
            if j>2 and j%5==0 and y>=72:
                s.set(x,70,base+dz+width,C)
                s.set(x,71,base+dz+width,PINK)


def animal(s,x,y,z,kind):
    """坐姿石像，嘴朝局部 +z。用轮廓、耳角、鬃尾区别兽首。"""
    u=s.at(x,z)
    duck=kind in '鸡鸭鹤'
    u.box(-1,y,-1,1,y,1,G)
    body=Q
    u.col(0,y+1,0,y+3,body)
    u.box(-1,y+1,0,1,y+2,0,body)
    for k in PAIR:
        u.set(k,y+1,1,C)
        u.set(k,y+2,-1,body)
    neck=2 if kind=='鹤' else 1
    head=y+3+neck
    u.col(0,y+3,1,head,Q)
    u.set(0,head,2,Y if duck else 'waxed_cut_copper')
    for k in PAIR:
        u.set(k,head,1,Q)
        if kind=='羊':
            u.col(k,head+1,1,head+1, 'dark_oak_fence')
        if kind=='狗':
            u.set(k,head+1,1,'waxed_cut_copper_slab')
        if kind in '狗羊': u.set(k,head-1,1,Q)
    if kind=='鸡':
        u.set(0,head+1,1,'red_wool')
        u.col(0,y+2,-1,head,B)
    return head


def zodiac(u,y,kind,side):
    """第十幅。座宽三格。中央一个头芯，另用吻、耳和角作轮廓，不用三格整面铜墙。"""
    # 两列朝西，a 指向中轴，b 指向各列外端。像后留出石阶内槽。
    a,b=-side,side
    def along(j):
        return 'south' if j==1 else 'north'
    def slope(j):
        d=along(-j)
        return 'quartz_stairs[facing='+d+']'
    for j in (-1,0,1):
        u.box(j,y,-1,j,y,1,C if j==0 else Q)
    # 石座缩腰，四周上皮外挑；台前露出一段水平方唇。
    for j in PAIR:
        for v in (-1,1):
            u.set(j,y,v,'quartz_stairs[facing='+along(-j)+',half=top]')
    u.set(0,y,1,'smooth_sandstone_stairs[facing=east,half=top]')
    # 以中轴为内。屈膝、落肘、双手高低按版画分开；格内布褶表意而已。
    high=a if kind in '兔鸡鼠龙马猴' else b if kind in '羊猪虎狗' else 0
    u.set(0,y+1,0,T)
    u.set(0,y+1,-1,'quartz_stairs[facing=west]')
    u.set(0,y+1,1,'quartz_stairs[facing=east]')
    u.set(0,y+2,0,Q)
    u.set(0,y+2,-1,'smooth_quartz_slab')
    u.set(0,y+2,1,K)
    for j in PAIR:
        u.set(j,y+1,-1,QT)
        u.set(j,y+1,0,slope(j))
        u.set(j,y+1,1,'quartz_stairs[facing=east]' if j==high else QT)
        u.set(j,y+2,0,'smooth_quartz_stairs[facing='+along(-j)+']' if j==high else QT)
    if high:
        u.set(high,y+2,1,QT)
    if kind in '猪狗':
        # 猪的弯弧与斜长物，狗的上分三杈长柄。支端、胸前纽列不作兵器定名。
        u.set(b,y+2,1,'birch_fence')
        u.set(b,y+3,1,'birch_fence')
        u.set(a,y+2,1,QT)
        if kind=='猪':
            u.set(b,y+4,1,'birch_fence')
            u.set(a,y+2,1,'oak_trapdoor[open=true,facing=east]')
        else:
            u.set(b,y+4,1,'birch_stairs[facing=west]')
            u.set(0,y+2,1,C)
            u.set(0,y+2,2,'birch_button[face=wall,facing=west]')
    elif kind=='兔':
        u.set(0,y+2,1,'stripped_birch_log')
        u.set(0,y+2,2,'smooth_sandstone_stairs[facing=east,half=top]')
        for j in PAIR:
            u.set(j,y+2,1,'smooth_sandstone_stairs[facing='+along(-j)+',half=top]')
            u.set(j,y+2,2,'birch_trapdoor[half=top]')
    elif kind=='牛':
        u.set(a,y+2,1,'smooth_sandstone_stairs[facing=west]')
        u.set(a,y+2,2,'cut_sandstone_slab[type=top]')
        u.set(b,y+2,0,'quartz_stairs[facing=west]')
    elif kind=='蛇':
        u.box(-1,y+2,1,1,y+2,1,'smooth_quartz_slab[type=top]')
        u.set(0,y+2,1,Q)
        for j in PAIR:
            u.set(j,y+1,1,'quartz_stairs[facing=east]')
            u.set(j,y+2,0,'quartz_stairs[facing=west]')
        u.set(a,y+3,1,'smooth_sandstone_slab')
    elif kind=='虎':
        u.set(b,y+1,1,T)
        u.set(b,y+2,1,'diorite_wall')
        u.set(a,y+2,1,CAP)
    elif kind=='龙':
        u.set(b,y+1,1,'diorite_wall')
        u.set(b,y+2,1,'smooth_quartz_stairs[facing=east,half=top]')
        u.set(b,y+2,0,'quartz_stairs[facing=west]')
        u.set(a,y+2,1,'sandstone_wall')
    elif kind=='猴':
        u.set(b,y+1,1,K)
        u.col(b,y+2,1,y+3,'birch_fence')
        u.set(a,y+1,1,T)
        u.set(a,y+2,1,'oak_trapdoor[open=true,facing=east]')
    elif kind=='鸡':
        u.set(b,y+2,1,'smooth_sandstone_slab')
        u.set(a,y+2,1,'quartz_stairs[facing=east]')
    elif kind=='羊':
        u.set(b,y+2,1,'birch_fence')
        u.set(a,y+2,1,CAP)
    elif kind=='鼠':
        u.set(a,y+2,1,'smooth_sandstone_stairs[facing='+along(a)+']')
        u.set(b,y+2,1,'quartz_stairs[facing=east]')
    elif kind=='马':
        u.set(a,y+2,1,'birch_fence')
        u.set(b,y+2,1,QT)
    else:
        u.set(b,y+2,1,QT)
    return zodiac_head(u,y,kind,side)


def zodiac_head(u,y,kind,side):
    """铜首、耳角、颔下垂件。与像身分列以便逐座核对，口外水弧另做。"""
    def along(j):
        return 'south' if j==1 else 'north'
    h=y+3+int(kind=='蛇')
    if kind=='蛇':
        # 第十幅所见长颈和平额，无据添宽颊和冠。
        u.set(0,h-1,0,'waxed_weathered_cut_copper')
    u.set(0,h,0,BR)
    pat='waxed_weathered_copper'
    brown='waxed_exposed_cut_copper_slab'
    lip='waxed_cut_copper_slab[type=top]'
    def ear(j,m='mangrove'):
        # 折页贴颊，仅作耳垂和鬃片厚度。
        u.set(j,h,0,m+'_trapdoor[facing='+along(j)+',open=true]')
    def stud(j):
        u.set(j,h,0,'polished_blackstone_button[face=wall,facing='+along(j)+']')
    for j in PAIR:stud(j)
    u.set(0,h,1,'waxed_exposed_cut_copper_stairs[facing=east,half=top]')
    if kind=='牛':
        u.set(0,h+1,0,brown)
        for j in PAIR:
            # 双角向外横展，外梢上弯，耳片在角根下。
            u.set(j,h+1,0,'waxed_exposed_cut_copper_stairs[facing='+along(j)+']')
            ear(j)
        u.set(0,h-1,1,brown+'[type=top]')
    elif kind=='兔':
        # 卷571第374页照片可辨长耳向后，不竖作角。薄叶各从额旁向后两格。
        u.set(0,h,-1,'waxed_exposed_cut_copper')
        for j in PAIR:
            u.set(j,h,-1,'mangrove_trapdoor[facing='+along(j)+',open=true]')
            u.set(j,h+1,-1,'mangrove_trapdoor[facing='+along(j)+',open=true]')
            u.set(j,h+1,-2,'mangrove_trapdoor[facing='+along(j)+',open=true]')
        u.set(0,h,1,brown)
    elif kind=='羊':
        u.set(0,h,-1,pat)
        for j in PAIR:
            u.set(j,h,-1,'waxed_weathered_cut_copper_stairs[facing='+along(-j)+',half=top]')
            u.set(j,h+1,-1,'dark_oak_fence')
            u.set(j,h+1,-2,'dark_oak_fence')
        u.set(0,h-1,1,'sandstone_wall')
    elif kind=='鸡':
        u.set(0,h,0,pat)
        u.set(0,h+1,0,'red_nether_brick_wall')
        u.set(0,h,1,'cut_sandstone_slab[type=top]')
        u.set(0,h-1,1,'mangrove_fence')
    elif kind=='猪':
        for j in PAIR:ear(j,'dark_oak')
        u.set(0,h,1,'waxed_cut_copper')
        u.set(0,h,2,'mangrove_button[face=wall,facing=west]')
        u.set(0,h-1,1,lip)
    elif kind=='鼠':
        u.set(0,h,1,lip)
        u.set(0,h,-1,brown+'[type=top]')
        for j in PAIR:
            u.set(j,h,-1,'waxed_exposed_cut_copper_stairs[facing='+along(-j)+',half=top]')
            u.set(j,h+1,-1,brown)
    elif kind=='虎':
        u.set(0,h,-1,pat)
        u.set(0,h,1,'waxed_cut_copper_stairs[facing=east,half=top]')
        for j in PAIR:
            u.set(j,h,-1,'waxed_weathered_cut_copper_stairs[facing='+along(-j)+']')
            u.set(j,h+1,-1,'dark_oak_trapdoor[half=bottom]')
        u.set(0,h-1,1,'waxed_weathered_cut_copper_slab[type=top]')
    elif kind=='龙':
        # 刻线为分杈的高角、颔下须和向一肩垂落的披衣。
        u.set(0,h,-1,pat)
        u.set(0,h+1,-1,'dark_oak_fence')
        for j in PAIR:
            u.set(j,h+1,-1,'dark_oak_fence')
            u.set(j,h+2,-1,'dark_oak_fence')
            u.set(j,h+2,-2,'dark_oak_fence')
        u.set(0,h-1,1,'dark_oak_fence')
    elif kind=='马':
        u.col(0,h-1,-1,h,'dark_oak_planks')
        u.set(0,h+1,-1,'dark_oak_slab')
        u.set(0,h+1,0,'dark_oak_stairs[facing=east]')
        u.set(0,h-1,-2,'dark_oak_stairs[facing=west]')
        u.set(0,h,-2,'dark_oak_slab')
        u.set(0,h-1,1,lip)
        for j in PAIR:
            u.set(j,h,-1,'dark_oak_trapdoor[facing='+along(j)+',open=true]')
    elif kind=='猴':
        u.set(0,h,1,'mangrove_button[face=wall,facing=west]')
        u.set(0,h-1,1,lip)
        u.set(0,h,0,'waxed_copper_block')
    elif kind=='狗':
        u.set(0,h,1,'waxed_weathered_cut_copper_slab')
        for j in PAIR:
            u.set(j,h-1,-1,'spruce_trapdoor[facing='+along(j)+',open=true]')
            u.set(j,h,-1,'spruce_trapdoor[facing='+along(j)+',open=true]')
    else:
        u.set(0,h,1,'waxed_weathered_cut_copper_slab')
    return h


def horse_water(s,x,z,h):
    """第十幅黑白本，南列第四尊马口出一条弧线，指向花口。"""
    # 近口三步用斜邻，留出面颊和下颌。中段转折连水，便于二层回望。
    n=56-z
    for i in range(n+1):
        t=i/n
        p=x-round((x-2)*t)
        y=round(h+(74-h)*t+5*t*(1-t))
        if i>3:
            s.set(a,b,z+i,JET)
            if b!=y:s.set(p,b,z+i,JET)
        s.set(p,y,z+i,JET)
        a,b=p,y


def xq_tower_roof(t):
    """第一、二幅。八面瓦坡，腰线外翻，坡上留平口，以短墩和透饰围合。"""
    # 正楼仍用短正脊，角楼没有中央高宝瓶。两层檐口和中段横楞均随八边收分。
    for y,r,d in ((88,12,17),(89,11,16),(90,10,14),(91,9,13),
                  (92,8,11),(93,7,10),(94,6,8)):
        for z in range(-r,r+1):
            a=min(r,d-abs(z))
            t.box(-a,y,z,a,y,z,Q if y==88 else K if y==94 else R)
            for x in range(-a,a+1):
                edge=abs(x)==a or abs(z)==r
                if not edge:continue
                rib=sorted((abs(x),abs(z)))==[d-r,r]
                if rib:
                    t.set(x,y,z,C if y in (88,91,94) else Y)
                    if y!=94:t.set(x,y+1,z,'brick_slab')
                elif y in (88,91):
                    t.set(x,y,z,K if y==88 else 'bricks')
                    t.set(x,y+1,z,CAP if y==88 else 'brick_slab')
    # 宝瓶在下檐转角，顶上八个花板夹八根小望柱，取疏密，不把阴影刻作尖顶。
    for j in range(4):
        a=t.at(0,0,j)
        for k in PAIR:
            a.set(k*5,89,12,'sandstone_wall')
            a.set(k*5,90,12,QT)
            a.set(k*2,95,6,C)
            a.set(k*2,96,6,CAP)
            a.set(k,95,6,F)
        a.set(0,95,6,'sandstone_wall')
        a.set(0,96,6,QT)
        for x in range(3,6):
            a.set(x,95,8-x,C if x==4 else 'sandstone_wall')
            if x==4:a.set(x,96,8-x,CAP)


def xq_tower_face(a,j):
    """样985及第一幅。三面双柱分列，南面扇形亮子；北面两层都接廊。"""
    if j==2:
        # 中心通路和两侧短肩，正对廊内一处收窄的抹角小间。
        for y in (69,79):
            a.box(-2,y,7,2,y+6,12,A)
            a.box(-1,y+6,11,1,y+6,11,K)
            a.set(0,y+6,11,C)
            for k in PAIR:
                a.col(k*2,y,11,y+5,D)
                a.col(k*2,y+1,11,y+4,GL)
                a.col(k*3,y,11,y+5,J)
                a.set(k*3,y+5,11,C)
                a.col(k*3,y,8,y+6,K)
                a.set(k*3,y+5,8,C)
        a.box(-2,68,8,2,68,13,G)
        a.box(-2,69,10,2,69,10,QT)
        a.box(-2,69,7,2,69,9,Q)
        a.box(-3,78,8,3,78,13,Q)
        # 第二幅北望的上层门直楣。两翼竖花板对夹，门洞退居短侧墙之间。
        for k in PAIR:
            a.col(k*4,81,11,85,T)
            a.set(k*4,81,11,C)
            a.set(k*4,84,11,'chiseled_sandstone')
            a.col(k*5,79,11,87,K)
            a.set(k*3,86,12,C)
        a.box(-2,86,12,2,86,12,K)
        a.set(0,86,12,C)
        a.set(0,87,12,QT)
        return
    # 南面弧形短踏跺。侧口依旧留作通道，侧面开合不比南面明确。
    for x in range(-2,3):
        u=abs(x)
        n=14-int(u==2)
        a.box(x,68,11,x,68,n,G)
        a.box(x,69,11,x,69,n-1,Q)
        a.set(x,69,n,QT)
    a.box(-2,70,7,2,75,11,A)
    # 铜版夹扇闭合，实作留中三格，退扇各置一侧。圆券肩与扇心分开。
    for k in PAIR:
        a.col(k*2,70,10,74,D)
        a.col(k*2,71,10,73,GL)
        a.set(k*2,70,11,C)
        a.set(k*2,74,11,K)
        a.set(k*2,75,11,Q)
        a.set(k,75,11,K)
        a.set(k,74,10,GL)
        a.set(k,75,10,'gray_stained_glass')
        a.col(k*3,70,8,76,K)
    a.set(0,74,10,BR)
    a.set(0,75,10,GL)
    a.set(0,76,11,C)
    for k in PAIR:
        # 样985每组两柱。图218有成对卷涡与叶饰，柱头以刻石与出挑托块约写。
        a.box(3*k,68,11,5*k,69,12,G)
        a.box(3*k,76,12,5*k,76,12,Q)
        a.box(3*k,77,12,5*k,77,12,K)
        for d in (3,5):
            a.col(d*k,70,12,75,J)
            a.set(d*k,70,12,C)
            a.set(d*k,75,12,C)
            a.set(d*k,75,13,QT+'[type=top]')
            a.set(d*k,70,13,'polished_diorite_slab')
        a.set(k*4,75,12,'sandstone_wall')
        a.set(k*4,77,12,C)
        a.set(k*4,77,13,QT)
        # 上半层长窗两翼各一竖花板，卷饰下托小瓶。
        a.col(k*3,79,11,87,J)
        a.col(k*5,79,11,87,K)
        a.col(k*4,80,11,85,T)
        a.set(k*4,80,12,CAP)
        a.set(k*4,81,11,K)
        a.set(k*4,82,11,C)
        a.set(k*4,83,11,'chiseled_sandstone')
        a.set(k*4,84,11,C)
        a.set(k*4,85,12,QT+'[type=top]')
        for x in (3,4,5):
            a.set(k*x,86,12,K)
            a.set(k*x,87,12,C if x==4 else Q)
    # 内收一格的窗心与穿透厚墙的窗洞。窗扇不向室内另砌盲墙。
    a.box(-2,80,7,2,85,11,A)
    for x in range(-2,3):
        for y in range(80,86):
            a.set(x,y,10,('gray_stained_glass' if y in (81,84) else GL) if x else B)
        a.set(x,79,11,C if not x else K)
        a.set(x,79,12,QT)
        a.set(x,86,11,C if not x else Q)
    a.set(0,86,12,C)
    a.set(0,87,12,QT)


def xq_corner_lodge(t):
    """图64、样985。八面厚墙的楼厅，南面门及短阶，北面接弧廊及平屋面。"""
    for z in range(-11,12):
        a=min(11,16-abs(z))
        for x in range(-a,a+1):
            side=max(abs(x),abs(z))
            d=abs(x)+abs(z)
            t.set(x,68,z,G)
            t.set(x,69,z,Q if d<10 else G)
            t.set(x,78,z,K if d in (5,10) else Q)
            if side>6 or d>9:
                t.col(x,70,z,77,S)
                t.col(x,79,z,87,S)
            if side==11 or d==16:
                t.set(x,77,z,K)
                t.set(x,79,z,K)
                t.set(x,87,z,K)
            if side==6 and d<=9:
                t.set(x,69,z,K)
    for j in range(4):
        a=t.at(0,0,j)
        # 斜面不开窗。第一幅上下各一幅涡花方板，层间三圆花，以浅深两层收框。
        for x in range(6,11):
            z=16-x
            for y in (70,80):
                for i in range(6):
                    a.set(x,y+i,z,K if i in (0,5) or x in (6,10) else T)
                if 7<=x<=9:
                    a.set(x,y+2,z,C if x==8 else Q)
                    a.set(x,y+3,z,C if x==8 else Q)
                # 斜面正中旋花。以两层框缘衬出石心，留出上下叶尖。
                if x==8:
                    a.set(x,y+1,z,C)
                    a.set(x,y+4,z,C)
                    a.set(x,y+1,z+1,CAP)
                    a.set(x,y+4,z+1,CAP+'[type=top]')
                    a.set(x,y+2,z+1,'chiseled_sandstone')
                    a.set(x,y+3,z+1,C)
                elif x in (7,9):
                    a.set(x,y+2,z+1,QT+'[type=top]')
                    a.set(x,y+3,z+1,QT)
                    a.set(x,y+1,z,G)
                    a.set(x,y+4,z,G)
            a.set(x,76,z,Q)
            a.set(x,77,z,C if x in (6,8,10) else K)
            a.set(x,78,z+1,QT+'[type=top]')
        a.box(-5,78,12,5,78,12,Q)
        xq_tower_face(a,j)
        # 斜面内叶沿原墙厚转折，露出八角内檐和壁枋。
        for y in (70,80):
            for x in (4,5,6):
                z=10-x
                a.set(x,y+1,z,T)
                a.set(x,y+2,z,C if x==5 else Q)
                a.set(x,y+3,z,T)
    for y in (69,79):
        # 原有成对花盆落在两侧内壁的矮台，拆去堵在南窗、南门后的重座。
        for k in PAIR:
            t.col(k*4,y,6,y+3,A)
            t.set(k*4,y,6,'barrel')
            t.set(k*4,y+1,6,'potted_blue_orchid')
            t.set(k*4,y+4,6,C)
        # 内角壁带与斜向收枋。位置服从八角平面，不给附楼增设御座。
        for j in range(4):
            a=t.at(0,0,j)
            for x in (4,5,6):
                z=10-x
                a.set(x,y+7,z,K)
                a.set(x,y+6,z,C if x==5 else Q)
                a.set(x,y+5,z,K if x==5 else S)
            for k in PAIR:
                a.col(k*3,y+1,7,y+6,Q)
                a.set(k*3,y+6,7,C)
        light(t,0,0,y+9)
    xq_tower_roof(t)
    xq_lodge_trim(t)


def xq_curve_opening(x,z,r):
    # 样985局部测绘。两端向心偏转，按内外实际弧长分别定位，端部一对相向长窗。
    inner=r<40
    radius=35.8 if inner else 44.2
    width=6 if inner else 8
    side=5 if inner else 7.7
    bend=atan2(x-26,40-z)-pi/4
    center=(8.2 if bend<0 else 8.1) if inner else 11.2
    q=abs(bend)*radius
    gaps=(0,(width+center)*.64,(2*width+center+side)*.64)
    d,i=min((abs(q-v),n)for n,v in enumerate(gaps))
    return width*.32,d,abs(q-(radius*pi/4-5.5)),i if bend>=0 else -i


def xie_arc(s,k):
    """内外各五券，端窗和转接过间。下通底层，平顶通楼上，筒拱仅在券口收肩。"""
    for x in range(25,73):
        for z in range(-6,41):
            r=hypot(x-26,40-z)
            if not 35<=r<=45:continue
            u=x*k
            s.set(u,68,z,G if 37<=r<=43 else K)
            s.set(u,77,z,K)
            s.set(u,78,z,Q)
            if 36.55<r<43.45:continue
            width,d,w,i=xq_curve_opening(x,z,r)
            if d<width:
                # 扇形亮子及抱框，保留全宽通行。券门原版闭扇，游戏取开门。
                h=4+round(2*sqrt(max(0,1-(d/width)**2)))
                s.col(u,73,z,76,Q)
                if h>=5:s.set(u,73,z,'waxed_cut_copper_slab[type=top]' if d<.53 else GL)
                if h==6:s.set(u,74,z,GL if d<.53 else 'gray_stained_glass')
                s.set(u,69+h,z,C if d<.53 else K)
                s.set(u,76,z,C if d<.53 else S)
                s.set(u,77,z,Q if d>.53 else K)
            elif w<1.85:
                # 端窗下槛不通地，紧靠正楼及角楼过间的一堂取直棂。
                s.col(u,69,z,77,S)
                s.set(u,70,z,Q)
                s.col(u,71,z,74,GL if w>.48 else B)
                s.set(u,73,z,'gray_stained_glass' if w>.48 else BR)
                s.set(u,75,z,C if w<.48 else K)
            else:
                jamb=d<width+1.18 or w<2.7
                s.col(u,69,z,77,K if jamb else S)
                s.set(u,69,z,G)
                s.set(u,70,z,Q)
                if jamb:
                    s.col(u,71,z,74,J)
                    s.set(u,75,z,C)
                    s.set(u,76,z,Q)
                else:
                    # 内侧宽墙段嵌边框，卷570记弧廊曾悬画，具体人物与画次不详。
                    inside=(r>35.88 if r<40 else r<44.12)
                    if inside and abs(i)<=1:
                        s.col(u,71,z,74,D)
                        s.col(u,72,z,73,'stripped_spruce_log')
                    else:
                        s.set(u,72,z,T)
                        s.set(u,74,z,C)
                    s.set(u,76,z,K)
            # 瓶饰取券肩位置，不在廊顶中路增设支座。
            post=abs(d-width)<.53 or abs(w-1.85)<.44
            s.set(u,79,z,C if post else F)
            s.set(u,80,z,K if post else CAP)
            if post and (r<35.82 or r>44.14):s.set(u,81,z,'sandstone_wall')
    for i in (-2,-1,0,1,2):
        a=pi/4+(0,.265,.473)[abs(i)]*(1 if i>0 else -1)
        light(s,k*round(26+40*sin(a)),40-round(40*cos(a)),77,2)
    # 样985末端直束，廊下的内过间两侧均有短肩。平屋面在上层门前留净路。
    for j in PAIR:
        u=k*(66+3*j)
        s.col(u,69,37,76,K)
        s.col(u,70,37,74,J)
        s.set(u,75,37,C)
        s.col(u,69,39,76,Q)
        s.col(u,75,39,76,K)
    s.box(k*63,77,39,k*69,78,41,Q)
    s.box(k*26,78,-2,k*28,78,2,Q)
    xq_arc_trim(s,k)
    xq_corner_lodge(s.at(66*k,51))


def xq_frame(s):
    """图64释文明指二层三间。首层墩位据上层与外墙轴线推拟。"""
    for y in (68,78):
        floor(s,26,9,y)
    # 翼楼檐下的凸出线脚与长露台
    s.box(-26,89,-9,26,89,9,Q)
    floor(s,12,9,89)
    s.box(-12,96,-9,12,96,9,K)
    for k in PAIR:
        a=s.at(0,0,0 if k==1 else 2)
        a.box(-26,69,9,26,77,9,G)
        a.box(-26,79,9,26,88,9,S)
        a.box(-12,90,9,12,95,9,S)
        # 前后墙内收，明间一门二窗、后壁两门夹座。四道厚墩向内抱出。
        for j in PAIR:
            x=j*10
            a.box(x-1,69,3,x+1,77,8,K)
            a.box(x-2,69,7,x+2,77,8,S)
            a.box(x-1,69,3,x+1,69,8,G)
            a.col(x,70,3,76,J)
            a.set(x,76,3,C)
            a.box(24*j,69,3,25*j,77,8,K)
            a.box(18*j,69,7,19*j,77,8,S)
        t=s.at(k*26,0,3 if k>0 else 1)
        t.box(-9,69,0,9,88,0,K)
        t.box(-9,78,0,9,78,0,Q)
        t.box(-9,88,1,9,89,1,Q)
        for y in (69,79):
            arch(t,0,y,0,2,7,A,Q)
            t.box(-2,y,1,2,y+5,2,A)
            t.box(-2,y-1,0,2,y-1,2,G)
            for j in PAIR:
                pillar(t,3*j,y,1,8)
                t.col(7*j,y,1,y+8,J)
                t.set(7*j,y+7,1,C)
                t.col(5*j,y+1,0,y+6,GL)
                t.set(5*j,y+4,0,BR)
                t.set(5*j,y+7,1,C)
        # 上层短侧墙入两边凉台，门下完整门槛。
        u=s.at(k*12,0,3 if k>0 else 1)
        u.box(-9,90,0,9,95,0,K)
        for j in PAIR:
            u.col(8*j,90,1,95,J)
            u.box(4*j,91,0,6*j,94,0,GL)
            u.col(5*j,91,0,94,D)
            u.set(5*j,95,1,C)
            u.box(4*j,90,1,6*j,90,1,QT)
        u.box(-1,90,0,1,94,0,A)
        for j in PAIR:u.col(2*j,90,1,94,J)
        u.box(-2,95,1,2,95,1,Q)
    # 图64为二层平面，四道壁墩在两间之间相向伸入，留五格横向通道。
    # 西侧推拟内梯占去墩的内叶一格，保全踏步、扶手和已有展柜。
    for k in PAIR:
        for j in PAIR:
            for v in range(3,9):
                z=j*v
                for u in range(9,12):
                    if k==-1 and u==9 and -6<=z<=4:continue
                    x=k*u
                    s.col(x,79,z,87,S)
                    s.set(x,79,z,K)
                    s.set(x,86,z,K)
                    if v==3:
                        s.col(x,80,z,85,Q)
                        s.set(x,85,z,C if u==10 else K)
                    if v==8:s.set(x,80,z,K)
            # 以两层束腰交代墩向檐墙的转角，窗边不出挑。
            for z in (5*j,6*j):
                s.set(k*11,81,z,K)
                s.set(k*11,84,z,K)
            s.set(k*10,87,j*3,Q)


    for k in PAIR:
        u=s.at(k*10,0,3 if k>0 else 1)
        arch(u,0,69,1,2,7,A,Q,3)
        # 二层门洞较宽，西侧内梯另留通道。
        u.box(-2,87,-1,2,88,1,D)
        for j in PAIR:
            u.box(j*3,79,0,j*3,87,0,'stripped_spruce_log')
            u.set(3*j,86,0,BR)
    # 内外轴线上贯穿的门窗附近，不放侧柜。
    for y,w,h in ((69,26,77),(79,26,88),(90,12,95)):
        for x in range(-w+2,w-1,6):
            s.box(x,h,-8,x,h,8,'stripped_dark_oak_log[axis=z]')
        for z in (-7,7):
            s.box(-w+1,h,z,w-1,h,z,'stripped_spruce_log[axis=x]')
        for x in ((0,) if y==90 else (-18,0,18)):
            light(s,x,0,h+1,2 if y==90 else 3)
        s.box(-w+3,y,-1,w-3,y,1,'red_carpet')
        s.box(-w+3,y,0,w-3,y,0,'yellow_carpet')
    for k in PAIR:
        for j in PAIR:
            # 玻璃矮柜收在四角，留出进弧廊的中央走道。
            s.box(k*24,69,j*4,k*25,70,j*6,D)
            s.box(k*24,71,j*4,k*25,71,j*6,'dark_oak_slab')
            s.set(k*24,71,j*5,BR)
            s.set(k*24,72,j*5,'flower_pot')
        s.box(k*5,90,-7,k*9,90,-6,D)
        s.box(k*5,91,-7,k*9,91,-7,'dark_oak_slab')
    # 三层楼内梯推拟。西侧留一格可绕至凉台，折回后可达东台。
    for i in range(11):
        z=i-6
        y=79+i
        s.box(-9,y+1,z,-7,95,z,A)
        s.box(-9,y-1,z,-7,y-1,z,D)
        s.box(-9,y,z,-7,y,z,'dark_oak_stairs[facing=south]')
        if i in (3,8):s.col(-8,79,z,y-1,'stripped_spruce_log')
    for x in (-10,-6):
        s.box(x,89,-6,x,89,4,Q)
        s.box(x,90,-6,x,90,4,'dark_oak_fence')
    s.box(-10,89,-6,-6,89,-6,D)
    s.box(-10,90,-6,-6,90,-6,'dark_oak_fence')


def xq_sash(a,x,y,z,w,h,door=False):
    """内退玻璃，直棂、横楣和卷叶。外五格或三格，门扇退向门边。"""
    for i in range(-w,w+1):
        for j in range(h):
            pane=GL if i else 'tinted_glass'
            if j in (h-2,2) and h>=5:pane='gray_stained_glass'
            if door and j<h-1:
                pane=A if abs(i)<w or w==1 else D
            a.set(x+i,y+j,z,pane)
        if not door:a.set(x+i,y-1,z+1,K if i else C)
        a.set(x+i,y+h,z+1,C if not i else Q)
    for k in PAIR:
        a.col(x+k*(w+1),y,z+1,y+h-1,K)
        a.set(x+k*(w+1),y+h-1,z+1,C)
        a.set(x+k,y+h+1,z+1,'cut_sandstone_slab')
        if not door:a.set(x+k,y-1,z+2,QT)
    a.set(x,y+h+1,z+1,BR if door else C)
    if not door:a.set(x,y-1,z+2,'chiseled_quartz_block')


def xq_shaft(a,x,y,z,h):
    a.col(x,y,z,y+h-1,J)
    for i,m in ((0,G),(1,C),(h-3,K),(h-2,C),(h-1,Q)):
        a.set(x,y+i,z,m)
    for j in PAIR:
        a.set(x+j,y+h-2,z,QT)
    a.set(x,y+h-2,z+1,'chiseled_quartz_block')
    a.set(x,y+1,z+1,'polished_diorite_slab')


def xq_sides(s):
    # 南面高台遮住下层部分门窗。外侧的扇贝龛与内收的一对底窗分开做。
    for k in PAIR:
        u=s.at(0,0,0 if k>0 else 2)
        for j in PAIR:
            u.box(13*j,78,10,26*j,78,10,Q)
            u.box(13*j,88,10,26*j,88,10,K)
            u.box(13*j,89,10,26*j,89,11,Q)
            for x in (16,21):
                xq_sash(u,x*j,81 if k>0 else 82,9,1,6 if k>0 else 4)
            for x in (13,19,24,26):xq_shaft(u,j*x,79,11,10)
            for x in (15,22):
                xq_sash(u,x*j,70,9,1,5)
            if k>0:
                # 图215，错缝粗石面、半圆龛上贝壳筋和石束腰座。
                for x in range(12,27):
                    for y in range(69,78):
                        if 18<=x<=23:continue
                        u.set(j*x,y,10,G if (y+x//2)%2 else 'andesite')
                    u.set(j*x,69,11,G)
                u.box(j*18,69,10,j*23,77,10,G)
                u.box(j*18,69,9,j*23,77,9,K)
                u.box(j*18,69,8,j*23,77,8,G)
                arch(u,j*20,70,11,2,6,A,Q,2)
                for d in (-2,-1,0,1,2):
                    x=j*20+d
                    u.set(x,74+int(abs(d)<2),9,C if d else Q)
                    u.set(x,74,9,C if d%2 else K)
                u.box(19*j,69,10,21*j,69,11,Q)
                urn(u,j*20,70,10)
                u.set(j*20,71,11,QT)
            # 两翼平顶透空栏，外角一对相背的翼形饰件，内立小瓶。
            rail(u,13*j,10,26*j,10,90,gap=6)
            u.set(19*j,92,10,K)
            u.set(19*j,93,10,'sandstone_wall')
            u.set(19*j,94,10,CAP)
            a=u.at(j*25,10)
            a.box(-1,92,0,1,92,0,K)
            a.set(j,93,0,C)
            a.set(j,94,0,'cut_sandstone_slab')
            a.set(0,93,0,Q)
            a.set(-j,93,0,QT)
    for k in PAIR:rail(s,26*k,-10,26*k,10,90,gap=5)
    # 首层门扇与北墙照壁，内厅后墙留成对的旁门。
    for k in PAIR:
        xq_sash(s,k*6,70,9,1,5)
        s.box(k*6-1,69,-9,k*6+1,75,-9,A)
        s.box(k*6-1,76,-9,k*6+1,76,-9,D)
    xq_sash(s,0,69,9,2,7,True)
    # 二层南段三轴窗，中央出平台。北面挑出三券，内墙两侧开门。
    s.box(-12,78,10,12,88,11,S)
    s.box(-12,78,9,12,87,10,A)
    s.box(-12,78,9,12,78,12,Q)
    s.box(-12,88,9,12,88,12,Q)
    for k in PAIR:
        s.box(12*k,79,9,12*k,88,11,K)
        xq_sash(s,k*6,80,11,1,6)
    xq_sash(s,0,79,11,2,7,True)
    for x in (-12,-9,-3,3,9,12):xq_shaft(s,x,79,12,10)
    # 三层南面长方窗，北面宽而矮，外有短栏及花板。
    for k in PAIR:
        u=s.at(0,0,0 if k>0 else 2)
        z=11 if k>0 else 9
        if k>0:
            u.box(-12,89,9,12,96,z,K)
            u.box(-11,90,9,11,95,z-1,A)
        u.box(-12,89,z+1,12,89,z+1,Q)
        for x in (-1,0,1):
            xq_sash(u,x*(6 if k>0 else 7),91,z,1 if k>0 else 2,4 if k>0 else 3)
        for x in ((-12,-9,-3,3,9,12) if k>0 else (-12,-10,-4,4,10,12)):
            xq_shaft(u,x,90,z+1,7)
        u.box(-12,96,z+1,12,96,z+1,Q)


def xq_roof(s):
    # 铜版两面可见四坡、弯起戗脊和短透雕正脊。最上层北槛外留窄看台。
    r=s.at(0,1)
    for step in range(10):
        a=13-step
        c=11-round(11*step/9)
        top=97+round(4*(step/9)**1.8)
        # 分层实心瓦胎，山面和檐下不留悬空斜接。
        r.box(-a,97,-c,a,top,c,R)
    r.box(-13,96,-11,13,96,11,Q)
    for k in PAIR:
        for j in PAIR:
            prev=(13,98,11)
            for step in range(10):
                a=13-step
                c=11-round(11*step/9)
                h=97+round(4*(step/9)**1.8)
                r.box(k*prev[0],prev[1],j*prev[2],k*a,h,j*c,'red_nether_bricks')
                prev=(a,h,c)
            # 先收瓦坡，再压四道戗脊。按铜版两端起卷，脊中较缓。
            for step in range(9):
                a=13-step
                c=11-round(11*step/9)
                h=97+round(4*(step/9)**1.8)
                r.set(k*a,h,j*c,Y)
                r.set(k*a,h+1,j*c,'brick_slab')
                if step in (2,6):
                    r.set(k*a,h+1,j*(c-1),'brick_slab')
                if step<=1:
                    r.set(k*a,h+1,j*c,K)
                    if not step:r.set(k*a,h+2,j*c,CAP)
            r.set(13*k,98,10*j,Y)
            r.set(12*k,98,11*j,Y)
    r.box(-5,101,0,5,101,0,K)
    for k in PAIR:
        r.set(k*5,102,0,C)
        r.set(k*5,103,0,CAP)
        r.set(k*4,102,0,QT)
        r.set(k*3,102,0,'sandstone_wall')
        r.set(k*2,102,0,CAP)
        r.set(k,102,0,Q)
    r.set(0,102,0,BR)
    r.set(0,103,0,C)
    r.set(0,104,0,'cut_sandstone_slab')


def xq_north_lintel152(s):
    # 自北望楼，旧影 756 的两肩抬向花心。石框只增三格，保留原方门与栏下压边。
    for k in PAIR:
        s.set(k,77,24,relief_turn('east' if k==1 else 'west'))
    s.set(0,77,25,'sandstone_wall')


def xq_north(s):
    """朝北局部坐标。图二、985号、奥尔墨北面。台下当中有门，后入三券厅。"""
    for y in (68,78,89):
        s.box(-12,y,10,12,y,15,K if y==68 else Q)
    s.box(-12,69,15,12,77,15,S)
    for j in PAIR:
        s.box(12*j,69,10,12*j,88,15,K)
        s.box(12*j,71,11,12*j,74,13,GL)
        s.col(12*j,71,12,74,BR)
        s.box(12*j,81,11,12*j,85,13,GL)
        s.col(12*j,81,12,85,BR)
        s.box(11*j,77,10,11*j,77,15,Q)
        s.box(11*j,88,10,11*j,88,15,Q)
        s.box(11*j,90,13,11*j,91,14,C)
    s.box(-12,79,15,12,87,15,S)
    s.box(-12,88,14,12,88,16,K)
    s.box(-12,89,14,12,89,16,Q)
    s.box(-11,89,10,11,89,13,K)
    # 楼下外券高于门头，上层外券与门窗分列两进，台上可横过。
    for x in (-8,0,8):
        arch(s,x,69,15,2,7,A,Q)
        arch(s,x,79,15,3,9,A,K,2)
        for k in PAIR:
            s.col(x+3*k,70,15,75,J)
            s.col(x+3*k,80,16,84,J)
            s.set(x+3*k,84,16,C)
            s.col(x+3*k,85,16,86,K)
            s.set(x+2*k,86,16,QT)
            s.set(x+k,87,16,C)
        s.set(x,88,16,C)
        s.set(x,89,16,Q)
        s.box(x-2,90,15,x+2,90,15,F)
        s.box(x-2,91,15,x+2,91,15,CAP)
        s.set(x,90,15,C)
    # 外三券后另有内墙。图64二层中间为实壁，旁门相距约半个明间。
    # 保留外券和门厅净深。两扇向内收，门饰与壁边线脚按内檐推拟。
    for k in PAIR:
        x=6*k
        s.box(x-1,79,9,x+1,84,9,A)
        s.box(x-1,85,9,x+1,85,9,D)
        s.box(x-1,86,9,x+1,86,9,Q)
        s.set(x,86,9,C)
        for j in PAIR:
            s.col(x+j*2,79,9,85,D)
            s.col(x+j*2,80,9,83,GL)
            s.set(x+j*2,84,9,BR)
    for k in PAIR:
        s.col(k*3,79,9,86,K)
        s.set(k*3,85,9,C)
    s.box(-3,79,9,3,79,9,K)
    s.box(-3,86,9,3,86,9,K)
    s.set(0,86,9,C)


    for x in (-12,-4,4,12):
        xq_shaft(s,x,69,16,10)
        xq_shaft(s,x,79,16,10)
        s.col(x,90,15,91,C)
        s.set(x,92,15,CAP)
    for k in PAIR:
        s.box(k*12,90,11,k*12,90,14,F)
        s.box(k*12,91,11,k*12,91,14,CAP)
        # 三组栏片间的收头。
        for x in (3,5,11):
            s.set(k*x,90,15,F)
            s.set(k*x,91,15,CAP)
    # 北厅向内看，照壁背面嵌浅浮雕，旁门通入明间。
    s.box(-3,70,10,3,76,10,K)
    s.box(-2,71,10,2,75,10,S)
    for i in range(-2,3):
        s.set(i,73+abs(i)-2,10,C)
        s.set(i,75-abs(i),10,C)
    s.set(0,73,10,BR)
    for k in PAIR:
        s.box(k*4,69,10,k*4,76,10,J)
        s.set(k*4,75,10,C)
        s.set(k*4,70,10,C)
        s.box(k*5,76,10,k*7,76,10,Q)
        s.set(k*6,76,10,C)
    # 外梯下门洞与内侧暗厅。门扇贴两壁，留出三格。
    s.box(-8,68,16,8,78,23,K)
    s.box(-7,69,16,7,76,21,A)
    s.box(-2,69,21,2,75,23,A)
    s.box(-8,78,16,8,78,23,Q)
    s.box(-4,68,23,4,68,28,Q)
    for k in PAIR:
        s.col(k*2,69,23,75,D)
        for y in (70,74):s.set(k*2,y,23,BR)
        s.box(k*4,70,23,k*7,76,23,Q)
        s.box(k*5,71,23,k*6,75,23,S)
        xq_shaft(s,k*3,69,24,9)
        # 第二幅北池后、外梯之间。浅框和成对卷叶柱头，保留早照所见的中央通门。
        # 仅在原柱与外侧裙板上加出线脚，中央三格不设横挡。
        for u in (4,7):
            s.col(k*u,70,24,75,J if u==7 else K)
            for h in (70,75): s.set(k*u,h,24,C)
        s.box(k*5,70,24,k*6,70,24,QT)
        s.box(k*5,75,24,k*6,75,24,QT+'[type=top]')
        s.box(k*3,69,25,k*7,69,25,'smooth_quartz_stairs[facing=south]')
        s.set(k*3,70,25,K)
        s.set(k*3,71,25,QT)
        s.set(k*3,73,24,C)
        for h in (72,74):s.set(k*3,h,25,'birch_button[face=wall,facing=north]')
        s.set(k*3,75,25,relief_turn('south',True,True))
        s.set(k*3,77,25,C)
        for u in (2,4):
            s.set(k*u,76,25,QT+'[type=top]')
            s.set(k*u,77,25,relief_turn('east' if (u==4)==(k==1) else 'west'))
        s.set(k*3,78,25,CAP)
        s.box(k*8,69,16,k*8,77,22,K)
    s.box(-2,76,24,2,76,24,Q)
    s.set(0,77,24,C)
    xq_north_lintel152(s)
    light(s,0,18,77,2)
    # 北面二，正面两侧各五支瓶形栏芯，两道内方柱夹中段。
    # 正中被高喷遮挡，依两边节奏补足。透栏上槛并入细杆，角头接回原梯侧。
    for x in range(-9,10):
        if abs(x)==9:
            s.set(x,77,23,relief_turn('south',True,True))
            s.set(x,78,23,Q)
        if abs(x) in (3,9):
            s.set(x,79,23,C)
            s.set(x,80,23,J)
            s.set(x,81,23,'sandstone_wall' if abs(x)==9 else CAP)
        else:
            s.set(x,79,23,F)
    # 两对梯段在最外侧同一平台折回。内外跑只由中墙隔开。
    for k in PAIR:
        for i in range(8,28):
            a=min(5,round((i-8)/3))
            x=k*i
            for z in range(16,31):
                h=78-a if z<=22 else 68+a
                if i==8 and z<=22:continue
                s.col(x,68,z,h,S)
                s.set(x,h,z,Q)
                if (i if z>=23 else i+1) in (10,13,16,19,22):
                    west=(k>0)==(z>=23)
                    s.set(x,h,z,'quartz_stairs[facing='+('west' if west else 'east')+']')
                if z in (16,30) or (z==22 and i<22) or i==27:
                    post=i in (8,14,19,22,27)
                    s.set(x,h,z,Q)
                    s.set(x,h+1,z,C if post else F)
                    s.set(x,h+2,z,Q if post else CAP)
                    if post and z==30:s.set(x,h+3,z,QT)
        # 两道嵌地花板，一随坡转，一横向包休息台外侧。
        for i in range(12,28):
            h=min(73,68+round((i-8)/3))
            x=k*i
            s.col(x,68,30,h,K)
            if h>=71:
                s.set(x,69,30,Q)
                s.set(x,h-1,30,Q)
            if h>=72:s.set(x,70,30,C if i%3 else G)
            if h>=73:s.set(x,71,30,S)
        for i in (21,27):s.col(k*i,69,30,73,J)
        s.box(22*k,69,31,26*k,69,31,QT)
        for i in range(22,27):
            s.set(k*i,72,31,QT)
            s.set(k*i,70+(i%2),30,C if i!=24 else G)
        s.path(k*7,27,k*7,37,2)
        s.path(k*7,37,0,37,2)


    xq_north_trim(s)
    xq_north_panels173(s)


def xq_north_panels173(s):
    """北面二。双跑夹壁的尖框、侧窗垂花、三券正面柱顶。由北望南，图左为东。"""
    # 只嵌在原梯墙厚度内。两条斜边向折台收尖，花心靠门，避开上、下跑踏步。
    stone={'|':J, '-':Q, 'o':C, 'v':K, '*':G}
    pattern=('|--',
             '|vo---',
             '|o*vvo---',
             '|voo*vvvo-',
             '|o*vvo---',
             '|vo---',
             '|--')
    for k in PAIR:
        for y,row in enumerate(pattern,70):
            for i,m in enumerate(row,10):
                # 退半格出阴线，背后仍有整石。方位取世界方向，所用台阶的实背朝南。
                block=relief_turn('south',y<73,True) if m=='v' and y!=73 else stone[m]
                s.set(k*i,y,22,block)
        # 两翼各两窗，窗沿下中部垂花，两肩向内收，立柱和回廊仍依旧位。
        for i in (16,21):
            c=k*i
            s.set(c,80,11,C)
            s.set(c,79,11,QT+'[type=top]')
            for d in PAIR:
                s.set(c+d,80,11,relief_turn('east' if d>0 else 'west',True,True))
        # 只取正面可定位的四个柱轴。角后尖饰在铜版中重叠，不从投影推多一排。
        for i in (4,12):
            s.set(k*i,92,15,K)
            s.set(k*i,93,15,'sandstone_wall')
            s.set(k*i,94,15,QT)


def xq_north_trim(s):
    """第二幅从北望南。三道券与后进两方门分层，中央留实壁。"""
    # 阶下先是一道方门。下层内厅的三道过券未见立样，仅在旧券两边倒角。
    for k in PAIR:
        inward='west' if k>0 else 'east'  # 本地正面向北，本地正 x 向西
        s.set(2*k,75,24,relief_turn(inward,True))
        s.set(2*k,76,24,C)
        s.set(2*k,74,23,K)
        s.set(2*k,71,23,K)
        for x in (-8,0,8):
            s.set(x+2*k,74,15,relief_turn(inward,True))
            s.set(x+2*k,75,15,K)
            s.set(x+k,76,15,relief_turn(inward,True))
            s.set(x+3*k,74,14,QT+'[type=top]')
            s.set(x+3*k,75,14,K)
    # 版二三券的起拱点近齐，中券拱心稍高；券冠有左右翻叶与中央竖花。
    for x in (-8,0,8):
        top=87 if x else 88
        for k in PAIR:
            outward='west' if k>0 else 'east'
            u=x+2*k
            s.set(u,85,16,relief_turn(outward,True,True))
            s.set(u,86,16,K)
            s.set(u,86,17,relief_turn(outward,True))
            s.set(u,87,17,QT)
            s.set(x+3*k,85,17,QT+'[type=top]')
            s.set(x+3*k,84,17,'stone_button[face=wall,facing=north]')
            s.set(x+k,top-1,16,relief_turn(outward,True))
            s.set(x+k,top,16,Q)
            s.set(x+k,top,17,relief_turn('east' if k>0 else 'west',True,True))
            s.set(x+k,top+1,17,CAP)
        s.set(x,top,16,C)
        s.set(x,top,17,'chiseled_sandstone')
        s.set(x,top+1,17,C)
        s.set(x,top,18,'stone_button[face=wall,facing=north]')
    for x in (-12,-4,4,12):
        for y in (81,84):
            s.set(x,y,17,'birch_button[face=wall,facing=north]')
        s.set(x,85,17,relief_turn('south',True))
        s.set(x,86,17,K)
        s.set(x,86,18,'stone_button[face=wall,facing=north]')
    # 侧门内框在外券之后，仍沿图64的门心。两旁纹带和门楣压在原厚墙一侧。
    for k in PAIR:
        x=6*k
        for h in PAIR:
            u=x+2*h
            s.set(u,80,9,BR)
            s.set(u,83,9,'gray_stained_glass')
            s.set(u,84,10,K)
            s.set(u,85,10,C)
            s.set(u,86,10,relief_turn('east' if h>0 else 'west'))
            s.set(x+h,85,10,QT+'[type=top]')
            s.set(x+h,86,10,K)
            s.set(x+h,87,10,QT)
        s.set(x,85,10,QT+'[type=top]')
        s.set(x,86,10,C)
        s.set(x,87,10,'chiseled_sandstone')
        s.set(x,86,11,'stone_button[face=wall,facing=north]')
        s.set(k*9,80,10,QT+'[type=top]')
        s.col(k*9,81,10,84,J)
        s.set(k*9,85,10,QT)
    # 北面主喷挡住中下部。只将图上两侧可读的扇筋、边卷置于实壁，保留中线。
    for k in PAIR:
        face='west' if k>0 else 'east'
        s.set(k*3,79,10,G)
        s.col(k*3,80,10,83,K)
        s.set(k*3,80,10,C)
        s.set(k*3,83,10,C)
        s.set(k,81,10,relief_turn(face,True,True))
        s.set(k,82,10,relief_turn(face))
        s.set(k*3,84,10,relief_turn(face,True))
        s.set(k*2,80,9,T)
        s.set(k*2,81,9,T)
        s.set(k,81,9,G)
        s.set(k,82,9,K)
        s.set(k*2,82,10,relief_turn(face,True,True))
        s.set(k*2,83,10,relief_turn(face))
        s.set(k,83,10,relief_turn(face,True))
        s.set(k*2,84,10,C)
        s.set(k*2,84,11,'stone_button[face=wall,facing=north]')
        s.set(k,84,10,K)
        s.set(k,85,10,relief_turn('east' if k>0 else 'west'))
        s.set(k*2,86,9,C)
        s.set(k*2,86,10,CAP)
        s.set(k,86,10,QT+'[type=top]')
    s.set(0,80,10,C)
    s.set(0,81,10,QT)
    s.set(0,81,9,T)
    s.set(0,82,9,Q)
    s.set(0,83,9,T)
    s.set(0,84,10,C)
    s.set(0,85,10,'chiseled_sandstone')
    s.set(0,86,10,Q)
    s.set(0,87,10,QT)


def xq_lodge_trim(t):
    """角楼门脸。图一看前面及转角，图二看北面上层。样985标出三面成双的柱础。"""
    for j in range(4):
        a=t.at(0,0,j)
        face=('south','west','north','east')[j]
        back=('north','east','south','west')[j]
        boss='stone_button[face=wall,facing='+face+']'
        # 两面斜墙上端各见三个轮花。另两面只留旧的浅嵌框。
        if j in (0,3):
            # 让轮花朝南，不在砌缝转角两面各算一次。
            u=1 if j==0 else -1
            for i in (6,8,10):
                t.set(u*i,77,17-i,'stone_button[face=wall,facing=south]')
            for i in (6,10):
                for h in (71,74):
                    t.set(u*i,h,17-i,'birch_button[face=wall,facing=south]')
            t.set(8 if u>0 else -9,72,10 if u>0 else 9,'stone_button[face=wall,facing=south]')
        if j==2:
            # 北面平廊上为直楣。格心上方垂一组卷花，门两侧为竖长的双卷饰。
            for k in PAIR:
                a.set(4*k,85,12,relief_turn('south',True,True))
                a.set(4*k,84,12,boss)
                a.set(4*k,83,12,QT)
                a.set(4*k,82,12,QT+'[type=top]')
                a.set(4*k,81,12,boss)
                a.set(3*k,85,12,K)
                a.set(5*k,85,12,K)
                a.set(2*k,86,12,C)
                a.set(k,87,12,relief_turn('east' if k>0 else 'west'))
                a.set(2*k,84,11,D)
                a.set(2*k,82,11,BR)
                a.set(2*k,83,11,'gray_stained_glass')
            a.set(0,87,12,'chiseled_sandstone')
            a.set(0,87,13,boss)
            continue
        # 每向两组双柱。圆柱立在方墩上，柱头翻卷，下接花叶和束颈。
        for k in PAIR:
            side=('east','south','west','north')[(j+(2 if k<0 else 0))%4]
            inner=('west','north','east','south')[(j+(2 if k<0 else 0))%4]
            for n in (3,5):
                u=k*n
                a.set(u,75,13,C)
                a.set(u,75,14,boss)
                a.set(u,74,13,relief_turn(back,True))
                a.set(u,76,13,QT)
            a.set(k*4,75,12,K)
            a.set(k*4,75,13,QT+'[type=top]')
            a.set(k*4,77,13,boss)
            # 楼上窗下的卷托，前探半级，正中接花。
            a.set(k,78,13,relief_turn(inner,True))
            # 下扇退入洞内。扇底花心、半圆亮子用不同高度的线条表现。
            a.set(k*2,71,10,D)
            a.set(k*2,71,11,boss)
            a.set(k*2,73,10,'gray_stained_glass')
            a.set(k*2,74,11,relief_turn(side,True))
            a.set(k*2,75,11,K)
            a.set(k,74,10,'gray_stained_glass')
            a.set(k,74,11,'dark_oak_stairs[facing='+side+',half=bottom]')
            a.set(k,75,11,GL)
            a.set(k,76,12,relief_turn(side,True))
            a.set(k*2,76,12,QT)
            a.set(k*2,77,12,relief_turn(back))
            a.set(k,77,12,relief_turn(inner))
        a.set(0,74,10,GL)
        a.set(0,74,11,'waxed_cut_copper_slab')
        a.set(0,75,11,'dark_oak_fence')
        a.set(0,76,12,C)
        a.set(0,77,12,'chiseled_sandstone')
        a.set(0,77,13,boss)
        a.set(0,78,13,C)
        if j==0:
            # 版一南口的踏面向外逐级展开。格高仍取原有两次半级，最下级向两边各宽一格。
            for k in PAIR:
                a.set(k*2,69,14,'polished_diorite_slab')
                a.set(k*2,69,13,'smooth_quartz_stairs[facing=north]')
                a.set(k*3,68,14,G)
            for x in (-1,0,1):
                a.set(x,69,13,G)
                a.set(x,69,14,'polished_diorite_slab')
                a.set(x,68,15,G)


def xq_arc_trim(s,k):
    """依样985的四段实墙中线找外壁束柱，不在通行的券内添隔墙。"""
    # 局部坐标为东翼，西翼反向。四处横带取版二北面柱身上四重方套的节奏。
    # 先取相邻两券净口之间的弧长中点，再移到外皮最近一格。
    for u,z,dx,dz in ((43,-1,0,-1),(53,4,0,-1),(62,13,1,0),(67,23,1,0)):
        x=k*u
        f='north' if dz else ('east' if k>0 else 'west')
        for y in range(69,78):
            s.set(x,y,z,G if y==69 else C if y in (70,72,74,76) else J)
        s.set(x+k*dx,69,z+dz,QT)
        for y in (70,72,74,76):
            s.set(x+k*dx,y,z+dz,'stone_button[face=wall,facing='+f+']')
        s.set(x+k*dx,77,z+dz,relief_turn('south' if dz else 'west' if k>0 else 'east',True))
    # 内弧的券顶有小花心，外弧的肩头略挑。各券按自身位置收头，保留原扇形玻璃。
    for inner,centres in ((True,((38,7),(44,9),(51,15),(57,22),(59,28))),
                          (False,((38,-3),(48,1),(57,8),(65,18),(69,28)))):
        for i,(u,z) in enumerate(centres):
            faceX=i>2
            dx=(k if not inner else -k) if faceX else 0
            dz=0 if faceX else (1 if inner else -1)
            face='east' if dx>0 else 'west' if dx<0 else 'south' if dz>0 else 'north'
            back='west' if dx>0 else 'east' if dx<0 else 'north' if dz>0 else 'south'
            x=k*u
            s.set(x,76,z,C)
            s.set(x+dx,76,z+dz,'birch_button[face=wall,facing='+face+']')
            s.set(x+dx,77,z+dz,relief_turn(back,True,True))
    # 两侧廊顶在转角处反复出现高低瓶。沿原栏柱落脚，颈部用半格收束。
    for u,z in ((36,-3),(41,-2),(45,0),(50,2),(56,7),(59,10),(64,16),(66,21),(68,25),(69,30)):
        s.set(u*k,82,z,CAP)


def xq_south(s):
    """图64、986号。二层台阶先横落，第二段往池内收，石栏前再分向两侧。"""
    s.box(-5,68,12,5,78,17,S)
    s.box(-5,78,12,5,78,17,Q)
    s.box(-3,69,12,3,76,16,A)
    arch(s,0,69,17,2,7,A,Q)
    for k in PAIR:
        for z in (13,16):
            s.col(4*k,69,z,76,J)
        for x in (3,5):xq_shaft(s,x*k,69,18,9)
        s.box(4*k,70,18,4*k,76,18,K)
        s.set(4*k,73,18,C)
        for j in (71,75):s.set(4*k,j,18,QT)
    s.box(-2,77,18,2,77,18,K)
    s.set(0,77,18,C)
    # 南面一上跑两端有瓶，明间留透空低栏。从上台近前可俯视池面。
    for i in range(-5,6):
        if abs(i) in (4,5):
            s.col(i,79,17,80,C)
            if abs(i)==5:s.set(i,81,17,QT)
        else:s.set(i,79,17,F if i else K)
    for k in PAIR:
        # 平台两隅瓶，下面作花板。
        urn(s,k*4,81,17,K)
        for i in range(6,16):
            x=k*i
            n=max(0,min(4,(i-4)//2))
            h=78-n
            for z in range(11,17):
                s.col(x,68,z,h,K)
                s.set(x,h,z,Q)
                if i in (7,9,11):
                    s.set(x,h,z,'quartz_stairs[facing='+('west' if k==1 else 'east')+']')
                if z==11 or (z==16 and i<=9) or i==15:
                    s.set(x,h,z,Q)
                    s.set(x,h+1,z,C if i in (6,9,15) else F)
                    s.set(x,h+2,z,Q if i in (6,9,15) else QT)
            if i in (7,8,9):
                s.set(x,71,16,C)
                s.set(x,72,16,S)
        s.box(5*k,78,13,5*k,78,15,'quartz_stairs[facing='+('west' if k==1 else 'east')+']')
        s.box(11*k,74,16,14*k,74,16,'quartz_stairs[facing=north]')
        # 上跑端部下留深凹口，不封住窗心。
        s.box(13*k,69,10,15*k,73,16,A)
        s.col(15*k,69,16,73,J)
        s.col(13*k,69,16,73,J)
        for z in range(17,23):
            mid=13-round(4*((z-16)/6)**1.45)
            # 下平台上皮为 72，转折段从 75 分六个半级落到 72。
            h=74-(z-15)//2
            for i in range(mid-3,mid+4):
                x=k*i
                s.col(x,68,z,h,S)
                s.set(x,h,z,Q)
                if i in (mid-3,mid+3):
                    s.set(x,h+1,z,F if z%3 else C)
                    s.set(x,h+2,z,CAP if z%3 else Q)
                elif z in (18,20):
                    s.set(x,h,z,'quartz_stairs[facing=north]')
            if z==17:s.box(15*k,68,z,16*k,h,z,K)
        # 图64、样985和986的末跑从平台的窄口向庭中张开，外缘略出楼端。
        # 两栏沿脚踏两边折收。石级线不等于可读的踏步实数。
        for i in range(12,29):
            x=k*i
            spread=0 if i<16 else 1 if i==16 else max(0,(i-19)//2)
            back,front=(22,32) if i<16 else (24-spread,31+spread)
            for z in range(back,front+1):
                n=min(6,max(0,(i-15+int(abs(z-27)>=4))//2))
                h=71-n//2
                s.col(x,68,z,h,K)
                s.set(x,h,z,Q if not n%2 else QT)
                if z==back or (z==front and i>=16):
                    pier=i in (12,16,20,24,28)
                    s.set(x,h,z,Q)
                    s.set(x,h+1,z,C if pier else F)
                    s.set(x,h+2,z,Q if pier else QT)
                    if pier:s.set(x,h+3,z,CAP)
            if i in (16,28):
                h=74 if i==16 else 71
                s.set(x,h,front,K)
                s.set(x,h+1,front,'sandstone_wall')
    # 台前弧栏回抱两翼。栏下八股静水向南，落在凹岸以内。
    for x in range(-15,16):
        u=abs(x)
        front=xq_apron(u)
        for z in range(22,front+1):
            if z==22 and u>=12:continue
            s.col(x,68,z,71,K if u!=0 else S)
            s.set(x,71,z,G if (u==10 or z==30) and z<front else Q)
        post=u in (0,4,8,12,15)
        s.set(x,72,front,C if post else F)
        if post:s.set(x,73,front,K)
        if post:s.set(x,74,front,CAP)
        if u in (2,6,9,13):
            s.set(x,70,front,BR)
            spray(s,x,front+1,70,x,front+5,69,1)
    for k in PAIR:
        s.col(3*k,68,21,71,K)
    for z,h in ((19,69),(20,70),(21,71)):
        s.box(-2,68,z,2,h-1,z,K)
        s.box(-2,h,z,2,h,z,'quartz_stairs[facing=south]')


def xq_apron(u):
    return (37,37,37,37,36,36,35,35,34,33,33,33,33,32,32,32)[u]


def xq_fittings(s):
    """卷570第146、147页，陈设种类有据，所在房间、花纹和配色推定。"""
    # 宝座照壁连后墙。收分山花与两扇贴面，不掩左右两门。
    s.box(-3,69,-8,3,76,-8,D)
    for k in PAIR:
        s.col(3*k,69,-7,75,'stripped_dark_oak_log')
        s.col(2*k,72,-7,74,'red_terracotta')
        s.set(2*k,75,-7,K)
        s.set(3*k,74,-7,BR)
        s.set(3*k,76,-7,'dark_oak_slab')
        s.col(k,71,-6,73,PINK)
        s.set(k,74,-6,'waxed_cut_copper_slab')
        s.set(k*2,72,-6,C)
        s.set(k*2,73,-6,'cut_sandstone_slab')
        s.set(3*k,70,-6,D)
        s.set(3*k,71,-6,'dark_oak_slab')
        s.col(k*4,69,-8,75,J)
        for h in (70,75):s.set(k*4,h,-8,C)
        s.box(5*k,76,-8,7*k,76,-8,K)
        s.set(6*k,76,-8,C)
    s.box(-2,76,-7,2,76,-7,K)
    s.set(0,76,-6,C)
    s.set(0,75,-6,BR)
    # 下层两大壁墩前作浅壁框，挂镜与烛台、念珠状玻璃灯互为区别。
    for k in PAIR:
        for z in (-5,5):
            a=s.at(k*8,z,1 if k==1 else 3)
            for j in PAIR:
                a.col(j,71,0,75,'stripped_dark_oak_log')
                a.set(j,75,0,BR)
                a.set(j,70,0,'dark_oak_slab[type=top]')
            a.col(0,71,0,74,'light_gray_stained_glass')
            a.col(0,71,-1,74,'iron_block')
            a.set(0,75,0,C)
            a.set(0,70,0,D)
            a.set(0,69,0,'stripped_spruce_log')
        # 南墙壁面背后嵌铜边镜框，狮座内侧不叠家具。
        a=s.at(k*17,6,2)
        a.box(-2,71,0,2,75,0,D)
        a.box(-1,72,0,1,74,0,'stripped_birch_log')
        for j in PAIR:
            a.set(j,72,0,BR)
            a.set(j,74,0,C)
        a.set(0,73,0,'light_gray_stained_glass')
        a.set(0,75,0,BR)
        # 珠玻璃莲花灯的演绎。长链吊在两侧次间南梁之下。
        u=s.at(18*k,4)
        u.col(0,75,0,77,'chain')
        u.set(0,74,0,BR)
        u.set(0,73,0,O)
        for x,z in ((1,0),(-1,0),(0,1),(0,-1)):
            u.set(x,73,z,'pink_stained_glass')
            u.set(x,74,z,'end_rod[facing=up]')
        u.set(0,72,0,'end_rod[facing=down]')
        # 三层矮桌，侧台的门路都留在正中。
        a=s.at(k*7,6)
        for j in PAIR:a.set(j,90,0,'stripped_spruce_log')
        a.box(-1,91,0,1,91,0,'dark_oak_slab[type=top]')
        a.set(0,92,0,'flower_pot')
    # 扶手顺斜梯连至三层栏内，靠明间一侧不占梯宽。
    for i in range(10):
        z=i-6
        if i in (0,4,9):
            s.col(-6,79,z,79+i,'stripped_spruce_log')
        else:
            s.col(-6,78+i,z,79+i,'spruce_fence')
        s.set(-6,80+i,z,'dark_oak_slab')


def xie_north(s):
    xq_north(s)
    # 986号北池平面。肩部方折，四面出圆瓣，轴端断栏，池心不移。
    # 书载径4.5米，未明内外。样986不作比例尺，取水面净径九格、外缘十一格。
    t=s.at(0,72)
    pts={(x,z) for x in range(-4,5) for z in range(-4,5)
         if max(abs(x),abs(z))<=3 or min(abs(x),abs(z))<=1}
    rim=border(pts)|{(4*i,4*j) for i in PAIR for j in PAIR}
    # 鹅卵石带与圆圈石路。画上圈外另有相间短板，仍接通十字甬路。
    for x in range(-12,13):
        for z in range(-12,13):
            r=round(hypot(x,z))
            if r>12:continue
            a=round(atan2(z,x)*16/pi)
            m='andesite' if r<=6 else (G if r in (7,9) else S)
            if r>=11:m=K if (a+r)%2 else Q
            t.set(x,68,z,m)
    # 资料152页211图2复位的薄出沿、池腰浮雕和中心石座。四角保留方肩。
    pool(t,pts,70,K,True)
    for x,z in sorted(rim):
        u,v=sorted((abs(x),abs(z)))
        t.set(x,69,z,S if u==1 else K)
        t.set(x,70,z,C if u==0 or (u,v)==(3,4) else S)
        t.set(x,71,z,QT)
    for i in range(4):
        a=t.at(0,0,i)
        a.set(0,69,3,'sea_lantern')
        # 四个方肩保留平面，角上以退进的托脚示意。圆瓣中段另出浅浮雕。
        for k in PAIR:
            a.set(k,70,6,'birch_button[face=wall,facing='+('north','east','south','west')[i]+']')
        a.set(4,69,4,relief_turn(('south','west','north','east')[i],True,True))
        a.set(4,70,4,C)
        # 第二幅每一弧三座、二段细杆。悬花用短链概括，四个方向留开口。
        for x,z in ((4,7),(6,6),(7,4)):
            a.set(x,69,z,J)
            a.set(x,70,z,C)
            a.set(x,71,z,'sandstone_wall')
        for x,z in ((5,7),(6,7),(7,6),(7,5)):
            a.set(x,70,z,'iron_bars')
        for x,z in ((5,7),(7,5)):a.set(x,69,z,'chain[axis=y]')
    # 内府铜版二。以池口全宽约1156像素为十一格，三盘宽约300、170、133像素。
    # 整格模型把下盘收至三格，中盘只露四个窄边，顶盘只占一格。
    aged='waxed_weathered_cut_copper'
    dark='waxed_oxidized_copper'
    edge='waxed_exposed_cut_copper'
    t.col(0,70,0,71,G)
    t.set(0,72,0,aged)
    t.set(0,73,0,dark)
    t.set(0,74,0,edge)
    t.set(0,75,0,BR)
    # 文字说四鱼、四塔。落点错开四十五度。水束无真实流动。
    for j,out in enumerate(('south','west','north','east')):
        a=t.at(0,0,j)
        a.set(0,72,-1,'waxed_exposed_cut_copper_stairs[half=top,facing='+out+']')
        a.set(0,73,-1,'waxed_weathered_cut_copper_stairs[facing='+out+']')
        a.set(1,73,-1,'waxed_exposed_cut_copper_slab[type=top]')
        a.set(1,74,-1,'granite_wall')
        for x,y,z in [(0,74,-1),(0,74,-2),(0,73,-2),(0,72,-2),
            (1,75,-1),(2,75,-1),(2,76,-1),(2,76,-2),(2,75,-2),(2,74,-2),
            (2,73,-2),(2,72,-2)]:
            a.set(x,y,z,'light_blue_stained_glass_pane')
        a.set(0,71,-2,'white_stained_glass')
        a.set(2,71,-2,'white_stained_glass')
    t.col(0,76,0,79,JET)


def fish_jet(s):
    # 样985鱼字长座、样986和第一幅前景合读。翻尾向楼，仰口向南。
    # 被移走的原物（571页24）长165、宽90、高87、口宽42厘米，仅校体形。
    # s 仍在池轴，嘴心 (1,51) 与第三路的收头、柱顶和两道回水保持原位。
    s.box(0,68,48,2,68,51,G)
    s.box(1,69,49,1,69,51,K)
    s.set(1,69,48,'sandstone_stairs[half=top,facing=south]')
    s.set(1,70,48,'smooth_sandstone_stairs[facing=south]')
    s.set(1,70,49,'cut_sandstone_slab[type=top]')
    s.set(1,70,50,'sandstone_stairs[facing=south]')
    s.set(1,70,51,'chiseled_sandstone')
    for k in PAIR:
        facing='east' if k>0 else 'west'
        s.set(1+k,69,50,'sandstone_stairs[facing=south]')
        s.set(1+k,70,50,CAP)
        s.set(1+k,69,51,'smooth_sandstone_stairs[half=top,facing='+('west' if k>0 else 'east')+']')
        s.set(1+k,70,51,'polished_blackstone_button[face=wall,facing='+facing+']')
    s.col(1,71,51,92,JET)
    for k in PAIR:
        spray(s,1,51,92,k*12,55,69,3)


def xq_quay(s,k):
    # 南面一临外河栏板，月台以外每边八根方望柱，每段四个长孔。
    # x=9 与 77 仍守住原来两端。柱头有收尖和鼓圆之别，细纹只概括明暗。
    axes=[9+round(68*i/7) for i in range(8)]
    for j,a in enumerate(axes):
        x=a*k
        s.col(x,69,81,70,C)
        s.set(x,71,81,'sandstone_wall' if j in (0,2,4,6) else CAP)
        if not j:continue
        left=axes[j-1]
        slits={left+r for r in (2,4,6,8)}
        for i in range(left+1,a):
            x=i*k
            s.set(x,69,81,A if i in slits else S if i in (left+1,a-1) else 'sandstone_wall')
            s.set(x,70,81,QT)


# 样986分路取数，样985及第一幅校位置。每半池三只长颈禽、一道虾形水嘴、
# 一只岸脚水禽，另有两只卧兽、两座花式喷头。动物名称与逐座对应有异说。
XQ_FOWL=((3,45),(7,44),(11,43))
XQ_PRAWN=(15,48)
XQ_BIRD=(18,66)
XQ_RESTS=((28,44),(28,57))
XQ_CUPS=((11,53),(22,53))
XQ_SPOUT_SEATS=(*XQ_FOWL,XQ_PRAWN,XQ_BIRD,*XQ_RESTS,*XQ_CUPS)


def xq_basin_shape():
    # 样986的北缺口、两耳和朝月台收进的中弧。近似按每半池七段曲边放样。
    # 控制行按格心计，最外一圈另挂石口。岸上凸出的兽座不算池耳半径。
    pts=set()
    for z in range(33,73):
        if z<=36:
            width=16+7*sqrt((z-32)/4)
        elif z<=44:
            width=28-5*sqrt(1-((z-36)/8)**2)
        elif z<57:
            width=28+8*sqrt(1-((z-50.5)/6.5)**2)
        elif z<=66:
            width=28-10*sqrt(1-((66-z)/9)**2)
        else:
            width=(17,16,15,13,10,8)[z-67]
        for i in range(-35,36):
            x=abs(i)
            if x>=width:continue
            if x<16 and z<=xq_apron(x):continue
            if z>=70 and x<6 and z>=round(73-3*sqrt(1-(x/6)**2)):continue
            pts.add((i,z))
    return pts


def xq_wing_basin(s,k):
    # 第一幅两廊之下的圆池，外沿连卵石夹带，中央短座有低垂水帘。
    x,z=k*44,21
    for i in range(-10,11):
        for j in range(-10,11):
            r=hypot(i,j)
            if 6<r<=9.5 and s.get(x+i,69,z+j) in (None,A):
                s.set(x+i,68,z+j,G if r>8.5 else 'diorite')
    pool(s,oval(x,z,6),high=True)
    s.disk(x,68,z,2,G)
    s.set(x,69,z,C)
    s.set(x,70,z,'sea_lantern')
    for u,v in ((1,0),(-1,0),(0,-1),(0,1)):
        s.set(x+u,69,z+v,'smooth_sandstone_stairs[facing='+{(1,0):'west',(-1,0):'east',(0,1):'north',(0,-1):'south'}[u,v]+']')
        s.set(x+u,70,z+v,QT)
    for j in range(8):
        spray(s,x,z,71,x+round(5*cos(j*pi/4)),z+round(5*sin(j*pi/4)),69,2)
    s.col(x,71,z,73,JET)


def xq_potted_tree(t):
    # 前岸高器的方座、鼓节、双卷耳与分层剪树。无从判定釉色花样。
    t.box(-1,68,-1,1,69,1,G)
    t.box(-1,70,-1,1,70,1,Q)
    t.col(0,71,0,75,C)
    for x,z,d in ((1,0,'west'),(-1,0,'east'),(0,1,'north'),(0,-1,'south')):
        t.set(x,71,z,'smooth_sandstone_stairs[facing='+d+']')
        t.set(x,72,z,'cut_sandstone_slab')
        t.set(x,73,z,'smooth_quartz_stairs[half=top,facing='+d+']')
        t.set(x,74,z,C)
        t.set(x,75,z,'smooth_sandstone_slab')
    for k in PAIR:
        t.set(k*2,74,0,'quartz_pillar[axis=z]')
        for j in PAIR:
            t.set(k*2,74,j,'stone_button[face=wall,facing='+('south' if j>0 else 'north')+']')
        t.set(k*2,75,0,'smooth_quartz_stairs[facing='+('west' if k>0 else 'east')+']')
    t.col(0,76,0,80,'spruce_fence')
    for h in (77,79):
        t.box(-1,h,0,1,h,0,L)
        t.box(0,h,-1,0,h,1,L)
    t.set(0,81,0,L)


def xq_quay_figure(s,k,x,z,kind):
    # 池耳两端各卧一兽，南折口卧禽。铜版能辨伏身、仰首和向池内的细水线。
    t=s.at(k*x,z,1 if k==1 else 3)
    front='west' if k==1 else 'east'
    back='east' if k==1 else 'west'
    t.box(-1,68,-1,1,68,1,G)
    t.box(-1,69,-1,1,69,1,C)
    t.box(-1,70,-1,1,70,1,'smooth_quartz_slab[type=top]')
    t.box(0,70,-1,0,70,1,Q)
    bronze='waxed_weathered_cut_copper'
    t.box(0,71,-1,0,71,1,bronze)
    t.set(0,72,1,BR)
    for j in PAIR:
        t.set(j,71,0,'waxed_weathered_cut_copper_stairs[facing='+back+']')
        t.set(j,71,1,'waxed_exposed_cut_copper_slab')
    if kind=='bird':
        for j in PAIR:
            d=('south' if j*k>0 else 'north')
            t.set(j,72,1,'polished_blackstone_button[face=wall,facing='+d+']')
        t.set(0,72,-1,'waxed_weathered_cut_copper_stairs[facing='+back+']')
        t.set(0,72,2,'cut_sandstone_slab')
    else:
        t.set(0,72,2,'waxed_exposed_cut_copper_slab')
        for j in PAIR:
            t.set(j,72,1,'waxed_weathered_cut_copper_slab[type=top]' if kind=='short' else 'prismarine_wall')
        t.set(0,73,1,'waxed_weathered_cut_copper_slab' if kind=='short' else 'waxed_exposed_cut_copper_slab')
    # 卧兽及岸脚水禽向内，折口禽的水线偏北，落在南瓣水中。
    dx,dz=(12,6) if kind=='short' else (13,-1) if kind=='horn' else (11,-5)
    spray(s,(x-3)*k,z,72,(x-dx)*k,z+dz,69,2)


def xq_main_pool(s):
    # 样985、986与第一幅。夹带在外，水池边只起半格石口，中央视线不设栏。
    pts=xq_basin_shape()
    band=pts.copy()
    for distance in range(1,6):
        ring=border(band)
        for x,z in sorted(ring):
            if z>76 or z<23:continue
            s.set(x,68,z,(Q,K,K,'diorite',G)[distance-1])
        band.update(ring)
    pool(s,pts,high=True)
    for k in PAIR:
        xq_potted_tree(s.at(13*k,70))
        for (x,z),kind in zip((*XQ_RESTS,XQ_BIRD),('short','horn','bird')):
            xq_quay_figure(s,k,x,z,kind)
        # 小口六禽分作两列各三只，向背和翅膀用铜阶概括。水线向北，与台前短弧相对。
        for n,(x,z) in enumerate(XQ_FOWL):
            t=s.at(x*k,z)
            t.box(0,68,-1,0,68,1,G)
            t.box(0,69,-1,0,69,1,BR)
            t.set(0,70,1,'waxed_exposed_cut_copper_stairs[facing=south]')
            t.col(0,70,-1,71,'prismarine_wall')
            t.set(0,72,-1,'waxed_weathered_cut_copper')
            for j in PAIR:
                d='west' if j<0 else 'east'
                t.set(j,72,-1,'polished_blackstone_button[face=wall,facing='+d+']')
            t.set(0,72,-2,'waxed_exposed_cut_copper_slab')
            for j in PAIR:
                t.set(j,69,0,'waxed_weathered_cut_copper_stairs[facing=south]')
                t.set(j,70,0,'waxed_weathered_cut_copper_slab')
            spray(t,0,-3,72,k,-7-n,69,2+n)
        # 东西各一虾形曲背，与花盆座分开。螯、触须只示大形。
        x,z=XQ_PRAWN
        t=s.at(k*x,z)
        t.box(0,68,-1,0,68,1,G)
        t.box(0,69,-1,0,69,1,BR)
        t.set(0,70,0,'waxed_weathered_cut_copper')
        t.set(0,70,-1,'waxed_exposed_cut_copper_stairs[facing=south]')
        t.set(0,71,-1,'waxed_weathered_cut_copper_slab')
        for j in PAIR:
            t.set(j,69,-1,'waxed_weathered_cut_copper_stairs[facing=north]')
            t.col(j,70,-1,71,'prismarine_wall')
        spray(t,0,-2,71,k*2,-10,69,3)
        for i,(x,z) in enumerate(XQ_CUPS):
            t=s.at(x*k,z)
            t.box(-1,68,-1,1,68,1,G)
            t.set(0,69,0,C)
            t.set(0,70,0,BR)
            t.set(0,71,0,'waxed_cut_copper' if i else 'waxed_weathered_cut_copper')
            for u,v,d in ((1,0,'west'),(-1,0,'east'),(0,1,'north'),(0,-1,'south')):
                t.set(u,70,v,'quartz_stairs[half=top,facing='+d+']')
                t.set(u,71,v,'cut_sandstone_slab' if i else 'prismarine_brick_slab')
            # 外盆水柱高，内盆垂到池心附近，避开石鱼回水。
            spray(t,0,0,72,-k*5 if i else -k*4,3 if i else 5,69,5 if i else 2)
            if i:t.col(0,72,0,79,JET)
        # 第一幅前景有出水的石簇，块数和岩性不详。留开正中翻尾鱼视线。
        for x,z,h in ((5,62,2),(9,64,1),(14,60,2),(22,59,2),(27,51,1)):
            t=s.at(x*k,z)
            t.box(-1,68,0,1,68,0,G)
            t.col(0,69,0,68+h,'andesite')
            t.set(0,69+h,0,'andesite_slab')
            for j in PAIR:
                t.set(j,69,0,'polished_andesite_stairs[facing='+('west' if j>0 else 'east')+']')
    fish_jet(s)


def xie_stonework(s):
    # 第一幅的门前石狮及壁龛。《乾隆御品圆明园》图215至218可辨鬃毛与背饰。
    for k in PAIR:
        a=s.at(k*5,21)
        a.box(-1,68,-1,1,69,1,G)
        a.box(-1,70,-1,1,70,1,Q)
        a.box(-1,71,-1,1,72,0,T)
        a.col(0,72,0,74,Q)
        a.set(0,72,-1,C)
        a.set(0,73,-1,K)
        a.set(0,74,1,Q)
        a.set(0,73,1,'polished_diorite_slab[type=top]')
        for j in PAIR:
            a.set(j,71,1,'smooth_quartz_slab')
            a.set(j,72,1,'quartz_stairs[facing=north]')
            a.col(j,73,0,74,C)
            a.set(j,74,1,'stone_button[face=wall,facing=south]')
            a.set(j,75,0,QT)
        a.set(0,75,0,'smooth_quartz_slab')


def xie_instruments(s):
    # 卷570第146—147页。座后照壁置于下层北壁两门之间。
    s.box(-1,69,-7,1,75,-7,D)
    for k in PAIR:
        s.col(k,70,-7,74,'red_terracotta')
        s.set(k,75,-7,BR)
        s.col(k*2,69,-6,70,D)
        s.set(k*2,71,-6,'waxed_cut_copper_slab')
        # 内向壁凳，兼留两侧进门绕座的空当。
        for x in (12,19):
            a=s.at(k*x,7)
            for j in PAIR: a.set(j,69,0,C)
            a.box(-2,70,0,2,70,0,QT)
    s.set(0,74,-7,AU)
    s.box(-1,69,-6,1,69,-4,'stripped_spruce_log')
    s.box(-1,70,-6,1,70,-6,D)
    s.box(-1,70,-5,1,70,-4,'yellow_carpet')
    for k in PAIR:
        s.box(2*k,69,-5,2*k,70,-4,'stripped_dark_oak_log')
        s.set(2*k,71,-4,BR)
    # 二楼西间，几上陈设小型西洋船模。尺度与帆装仅为辨识。
    a=s.at(-17,-5)
    for k in PAIR:
        a.box(k*3,79,-1,k*3,80,1,D)
        a.box(k*4,81,0,k*5,81,0,'spruce_slab[type=top]')
    a.box(-5,80,-1,5,80,1,'stripped_dark_oak_log')
    a.box(-3,81,0,4,81,0,'spruce_planks')
    a.box(-4,82,0,5,82,0,'dark_oak_slab')
    for x,h in ((-3,86),(0,87),(3,86)):
        a.col(x,82,0,h,'oak_fence')
        for y in range(83,h):
            a.set(x+1,y,0,'white_wool' if y<h-1 else 'birch_slab')
            if y<h-1: a.set(x-1,y,0,'white_terracotta')
        a.set(x,h,0,'red_wool')
    # 东间用双环、轴心球和木座表现天体仪。
    a=s.at(16,-5)
    a.box(-3,79,-1,3,79,1,D)
    a.box(-2,80,-1,2,80,1,'stripped_spruce_log')
    a.col(0,81,0,85,BR)
    for x in range(-3,4):
        for y in range(-3,4):
            if 2.45<=hypot(x,y)<=3.64:
                a.set(x,84+y,0,BR if x*y else AU)
                a.set(0,84+y,x,'waxed_weathered_copper')
    a.box(-1,83,0,1,85,0,'blue_glazed_terracotta')
    a.set(0,84,1,H)
    a.set(0,84,-1,H)
    # 上层两侧镜灯和首层挂钟，挂在窗间墙。钟盘不运行。
    for k in PAIR:
        a=s.at(22*k,-6)
        a.col(0,79,0,82,'stripped_spruce_log')
        a.set(0,83,0,BR)
        a.set(0,84,0,'light_gray_stained_glass')
        a.set(0,85,0,O)
        a.set(0,86,0,'waxed_cut_copper_slab')
        for i in PAIR:
            a.set(i,83,0,BR)
            a.set(i,84,0,'end_rod[facing=up]')
    a=s.at(18,-6)
    a.box(-1,71,-1,1,76,0,D)
    a.box(-1,74,1,1,76,1,K)
    a.set(0,75,1,C)
    a.set(0,75,2,'stone_button[face=wall,facing=south]')
    a.set(0,73,1,'chain')
    a.set(0,72,1,BR)


def xie_feeder(s):
    # 第四幅、图47、986号。西沟在十字转折后收向进水口。
    # Z=559 以北沿用原水，Z=560..583 明沟只用总装静水，墙下三孔仍按原口。
    for j in range(24):
        z=j-28
        x=round(7*(1-j/23)**2)
        w=4+int(j>15)
        a=x-w+int(j<7)
        c=x+w
        s.b.water(*s.pos(a,z),*s.pos(c,z))
        # 横沟自然底续到北口前，泥砾随弯道收放。保留侧壁和三孔石槛原高。
        for u in range(a,c+1):
            edge=min(u-a,c-u)
            grain=(u*17+j*13+u*j*3)%23
            if edge==0 or j>=21+grain%3:
                bed='andesite' if grain<8 else 'tuff'
            elif edge==1 and grain<14:
                bed='stone' if grain<6 else 'gravel'
            elif u-x<1.5*sin(j*.52)+.55*sin(j*.9) and grain>3:
                bed='clay'
            else:
                bed='gravel' if grain<16 else 'dirt'
            s.set(u,64,z,bed)
        for k,brow in ((-1,a-1),(1,c+1)):
            h=67 if (j+k)%5 in (1,2) else 68
            if j in (0,23): h=68
            s.col(brow,64,z,h,G if j%4==0 else 'andesite')
            if h==67:
                s.set(brow,68,z,'andesite_slab')
            elif j%3==0:
                s.set(brow,68,z,'cobblestone')
            s.col(brow+k,65,z,67,'dirt')
            s.set(brow+k,68,z,'grass_block')
    # 第四、五幅互校。小桥北岸条石上抵卵石路，临水两帮向板下收窄。
    # 北面以七格压边，过肩收五格，板仍三格。端石取半高，不在沟中加墩。
    for i in range(-3,4):
        u=25+i
        s.set(u,68,-39,'smooth_stone' if abs(i) in (1,2) else G)
        s.set(u,66,-37,'andesite' if abs(i)==3 else 'stone_bricks')
        if abs(i)!=1:  # 留两条顺桥木梁。
            s.set(u,67,-37,G if abs(i)<3 else 'tuff')
        if abs(i)==2:
            s.set(u,68,-37,'smooth_stone_slab')
    # 图五条石两侧转入不等高的散石，以原岸起伏为准，避开东边的坡脚。
    for i in (-6,-5,-4,4,5,6,7):
        s.set(25+i,66,-37,'tuff' if i in (-6,4,5) else 'stone')
        if i not in (-6,5):
            s.set(25+i,67,-37,'mossy_cobblestone' if i in (-5,6) else 'andesite')
    # 画面西侧过横沟的小板桥，无栏、两端石肩。桥未在原总装出现。
    for z in (-38,-27):
        s.box(22,61,z,28,68,z,G)
        s.box(22,68,z,28,68,z,Q)
    for x in (24,26):
        s.box(x,67,-37,x,67,-28,'stripped_spruce_log[axis=z]')
    s.box(24,68,-37,26,68,-28,'spruce_planks')
    # 图47、图69可见此处过横沟；原三格板与石肩不动。石肩南正中有一格高差，
    # 以两组对向半阶顺接低岸路；材质与进退是游戏尺度的通行处理。
    assert s.pos(25,-27)==(3449,561)
    for u in range(24,27):
        s.set(u,68,-26,'andesite')
        for v in range(-25,-21):
            s.set(u,67,v,'gravel'if v in (-24,-23) and u!=25 else 'andesite')
            s.set(u,68,v,'air')
        s.set(u,68,-25,'stone_brick_stairs[facing=north]')
        s.set(u,68,-22,'stone_brick_stairs[facing=south]')
        s.set(u,68,-21,'andesite')


def xie_intake(s):
    # 986号图进水口在水车房北。三孔、明槽仅表现进水一端，水面低于院坪。
    wall(s,-12,0,11,0)
    wall(s,-12,0,-12,212)
    # 旧钟门位置恢复为连续花墙，南端收在南池驳岸。
    # 西墙靠近蓄水楼的一段不叠装花板。
    for z in (*range(10,21,10),*range(88,209,10)):
        s.col(-11,69,z,75,J)
        for x in (-4,4):
            s.col(-11,71,z+x,73,K)
        for y in (70,74):
            s.box(-11,y,z-3,-11,y,z+3,K)
        for i in (-1,0,1):
            s.set(-11,72+i,z,C)
            s.set(-11,72,z+i,C)
    # 岸脚止于三孔前池两侧，留出迎水的北口。
    xie_feeder(s)
    s.b.water(*s.pos(-5,-4),*s.pos(5,18))
    # 栅下末排在中轴给 xie_lift 的实心接管让一格。样986只证来水方位，
    # 入口埋深和材质推拟。管端与岸石同为满块，明水仍止于栅前。
    mouth=s.get(0,65,19)
    s.box(-7,64,-4,7,68,19,G)
    if mouth=='waxed_weathered_cut_copper':
        s.set(0,65,19,mouth)
    for z in range(-4,19):
        w=5 if z<7 else 4
        if z>13: w=3
        for x in range(-w,w+1):
            if abs(z)<=1 and x in (-2,2): continue
            s.set(x,65,z,W)
            s.col(x,66,z,68 if abs(z)>1 else 67,A)
        if abs(z)>1:
            for k in PAIR: s.set(k*(w+1),68,z,K)
    for k in PAIR:
        s.box(6*k,65,-1,7*k,68,1,G)
        for j in (-6,-2,2,6):
            s.col(j,65,k,68,G)
            s.set(j,69,k,C)
        s.box(-6,68,k,6,68,k,Q)
        for j in (-4,0,4): s.set(j,68,k,C)
        s.box(k*4,68,15,k*6,68,19,K)
        rail(s,k*4,15,k*4,18,69)
    # 第四幅北口墙脚。浅框宽于三孔，眉石略出，两端压住岸肩。
    # 门外见杆而不能由斜视遮挡确定全数，孔宽与水面沿旧。
    s.box(-7,69,0,7,69,0,Q)
    s.box(-6,69,0,6,69,0,K)
    s.box(-7,70,0,7,70,0,Q)
    for k in PAIR:
        s.set(k*2,69,-1,A)
        s.set(k*7,69,-1,relief_turn('south',False,True))
    s.box(-6,68,-2,6,68,-2,QT+'[type=top]')
    # 第四幅及故宫Y014图03。两墩上口平直、下部向迎水面收尖，后方才是竖栅。
    # 只在既有墩轴分方帽和窄脚，水面格不动。中孔能辨四杆，边孔受遮，
    # 本图每孔净宽三格，三列直链只表栅距，不按可见杆数添排或挪墩。
    for x in (-2,2):
        s.set(x,66,-1,'diorite_wall')
        s.set(x,67,-1,G)
    for m in (-4,0,4):
        s.box(m-1,66,0,m+1,67,0,'chain[axis=y]')
    s.box(-3,68,19,3,68,20,K)
    for x in range(-3,4):
        s.set(x,67,19,'iron_bars')
        s.set(x,66,19,'iron_bars')


def line_clock(b):
    # 五空闸东面的石刻门饰。石墙不断开，实心双扇见资料152页208图2、4。
    # 避开墙檐 x3401 y77，所有石饰止在闸面以上，不接五孔与临水栏。
    s=Site(b,3401,852,3)
    s.box(-12,73,0,12,76,0,K)
    s.box(-12,78,0,12,79,0,S)
    s.box(-12,73,1,12,79,1,S)
    s.box(-12,73,1,12,73,2,G)
    s.box(-12,79,1,12,79,2,Q)
    s.box(-6,80,0,6,82,1,K)
    s.box(-4,83,0,4,84,1,S)
    s.box(-3,85,0,3,88,1,K)
    s.box(-2,89,1,2,89,1,S)

    # 第一幅左缘的扇楣由内向外逐道抬起。深色只表现石扇阴刻，门后无洞。
    s.box(-2,74,2,2,77,2,'polished_andesite')
    s.col(0,74,3,77,K)
    s.box(-2,78,2,2,78,2,K)
    s.box(-2,79,2,2,80,2,G)
    s.set(0,79,2,C)
    s.set(0,80,2,K)
    s.set(0,81,2,Q)
    s.set(0,81,3,C)
    for k in PAIR:
        side='north' if k==1 else 'south'
        inner='south' if k==1 else 'north'
        for h in (74,77): s.set(k,h,2,'stone_bricks')
        for h in (75,76): s.set(k,h,2,'chiseled_stone_bricks')
        s.col(2*k,74,2,77,G)
        s.box(k,78,3,2*k,78,3,QT+'[type=top]')
        s.set(k,79,2,relief_turn(inner))
        s.set(k,80,2,relief_turn(side,True,True))
        s.set(2*k,79,2,relief_turn(side,True))
        s.set(2*k,80,2,Q)
        s.set(k,81,2,Q)
        s.set(k,81,3,relief_turn(inner))
        s.set(2*k,80,3,relief_turn(inner))
        s.col(3*k,74,2,80,Q)
        s.set(3*k,78,3,QT)
        s.set(3*k,79,3,relief_turn(inner))
        s.set(3*k,81,2,relief_turn(inner,False,True))
        s.col(4*k,74,2,80,K)
        s.col(5*k,74,2,80,J)
        # 成对壁柱露出纵槽，柱头上方是花心方板和逐级收窄的卷肩。
        for u in (4,5):
            s.set(k*u,74,3,C)
            s.col(k*u,75,3,78,'diorite_wall' if u==4 else 'sandstone_wall')
            s.set(k*u,79,3,C)
        s.box(4*k,80,3,6*k,80,3,QT+'[type=top]')
        s.box(4*k,81,2,6*k,81,2,J)
        # 第一幅侧柱头上，花心居两道竖槽之间。近侧有据，另一侧对应。
        s.set(5*k,81,3,C)
        for u in (4,6):
            s.set(u*k,81,3,'diorite_wall')
        s.set(5*k,81,4,'birch_button[face=wall,facing=east]')
        s.box(4*k,82,2,6*k,82,3,Q)
        s.set(6*k,83,2,K)
        s.set(5*k,83,2,C)
        s.set(4*k,83,2,K)
        s.set(4*k,84,2,C)
        s.set(5*k,84,2,relief_turn(inner,False,True))
        s.set(4*k,85,1,Q)
        s.set(5*k,85,2,relief_turn(inner,True,True))
        s.set(5*k,85,1,relief_turn(inner))
        # 第一幅。高瓶在盘上缘之上，低瓶约在盘上半部。轮廓按同一侧
        # 三个顶点相对盘心的升幅落格。盖、腹、足分别收分，给两瓶留透隙。
        s.set(5*k,86,1,C)
        s.set(5*k,86,2,QT+'[type=top]')
        s.set(5*k,87,1,Q)
        s.set(5*k,87,2,relief_turn(inner,True))
        s.set(5*k,88,2,C)
        s.set(6*k,88,2,relief_turn(inner,True))
        s.set(6*k,84,2,C)
        s.set(7*k,83,2,relief_turn(inner))
        s.set(7*k,84,2,relief_turn(inner,True))
        s.set(7*k,85,2,C)
        s.set(6*k,85,2,K)
        s.set(6*k,86,2,relief_turn(side,False,True))
        s.set(7*k,82,2,relief_turn(inner,True))
        for u,h in ((7,86),(5,89)):
            s.set(u*k,h,2,'sandstone_wall')
            s.set(u*k,h+1,2,K)
            s.set(u*k,h+2,2,'sandstone_wall')
        # 两翼各一块大卷叶板。三面收头，居中较高。纹样以分层轮廓示意。
        for u in (6,12):
            s.col(k*u,74,2,78,J)
            s.set(k*u,74,2,C)
            s.set(k*u,78,2,C)
        for u in range(7,12):
            a=abs(u-9)
            for h in (74,78):
                s.set(k*u,h,2,C if a==0 else K if a==1 else S)
            for h in (75,77):
                if a==1:s.set(k*u,h,2,C)
                if a==2:s.set(k*u,h,2,relief_turn(side if u<9 else inner,h==77,True))
            if a==2:s.set(k*u,76,2,J)
            if not a:s.set(k*u,76,2,C)
            s.set(k*u,80,1,relief_turn(side if u<9 else inner) if a else Q)
        s.set(k*9,81,1,C)
        s.set(k*9,82,1,'sandstone_wall')
        s.set(k*9,83,1,CAP)
        for u in (7,11):s.set(k*u,81,1,CAP)
    # 同页图2连续横板与第一幅最左缘。只做贴近大卷叶板的两段。
    # z880 以南墙线已有转折，收在直身内，避免把残照中余板全摊到这里。
    for k in PAIR:
        for u in range(13,28):
            s.col(k*u,73,0,76,K)
            s.set(k*u,78,0,S)
            s.col(k*u,73,1,78,S)
            s.set(k*u,73,1,G)
            s.set(k*u,78,1,Q)
            s.set(k*u,79,1,QT)
        for st in (16,23):
            for dx in range(-3,4):
                u=k*(st+dx)
                a=abs(dx)
                if a==3:
                    s.col(u,74,2,77,J)
                    for h in (74,77):s.set(u,h,2,C)
                if a in (1,2):
                    s.set(u,74,2,CAP+'[type=top]')
                    s.set(u,77,2,CAP)
                if a==2:
                    s.set(u,75,2,relief_turn('south' if dx*k>0 else 'north',False,True))
                    s.set(u,76,2,relief_turn('south' if dx*k>0 else 'north',True,True))
                if a==0:
                    s.set(u,74,2,C)
                    s.set(u,77,2,C)
                    s.set(u,75,2,QT)
                    s.set(u,76,2,QT+'[type=top]')
        s.col(k*27,74,1,77,J)
    # 第一幅可读刻度而不能据残照校时。缩小内盘，外缘加第二道石圈。
    # 十二枚短刻替代罗马数字。照第一幅纵向中饰，不把后出线法桥绘图的斜针当作原刻时分。
    for x in range(-4,5):
        for d in range(-4,5):
            r=hypot(x,d)
            if r>4.49:continue
            s.set(x,86+d,2,Q if r<=3.72 else K)
            if 3.72<r:s.set(x,86+d,3,BR if r<4.05 else S)
    for k in PAIR:
        for i in (-2,0,2):
            for x,h in ((3*k,i),(i,k*3)):
                s.set(x,86+h,3,'polished_blackstone_button[face=wall,facing=east]')
    s.col(0,87,3,88,'dark_oak_fence')
    s.col(0,84,3,85,'chain[axis=y]')
    s.set(0,86,3,BR)
    s.set(0,86,4,'dark_oak_button[face=wall,facing=east]')
    s.set(0,82,3,C)
    s.set(0,91,2,C)
    # 盘顶见承台与收尖的簇状饰，叶瓣数量和题材不定。
    for k in PAIR:
        s.set(k,91,2,relief_turn('south' if k>0 else 'north'))
    s.set(0,92,2,K)
    s.set(0,93,2,'sandstone_wall')


def maze_inlet(b):
    # 蕊珠宫北一空由总装锁定水面。阵外西墙只在两侧落脚，七格宽通到西沟。
    s=Site(b,3424,388)
    for k in PAIR:
        s.box(-1,61,k*4,1,68,k*5,G)
        s.box(-1,69,k*4,1,69,k*5,Q)
        s.col(k,70,-4,75,J)
        s.col(k,70,4,75,J)
        s.set(k,75,-4,C)
        s.set(k,75,4,C)
    s.box(-1,69,-3,1,69,3,G)
    s.set(1,69,0,C)
    s.set(-1,69,0,C)


def xie_north_rockeries(b):
    """谐奇趣北庭。图47定两翼，图91校西脊与东坡来向，第二、三、六幅分土石与树。"""
    # 相对北水法中轴向外量。西脊在楼后渐高，东侧留出贴墙曲径。
    # 元组依次为离轴、纵坐标、两向半径、峰高、随南向偏移率。各峰形高低均推拟。
    for k in (-1,1):
        if k<0:
            spurs=((44,674,5,8,4,.33),(51,682,6,11,7,.26),
                   (50,690,13,10,10,.48),(57,697,14,16,15,.42),
                   (62,709,10,12,10,.35),(66,716,6,8,6,.48))
            trees=((45,688,10,-1),(53,693,13,1),(61,695,9,-1),
                   (51,700,10,-1),(63,706,12,1),(66,715,8,-1))
        else:
            spurs=((58,672,6,8,5,-.14),(52,681,5,10,7,-.22),
                   (63,684,7,9,7,-.23),(53,691,14,12,11,-.19),
                   (58,700,12,14,13,.12),(45,700,8,9,7,.48),
                   (59,712,11,10,8,.45))
            trees=((64,686,9,-1),(53,689,11,-1),(47,695,13,1),
                   (61,698,10,1),(55,705,12,-1),(63,711,9,1))
        ground={}
        for i in range(37,74):
            x=3500+k*i
            for z in range(665,725):
                # 两列剪树和座脚外保留空隙。弧廊下保留原有一圈散水。
                clearance=min(hypot(i-u,z-v)-4 for u,v in
                    ((36,670),(51 if k<0 else 49,670),(45,680),(58,680),(54,663)))
                if clearance<=0 or (z>716 and i<42+(z-716)*2):
                    continue
                # 东廊外留路，北脚渐低，绕开东侧剪树根部。
                if k>0:
                    clearance=min(clearance,hypot(max(0,70-i),z-684)-1.5,
                                  hypot(max(0,58-i),z-680)-1.8)
                if clearance<=0:
                    continue
                u=i+.63*sin(z*.81)+.54*sin((z-i)*.53)
                v=z+.74*cos(i*.68)
                peak=max(h*(1-((u-a-r*(v-c))/w)**2-((v-c)/d)**2)
                         for a,c,w,d,h,r in spurs)
                if peak<=0:
                    continue
                h=max(1,round(peak+.67*sin(.9*i+.47*z)+.51*cos(z*.63)))
                # 前缘露出带斜理的层石，后坡缓收。树穴以土收顶。
                yr=68+min(h,1+int(1.35*clearance))
                ground[i,z]=yr
                face=sin(.57*i-.35*z)+.38*cos(.94*z+.59*i)
                crag=i<49+4*sin(.52*z) or (face>.52 and i<64) or z<683
                soil=any((a-i)**2+(c-z)**2<=2 for a,c,_,_ in trees)
                for y in range(69,yr+1):
                    band=(y+(i+2*z)//6+(i-z)//8)%8
                    if y<yr-3 or crag:
                        m=('tuff' if band in (0,1) else 'andesite' if band<5 else 'stone')
                        if y==yr and face<-.75:
                            m='mossy_cobblestone'
                    else:
                        m='dirt'
                    if y==yr and (soil or not crag):
                        m='grass_block' if face<-.18 or soil else 'moss_block'
                    b.set(x,y,z,m)
                # 石隙留苔与蕨，较平的石肩间用半高浮石过渡。
                if not soil and b.get(x,yr+1,z) in (None,A) and (5*i+3*z+i*z)%13 in (1,5):
                    if m in ('grass_block','moss_block'):
                        b.set(x,yr+1,z,'fern')
                    elif h<6:
                        b.set(x,yr+1,z,'andesite_slab')
        # 阴面窄隙与挑石沿坡错开，挑口下仍有承脚，不以独柱代坡。
        for a,c in ((43,690),(49,697),(55,705),(60,714)) if k<0 else ((44,689),(43,699),(50,705),(57,713)):
            for z in range(c-1,c+3):
                edge=next((i for i in range(a-6,a+5) if ground.get((i,z),68)>=73),None)
                if edge is None:
                    continue
                y=ground[edge,z]-(z-c)%2
                for j in range(1,4 if z in (c,c+1) else 3):
                    i=edge-j
                    level=ground.get((i,z),68)
                    if level>=y or i<36:
                        break
                    x=3500+k*i
                    if j==1 or z==c+2:
                        b.fill(x,level+1,z,x,y,z,'andesite')
                    b.set(x,y,z,'tuff' if j<3 else 'andesite')
                    b.set(x,y+1,z,'stone' if j==1 else 'andesite_slab')
        # 斜出树干，分枝作前后两层。冠顶起伏、树种与株数从画意。
        for i,z,h,d in trees:
            t=Site(b,3500+k*i,z)
            y=ground[i,z]
            top=y+h
            for off in (1,-1):
                level=ground.get((i+off,z),68)
                if abs(level-y)<=1:
                    b.set(3500+k*(i+off),level,z,'rooted_dirt')
            t.col(0,y+1,0,top-4,'oak_log')
            for u,v,q in ((d,0,top+1),(-3*d,k,top-2),(2*d,-3*k,top-3)):
                y0=min(top-4,q-3)
                t.line(0,y0,0,u,y0,0,'oak_log[axis=x]')
                if v:
                    t.line(u,y0,0,u,y0,v,'oak_log[axis=z]')
                t.col(u,y0,v,q,'oak_log')
                for dx in range(-4,5):
                    for dz in range(-4,5):
                        for j in range(-2,4):
                            if 3*dx*dx+3*dz*dz+5*j*j>34+(i+dx*7+dz*3+j)%13:
                                continue
                            if t.get(u+dx,q+j,v+dz) in (None,A):
                                t.set(u+dx,q+j,v+dz,'oak_leaves[persistent=true]' if d<0 else 'azalea_leaves[persistent=true]')


def xie_garden(s):
    # 图47和故宫986号图以北水法为十字中心。道路先做底，池腰与四道断栏另作。
    for x in range(-65,36):
        for z in range(-56,35):
            d=hypot(x,z)
            if d<18.5:
                # 第二幅：贴近高池的数道石板，分向错缝。
                r=round(d)
                a=atan2(z,x)*16/pi
                mat=G if 12<=r<=18 and (r+int(a+16))%3==0 else (Q if r%2 else S)
            elif d<23.5 and min(abs(x),abs(z))>3:
                mat='andesite' if d>=22.5 else S
            elif min(abs(z),abs(x))<=5 and (x<33 or abs(z)<=3):
                u,v=(x,z) if abs(x)>abs(z) else (z,x)
                mat=Q if abs(v)==5 or v==0 or u%4==0 else K
                if abs(v)==4: mat='andesite'
            else:
                continue
            s.set(x,68,z,mat)
    # 第三幅：西楼阶前弧形铺地。
    for x in range(-65,-55):
        for z in range(-12,13):
            r=hypot(x+66,.85*z)
            if r<=10.5:
                s.set(x,68,z,Q if round(r) in (4,8,10) else K)
    # 西北象限最深；东侧退让库院和鸟笼，南面让出北阶与两侧折梯。
    # 图47只计行列疏密，不把概略树点逐一认作原栽位置。
    quarters={
        (-1,-1):((12,(28,43,56)),(22,(21,36,51)),(32,(13,28,43,57)),
                 (42,(20,36,51)),(51,(12,28,44))),
        ( 1,-1):((12,(28,40,52)),(22,(21,34)),(33,(16,30)),
                 (43,(22,36)),(51,(12,28))),
        (-1, 1):((12,(28,43,56)),(22,(21,36,51)),(32,(14,30,45,58))),
        ( 1, 1):((12,(28,42,52)),(22,(21,36,49)),(32,(14,30,45,58))),
    }
    for (k,j),rows in quarters.items():
        for z,line in rows:
            for x in line:
                # 圆植穴外留石边和一圈草。沿路的小树露干，远排高低交错。
                t=s.at(k*x,j*(14 if x==56 else 10 if x==52 else z))
                t.disk(0,68,0,2,K)
                t.disk(0,68,0,1,'grass_block')
                if z==12 and x!=43 and x!=42:
                    rings=(2,1,2,1,2,1,0)
                elif (z+x)%3==0:
                    rings=(3,3,1,3,3,1,3,2,2,1,0)
                else:
                    rings=(3,3,1,3,2,1,2,2,1,0)
                for h,r in enumerate(rings,71):
                    if r: t.disk(0,h,0,r,L)
                    else: t.set(0,h,0,L)
                t.col(0,69,0,68+len(rings),'spruce_log')
        # 第二幅植地的浅卷边和第三幅路边间植的花丛、小座。小座用途未明。
        for x,z in ((25,8),(37,8),(8,25)):
            u,v=k*x,j*z
            s.set(u,68,v,S)
            s.set(u,69,v,'sandstone_wall')
            s.set(u,70,v,CAP)
        flowers=((31,8),(8,31),(15,20))
        if k==1: flowers+=((47,8),(54,16))
        for x,z in flowers:
            for a,c in sorted(oval(k*x,j*z,1)):
                s.set(a,68,c,'grass_block')
                s.set(a,69,c,'flowering_azalea_leaves[persistent=true]' if (a,c)==(k*x,j*z)
                      else 'poppy' if (a+c)%3 else 'white_tulip')
        # 浅色纹收向两株之间，留出植地中间的横穿位置。
        for a,c in (((24,16),(30,17)),((30,17),(33,15)),((33,15),(32,13)),
                    ((32,13),(31,14)),((23,16),(19,18)),((19,18),(18,17))):
            for x,z in segment(*a,*c):
                s.set(x*k,68,z,S)
        if j==1:
            # 北面二。靠楼的两畦外直内曲，成对小卷夹树脚，另一头接池外圈。
            # 保留两排原植穴、花丛和道旁小座。浅缘均落在地面，不添高栏。
            axis=42 if k>0 else 43
            line=[(23,10),(25,10),(26,9),(30,9),(31,10),(axis-5,10),
                  (axis-2,9),(axis+2,9),(axis+5,10),(49,10)]
            back=[(32,17),(axis-6,17),(axis-4,16),(axis-2,16),
                  (axis,15),(axis+2,16),(axis+4,16),(axis+6,17),(49,17)]
            curls=[[(axis+side*n,z) for n,z in ((1,15),(3,14),(4,13),(3,12),(2,13))] for side in PAIR]
            for chain in (line,back,*curls):
                for p,q in zip(chain,chain[1:]):
                    for x,z in segment(*p,*q):
                        if s.get(k*x,68,z) is None:s.set(k*x,68,z,S)


def xie_lift(a):
    # 卷570第147页。水轮留在原室但不运转。轮、柱、轴、斗与人力提水的器具按尺度示意。
    # 北侧格栅后只留实体接管与室内石槽，不引流动水入地。
    a.box(1,65,0,12,65,0,'waxed_weathered_cut_copper')
    a.col(1,65,0,68,'waxed_weathered_cut_copper')
    a.box(-4,68,-1,5,68,1,G)
    a.box(-3,68,0,3,68,0,'dark_prismarine')
    for k in PAIR:
        for j in PAIR:
            a.set(2*j,69,k*2,G)
            a.col(2*j,70,k*2,73,'stripped_spruce_log')
            a.set(2*j,74,k*2,CAP)
        # 轴下承木通两柱，留出轮辐两旁的空隙。
        a.box(-1,72,2*k,1,72,2*k,'dark_oak_slab[type=top]')
        a.set(-1,76,5*k,'lantern[hanging=true]')
        a.set(0,73,k*3,BR)
    for dx in range(-4,5):
        for dy in range(-4,5):
            r=hypot(dx,dy)
            if 3.4<=r<=4.49:
                a.set(dx,73+dy,0,D)
            elif r<3.4 and (dx*dy==0 or abs(dx)==abs(dy)):
                a.set(dx,73+dy,0,'oak_planks')
    for j in range(8):
        x=round(4*cos(j*pi/4));h=73+round(4*sin(j*pi/4))
        a.set(x,h,0,'barrel[facing=up]')
        a.set(x,h,1,'spruce_slab')
    a.box(0,73,-2,0,73,2,'stripped_spruce_log[axis=x]')
    # 桶在北侧收放，不占共墙门洞和轮旁走道。
    a.box(6,68,-5,8,68,0,G)
    for z in (-4,-2): a.set(7,69,z,'barrel[facing=up]')


def xie_lines(b):
    # 986号红线。三个取水点分列高槽北、中、南。地下只用实心铜色块，
    # 让三路独立，管径、竖管位置、交叉处的错层和末段分配均为示意。
    def route(points,metal):
        for a,c in zip(points,points[1:]):
            b.branch(*a,*c,metal)

    # 楼下北、南两支贴西壁，中支在东侧窗间壁柱处落地。
    north='waxed_weathered_cut_copper'
    south='waxed_exposed_cut_copper'
    fish='waxed_cut_copper'
    for x,z,h,metal in ((3417,638,66,north),(3431,648,64,south),(3417,658,62,fish)):
        # 中支让开正门，将门头下的落管收在壁侧。
        u=z-5 if metal==south else z
        route(((3424,79,z),(x,79,z),(x,79,u),(x,h,u)),metal)
        for y in (69,74,78):
            b.set(x+(-1 if x<3424 else 1),y,u,'polished_andesite')
    # 北池当心。图上红线另向东伸，在笼门西分至两圆座。
    route(((3417,66,638),(3424,66,638),(3500,66,648),(3554,66,648)),north)
    b.fill(3500,66,648,3500,69,648,north)
    for k in PAIR:
        z=648+12*k
        route(((3554,66,648),(3568,66,z),(3573,66,z),(3573,67,z)),north)
    # 南组穿楼后分向两圆池，主干接池下。四角、四盆与十兽分支接到底座以下。
    route(((3431,64,643),(3502,64,676),(3502,64,717),(3500,64,732),
           (3500,64,752)),south)
    for k in PAIR:
        route(((3500,64,732),(3500+k*44,64,741),(3500+k*44,67,741)),south)
        arm=3500+6*k
        route(((3500,64,752),(arm,64,752),(arm,64,789)),south)
        for x,z in XQ_SPOUT_SEATS:
            p=3500+k*x
            route(((arm,64,720+z),(p,64,720+z),(p,67,720+z)),south)
    # 石鱼独立，埋深与群喷错开。向上收在石鱼座下，避开群喷的中心结点。
    route(((3417,62,658),(3424,62,658),(3484,62,737),(3501,62,771),
           (3501,67,771)),fish)


def xie_crown(t):
    # 第三幅东面见下檐宽与上沿之比约 2:1，第四幅北面上沿尚有短边和一对座饰。
    # 用小矩形收顶，上面做瓦面，不将不可见部分指定为露天平台或高池。
    tile='red_nether_brick_slab'
    # 第三、四幅檐下有通长叠涩，北山面转向东面。保留最外沿，底层内收半格。
    t.box(-19,88,-10,19,88,10,K)
    for j in PAIR:
        side='west' if j>0 else 'east'
        end='south' if j>0 else 'north'
        t.box(-19,88,11*j,19,88,11*j,'smooth_quartz_stairs[half=top,facing='+side+']')
        t.box(20*j,88,-10,20*j,88,10,'smooth_quartz_stairs[half=top,facing='+end+']')
        for v in (-11,11):
            t.set(20*j,88,v,QT+'[type=top]')
    prior=89
    for j in PAIR:
        t.box(-20,89,j*11,20,89,j*11,K)
        t.box(j*20,89,-10,j*20,89,10,K)
        t.box(-19,89,j*10,19,89,j*10,Q)
        t.box(j*19,89,-9,j*19,89,9,Q)
    for i,top in enumerate((90.5,91,91.5,92,93,94,95,96,97,98)):
        # 沿进深每退一格，长向收一格，最后近角各多收一格。
        w=20-round(11*i/9)
        d=11-i
        a=20-round(11*max(0,i-1)/9)
        y=int(top-.5)
        cap=tile if top%1 else R
        if i and y>prior:
            # 仅在升高的一排下接内唇，逐圈搭到下坡，不封堵整个屋腔。
            for j in PAIR:
                t.box(-a+1,y-1,j*d,a-1,y-1,j*d,R)
                t.box(j*w,y-1,-d,j*(a-1),y-1,d,R)
        prior=y
        if i==9:
            t.box(-w,y,-d,w,y,d,R)
        for k in PAIR:
            t.box(-w,y,d*k,w,y,d*k,cap)
            t.box(w*k,y,-d,w*k,y,d,cap)
        for k in PAIR:
            for j in PAIR:
                t.set(w*j,y,d*k,R)
                t.set(w*j,y+1,d*k,'nether_brick_slab')
                if a-w==2:
                    t.set((w+1)*j,y-1,k*d,R)
                    t.set((w+1)*j,y,k*d,'nether_brick_slab')
    # 斜脊下段另起瘦尖饰。顶上近远两对如瓶。颜色、背面的呼应均属推拟。
    for k in PAIR:
        t.box(-9,98,k*2,9,98,k*2,tile)
        t.box(k*9,98,-2,k*9,98,2,tile)
        for j in PAIR:
            x,z=16*j,8*k
            t.set(x,92,z,K)
            t.set(x,93,z,BR)
            t.set(x,94,z,'sandstone_wall')
            t.set(x,95,z,'lightning_rod[facing=up]')
            x,z=8*j,k*2
            t.set(x,98,z,K)
            t.set(x,99,z,'sandstone_wall')
            t.set(x,100,z,BR)
            t.set(x,101,z,'sandstone_wall')


def xie_lift_coping(t):
    # 第三、四幅互见高低两道。南接高楼。外东面七起，北面两隅间六起。
    # 内层东西各九隙、南北各七隙。环心以连续收边之间的透空代替。
    # 外栏以两隅柱为界取花心。叶尖下垂，花间用半高带接续，西侧借东面。
    def edge(a,b,crest,du,dv,face,inside):
        for i,(x,z) in enumerate(segment(*a,*b)):
            t.set(x,79,z,K)
            if i in crest:
                t.set(x,80,z,C)
                t.set(x,81,z,'sandstone_wall')
                t.set(x+du,80,z+dv,'birch_button[face=wall,facing='+face+']')
                t.set(x+du,79,z+dv,'smooth_quartz_stairs[half=top,facing='+inside+']')
            else:
                t.set(x,80,z,QT)
                t.set(x+du,79,z+dv,CAP+'[type=top]')
    for j in PAIR:
        face,inside=('east','west') if j>0 else ('west','east')
        t.set(19,79,9*j,K)
        t.set(19,80,9*j,QT)
        edge((20,9*j),(38,9*j),(1,4,6,9,12,14,17),0,j,face,inside)
        t.col(39,79,9*j,81,C)
        t.set(39,82,9*j,'sandstone_wall')
        t.set(39,83,9*j,CAP)
        # 北端方座底出沿，花带分别收到柱脚，两面在座角合拢。
        t.set(40,79,9*j,Q)
        t.set(39,79,10*j,Q)
        t.set(40,79,10*j,QT+'[type=top]')
        t.set(40,80,9*j,'birch_button[face=wall,facing=north]')
        t.set(39,80,10*j,'birch_button[face=wall,facing='+face+']')
    edge((39,-8),(39,8),(2,4,7,9,12,14),1,0,'north','south')
    # 上座从正楼一侧起，北端后退。上口遮蔽，顶面用石压边封平。
    t.box(20,79,-6,32,80,6,S)
    t.box(20,81,-6,32,81,6,K)
    def openwork(x,z,i):
        t.set(x,82,z,'sandstone_wall' if i%2 else 'birch_fence')
    for j in PAIR:
        z=6*j
        t.box(20,83,z,32,83,z,QT)
        for i,x in enumerate((22,23,24,25,27,28,29,30)):
            openwork(x,z,i)
    for x in (20,32):
        t.box(x,83,-6,x,83,6,QT)
        for i,z in enumerate((-4,-2,-1,1,2,4)):
            openwork(x,z,i)
        for z in (-6,6):
            t.set(x,82,z,C)
            t.set(x,83,z,'sandstone_wall')
            t.set(x,84,z,CAP)


def xie_lift_front(t):
    # 正楼东面按第三幅，向北为局部正向。下层直棂双扇及门侧短柱，
    # 上层一、三、五窗高处阴暗，二、四窗棂至上端。保留原门洞和内梯位置。
    def sash(a,c,y,shade=False):
        a.box(c-2,y,9,c+2,y+4,9,PINK if y==81 else S)
        a.box(c-1,y,9,c+1,y+4,9,GL)
        if shade:a.box(c-1,y+3,9,c+1,y+4,9,'gray_stained_glass')
        hbar=y+(2 if shade else 4)
        # 三、四幅。中棂与横棂同面。东墙一、三、五上窗的上部阴暗，
        # 余下两层花格共用一道横棂。北窗下半为侧屋遮去，分扇从东窗推拟。
        a.col(c,y,9,hbar,'spruce_fence')
        for h in ((1,) if shade else (1,3)):
            a.box(c-1,y+h,9,c+1,y+h,9,'spruce_fence')
        for k in PAIR:
            a.col(c+2*k,y,10,y+4,K)
            a.set(c+2*k,y+5,10,C)
            # 窗额两端上卷，窗台下花托垂向中央。北窗只收额头。
            inward=(('north','south') if a is t else ('west','east'))[k>0]
            a.set(c+k,y+6,10,'smooth_sandstone_stairs[facing='+inward+']')
            foot='smooth_quartz_stairs[half=top,facing='+inward+']' if a is t else QT
            a.set(c+k,y-1,11,foot)
        a.box(c-2,y-1,10,c+2,y-1,10,Q)
        a.box(c-1,y+5,10,c+1,y+5,10,Q)
        a.set(c,y+6,10,C)
        a.set(c,y-1,11,C)
    # 平整窗间墙，清除原通用柱和突出格栅。保留前廊檐口线脚。
    t.box(-17,69,10,17,87,11,A)
    t.box(18,69,10,38,78,11,A)
    t.box(-17,69,9,17,77,9,PINK)
    t.box(-17,79,9,17,87,9,PINK)
    t.box(19,69,9,38,77,9,S)
    t.box(-18,78,10,39,78,10,Q)
    t.box(-18,78,11,39,78,11,'smooth_quartz_slab[type=top]')
    t.box(-18,69,10,39,69,10,K)
    t.box(-18,79,10,18,79,10,K)
    for x in (-18,18,39):
        pillar(t,x,69,10,9,K)
        if x!=39:pillar(t,x,79,10,9,K)
    for x in (-13,-6,0,6,13):
        sash(t,x,81,x in (-13,0,13))
        if x:sash(t,x,71)
    for x in (23,29,35):sash(t,x,71)
    # 平屋东沿小叶对着窗间和两端，四点小叶在两层透栏之下，另占一条横带。
    leaf='birch_button[face=wall,facing=east]'
    for u in (20,26,32,38):
        t.set(u,78,11,C)
        t.set(u,78,12,leaf)
    # 正楼转角上段垂饰。北面左隅在第四幅也露出，另一边为遮挡下的对称推定。
    for u in (-18,18):
        for y in (84,85):
            t.set(u,y,11,leaf)
    # 门套两旁收腰直柱，门扇靠边，南北连通仍从共墙走。
    t.box(-1,69,9,1,75,10,A)
    for k in PAIR:
        t.col(2*k,69,9,75,D)
        t.col(2*k,69,10,75,D)
        t.set(k*2,71,11,'birch_button[face=wall,facing=east]')
        t.col(3*k,69,10,76,K)
        for y in (70,73,76):
            t.set(k*3,y,11,C)
        for y in (71,74):
            t.col(3*k,y,11,y+1,'sandstone_wall')
        t.set(k*3,77,11,'sandstone_wall')
        t.set(k,77,11,CAP)
        t.set(k*2,76,11,QT)
    t.box(-2,76,10,2,76,10,Q)
    t.set(0,76,10,C)
    t.set(0,75,10,O)
    t.set(0,77,10,Q)
    t.set(0,77,11,C)
    for u in (-10,-3,3,10):
        t.col(u,81,10,85,K)
        for y in (81,83,85):t.set(u,y,11,C)
        for y in (82,84):t.set(u,y,11,'sandstone_wall')
        # 四块窗间长花板的中心结与板外上下各一小花，按第三幅。花心不刻具象。
        t.set(u,83,12,leaf)
        for y in (80,86):t.set(u,y,10,leaf)
        for k in PAIR:
            if abs(u+k)==9:t.col(u+k,82,10,84,K)
            t.set(u+k,82,11,'smooth_quartz_slab[type=top]')
            t.set(u+k,84,11,QT)
    # 北面三扇上窗见第四幅。外侧窗台被侧屋遮住，完整分格借东面。
    north=t.at(9,0,3)
    north.box(-8,79,9,8,87,9,PINK)
    north.box(-8,79,10,8,87,11,A)
    for u in (-5,0,5):sash(north,u,81)
    for u in (-9,9):
        for y in (84,85):
            north.set(u,y,11,'birch_button[face=wall,facing=north]')
    # 梯段原先每级相差一整格，保留梁洞，梯面改作半步。
    for i in range(10):
        t.box(-15+i,68+i,6,-15+i,68+i,7,D)
        t.box(-15+i,69+i,6,-15+i,69+i,7,'dark_oak_stairs[facing=north]')
        t.box(-15+i,70+i,6,-15+i,81,7,A)
    # 夜游补光借原木梁，位置推拟，不指作原灯具。
    t.set(-15,76,5,'lantern[hanging=true]')
    t.col(-9,85,6,86,'chain[axis=y]')
    t.set(-9,84,6,'lantern[hanging=true]')


def xq_east_cliff(s):
    """谐奇趣南庭。样986、图64、图91校两梢，南面一校西墙分格与东石斜势。"""
    # 西楼接廊处向西出墙，止于原内垣。顺旧檐高，南面壁柱及长方套的间距为推拟。
    for x in range(-87,-72):
        for y,mat in enumerate((G,K,S,K,S,S,K,Y,CAP),69):
            if s.get(x,y,41) in (None,A):
                if -85<=x<=-75 and 72<=y<=75:
                    mat=C if x in (-84,-80,-76) and y in (73,75) else S
                s.set(x,y,41,mat)
    for x in (-86,-82,-78,-74):
        for y,mat in enumerate((G,Q,J,J,J,C,Q,QT),69):
            if s.get(x,y,42) in (None,A):
                s.set(x,y,42,mat)

    # 东楼外石罅。图64的墨线收至石丛，依图一楼边留空，不照西端另封一墙。
    # 层石自北而南分脊，用向东上挑的石理和高低鞍口折出阴面，背坡退到原路内。
    peaks=((76,21,4,6,5,.20),(79,29,6,9,10,.36),(81,37,6,8,13,.18),
           (85,42,6,8,17,.38),(87,49,5,8,13,.16),(88,55,5,10,21,.06),
           (87,62,5,6,11,-.11),(88,69,4,8,7,.14),(88,75,3,4,3,-.17))
    trees=((76,22,7,0),(80,31,9,1),(85,42,11,0),(88,55,13,1),
           (88,61,12,0),(87,69,9,0),(88,76,13,0))
    ground={}
    for z in range(15,80):
        # 角楼侧脚让出约三格，前端留空接栏外转路。峰宽峰高、树种和株数概括。
        edge=min(84,72+max(0,z-28)*.62)
        for x in range(72,92):
            if x<edge or (z<28 and x>81):
                continue
            h=max(high*(1-((x-a-(z-c)*lean)/rx)**2-((z-c)/rz)**2)
                  for a,c,rx,rz,high,lean in peaks)
            if x==91 and 63<=z<=67:h=max(1,h)  # 两峰背坡之间的草脚不留单格陷坑
            if h<.1:continue
            wave=sin(.81*z-.41*x)+.52*sin(1.6*z+.42*x)
            top=68+max(1,round(min(h+wave,(92-x)*4,(x-edge+1)*4.2)))
            soil=any((a-x)**2+(c-z)**2<=1 for a,c,_,_ in trees)
            green=soil or x>=90 or (wave<-.86 and top<73)
            ground[x,z]=top
            for y in range(69,top+1):
                band=(y-round(.86*x+.29*z+wave))%9
                mat='andesite' if band<4 else 'tuff' if band<6 else 'stone'
                if green and (y==top or (y>=top-2 and x>=90)):
                    mat='dirt' if y<top else 'grass_block' if soil or x>=90 else 'moss_block'
                s.set(x,y,z,mat)
            if not soil and (x*z+5*x+7*z)%11 in (1,4):
                if green:s.set(x,top+1,z,'fern')
                elif top<80:s.set(x,top+1,z,'andesite_slab')
    # 近看三层挑石，石舌咬入本层岩体，脚面以上留通行净空。
    for c,y in ((30,74),(38,76),(43,80),(54,79),(56,84),(62,75),(69,72)):
        for z in range(c-1,c+3):
            lip=y+int(z>=c+1)
            a=next((i for i in range(76,90) if ground.get((i,z),68)>lip),None)
            if a is None:continue
            for j in range(1,3 if z in (c,c+1) else 2):
                x=a-j
                if (x,z) not in ground or any((x,z)==p[:2] for p in trees):break
                floor=ground[x,z]
                if floor>=lip:break
                s.col(x,max(floor+1,lip-3+j),z,lip,'andesite' if j==1 else 'stone')
                if floor>=lip-3:
                    s.set(x,floor,z,'tuff')
                if (x+z)%2:s.set(x,lip+1,z,'andesite_slab')
    for x,z,h,pine in trees:
        top=ground[x,z]
        log='spruce_log' if pine else 'oak_log'
        leaf=L if pine else 'oak_leaves[persistent=true]'
        s.col(x,top+1,z,top+h-3,log)
        for dx,dz,offset,r in ((-3,-2,-3,3),(1,3,-2,3),(-1,0,0,4),(0,-3,-5,3)):
            if h+offset<4:continue
            level=top+h+offset
            # 枝根与竖干相接，枝头穿到树冠内。松冠较扁。
            for j in range(1,4):
                a,c=x+round(dx*(j-1)/3),z+round(dz*(j-1)/3)
                u,v=x+round(dx*j/3),z+round(dz*j/3)
                y=level+j-3
                s.box(a,y,c,u,y,c,log)
                s.box(u,y,c,u,y,v,log)
            for j in range(-1,2 if pine else 3):
                width=r-.62*j*j-.27*j
                for u in range(-r,r+1):
                    a=x+dx+u
                    if not 72<=a<=91:continue
                    for v in range(-r,r+1):
                        c=z+dz+v
                        if c>79 or (c<28 and a>81):continue
                        if level+j<=ground.get((a,c),68)+1:continue
                        if hypot(u,v)>width+.55*sin(a*7+c*3):continue
                        if s.get(a,level+j,c) in (None,A):
                            s.set(a,level+j,c,leaf)

    # 图47及南面一，两低喷圆池各有两条斜径通至弧廊。按首末券心校方向。
    # 只铺平地，池岸、石座、圆池既有九格半镶边和廊槛均保留。
    skip=xq_basin_shape()
    for _ in range(5):
        skip=skip | border(skip)
    for k in PAIR:
        for x in range(27,62):
            for z in range(5,40):
                a=k*x
                if (a,z) in skip or hypot(x-44,z-21)<=9.5:continue
                if s.get(a,68,z) not in (K,G) or s.get(a,69,z) not in (None,A):continue
                r=hypot(x-26,40-z)
                if not 15<=r<35:continue
                d=abs(abs(atan2(x-26,40-z)-pi/4)-.473)*r
                if d<=2.45:
                    mat=Q if d>=1.42 else ('polished_andesite' if (x+z*3+x*z)%7==3 else 'andesite')
                    s.set(a,68,z,mat)


def xq_outer_walk(s):
    # 南面一。角楼前弧阶向外斜出，接栏内横向卵石路。长畦随池耳退让。
    # 绕池五道原镶边和两旁圆池一并留出。窄边取整，卵石用杂色细点石。
    skip=xq_basin_shape()
    for _ in range(5):
        skip=skip | border(skip)
    for k in PAIR:
        for z in range(49,81):
            # 横径西东各通一处侧阶，阶南斜径起于角楼南面。
            toe=66+round((z-66)*.75)
            for x in range(0 if k>0 else 1,78):
                a=k*x
                if (a,z) in skip or s.get(a,68,z) not in (K,G) or s.get(a,69,z) not in (None,A):
                    continue
                mat=None
                if 49<=z<=53 and 40<=x<=52:
                    mat=Q if z in (49,53) else 'andesite'
                if 54<=z<=75:
                    # 门前让出一段直行路，斜径旁畦面收作斜角。
                    inner=42-round(max(0,z-55)*1.35)
                    outer=51 if z<65 else toe-4
                    if inner<=x<=outer:
                        mat=S if x in (inner,outer) or z in (54,64,65) else 'grass_block'
                    if z in (64,65) and x<=62:mat=K
                if z>=66 and abs(x-toe)<=3:
                    mat=Q if abs(x-toe)==3 else 'andesite'
                if z in (76,77,78):mat='andesite'
                if z in (74,75) and 3<x<toe-3:mat=K
                if z in (79,80) and x>=5:mat=S if z==79 else 'grass_block'
                if x<4 and z==75:mat='andesite'
                if mat=='andesite' and (x*x+11*z+x*z)%13 in (2,6):mat='polished_andesite'
                if mat:s.set(a,68,z,mat)
        # 花栏两头一对向内的小卷足，靠柱的高边与额下窄带分开。
        d='east' if k>0 else 'west'
        s.set(8*k,69,81,'smooth_quartz_stairs[facing='+d+']')
        s.set(8*k,70,81,'stone_button[face=wall,facing='+('west' if k>0 else 'east')+']')
    # 南面一近景石板错缝，四、三、四分段。只换台面分色，沿用原驳脚。
    for j in range(-4,5):
        w=round(8*sqrt(1-(j/4.28)**2))
        for x in range(-w,w+1):
            if abs(j)<=1:
                mat='smooth_stone' if abs(x)<=3 else 'polished_andesite'
            else:
                n=(x>=-5)+(x>=0)+(x>=5)
                mat=(G,Q)[(n+(j>0))%2]
            s.set(x,68,81+j,mat)


def xie(b):
    s=Site(b,*P(939,468))
    s.path(0,-129,0,-5,3)
    s.path(-79,-72,83,-72,3)
    xie_garden(s.at(0,-72))
    s.box(-77,68,-30,77,68,83,K)
    for i in range(-75,76,10):
        s.box(i,68,-30,i,68,81,G)
    for k in PAIR:
        xie_arc(s,k)
        for j in (12,38,65):
            s.path(0,j,k*(50 if j==38 else 37),j,1)
        xq_wing_basin(s,k)
    # 主楼二层三间，明间三轴、两翼双窗。南北外阶分别建造。
    xq_frame(s)
    xq_sides(s)
    xq_roof(s)
    xie_instruments(s)
    xq_fittings(s)
    xq_main_pool(s)
    xq_south(s)
    xie_north(s.at(0,0,2))
    xie_stonework(s)
    for k in PAIR:
        xq_quay(s,k)
        s.box(k*4,68,81,k*77,68,81,Q)
    s.disk(0,68,81,8,G,4)
    # 图一南岸，石驳岸在望柱下，中央弧形小月台伸向池面
    s.box(-78,64,82,78,67,83,G)
    for y in range(64,69):
        s.disk(0,y,81,8,G,4)
    xq_outer_walk(s)
    xq_east_cliff(s)
    b.water(*s.pos(-89,84),*s.pos(75,97))
    # 样986及铜版一，花栏外至对岸为同一片明水。只接前河与底图之间的四行孤滩，
    # 每行止于原水第一格之前，不凿月台，也不把南庭喷泉池接入前河。
    for z,x,u in ((98,-29,36),(99,-21,32),(100,-12,25),(101,-3,18)):
        b.water(*s.pos(x,z),*s.pos(u,z))
    s.mark('谐奇趣',0,80)
    s.mark('谐奇趣·北水法',11,-101)
    # 西蓄水楼，背水车房，中央屋顶下设蓄水槽
    t=s.at(-76,-72,3)
    storey(t,18,9,69,10,5,3,((2,),(),(2,),()),PINK)
    storey(t,18,9,79,10,5,3,((),(),(),()),PINK)
    xie_crown(t)
    pool(t,oval(0,0,12,4),80)
    annex=t.at(29,0)
    storey(annex,10,9,69,10,3,3,((1,),(),(),()),S)
    xie_lift(annex)
    xie_lift_front(t)
    xie_lift_coping(t)
    # 三窗立面不另凿门。两屋在共墙设推定的内通道，供抵达轮架前。
    t.box(17,68,-1,20,68,1,D)
    t.box(17,69,-1,20,74,1,A)
    for z in (-2,2): t.box(18,69,z,19,74,z,D)
    t.box(18,75,-2,19,75,2,K)
    xie_intake(s.at(-76,-132))
    t.mark('谐奇趣·蓄水楼',0,38)
    xie_draw(s.at(-76,-132))
    xie_intake_wings168(s.at(-76,-132))
    north_water_return(b)
    xie_inner_revetment179(s.at(-76,-132))
    xie_lift_recess(t)


def xie_lift_recess(t):
    # 故宫第三幅（603）门柱有方脚和悬叶，扇有上下边抹。开扇留在原垛内。
    # 阶与明间三格不加进深，门前仍可向南北转。
    for k in PAIR:
        t.set(3*k,69,11,'smooth_sandstone_stairs[facing=west]')
        t.set(3*k,71,11,'chiseled_sandstone')
        t.set(3*k,75,11,'smooth_quartz_stairs[half=top,facing=west]')
        for h in (69,72,75):
            t.set(2*k,h,10,'stripped_dark_oak_log[axis=z]')
        t.set(2*k,70,10,'dark_oak_stairs[facing=west]')
        t.set(2*k,74,10,'dark_oak_stairs[half=top,facing=west]')
    # 四窗及短屋三窗，卷额伸到柱线，托叶居中下垂，避开上层窗、各道窗棂与水路。
    for c in (-13,-6,6,13,23,29,35):
        t.set(c,69,11,'smooth_sandstone_stairs[half=top,facing=west]')
        t.set(c,77,11,'chiseled_sandstone')
        t.set(c,76,11,QT+'[type=top]')
        for k in PAIR:
            face='south' if k>0 else 'north'
            t.set(c+k,76,11,'smooth_quartz_stairs[facing='+face+']')
            t.set(c+2*k,76,11,CAP)
    # 第三幅短屋东面，最外一带在四点叶纹上退一层，再向上收至七处花头。
    # 珠顶用半块，垂花下缘略出。北面只对读第四幅，不改三孔前后及西界。
    for u in range(20,39):
        if u in (21,24,26,29,32,34,37):
            t.set(u,82,9,CAP)
            t.set(u,79,11,'smooth_sandstone_stairs[facing=west]')
        else:
            t.set(u,79,11,QT)
    # 第一幅（619）钟饰石扇之下，可辨轮花方格，和闸上挑出的瓶栏分层。
    # 既有石面内嵌格，两侧配对为推拟，不占临水步道或伸入闸洞。
    s=Site(t.b,3401,852,3)
    for u in range(-12,13):
        s.set(u,73,2,Q if abs(u) in (0,4,8,12) else 'chiseled_stone_bricks')


def xie_intake_wings168(w):
    # 版四北面。长浅框罩于挑出的眉石上，框内下沿退半格，保留两端方脚。
    # 两侧斜石向沟岸展开，分皮与斜度按现状干岸推拟，内岸石阶另据推考保留。
    for x in range(-7,8):
        w.set(x,70,-1,relief_turn('south',False,True))
        if abs(x)<=5:
            w.set(x,69,-1,relief_turn('south',True,True))
    for k in PAIR:
        x=6*k
        w.set(x,69,-2,'smooth_sandstone_slab')
        w.set(x,68,-2,S)
        w.set(x,68,-3,relief_turn('south',False,True))
        w.set(x,68,-4,'cut_sandstone_slab')
        w.set(7*k,68,-3,K)
        w.set(7*k,68,-4,S)
        for z in (-4,-3,-2):
            w.set(x,67,z,'polished_andesite')
            w.set(x,66,z,'stone_bricks')


def xie_inner_revetment179(w):
    # 样986图69。三孔内放肩再收向北屋。补岸石转角的背砌，不改池边和水深。
    # 西侧两处旧土脚低一格，压半级，不把沟外卵石和内岸当成同一段。
    for x,z in ((-8,2),(-10,3),(-11,4),(-11,7),(-10,8),(-9,10),(-8,11),(8,4),(8,7)):
        w.col(x,64,z,65,G)
        w.set(x,66,z,'andesite')
        w.set(x,67,z,'polished_andesite')
        w.set(x,68,z,'polished_diorite_slab' if z in (2,3) else G)
    # 西北转角里侧原有单格土凹，随相邻转角收半级，保留低于墙脚的高差。
    w.set(-10,67,2,'polished_andesite')
    w.set(-10,68,2,'polished_diorite_slab')
    # 内墙首幅凸框原下角占去单格岸肩的头部。收角上折一格再斜落，整墙照旧。
    # 只避让既有岸脚，画中不见内壁花框和踏步的细部。
    w.set(-11,70,7,A)
    w.set(-11,71,7,K)
    w.set(-11,71,8,'smooth_sandstone_stairs[facing=north]')


def north_water_return(b):
    # 样986图69，三孔入墙之后先放肩再束向侧屋。西岸折出较多。
    # 横断格数为按原口宽推定，保留水底标高、孔墩、取水阶、栅与旧接管。
    w=Site(b,3424,588)
    cuts=((5,5),(7,5),(9,6),(10,7),(10,7),(9,6),(8,5),(8,4),(7,4),(6,4),(5,4),(4,4))
    # 三孔之后放肩的水面在土方层也须登记。否则合成时岸土会覆盖新水面的上三层。
    for z,(l,r) in enumerate(cuts,2):
        w.b.water(*w.pos(-l,z),*w.pos(r,z))
    pool_edge={(x,z) for z,(l,r) in enumerate(cuts,2) for x in range(-l,r+1)}
    for x,z in sorted(pool_edge):
        if w.get(x,65,z)==W:
            continue
        w.set(x,64,z,G)
        w.set(x,65,z,W)
        w.col(x,66,z,68,A)
    for x,z in sorted(border(pool_edge)):
        if not 2<=z<=13 or (x>0 and z>=9):
            continue
        w.col(x,64,z,65,G)
        w.set(x,66,z,'andesite')
        w.set(x,67,z,'polished_andesite')
        w.set(x,68,z,G if z in (2,5,6,9,13) else K)

    # 第三幅，侧屋至楼前的错缝石条、卵石带和弧坪。原步道穿门，门下凸石齐地嵌铺。
    t=Site(b,3434,648)
    for z in range(-39,19):
        t.set(1,68,z,K if z%4 else S)
        t.set(2,68,z,S if z%4==2 else K)
        t.set(3,68,z,'andesite')
        t.set(4,68,z,Q)
    for z in range(-11,12):
        for x in range(4,11):
            r=round(hypot(x,.85*z))
            if r<=10:
                if r==9:
                    mat='andesite'
                elif r in (8,10) or x==4:
                    mat=Q
                else:
                    mat=S if (x+2*z)%4==0 else K
                t.set(x,68,z,mat)
    for k in PAIR:
        for x in (1,2,3):
            t.set(x,68,k,Q)
        t.set(1,68,2*k,G)
        t.set(2,68,2*k,G)
        # 近楼两树脚各有两只束腰小座，沿植地折角分列。用途与材质未定。
        for x,z in ((9,18),(13,13)):
            t.set(x,68,k*z,S)
            t.set(x,69,k*z,'sandstone_wall')
            t.set(x,70,k*z,CAP)
        chain=((9,18),(10,16),(12,16),(12,14),(13,13),(16,12))
        for a,c in zip(chain,chain[1:]):
            for x,z in segment(*a,*c):
                if t.get(x,68,k*z) is None:
                    t.set(x,68,k*z,S)
    for x in (1,2,3):
        t.set(x,68,0,G if x==3 else Q)


def xie_draw(w):
    # 第四幅右下，北端自然石岸到三孔前才转直砌。乱石仅置于原岸，水格不动。
    for k in PAIR:
        for z in (-11,-9,-8,-6,-5):
            w.set(6*k,67,z,'cobblestone')
            w.set(6*k,68,z,'cobblestone_slab' if z in (-9,-6) else 'andesite_slab')
        for z in (-4,-3,-2):
            w.set(6*k,67,z,G)
            w.set(6*k,68,z,'polished_andesite_slab' if z==-4 else K)
        # 墙内两次收岸，石压顶随槽宽后退。
        for z in range(2,15):
            x=k*(6 if z<7 else 5 if z<14 else 4)
            w.set(x,66,z,'andesite')
            w.set(x,67,z,'polished_andesite')
            if z in (2,6,7,13,14): w.set(x,68,z,G)
    # 第四幅墙上横长卷花板。沿原壁柱分两格，每格中央双蕊、四角收回。
    for x in (-12,-3,6):
        w.col(x,71,-1,74,K)
        w.set(x,75,-1,C)
    for x in (-11,-2):
        for j in range(8):
            if j in (0,7):
                w.col(x+j,72,-1,73,K)
            else:
                w.set(x+j,71,-1,'cut_sandstone_slab[type=top]')
                w.set(x+j,74,-1,'cut_sandstone_slab')
            if j in (2,5):
                w.set(x+j,72,-1,'smooth_quartz_slab[type=top]')
                w.set(x+j,73,-1,'smooth_quartz_slab')
            if j in (3,4):
                w.col(x+j,72,-1,73,C)
    # 北引水、后改人力见卷570页147。内岸近侧屋试作石踏步，东岸位置与尺寸推拟。
    for z in (10,11,12):
        w.set(5,66,z,G)
        w.col(5,67,z,68,'cave_air')
        w.set(6,67,z,'polished_diorite_stairs[facing=east]')
        w.set(6,68,z,'cave_air')
        w.set(7,68,z,'polished_diorite_stairs[facing=east]')
    for z in (9,13):
        w.box(5,68,z,7,68,z,Q)
        w.set(5,69,z,'smooth_quartz_slab')
    # 侧屋保留旧轮及原两桶，北侧桶架只作收放示意。轮下原石槽两侧作窄沿。
    for x in (-4,-2):
        w.set(x,70,24,'chain[axis=y]')
    for x in (-5,-1):
        w.col(x,69,24,70,'spruce_fence')
    w.box(-5,71,24,-1,71,24,'spruce_trapdoor[half=bottom,facing=south]')
    for z in range(27,36):
        for k in PAIR:
            if not w.get(k,69,z) or w.get(k,69,z)==A:
                w.set(k,69,z,'polished_diorite_slab')
    # 上层北端置木踏台供从北端察看槽水。中间保留三格，桶只放在侧面。
    for x in range(-2,3):
        w.set(x,79,45,'spruce_stairs[facing=south]')
        w.set(x,79,46,'spruce_planks')
    w.set(-2,80,46,'barrel[facing=up]')
    w.set(2,80,46,'spruce_fence')
    for k in PAIR:
        w.set(k,79,47,'spruce_planks')
        w.box(2*k,79,47,2*k,79,48,'spruce_planks')
        w.box(2*k,80,47,2*k,80,48,'spruce_fence')


def brook(s,poly,r=4):
    south={}
    for start,end in zip(poly,poly[1:]):
        for x,z in segment(*start,*end):
            s.b.water(*s.pos(x-r,z-r),*s.pos(x+r,z+r))
            for u in range(x-r,x+r+1):
                south[u]=max(south.get(u,z+r),z+r)
    return south


def bridge(s,n=10,r=4):
    s.box(-r,68,-n,r,68,n,'birch_planks')
    for k in PAIR:
        rail(s,k*r,-n,k*r,n,69,'dark_oak_fence',4)
        for j in (-n,0,n):
            s.col(k*r,61,j,68,G)
            s.col(k*r,69,j,71,C)
            s.set(k*r,72,j,'lantern')


def cage_fountain(s,recess,side=1):
    if recess:
        # 七图石瓶收在凹龛中。扇贝背衬与瓶心、两道落水分别占三层。
        s.box(-2,71,0,2,80,1,K)
        s.box(-1,71,1,1,79,1,'polished_andesite')
        s.box(-1,71,2,1,78,2,A)
        for i in range(-2,3):
            rise=82-abs(i)
            s.col(i,79,2,rise,Q if i%2 else C)
            s.set(i,rise+1,2,QT if i else K)
            if abs(i)==1:s.set(i,80,3,'smooth_quartz_stairs[facing=west,half=top]')
        for k in PAIR:
            s.col(k*2,72,2,80,J)
            s.set(k*2,80,3,QT)
            s.set(k*2,81,3,'chiseled_sandstone')
        # 方趺、细腰、仰莲承盘，瓶身收放而不与龛壁重合。
        s.box(-1,69,2,1,70,4,K)
        s.set(0,70,4,C)
        s.col(0,71,3,79,'sandstone_wall')
        s.set(0,72,3,C)
        s.set(0,72,4,'smooth_quartz_stairs[facing=west,half=top]')
        for k in PAIR:
            s.set(k,72,3,'smooth_quartz_stairs[half=top,facing='+('south' if k>0 else 'north')+']')
        s.box(-2,73,3,2,73,4,Q)
        s.box(-1,73,5,1,73,5,QT+'[type=top]')
        for k in PAIR:
            s.set(k,74,3,QT)
            s.set(k,76,3,CAP+'[type=top]')
        s.set(0,74,3,C)
        s.set(0,76,3,C)
        s.set(0,78,3,C)
        s.set(0,80,3,C)
        s.set(0,81,3,QT)
        # 填彩本见一层水衣。向盘缘分两缕，水线用着色玻璃，未开活动水。
        for k in PAIR:
            s.set(k,79,3,JET)
            s.set(2*k,77,4,'light_blue_stained_glass_pane')
            for y in range(74,80):
                s.set(k*(1+(y<77)),y,4,JET if y!=74 else 'white_stained_glass')
    else:
        # 六图西面两圆座，双层凸瓣上托卷浪，顶端轮廓相向。保留原池与暗管。
        pool(s,oval(0,0,3),rim=K,high=True)
        s.col(0,68,0,75,K)
        for j in PAIR:
            s.box(-1,69,j*2,1,69,j*2,CAP)
            s.box(2*j,69,-1,2*j,69,1,CAP)
            for i in PAIR:
                s.set(i,69,j,C)
        for j in range(3):
            h=70+2*j
            k=side if j!=1 else -side
            s.set(0,h,0,C)
            s.set(k,h,0,Q)
            s.set(-k,h,0,'cut_sandstone_slab[type=top]')
            s.set(k,h,1,'smooth_quartz_stairs[half=top,facing='+('north' if k<0 else 'south')+']')
            s.set(0,h,1,C)
            s.set(0,h+1,0,K)
            s.set(0,h+1,1,'sandstone_wall')
            if j!=2:
                s.set(k,h+1,0,QT)
                s.set(-k,h+1,0,C)
                s.set(-k,h+1,1,CAP)
        for k in PAIR:
            s.col(k,69,0,70,C)
            s.col(0,69,k,70,C)
            s.set(k,70,-1,K)
            s.set(k,70,1,C)
            s.set(2*k,70,0,CAP)
        s.set(side,75,0,QT)
        s.set(0,75,0,'chiseled_quartz_block')
        s.set(-side,75,0,'smooth_quartz_stairs[half=top,facing='+('north' if side<0 else 'south')+']')
        s.set(0,76,0,CAP)
        # 两座各自从内侧向接水处挑出，落回原圆池。
        spray(s,-side,1,75,-2*side,2,69,1)


def fw_step(s,x,y,z,facing,top=False,mat='smooth_quartz'):
    # 子坐标系中东为 +x、南为 +z。窗眉、券底和托檐在四个立面使用同一断面。
    d=('north','east','south','west')[(s.i+facing)%4]
    s.set(x,y,z,mat+'_stairs[facing='+d+',half='+('top' if top else 'bottom')+']')


def fw_boss(t):
    """卷571第383页，角柱两个面上各有两块凸起的方心，间隔处为花箍。"""
    for x in (-1,0):
        t.col(x,80,0,91,J)
        t.set(x,80,1,Q)
        t.set(x,81,1,C)
        t.set(x,89,1,'smooth_sandstone_slab[type=top]')
        t.set(x,90,1,C)
        t.set(x,91,1,K)
        for y in (82,85):
            fw_step(t,x,y,1,1 if x<0 else 3,True)
            fw_step(t,x,y+1,1,1 if x<0 else 3)
            t.set(x,y+2,1,'smooth_sandstone')
        t.set(x,88,0,'chiseled_quartz_block')


def fw_upper(t,door=False,center=False,front=False):
    """长窗、明间门及两侧梯口的浅券。券脚退进，门罩成八字形。"""
    for k in PAIR:
        t.col(2*k,80,0,87,J)
        t.col(2*k,80,1,87,Q)
        t.set(2*k,80,1,C)
        t.col(3*k,80,0,86,K)
        # 窗横梃与门扇开合均在主墙内，保留三格宽通道。
        if door:
            t.col(2*k,80,-1,85,BR)
            t.set(k*2,81,-1,'waxed_weathered_cut_copper')
            t.set(k*2,85,-1,'waxed_exposed_cut_copper')
        t.set(3*k,85,1,'smooth_sandstone_slab[type=top]')
        t.col(3*k,86,1,87,K)
        t.set(3*k,86,2,'sandstone_wall')
        fw_step(t,3*k,87,2,1 if k<0 else 3)
        fw_step(t,2*k,88,2,1 if k<0 else 3,False,'smooth_sandstone')
        t.set(k,88,2,Q)
        fw_step(t,k,89,2,1 if k<0 else 3)
        t.set(k,89,1,K)
    t.box(-1,80,0,1,87,0,GL)
    t.box(-1,80,1,1,87,1,'iron_bars')
    if door:
        t.box(-1,80,0,1,84,1,A)
    for x in (-1,0,1):
        t.set(x,85,1,'dark_oak_trapdoor[half=top]')
        if x:fw_step(t,x,87,1,1 if x>0 else 3,True)
    t.box(-2,88,1,2,88,1,Q)
    t.set(0,88,2,C)
    t.set(0,89,2,C)
    t.set(0,90,2,QT)
    if front:
        # 第八幅三处上亮各分左右两扇。次间上下皆有中梃，横枨上约占三成。
        # 贴玻璃背后的梃从室内可见。门洞只在上亮落梃，不封阳台出口。
        t.col(0,85 if door else 80,1,87,'dark_oak_fence')
        t.col(0,86 if door else 81,-1,87,'dark_oak_fence')
        for k in PAIR:
            for h in ((86,) if door else (81,83,86)):
                t.set(k,h,1,'dark_oak_fence_gate[facing=south]')
            # 外眉左右向下反卷，梢头回贴石套，保留门窗旧净宽。
            fw_step(t,3*k,85,2,1 if k<0 else 3,True,'smooth_sandstone')
            t.set(k,88,1,K)
            t.set(k,87,0,'light_gray_stained_glass')
    if center:
        # 明间罩略宽、高于次间，正中上翻。
        for k in PAIR:
            t.set(3*k,88,2,CAP)
            fw_step(t,k,90,2,3 if k>0 else 1)
        t.set(0,90,2,C)
        t.set(0,90,3,'smooth_quartz_slab[type=top]')


def fw_corner(t):
    # 第八幅下层两端各三根束带壁柱。柱间墙面退至箍后。
    for i in (-2,0,2):
        t.col(i,69,0,78,J)
        t.set(i,69,1,G)
        t.set(i,70,1,Q)
        for h in (71,73,75,77):
            t.set(i,h,1,Q)
            fw_step(t,i,h+1,1,0,True,'smooth_sandstone')
        t.set(i,78,0,K)
    for i in (-1,1):
        t.col(i,69,0,78,S)
        t.set(i,70,1,'smooth_sandstone_slab')
        t.set(i,69,1,G)
    t.box(-2,79,0,2,79,1,Q)


def fw_oval(t,front=False):
    # 第八幅、1915 和 1922 年照片。三格宽五格高，内外层同收四角。
    for x in (-1,0,1):
        t.col(x,72,0,76,GL)
        t.col(x,72,1,76,'iron_bars')
        t.set(x,71,1,Q)
        t.set(x,77,1,Q)
    for k in PAIR:
        t.col(k*2,73,1,75,Q)
        for j in (0,1):
            fw_step(t,k,72,j,1 if k>0 else 3)
            fw_step(t,k,76,j,1 if k>0 else 3,True)
        fw_step(t,k*2,72,1,3 if k>0 else 1,True)
        fw_step(t,k*2,76,1,3 if k>0 else 1)
        t.set(k*2,75,2,'smooth_sandstone_slab[type=top]')
        t.set(k*2,76,2,'sandstone_wall')
        fw_step(t,k,77,2,3 if k>0 else 1)
        t.set(k,78,1,CAP)
    t.set(0,71,2,'smooth_quartz_slab[type=top]')
    t.box(-2,69,1,2,69,1,G)
    t.box(-2,70,1,2,70,1,'smooth_sandstone_slab')
    t.set(0,77,2,C)
    t.set(0,78,1,C)
    t.set(0,78,2,QT)
    if front:
        # 图八两扇卵窗近楼心的一侧见格扇，外侧露石洞壁，方向相反。
        # 格退到墙心，窗套不动。两弧眉有叶，花心压住上端，参卷571页26、383。
        for x in (-1,0,1):
            for y in range(73 if x else 72,76 if x else 77):
                t.set(x,y,1,A)
                t.set(x,y,0,'iron_bars')
        for k in PAIR:
            out=1 if k>0 else 3
            inward=(out+2)%4
            # 两侧窄叶不伸入门廊，窗眉外卷先下翻再回向中心。
            fw_step(t,2*k,74,2,0,True,'smooth_sandstone')
            fw_step(t,2*k,75,2,out)
            t.set(2*k,76,2,'diorite_wall')
            fw_step(t,2*k,77,2,inward,True)
            fw_step(t,k,77,2,inward,False,'smooth_sandstone')
            fw_step(t,k,78,2,out,True)
        t.set(0,76,2,'smooth_quartz_slab[type=top]')
        t.set(0,77,2,C)
        t.set(0,78,2,J)
        t.set(0,78,3,'stone_button[face=wall,facing=south]')


def fw_portal(s):
    """图48中门前凸，图版见双扇、有格上部与实心裙板。将门叶向内打开。"""
    # 以墙外四格深的门洞承上层中栏，两旁各一根独立带箍壁柱。
    s.box(-5,69,11,5,70,14,Q)
    s.box(-3,71,10,3,77,13,A)
    s.box(-4,77,10,4,78,14,S)
    for k in PAIR:
        s.box(3*k,71,10,5*k,78,14,S)
        s.col(3*k,71,14,77,Q)
        s.col(4*k,71,14,77,K)
        s.col(5*k,70,14,78,J)
        s.set(5*k,69,15,K)
        s.set(5*k,70,15,C)
        for h in (71,73,75,77):
            s.set(5*k,h,15,Q)
            fw_step(s,k*5,h+1,15,0,False,'smooth_sandstone')
        # 铜扇在内，外面为厚石门套。
        s.col(2*k,71,14,77,J)
        s.box(2*k,71,10,2*k,76,12,BR)
        s.set(2*k,73,13,'stone_button[face=wall,facing=south]')
        s.col(2*k,71,9,76,BR)
        s.set(2*k,72,9,'waxed_cut_copper')
        s.set(2*k,73,9,'waxed_weathered_cut_copper')
        # 正面石套与两根前柱之间，各有一枚细长、上下折角的浅心。
        u=k*3
        s.col(u,72,14,76,S)
        fw_step(s,u,71,14,0)
        fw_step(s,u,76,14,0,True)
        # 门叶上段格心和下裙浅花只作分带。保留门心原三格净空。
        for v in (10,11,12):
            s.set(2*k,72,v,'waxed_exposed_cut_copper' if v!=11 else 'waxed_weathered_cut_copper')
            for h in (74,75):
                s.set(2*k,h,v,'iron_bars' if v==11 else 'light_gray_stained_glass')
        # 门罩外卷收至中央贝壳。
        fw_step(s,3*k,77,15,3 if k>0 else 1,True)
        fw_step(s,3*k,78,15,3 if k>0 else 1)
        s.set(2*k,77,15,Q)
        s.set(k,77,15,Q)
        s.set(k,78,15,C)
    s.box(-1,76,10,1,76,10,'iron_bars')
    s.box(-2,77,10,2,77,10,BR)
    s.box(-2,77,14,2,77,14,Q)
    s.set(0,77,15,C)
    s.set(0,78,15,Q)
    # 卷571页383与图八见门楣居中贝心，左右各一花，弧下斜肋收向门框。
    # 不把石雕误读作额字。中心与两边花头前后错开，保持门洞三格。
    s.set(0,78,16,C)
    s.set(0,77,16,'smooth_quartz_slab[type=top]')
    s.set(0,78,17,'stone_button[face=wall,facing=south]')
    for k in PAIR:
        fw_step(s,k,78,16,3 if k>0 else 1,True,'smooth_sandstone')
        s.set(2*k,78,15,C)
        s.set(2*k,78,16,'stone_button[face=wall,facing=south]')
        fw_step(s,3*k,76,15,0,True)
    # 面阔与图48相近，四层踏沿在桥头前收住。每级半格，级宽沿弧线变。
    for x in range(-6,7):
        for v in range(15,20):
            d=hypot(x,(v-14)*1.25)
            j=sum(d<=a for a in (3.4,4.55,5.7,6.9))
            if not j or v==15 and abs(x)==5:continue
            h=68+j//2
            s.col(x,68,v,h,Q if j>1 else G)
            if j%2:s.set(x,h+1,v,QT)
            if v==15 and abs(x)<3:s.set(x,70,v,Q)


def fw_facade(s):
    """方外观本体。台上两层，侧门标高仍与原环梯平台相同。"""
    s.box(-15,68,-10,15,70,10,G)
    floor(s,15,10,70)
    floor(s,15,10,79)
    s.box(-15,91,-10,15,91,10,S)
    for k in PAIR:
        # 南北墙与山墙均包砌浅石，长窗与卵窗的进退分别处理。
        s.box(-15,71,10*k,15,78,10*k,S)
        s.box(-15,80,10*k,15,90,10*k,S)
        s.box(15*k,71,-10,15*k,78,10,K)
        s.box(15*k,80,-10,15*k,90,10,S)
        s.box(15*k,69,-10,15*k,70,10,K)
        s.box(k*15,79,-10,k*16,79,10,Q)
        s.box(-15,79,10*k,15,79,11*k,Q)
        s.box(-16,91,10*k,16,91,11*k,K)
        s.box(k*15,91,-10,k*16,91,10,K)
        s.box(k*16,78,-10,k*16,78,10,'smooth_sandstone_slab[type=top]')
        s.col(16*k,69,10,78,K)
        s.box(-15,70,10*k,15,70,10*k,K)
    for k in PAIR:
        fw_corner(s.at(14*k,11))
        fw_oval(s.at(8*k,10),front=True)
        fw_upper(s.at(9*k,10),front=True)
        fw_upper(s.at(15*k,0,3 if k>0 else 1),True)
    fw_portal(s)
    fw_upper(s.at(0,10),True,True,front=True)
    # 东侧照片可见上层前后两角都有叶箍和凸面，西侧据之对称。
    for n in range(4):
        t=s.at(0,0,n)
        a,c=(15,10) if n%2==0 else (10,15)
        for k in PAIR:
            fw_boss(t.at(a if k>0 else 1-a,c+1))
            t.col(k*(a+1),80,c+1,91,J)
            t.set(k*(a+1),79,c+1,Q)
            t.set(k*(a+1),80,c+1,C)
            t.set(k*(a+1),91,c+1,C)
            for h in (84,87,90):
                t.set(k*(a+1),h,c+1,'smooth_quartz_slab')
        # 第八幅两侧各三花头，不另加柱。
        if n%2==0:
            for x in (-11,-7,-3,3,7,11):
                t.set(x,91,c+2,C)
                t.set(x,90,c+2,'smooth_sandstone_slab[type=top]')
    # 后墙三间上下开口的细节未见完图。保留后门和后窗，墙脚低平台仅为推拟。
    north=s.at(0,-10,2)
    north.box(-15,69,0,15,70,0,K)
    north.box(-4,69,1,4,70,2,Q)
    for x in range(-3,4):
        north.set(x,69,3,K)
        north.set(x,70,3,QT)
        north.set(x,69,4,Q)
        north.set(x,69,5,QT)
    north.box(-1,71,0,1,76,1,A)
    for k in PAIR:
        north.col(2*k,71,0,76,BR)
        north.col(2*k,71,1,76,Q)
        for u in (5,14):north.col(k*u,69,1,78,J)
        for u in (5,14):
            for y in (71,73,75,77):north.set(u*k,y,2,CAP)
        fw_oval(north.at(9*k,0))
    north.box(-2,77,1,2,77,1,Q)
    north.set(0,78,1,C)
    for x in (-9,0,9):fw_upper(north.at(x,0))
    for k in PAIR:
        # 填回窗眉及柱身之后的檐下，侧墙不加无据的下门。
        s.box(k*16,91,-10,k*16,91,10,K)
        s.box(k*16,69,-10,k*16,70,10,G)
        s.col(16*k,71,-9,77,J)
        s.col(16*k,71,9,77,J)
        # 1915 年侧影见前角四道箍石折到山面，两列同高。
        # 侧向第二列在平台前止住，勿给整道山墙排柱。
        for z in (9,11):
            s.set(17*k,69,z,G)
            s.set(17*k,70,z,K)
            for h in (71,73,75,77):
                s.set(17*k,h,z,Q)
                fw_step(s,17*k,h+1,z,3 if k>0 else 1,True,'smooth_sandstone')
        s.col(k*16,71,10,78,S)
        s.box(k*17,79,9,k*17,79,11,Q)

        # 卷571页383东南角：正面末柱和山面首柱共一个转角，
        # 四道凸带连续折过，退入段按外角收。西南角据正面同列对应推拟。
        x=17*k
        s.set(x,69,12,G)
        s.set(x,70,12,K)
        shape='outer_left' if k>0 else 'outer_right'
        for h in (71,73,75,77):
            s.set(x,h,12,'smooth_quartz_stairs[facing=north,half=bottom,shape='+shape+']' if h==71 else Q)
            s.set(x,h+1,12,'smooth_sandstone_stairs[facing=north,half=top,shape='+shape+']')
        s.set(x,79,12,Q)


def fw_balcony(s):
    """高栏在明间，前出低窗栏三格。端座双联，次间各四小柱。"""
    s.box(-12,79,10,12,79,13,Q)
    s.box(-6,79,14,6,79,16,Q)
    for k in PAIR:
        s.box(k*4,79,15,k*6,79,16,C)
        s.box(7*k,79,12,11*k,79,12,K)
        # 望柱双面，外栏叠涩，侧面短栏接回窗前。
        for x in (5,6):
            s.col(k*x,80,16,81,C)
            s.set(k*x,82,16,K)
            s.set(k*x,83,16,'sandstone_wall' if x==5 else F)
            s.set(k*x,84,16,F if x==5 else 'sandstone_wall')
        for z in (14,15):
            s.set(6*k,80,z,F)
            s.set(6*k,81,z,'smooth_sandstone_slab')
        for z in (11,12):
            s.set(12*k,80,z,F)
            s.set(12*k,81,z,CAP)
        for x in (6,12):
            s.col(x*k,80,13,81,C)
            s.set(x*k,82,13,'sandstone_wall')
        for x in range(7,12):
            if x!=9:s.set(k*x,80,13,F if x in (8,10) else 'sandstone_wall')
            s.set(k*x,81,13,QT)
        # 明间连续八个瓶形栏心，中央留望孔，下加半格石边。
        for x in range(1,5):
            s.set(k*x,80,16,F if x%2 else 'sandstone_wall')
            s.set(k*x,81,16,'sandstone_wall' if x%2 else F)
            s.set(k*x,82,16,QT)
    s.set(0,80,16,QT)
    s.set(0,82,16,QT)


def fw_apron(s):
    """方外观门阶横栏。铜版八的托花轴、透雕和岸脚，分开计桥端花瓶。"""
    for k in PAIR:
        outward=1 if k>0 else 3
        inward=4-outward
        # 两幅横栏各有五处托花。近门一段短，外三段等距，最外的卷脚另占一格。
        for x in range(8,29):
            u=k*x
            s.set(u,68,20,G if x%5 else K)
            s.set(u,69,20,Q)
            # 门阶前的双层压边仅出一格，下收水岸。背面仍贴原踏面。
            if x>=9:
                s.set(u,68,21,G)
                fw_step(s,u,69,21,0,True)
                # 东端岸线在末一跨内退两次，只以石包原有干土，不伸入河槽。
                if k>0 and x>=23:
                    edge=22 if x<=25 else 21
                    s.set(u,66,edge,'tuff')
                    s.set(u,67,edge,'andesite')
                if x<=22:
                    s.set(u,68,22,'andesite' if x%3 else 'tuff')
                    s.set(u,68,23,'tuff' if x%3 else 'andesite')
            if x in (9,12,17,22,27):
                # 中座带三瓣花和两卷叶。外一座为端头翻叶，不向阶面增设新柱。
                s.set(u,70,20,'sandstone_wall' if x in (17,27) else C)
                s.set(u,71,20,'chiseled_sandstone' if x==17 else 'diorite_wall' if x in (9,12,22) else J)
                s.set(u,72,20,C)
                if x in (12,17,22):
                    s.set(u,73,20,'sandstone_wall')
                    s.set(u,74,20,S if x!=17 else 'chiseled_sandstone')
                    s.set(u,75,20,'potted_flowering_azalea_bush' if x==17 else 'potted_azalea_bush')
                else:
                    s.set(u,73,20,K)
                    s.set(u,74,20,'potted_azalea_bush')
            elif x==8:
                s.set(u,70,20,CAP)
            elif x==28:
                fw_step(s,u,70,20,inward,False,'smooth_sandstone')
                fw_step(s,u,71,20,inward,True)
            elif x in (10,11):
                fw_step(s,u,70,20,inward if x==10 else outward)
                s.set(u,72,20,QT)
            else:
                # 跨中下垂，叶梢在下槛上反卷。扶手与卷叶之间透空。
                j=(x-12)%5
                toward=inward if j<=2 else outward
                if j in (1,4):
                    fw_step(s,u,70,20,toward,False,'smooth_sandstone')
                    fw_step(s,u,71,20,toward,True,'smooth_quartz' if x in (16,18) else 'smooth_sandstone')
                    fw_step(s,u,72,20,toward)
                    if x in (16,18,26): s.set(u,73,20,CAP)
                else:
                    s.set(u,70,20,CAP if x in (15,19,24) else QT)
                    s.set(u,72,20,QT)
        # 端花下的石叶折向水面，桥头与横栏之间不续跨口的栏杆。
        for x in (17,27):
            s.set(x*k,70,21,CAP)
            fw_step(s,x*k,72,21,0,True,'smooth_sandstone')


def fw_detail191(s):
    """方外观铜版八。横栏五座中的中花、外高瓶和端卷，保留背侧梯口。"""
    for k in PAIR:
        out = 1 if k > 0 else 3
        # 花梢在第四座抬高，末座降回中座。内二座和转向桥面的瓶不动。
        s.set(22*k,74,20,'sandstone_wall')
        s.set(22*k,75,20,S)
        s.set(22*k,76,20,'potted_azalea_bush')
        s.set(27*k,73,20,'sandstone_wall')
        s.set(27*k,74,20,'chiseled_sandstone')
        s.set(27*k,75,20,'potted_flowering_azalea_bush')
        # 水面一侧的中花下有左右对卷。两叶夹起，下留腰，上接三瓣。
        for i in PAIR:
            u = k*(17+i)
            fw_step(s,u,70,21,out if i > 0 else 4-out,False,'smooth_sandstone')
            s.set(u,72,21,QT)
        # 末跨的扶手比中跨下垂更深。上半砖嵌入两肩的倒卷，仍留一格净孔。
        for x in (24,25):
            s.set(k*x,72,20,A)
            s.set(k*x,71,20,'smooth_quartz_slab[type=top]')
        # 端座外一斜肩接回卷足，石叶在下槛上只向内翻。压边与踏面原宽。
        fw_step(s,28*k,72,20,4-out)
        fw_step(s,26*k,70,21,4-out,False,'smooth_sandstone')
        fw_step(s,27*k,70,21,out)
        fw_step(s,27*k,71,21,0,True,'smooth_sandstone')
        s.set(27*k,72,21,QT)


def fw_roof(s):
    """二重庑殿。上下两坡间露一圈瘦腰，上层收至十五格正脊。"""
    # 断面记录屋顶的半格高程。下裙檐比上坡浅，筒瓦、檐边取填彩本紫红。
    for a,c,y,heights in ((17,12,92,(0,1,1,2,3)),(13,8,95,(0,0,1,1,2,2,3,4,5))):
        for j,h in enumerate(heights):
            w=a-round((a-7)*j/c) if c==8 else a-j
            d=c-j
            u=y+h//2
            # 瓦沿圈铺，换高时补一层承瓦，坡下留空。最上一圈合为正脊。
            tile=R if h%2 else 'red_nether_brick_slab'
            for k in PAIR:
                if j==0 or h//2>heights[j-1]//2:
                    s.box(-w,u-1,k*d,w,u-1,k*d,R if j else K)
                    s.box(k*w,u-1,-d,k*w,u-1,d,R if j else K)
                s.box(-w,u,k*d,w,u,k*d,tile)
                s.box(k*w,u,-d,k*w,u,d,tile)
            if j==0:
                for i in range(4):
                    t=s.at(0,0,i)
                    span,v=(d,w) if i%2 else (w,d)
                    for x in range(1-span,span):
                        fw_step(t,x,y-1,v,0,True)
                        t.set(x,y,v,'nether_brick_slab' if x%2 else 'red_nether_brick_slab')
            # 脊条与两端洋式卷头。
            for k in PAIR:
                for m in PAIR:
                    s.set(w*k,u,d*m,K if h%2 else CAP)
                    if not j:
                        s.set(w*k,u,d*m,C)
                        s.set(w*k,u+1,d*m,'sandstone_wall')
                        fw_step(s,w*k,u+2,d*m,3 if k>0 else 1,False,'smooth_sandstone')
                        s.set((w-1)*k,u,d*m,K)
                        fw_step(s,(w-1)*k,u+1,d*m,1 if k>0 else 3,False,'smooth_sandstone')
    # 第八幅，正脊端部向内卷，中央花叶从两边相向围起。
    s.box(-7,98,0,7,98,0,Q)
    for k in PAIR:
        inward=3 if k>0 else 1
        s.set(k*7,99,0,C)
        fw_step(s,k*8,99,0,inward,True,'smooth_sandstone')
        fw_step(s,k*8,100,0,inward)
        s.set(k*7,100,0,CAP)
        fw_step(s,k*6,99,0,1 if k>0 else 3,False,'smooth_sandstone')
        s.set(k*3,99,0,CAP)
        fw_step(s,k*2,99,0,inward,False,'smooth_sandstone')
        s.set(k,99,0,C)
        fw_step(s,k,100,0,inward)
        for m in PAIR:
            fw_step(s,k,99,m,inward,True,'smooth_sandstone')
    s.col(0,99,0,100,C)
    s.set(0,101,0,'sandstone_wall')


def fw_roundels(s):
    # 卷4文件页201记室内石碑。卷152页217可见两圆形文字图。
    # 只留圆石轮廓。层位、墙面、高度皆推拟，不猜原文笔画或另增两石。
    for v in (-4,4):
        t=s.at(-15,v,3)
        for x in range(-2,3):
            h=2 if abs(x)<2 else 1
            t.col(x,75-h,0,75+h,G)
            t.col(x,75-h,1,75+h,Q)
            if abs(x)<2:
                t.col(x,74,1,76,T)
            if x:
                for k in PAIR:
                    fw_step(t,x,75+k*h,1,3 if x>0 else 1,k<0)
        t.set(0,75,1,T)


def fw_inside(s):
    """照三开间分内檐，保留通厅。石刻以外的地毯、案几、灯具均是陈设推拟。"""
    for y,h in ((71,79),(80,91)):
        tint='red_carpet' if y==71 else 'cyan_carpet'
        for k in PAIR:
            # 内柱贴墙，露出中间偏西的两块石面。通道不设户扇或屏风。
            for j in PAIR:
                a=s.at(0,0,0 if j>0 else 2)
                for x in (5,14):
                    a.col(k*x,y,9,h-2,J)
                    a.set(k*x,y,9,G)
                    a.set(k*x,y+1,9,K)
                    a.set(k*x,h-3,9,C)
                    a.set(k*x,h-2,8,'smooth_quartz_slab[type=top]')
                a.box(3*k,y,9,14*k,y,9,K if y==71 else D)
                if y==71:
                    a.box(k*6,y+1,9,k*10,y+1,9,'smooth_sandstone_slab')
                if j>0 or y==71:
                    a.col(k*2,y,9,76 if y==71 else 85,BR)
                    a.set(k*2,y+1,9,'waxed_exposed_cut_copper')
                    a.set(k*2,y+2,9,'waxed_weathered_cut_copper')
                # 贴墙窗套内侧。两层窗槛高度不同。
                c=8 if y==71 and j>0 else 9
                if y==80:
                    a.box(6*k,88,9,12*k,88,9,K)
                    a.box(7*k,89,9,11*k,89,9,'smooth_quartz_slab')
                    a.set(9*k,89,9,C)
                    for i in (7,11):
                        a.col(k*i,81,9,87,J)
                        a.set(k*i,87,9,C)
                    a.box(8*k,85,9,10*k,85,9,'dark_oak_trapdoor[half=top]')
                    if j>0:
                        # 十字交点不中断竖梃。两侧横枨止于梃旁。
                        a.set(9*k,85,9,'dark_oak_fence')
                else:
                    for i in (-2,2):
                        a.col(k*c+i,73,9,75,Q)
                        fw_step(a,k*c+i,76,9,1 if i<0 else 3)
                    a.box(k*c-1,77,9,k*c+1,77,9,K)
                    if j>0:
                        # 图八下窗每半约三小列，粗中缝显著。以一梃和左右两窄片折合。
                        for v in (-1,1):
                            a.col(k*c+v,73,9,75,GL)
                        a.col(k*c,73,9,76,'dark_oak_fence')
            # 三间顺着壁柱平分，内檐取短托和两道折线。
            for x in (5,14):
                s.box(k*x,h-1,-9,k*x,h-1,9,D)
                for v in (-7,7):
                    s.box(k*x,h-2,v,k*x,h-2,v+(1 if v>0 else -1),K)
            for z in (-8,8):
                s.box(5*k,h-1,z,13*k,h-1,z,D)
            if y==80:
                # 上层的侧门同样装向里收的折叶和浅窗套。
                a=s.at(15*k,0,3 if k>0 else 1)
                a.box(-2,86,-1,2,86,-1,'smooth_sandstone_slab[type=top]')
                a.box(-2,87,-1,2,87,-1,Q)
                for j in PAIR:
                    a.col(j*3,80,-1,87,J)
                    a.set(j*3,80,-1,G)
                    a.set(j*3,87,-1,C)
            # 暗木窄几靠北，石面前不摆放器物。
            t=s.at(9*k,-7)
            t.box(-2,y,0,2,y,0,'dark_oak_slab[type=top]')
            for j in PAIR:
                fw_step(t,2*j,y,0,1 if j>0 else 3,True,'dark_oak')
            t.set(-k,y+1,0,'blue_glazed_terracotta')
            t.set(-k,y+2,0,'diorite_wall')
            t.set(2*k,y+1,0,'potted_blue_orchid')
            # 以编边界定两块席，中心留出从南门及侧门回望的通道。
            for i in range(5,12):
                for z in range(-4,5):
                    edge=min(i-5,11-i,4-abs(z))
                    color=tint
                    if not edge:color='brown_carpet' if y==71 else 'gray_carpet'
                    if i in (6,10) and abs(z)==3:color='yellow_carpet'
                    if abs(i-8)+abs(z)==2:color='orange_carpet' if y==71 else 'light_blue_carpet'
                    s.set(k*i,y,z,color)
        # 中间抬梁下留一灯。梁底以下仍可步行。
        s.box(-4,h-1,-8,4,h-1,-8,D)
        s.box(-4,h-1,8,4,h-1,8,D)
        for x in (-10,0,10):
            for v in (-6,6):
                s.box(x-3,h-1,v,x+3,h-1,v,'birch_slab[type=top]')
            for k in PAIR:
                s.box(x+3*k,h-1,-5,x+3*k,h-1,5,'birch_slab[type=top]')
            s.set(x,h-1,0,C)
        light(s,0,0,h,2 if y==71 else 3)
    fw_roundels(s)


def fw_turn(s,k):
    """1870年前后斜照可见的内阶卷纹。只替原栏身、台边与下部壁框，不碰阶面。"""
    # 平台内收一块素面方框，上方两件并列窄雕石坐在共同压脚上。
    for x in range(17,22):
        s.col(k*x,70,2,78,K if x in (17,21) else S)
        s.set(k*x,70,2,Q)
        s.set(k*x,78,2,Q)
        s.set(k*x,79,2,C if x in (17,21) else Q)
    for x in (17,21):
        s.col(k*x,71,3,77,J)
        s.set(k*x,70,3,K)
        s.set(k*x,78,3,K)
    for x in range(18,21):
        fw_step(s,x*k,71,3,0)
        fw_step(s,x*k,77,3,0,True)


def fangwai_stair(s,k):
    """图47、48与第八幅。楼侧门先出平段，再绕过半环，末端内折向门前。"""
    # 图48以上门侧边至弧心约六格，弧带外半径约十一格。
    # 斜向压格时内弧级距较短，用四邻限制相邻两格的级高差。
    deck={(x,z) for x in range(21,33) for z in range(-5,19)
          if 5.75<=hypot(x-21,z-7)<=11.5}
    deck.update((x,z) for x in range(16,22) for z in range(-3,2))
    deck.update((x,z) for x in range(18,22) for z in range(13,19))
    drop={(x,z):(round(22*atan2(x-21,7-z)/pi) if x>=21 else 22 if z>=13 else 0)
          for x,z in deck}
    # 只将过陡的一级错开，不改上下平台及中线长度。
    for _ in range(22):
        altered=False
        for x,z in sorted(deck):
            j=min(drop.get(t,22) for t in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)))+1
            if drop[x,z]>j:
                drop[x,z]=j
                altered=True
        if not altered:break
    for (x,z),j in sorted(drop.items()):
        y=79-(j+1)//2
        s.col(k*x,68,z,y,S)
        s.set(k*x,y,z,Q)
        if j%2:s.set(k*x,y+1,z,QT)
    # 内弧细卷、外弧花板。内外栏在平台各有起止柱，不横封通道。
    for x,z in sorted(border(deck)):
        if x<16 or x==17 and 13<=z<=18:continue
        j=min(drop.get(t,22) for t in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)))
        y=79-(j+1)//2
        inside=hypot(x-21,z-7)<8
        # 阶身下的弧墙用壁框和横线收边，近上口留出平直平台。
        s.col(k*x,68,z,y,K if inside else S)
        for b in (69,70,y-1):
            if 68<b<y:s.set(k*x,b,z,G if b==69 else Q)
        if y>73 and (x+z)%5==0:s.col(k*x,71,z,y-2,J)
        s.set(k*x,y,z,C if (x+z)%5==0 else Q)
        # 第八幅内弧贯穿的细卷和外弧上半程花板不同。立瓶按铜版分区，
        # 透雕以交错的栏心、带铜色的反卷表示。走道不加宽也不挪动。
        u=k*x
        if x==16 or x==18 and z>9 or x==21 and z<0 or (not inside and x>=30 and z==7):
            s.col(u,y+1,z,y+2,C)
            s.set(u,y+3,z,'sandstone_wall')
            s.set(u,y+4,z,CAP)
        elif z==2 and 17<=x<=21:
            if x<20:
                s.set(u,y+1,z,F)
                s.set(u,y+2,z,QT)
            else:
                s.set(u,y+1,z,C)
                s.set(u,y+2,z,J)
                s.set(u,y+3,z,K if x==20 else QT)
                if x==20:
                    s.set(u,y+4,z,'sandstone_wall')
                    s.set(u,y+5,z,QT)
        elif not inside and z<=7:
            # 高段外侧的实心浮雕栏板，沿弧线分片。
            # 外栏两段花板各有中花与两翼，三个瓶座在两端与转折。
            # 临门的平直短板只随压顶，不把折角余格重复当作一段。
            middle=x==27 and z<0
            core=(x,z) in ((24,-5),(31,1))
            leaf=(x,z) in ((23,-5),(25,-4),(31,0),(32,2))
            s.set(u,y+1,z,K if not core else C)
            s.set(u,y+2,z,C if core else K if leaf else S)
            s.set(u,y+3,z,QT if j%2 else Q)
            if middle:
                s.set(u,y+3,z,C)
                s.set(u,y+4,z,'sandstone_wall')
                s.set(u,y+5,z,QT)
        elif inside and 22<=x<=26 and 2<=z<=12:
            # 第八幅、早期侧照。内弧反卷上下相承，透孔跟着级线下行。
            # 每两个轴位合一反卷，西侧反向。将栏根留在既有弧墙上。
            order=((22,2),(23,2),(24,3),(25,3),(25,4),(26,5),(26,6),
                   (26,7),(26,8),(26,9),(25,10),(25,11),(24,11),(23,12),(22,12))
            i=order.index((x,z))
            f=(1 if k>0 else 3) if i<4 else 2 if i<11 else (3 if k>0 else 1)
            if i%2==0:
                s.set(u,y+1,z,'sandstone_wall')
                fw_step(s,u,y+2,z,f,True,'smooth_sandstone')
            else:
                fw_step(s,u,y+1,z,(f+2)%4,False,'waxed_exposed_cut_copper')
                s.set(u,y+2,z,F)
                s.set(u,y+3,z,QT)
        else:
            # 内侧透雕一直落到阶脚，外侧在半途变作透雕。
            high=(z+2*x)%3
            s.set(u,y+1,z,K if x==33 else F if high==1 else 'sandstone_wall')
            if high==0:
                s.set(u,y+2,z,C)
                s.set(u,y+3,z,CAP)
            else:
                fw_step(s,u,y+2,z,0 if x>23 else (1 if k>0 else 3),
                        high==1,'waxed_exposed_cut_copper' if high==1 else 'smooth_sandstone')

    # 图48两处小方心。第八幅可辨壁框前有两道窄长的尖顶轮廓，
    # 按折面转译，未给这两物定名，不猜有水从这里喷出。
    t=s.at(k*21,7)
    t.box(0,68,-1,k,69,0,K)
    t.box(0,70,-1,k,70,0,QT)
    t.set(0,70,0,C)
    t.col(0,71,0,76,'andesite')
    for h in (71,73,75):
        fw_step(t,k,h,0,3 if k>0 else 1,h==73,'andesite')
    t.set(0,77,0,'andesite_wall')
    # 阶脚前与门阶之间留出回旋，避开原水岸和原桥。
    for x in range(4,18):
        for z in range(13,20):
            if s.get(x*k,68,z) is None:s.set(x*k,68,z,G if z%3==0 else K)



def court_gate(t,w,brick):
    # 图73、986号院前短墙。砖门楼的进深、券面与檐饰按比例推定。
    wall(t,-w,0,w,0,5,K)
    t.box(-4,69,-1,4,76,1,brick)
    arch(t,0,69,1,2,6,A,Q,3)
    for k in PAIR:
        t.col(k*4,69,2,76,G)
        t.set(k*4,75,2,C)
        t.set(k*4,76,2,Q)
        t.col(2*k,69,0,72,D)
    t.box(-5,77,-2,5,77,2,G)
    t.box(-4,78,-1,4,78,1,'deepslate_tiles')
    t.box(-4,79,0,4,79,0,K)
    t.set(0,76,2,C)
    t.path(0,-3,0,3,1)


def back_court(t,warehouse=False):
    """图73两座北院与图69所示库院均留南向院口。屋后不再穿门。"""
    w=17 if warehouse else 15
    mat=Y if warehouse else K
    t.box(5-w,68,-4,w-5,68,14,S)
    t.path(0,-4,0,16,1)
    t.path(4-w,4,w-4,4,1)
    for k in PAIR:
        a=t.at(k*(w-4),4,3 if k<0 else 1)
        # 向院开门，外侧留三窗。西洋库房的西山墙对北水池。
        storey(a,9,4,69,9,3,1,((1,),(),(),()),mat)
        roof(a,10,5,78,4)
        light(a,0,0,77,2)
        for i in PAIR:
            a.box(i*6,69,-2,i*7,69,0,D)
            for z in (-2,0):
                a.set(i*6,70,z,'barrel' if warehouse else 'birch_slab')
            if warehouse:
                a.set(i*7,70,-1,'barrel')
        if warehouse and k<0:
            r=a.at(0,0,2)
            for x in (-6,0,6):
                screen_window(r,x,71,4,1,5)
                for y in (71,73,75):
                    r.set(x,y,5,'dark_oak_fence')
        t.col(k*(w-1),69,14,74,G)
    hall=t.at(0,-9)
    storey(hall,w,5,69,9,5,1,((2,),(),(),()),mat if warehouse else S)
    roof(hall,w+1,6,78,3)
    for k in PAIR:
        light(hall,k*7,0,77,3)
        hall.box(4*k,69,-3,(w-3)*k,69,-2,D)
        for x in range(5,w-2,3):
            hall.set(k*x,70,-2,'barrel' if warehouse else 'flower_pot')
    court_gate(t.at(0,14),w,M if warehouse else 'stone_bricks')


def depot_window(t, wing=False, shade=False):
    # 卷160，第六幅。窄框嵌直窗，槛下有浅方心，上楣两肩各伸出一段。
    t.box(-2,71,0,2,77,0,K)
    t.box(-1,72,0,1,76,0,'light_gray_stained_glass')
    # 图六左翼三窗和转角一窗，窗心两列三层。横带落在两侧石框，
    # 中梃贯穿上下。中心小花的刻线在半米格里仅靠交点的深浅提示。
    t.col(0,72,1,76,'dark_oak_fence')
    for k in PAIR:
        t.col(2*k,72,1,76,'sandstone_wall')
        t.col(2*k,72,0,76,Y)
        t.set(2*k,71,1,C)
        t.set(2*k,77,1,C)
        for y in (73,75):
            t.set(k,y,1,'dark_oak_fence_gate[facing='+('east' if t.i%2 else 'north')+']')
        for y in (72,74,76):
            t.set(k,y,1,'iron_bars')
    t.box(-1,71,1,1,71,1,S)
    t.set(0,71,1,'chiseled_sandstone')
    t.box(-1,77,1,1,77,1,K)
    t.set(0,78,1,'chiseled_sandstone')
    for k in PAIR:
        side=('east','south','west','north')[(t.i+(2 if k>0 else 0))%4]
        t.set(k,78,1,'smooth_sandstone_stairs[facing='+side+']')
    if not wing: return
    # 图六西面三窗。五格一心，外套宽约四格。相邻框不能并为一道实墙。
    # 门板取其薄片轮廓，充窄石条。上下两肩出头，槛下露出浅壁。
    for k in PAIR:
        face=('west','north','east','south')[(t.i+(2 if k>0 else 0))%4]
        t.col(2*k,71,0,76,S)
        for y in range(71,77):
            wood='birch' if y in (71,74,76) else 'spruce'
            t.set(2*k,y,1,wood+'_trapdoor[open=true,facing='+face+']')
        t.set(2*k,77,0,S)
        t.set(2*k,77,1,'birch_trapdoor[open=true,facing='+face+']')
        t.set(k,71,1,K)
    t.set(0,71,1,C)
    t.set(0,78,1,C)
    if shade:
        # 西翼南端窗右半在图六、设色本均深暗无棂。作暗面，不断言扇的开闭。
        t.col(1,72,0,76,'gray_stained_glass')
        t.col(1,72,1,76,'dark_oak_trapdoor[facing=south,open=true]')


def depot_hatch(t):
    # 向院的明间。厚扇分开后靠内侧收放，保留三格通行。
    t.box(-2,69,0,2,76,0,D)
    t.box(-1,69,0,1,74,0,A)
    for k in PAIR:
        t.col(2*k,69,1,75,K)
        t.set(2*k,69,1,G)
        t.set(2*k,75,1,C)
        t.box(2*k,69,-2,2*k,74,-1,'spruce_planks')
        for y in (70,74): t.box(2*k,y,-2,2*k,y,-1,D)
    t.box(-1,76,0,1,76,0,'birch_fence')
    t.box(-1,75,1,1,75,1,'cut_sandstone_slab[type=top]')
    t.set(0,77,1,C)
    for k in PAIR: t.set(k,77,1,CAP)


def depot_hip(t,w,d):
    # 垂脊起翘，饰件居正脊两端。用半砖压低瓦口，背面同形推拟。
    for y in (79,80):
        e=y-79
        t.box(-w-e,y,-d-e,w+e,y,d+e,G if e==0 else K)
    for x in range(-w-1,w+2):
        for z in range(-d-1,d+2):
            i=min(w+1-abs(x),d+1-abs(z))
            hip=(w+1-abs(x))==(d+1-abs(z))
            level=(0,1,2,3,5,7,9)[i]
            h=81+level//2
            # 转角相交处让低翼屋瓦止于正房坡面，避免垂脊穿出。
            if t.get(x,h+1,z) in (R,BR): continue
            t.col(x,81,z,h,BR if hip else R)
            if level%2: t.set(x,h+1,z,'waxed_exposed_cut_copper_slab' if hip else 'red_nether_brick_slab')
    y=81+(7 if d==4 else 9)//2
    t.box(d-w,y+1,0,w-d,y+1,0,BR)
    for k in PAIR:
        x=(w-d)*k
        t.set(x,y+2,0,C)
        t.set(x,y+3,0,'sandstone_wall')
        t.set(x,y+4,0,CAP)


def depot_room(t,w,d,main=False):
    timber='stripped_spruce_log[axis=%s]'%('x' if t.i%2 else 'z')
    t.box(-w,68,-d,w,68,d,'polished_andesite')
    for j in range(4):
        v=t.at(0,0,j)
        a,c=(w,d) if j%2==0 else (d,w)
        v.box(-a,69,c,a,70,c,'polished_granite')
        v.box(-a,71,c,a,78,c,'yellow_terracotta')
        v.box(-a,78,c,a,78,c,S)
        v.col(a,69,c,78,D)
        v.col(-a,69,c,78,D)
        v.set(a,69,c,G)
        v.set(-a,69,c,G)
    # 图69北房五间，东西配房由南北向屋脊收至东西向屋脊下。
    for k in PAIR:
        for x in ((3,9) if main else (3,)):
            t.box(k*x,77,-d,k*x,78,d,timber)
            t.col(k*x,69,d-1,76,D)
            t.set(k*x,69,d-1,G)
            t.col(k*x,69,1-d,76,D)
            t.set(k*x,69,1-d,G)
    if main:
        for i in (-6,6):
            depot_window(t.at(i,d))
        for x in (-13,-6,0,6,13):
            t.box(x-1,75,-d,x+1,76,-d,'iron_bars')
            t.box(x-1,77,-d,x+1,77,-d,K)
        depot_hatch(t.at(0,d))
    else:
        for x in (-5,0,5):
            depot_window(t.at(x,d),wing=True)
        # 第六幅南端一窗。后端接北房，不向外另开。
        depot_window(t.at(w if t.i==1 else -w,0,3 if t.i==1 else 1),wing=True,shade=t.i==1)
        depot_hatch(t.at(0,-d,2))
        for x in (-6,6): depot_window(t.at(x,-d,2))
    depot_hip(t,w,d)
    if not main:
        # 样986两翼在北房以南各分两段。分界横过门窗中线，
        # 只在屋内接一道横梁。柱头纵木承托梁端，分界不解作隔墙。
        for k in PAIR:
            t.box(-3,76,3*k,3,76,3*k,'stripped_dark_oak_log[axis=z]')
            t.set(0,75,3*k,D)
            t.set(0,75,2*k,'spruce_stairs[facing='+('west' if (k>0)==(t.i==1) else 'east')+',half=top]')
        t.box(0,76,-2,0,76,2,timber)
        t.box(0,77,-3,0,77,3,timber)
        # 图六西配房南、西两坡的薄瓦口和反曲角，北端接正房不重叠。
        # 看不到的东配房按对应位置对称推拟。每格兼作约两垄瓦。
        u=1 if t.i==1 else -1
        for i in range(-w+1,w+2):
            x=i*u
            for k in PAIR:
                z=(d+1)*k
                if i>=w:
                    t.set(x,82,z,BR if i==w+1 else 'red_nether_brick_slab')
                elif i>=-w+3:
                    t.set(x,80,z,'smooth_sandstone_stairs[half=top,facing='+('east' if k*u>0 else 'west')+']')
                if i>=-w+3:
                    t.set(x,81+(i>=w),z+k,'red_nether_brick_slab')
        x=u*(w+1)
        for z in range(-d,d+1):
            t.set(x,80,z,'smooth_sandstone_stairs[facing=north,half=top]')
            if abs(z)==d:t.set(x,82,z,'red_nether_brick_slab')
            t.set(x+u,81+(abs(z)==d),z,'red_nether_brick_slab')
        for k in PAIR:
            t.set(x+u,82,k*(d+1),'red_nether_brick_slab')
            t.set(x+u,82,k*(d+2),'red_nether_brick_slab')
        if t.i==1:
            # 第六幅，西配房外侧。西面三窗同落在一条深色裙墙上，墙脚转过南角。
            # 横宽约十九格，裙高近三格。下出一线浅色石脚，两端竖带与裙墙相接。
            # 深浅借刻线密度表示，石种未详。只做西翼可见的两面。
            for x in range(-w,w+1):
                t.set(x,69,d+1,'smooth_sandstone_stairs[half=top,facing=east]')
                t.col(x,70,d+1,71,'polished_andesite')
            for k in PAIR:
                t.col(k*w,72,d+1,78,'polished_andesite')
                t.col(k*(w-1),72,d,77,S)
                t.col(w,72,k*(d-1),77,S)
            # 窗上浅檐带连续至墙角，角下仍露出原深边。
            t.box(-w,79,d+1,w,79,d+1,'polished_diorite_slab[type=top]')
            for k in PAIR:t.set(k*w,79,d+1,G)
            for z in range(1-d,d+2):
                t.set(w+1,69,z,'smooth_sandstone_stairs[half=top,facing=north]')
                t.col(w+1,70,z,71,'polished_andesite')
            # 第六幅西面三窗和南端一窗。深裙收在浅方心之下。
            # 压住裙墙顶的一格，上半作横槛，下半露出退入半格的浅壁。
            # 额心借薄钮点出，肩上两卷沿用原形。东翼未见，不随补。
            for x in (-5,0,5):
                t.box(x-1,71,d+1,x+1,71,d+1,'polished_diorite_stairs[half=top,facing=east]')
                t.set(x,78,d+2,'birch_button[face=wall,facing=west]')
            t.box(w+1,71,-1,w+1,71,1,'polished_diorite_stairs[half=top,facing=north]')
            t.set(w+2,78,0,'birch_button[face=wall,facing=south]')
            # 西坡垄从正脊与斜脊交界顺坡落到瓦口。半米格合并约四垄。
            # 两处垂脊交点的瓶顶从窄颈转入鼓腹，顶上小珠仅借薄石钮。
            for x in range(-w,w+1):
                t.set(x,81,d+2,R if x%2==0 else 'red_nether_brick_slab')
                if x%2:continue
                for z in range(1,d+2):
                    if abs(x)>=w-d+z:continue
                    h=(84,83,83,82,82)[z-1]
                    if t.get(x,h,z)=='red_nether_brick_slab':
                        t.set(x,h,z,R)
                    elif t.get(x,h,z) in (A,None) and t.get(x,h-1,z)==R:
                        t.set(x,h,z,'red_nether_brick_slab')
            for k in PAIR:
                x=(w-d)*k
                t.set(x,88,0,'chiseled_sandstone')
                t.set(x,89,0,'stone_button[face=floor,facing=west]')
    for x in ((0,-11,11) if main else (-5,5)):
        t.set(x,78,0,O)
        t.set(x-1,78,0,D)
        t.set(x+1,78,0,D)
        t.set(x,77,0,'dark_oak_slab[type=top]')


def depot_rack(t,n):
    # 史料未见逐件库单。用分层木架、包裹与有箍的木桶表示贮物，留空取用面。
    for x in (-n,n):
        t.col(x,69,0,73,'stripped_dark_oak_log')
        t.set(x,69,1,'spruce_planks')
    for y in (69,71,73):
        t.box(1-n,y,0,n-1,y,0,'spruce_slab[type=top]')
    for i in range(1-n,n):
        t.set(i,70,0,'barrel[facing=up]' if i%3 else 'spruce_planks')
        if (i+n)%3==1: t.set(i,72,0,'brown_wool' if i<0 else 'light_gray_wool')


def aviary_depot(t):
    # 故宫图书馆样986号，院体不移。北房五间，两翼各与北房共一条缝。
    t.box(-17,68,-15,17,68,14,S)
    for x in range(-8,9):
        for z in range(-4,15):
            if x in (-7,-2,2,7) or z in (-3,2,7,12): t.set(x,68,z,K)
    hall=t.at(0,-10)
    depot_room(hall,17,5,True)
    for k in PAIR:
        a=t.at(k*13,4,1 if k<0 else 3)
        depot_room(a,9,4)
        # 侧房的三窗对应外立面。北两角经房内通至后排。
        t.box(k*12,69,-5,k*14,74,-5,A)
        t.box(k*12,75,-5,k*14,75,-5,D)
        t.box(k*11,68,-6,k*15,68,-4,G)
        for z in (-4,4):
            depot_rack(a.at(z,2,2),2)
        depot_rack(hall.at(k*6,-4),2)
        depot_rack(hall.at(k*13,-4),2)
        t.box(k*11,68,14,k*17,68,14,G)
        for i in (-2,2):
            t.set(k*(13+i),69,14,G)
        # 明间两侧放两张低案，靠墙留出通道。
        for i in (5,8):
            hall.set(k*i,69,1,'dark_oak_fence')
        hall.box(k*5,70,1,k*8,70,1,'spruce_slab')
    depot_rack(hall.at(0,-4),2)
    # 图六从西南角往里看，窗后有短门罩，南墙门心只取图69的位置。
    g=t.at(0,14)
    g.box(-9,69,0,9,70,0,PINK)
    g.box(-9,71,0,9,74,0,Y)
    g.box(-9,75,0,9,75,0,K)
    g.box(-9,76,0,9,76,0,'red_nether_brick_slab')
    g.box(-3,69,0,3,76,0,K)
    g.box(-1,69,0,1,74,0,A)
    for k in PAIR:
        g.col(2*k,69,1,75,J)
        g.set(2*k,69,1,G)
        g.set(2*k,75,1,C)
        g.col(2*k,69,-1,74,D)
        g.set(k,76,1,C)
        g.set(k,77,1,QT)
    g.box(-1,75,0,1,75,1,S)
    # 第六幅西翼转角后露小门罩，门旁成对长条暗心。未见穿透，
    # 用浅色墙里的深木嵌条。门罩两肩下卷，顶起一枚贝状高心。
    for k in PAIR:
        g.col(3*k,71,0,74,D)
        g.set(3*k,72,0,'stripped_spruce_log')
        g.set(3*k,73,0,'stripped_spruce_log')
        g.set(3*k,72,1,'sandstone_wall')
        g.set(3*k,73,1,'sandstone_wall')
        g.set(3*k,75,1,CAP+'[type=top]')
        g.set(2*k,76,1,'smooth_sandstone_stairs[facing='+('east' if k<0 else 'west')+']')
        g.set(2*k,72,0,C)
    g.set(0,76,1,K)
    g.set(0,77,1,'chiseled_sandstone')
    g.set(0,78,1,CAP)
    g.set(0,77,0,QT)
    # 门外可见短踏跺，地坪标高无尺寸。折成外伸一层半格，保留院内原站。
    for n,h in ((1,1),(2,2),(3,1)):
        # 图六门下短台的圆头压边和内心。踏面仍随原有半级，刻线不作新增阶数。
        for x in range(-h,h+1):
            g.set(x,69,n,QT if n==3 or abs(x)==h else 'smooth_sandstone_slab')
    # 门里一边有三片浅方心，另一边是通长密排线。只在侧口分明暗，
    # 不在门道放闭扇。两个束腰竖心向上止于门罩下，墙面不穿孔。
    for y in range(69,75):
        g.set(-2,y,0,C if y in (69,72,74) else S)
        g.set(2,y,0,'stripped_dark_oak_log')
    for k in PAIR:
        g.set(3*k,71,1,'smooth_sandstone_stairs[facing=north]')
        g.set(3*k,74,1,'smooth_sandstone_stairs[facing=north,half=top]')
        g.set(2*k,75,2,'smooth_sandstone_stairs[half=top,facing=north]')
        g.set(2*k,76,2,'chiseled_sandstone')
        fw_step(g,k,76,2,1 if k<0 else 3,False,'smooth_sandstone')
        fw_step(g,k,77,1,1 if k<0 else 3)
    g.set(0,76,2,C)
    g.set(0,77,2,'smooth_quartz_stairs[facing=north]')
    t.path(0,12,0,17,1)


def aviary_side_house(t,k):
    # 图48与样986号同见墙外三格。两房相向，居中入。屋顶、院内使用均无确证。
    base='stone_bricks'
    lintel='stripped_spruce_log[axis=x]'
    beam='stripped_dark_oak_log[axis=z]'
    post='stripped_mangrove_log'
    t.box(-10,68,-4,10,68,4,G)
    # 先合围四壁，再落两檐的四道柱界和次间窗心，避免后砌壁盖住已设窗柱。
    for j in PAIR:
        t.box(-10,69,j*4,10,74,j*4,S)
        t.box(-10,69,j*4,10,69,j*4,base)
        t.box(-10,75,j*4,10,75,j*4,lintel)
        t.box(j*10,69,-4,j*10,75,4,base)
        t.box(j*10,71,-3,j*10,74,3,K)
        t.box(j*10,74,-1,j*10,74,1,'dark_oak_fence')
    for j in PAIR:
        for x in (-10,-3,3,10):
            t.set(x,69,j*4,G)
            t.col(x,70,j*4,75,post)
            t.box(x,76,-5,x,76,5,beam)
            t.set(x,75,5*j,D)
            t.set(x,74,5*j,'spruce_slab[type=top]')
        # 次间直棂下有槛墙。后窗开高，内隔扇前后各收，横向能通行。
        a=t.at(6*j,0)
        a.box(-2,70,4,2,74,4,D)
        a.box(-1,71,4,1,73,4,'white_stained_glass')
        a.box(-1,71,5,1,73,5,'birch_fence')
        a.box(-2,70,5,2,70,5,'polished_andesite_slab[type=top]')
        a.box(-2,74,5,2,74,5,lintel)
        a.box(-1,73,-4,1,73,-4,'light_gray_stained_glass')
        a.box(-2,74,-4,2,74,-4,lintel)
        a.set(0,75,1,O)
        a.set(0,74,1,'spruce_slab[type=top]')
        for m in PAIR:
            t.box(3*j,69,2*m,3*j,70,3*m,'spruce_planks')
            t.box(3*j,71,2*m,3*j,73,3*m,'dark_oak_fence')
        t.box(3*j,74,-3,3*j,75,3,beam)
        # 不定为特种库或值房，仅配可移用的短案、长凳与空格架。
        if j==k:
            for i in (-1,1):
                a.set(i,69,-2,'spruce_fence')
                a.set(i,69,2,'spruce_slab')
            a.box(-1,70,-2,1,70,-2,'dark_oak_slab')
        else:
            a.box(-2,69,-3,2,72,-3,D)
            for h in (69,71):
                a.box(-2,h,-2,2,h,-2,'spruce_slab[type=top]')
                for x in (-2,0,2):
                    a.set(x,h+1,-2,'stripped_spruce_log')
    t.box(-2,69,4,2,74,4,D)
    t.box(-1,69,4,1,73,4,A)
    # 图48、69只能定三间轮廓。按既有门向在明间内侧收两片薄扇，
    # 贴着原隔扇前段，不另开孔，也不把两座小房比定为库房。
    for j in PAIR:
        side='east' if k*j>0 else 'west'
        for h in range(69,74):
            wood='dark_oak' if h in (69,72) else 'spruce'
            t.box(2*j,h,2,2*j,h,3,wood+'_trapdoor[facing='+side+',open=true]')
    t.box(-1,75,4,1,75,4,'birch_fence')
    t.box(-2,74,5,2,74,5,lintel)
    t.box(-2,68,4,2,68,5,'polished_andesite')
    t.box(-10,76,-4,10,76,4,'spruce_planks')
    for z in range(-5,6):
        h=(80,79,78,78,77,77)[abs(z)]
        if abs(z)<4:
            for j in PAIR:
                t.col(10*j,77,z,h-1,base)
        t.box(-11,max(77,h-1),z,11,h,z,'deepslate_tiles')
        if abs(z) in (2,4):
            t.box(-11,h+1,z,11,h+1,z,'deepslate_tile_slab')
    # 图48、69的三间柱界保持原位。内檐把四道梁头落回柱上，
    # 脊与两檩下露短木构，山面出际仅按既有屋式接续，不补市招。
    for j in PAIR:
        for z in (-3,0,3):
            t.set(11*j,78 if z==0 else 77,z,lintel)
        for x in (-10,-3,3,10):
            if abs(x)==10:t.set(x,75,j*3,'dark_oak_stairs[facing='+('north' if k*j<0 else 'south')+',half=top]')
            t.set(x,74,j*5,'spruce_stairs[half=top,facing='+('north' if k*j>0 else 'south')+']')
        t.box(-9,76,j*2,9,76,j*2,lintel)
        for x in (-3,3):
            t.set(x,76,j*2,beam)
    for x in (-3,3):
        t.box(x,75,-3,x,75,3,beam)
    t.box(-11,81,0,11,81,0,'polished_deepslate_slab')
    for j in PAIR:
        t.set(11*j,81,0,'polished_deepslate')


def aviary_house_frame192(t):
    """图48、样986的东西山面与三间分格。排架和散水做法据原柱位推拟。"""
    timber='stripped_spruce_log[axis=x]'
    tie='stripped_dark_oak_log[axis=z]'
    # 梁端原在两檐露头，中段被顶板截过。沿原四道排架贯通，不加落地柱。
    for x in (-10,-3,3,10):
        t.box(x,76,-4,x,76,4,tie)
        t.set(x,77,0,'stripped_dark_oak_log')
    # 山面留有三颗横木头。上接脊瓦，低两檩藏于原瓦下，借两端旧出际。
    for z in (-3,0,3):
        h=78 if not z else 77
        t.box(-10,h,z,10,h,z,timber)
    for j in PAIR:
        # 两山下设齐地石边，山窗仍为高棂。砖口收至柱内，不向夹路再出一层墙。
        u=10*j
        t.box(u,75,-2,u,75,2,tie)
        for m in PAIR:
            t.col(u,71,m*3,74,'stone_bricks')
            t.set(u,68,m*4,'stone_bricks')
        for z in range(-4,5):
            t.set(11*j,68,z,'polished_andesite' if abs(z) in (1,4) else 'andesite')
        # 后檐高窗缺两侧框与下槛，框仍在原壁内。前窗、板扇和门槛原样保留。
        t.box(6*j-2,72,-4,6*j+2,72,-4,timber)
        for m in PAIR:
            t.set(6*j+2*m,73,-4,'stripped_spruce_log')


def aviary_approach(t):
    # 第七幅正面朝西，桥头两侧石岸、花畦及分层修剪的树。图48和图69另有两带起伏。
    # 支路绕过曲栏端头才折向三间房明间，折点为游线推拟。
    for k in PAIR:
        t.path(24,5*k,24,27*k,1,stone='andesite')
        t.path(24,27*k,18,27*k,1,stone='andesite')
        t.path(18,27*k,18,40*k,1,stone='andesite')
        t.box(17,69,27*k,19,69,40*k,A)
        # 第七幅路侧花畦的长边朝桥，临水一线列圆树，靠门一线较疏。
        # 以铺地两端宽度约束深浅。南北叠石内沿仍按地盘，两端让石收口。
        for x in range(28,58):
            # 路旁老花畦与新畦重叠处，根脚仍留一带草皮。
            t.box(x,68,8*k,x,68,14*k,'grass_block')
            if x>51:continue
            d=min(x-28,51-x)
            trim=3 if d==0 else 2 if d==1 else 1 if d==2 else 0
            for j in range(7+trim,22-trim):
                z=j*k
                if not d or j in (7+trim,21-trim):
                    t.set(x,69,z,'polished_diorite_slab')
                elif (x+3*j)%11==0:
                    t.set(x,68,z,'grass_block')
                    t.set(x,69,z,('azure_bluet','fern','oxeye_daisy','fern')[(x+j*k)%4])
        # 两边各七冠。近中路二株，花畦后沿外一株，临岸四株。
        # 画幅最左一树较近。树脚皆按图面相对位置取整，外端避让叠石、岸线。
        outer=(58,43) if k>0 else (50,51)
        # 岸石内侧留窄草地，接上花畦外的列树。
        t.box(56,68,15*k,56,68,24*k,'grass_block')
        for x,d in ((36,8),(49,9),(28,23),(51,23),(56,32),(52,42),outer):
            z=k*d
            t.set(x,68,z,'grass_block')
            for y in (71,73,75):
                t.disk(x,y,z,2,L,cut=2 if y==75 else 1)
                t.disk(x,y+1,z,1,L,cut=1)
            t.set(x,77,z,L)
            t.col(x,69,z,75,'spruce_log')
        # 两处山石不随图像加池。叠石向东略偏，留出通往南北短房的门前空地。
        for i,(x,d,r,h) in enumerate(((31,27,3,3),(35,26,4,5),(40,26,3,4),
                                       (44,28,4,4),(47,31,3,6),(50,35,3,3))):
            for y in range(h):
                u=x+(y//3)*(1 if i%2 else -1)
                t.disk(u,69+y,k*(d+y//3),max(1,r-y//2),
                       ('andesite','stone','tuff')[(i+y//2)%3],cut=1)
            t.set(u,69+h,k*(d+(h-1)//3),'andesite_slab')
        for j in range(9,26):
            u=59+(j%5<2)
            t.set(u,69,k*j,'tuff' if j%3 else 'stone')
            t.set(u+1,69,k*j,'andesite_slab')
            if j%7 in (0,1,3): t.set(u,70,k*j,'stone_slab')


def cage_yards(s):
    # 986号平面图：雀笼北面偏西有一院，门墙东另有南北两个三间长方形。
    t=s.at(-40,23,3)
    aviary_depot(t)
    t.path(0,16,0,23,1)
    # 门前短径原止于草地。依前坪弧边逐列收口，接路长度按游线推定。
    for x in (-1,0,1):
        t.box(x,68,25,x,68,27-x,G)
    for k in PAIR:
        # 样986、图48墙轴至近山墙为面阔的约0.36–0.40，今取8/20。
        # 两排房各西收六格。纵向仍留旧轴，西檐外保留通长空带。
        w=s.at(k*50,-18,3 if k<0 else 1)
        w.box(-9,69,-3,9,69,3,A)
        aviary_side_house(w,k)
        aviary_house_frame192(w)
        w.path(0,5,0,9,1)
        w.path(0,9,k*9,9,1)
        # 东墙与低矮配房分开。第七幅所见凸壁柱和瓶纹。
        wall(s,k*19,0,k*60,0)
        w=s.at(0,0,2)
        # 门后两间的切角墙框和曲栏由 aviary_fan 营造。
        for x in range(36,60,8):
            w.col(k*x,69,1,75,J)
            w.set(k*x,75,1,C)
            w.set(k*x,76,1,Q)
            for h in (71,74):
                w.box(k*(x+2),h,1,k*(x+6),h,1,K)
            w.col(k*(x+4),72,1,73,C)
            w.set(k*(x+3),73,1,QT)
            w.set(k*(x+5),73,1,QT)
    aviary_approach(s.at(0,0,3))
    wall(t,-27,-20,23,-20)
    wall(t,23,-20,23,-28)
    wall(t,23,-28,35,-28)
    wall(t,23,100,39,100)


def cage_bank_close(b):
    """图47、48、样986与图91。西墙和楼角合缝，另起弯路西坡及东桥外两道树石。"""
    # 北边三窗短屋已有贴墙的壁柱。只接南山面的转角，不挡背部明间。
    for y,m in enumerate((G,K,S,S,S,S,K,Y),69):
        b.set(3413,y,666,m)

    # 图47西楼前路向南，弯入两冈之间。两端分别平接楼前弧坪与旧石地。
    # 留出十字路边的座脚，轴心铺灰石，外沿在曲折处稍放宽。
    line=(3437,3437,3437,3437,3437,3437,3437,3436,3436,3436,3435,3435,
          3434,3434,3433,3433,3432,3431,3430,3429,3428,3427,3426)
    for j,x in enumerate(line):
        z=667+j
        for u in range(x-1,line[max(j-1,0)]+2):
            if b.get(u,68,z) is None:
                b.set(u,68,z,'andesite' if u==x else S if u<x else K)

    # 原有的剪树、叠石与三间房支路不动。图48北面内收，南面临近回水才转东。
    # 两座三间屋的西山与墙面之间留隙。岩边高度、错缝及树枝均推拟。
    ground={}
    def spur(x,z,r,w,h,lean):
        for u in range(-r,r+1):
            for v in range(-w,w+1):
                t=1-(u/r)**2-(v/w)**2
                if t<=0:continue
                a=x+u
                c=z+v+round(lean*u/r)
                if a>3636 or (a<3500 and not 3415<=a<=3426):continue
                if any(b.get(a,y,c) is not None for y in range(68,69+h)):continue
                k=round(h*t**.69+.29*sin(.89*a-.55*c)+.23*sin(.51*a+.62*c))
                # 西冈临路和贴墙的两缘逐层收低，不在矩形边界突然截断。
                if a<3500:
                    k=min(k,1+round(1.3*min(a-3415,3426-a)))
                if k>0:ground[a,c]=max(ground.get((a,c),0),k)

    for q in ((3419,687,6,7,5,-3),(3422,681,6,6,7,-2),(3424,677,4,4,4,-1),
              (3596,613,5,4,4,-1),(3616,614,5,5,4,1),(3623,611,8,8,7,-2),
              (3629,605,6,8,7,-3),(3628,599,4,6,5,2),
              (3596,682,4,5,3,1),(3615,682,5,5,4,1),(3621,684,7,6,6,1),
              (3627,688,6,7,7,2),(3631,694,5,6,4,-1)):
        spur(*q)
    for (a,c),h in ground.items():
        for j in range(1,h):b.set(a,68+j,c,'dirt')
        b.set(a,68+h,c,'grass_block' if (a+3*c)%11 else 'moss_block')

    def put(x,y,z,m):
        if b.get(x,y,z) is None:
            b.set(x,y,z,m)

    def rock(x,z,r,w,h,lean):
        for u in range(-r,r+1):
            for v in range(-w,w+1):
                a,c=x+u,z+v
                if (a,c) not in ground:continue
                t=1-((u+.23*cos(c))/r)**2-((v+.28*sin(a))/w)**2
                if t<=0:continue
                y=68+ground[a,c]
                m=max(1,round(h*t**.65+lean*u/r))
                for j in range(1,m+1):
                    put(a,y+j,c,('andesite','stone','tuff','andesite','mossy_cobblestone')[
                        (j+(a+c)//4+x)%5])
                if (a+2*c)%4==1:put(a,y+m+1,c,'andesite_slab')

    def tree(x,z,h,k):
        # 分叉松柏与杂树。避免把远景的连续冠线做成整片树篱。
        y=68+ground[x,z]
        trunk='spruce_log' if k>0 else 'oak_log'
        leaf=L if k>0 else 'oak_leaves[persistent=true]'
        for j in range(1,h+1):put(x,y+j,z,trunk)
        crowns=[(x,y+h,z,3+(h%3==1))]
        for dx,dz,t in ((k,0,h-6),(0,-k,h-4),(-k,0,h-3)):
            length=3+(h+dx+z)%2
            for j in range(1,length+1):
                a,c=x+j*dx,z+j*dz
                put(a,y+t,c,trunk)
                if j in (2,length):
                    t+=1
                    put(a,y+t,c,trunk)
            crowns.append((a,y+t,c,3 if dx else 2))
        if h>12:crowns.append((x,y+h-3,z,3))
        for a,l,c,r in crowns:
            for u in range(-r,r+1):
                for v in range(-r,r+1):
                    for j in (-1,0,1,2):
                        if u*u+v*v+2*j*j<=r*r+((a+2*u-v+c)%3)-1:
                            put(a+u,l+j,c+v,leaf)

    # 第三幅主楼南侧山，及第七幅桥两侧高出石肩的树冠。
    for q in ((3420,681,15,-1),(3422,687,11,1),(3425,676,10,-1),
              (3596,613,11,1),(3615,614,14,-1),(3624,609,17,-1),
              (3629,604,13,1),(3628,598,10,1),(3596,682,10,-1),
              (3616,683,12,1),(3623,686,15,-1),(3629,690,11,1),(3630,695,10,-1)):
        tree(*q)
    for q in ((3418,688,3,3,3,1),(3424,683,3,4,4,-1),(3425,679,2,2,2,0),
              (3596,615,4,2,2,1),(3617,616,4,2,3,-1),(3624,615,4,3,4,-1),
              (3629,611,3,4,4,-1),(3632,604,2,3,2,0),
              (3596,680,3,2,2,-1),(3616,680,4,2,2,1),(3622,682,4,2,3,-1),
              (3628,685,4,3,3,1),(3627,691,3,2,2,0),(3633,693,3,3,3,0)):
        rock(*q)


def aviary_wood(s):
    """第六幅。穿堂前檐高，笼舍次之，外端还有低出一层的柱间。"""
    timber='mangrove_planks'
    painted='red_terracotta'
    mesh='iron_bars'
    # 屋面正脊不向中线缩成尖塔。填彩本的西檐为蓝灰色，正脊和端头有卷纹。
    def eaves(w,z,d,y,r,ends):
        for i in range(d+1):
            h=y+round(r*i/d)
            for j in PAIR:
                s.box(-w,h,z+j*(d-i),w,h,z+j*(d-i),'deepslate_tiles')
                if not i:
                    s.box(-w,h-1,z+j*d,w,h-1,z+j*d,painted)
                elif h>y+round(r*(i-1)/d):
                    s.box(-w,h-1,z+j*(d-i),w,h-1,z+j*(d-i),'deepslate_tiles')
                s.set(w*j,h+1,z+j*(d-i),K)
                s.set(-w*j,h+1,z+j*(d-i),K)
        s.box(-w,y+r+1,z,w,y+r+1,z,K)
        for k in PAIR:
            s.set(k*w,y+1,z+d,QT)
            if ends:
                s.set(k*(w-1),y+r+2,z,C)
                s.set(k*(w-1),y+r+3,z,'sandstone_wall')
                s.set(k*(w-1),y+r+4,z,CAP)
    def post(x,z,top):
        s.col(x,69,z,top,timber)
        s.set(x,69,z,K)
        s.set(x,70,z,C)
        s.set(x,top,z,painted)
    def corner(x,z,y,k,n):
        for i in range(n):
            a=x+i*k
            if i<n-1:s.col(a,y-n+i+2,z,y,painted)
            s.set(a,y-n+i+1,z,'mangrove_stairs[facing='+('north' if k>0 else 'south')+',half=top]')
            if not i:s.set(a,y-n+i,z,'mangrove_slab[type=top]')
    def passage_base(k,d):
        # 第六幅穿堂四列方座。柱脚在下约三格半，方心上有出跳的两道石线。
        # 紧邻笼柱和券墙处，不向实物内挑。坐标面朝西，方块朝向用世界方向。
        u=5*k
        s.set(u,71,d,K)
        s.set(u,72,d,'stripped_mangrove_log')
        for i,j,face in ((0,1,'east'),(0,-1,'west'),(-k,0,'north' if k>0 else 'south'),(k,0,'south' if k>0 else 'north')):
            x,z=u+i,d+j
            if s.get(x,69,z) not in (A,None,CAP):continue
            if any(s.get(x,y,z) not in (A,None) for y in (71,72)):continue
            s.set(x,69,z,CAP)
            s.set(x,71,z,'smooth_sandstone_stairs[half=top,facing='+face+']')
            s.set(x,72,z,QT)
        # 方座上下沿转到角部。邻接门后的石券和笼框一律收住。
        for i in PAIR:
            for j in PAIR:
                x,z=u+i,d+j
                if s.get(x,69,z) not in (None,A,CAP):continue
                if s.get(x,71,z) not in (None,A):continue
                if s.get(u,71,d+j) is None or s.get(u,71,d+j)==A:continue
                s.set(x,69,z,CAP)
                s.set(x,71,z,'smooth_sandstone_slab[type=top]')

    def shoe(x,z):
        # 图六通长分缝台面上每一柱有方座，座顶两道挑边。
        for a,b in ((0,1),(0,-1),(-1,0),(1,0)):
            if s.get(x+a,69,z+b) in (None,A):
                s.set(x+a,69,z+b,CAP)
                s.set(x+a,70,z+b,'smooth_sandstone_slab[type=top]')
    # 外侧低柱廊接隔墙，保留中间通视。由低檐向上叠放。
    for k in PAIR:
        for a in range(19,25):
            s.box(k*a,68,1,k*a,68,8,K)
            s.box(k*a,77,1,k*a,77,8,timber)
            for z in range(1,10):
                h=78+min(2,(9-z)//2)
                s.set(a*k,h,z,'deepslate_tiles')
                if z%2:s.set(a*k,h-1,z,painted)
        for z in (2,5,8):
            post(23*k,z,77)
            corner(22*k,z,76,-k,2)
            corner(19*k,z,76,k,2)
            s.box(k*19,77,z,k*23,77,z,timber)
        s.set(23*k,81,2,C)
        s.set(23*k,82,2,CAP)
        # 正面只留一层网。底部与侧面均收口，两笼彼此不连，朝穿堂可见栖架。
        c=s.at(12*k,0)
        c.box(-6,68,-3,6,68,6,G)
        c.box(-6,69,-3,6,69,6,K)
        for j in PAIR:
            c.box(j*6,70,-3,j*6,79,5,mesh)
            for z in (-3,1,5):post(12*k+j*6,z,81)
            post(12*k+j*5,6,80)
        c.box(-5,70,-3,5,79,-3,S)
        # 西面六角细网在内，前层三梃各分四格。下沿一根通长细槛。
        c.box(-5,70,5,5,80,5,mesh)
        c.box(-4,69,6,4,69,6,'dark_oak_stairs[facing=east,half=top]')
        for x in (-3,0,3):
            c.col(x,70,6,77,'dark_oak_fence')
        for h in (71,73,75,77):
            for a in (-4,-2,-1,1,2,4):
                c.set(a,h,6,'dark_oak_fence_gate[facing=west]')
        c.box(-6,81,-3,6,82,8,painted)
        c.box(-6,80,-3,6,80,4,timber)
        # 按扇幅六格、高约二格半收双弧。弦心低半圈，内弧和外卷之间透网。
        for j in PAIR:
            c.box(j*5,80,6,j*6,80,8,timber)
            face='south' if j>0 else 'north'
            c.set(j*3,78,6,'dark_oak_fence')
            c.set(j*3,79,6,'dark_oak_trapdoor[half=bottom]')
            c.set(j*2,79,6,'dark_oak_stairs[facing='+('north' if j>0 else 'south')+']')
            c.set(j*2,78,6,'spruce_fence')
            c.set(j,78,6,'spruce_fence_gate[facing=west]')
            c.set(j,79,6,'spruce_stairs[half=top,facing='+face+']')
            c.set(j*2,80,6,'dark_oak_trapdoor[half=bottom]')
            c.set(j,80,6,'dark_oak_stairs[half=top,facing='+face+']')
        c.set(0,78,6,'dark_oak_slab')
        c.set(0,79,6,'spruce_trapdoor[half=top]')
        c.set(0,80,6,'dark_oak_slab[type=top]')


        # 一根栖木分三层，枝端的小形只指示有禽鸟，不标种属或数量。
        c.col(0,70,-1,79,'acacia_log')
        for h,j,m in ((71,-1,'cyan_wool'),(74,1,'yellow_wool'),(77,-1,'green_wool')):
            c.box(-3,h,-1,3,h,-1,'oak_fence')
            c.box(2*j,h,-1,2*j,h,2,'oak_fence')
            c.set(2*j,h+1,2,m)
            c.set(2*j,h+1,3,'acacia_button[face=wall,facing=west]')
            c.set(2*j,h+1,1,'dark_oak_trapdoor[half=bottom]')
            c.set(2*j+k,h+1,2,'spruce_trapdoor[facing='+('south' if k>0 else 'north')+',open=true]')
        for x in (6,18):
            post(k*x,9,82)
            s.set(k*x,71,9,'stripped_mangrove_log')
            s.set(k*x,81,9,'stripped_mangrove_log')
            s.box(k*x,80,-3,k*x,81,8,timber)
            corner(k*(x+(1 if x==6 else -1)),9,80,k if x==6 else -k,3)
        for a in (7,17):corner(k*a,5,80,k if a==7 else -k,2)
        cage_fountain(s.at(12*k,11),False,k)
    # 西口两列柱础之间横铺错缝，接半圆前坪。铺面标高不变。
    for z in range(-4,10):
        for x in range(-5,6):
            if abs(x)==4:
                mat=Q
            elif abs(x)<4 and (x+2*(z%2))%4==0:
                mat=S
            else:
                mat=K
            s.set(x,68,z,mat)
    eaves(19,2,7,83,2,False)
    # 样986号中路前后各两行柱点。按前后四列落柱，柱间雀替。中路无实体隔墙，东端才收为石券。
    s.box(-5,82,-3,5,85,9,A)
    for z in (10,6,2,-2):
        for k in PAIR:
            post(k*5,z,86)
            corner(k*4,z,85,-k,3)
            s.set(k*5,82,z,painted)
            s.box(k*5,85,-3,k*5,86,9,painted)
        s.box(-5,86,z,5,86,z,timber)
    s.box(-5,86,-3,5,86,10,timber)
    eaves(7,4,6,87,2,True)
    for k in PAIR:
        s.set(k,91,4,'sandstone_wall')
        s.set(k*2,91,4,CAP)
        # 西面两次檐下也有脊饰。小垂头和脊端宝瓶不与东墙瓶柱混成一列。
        for d in (10,6,2,-2):passage_base(k,d)
        for a in (18,23):shoe(k*a,9 if a==18 else 8)
        for a in (11,16):
            s.set(k*a,87,2,'sandstone_wall')
            s.set(k*(a+1),87,2,QT)
            s.set(k*(a-1),87,2,QT)
        s.set(18*k,87,2,C)
        s.set(18*k,88,2,'sandstone_wall')
        s.set(18*k,89,2,QT)
        for a in range(8,19):
            if a%2:s.set(a*k,84,8,'deepslate_tile_slab')
        for a in range(20,25):
            s.set(a*k,81,3,C if a==21 else CAP)
        # 梁下雀替随四排柱后退。穿堂原铺地保持与谐奇趣横路衔接。
        for z in (10,6,2,-2):
            s.set(k*4,84,z+1,'acacia_slab[type=top]')
            s.set(k*3,85,z+1,'acacia_slab[type=top]')
            s.set(k*2,85,z+1,'mangrove_trapdoor[half=top]')
    # 第六幅脊心两枝相背下卷，高度低于两端瓶头。
    s.set(0,91,4,'chiseled_sandstone')
    s.set(0,92,4,CAP)
    for k in PAIR:
        s.set(2*k,91,4,'smooth_sandstone_stairs[facing='+('north' if k>0 else 'south')+']')
        s.set(k,92,4,QT)
    # 图六南端廊外墙面可见斜船、卷浪和两道飘带。只取轮廓，不定船名或工艺。
    palette={'h':'brown_terracotta','b':'light_gray_terracotta','s':Q,
             'w':'polished_andesite','c':T,'f':'yellow_terracotta','m':'stripped_spruce_log'}
    band=('.......mff..f....',
          '......sms.ff.f...',
          '.....ssms..mff...',
          '...hsssm..sms.ff.',
          '.c.chbbm.ssm.c.cc',
          'cwccchhhbbbhccwwc',
          'wwwccwhhhhccwwwcc')
    for row,line in enumerate(band):
        for i,symbol in enumerate(line):
            s.set(19+i,75-row,1,palette.get(symbol,S))
    s.box(19,76,1,35,76,1,'deepslate_tile_slab')


def aviary_stone(e):
    """第七幅。中券里有铁花门，曲墙两龛凹入。外端三座尖瓶，中段另各一瓶。"""
    def face(i):
        # 两侧圆柱组前出，门券较深。龛前另分贝壳、立瓶和水束。
        return 0 if i<7 else 1 if i<13 else 2 if i==13 else 3 if i==14 else 4
    def crestline(i):
        return 88 if i>=15 else 87 if i>=13 else 86+max(0,3-round(i*.6))
    # 连续葫芦栏杆下细上鼓，檐口在中部隆起。柱组随弯墙最外侧两折前出。
    for x in range(-19,20):
        i=abs(x)
        v=face(i)
        h=crestline(i)
        e.box(x,69,-2,x,h-2,v,PINK)
        e.box(x,69,v,x,70,v+1,K)
        e.box(x,h-2,v,x,h-2,v+1,Q)
        e.box(x,h-1,v,x,h-1,v+1,K)
        e.box(x,h,v,x,h,v+1,Q)
        if i<13:
            # 瓶柱间葫芦形小柱各自透空。每格一柱，反错窄腰，免横向并成栅面。
            e.set(x,h+1,v+1,F if i%2 else 'sandstone_wall')
            e.set(x,h+2,v+1,'sandstone_wall' if i%2 else F)
            e.set(x,h+3,v+1,QT)
            if i and h!=crestline(i-1):e.set(x,h+2,v+2,K)
        else:
            e.col(x,h+1,v+1,h+2,C if i%2 else K)
            e.set(x,h+3,v+1,QT)
        if i in (6,13,15,18):
            e.col(x,h+1,v+1,h+3,K)
            e.set(x,h+2,v+2,C)
            e.set(x,h+4,v+1,'sandstone_wall')
            e.set(x,h+5,v+1,C)
            e.set(x,h+6,v+1,'sandstone_wall')
    # 厚券两侧的凹口与半圆透花，铁门扇按开启位置贴向墙内。
    for x in range(-5,6):
        h=77+round(sqrt(25-x*x))
        r=77+round(sqrt(max(0,9-x*x)))
        if abs(x)<=3:
            e.box(x,69,-2,x,r,1,A)
            e.col(x,77,0,r,'iron_bars')
            e.set(x,77,0,BR)
        if r<h:e.col(x,r+1,1,h,K)
        if h!=r:e.set(x,h+1,1,C if x==0 else Q)
        e.set(x,h+2,1,K)
        # 券脸两道连续线脚，贴拱下缘为压低的花带。
        e.set(x,r+1,1,C if not x%2 else 'chiseled_sandstone')
        e.set(x,h+1,2,'smooth_quartz_stairs[half=top,facing=west]' if abs(x)>2 else C)
        if abs(x)==4:e.col(x,78,2,h,K)
        if abs(x)<=3:e.set(x,h+2,2,CAP)
    # 券内隔楣托一个花盘，卷花填在半圆里。花枝压成三瓣，弦上不封实。
    e.set(0,78,0,'polished_blackstone_brick_wall')
    e.set(0,79,0,'waxed_weathered_cut_copper_slab')
    e.set(0,80,0,'iron_bars')
    for k in PAIR:
        e.set(k,78,0,'waxed_weathered_cut_copper_slab[type=top]')
        e.set(k,79,0,'nether_brick_fence')
        e.set(2*k,78,0,'iron_bars')
    e.col(0,83,2,86,C)
    e.box(-1,92,1,1,92,1,K)
    e.set(0,93,1,C)
    e.set(0,94,1,CAP)
    e.col(0,87,2,89,'chiseled_sandstone')
    e.set(0,85,3,QT+'[type=top]')
    e.set(0,86,3,C)
    e.set(0,87,3,QT)
    for k in PAIR:
        for x in (4,5):
            e.col(x*k,69,1,77,Q if x==4 else K)
            e.set(x*k,77,2,C)
        # 六、七幅均画合扇。为通行，将同一副对开门向穿堂收拢。
        # 两扇下格尖叶、上格花瓶，分带约在全高四成处。壁后只退一格，
        # 让铁花与侧石之间见暗缝，门轴端仍贴券。开向和收扇进深为推拟。
        a=3*k
        e.box(a,69,-2,a,76,0,'iron_bars')
        e.box(4*k,70,-2,4*k,75,-1,A)
        e.box(5*k,70,-2,5*k,75,-1,S)
        e.col(4*k,71,0,76,J)
        e.box(a,69,-2,a,69,0,'waxed_weathered_cut_copper_slab')
        for d in (-2,0):
            e.set(a,69,d,'polished_blackstone_brick_wall')
            e.set(a,70,d,'waxed_weathered_cut_copper_stairs[half=top,facing='+('east' if d==-2 else 'west')+']')
            e.set(a,71,d,'iron_bars')
            e.set(a,72,d,'waxed_weathered_cut_copper')
            e.set(a,75,d,'iron_bars')
            e.set(a,76,d,'polished_blackstone_brick_wall')
        e.set(a,70,-1,'polished_blackstone_brick_wall')
        e.set(a,71,-1,'iron_bars')
        e.set(a,72,-1,'waxed_weathered_cut_copper_slab')
        e.set(a,73,-1,'polished_blackstone_brick_wall')
        e.set(a,74,-1,'waxed_weathered_cut_copper')
        e.set(a,76,-1,'polished_blackstone_brick_wall')
        e.set(2*k,72,-2,'stone_button[face=wall,facing='+('south' if k>0 else 'north')+']')
        for i in (1,2,3):
            e.set(k*i,86-i//2,2,Q)
            e.set(k*i,87-i//2,2,QT)
            e.set(k*i,92-i//2,2,C if i==2 else K)
        # 券上相向的卷草与顶端向外分开的花叶。
        e.set(k,87,2,C)
        e.set(2*k,86,2,'sandstone_wall')
        e.set(3*k,85,2,'chiseled_sandstone')
        e.set(2*k,86,3,C)
        e.set(3*k,86,3,QT)
        e.set(k,93,1,'sandstone_wall')
        e.set(2*k,92,2,QT)
        e.set(4*k,91,2,'sandstone_wall')
        # 第七幅。券肩两块随拱上收的花心，外缘宽，近心卷的一头窄。
        # 双层花纹只留斜边与深浅。不改门扇、弦内透花、两龛石瓶及水线。
        for i in range(2,6):
            y=84-(i==5)
            e.set(i*k,y,2,'chiseled_sandstone' if i%2 else C)
            if i>=4:
                e.set(i*k,y-1,2,C if i==5 else 'chiseled_sandstone')
            e.set(i*k,y+1,2,'smooth_sandstone_stairs[facing=west]')
        # 券旁方壁柱与转角壁柱，另有两根同面圆柱；外缘仍露一条方肩。
        # 石柱用整格的竖纹，靠内外的方壁柱换素面。雕叶在柱头以上。
        for x in (6,13,15,18,19):
            a=k*x
            v=face(x)+1
            round_shaft=x in (15,18)
            e.box(a,69,v,a,70,v+1,K)
            e.col(a,71,v,81,J if round_shaft else S)
            e.set(a,71,v+1,QT)
            e.set(a,81,v+1,'smooth_quartz_slab[type=top]')
            e.col(a,82,v,84,C)
            e.set(a,83,v+1,K)
            e.set(a,84,v+1,QT)
            e.set(a,82,v+1,'smooth_quartz_stairs[facing=west,half=top]')
            e.set(a,80,v+1,'cut_sandstone_slab[type=top]')
            if round_shaft:
                e.set(a,71,v+1,C)
                e.col(a,72,v+1,80,J)
                e.set(a,81,v+1,C)
                e.set(a,71,v+2,QT)
                e.set(a,81,v+2,QT+'[type=top]')
                e.set(a,82,v+2,'smooth_quartz_stairs[facing=west,half=top]')
                e.set(a,83,v+2,CAP)
                e.set(a,82,v+1,C)
            if x==19:continue
            for j in PAIR:
                if x==13 and j==-k:continue  # 内角不伸入原石瓶龛
                e.set(a+j,82,v+1,'smooth_sandstone_stairs[facing=west,half=top]')
                e.set(a+j,70,v+1,CAP+'[type=top]')
                e.set(a+j,82,v,C)
                e.set(a+j,83,v,'smooth_sandstone_slab')
            if x>=13:
                e.set(a,85,v,'chiseled_sandstone')
                e.set(a,86,v,C)
                e.set(a,85,v+1,'smooth_sandstone_stairs[facing=west,half=top]')
                h=crestline(x)
                e.set(a,h,v+2,QT+'[type=top]')
                e.set(a,h+1,v+2,'smooth_sandstone_stairs[facing=west]')
                e.set(a,h+2,v+2,'chiseled_sandstone')
                e.set(a,h+3,v+2,QT)
        # 圆柱之间的长凹板在中间掐腰。其上还有分开的两道切角框。
        for x in (16,17):
            a=x*k
            e.col(a,71,4,81,K)
            e.set(a,71,5,CAP)
            e.set(a,81,5,CAP+'[type=top]')
            side='south' if (x==16)==(k>0) else 'north'
            e.set(a,76,5,'smooth_sandstone_stairs[half=top,facing='+side+']')
            e.set(a,84,5,QT)
            e.set(a,85,5,'chiseled_sandstone')
            e.set(a,89,5,S)
            e.set(a,90,5,K)
        e.col(14*k,71,3,81,K)
        t=e.at(10*k,0)
        cage_fountain(t,True)
    # 由穿堂看东墙背面。填彩本门券暖黄，中央透花的边框比两端窄。
    for x in range(-5,6):
        r=77+round(sqrt(max(0,9-x*x)))
        if abs(x)>=4:
            e.col(x,69,-3,78,K if abs(x)==4 else S)
            e.set(x,70,-3,C)
        else:
            e.set(x,r+1,-3,K)
            e.set(x,r+2,-3,C if not x else Q)
        if abs(x)<=4:e.set(x,r+3,-3,K)
    e.set(0,83,-4,C)


def aviary_fan(t):
    """图47、48桥西两处鼓出，图七每侧可辨六个瓶头。局部 x 东、z 南。"""
    # 面向西看，第七幅左侧为南。树枝下另露第三块凹板及垂花。
    # 北侧树后看不清相应花心，北面仍只取可见两间。
    for k in PAIR:
        end=44 if k>0 else 36
        for u in range(20,end,8):
            for j in range(8):
                z=k*(u+j)
                t.set(1,69,z,G)
                if j:
                    # 第三间旧实心点饰改为一处内凹的切角板，板后的原墙不凿空。
                    if u==36:
                        for y in range(70,75):
                            if t.get(1,y,z) not in (None,A):t.set(1,y,z,A)
                    t.set(1,75,z,K)
                    if j in (1,7):
                        t.col(1,70,z,74,K)
                    elif j in (2,6):
                        t.set(1,70,z,CAP)
                        t.set(1,74,z,CAP+'[type=top]')
                t.set(1,76,z,S)
                t.set(1,77,z,'deepslate_tile_slab')
        # 壁柱有长窄暗心，上端一短额。墙顶斜盖下另有出沿，压过各间。
        # 只在东面补出半格檐影，不动相交的短墙或通往三间房的地面。
        for j in range(20,end+1):
            z=j*k
            if (j-20)%8==0:
                t.set(1,69,z,G)
                # 柱槽以原墙为底，近看两头收半阶，横墙相交处留实。
                if t.get(2,72,z) in (None,A):
                    fw_step(t,1,70,z,3)
                    t.col(1,71,z,73,A)
                    fw_step(t,1,74,z,3,True)
                else:
                    t.set(1,70,z,J)
                    t.col(1,71,z,73,K)
                    t.set(1,74,z,J)
                t.set(1,75,z,C)
                t.set(1,76,z,Q)
            t.set(1,77,z,'deepslate_tile_slab')
            if t.get(2,76,z) in (A,None):
                fw_step(t,2,76,z,3,True,'smooth_sandstone')
        for d in range(32,end,8):
            z=d*k
            t.set(1,75,z,'chiseled_sandstone')
            t.set(1,74,z,C)
            for j in PAIR:
                fw_step(t,1,74,z+j,0 if j>0 else 2,True,'smooth_sandstone')
            t.set(1,73,z,'sandstone_wall')
            t.set(1,72,z,'chiseled_sandstone')
            t.set(1,71,z,'sandstone_wall')
    # 门前铺地最外两肩拢向东桥西路。保留 x=23 至25 通南北短房的便路。
    # 左右各第四、第五瓶间的栏首在铜版上近水平，横出五格后折向花畦。
    profile=(20,)*11+(25,25,25,24,21,19,17,15,11,6)
    for x,d in enumerate(profile,7):
        for z in range(-d,d+1):
            a=abs(z)
            if a==d:
                m=G
            elif a in (3,6) or a==d-1:
                m=Q
            elif a<3:
                m=K if (x+(a==0))%4 else S
            else:
                m=K if not (x+a//2)%4 else S
            t.set(x,68,z,m)
            if t.get(x,69,z) is None:t.set(x,69,z,A)
    t.box(27,68,-4,27,68,4,K)
    # 门前六瓶沿台肩四进、横折、复进，回栏在花畦前止。侧向通道留空。
    posts=((9,20),(12,20),(15,20),(18,20),(18,25),(20,25))
    for k in PAIR:
        for x in range(9,23):
            d=profile[x-7]
            prev=profile[x-8]
            for j in range(min(prev,d),max(prev,d)+1):
                z=k*j
                t.set(x,68,z,G)
                # 第七幅两肩，瓶足坐在整道扶手上。鼓腹上收作短颈，顶珠从略。
                # 瓶顶至栏面和栏面至地大致等高，短柱间留透空。
                t.set(x,69,z,K)
                if (x,j) in posts:
                    t.set(x,70,z,'sandstone_wall')
                    t.set(x,71,z,J)
                    t.set(x,72,z,C)
                    t.set(x,73,z,'sandstone_wall')
                    t.set(x,74,z,'chiseled_sandstone')
                    t.set(x,75,z,F)
                else:
                    t.set(x,70,z,'sandstone_wall' if (x+j)%2 else F)
                    t.set(x,71,z,F if (x+j)%2 else 'sandstone_wall')
                    t.set(x,72,z,CAP)


def cage(b):
    # 图六西看北侧三窗小屋，结合图69方院处理。东面的两翼均为石屏。
    s=Site(b,*P(960,450),1)
    s.path(0,-46,0,8,3)
    # 第六幅。西口石面呈半圆，与北水法横路相接，左右两小塔的池壁另建。
    for d in range(9,52):
        for x in range(-18,19):
            r=hypot(x,d-8)
            if r<=19.5:
                a=atan2(x,d-8)*18/pi
                if r>18.5:
                    mat='andesite' if abs(x)>5 else Q
                else:
                    mat=Q if round(r) in (7,14,17) or abs(a-round(a))<.14 else K
            elif abs(x)<=5:
                mat='andesite' if abs(x)==4 else Q if abs(x) in (0,5) or d%4==0 else K
            else: continue
            s.set(x,68,d,mat)
    cage_yards(s)
    aviary_wood(s)
    aviary_fan(s.at(0,0,3))
    aviary_stone(s.at(0,-6,2))
    s.mark('养雀笼',0,26)


def aviary_bridge(t):
    """第七幅与图48的两端宽、腰部收进、当中复起。局部 x 向东。"""
    # 第七幅桥西路。门外两条斜砌带各约三股合宽的三成，中央七格，镶带各二格。
    # 临桥面的一端向两旁折回。保留门阶、路心十道斜纹的位置及两畔花坛。
    for x in range(-42,-15):
        for z in range(-5,6):
            # 第七幅近桥路面，三股相接，中央略宽，十重阴刻带向两侧略折。
            # 股间墨线窄于半米，不作两条通长石埂。两边斜砖用镜像错缝。
            a=abs(z)
            if x in (-42,-16):mat=K
            elif a>=4:mat=('polished_andesite','stone_bricks','andesite')[(x+41+a-4)%3]
            else:
                row=(19*(x+41)+(10 if a<=1 else 4))//25
                mat=('polished_andesite' if a<=1 else 'andesite') if row%2==0 else (S if a<=1 else K)
            t.set(x,68,z,mat)
    for k in PAIR:
        t.set(-17,68,k*6,'stone_bricks')
        t.set(-16,68,k*6,K)
    # 旧桥水位、墩下基脚全留。券肩在遮水板下，未加跨水中墙。
    for k in PAIR:
        for x in (-11,0,11):
            t.col(x,61,5*k,67,G)
        t.set(0,67,5*k,C)
        for j in PAIR:
            for i in (1,5):
                t.set(i*j,67,5*k,'smooth_quartz_slab[type=top]')
            t.set(6*j,67,5*k,G)
    # 第七幅西头。曲栏背后见花畦前叠石，水纹抵石趾。仅接合西岸原有
    # 两侧毛石和桥下露土断面，避开券脚与原水格。东头在画外，不作镜像。
    for z in range(-7,8):
        t.set(-6,66,z,'tuff' if z%5 in (1,2) else 'stone')
        if abs(z) not in (5,7):
            t.set(-6,67,z,('andesite','tuff','stone','cobblestone')[z%4])
    # 深浅方心三路，过桥仍走 Y69。瓶柱间近段六根矮柱，栏顶随曲线折转。
    for x in range(-11,12):
        a=abs(x)
        w=(6,6,6,5,5,5,5,5,5,6,6,7)[a]
        last=(6,6,6,6,5,5,5,5,5,5,6,6)[a]
        for z in range(-w,w+1):
            # 第七幅桥面三股方心的外边随栏脚收放，窄处回到柱下。
            mat=Q if a in (4,11) or abs(z) in (2,w-1) else G
            t.set(x,68,z,mat)
        for j in PAIR:
            u=j*w
            t.set(x,68,u,K)
            if a in (4,11):
                # 第七幅近岸柱。方趺、长方嵌身与压顶合约三分之二，
                # 鼓腹收为小头，短颈与瓶足合并，保留两柱间六根小柱。
                # 第七幅临路一面，长方心两头叶尖相背。借薄钮标出两段，
                # 留空腰身。端柱落在桥沿与岸地相接处，近路方脚略出柱身。
                # 西头遮挡的端面按东头相应，足石嵌平，不向桥孔添墩。
                if a==11:
                    xx=x+(1 if x>0 else -1)
                    t.set(xx,68,u,K)
                    face='east' if x>0 else 'west'
                    zz=u
                else:
                    xx,zz=x,u-j
                    face='north' if j>0 else 'south'
                for y in (69,71):
                    t.set(xx,y,zz,'stone_button[face=wall,facing='+face+']')
                t.set(x,69,u,K)
                t.set(x,70,u,'sandstone_wall')
                t.set(x,71,u,C)
                t.set(x,72,u,'sandstone_wall')
                t.set(x,73,u,'birch_fence')
            else:
                # 两柱间六个轴位，宽窄相错避免相邻栅栏自动并成密网。
                # 只在转折肩连扶手及脚石，不把一个栏柱拆成两根。
                t.set(x,69,u,F if a%2 else 'sandstone_wall')
                t.set(x,70,u,'sandstone_wall' if a%2 else F)
                t.set(x,71,u,CAP)
            if last!=w:
                t.set(x,68,j*last,K)
                t.set(x,69,j*last,K)
                t.set(x,71,j*last,CAP)
    for j in PAIR:
        for i in range(12,16):
            # 西桥口同镶带相接。东端在画面之外，沿用原接路和岸石。
            r=max(5,18-i) if j<0 else 18-i
            for z in range(-r,r+1):
                t.set(i*j,68,z,Q if abs(z) in (2,r) else G)


def fangwai_scroll(t,k,n,z,w):
    # 第八幅近栏。落地卷足、反卷的扶手及垂花各自转向，卷腹留空。
    a=abs(z)
    x=k*w
    toward=0 if z>0 else 2
    away=(toward+2)%4
    radial=1 if k>0 else 3
    cap='smooth_sandstone_slab'
    top='smooth_quartz_slab[type=top]'
    leaf='smooth_sandstone'
    t.set(x,68,z,Q)
    # 弧线斜进的内角只接下槛和扶手。两者之间保留透孔。
    elbow=a and w>5+round(3*((a-1)/n)**2)
    if elbow:
        t.set(x-k,68,z,C)
        fw_step(t,x-k,69,z,radial,False,leaf)
        fw_step(t,x-k,70,z,toward,True)
    if a==n:
        t.set(x,69,z,C)
        t.set(x,70,z,J if n==7 and z>0 else 'sandstone_wall')
        fw_step(t,x,71,z,toward,True)
        t.set(x,72,z,'chiseled_sandstone')
        t.set(x,73,z,'potted_azalea_bush')
        # 铜版最靠南两端，瓶下的窄面有短垂叶，卷脚向内。交叠的横街端不补。
        if n==7 and z>0:
            t.set(x,69,z+1,'stone_button[face=wall,facing=south]')
            fw_step(t,x,70,z+1,0,True,'smooth_sandstone')
        fw_step(t,x-k,70,z,radial,True)
        fw_step(t,x-k,71,z,radial)
    elif a==n-1:
        fw_step(t,x,69,z,away,False,leaf)
        fw_step(t,x,70,z,away,True)
        fw_step(t,x,71,z,away)
    elif a>4:
        # 扶手的低点下方透空。端头回钩落到下槛上。
        t.set(x,69,z,cap)
        t.set(x,70,z,top)
    elif a==4:
        t.set(x,69,z,C)
        fw_step(t,x,70,z,toward,True)
        fw_step(t,x,71,z,toward)
    elif a==3:
        t.set(x,69,z,'sandstone_wall')
        t.set(x,70,z,C)
        fw_step(t,x,71,z,toward,True)
        fw_step(t,x,72,z,toward)
        fw_step(t,x+k,70,z,(radial+2)%4,True,leaf)
        t.set(x+k,71,z,CAP)
        if n==7 and z>0:
            # 第八幅前桥南半段。花梗从扶手反卷处斜落，侧边留出透空。
            fw_step(t,x-k,70,z,toward)
            fw_step(t,x-k,71,z,radial,True,'smooth_sandstone')
            t.set(x,72,z,C)
            t.set(x,72,z+1,'stone_button[face=wall,facing=south]')
    elif a==2:
        t.set(x,69,z,QT)
        t.set(x,71,z,top)
        fw_step(t,x,72,z,away,False,leaf)
    elif a==1:
        fw_step(t,x,69,z,away,False,leaf)
        t.set(x,70,z,'diorite_wall')
        fw_step(t,x,71,z,toward,True)
        fw_step(t,x,72,z,toward)
    else:
        # 第八幅。两桥各有一对竖卵心，叶结自上垂入，底部向两旁翻卷。
        # 两肩各自透空，额心素面，上下卷缘向外收。
        fw_step(t,x,69,z,radial,False,leaf)
        t.set(x,70,z,J)
        t.set(x,71,z,'sandstone_wall')
        t.set(x,72,z,'chiseled_sandstone')
        inward=(radial+2)%4
        fw_step(t,x+k,69,z,inward)
        t.set(x+k,70,z,'sandstone_wall')
        t.set(x+k,71,z,Q)
        t.set(x+k,72,z,cap)


def fangwai_bridge(t,n,stream):
    # 图48、卷571页28–29。保留北桥四跨，原照右端截断，迁后可辨五券。南段不挖明水。
    for z in range(-n,n+1):
        a=abs(z)
        w=5+round(3*(z/n)**2)
        for x in range(-w,w+1):
            # 三列浅边方心。南段两道横缝，横路端单独收边。
            band=abs(x) in (2,5) or a==n or (not stream and a==2)
            t.set(x,68,z,Q if band else G)
        for k in PAIR:
            p=k*w
            outward=1 if k>0 else 3
            inward=(outward+2)%4
            fangwai_scroll(t,k,n,z,w)
            if not stream:
                if a in (1,5):
                    t.set(p+k,68,z,'smooth_quartz_slab[type=top]')
                continue
            if a%4==0:
                t.box(4*k,61,z,p,67,z,G)
                t.set(p,66,z,Q)
                t.set(p,67,z,C)
                # 旧照的券脚在墩顶另有一层下垂花结，和券心花头高低相错。
                if a<n:
                    # 卷571页26，两花之间相交于墩轴，细结低于券心花。
                    t.set(p+k,67,z,'chiseled_sandstone')
                    t.set(p+k,68,z,J)
                    # 旧影在两道弧线相交处上方另有小结，与下垂的整块花头分开。
                    t.set(p+2*k,68,z,'birch_button[face=wall,facing='+('east' if k>0 else 'west')+']')
            elif a%2:
                # 中间两孔的肩石起于桥面下缘，退去旧的低挑梁。两侧外孔依岸起券。
                to_pier=0 if z%4==1 else 2
                if a<4:
                    for j in range(4,w+2):
                        fw_step(t,j*k,68,z,to_pier,True)
                else:
                    t.set(p-k,67,z,K)
                    fw_step(t,p,67,z,to_pier,True)
                    fw_step(t,p+k,68,z,to_pier,True)
                # 额枋下缘折至墩边。外面连续，内孔仍留足水上两格。
                if a==3:
                    fw_step(t,7*k,68,z,to_pier,True)
            else:
                # 锁石托在桥缘，不在净孔内悬挂。维持 Y66、67 的水上通道。
                if a==2:
                    for j in range(4,w+1):
                        t.set(j*k,68,z,'smooth_quartz_slab[type=top]')
                else:
                    t.set(p,68,z,C)
                # 1915、1922 年旧影，瓣心嵌在枋下、分设于各券中央。
                # 近岸外两券接入弯岸，花心停在原伸挑内，不动岸石。
                t.set(p+k,68,z,C)
                if a==2:
                    t.set(p+2*k,68,z,'stone_button[face=wall,facing='+('east' if k>0 else 'west')+']')
                t.set(p+k,69,z,QT)


    for k in PAIR:
        if stream:
            # 图48水岸抵束腰端，岸石至端柱退两格。只衬实原有的四个陆上柱脚。
            for end in PAIR:
                x=k*8
                t.set(x,66,6*end,G)
                t.set(x,67,6*end,K)
                t.set(x,67,7*end,K)
                t.set(x,69,7*end,QT)
                t.set(x,68,8*end,K)
        else:
            # 近栏下连续石座，竖卵心背后收实。南端卷脚外，座板另出一短头。
            t.set(k*6,68,0,Q)
            # 窄处自卵心两旁外出，下槛的压边从卷叶下连到端柱。地面横路一侧止于柱脚。
            for z in (-6,-5,-4,-3,-2,-1,1,2,3,4,5,6):
                x=(6+(abs(z)-1)//2)*k
                if abs(z) not in (1,5):
                    t.set(x,68,z,Q)
                t.set(x,69,z,QT)
            t.set(k*8,68,8,K)
            t.set(k*9,68,7,Q)

    if stream:
        # 571/28 旧影可辨四枚券心。外侧两枚旧在陆岸端线，侧看被石岸掩住。
        # 在原花石临水面续出一格，和中券同样以石钮代花心。阶形券肩、低墩花和原钮都保留。
        # 不据迁置后桥孔增跨。两翼镜用，端花内收量按网格推拟。
        for k in PAIR:
            for z in (-5,5):
                t.set(k*8,68,z,C)
                t.set(k*9,68,z,'stone_button[face=wall,facing='+('east' if k>0 else 'west')+']')
        # 卷571页26、28。中券的净孔延入桥腹；券顶较高，两肩退到墩边。
        # 内部沿券脸顺接属推拟。上皮仍照旧面分缝，水面、柱脚和过水断面不收窄。
        for z in (-3,-2,-1,1,2,3):
            # 中三列为实腹，含既有五竹亭观景点的九格落脚面。仅收两侧内缘。
            for x in (-3,-2,2,3):
                stone='smooth_quartz' if abs(x)==2 else 'polished_diorite'
                if abs(z)==2:
                    t.set(x,68,z,stone+'_slab[type=top]')
                else:
                    fw_step(t,x,68,z,0 if z%4==1 else 2,True,stone)
        # 下花从券肩交点垂下，低于券心；削回原来整方的底角。
        # 1915年影中墩基见上下分皮，贴水一皮收暗，水下原石不换。
        for z in (-4,0,4):
            for k in PAIR:
                w=6 if z else 5
                fw_step(t,(w+1)*k,67,z,3 if k>0 else 1,True,'smooth_sandstone')
                t.set(w*k,66,z,G)
                for j in range(4,w):
                    t.set(j*k,67,z,Q)
    else:
        # 第八幅最下沿。近栏南端外收一行三块横向方心，两缝异于桥中纵带。
        # 止于末排端柱之内，前方花池的边石与水法仍按旧坐标。
        for x in range(-6,7):
            if abs(x)!=3:
                t.set(x,68,7,'polished_andesite')


def fangwai_kiosk(t):
    # 第八幅左端。图46、47的亭更靠西，保留原亭心和游线，不据示意图移址。
    def oct_layer(y,r,c,stone):
        for z in range(-r,r+1):
            width=min(r,r+c-abs(z))
            t.box(-width,y,z,width,y,z,stone)
    # 台明两格，四级各半格。斜壁龛口处的折角有独立座石。
    oct_layer(68,6,3,G)
    oct_layer(69,6,3,K)
    oct_layer(70,6,3,Q)
    for x in range(-5,6):
        for z in range(-5,6):
            if abs(x)+abs(z)<=8:
                t.set(x,70,z,K if 2 in (abs(x),abs(z)) else G)
    # 南踏步东边收入岸石。外缘坡脚接西回梯外侧的窄滩，位置酌配游线。
    t.set(3,69,7,G)
    t.set(4,68,7,'tuff')
    t.set(4,69,7,'andesite_slab')
    for j in (5,6):
        t.set(j,68,6,'stone_slab' if j==5 else 'andesite_slab')
    for i in range(4):
        u=t.at(0,0,i)
        if i%2:
            # 第八幅西亭，临回梯一面券内可通，阶旁有斜铺边。背向的西券仍作半栏。
            for x in range(-2,3):
                # 回梯外壁在北侧逼近。阶口南让一格，三列落脚全在土岸上。
                if i==3 and -2<=x<=0:
                    # 此侧柱外至回梯只余两格，顺券内缘起步，两格各分两级。
                    u.box(x,71,6,x,72,6,A)
                    fw_step(u,x,70,6,0)
                    u.set(x,68,7,G)
                    fw_step(u,x,69,7,0,False,'smooth_sandstone')
                    continue
                u.set(x,71,6,'diorite_wall' if x%2==0 else F)
                u.set(x,72,6,QT)
            if i==3:
                # 东阶脚向南转，顺台角弯回。北端止在回梯之外。
                for x in range(-6,1):
                    u.set(x,68,8,K if x%2 else Q)
                for z in (5,6,7):
                    u.set(-6,68,z,Q if z==6 else K)
                u.set(-7,68,5,Q)
                u.set(-7,68,3,G)
        else:
            if i==0:
                # 南券下为弧形矮栏，树遮右部。为原引桥保留三列通行口，栏头收在两边。
                for k in PAIR:
                    u.set(2*k,71,6,'diorite_wall')
                    u.set(2*k,72,6,QT)
                    u.set(2*k,70,6,C)
                    u.set(3*k,70,6,K)
            u.box(-2,68,7,2,68,9,G)
            u.box(-2,69,7,2,69,8,Q)
            u.box(-2,70,7,2,70,7,QT)
            u.box(-2,69,9,2,69,9,QT)
        # 两层券脸，外弧压在圆柱卷头上，内弧退半格。洞心不挂灯。
        u.box(-3,78,5,3,80,6,S)
        for k in PAIR:
            outward=1 if k==1 else 3
            inward=(outward+2)%4
            a=3*k
            u.set(a,71,6,G)
            u.col(a,72,6,76,J)
            u.set(a,77,6,C)
            u.set(a,78,6,K)
            u.set(a,79,6,C)
            u.set(a,80,6,Q)
            fw_step(u,a,77,7,0,True)
            u.set(a,78,7,CAP)
            for d in (5,6):
                fw_step(u,2*k,76,d,outward,True,'smooth_sandstone' if d==5 else 'smooth_quartz')
                u.set(2*k,77,d,K if d==5 else Q)
                fw_step(u,k,77,d,outward,True)
            # 券上贝壳与外翻的双叶。下檐在券顶轴线上抬起。
            fw_step(u,2*k,78,7,inward,True,'smooth_sandstone')
            fw_step(u,2*k,79,7,inward)
            fw_step(u,k,78,7,outward,True)
            u.set(k,79,7,Q)
            fw_step(u,k,80,7,inward)
            # 檐下转角、内侧券眉和天花的浅退晕。
            fw_step(u,2*k,78,4,outward,True)
            fw_step(u,a,78,4,2,True,'smooth_sandstone')
            u.set(a,79,4,C)
            u.set(a,80,4,K)
            u.set(a,79,3,S)
        for d in (5,6):
            u.set(0,77,d,'smooth_quartz_slab[type=top]')
        u.set(0,78,6,C)
        u.set(0,78,7,'sandstone_wall')
        # 第八幅西侧小亭，券顶中央一扇贝心，下窄上展，卷叶夹出。
        u.set(0,79,7,C)
        u.set(0,78,8,'sandstone_wall')
        u.set(0,79,8,'smooth_quartz_slab')
        for k in PAIR:
            fw_step(u,k,79,8,1 if k<0 else 3,True,'smooth_sandstone')
        u.set(0,80,7,C)
        # 两根柱间的窄龛里，上下两个瓶腹由束腰分开。上方另有两道花心。
        for dx,dz in ((3,5),(4,4),(5,3),(4,5),(5,4)):
            u.col(dx,71,dz,80,K if dx+dz==8 else S)
        # 斜壁两柱间的高龛。上瓶和小花心间的细悬缀收窄，束腰下另起瓶腹。
        for j,m in enumerate((G,K,Q,'diorite_wall',C,'diorite_wall',K,'sandstone_wall',F,C,K,C,Q)):
            u.set(5,68+j,5,m)
        for x,z in ((4,5),(5,4)):
            u.set(x,71,z,G)
            u.set(x,77,z,C)
            u.set(x,78,z,K)
            u.set(x,79,z,Q)
            u.set(x,80,z,G)
            # 瓶龛的两条浅框在上端挑起，隔开上下两方横饰。
            dx,dz=(4,6) if x==4 else (6,4)
            inward=0 if dz==6 else 3
            fw_step(u,dx,76,dz,inward,True)
            u.set(dx,77,dz,CAP)
            fw_step(u,dx,78,dz,inward,True,'smooth_sandstone')
            u.set(dx,79,dz,QT)
        u.box(-2,80,4,2,80,4,Q)
        u.box(-2,79,4,2,79,4,'smooth_quartz_slab[type=top]')
        u.box(-2,80,3,2,80,3,K)
        u.set(0,80,3,C)
    # 第八幅近面，两券间的台明在斜龛两头各转一次。内半连续承托，
    # 外半挑压顶、退腰。限东南可见的一面，南券正中及引桥仍留旧走线。
    for x,z,d in ((4,6,0),(6,4,3)):
        t.set(x,68,z,G)
        fw_step(t,x,69,z,d,False,'smooth_sandstone')
        fw_step(t,x,70,z,d,True)
    # 东阶靠龛端的阶帮，对着折角收边。阶前斜铺接回旧踏面。
    t.set(7,68,3,G)
    t.set(7,69,3,G)
    for x,z,m in ((7,4,Q),(7,5,K),(6,5,Q)):
        t.set(x,68,z,m)
    # 图八瓶上有短垂珠。以一格细轴收束，避免横栅与两边框连成一片。
    t.set(5,74,5,'chiseled_sandstone')
    t.set(5,76,5,'chain[axis=y]')
    # 旧有光源藏在亭心压花板后。檐间退成小八边形，脊端起翘。
    oct_layer(81,7,3,Q)
    oct_layer(82,7,3,'deepslate_tile_slab')
    oct_layer(82,6,3,'deepslate_tiles')
    oct_layer(83,5,2,'deepslate_tiles')
    oct_layer(84,4,2,K)
    oct_layer(85,5,2,Q)
    oct_layer(86,5,2,'deepslate_tiles')
    oct_layer(87,4,2,'deepslate_tiles')
    oct_layer(88,3,1,'deepslate_tile_slab')
    oct_layer(88,2,1,'deepslate_tiles')
    for i in range(4):
        u=t.at(0,0,i)
        for k in PAIR:
            fw_step(u,k,81,7,3 if k>0 else 1,True)
            fw_step(u,k,82,7,3 if k>0 else 1)
            fw_step(u,2*k,82,7,0,False,'deepslate_tile')
            u.set(3*k,82,7,BR)
            u.set(3*k,83,7,'waxed_exposed_cut_copper_slab')
            fw_step(u,3*k,83,6,0,False,'waxed_exposed_cut_copper')
            u.set(2*k,83,5,BR)
            fw_step(u,2*k,84,5,0,True)
            u.set(2*k,86,5,BR)
            u.set(2*k,87,5,'waxed_exposed_cut_copper_slab')
            fw_step(u,2*k,87,4,0,False,'waxed_exposed_cut_copper')
            u.set(k,88,3,BR)
            u.set(2*k,87,3,BR)
            u.set(3*k,82,5,BR)
            u.set(3*k,83,5,'waxed_exposed_cut_copper_slab')
        u.set(0,81,7,K)
        u.set(0,82,7,C)
        # 图八西亭，券心的贝壳上还有小弧檐穿出下层瓦坡。
        # 两肩先外翻，中脊高于两侧瓦口。背向两面依露出的两面推拟。
        for k in PAIR:
            inward=3 if k>0 else 1
            fw_step(u,k,81,8,inward,True,'smooth_sandstone')
            fw_step(u,k,82,8,inward)
            fw_step(u,k,83,7,inward,False,'deepslate_tile')
            fw_step(u,2*k,81,8,inward,True)
            fw_step(u,2*k,82,8,inward,False,'deepslate_tile')
        u.set(0,81,8,'smooth_quartz_slab[type=top]')
        u.set(0,82,8,K)
        u.set(0,83,8,'deepslate_tile_slab')
        u.set(0,83,7,'deepslate_tiles')
        u.set(0,84,7,QT)
        for x in range(-1,2):
            fw_step(u,x,83,5,0,False,'deepslate_tile')
            fw_step(u,x,84,5,0,True,'smooth_sandstone')
            fw_step(u,x,86,5,0,False,'deepslate_tile')
            fw_step(u,x,87,4,0,False,'deepslate_tile')
        # 宝座外张而上收，压盘以上收成两节，不另加层。
        u.set(0,88,2,BR)
        fw_step(u,0,89,1,0,False,'waxed_exposed_cut_copper')
        # 宝顶足部为外撇的卷筋，向上束入宽盘，盘上有扁腹及圆顶。
        # 卷根间留暗缝，在檐外斜看可见。只按图辨节次，不定金属材种。
        fw_step(u,0,89,2,0,False,'waxed_exposed_cut_copper')
        fw_step(u,0,90,1,0,False,'waxed_exposed_cut_copper')
        u.set(0,91,1,'smooth_quartz_slab[type=top]')
        for k in PAIR:
            u.set(k,89,1,'waxed_exposed_cut_copper_slab')
    t.set(0,81,0,O)
    t.set(0,80,0,'cut_sandstone_slab[type=top]')
    for y,m in enumerate((K,BR,J,BR,'sandstone_wall',C),89):
        t.set(0,y,0,m)


def fangwai_west_span(t):
    # 第八幅亭旁小桥，两墩、三道券花，三根带盖瓶的望柱。与图48西弯桥的对应仍属推定。
    # 第八幅及《大美圆明园》文件453页，石岸抵券脚。东北回水处的背面依现有岸线推接。
    # 只换露土，草顶和台脚不动。这里局部 x 向南，z 向西。
    for x,z in ((-5,-12),(-4,-11),(-3,-10),(-2,-9),(-2,-8),(-1,-7)):
        t.set(x,66,z,'andesite' if x%3==0 else 'tuff')
        if x>=-3:
            t.set(x,67,z,'cobblestone' if z%4==0 else 'andesite')
    # 原东北角低滩陷落一格。用两块半高岸石连回横路，不向水中延伸，级数为通行推拟。
    t.set(-4,68,-11,'andesite_slab')
    t.set(-4,68,-12,'stone_slab')
    # 第八幅亭旁桥的近面三孔相若，中孔稍大。按现有十一个格位排为三、一、三、一、三。
    # 只取立面比例。保留两岸落脚与中孔轴线，墩深、暗面和水下石脚均为推拟。
    for k in PAIR:
        t.box(-3,66,2*k,3,66,2*k,'stone_bricks')
        t.box(-3,67,2*k,3,67,2*k,'polished_andesite')
        # 墩脚随墩轴内收。旧位置接回邻床，东北水弯深一格，水面不筑横槛。
        for q in (-5,-4,4,5):
            deep=(k==-1 and q==-5)
            t.set(q,63,3*k,'clay' if deep else 'dirt')
            t.set(q,64,3*k,W if deep else ('gravel' if q<0 else 'clay'))
            t.set(q,65,3*k,W)
    # 东北桥角只向陆侧搭接一格，压在原水面之上；桥脚后退处以一块毛石托住旧半踏。
    # 图48北向弯岸与版画岸石为参照，背面做法推拟，外角仍留水。
    t.set(-3,67,-9,'andesite')
    t.set(-4,67,-11,'tuff')
    for z in range(-9,10):
        a=abs(z)
        toward=0 if z>0 else 2
        away=(toward+2)%4
        for x in range(-4,5):
            t.set(x,68,z,Q if abs(x) in (2,4) or a in (2,6,9) else G)
            if a<6: t.set(x,69,z,K if abs(x)==2 else G)
            elif a<8: t.set(x,69,z,QT)
        for k in PAIR:
            x=4*k
            inward=3 if k>0 else 1
            if a==9:
                t.col(x,61,z,68,G)
            elif not a:
                # 中券无第三墩。按紧邻南北两列床面退净旧石芯，衔接 Y63 的砂砾槽。
                t.col(x,61,z,62,'dirt')
                t.set(x,63,z,'gravel' if k>0 else 'sand')
                t.col(x,64,z,65,W)
            elif a==2:
                for q in (x,5*k):
                    t.col(q,63,z,64,G)
                    t.set(q,65,z,'diorite_wall[waterlogged=true]')
                    # 第八幅，两墩下部有错缝的横带，上部叶形石与券肩相接。
                    # 上下同轴。露水部分按一格见方收足。
                    # 两块相背倒阶原在墩脚对出一格横洞。券下仅见连续的下皮，不凿泄水眼。
                    t.set(q,66,z,'stone_bricks')
                    t.set(q,67,z,'chiseled_sandstone')
            if a<=6:
                # 两个叶形墩头正对三券的分界。中心和两侧券心各有一朵花。
                # 券底从桥心向两侧压低。墩间保留连续的半格凹进，花心挑出半格。
                if a in (2,6):
                    t.set(5*k,68,z,C)
                elif k>0:
                    if a in (1,3,5):
                        # 倒阶的实半朝相邻墩脚或外岸，三处券心上收半级。
                        for dx in range(-5,6):
                            fw_step(t,dx,68,z,toward if a==3 else away,True)
                    else:
                        t.box(-4,68,z,4,68,z,'smooth_quartz_slab[type=top]')
                # 三朵锁口花略低于压条，墩位在花间。下缘不低于 Y68。
                # 近面券花与三根盖瓶柱大致同轴，侧花不挤在墩顶。
                if a in (0,4):
                    # 中花与旁花均有凸心，边券各以外岸为一脚。
                    t.set(5*k,68,z,'chiseled_sandstone')
                    t.set(6*k,68,z,'stone_button[face=wall,facing='+('south' if k>0 else 'north')+']')
                    fw_step(t,5*k,69,z,inward,True,'smooth_sandstone')
                else:
                    # 墩上压条下折到叶头，侧面不留通缝。
                    fw_step(t,5*k,69,z,inward,True)
            if a>=8:
                t.set(x,69,z,C if a==8 else QT)
                if a==8: fw_step(t,x,70,z,away,False,'smooth_sandstone')
            elif a in (0,4):
                t.set(x,69,z,C)
                t.set(x,70,z,J)
                t.set(x,71,z,C)
                collar=73 if a else 74
                if not a:
                    t.set(x,72,z,K)
                t.set(x,collar-1,z,C)
                t.set(x,collar,z,'sandstone_wall')
                t.set(x,collar+1,z,'chiseled_sandstone')
                # 盖上小钮仅占瓶腹的一小部，不能再长出一段和瓶颈等高的直杆。
                t.set(x,collar+2,z,'stone_button[face=floor,facing='+('south' if k>0 else 'north')+']')
                # 三柱外面各压一道叶结，上齐瓶座，下收于窄柱身。扇心与下方锁石等出。
                t.set(5*k,70,z,'sandstone_wall')
                # 圆腹下另有小拱座，近面三处各可辨一枚扇心，背面依近面推排。
                fw_step(t,5*k,71,z,inward,True,'smooth_sandstone')
                if not a:
                    fw_step(t,5*k,72,z,inward)
                t.set(5*k,collar-1,z,'chiseled_sandstone')
                t.set(6*k,collar-1,z,'birch_button[face=wall,facing='+('south' if k>0 else 'north')+']')
            else:
                t.set(x,69,z,K)
                if a==7:
                    # 近岸卷头内也留一块斜排线。端板矮半级，外收于卷脚。
                    fw_step(t,x,70,z,inward,False,'smooth_sandstone')
                    t.set(x,71,z,QT)
                elif a in (1,3,5):
                    # 两道垂弧的叶脚朝望柱收，端头单独向岸上回卷。
                    d=away if a==3 else toward
                    back=inward if a==5 else d
                    fw_step(t,x,70,z,back,False,'smooth_sandstone')
                    fw_step(t,x,71,z,back,True)
                    fw_step(t,x,72,z,d)
                    fw_step(t,5*k,70,z,d,False,'smooth_sandstone')
                else:
                    # 故宫第八幅及同版另印，后栏露在弧线上方。弧下有带斜排线的
                    # 素心，两边叶脚分列。用相向半阶收成内凹薄板，背面随近面推作。
                    fw_step(t,x,70,z,inward,False,'smooth_sandstone')
                    fw_step(t,x,71,z,inward,True)


def fangwai_landing(t):
    # 沿用窄引道。两端各留三格净宽，北端最后三行同亭阶相衔。
    for k in PAIR:
        for z in (-9,0,9):
            t.col(2*k,61,z,67,G)
    for z in range(-7,10):
        for x in range(-2,3):
            t.set(x,68,z,Q if abs(x)==2 or z%4==0 or z<=-5 else 'spruce_planks')
        for k in PAIR:
            x=2*k
            if z==-7:
                continue
            if z in (-6,0,6):
                t.set(x,69,z,C)
                t.set(x,70,z,'sandstone_wall')
                t.set(x,71,z,CAP)
            elif -6<z<6:
                if z==-5:
                    t.set(x,69,z,K)
                else:
                    t.set(x,69,z,F)
                t.set(x,70,z,QT)
            elif z!=9:
                t.set(x,69,z,QT)

    # 第八幅亭前两岸皆为大小相间的散石，接到临水踏步下。
    # 图91仅校河弯。限原干岸的露土面，既有窄引桥及其下的桩脚和水格不动。
    for x in (-4,-3):
        t.set(x,66,-6,'tuff' if x==-4 else 'andesite')
    for x in range(3,8):
        t.set(x,67,-6,('stone','tuff','andesite','tuff','stone')[x-3])
    for x in range(-2,8):
        t.set(x,66,6,'tuff' if x%4 in (0,1) else 'andesite')
    for x in range(-3,3):
        t.set(x,67,6,('andesite','stone','tuff')[x%3])


def fangwai_east_dais(t):
    """方外观横路东段。图48两端放宽的踏跺之间有一座折角台，图八见束腰和瓶栏。"""
    # 只在旱地起台。北边止于旧岸顶，不把东西阶下打通成第三座水桥。
    for x in range(-6,7):
        u=abs(x)
        w=min(5,9-u)
        for z in range(-w,w+1):
            edge=abs(z)==w
            t.set(x,68,z,G)
            t.set(x,69,z,K if edge else S)
            if edge:
                fw_step(t,x,70,z,0 if z>0 else 2,True,'smooth_sandstone')
            else:
                t.set(x,70,z,S)
            t.set(x,71,z,Q if edge or abs(z)==2 else G)
    # 南北各三面透栏。正面两角柱之间排五根细栏，斜面沿阶口收回。
    # 方柱上的小瓶以短颈和半盖写轮廓。栏心圆饰、柱面交叉纹不作铭文。
    for k in PAIR:
        for x in range(-3,4):
            t.set(x,72,k*5,'diorite_wall' if x%2 else F)
            t.set(x,73,k*5,QT)
        for h in PAIR:
            for x,z in ((4,5),(5,4),(6,3)):
                t.set(h*x,72,k*z,'diorite_wall' if x==5 else F)
                t.set(h*x,73,k*z,QT)
            for x,z in ((3,5),(6,3)):
                t.set(h*x,72,k*z,C)
                t.set(h*x,73,k*z,'sandstone_wall')
                t.set(h*x,74,k*z,QT)
    # 阶上窄下宽，六道弧线作六次半级，外角比中段先收。
    for h in PAIR:
        for i,w in enumerate((3,3,3,4,4,4,4,5,5,5,5)):
            x=h*(7+i)
            for z in range(-w,w+1):
                a=abs(z)
                j=i+(1 if a>=3 else 0)
                rise=6-j//2
                y=68+rise//2
                t.col(x,68,z,y,S)
                t.set(x,y,z,Q if a==w or not rise%2 else G)
                if rise%2:t.set(x,y+1,z,QT)
                if a!=w:continue
                # 越往两头栏带越低，卷根伏于斜肩上。末一级不放直立望柱。
                if i==10:
                    fw_step(t,x,y+1,z,3 if h>0 else 1)
                    continue
                t.set(x,y+1,z,C if i in (1,7) else K)
                if i in (1,7):
                    fw_step(t,x,y+2,z,3 if h>0 else 1)
                elif rise%2:
                    t.set(x,y+2,z,QT)
                else:
                    fw_step(t,x,y+1,z,3 if h>0 else 1)
    # 绕台脚转角的浅边。南侧照图铺出，北侧不压进低岸。
    for x in range(-17,18):
        a=abs(x)
        if a<=7:
            v=min(6,11-a)
            t.set(x,68,v,Q if a%2 else K)
            t.set(x,69,v,A)
        elif a>=14:
            t.set(x,68,6,K if a%2 else Q)
            t.set(x,69,6,A)





def fangwai_bank(s):
    # 第八幅卷栏下石边，集中在横路交叉口。横轴贯通，不将南桥另作明水。
    for x in range(-20,21):
        for z in range(38,43):
            if z in (38,42): m=K if x%2 else Q
            else: m=Q if (x+2*(z%2))%5==0 else G
            s.set(x,68,z,m)
    # 第八幅横路两侧有斜铺边带，东接台脚，西在亭前窄桥口断开。
    # 保持横路中行与西弯桥的平接。
    for x in range(-45,38):
        if abs(x)<=20 or -41<=x<=-37:continue
        for z in (38,39,41,42):
            if s.get(x,68,z)!=G:continue
            if z in (38,42):
                s.set(x,68,z,K if x%2 else Q)
            elif (x+2)%5==0:
                s.set(x,68,z,Q)
    # 第八幅的横路为三皮错缝。贴两桥的窄边各分三块，长心约占一半，
    # 边缝向外错开，不沿用桥面三股的等分。北口同样收在半圆阶脚前。
    for z,r in ((38,6),(42,6),(20,7)):
        for x in range(-r,r+1):
            s.set(x,68,z,Q if abs(x)==4 else (G if z==20 else 'polished_andesite'))
    # 临水亭外分层修剪的树冠、石岸与树根，依第八幅左下角。刻图密度不足以复原单株。
    for x,z in ((-61,16),(-54,15),(-49,17)):
        clipped_egg(s,x,z)
    for x in range(-64,-44):
        z=19 if x%5 in (0,4) else 20
        s.set(x,68,z,'tuff' if x%4 else 'andesite')
        s.set(x,69,z,'stone_slab' if x%5 else 'andesite')
        if x%5==1: s.set(x,69,z-1,'andesite_slab')
    # 第八幅亭东阶下折铺外沿接散石。两处低滩与台角、栏下岸肩原差一格，
    # 以半高石连起落，只供循岸近看。亭南窄引桥是旧游线，勿当作画中的三孔桥。
    for i in range(-41,-29):
        s.set(i,66,23,'stone' if i%5<2 else 'tuff')
        if i<=-37 or i in (-30,-31):
            s.set(i,67,23,'andesite' if i%3 else 'tuff')
    for i in (-31,-28):
        s.set(i,67,22,'tuff')
        s.set(i,68,22,'andesite')
    for i in (-30,-29):
        s.set(i,67,22,'andesite')
        s.set(i,68,22,'andesite_slab' if i==-30 else 'stone_slab')
    # 据版画西岸叠石。轴桥两翼的岸脚用杂色毛石压边，不封券口，不另伸进水道。
    # 西弯南岸的两条低岸在桥下仍能看见，北岸随水口折向东侧。
    for x,start in ((-60,34),(-48,40)):
        for z in range(start,51):
            s.set(x,66,z,'tuff' if z%3 else 'andesite')
            s.set(x,67,z,'andesite' if z%4 else 'cobblestone')
            if z>=46:
                s.set(x,68,z,'tuff' if z%3 else 'stone')
                if (x+z)%4 in (0,1):
                    s.set(x,69,z,'andesite_slab')
    for edge in (23,35):
        # 两岸均在水边止步。桥台下作两层石面，桥外接散石。
        s.box(-7,66,edge,7,66,edge,'stone')
        s.box(-7,67,edge,7,67,edge,G)
        for k in PAIR:
            for i in range(8,23):
                m=(i*i+edge+3*k*i)%11
                s.set(i*k,66,edge,'tuff' if m<5 else 'andesite')
                s.set(i*k,67,edge,('stone','andesite','tuff','cobblestone')[m%4])
                if i>8 and m in (1,2,4,7,8):
                    s.set(i*k,68,edge,'stone_slab' if m<5 else 'andesite_slab')
    # 东回梯的花栏外沿，叠石在较低的岸脚上收成一道半格石唇。
    for i in range(25,30):
        s.set(i,68,21,'andesite_slab' if i%3 else 'stone_slab')
    # 水边散叠低石，不再凿宽水道。两端收在阶脚外。
    for k in PAIR:
        for i in range(10,24):
            z=21-(i%6==0)
            s.set(k*i,68,z,G if i%3==0 else 'andesite')
            s.set(k*i,69,z,'andesite_slab' if i%5 else 'stone')
            if i%4==1: s.set(k*i,69,z-1,'stone_slab')
    # 第八幅两道束腰间的横路。三皮石缝在桥口前相错，南北窄边仍按旧长心短肩。
    for z in (39,40,41):
        cuts=(-6,-4,-2,0,3,5,7) if z==40 else (-7,-5,-3,-1,2,4,6,8)
        for x in range(-8,9):
            s.set(x,68,z,(G,Q)[sum(x>=u for u in cuts)%2])
    # 花栏下毛石岸在亭东接桥台，原低滩两头露直坎。只托岸脚，保留滩心和水口。
    for i in range(-29,-22):
        s.set(i,66,23,'tuff' if i%3 else 'andesite')
    for i in (-29,-28,-23):
        s.set(i,67,23,'tuff' if i==-28 else 'andesite')
        s.set(i,68,23,'stone_slab' if i==-29 else 'andesite_slab')
    # 南岸两处散石接横路，西端柱脚外压一格毛石。踏面依行走尺度折算。
    for i in (-25,-24,-23,23,24,25,26):
        s.set(i,66,35,'andesite' if i%3 else 'tuff')
    for i in (-24,24,26):
        s.set(i,68,35,'andesite_slab' if i==24 else 'stone_slab')
    s.set(-9,68,35,'andesite')


def fangwai_south_border170(s):
    """第八幅南段东卷足以外。路南花边及东台前一折低石，止在竹亭双坛之前。"""
    # 608、162同版。两丛各有一圈交带，东梢卷回。横路、东栏和原两株树定范围。
    # 3/95 图47在南路东侧另有小圈点。压边高度和花材均推拟，不作水口。
    # 相对楼心 X+12..36、Z+50..55。西边空出至 X+10 的旧走道。
    rim = (
        '...====......====....===.',
        '.==....==..==....==.=...=',
        '=..rOwr..==..wOrp..=..=.=',
        '=..wp...=..=..pr..=.==..=',
        '.==...==....==..==....==.',
        '...===........==.........',
    )
    bloom = {'w':'white_tulip','p':'allium','r':'flowering_azalea_leaves[persistent=true]'}
    for v,row in enumerate(rim,50):
        for u,c in enumerate(row,12):
            if c=='=':
                s.set(u,69,v,'smooth_sandstone_slab')
            elif c=='O':
                s.set(u,69,v,'grass_block')
                s.set(u,70,v,'white_tulip' if u<20 else 'pink_tulip')
            elif c in bloom:
                s.set(u,69,v,bloom[c])
    # 中腰低花独立。东端与石丛之间让开旧南北路，勿把远处台座的瓶栏接来。
    s.set(21,69,53,'oxeye_daisy')
    # 右下角石头自树旁向东挑出，西端折南。压低石脚，不循明暗开沟。
    for v,row in enumerate(('.....g..g.', '...ghsHssH', '.sHHHsg.s.', 'sHsH......',
                            '.sh.......', '..ss......'),51):
        for u,c in enumerate(row,40):
            if c=='g':
                s.set(u,69,v,'grass')
            elif c in 'shH':
                s.set(u,68,v,'andesite' if (u+v)%2 else 'tuff')
                if c=='s':
                    s.set(u,69,v,'andesite_slab' if u%2 else 'stone_slab')
                else:
                    s.set(u,69,v,'tuff' if u%2 else 'andesite')
                    if c=='h':
                        s.set(u,70,v,'stone_slab')


def bamboo_court(s):
    # 图48西端：南桥与圆池之间是一对瓣形双线，南端向池收尖。
    # 按现池径重采样，短轴受既定桥、池间距限制；第九幅临桥一面作波形低槛。
    rows=((15,26),(13,28),(12,29),(11,29),(11,29),(12,29),
          (13,28),(15,27),(16,24),(16,21),(16,18),(16,16))
    bed={(x,z) for z,(a,c) in enumerate(rows,59) for x in range(a,c+1)}
    lip=border(bed)
    foot={(x+i,z+j) for x,z in lip for i in (-1,0,1) for j in (-1,0,1)}-bed-lip
    # 填彩本仅参看花和栏缘的明暗。底盘留两道边，凹下半砖，突起处卷花。
    crests=((11,60),(15,58),(20,58),(25,58),(29,59),(30,63),
            (28,66),(22,68),(16,71),(14,66),(10,63))
    for k in PAIR:
        for x,z in sorted(foot):
            if s.get(k*x,68,z) is None:
                s.set(k*x,68,z,S)
        for x,z in sorted(lip):
            s.set(k*x,68,z,G)
            near=min(hypot(x-u,z-v) for u,v in crests)
            if near<1.5:
                s.set(k*x,69,z,C if near<.9 else Q)
                if near<.9:
                    s.set(k*x,70,z,'waxed_weathered_cut_copper_slab')
            else:
                s.set(k*x,69,z,'polished_diorite_slab')
        # 花丛内高外低，近桥一面留出压边，花色与株数均为表现性取样。
        for x,z in sorted(bed):
            d=min(hypot(x-u,z-v) for u,v in ((14,62),(18,61),(23,62),(27,62),(19,65),(25,65)))
            high=d<=1.5
            s.set(k*x,68,z,'dirt' if high else 'grass_block')
            if high:
                s.set(k*x,69,z,'grass_block')
            h=(x*x+11*z+z*z*3+x*z*7)%13
            if d==0 or h<6:
                s.set(k*x,69+high,z,('pink_tulip','allium','white_tulip','pink_tulip',
                                    'azure_bluet','oxeye_daisy')[h%6])
            elif h<11:
                s.set(k*x,69+high,z,'flowering_azalea_leaves[persistent=true]' if h<8
                      else 'azalea_leaves[persistent=true]')
    # 第八、九幅的方砖中道在桥和池脚间相接。环池为平地，不动半砖压沿与静水。
    for z in range(58,81):
        for x in range(-10,11):
            d=hypot(x,z-65)
            if s.get(x,69,z) is not None or s.get(x,68,z) in (W,S): continue
            if d<10.5:
                a=atan2(x,z-65)*8/pi
                mat=G if d>9.7 else Q if abs(a-round(a))<.15 else K
            elif abs(x)<=3:
                mat='andesite' if abs(x)==3 else Q if z%4==0 or x==0 else K
            else:
                continue
            s.set(x,68,z,mat)


def clipped_egg(s,x,z):
    # 第八、九幅桥旁及亭翼的小树，下两层横剪、顶端收卵形。
    s.set(x,68,z,'grass_block')
    for j,r in enumerate((2,3,1,2,3,1,2,2,1)):
        s.disk(x,71+j,z,r,L)
    s.col(x,69,z,77,'spruce_log')
    s.set(x,80,z,L)


def wuzhu_roof(t,level,r,eave):
    """铜版第九幅。下檐出挑，上檐小一圈。中亭腰间独用直格，另外四亭为卷纹。"""
    reed='stripped_bamboo_block'
    red='stripped_mangrove_log'
    rim='bamboo_mosaic'
    q=r-1
    # 角部抽长竹筒。下檐环廊的内口不铺成楼板，向上可看透腰窗。
    for a in range(4):
        u=t.at(0,0,a)
        orient='axis='+('x' if a%2==0 else 'z')
        for x in range(-r-2,r+3):
            k=abs(x)
            u.set(x,eave,r+2,'red_nether_brick_slab[type=top]')
            if k<=r+1:
                u.set(x,eave,r+1,R)
                u.set(x,eave+1,r+1,'red_nether_brick_slab')
            if k<=r:
                u.set(x,eave,r,red+'['+orient+']')
                u.set(x,eave+1,r,R)
            if k<=q:
                u.set(x,eave+1,q,rim)
                u.set(x,eave+2,q,'cyan_stained_glass_pane')
                u.set(x,eave+3,q,'yellow_stained_glass_pane' if not k else 'cyan_stained_glass_pane')
                u.set(x,eave+4,q,reed+'['+orient+']')
                if not level:
                    if k==0:
                        u.set(0,eave+2,q,C)
                        u.set(0,eave+3,q,rim)
                    elif k==1:u.set(x,eave+2,q,'bamboo_mosaic_slab')
                    elif k==2:u.col(x,eave+2,q,eave+3,'bamboo_fence')
                else:
                    if k==0:u.set(0,eave+2,q,'bamboo_mosaic')
                    if k==1:u.set(x,eave+2,q,'bamboo_mosaic_slab[type=top]')
                    if k==2:u.set(x,eave+3,q,'bamboo_mosaic_slab')
                    if k==3:u.set(x,eave+2,q,rim)
        for k in PAIR:
            u.col(k*q,eave+1,q,eave+4,red)
            u.set(k*q,eave+1,q,rim)
            # 下檐角短翘，额下竹束端头叠出。装饰与主额枋相连。
            u.set(k*(r+2),eave,r+2,R)
            u.set(k*(r+2),eave+1,r+2,'nether_brick_slab')
            u.set(k*(r+1),eave-1,r,'bamboo_mosaic_slab[type=top]')
            u.set(k*r,eave-1,r+1,'bamboo_mosaic_slab[type=top]')
            u.set(k*r,eave-1,r,reed)
            u.set(k*(r+1),eave+1,r+1,'nether_brick_slab')
    # 上檐屋面中脊缓起，脊线以深色细边区分。正中只有一支宝顶。
    h=eave+4
    for z in range(-r-1,r+2):
        for x in range(-r-1,r+2):
            d=max(abs(z),abs(x))
            rid=abs(z)==abs(x)
            if d==r+1:
                t.set(x,h,z,'nether_brick_slab[type=top]' if rid else 'red_nether_brick_slab[type=top]')
                if rid:t.set(x,h+1,z,'nether_brick_slab')
            else:
                height=h+round(3*(1-d/r)**1.6)
                if height>h:t.set(x,height-1,z,R)
                t.set(x,height,z,'nether_bricks' if rid and d else R)
                if rid and d:t.set(x,height+1,z,'nether_brick_slab')
    t.set(0,h+4,0,'sandstone_wall')
    if level==2:
        t.set(0,h+5,0,'chiseled_sandstone')
        t.set(0,h+6,0,'sandstone_wall')
        t.set(0,h+7,0,CAP)
    elif level==1:
        t.set(0,h+5,0,'chiseled_sandstone')
        t.set(0,h+6,0,CAP)
    else:
        t.set(0,h+5,0,'sandstone_wall')
        t.set(0,h+6,0,QT)


def wuzhu_face(t,level,r,h,a):
    """中亭门头作上收曲线，翼亭用较宽的折角挂落，正面柱距随亭身变化。"""
    u=t.at(0,0,a)
    beam='bamboo_mosaic'
    post='stripped_mangrove_log'
    node='stripped_bamboo_block'
    side=a%2
    axis='[axis='+('x' if not side else 'z')+']'
    jamb=3 if level==2 else 2
    # 外面四角木骨，竹节和槛下木框以邻近方块示意。
    u.box(-r,h-1,r,r,h-1,r,node+axis)
    for k in PAIR:
        u.col(k*r,69,r,h-1,post)
        u.set(k*r,69,r,G)
        for y in range(72,h-1,3):u.set(k*r,y,r,'mangrove_planks')
        u.col(k*jamb,69,r,h-2,node if side else post)
        u.set(k*jamb,69,r,K)
        u.set(k*jamb,h-2,r,beam)
        u.col(k*jamb,70,r-1,h-2,'bamboo_fence')
        # 北面左右各一樘，中亭上下三圆花，其余四亭各以六角镜心为主。
        x=(r-1)*k
        u.set(x,69,r,beam)
        for y in range(70,h-1):
            u.set(x,y,r,'cyan_stained_glass')
        u.set(x,70,r,'bamboo_mosaic')
        # 北面留出竹编细格和贝饰的面层；素模保留彩色镜心。
        if not level:
            for j,y in enumerate((71,73)):
                u.set(x,y,r,C if j==1 else 'yellow_stained_glass')
                if a!=2:u.set(x,y,r+1,'bamboo_mosaic_slab' if j!=1 else 'smooth_quartz_slab')
        else:
            center=73 if level==1 else 74
            for y in (center-2,center+2):u.set(x,y,r,'yellow_stained_glass')
            u.set(x,center,r,C)
            if a!=2:
                u.set(x,center,r+1,'birch_button[face=wall,facing='+('south','west','north','east')[a]+']')
                u.set(x,center-1,r+1,'birch_slab[type=top]')
                u.set(x,center+1,r+1,'birch_slab')
            u.set(x,h-2,r,beam)
        if a==0:u.set(x,70,r+1,'birch_trapdoor[open=true,facing=south]')
        # 门框内退一层，侧向的廊口留净，支承两端的挂落。
        if not side:
            if a==0:u.set(k*jamb,h-2,r+1,'bamboo_mosaic_slab[type=top]')
            u.set(k*r,69,r+1,'polished_diorite_slab')
    # 门头折角与扇心。上部图案无可释的匾字。
    for x in range(-jamb+1,jamb):
        v=abs(x)
        low=73 if not level else (74 if level==1 else 75)
        if v==0:low+=1
        if level==2 and v==1:low+=1
        if side:low=max(low,74)
        for y in range(low,h-1):
            u.set(x,y,r,'orange_stained_glass' if (y+v)%2 else 'cyan_stained_glass')
        u.set(x,low,r,beam if v else 'chiseled_sandstone')
        u.set(x,low-1,r,'bamboo_mosaic_slab[type=top]')
        if v==0:
            u.set(0,h-2,r,beam)
            if level and a!=2:u.set(0,h-2,r+1,'bamboo_mosaic_slab')
        elif not side and level:
            u.set(x,h-2,r,'bamboo_fence')
            if a==0:u.set(x,low,r+1,'bamboo_slab[type=top]')


def wuzhu_pavilion(s,x,z,level):
    r=(4,4,5)[level]
    h=(76,77,79)[level]
    t=s.at(x,z)
    t.box(-r,68,-r,r,68,r,G)
    t.box(-r,69,-r,r,69,r,'bamboo_mosaic_slab')
    # 重檐通亭。廊与亭共用半格台明。内侧脚边不设无据的坐具。
    t.box(-r,70,-r,r,h-1,r,A)
    for a in range(4):wuzhu_face(t,level,r,h,a)
    if level==2:
        # 端头外侧不见门口，保留祖本格扇封端，以内向侧扇的槛位折算。
        outer=t.at(0,0,3 if x>0 else 1)
        for j in range(-2,3):
            outer.set(j,69,r,'bamboo_mosaic')
            outer.set(j,70,r,'bamboo_mosaic' if j%2==0 else T)
            for y in range(71,75):
                outer.set(j,y,r,'stripped_bamboo_block' if j%2==0 else 'cyan_stained_glass')
            outer.set(j,75,r,'bamboo_mosaic')
        # 由北向南望西端亭可见后排双扇，合在当中，两边各留一格。东西端按对称转译。
        t.col(0,69,r,h-2,'stripped_mangrove_log')
        for k in PAIR:
            t.col(k,69,r,h-3,'bamboo_mosaic')
            t.set(k,70,r,C)
            t.set(k,71,r,'cyan_stained_glass')
            t.set(k,72,r,'orange_stained_glass')
            t.set(k,73,r,'cyan_stained_glass')
            t.set(k,74,r,T)
            t.set(k,75,r,'bamboo_mosaic')
            t.set(k,74,r-1,'birch_button[face=wall,facing=north]')
    # 四根井字束枋连在柱间，腰檐之上仍为一座亭的空腔。
    for k in PAIR:
        t.box(-r+1,h-1,k*(r-1),r-1,h-1,k*(r-1),'stripped_bamboo_block[axis=x]')
        t.box(k*(r-1),h-1,-r+1,k*(r-1),h-1,r-1,'stripped_bamboo_block[axis=z]')
        t.set(k*(r-1),h-2,r-1,'bamboo_mosaic')
        t.set(k*(r-1),h-2,1-r,'bamboo_mosaic')
    wuzhu_roof(t,level,r,h)
    # 沿用原稿居中灯，随内檐调整吊高。吊杆上端须在宝顶下接实体。
    t.col(0,h+1,0,h+5,'chain')
    light(t,0,0,h+2,3)


def wuzhu_gallery(s,k,x0,course,posts):
    """图九。中间两段短廊转得急，两翼长廊两端取直，折处留窄门。"""
    beam='bamboo_mosaic'
    red='stripped_mangrove_log'
    for i in range(1,len(course)-1):
        j=x0+i
        x=k*j
        z=course[i]
        before,after=course[i-1],course[i+1]
        s.box(x,68,z-3,x,68,z+3,G)
        s.box(x,69,z-3,x,69,z+3,'bamboo_mosaic_slab')
        # 斜接处沿两侧壁线交错延长，格扇两端连到柱，不让对角开缝成为侧门。
        for side in PAIR:
            a=z+side*3
            b=(before if side==1 else after)+side*3
            for v in range(min(a,b),max(a,b)+1):
                jamb=j in posts or v!=a
                s.set(x,68,v,G)
                if j in (24,25):
                    s.set(x,69,v,'bamboo_mosaic_slab')
                    s.set(x,74,v,beam)
                    s.set(x,73,v,'bamboo_mosaic_slab[type=top]')
                    if j==25:s.set(x,74,v,'chiseled_sandstone')
                elif jamb:
                    s.col(x,69,v,74,red if v==a else 'bamboo_mosaic')
                    s.set(x,69,v,G)
                    s.set(x,74,v,beam)
                    if j in (23,26):s.set(x,72,v,C)
                else:
                    # 铜版每扇有上下两列花心。上排较大，下排缩在槛下。
                    s.set(x,69,v,beam)
                    s.set(x,70,v,'orange_stained_glass')
                    s.set(x,71,v,'bamboo_mosaic_slab[type=top]')
                    s.set(x,72,v,'cyan_stained_glass' if v!=a or b!=a else 'chiseled_sandstone')
                    s.set(x,73,v,'yellow_stained_glass' if j%2 else 'lime_stained_glass')
                    s.set(x,74,v,'stripped_bamboo_block[axis=x]')
                    if side>0 and v==a and a==b and j!=19:
                        face='south' if side>0 else 'north'
                        s.set(x,72,v+side,'birch_button[face=wall,facing='+face+']')
        # 檐前垂短筒，内枋与每段脊连成一顶，坡面随曲线折回。
        for v in range(min(z-4,after-3),max(z+4,before+3)+1):
            m=abs(v-z)
            if m>=4:
                s.set(x,75,v,'red_nether_brick_slab')
            elif m==3:
                s.set(x,75,v,R)
            elif m==2:
                s.set(x,75,v,R)
                s.set(x,76,v,'red_nether_brick_slab')
            else:
                s.set(x,76,v,R)
                if m==0:s.set(x,77,v,'nether_brick_slab')
                if j in posts:s.set(x,75,v,'stripped_bamboo_block[axis=z]')
        if j in posts:
            s.box(x,75,z-2,x,75,z+2,'stripped_bamboo_block[axis=z]')


def bamboo_galleries(s):
    """图47柱位与第九幅北立面相互校正。X 正向为东，在铜版左手。"""
    for k in PAIR:
        wuzhu_gallery(s,k,4,(88,88,87,86,84,82,81),(4,7,10))
        wuzhu_gallery(s,k,18,(81,81,81,81,80,80,79,78,77,76,75,74,73,73,73,73),
                      (18,21,23,26,28,30,33))
    wuzhu_pavilion(s,0,88,0)
    for k in PAIR:
        wuzhu_pavilion(s,k*14,81,1)
        wuzhu_pavilion(s,k*38,73,2)


def wuzhu_poolside(s):
    """第九幅。亭前的三列砖路、环池窄边和低圆喷座。原池口及所有水束不动。"""
    # 铜版里的环座有上下两层，足部内收，水口外是仰瓣。避开池底和原水面。
    t=s.at(0,65)
    t.set(0,69,0,C)
    t.set(0,70,0,'chiseled_sandstone')
    for j,face in enumerate(('north','east','south','west')):
        a=t.at(0,0,j)
        a.set(0,69,1,'smooth_sandstone_stairs[facing='+face+']')
        a.set(0,70,1,'cut_sandstone_slab[type=top]')
        a.box(-1,71,2,1,71,2,A)
        a.set(1,71,1,A)
        a.set(0,71,1,'quartz_stairs[facing='+face+']')
        a.set(0,72,1,QT)
    # 主道窄色带接两边，左右不排满花株。双坛及池压沿以外的浅色铺地顺廊收回。
    for x in range(-44,45):
        u=abs(x)
        south=(84 if u<=4 else 88-u if u<10 else 77 if u<=18 else
               78-round(.55*(u-18)) if u<32 else 68)
        for z in range(63,south+1):
            if s.get(x,69,z) is not None:continue
            d=hypot(x,z-65)
            if d<=7.5:continue
            if z>=74 and u<=3:
                if u<=1:mat=Q if (z+x)%4==0 else K
                elif u==2:mat=G if z%2==0 else 'andesite'
                else:mat=Q
                s.set(x,68,z,mat)
            elif s.get(x,68,z) is None and (u<=30 or z>=65):
                s.set(x,68,z,G if z==south or u==44 else S)


def fangwai_and_luosi_stones(b):
    """图47、48、59及晚图91。按水弯、台肩、东西门定位置，石层和树态推拟。"""
    # 地样的石丛分簇，土脊只在西弯南面连续。不要盖住原曲栏、门槛和池岸。
    heights = {}
    def mound(x,z,rx,rz,h,shear=0):
        for u in range(-rx,rx+1):
            for v in range(-rz,rz+1):
                d=(u/rx)**2+(v/rz)**2
                if d>1:continue
                a=x+u
                c=z+v+round(shear*u/rx)
                rise=round((1-d)**.78*h+.26*sin(.71*a+.24*c)+.19*sin(.4*a-.95*c))
                if a<=3646 and c>=688:rise=min(rise,2)
                if rise>0 and b.get(a,69,c) is None and b.get(a,68,c) is None:
                    heights[a,c]=max(heights.get((a,c),0),rise)

    # 西弯桥南，图48长云线自南三间屋前斜出，绕水南伸向竹亭西端。
    # 原短房前的六组山石到 X3637 为止。脊部盖过原地面局部三格起伏，坡脚不削地。
    for part in ((3644,685,7,4,4,2),(3651,688,10,9,6,2),(3656,690,8,11,7,2),
                 (3665,691,12,7,5,1),(3674,690,10,7,6,-1),(3684,693,11,6,4,2),
                 (3692,692,6,4,3,-1)):
        mound(*part)
    for (x,z),h in heights.items():
        for i in range(1,h+1):
            cap='grass_block' if (3*x+z)%13 else 'moss_block'
            b.set(x,68+i,z,cap if i==h else 'dirt')

    def put(x,y,z,m):
        if b.get(x,y,z) is None:
            b.set(x,y,z,m)
    def stone(x,z,r,w,h,lean=0):
        # 层石先作稳定的脚，再逐层收薄；表面用短平石分开折纹。
        for u in range(-r,r+1):
            for v in range(-w,w+1):
                d=((u-.28*sin(z+v))/r)**2+((v+.34*cos(x+u))/w)**2
                if d>1:continue
                a,c=x+u,z+v
                y=68+heights.get((a,c),0)
                if y==68 and b.get(a,68,c) is not None:continue
                top=max(1,round(h*(1-.62*d)+lean*u/r+.72*sin(a*.83+c*.45)))
                for j in range(1,top+1):
                    m=('andesite','tuff','stone','andesite','tuff','mossy_cobblestone')[(j+(a-c)//4+(x+z)%5)%6]
                    put(a,y+j,c,m)
                if (a+2*c)%5<2:
                    put(a,y+top+1,c,'stone_slab' if a%3 else 'andesite_slab')

    def tree(x,z,h,k):
        # 分叉松柏与杂树。避免把远景的连续冠线做成整片树篱。
        y=68+heights.get((x,z),0)
        trunk='spruce_log' if k>0 else 'oak_log'
        leaf=L if k>0 else 'oak_leaves[persistent=true]'
        for j in range(1,h+1):put(x,y+j,z,trunk)
        crowns=[(x,y+h,z,3+(h%3==1))]
        for dx,dz,t in ((k,0,h-6),(0,-k,h-4),(-k,0,h-3)):
            length=3+(h+dx+z)%2
            for j in range(1,length+1):
                a,c=x+j*dx,z+j*dz
                put(a,y+t,c,trunk)
                if j in (2,length):
                    t+=1
                    put(a,y+t,c,trunk)
            crowns.append((a,y+t,c,3 if dx else 2))
        if h>12:crowns.append((x,y+h-3,z,3))
        for a,l,c,r in crowns:
            for u in range(-r,r+1):
                for v in range(-r,r+1):
                    for j in (-1,0,1,2):
                        if u*u+v*v+2*j*j<=r*r+((a+2*u-v+c)%3)-1:
                            put(a+u,l+j,c+v,leaf)

    for p in ((3647,684,4,2,3,1),(3651,685,3,2,3),(3661,687,4,3,3,-1),
              (3666,688,4,2,2),(3673,685,4,2,3),(3679,687,3,2,2,-1),
              (3687,689,4,2,3,-1),(3692,691,3,2,2)):
        stone(*p)
    for p in ((3650,691,14,1),(3657,692,11,-1),(3667,693,13,1),
              (3676,690,15,-1),(3684,694,12,1),(3692,694,10,-1)):
        tree(*p)

    # 图47弧梯外侧分两簇，第八幅楼前两边见树干和墙身。保留后门至两处墙下水口的夹道。
    for p in ((3674,599,4,3,3,-1),(3682,596,4,3,4),(3687,601,3,3,3),
              (3691,603,4,2,3,-1),(3710,597,3,2,2),(3774,596,5,3,3,1),
              (3782,595,4,2,3,-1),(3779,601,3,3,2)):
        stone(*p)
    for p in ((3677,607,15,1),(3681,591,13,-1),(3686,606,17,1),
              (3692,596,16,-1),(3671,595,14,1),(3772,595,17,1),
              (3776,601,14,-1),(3784,600,17,1),(3781,609,13,-1)):
        tree(*p)

    # 东台以东至海晏堂西池。图48与图91同见两圆，北沿北缘、南沿南缘有回抱状石带。
    # 圆心无明确器物、井或水纹。仅依单圈尽量平接草地，不作水法和池筒。
    for k in PAIR:
        for u in range(-7,8):
            for v in range(-7,8):
                r=u*u+v*v
                if 31<=r<=48:
                    put(3834+u,68,648+k*(31+v),G if (u+v)%4 else 'andesite')
        for x,d,r,w,h in ((3820,38,3,2,2),(3825,41,4,3,3),(3832,43,4,2,3),
                          (3837,42,4,3,4),(3842,39,4,3,4),(3845,34,3,4,5),
                          (3845,29,3,3,4),(3847,25,3,2,3)):
            if k>0 and x<3831:x-=4
            stone(x,648+k*d,r,w,h,k)
        for x,d,h in ((3818,46,12),(3837,47,15),(3849,38,13)):
            tree(x,648+k*d,h,k)

    # 图59，螺蛳牌楼长池后有独立散石。北群过东折，南群止于门道两旁。
    # 第十九幅两端树干从石隙露出；原两池的石脚、水线、过路和岸栏均不动。
    for p in ((4566,609,4,3,5,1),(4567,602,4,3,3,-1),(4574,597,4,2,4),
              (4586,594,4,2,2),(4613,596,4,2,3),(4624,596,4,2,4,-1),
              (4632,598,5,3,5),(4638,603,5,3,3,1),(4642,599,4,2,2),
              (4649,601,4,2,3),(4639,610,4,3,3,-1),(4633,613,3,2,2),
              (4566,684,4,3,4),(4569,690,3,3,3,-1),(4574,697,4,3,4,1),
              (4579,702,4,2,2),(4589,705,4,3,4),(4593,701,3,2,2),
              (4610,705,5,3,3),(4618,702,4,2,4,-1),(4626,697,4,3,5),
              (4631,692,4,2,3),(4628,686,3,2,2)):
        stone(*p)
    for p in ((4563,603,15,1),(4570,606,13,-1),(4594,595,16,1),
              (4629,604,16,-1),(4633,609,12,1),(4646,605,14,-1),
              (4564,691,13,-1),(4577,703,15,1),(4586,700,13,-1),
              (4615,707,16,1),(4623,703,13,-1),(4632,688,15,1)):
        tree(*p)


def fangwai_inner_bank146(b):
    # 图48、全图准底及故宫书00005462。横路两次过水，桥间陆地北连，水绕南面。
    # 只收回底图横穿此处的水色，避开 brook 手定两臂和既有券脚。坡宽、土石分层推拟。
    rows = (
        (629,3664,3673), (630,3664,3675), (630,3679,3680), (630,3684,3685),
        (631,3664,3685), (632,3664,3684), (633,3664,3683), (634,3664,3682),
        (635,3663,3681), (636,3663,3680), (637,3662,3680), (638,3662,3680),
        (639,3662,3664), (639,3667,3680), (640,3661,3662), (640,3669,3680),
        (641,3669,3680), (642,3670,3677),
    )
    for z,lo,hi in rows:
        west = 3664 if z<=634 else 3663 if z<=636 else 3662 if z<=638 else 3661
        east = max(3680,3685-(z-631))
        for x in range(lo,hi+1):
            edge = min(x-west,east-x)
            k = (x*7+z*3+x*z)%11
            # 水线下封实。贴水低石间错布置，内侧半级转上草肩。
            toe = edge==0 and k not in (1,5,7)
            h = 66 if toe else 67 if edge<=1 else 68
            b.land(x,z,x,z,h)
            b.set(x,64,z,'clay' if edge<=1 else 'dirt')
            b.fill(x,65,z,x,h-1,z,'dirt')
            if edge==0:
                b.set(x,65,z,'gravel' if k<5 else 'clay')
                b.set(x,66,z,'tuff' if k<6 else 'andesite')
                b.set(x,67,z,'andesite_slab' if toe else 'moss_block')
                b.set(x,68,z,A)
            elif edge==1:
                b.set(x,67,z,'andesite' if k<5 else 'tuff')
                b.set(x,68,z,A if k in (0,2,3,4,8,10) else 'stone_slab')
            elif edge==2 and k not in (3,7,8):
                b.set(x,68,z,'andesite_slab' if k<5 else 'stone_slab')
            else:
                b.set(x,68,z,'moss_block' if edge<=3 and k%3==0 else 'grass_block')
    # 接原横路北肩，旧岸草脚被横水压低一格。亭边散石和两桥的栏脚、路面都保留。
    for z,lo,hi in ((629,3674,3676),(629,3678,3681),(630,3676,3678),
                    (630,3681,3683),(639,3665,3666),
                    (640,3663,3668),(641,3668,3668),(642,3668,3669),(643,3669,3676)):
        for x in range(lo,hi+1):
            b.set(x,68,z,'grass_block')


def fangwai_curve_stones155(b):
    # 故宫第八幅，近岸两侧散石沿水弯外展。续接既有券脚下的护石，
    # 西面高石略出，东面低石渐伏。各石形高低推拟，仅改原旱岸水线以上。
    west = ((3679,658), (3678,659), (3677,660), (3676,661),
            (3675,661), (3674,662), (3673,662))
    east = tuple((3692,z) for z in range(659,668))
    for bank in (west,east):
        for i,(x,z) in enumerate(bank):
            b.set(x,66,z,'andesite' if i in (1,2,6) else 'tuff')
            b.set(x,67,z,('stone','tuff','andesite','cobblestone')[i%4])
    for i,(x,z) in enumerate(west):
        b.set(x,68,z,'stone' if i in (1,5) else 'andesite')
        if i in (0,1,3,4):
            b.set(x,69,z,'andesite_slab' if i==3 else 'stone_slab')
    for i,(x,z) in enumerate(east):
        if i in (1,2,5,7,8):
            b.set(x,68,z,'stone_slab' if i in (1,5,8) else 'andesite_slab')
        else:
            b.set(x,68,z,'tuff' if i in (0,4) else 'stone')


def fangwai(b):
    s=Site(b,*P(999,440))
    # 方外观前水道向南回绕，与养雀笼东门桥、方外观桥和东桥相交
    south=brook(s,[(-86,-35),(-86,42),(-84,52),(-77,60),(-61,60),
                   (-54,55),(-54,35),(-47,29),(26,29),(46,23),(57,10),(61,-37)],5)
    # 图48及全图准底，养雀笼东桥北侧仅一道水槽。接通旧河与手画西岸间的尖脊，
    # 保留两侧现状外岸、穿墙口和桥下柱位。由北向南的三列长度只取试装夹缝。
    for x,end in ((-80,12),(-79,0),(-78,-8)):
        b.water(*s.pos(x,-11),*s.pos(x,end))
    # 图47、48：北墙沿横轴延伸，曲水的两端穿墙。砌券的跨度和线脚为推拟。
    wall(s,-92,-28,72,-28)
    # 第八幅两翼林间露出的园墙。东边两处云头下垂、隔一壁素心，
    # 西侧树后露一处。沿用隔九格的墙柱，不把凹心凿成穿墙窗。
    for row,bays in (((25,34,43,52),(25,43)),((-47,-38,-29),(-47,))):
        for u in row:
            s.col(u,70,-27,75,J)
            s.set(u,70,-27,G)
            s.set(u,75,-27,K)
            s.set(u,76,-27,CAP)
            for k in PAIR:
                if u+k<=row[0] or u+k>=row[-1]:continue
                fw_step(s,u+k,70,-27,1 if k<0 else 3)
                fw_step(s,u+k,75,-27,1 if k<0 else 3,True)
        for u in bays:
            for k in (-1,1):
                x=u+(4 if k<0 else 5)
                fw_step(s,x,75,-27,1 if k<0 else 3,True,'smooth_sandstone')
                s.set(x,74,-27,'sandstone_wall')
            s.set(u+4,73,-27,'sandstone_wall')
            s.set(u+4,72,-27,'smooth_sandstone_slab[type=top]')
    for x in (-86,60):
        t=s.at(x,-28)
        t.box(-7,68,-1,7,68,1,G)
        for k in PAIR:
            t.box(k*7,61,-1,k*8,68,1,K)
            t.box(k*5,67,-1,k*6,67,1,G)
            t.col(k*7,69,1,75,J)
            t.set(k*7,75,1,C)
        t.set(0,68,1,C)
    s.path(-106,40,121,40,3)
    s.path(0,2,0,78,3)
    aviary_bridge(s.at(-86,40))
    fangwai_west_span(s.at(-54,40,1))
    fangwai_bank(s)
    fangwai_inner_bank146(b)
    fangwai_curve_stones155(b)
    fangwai_east_dais(s.at(56,40))
    fangwai_bridge(s.at(0,29),8,True)
    fangwai_bridge(s.at(0,50),7,False)
    for k in PAIR:
        # 图48阶脚回向正门，移去重叠的推拟花坛，保留南岸行树。
        for i in (18,32):
            clipped_egg(s,k*i,49)
        if k>0: cypress(s,35,18,12)
    # 原西树位置在亭身内，退到西北岸。
    cypress(s,-49,11,12)
    # 保留门前及桥北端的半圆落地拼石。新阶在其上局部延长。
    for u in range(-6,7):
        for v in range(12,17):
            if hypot(u,v-10)<=6.5:
                s.set(u,68,v,(Q,G,K)[round(hypot(u,v-10))%3])
    for k in PAIR:
        fangwai_stair(s,k)
        fw_turn(s,k)
    fw_facade(s)
    fw_balcony(s)
    fw_apron(s)
    fw_detail191(s)
    fw_roof(s)
    fw_inside(s)
    s.mark('方外观',0,40)
    # 河岸小亭及窄板桥
    fangwai_kiosk(s.at(-39,15))
    fangwai_landing(s.at(-39,29))
    bamboo_galleries(s)
    fountain(s,0,65,6,10)
    bamboo_court(s)
    fangwai_south_border170(s)
    wuzhu_poolside(s)
    for k in PAIR:
        for i in (34,46,57):
            # 竹亭前行树随水道南岸退让，保留两格岸肩。
            clipped_egg(s,i*k,max(62,south.get(i*k,0)+3))
    s.mark('竹亭',0,36)


def fan_stair(s,k):
    """第十幅、图48。由楼向两边展，两跑之间有平段，槽线分居步道两边。"""
    def course(x):
        # y 为整块顶层，odd 另加半级。每跑降六格，平槽在中平台上。
        j=max(0,min(x-7,12))
        t=max(0,min(x-25,12))
        z=20+round(3.5*(1-cos(j*pi/12)))+t
        return z,80-(j+t+1)//2,(j+t)%2

    for x in range(7,38):
        z,y,odd=course(x)
        a=k*x
        for d in range(-5,6):
            v=z+d
            s.col(a,68,v,y,S)
            s.set(a,y,v,Q if d else K)
            if abs(d)<=2:
                if odd:s.set(a,y+1,v,QT)
            elif abs(d)==3:
                if x==37:continue
                post=x in (8,13,18,22,26,31,36)
                s.set(a,y+1,v,C if post else 'diorite_wall')
                s.set(a,y+2,v,K if odd else QT)
            elif abs(d)==5:
                s.set(a,y,v,G)
                s.set(a,y+1,v,K if x%2 else C)
                if 18<=x<=26 or x%3==1:s.set(a,y+2,v,QT)
        # 凹面长槽的两端起卷，外唇中央垂花。两侧均不占用中间五列。
        for j in PAIR:
            v=z+5*j
            if x in (19,25):
                s.set(a,y+1,v,C)
                s.set(a,y+2,v,CAP)
            if x==22:
                s.set(a,y,v+j,C)
                s.set(a,y+1,v+j,K)
                s.set(a,y-1,v+j,'smooth_quartz_slab[type=top]')
                for q in PAIR:s.set(a+q,y,v+j,QT)
            elif (x<19 or x>25) and x%3==1:
                s.set(a,y,v+j,C)
                s.set(a,y+1,v+j,CAP)
    # 两道水先随石槽折，再在阶缝处降。拐弯只向槽外补水，保持扶手连续。
    for j in PAIR:
        last=None
        for x in range(7 if j>0 else 11,38):
            z,y,_=course(x)
            v=z+4*j
            if last:
                u,w,h=last
                if w!=v:
                    a,b=(u,v) if j>0 else (x,w)
                    s.col(k*a,y+1,b,h+1,JET)
                    s.set(k*a,h+2,b,A)
                    t=b+j
                    if s.get(k*a,y,t) in (None,A,W):
                        s.col(k*a,68,t,y,K)
                    s.set(k*a,y+1,t,C)
                elif h>y:s.set(k*x,h+1,v,JET)
            s.set(k*x,y+1,v,'white_stained_glass' if x in (13,19,26,32,37) else JET)
            last=(x,v,y)
    # 黑白第十幅，水槽沿口的花托与上喷细水。下跑近排遮住一部分远排，
    # 只取图上可读的轮廓节奏，口距、长度和对侧缺口推配，非管线测绘。
    for j, upper, lower in ((1,(7,9,11,13,15,17),(26,28,30,33,35)),
                            (-1,(12,14,15,16,17,19),(26,27,28,30,31,32,34,35,36))):
        out='west' if j>0 else 'east'
        back='east' if j>0 else 'west'
        for x in upper+lower:
            a=k*x
            z,y,_=course(x)
            v=z+4*j
            # 花口在旧槽水上皮，薄水线不占人走的五列，也不截断折口玻璃。
            s.set(a,y+2,v,'smooth_sandstone_stairs[facing='+out+',half=top]')
            s.col(a,y+3,v,y+4,'light_blue_stained_glass_pane')
            s.set(a,y+5,v,'white_stained_glass_pane')
            # 盂外小卷边。折返处不可压到相邻槽。
            e=v+2*j
            if s.get(a,y,e) in (None,A):
                s.set(a,y,e,'smooth_quartz_stairs[facing='+back+',half=top]')
            if s.get(a,y+1,e) in (None,A):
                s.set(a,y+1,e,'smooth_sandstone_slab')
        # 平段阔口石盂，两端卷起，腰间竖棱和中央垂花。移置实物只参部件。
        for x in range(19,26):
            a=k*x
            z,y,_=course(x)
            v=z+6*j
            r=abs(x-22)
            s.set(a,y,v,C if r==0 else J if r==2 else Q)
            s.set(a,y+1,v,C if r==0 else 'smooth_sandstone_stairs[facing='+back+',half=top]')
            s.set(a,y+2,v,'quartz_stairs[facing='+back+']' if r==3 else CAP)
            if r==0:
                s.set(a,y-1,v,'quartz_stairs[facing='+back+',half=top]')
                s.set(a,y,v+j,'stone_button[face=wall,facing='+out+']')
    # 外槽入小池，内槽折进主池。仅在石池内留一格静水。
    side=oval(41*k,35,3,3)
    pool(s,side,rim=C,high=True)
    s.box(37*k,69,34,37*k,69,35,JET)
    s.set(38*k,69,35,JET)
    for x in range(37,25,-1):
        s.set(x*k,68,44,K)
        s.set(x*k,69,44,JET)
        s.set(x*k,70,44,A)
        s.set(x*k,69,45,QT)
    s.set(26*k,69,45,JET)
    s.set(25*k,69,45,JET)
    # 图48在阶脚外画扇状辐射线；这里是铺地，不作第三跑高梯。
    for x in range(33,51):
        for z in range(39,62):
            dx,dz=x-32,(z-44)*1.13
            r=hypot(dx,dz)
            if r>18.5 or s.get(k*x,69,z) not in (None,A): continue
            if s.get(k*x,68,z) not in (K,G,T,Q):continue
            a=atan2(dz,dx)*6/pi
            s.set(k*x,68,z,K if r>=17 or abs(a-round(a))<.095 else Q)
    cypress(s,k*24,17,14)
    # 第十幅池西左右高石座的卷叶轮廓。
    t=s.at(27*k,68)
    t.disk(0,68,0,4,G)
    for y,w,m in ((69,2,K),(70,2,Q),(71,1,S),(72,1,C),(73,1,S),(74,2,Q)):
        t.box(-w,y,-w,w,y,w,m)
    for j in PAIR:
        t.col(2*j,71,0,73,'sandstone_wall')
        t.col(j,75,0,76,K)
        t.set(2*j,75,0,C)
        t.set(j,77,0,QT)
        t.set(j,75,1,QT)
        t.set(j,75,-1,QT)
    t.col(0,75,0,78,C)
    t.set(0,79,0,'sandstone_wall')
    t.set(0,80,0,QT)


def hai_shell(s):
    """中轴管口、承盘、大贝壳和叠石。石鱼背靠背，狮在外高座。"""
    s.box(-7,68,11,7,80,24,S)
    s.box(-7,80,11,7,80,24,Q)
    s.box(-5,68,26,5,68,30,G)
    for x in range(-7,8):
        a=abs(x)
        # 中间团花出水。外沿翻卷，扇贝左右收尖、向池心掏空。
        h=80-(a>=4)-(a>=6)
        s.col(x,68,25,h-1,K if a==7 else S)
        s.set(x,h,25,C if a in (0,4,7) else Q)
        if a in (4,7):
            s.set(x,h+1,25,QT)
            s.set(x,h-1,26,K)
            s.set(x,h-2,26,QT)
        if a<=5:
            top=72+round(3*sqrt(1-(a/5.1)**2))
            s.col(x,71,26,top,T if a%2 else K)
            s.set(x,top,27,C if a%2 else Q)
            s.set(x,top+1,27,QT)
            d=round(2*sqrt(1-(a/5)**2))
            s.col(x,70,27+d,71+int(a>=4),Q)
            s.box(x,70,26,x,71,27+d,C if a%2 else T)
            s.box(x,72,27,x,72,27+d,JET if a<4 else Q)
            if a>=4:s.col(x,72,27,top,C)
        # 山石在壳下向外放开。中部由贝唇细落，水线不遮住壳肋。
        for z in range(27,36):
            if a>z-26:continue
            h=71-(z-26)//3+int((a*3+z)%5 in (1,2))
            if a>=6:
                # 第十幅第一块花板与山石分离。石脚留在水线，勿压牛、鼠正面。
                h=68 if z==a+26 else min(h,69)
            s.col(x,68,z,h,G if (a+z)%3 else T)
            if 1<a<6:s.set(x,h+1,z,'polished_diorite_slab' if (a+z)%2 else QT)
    for x in range(-2,3):
        s.col(x,76,25,79,Q if abs(x)==2 else C)
        if abs(x)<2:
            s.set(x,79,26,K)
            s.set(x,77,26,K)
    s.box(0,78,20,0,78,26,BR)
    s.disk(0,75,27,2,C,1)
    s.col(0,76,27,78,JET)
    for x in (-1,0,1):
        s.set(x,76,28,JET)
        s.col(x,72,29,76,JET if x==0 else 'white_stained_glass')
        for z in range(30,37):
            y=72-(z-29)//2
            if z%2:s.set(x,y+1,z,JET)
            s.set(x,y,z,'white_stained_glass' if (z+x)%4==0 else JET)
    # 双鱼下方扇形垂瓣、环绕管口的团花、两角回卷；肋端点饰只取其势。
    s.set(0,80,26,'smooth_quartz_stairs[facing=east,half=top]')
    for j in PAIR:
        toward='north' if j>0 else 'south'
        away='south' if j>0 else 'north'
        s.set(j,78,26,C)
        s.set(j,78,27,'stone_button[face=wall,facing=west]')
        s.set(2*j,78,26,'smooth_quartz_stairs[facing='+toward+']')
        s.set(2*j,79,26,'smooth_sandstone_stairs[facing='+toward+',half=top]')
        for i in (1,2,3):
            s.set(i*j,80,26,J if i==2 else 'quartz_stairs[facing='+away+',half=top]')
        s.set(3*j,77,26,'smooth_quartz_stairs[facing='+away+',half=top]')
        s.set(4*j,77,26,C)
        s.set(4*j,78,26,'smooth_sandstone_stairs[facing='+toward+']')
        s.set(4*j,79,26,C)
        s.set(5*j,78,26,J)
        s.set(5*j,79,26,'quartz_stairs[facing='+toward+',half=top]')
        s.set(6*j,78,26,'quartz_stairs[facing='+toward+']')
        s.set(6*j,77,26,'smooth_sandstone_stairs[facing='+away+',half=top]')
    # 双鱼头朝外，尾鳍相接，吐水至两道内槽。
    s.box(-3,80,23,3,80,25,Q)
    s.col(0,81,24,82,C)
    s.box(-1,83,24,1,83,24,QT)
    s.set(0,83,25,QT)
    for k in PAIR:
        s.box(k,81,23,3*k,81,24,T)
        s.set(k,82,24,'quartz_stairs[facing='+('north' if k>0 else 'south')+']')
        s.set(k*2,82,24,QT)
        s.set(k*2,81,25,'smooth_sandstone_slab')
        s.set(k*3,82,24,C)
        s.set(k*3,82,25,'stone_button[face=wall,facing=west]')
        s.set(k*3,81,24,BR)
        s.box(4*k,81,24,7*k,81,24,JET)
        # 上门一面也做眼眶、鳃盖和侧鳍，内槽从双鱼口下穿过压边。
        s.set(k*3,82,23,'stone_button[face=wall,facing=east]')
        s.set(k*2,82,23,'smooth_sandstone_slab')
        s.set(k,82,23,'quartz_stairs[facing=west]')
        s.set(k,81,22,'smooth_quartz_slab[type=top]')
        for v in (23,25):
            s.box(k*4,80,v,k*6,80,v,K)
            for x in (4,5,6):
                s.set(k*x,81,v,C if x==5 else Q if x==6 and v==23 else QT)
        # 狮头两侧鬃毛转下，石座两侧带拐角，石水槽接在前爪下。
        a=s.at(k*8,16,3 if k>0 else 1)
        a.box(-1,81,-1,1,81,2,Q)
        a.box(-1,82,-1,1,82,0,T)
        a.box(-1,83,0,1,84,1,C)
        a.set(0,84,2,K)
        a.set(0,83,2,BR)
        a.set(0,83,-1,'smooth_sandstone_slab')
        for i in PAIR:
            a.set(i,82,1,Q)
            a.set(i,82,2,QT)
            a.set(i,85,0,QT)
            a.set(i,83,-1,K)
            a.set(i,84,-1,CAP)
            a.set(i*2,83,0,QT)
            a.set(i,84,2,'stone_button[face=wall,facing='+('south' if k==1 else 'north')+']')
        a.col(0,81,3,83,JET)
        a.box(-2*k,81,3,0,81,3,JET)
        a.col(-2*k,79,3,81,JET)


def hai_clock(s):
    """第十幅及图48。东窄西展，池西出尖瓣；两列六像各自望向池中。"""
    for x in range(-50,51):
        for z in range(11,77):
            if z>65 and (abs(x)>32 or z>73 and abs(x)>20):continue
            m=G
            if abs(x)==4 or abs(x)<4 and z%4==0:m=K
            if abs(x)>4:
                if z<=45:m=K if x%5==0 or z%5==0 else G
                elif (abs(x)+z)%7==0 or (abs(x)-z)%8==0:m=T
            s.set(x,68,z,m)
    # 图48按同图楼身缩核。层台和刻座需要留厚，底池宽取五十一格。
    pts=set()
    for z in range(29,73):
        if z<46:r=min(25,7+round((z-29)*1.23))
        elif z<=50:r=25
        elif z<70:r=round(25*sqrt(1-((z-50)/21)**2))
        else:r=(8,5,2)[z-70]
        for x in range(-r,r+1):pts.add((x,z))
    pool(s,pts,rim=K,high=True)
    # 西沿外翻花叶和相向鱼身。翼侧接小瓣，脊下用石沿相连。
    for x in range(-24,25):
        z=max(v for v in range(48,73) if (x,v) in pts)+1
        a=abs(x)
        s.set(x,69,z,C if a%4==0 else Q)
        # 花口之下另有一小托，左右卷叶外接一对相向的鱼形浮雕。
        if a<=2:
            s.set(x,70,z,C if a==0 else 'smooth_sandstone_slab')
            if a==0:s.set(x,71,z,QT)
        elif a in (3,4,5,6,7):
            inward='north' if x>0 else 'south'
            s.set(x,70,z,'quartz_stairs[facing='+inward+']' if a in (4,6) else QT)
        elif a in (8,9,10,11,12,13,14,15,16):
            d='north' if (x>0)==(a>=13) else 'south'
            s.set(x,70,z,C if a in (9,10,12,16) else 'quartz_stairs[facing='+d+']')
            if a==9:s.set(x,70,z+1,'stone_button[face=wall,facing=west]')
            if a in (11,12,13,16):s.set(x,71,z,QT)
    for k,order in ((-1,'牛兔蛇羊鸡猪'),(1,'鼠虎龙马猴狗')):
        fan_stair(s,k)
        # 六组台心与像座一一对应，侧转部位续接花板与压线。
        for i,kind in enumerate(order):
            a=7+3*i
            x=k*a
            z=31+3*i
            for dx in (-1,0,1):
                w=x+dx*k
                face=z+2+dx
                for v in range(23,face+1):
                    if s.get(w,72,v) not in (None,A):continue
                    s.col(w,68,v,70,K)
                    s.set(w,71,v,QT)
                # 六段束腰花板。台缘的阴角转入池内，阳角作短柱，束边在水线上。
                s.set(w,69,face,K if dx!=1 else J)
                s.set(w,70,face,J if dx==1 else C if dx==0 else Q)
                s.set(w,71,face,CAP if dx==1 else QT)
                if dx==0:
                    s.set(w,70,face+1,'stone_button[face=wall,facing=west]')
                else:
                    s.set(w,70,face+1,'quartz_stairs[facing=east,half=top]' if dx==1 else
                          'smooth_sandstone_stairs[facing=east]')
                s.set(w,71,face+1,QT if dx!=1 else CAP)
            h=zodiac(s.at(x,z),71,kind,k)
            if kind=='马':horse_water(s,x,z+2,h)
        # 石台尽端向阶脚内弯。花板下封石水线，背面接长盂。
        for z in range(33,49):
            s.col(24*k,68,z,70,Q if z%4 else C)
            s.set(24*k,71,z,QT)
        # 栏端收作贝壳卷头，槽水在其侧入池。
        for j in PAIR:
            s.set(24*k+j,69,48,C)
            s.set(24*k+j,70,48,'quartz_stairs[facing='+('north' if j>0 else 'south')+',half=top]')
            s.set(24*k+j,71,48,QT)
        s.set(24*k,69,49,'smooth_sandstone_stairs[facing=east]')
        s.set(24*k,71,49,QT)
        # 第十幅猪、狗座外各三组。花果露于贝口上，梯脚端一组侧向落水。
        # 台芯沿用旧栏的两个方墩和末端卷头，瓣从池内挑出。
        for a,v in ((19,65),(23,60)):
            u=k*a
            s.set(u,70,v,C)
            s.set(u,70,v+1,'stone_button[face=wall,facing=west]')
            # 故宫 610、623 同版，588 展品17。果叶背高半格，低边朝西，末对仍留卷头。
            s.set(u,71,v,'smooth_sandstone_stairs[facing=east]')
            s.set(u,70,v-1,'smooth_sandstone_stairs[facing=west,half=top]')
            for j in PAIR:
                s.set(u+j,70,v-1,'quartz_stairs[facing='+('south' if j<0 else 'north')+',half=top]')
            s.set(u,71,v-1,QT)
        s.set(24*k,71,48,CAP)
        s.set(24*k,70,49,'quartz_stairs[facing=east,half=top]')
        s.set(24*k,70,47,'smooth_sandstone_stairs[facing=west,half=top]')
        s.set(25*k,71,48,QT)
        s.set(23*k,71,48,QT)
    hai_shell(s)
    # 卷5说最西端，图48的独喷却离池边尚有距离。取池心偏西的花盆。
    # 独喷下束腰、外展瓣盘、花口。盘沿垂流与花心上喷分开。
    f=s.at(0,57)
    f.disk(0,68,0,2,C)
    f.disk(0,69,0,2,Q)
    f.disk(0,70,0,1,K)
    f.disk(0,71,0,2,C)
    f.disk(0,72,0,3,Q)
    f.disk(0,73,0,1,K)
    for k in PAIR:
        for j in PAIR:
            f.set(2*k,71,j,'quartz_stairs[facing='+('north' if k>0 else 'south')+',half=top]')
            f.set(k,71,2*j,'quartz_stairs[facing='+('east' if j>0 else 'west')+',half=top]')
            f.set(2*k,72,2*j,C)
            f.set(k,73,j,'smooth_sandstone_stairs[facing='+('east' if j>0 else 'west')+']')
            f.set(2*k,73,j,QT)
            f.set(k,73,2*j,QT)
        for a,c in ((k,0),(0,k)):
            f.set(a,74,c,'sandstone_wall')
            for t in (-1,0,1):
                v,w=a*3+c*t,c*3+a*t
                f.col(v,69,w,71,JET)
                f.set(v,72,w,Q if t else C)
            f.col(a,75,c,78,JET)
            f.set(a,79,c,'white_stained_glass')
    f.set(0,74,0,BR)
    f.col(0,75,0,80,JET)
    f.set(0,81,0,'white_stained_glass')
    s.mark('海晏堂·十二生肖水法',-29,60)


def hai_basin_rim(s):
    # 样094-4池心方中见圆。图十一、十三斜边的圆唇自正边折转，并非断续的墩。
    pts={(x,z) for x in range(-7,8) for z in range(-7,8) if abs(x)+abs(z)<=10}
    pool(s,pts,rim=K,high=True)
    for i in PAIR:
        for j in PAIR:
            for n in range(4,9):
                x,z=i*n,j*(12-n)
                s.set(x,68,z,G)
                s.set(x,69,z,'polished_diorite_slab' if n in (4,8) else QT)
    s.disk(0,68,0,3,T)
    s.box(-1,68,-1,1,68,1,G)
    s.box(-1,69,-1,1,69,1,Q)
    s.set(0,69,0,J)


def hai_tree_cup(s):
    # 当地正面一律朝向版画观者。双猴同坐一座，两侧出卷，正面叶纹以折线表示。
    front,back=('south','north') if not s.i else ('north','south')
    for k in PAIR:
        near='west' if (k>0)==(s.i==0) else 'east'
        s.set(k,69,0,C)
        s.set(2*k,69,0,'smooth_quartz_stairs[facing='+near+']')
        s.set(0,70,k,'smooth_quartz_stairs[half=top,facing='+back+']' if k>0 else Q)
        s.set(k,70,0,'smooth_quartz_stairs[half=top,facing='+near+']')
        s.set(2*k,71,0,'smooth_quartz_stairs[half=top,facing='+near+']')
        s.box(k,71,-1,k,71,1,Q)
        s.set(3*k,71,0,'smooth_sandstone_slab[type=top]')
    s.set(0,70,0,J)
    s.set(0,71,-1,Q)
    s.set(0,71,1,C)
    s.set(0,71,0,Q)
    s.set(0,72,0,'chiseled_sandstone')
    # 左侧屈腿掩耳，右侧垂足拢手。手边不另摆大金印或蜂巢，器形未辨。
    for k in PAIR:
        x=k*2
        s.col(x,72,0,74,BR)
        s.set(x,72,1,'waxed_exposed_cut_copper_stairs[facing='+back+']')
        s.set(x,73,-1,'waxed_exposed_cut_copper_slab')
        s.set(x,74,1,'waxed_cut_copper_slab')
        for j in PAIR:
            s.set(x+j,73,0,'waxed_exposed_cut_copper_stairs[facing='+front+']')
            s.set(x+j,74 if k<0 else 73,0 if k<0 else 1,'waxed_cut_copper_slab')
        s.set(x,71,1,BR)
        s.set(x,71,2,'waxed_exposed_cut_copper_slab')
        if k<0:
            s.set(x-1,72,1,'waxed_exposed_cut_copper_slab')
        else:
            s.set(x+1,71,1,'waxed_exposed_cut_copper_stairs[facing='+back+']')
    # 树干露出猴首，枝梢分两层；旧玻璃水线仍取原格。
    s.col(0,73,0,79,'waxed_weathered_copper')
    for k in PAIR:
        near=('west' if (k>0)==(s.i==0) else 'east')
        for y,j in ((75,0),(77,-k)):
            s.set(k,y,0,'waxed_weathered_cut_copper_stairs[facing='+near+']')
            s.set(2*k,y,0,'waxed_weathered_copper')
            s.set(2*k,y,1,'waxed_oxidized_cut_copper_slab')
            s.set(2*k,y,-1,'waxed_oxidized_cut_copper_slab[type=top]')
            s.set(2*k,y+1,j,'waxed_oxidized_cut_copper_stairs[facing='+near+']')
            s.set(k,y+1,j,'waxed_oxidized_cut_copper_slab')
        s.set(2*k,75,2*k,'waxed_oxidized_copper')
        s.set(3*k,75,0,'waxed_oxidized_cut_copper_slab')
        s.set(0,78,k,'waxed_oxidized_copper')
        s.set(k,79,0,'waxed_oxidized_cut_copper_slab')
        spray(s,k*5,3*k,69,2*k,3*k,75,2)


def hai_umbrella_seat(s):
    # 图中两侧和前方可辨三羊首，背面第四依文字配齐，不将每一角当独立石兽。
    front,back=('south','north') if not s.i else ('north','south')
    s.col(0,70,0,71,C)
    for j in range(4):
        a=s.at(0,0,j)
        inward=('north','east','south','west')[a.i]
        a.set(0,69,2,'smooth_quartz_stairs[facing='+inward+']')
        a.set(0,70,1,C)
        a.set(0,70,2,'smooth_quartz_stairs[half=top,facing='+inward+']')
        a.set(0,71,1,Q)
        a.set(0,71,2,T)
        a.set(0,71,3,'smooth_quartz_stairs[facing='+inward+']')
        for k in PAIR:
            a.set(k,71,2,'diorite_wall')
    # 猴侧抬一臂接杆，一臂至额，腿屈在前。伞沿分瓣，水线与中心喷口均留原位。
    s.col(0,72,0,74,BR)
    s.set(-1,72,0,'waxed_exposed_cut_copper_slab')
    s.set(-1,72,1,'waxed_exposed_cut_copper_slab')
    s.set(0,72,1,'waxed_cut_copper_stairs[facing='+back+']')
    s.set(0,72,2,'waxed_exposed_cut_copper_slab')
    s.set(0,74,1,'waxed_cut_copper_slab')
    s.set(-1,73,0,'waxed_cut_copper_stairs[facing='+front+']')
    s.set(-1,74,0,BR)
    s.set(-1,74,1,'waxed_exposed_cut_copper_slab[type=top]')
    s.set(1,73,0,'waxed_exposed_cut_copper_stairs[facing='+front+']')
    s.set(1,74,0,'waxed_cut_copper_slab')
    s.col(1,72,1,75,'dark_oak_fence')
    s.set(1,74,1,'waxed_cut_copper_stairs[facing='+back+']')
    s.disk(0,76,0,4,'waxed_weathered_cut_copper_slab[type=top]')
    s.disk(0,76,0,3,'waxed_weathered_copper')
    for j in range(4):
        a=s.at(0,0,j)
        a.set(0,76,4,'waxed_oxidized_copper')
        a.set(3,76,3,'waxed_oxidized_copper')
        a.set(0,77,2,'waxed_exposed_cut_copper_slab')
        a.set(1,77,1,'waxed_weathered_cut_copper_slab')
        a.set(0,77,1,BR)
    s.set(0,77,0,'waxed_cut_copper')
    s.col(0,78,0,80,JET)
    for j in range(8):
        dx,dz=cos(j*pi/4),sin(j*pi/4)
        x,z=round(dx*4),round(dz*4)
        spray(s,0,0,80,x,z,77,1)
        spray(s,round(dx*5),round(dz*5),76,round(dx*6),round(dz*6),69,0)


def hai_side_pool(s,tree):
    hai_basin_rim(s)
    if tree:
        hai_tree_cup(s)
    else:
        hai_umbrella_seat(s)


def hai_court_thresholds(s):
    # 十一、十三幅每面中门和两端门下三道出沿。门外逐级展宽，
    # 内侧两半步回落接原周廊，只用于通行衔接，不作为室内断面证据。
    for k in PAIR:
        for x,d in ((-36,19),(0,14),(36,19)):
            a=s.at(x,k*d,0 if k>0 else 2)
            a.box(-1,69,-2,1,69,-2,'birch_slab')
            a.box(-1,69,-1,1,69,-1,D)
            a.box(-1,69,0,1,69,0,Q)
            a.box(-1,70,0,1,70,0,QT)
            a.box(-1,69,1,1,69,1,Q)
            a.box(-2,69,2,2,69,2,QT)


def hai_court_paving(s):
    # 铜版十一、十三。八角散水接井外圆地，横路中部通铺，旁边斜砌。
    # 只铺落地面，留原池唇和水束。树列的根盘不作新铺面。
    for k in PAIR:
        u=s.at(0,0,0 if k>0 else 2)
        for i in PAIR:
            # 轴向支路，夹道两带斜缝，转向两端三间门外。
            for z in range(21,31):
                axis=i*(36-round((z-21)*2/9))
                for d in range(-2,3):
                    u.set(axis+d,68,z,G if abs(d)<2 else K if z%2 else T)
            for x in range(10,25):
                for d in range(-2,3):
                    u.set(x*i,68,40+d,G if abs(d)<2 else K if (x+d*i)%2 else T)
            t=u.at(i*34,40)
            for x in range(-11,12):
                for z in range(-11,12):
                    a,b=sorted((abs(x),abs(z)))
                    if (b<=8 and a+b<=11) or a+b>16:continue
                    # 十一、十三幅侧池。唇外沿八边一圈竖缝，宽带另作错缝，
                    # 在斜边交接。原先 a+b==12 的内线被斜唇盖住，外移一格。
                    if b==11 or a+b==16:m=G
                    elif b==9 and a<4:
                        m='quartz_pillar[axis='+('x' if abs(x)>abs(z) else 'z')+']'
                    elif a+b==13 or b==9 or a+b==12:m=Q
                    else:m=T if (a+b//2)%3==1 else K
                    t.set(x,68,z,m)
        for x,z in sorted(oval(0,40,12,10)-oval(0,40,7)):
            a,b=abs(x),abs(z-40)
            m=G if (a>=11 or b>=10 or a+b==15) else K if (a+b)%3 else T
            u.set(x,68,z,m)
        # 圆栏与明间对线，地样不定铺砖数。
        # 十一幅北庭，井前轴路两侧的斜铺直达中门阶下横带。
        # 接齐七格断边，贴阶一排横收。半米格只示分带，不改阶和过门高度。
        if k<0:
            for z in range(18,24):
                for x in PAIR:
                    u.set(2*x,68,z,K if z%2 else T)
            for x in range(-2,3):
                u.set(x,68,17,'quartz_pillar[axis=x]')
        for z in range(24,31):
            for x in range(-2,3):
                u.set(x,68,z,G if abs(x)<2 else K if z%2 else T)


def hai_garden(s):
    # 图57四座八角池之间有圆形围栏。井口内壁和静水深度推拟，无提升机关。
    for k in PAIR:
        a=s.at(0,40*k)
        opening=oval(0,0,4)
        ring=oval(0,0,5)-opening
        a.disk(0,68,0,8,K)
        # 井帮和井栏同用一条界线，斜段不留探出水面的悬角。
        for j in range(-4,5):
            r=max(x for x,z in opening if z==j)
            a.b.water(*a.pos(-r,j),*a.pos(r,j))
        for x,z in sorted(opening|ring):
            a.col(x,64,z,68,G)
            if (x,z) in opening:
                a.set(x,65,z,W)
                a.col(x,66,z,69,A)
        # 十一、十三幅所见圆栏内部有方格。浅格横盖可透看原静水，
        # 不定为井盖或辘轳。两幅前、后弧上各见四个瓶顶，两侧另有球饰。
        for x,z in sorted(opening):
            a.set(x,69,z,'iron_trapdoor[half=top,facing=north]')
        for x,z in sorted(ring):
            post=sorted((abs(x),abs(z)))==[2,4]
            a.set(x,69,z,K)
            a.set(x,70,z,'diorite_wall' if post else 'iron_bars')
            # 十一、十三幅。前弧瓶顶出扶手不足一栏高。横带较细，
            # 上沿低出一格，前后各四饰。薄片连成压条，保留原井面方格。
            if post:
                a.set(x,71,z,'sandstone_wall')
                a.set(x,72,z,CAP)
            else:
                a.set(x,71,z,'iron_trapdoor[half=bottom,facing=north]')
        for i in PAIR:
            for j in PAIR:
                for x,z in ((5,2),(2,5),(3,3)):
                    if (x,z)!=(3,3):
                        a.set(i*x,68,j*z,G)
                        a.set(i*x,69,j*z,K)
                    a.set(i*x,70,j*z,'iron_bars')
                    a.set(i*x,71,j*z,'iron_trapdoor[half=bottom,facing=north]')
            # 样094-4两耳各三条弧带，从井颈向外分三层，末层铺半阶。
            # 图十一、十三各有低一层的球顶。弧纹按石带概括，不断为汲水梯。
            side='west' if i>0 else 'east'
            for d in range(-2,3):
                a.box(i*6,68,d,i*8,68,d,Q)
                a.set(i*6,69,d,K if abs(d)==2 else G)
                a.set(i*7,69,d,'smooth_quartz_stairs[facing='+side+']')
                a.set(i*8,69,d,'smooth_sandstone_slab')
                if abs(d)==1:a.set(i*6,70,d,'smooth_quartz_stairs[facing='+side+']')
            a.set(i*6,70,0,'sandstone_wall')
            a.set(i*6,71,0,QT)
        # 图47中在池阵以外还有圆地，第十一、十三幅见下垂枝条和分层盆树。
        for side in PAIR:
            t=a.at(56*side,0)
            t.disk(0,68,0,9,G)
            t.disk(0,68,0,8,K)
            t.disk(0,68,0,5,'grass_block')
            for x,z in sorted(oval(0,0,5)-oval(0,0,4)):
                t.set(x,69,z,QT)
            t.col(0,69,0,81,'oak_log')
            for d in range(8):
                x,z=round(5*cos(d*pi/4)),round(5*sin(d*pi/4))
                h=79+d%3
                x0,z0,y0=0,0,76
                for i in range(1,6):
                    u,v,y=round(x*i/5),round(z*i/5),76+round((h-76)*i/5)
                    t.box(x0,y0,z0,u,y,v,'oak_log')
                    x0,z0,y0=u,v,y
                for j in range(-2-d%3,3):
                    t.disk(x,h+j,z,1 if j<=-2 or j==2 else 2,'oak_leaves[persistent=true]')
            for y in range(80,85): t.disk(0,y,0,85-y,'oak_leaves[persistent=true]')
            for i in PAIR:
                for j in PAIR:
                    u=t.at(i*6,j*5)
                    u.box(-1,69,-1,1,69,1,K)
                    u.box(-1,70,-1,1,70,1,C)
                    u.box(-1,71,-1,1,71,1,Q)
                    u.col(0,72,0,76,'spruce_log')
                    for m in (73,75,77): u.disk(0,m,0,int(m<77),L)
            t.path(0,-11,0,-9,1)


def hai_roof(s):
    # 第十幅。三段两坡连续，尽端四坡另起短横脊，青碧取卷5的记载。
    tile='dark_prismarine'
    for v in range(-13,14):
        h=93+round(4*(13-abs(v))/13)
        s.box(-27,h-1,v,27,h,v,H)
        if v==0:s.box(-27,h,v,27,h,v,tile)
    for k in PAIR:
        t=s.at(k*36,0)
        for x in range(-10,11):
            for v in range(-13,14):
                a,b=(10-abs(x))/7,(13-abs(v))/13
                y=93+round(min(a,b)*5)
                # 上坡交线压深瓦，檐面及角梁均连续承托。
                t.col(x,y-1,v,y,tile if abs(a-b)<.065 or min(a,b)==1 else H)
        t.box(-3,98,0,3,98,0,tile)
        for j in PAIR:
            # 四角翻尾鱼与押脊石
            for i in PAIR:
                r=t.at(10*i,13*j,0 if j>0 else 2)
                r.col(0,94,0,95,K)
                r.set(0,95,1,'smooth_quartz_slab[type=top]')
                r.set(0,96,0,QT)
                r.col(0,95,-1,96,C)
                r.set(0,95,-2,K)
                r.set(0,96,-2,QT)
                r.set(0,95,-3,C)
                r.set(0,96,-3,'sandstone_wall')
                r.set(0,97,-3,QT)
                r.set(-i*j,95,0,C)
                r.set(-i*j,96,0,QT)
                direction='south' if i>0 else 'north'
                r.set(i*j,95,0,f'stone_button[face=wall,facing={direction}]')
                r.set(-2*i*j,95,-2,C)
                r.set(-2*i*j,96,-2,K)
                r.set(-2*i*j,97,-2,'diorite_wall')
            t.set(2*j,99,0,QT)
            t.set(j,99,0,K)
            t.set(j,100,0,QT)
        t.col(0,99,0,100,C)
        t.set(0,101,0,QT)


def hai_front(s):
    """中三间及尽端各两间向西凸出，间有内退的两组券眉长窗。"""
    for x in range(-44,45):
        n=abs(x)
        v=9 if 13<=n<=27 else 11
        for y in (69,81):
            s.col(x,y,v,y+10,S)
            s.box(x,y-1,min(9,v),x,y-1,v+1,Q)
            s.box(x,y+11,9,x,y+11,v+2,Q)
            for h in (0,10):s.set(x,y+h,v+1,K)
            if n%2==0:
                s.set(x,y+10,v+2,'quartz_stairs[facing=east,half=top]')
            if n in (12,13,27,28):
                s.box(x,y,9,x,y+10,v,S)
    for k in PAIR:
        # 五段交界双壁柱，柱身由四道环带划分。
        for x,v in ((12,12),(13,11),(27,11),(28,12),(43,12),(44,12)):
            for y in (69,81):
                s.col(x*k,y,v,y+10,J)
                for h in (1,4,7,10):
                    s.set(x*k,y+h,v,C)
                    s.set(x*k,y+h,v+1,'smooth_sandstone_slab[type=top]')
                s.set(x*k,y,v,G)
                s.set(x*k,y+9,v+1,C)
        # 每樘长窗只在墙面留一道玻璃，十字棂与明框分处两层。
        for x,v in ((8,11),(16,9),(24,9)):
            t=s.at(k*x,v)
            for y in ((83,) if x==8 else (71,83)):
                t.box(-2,y,0,2,y+5,0,'light_blue_stained_glass')
                t.col(0,y,0,y+5,'stripped_spruce_log')
                t.box(-2,y+3,0,2,y+3,0,'spruce_planks')
                t.box(-2,y-1,1,2,y-1,1,Q)
                t.box(-2,y-1,2,2,y-1,2,QT)
                t.box(-2,y+6,1,2,y+6,1,K)
                for j in PAIR:
                    t.col(j*3,y-1,1,y+6,K)
                    t.set(j*3,y+5,1,C)
                    t.set(j,y+6,2,QT)
                if x==8:
                    t.set(0,y+6,2,C)
                    t.set(0,y+7,2,QT)
                else:
                    # 拱的是窗眉，木窗本身为长方形。
                    for dx in range(-3,4):
                        h=y+5+round(3*sqrt(1-(dx/3)**2))
                        t.set(dx,h,2,C if dx==0 else Q)
                        if h>=y+7:t.set(dx,h-1,1,K)
                    t.set(0,y+7,2,C)
            if x==8:
                t.box(-3,69,1,3,79,1,K)
                for j in PAIR:t.col(3*j,70,1,78,J)
        # 双扇铜门向内折，保留正中三格通道。独立柱与墙间留空。
        s.col(3*k,81,12,89,J)
        s.col(2*k,81,11,88,BR)
        for y in (82,85,88):
            s.set(2*k,y,11,'waxed_cut_copper')
            s.set(2*k,y,12,'stone_button[face=wall,facing=west]')
        s.box(2*k,81,9,2*k,87,10,'waxed_exposed_cut_copper')
        s.col(5*k,81,14,91,J)
        for y,m in ((81,G),(82,C),(89,C),(90,K),(91,Q)):
            s.set(5*k,y,14,m)
        for j in PAIR:
            s.set(5*k+j,90,14,C)
            s.set(5*k+j,91,14,QT)
        s.box(4*k,91,12,6*k,92,13,Q)
        s.box(4*k,92,14,6*k,92,15,K)
        s.set(5*k,92,15,C)
    s.box(-1,81,11,1,88,12,A)
    s.box(-3,89,12,3,89,12,K)
    s.box(-2,89,13,2,89,13,BR)
    s.set(0,89,14,C)
    for x in range(-2,3):
        s.set(x,90,13,C if x==0 else K)
        s.col(x,90,14,90+int(abs(x)==1),Q)
    # 立面中央女儿墙，双窗嵌弧框，贝形卷叶上收为花篮。
    for x in range(-12,13):
        n=abs(x)
        h=(100,100,99,98,97)[n] if n<5 else 97
        s.box(x,93,11,x,h,12,K)
        s.set(x,h,13,Q)
        if n<=4:
            s.col(x,93,13,h-1,S)
            y=93+round(4*sqrt(1-(n/4)**2))
            s.col(x,93,14,y,K if n%2 else C)
            s.set(x,y,14,Q)
            if n<=2:s.set(x,93,15,C)
    s.col(0,99,13,100,C)
    s.set(0,101,13,QT)
    for k in PAIR:
        for n in (5,12):
            s.col(k*n,93,13,97,J)
            for h in (93,95,97):s.set(k*n,h,13,C)
            s.set(k*n,98,13,C)
            s.set(k*n,99,13,'sandstone_wall')
            s.set(k*n,100,13,QT)
        for j in range(-2,3):
            x=k*(9+j)
            h=96+int(abs(j)<=1)
            if abs(j)<2:
                s.box(x,94,11,x,h-1,12,GL if j else D)
                s.set(x,93,13,Q)
            else:s.col(x,94,13,96,T)
            s.set(x,h,13,C if j==0 else Q)
            s.set(x,h+1,13,QT)
        s.set(9*k,98,13,C)
        s.set(9*k,99,13,CAP)
        s.set(4*k,94,14,QT)

        # 框角以错半砖起弧，两侧卷叶和中央花冠各有自己的进退。
        for j in PAIR:
            n=k*(9+j)
            s.set(n,94,13,'smooth_quartz_slab')
            s.set(n,96,13,'smooth_quartz_slab[type=top]')
            s.set(k*(5+j),94,13,'smooth_sandstone_slab')
            s.set(k*(5+j),96,13,'smooth_sandstone_slab[type=top]')
            s.set(k*5,95+j,14,CAP if j<0 else 'cut_sandstone_slab[type=top]')
        s.set(k*5,95,14,C)
        s.set(k*5,95,15,'stone_button[face=wall,facing=west]')
        s.set(k*8,97,14,'quartz_stairs[facing=east,half=top]')
        s.set(k*10,97,14,'quartz_stairs[facing=east,half=top]')
        s.set(k*9,98,14,CAP)
        s.set(k,92,14,'smooth_quartz_slab[type=top]')
        s.set(k*2,94,15,'quartz_stairs[facing=east]')
        s.set(k*2,95,15,'cut_sandstone_slab[type=top]')
        s.set(k,96,15,'smooth_sandstone_slab')
    s.set(0,94,15,C)
    s.set(0,95,15,'chiseled_sandstone')
    s.set(0,96,15,C)
    s.set(0,97,15,QT)
    s.set(0,95,16,'stone_button[face=wall,facing=west]')


def hai_wing(s,k):
    """西向两端的四门和两级月台。图48、58及铜版十至十三。"""
    # 端墙上下两层均为嵌板。撤除原推拟的南北侧门。
    a=s.at(44*k,0,3 if k>0 else 1)
    a.box(-4,69,0,4,79,2,S)
    for y in range(70,79):
        w=2 if y in (70,78) else 3
        a.box(-w,y,2,w,y,2,K)
        for j in PAIR:a.set(j*w,y,2,Q)
    for y in (70,78):a.box(-2,y,2,2,y,2,Q)
    a.box(-4,69,3,4,69,3,'smooth_quartz_slab')
    for j in PAIR:
        for u in (6,9):
            a.col(u*j,81,2,91,J)
            for y in (82,84,87,90):a.set(u*j,y,2,C)
        a.set(j*3,86,3,Q)
        a.set(j*2,88,3,C)
        a.set(j*2,84,3,C)
    # 上门外挑阳台。图48两翼下阶后各三处承托，中央也有一座，与图58对应。
    t=s.at(36*k,0)
    t.box(-8,80,11,8,80,16,Q)
    t.box(-8,79,16,8,79,16,K)
    # 中承正对门间，立于最上一级，不向前跨入弧阶。柱头与柱脚取两角柱式。
    t.col(0,71,16,78,J)
    for h in (71,78):
        t.set(0,h,16,C)
        for j in PAIR:
            t.set(j,h,16,'smooth_quartz_slab' if h==71 else 'smooth_quartz_slab[type=top]')
    t.set(0,78,17,'chiseled_sandstone')
    t.box(-7,68,12,7,70,15,K)
    for x in range(-7,8):
        d=round(2*sqrt(1-(x/7)**2))
        t.box(x,68,14,x,70,14+d,Q)
        for i in range(4):
            y=70-i//2
            t.col(x,68,14+d+i,y,Q)
            if i%2:t.set(x,y,14+d+i,QT)
    for x in range(-8,9):
        t.set(x,81,16,'diorite_wall' if abs(x)<7 else C)
        t.set(x,82,16,'smooth_quartz_slab' if abs(x)<7 else Q)
        if x%4==0:t.set(x,79,16,C)
    for j in PAIR:
        for v in range(12,16):
            t.set(8*j,81,v,'diorite_wall')
            t.set(8*j,82,v,QT)
        t.col(7*j,68,16,79,J)
        for h in (70,71,78,79):
            t.set(7*j,h,16,C)
            t.set(7*j,h,17,CAP)
        urn(t,7*j,83,16,K)
        a=t.at(4*j,0)
        a.box(-1,69,10,1,78,13,A)
        a.box(-1,69,10,1,69,10,'quartz_stairs[facing=west]')
        a.box(-1,69,11,1,69,13,Q)
        a.box(-1,70,12,1,70,12,'quartz_stairs[facing=west]')
        a.box(-1,70,13,1,70,13,Q)
        a.box(-1,77,11,1,77,11,D)
        a.box(-1,78,11,1,78,11,GL)
        a.box(-2,79,13,2,79,13,C)
        a.box(-1,81,11,1,87,13,A)
        for i in PAIR:
            a.col(i*2,70,12,77,D)
            a.col(i*2,71,13,77,K)
            a.set(i*2,73,13,BR)
            for y in (71,76):a.set(i*2,y,14,QT)
            # 西面四樘上门。铜版闭扇下有裙板，游览取向内贴壁开启。
            # 折入门膛的半扇宽两格，板上三列小格取两列，不封中央三格。
            for v in (10,11):
                a.set(2*i,81,v,D)
                a.set(2*i,82,v,'stripped_spruce_log')
                a.set(2*i,83,v,BR)
                a.set(2*i,84,v,GL)
                a.set(2*i,86,v,GL)
                a.set(2*i,87,v,D)
                a.set(2*i,85,v,'dark_oak_fence')
            a.col(2*i,81,9,87,D)
            a.col(i*2,82,12,87,'light_blue_stained_glass')
            a.set(i*2,85,12,BR)
            a.set(i*2,83,12,D)
            a.set(i*2,83,13,'stone_button[face=wall,facing=west]')
            for h in (82,87):a.set(3*i,h,12,C)
        a.box(-1,87,11,1,87,11,D)
        a.box(-1,88,11,1,88,11,GL)
        a.box(-2,88,12,2,88,12,K)
        # 双门各有三角门眉，门间为下垂花坠。
        for dx in range(-3,4):
            h=91-(abs(dx)+1)//2
            a.col(dx,89,12,h,S)
            a.set(dx,h,13,Q)
            if abs(dx)<3:a.set(dx,89,13,K)
        a.set(0,89,13,C)
        a.set(0,90,13,C)
    t.col(0,85,12,89,Q)
    for h in (85,87,89):
        t.set(0,h,13,C)
        if h>85:
            for j in PAIR:t.set(j,h,13,K)


def hai_relief(s):
    for k in PAIR:
        # 十一、十三幅两端楼身的折角长框与花纹。下层另在 hai_wing 处理。
        t=s.at(44*k,0,3 if k>0 else 1)
        t.box(-9,81,0,9,92,1,S)
        for j in PAIR:
            for i in (5,8):
                pillar(t,j*i,81,2,11)
                for y in (83,85,87,89): t.set(j*i,y,2,C)
            for y in range(69,80):
                t.box(j*4,y,1,j*9,y,1,K if y%2 else S)
                t.set(j*4,y,2,Q)
        t.box(-9,80,1,9,80,2,Q)
        t.box(-9,92,1,9,92,2,Q)
        t.box(-4,81,2,4,91,2,K)
        for y in range(82,91):
            w=2 if y in (82,90) else 3
            t.box(-w,y,2,w,y,2,T)
        for y,w in ((83,0),(84,1),(85,2),(86,1),(87,2),(88,1),(89,0)):
            for j in PAIR:
                t.set(j*w,y,3,C if w!=1 else Q)
            t.set(0,y,3,G if y==86 else C)
        for j in PAIR:
            t.set(j,86,3,C)
        # 十一、十三幅东墙。两门轴外依次是一大窗、两樘券眉与两樘卷叶。
        # 窗身为直口，券在窗外。端间玻璃宽约三格，近中间五格。
        # 保留中央输水廊、门券和层间板，门旁端柱由 rear_gallery 收口。
        for sill in (70,82):
            high=sill==82
            for u in range(6,44):
                for h in range(sill,sill+10):
                    for v in (-11,-12):
                        if s.get(u*k,h,v) not in (None,A):s.set(u*k,h,v,A)
            s.box(6*k,sill,-10,43*k,sill+9,-10,S)
            if high:
                # 紧邻输水廊的内侧竖框沿用廊口原断面。
                s.set(5*k,82,-11,Q)
                s.col(5*k,83,-11,89,K)
                s.set(5*k,90,-11,C)
            # 图48东墙两半皆见近券眉一对最紧、两组间最宽。与侧面版画对读，
            # 只在柱间内调窗心，东墙由内向外邻距九、六、十、七格。
            for i in (8,17,23,33,40):
                c=i*k
                w=2 if i==8 else 1
                curved=high and i in (17,23)
                for j in PAIR:
                    if abs(c+j*(w+1))>5:s.col(c+j*(w+1),sill,-11,sill+7,K)
                # 玻璃与细棂分层。版上约九格高，在此每两格分一次。
                s.box(c-w,sill+1,-10,c+w,sill+6,-10,GL)
                s.col(c,sill+1,-11,sill+6,'dark_oak_fence')
                for h in (2,4,6):
                    s.box(c-w,sill+h,-11,c+w,sill+h,-11,'dark_oak_fence')
                s.box(c-w,sill,-11,c+w,sill,-11,Q)
                s.box(c-w,sill+7,-11,c+w,sill+7,-11,K)
                s.box(c-w,sill,-12,c+w,sill,-12,QT)
                s.set(c,sill-1,-11,C)
                s.set(c,sill-1,-12,'quartz_stairs[facing=west,half=top]')
                for j in PAIR:
                    s.set(c+j,sill-1,-11,'smooth_quartz_slab[type=top]')
                # 窗额上两侧卷叶内收。上层中两间的弧眉升至檐下，与下层错开。
                s.set(c,sill+7,-12,C)
                for j in PAIR:
                    inward='south' if j<0 else 'north'
                    if curved:
                        s.set(c+j*2,sill+7,-12,Q)
                        s.set(c+j*2,sill+8,-12,'quartz_stairs[facing='+inward+']')
                        s.set(c+j,sill+8,-11,C)
                        s.set(c+j,sill+9,-12,QT)
                    else:
                        s.set(c+j,sill+8,-11,K)
                        s.set(c+j,sill+8,-12,'smooth_sandstone_stairs[facing='+inward+']')
                s.set(c,sill+8,-11,C)
                s.set(c,sill+8,-12,Q if curved else C)
                s.set(c,sill+9,-11,K)
                s.set(c,sill+9,-12,C if curved else CAP)
        # 两对小窗之间没有贯通的壁柱。组界为双壁柱，下层横缝直达转角。
        for i in (12,28,44):
            for z in (i-1,i+1 if i<44 else 44):
                c=z*k
                s.col(c,81,-11,91,J)
                for h in (82,85,88,91):
                    s.set(c,h,-11,C)
                    s.set(c,h,-12,'smooth_sandstone_slab[type=top]')
                for h in range(70,80):
                    s.set(c,h,-11,K if h%2 else S)
            s.col(i*k,70,-11,79,K)
            if i!=44:
                s.set(i*k,81,-11,K)
                s.set(i*k,91,-11,K)
        # 第十、十一、十三幅均在并列券眉间见一支上展开、下垂菱花的托饰。
        for v,d in ((9,1),(-10,-1)):
            c=20*k
            s.col(c,85,v+d,90,K)
            s.set(c,84,v+d,'sandstone_wall')
            for h,m in ((85,C),(86,'sandstone_wall'),(87,C),(88,Q),(89,'sandstone_wall'),(90,C),(91,CAP)):
                s.set(c,h,v+2*d,m)
            for j in PAIR:
                s.set(c+j,88,v+2*d,'smooth_quartz_slab[type=top]')
                s.set(c+j,90,v+2*d,'smooth_sandstone_slab[type=top]')


def hai_upper_returns187(east):
    """东楼双梯。第四跑东沿为透栏，跑后较高处为上层横向实栏。"""
    # 故宫620两外端可辨整扇花板、窄竖隔和高低顶饰。611、612见两侧的折角。
    # 两格宽的板心从外端向中收，斜栏遮住的末扇压作一格，料色与分缝推配。
    for k in PAIR:
        for a in range(4,19):
            u=k*a
            east.set(u,84,1,Q)
            if a in (4,6,9,12,15,18):
                east.set(u,85,1,C)
                east.set(u,86,1,J)
                east.set(u,87,1,Q if a in (12,18) else QT)
            else:
                # 倒阶背实向西，外侧浅退半格留出檐影，不向梯面外挑。
                east.set(u,85,1,'chiseled_sandstone')
                east.set(u,86,1,'smooth_sandstone_stairs[facing=west,half=top]')
                east.set(u,87,1,QT)
        # 两端共用楼侧原角柱的顶饰，避免在贴角一格再立一座。
        east.set(k*12,88,1,'sandstone_wall')


def pump_carving(east):
    """样094-4 东端。局部 x 为北、z 为东，原点在下层东墙，台高十六格。"""
    # 取图57东部线距。两组长跑之间夹两短跑，低外台、内台、高外台依次折回。
    # 把图上的密踏分组取半格，正面与侧面石框分别贴在各跑的外沿。
    def level(u,v):
        # 返回从脚面 69 起算的半格高。
        if v<=5:return 22+max(0,min(10,14-u))
        if v<=10:return 16+max(0,min(6,u-7))
        if v<=15:return 10+max(0,min(6,14-u))
        return max(0,min(10,u-2))

    def rim(u,v,h,post=False,flower=False):
        # 迎面第十二幅各跑均为透栏，斜扶手起伏不改踏步标高。
        # 首末跑每两步抬一格的扶手边，端部望柱上有带盖小器。
        y=69+(h+1)//2
        east.set(u,y-1,v,Q)
        if post:
            east.set(u,y,v,'chiseled_sandstone')
            east.set(u,y+1,v,Q if flower else QT)
            if flower:
                east.set(u,y+2,v,'sandstone_wall')
                east.set(u,y+3,v,QT)
        else:
            east.set(u,y,v,'diorite_wall' if (abs(u)+v)%2 else 'birch_fence')
            rising={5:(4,13),10:(8,13),15:(8,13),20:(3,12)}.get(v)
            if rising and rising[0]<=abs(u)<=rising[1] and not h%2:
                # 短跑与首末跑相邻反坡，扶手上半沿靠高侧。
                uphill=(u>0)==(v in (10,20))
                east.set(u,y+1,v,'smooth_quartz_stairs[facing='+('north' if uphill else 'south')+']')
            else:east.set(u,y+1,v,QT)

    # 十二幅与单幅166。券下九列铺石出阶变五列，横带外两侧斜铺。
    # 甬道外段净五格，以两对带纵缝的长石夹一列心石。两踏出沿用平铺叠线，
    # 保留门、梯脚之间同高的旧通行面，不臆推门内落差。
    east.path(0,25,0,0,2)
    for v in range(5,21):
        for u in range(-2,3):
            east.set(u,68,v,Q if not u else 'quartz_pillar[axis=x]' if abs(u)==2 else T)
    for u in range(-3,4):
        east.set(u,68,21,Q if abs(u)<=2 else G)
        east.set(u,68,22,K if abs(u)<=2 else Q)
        east.set(u,68,23,Q if u%2 else T)
    # 单幅十二阶下横带外，中心直铺与左右斜砖分别收口。折缝作阶状转译。
    for v in range(24,29):
        for u in range(-2,3):
            east.set(u,68,v,G if u%2 else 'quartz_pillar[axis=x]')
        for k in PAIR:
            for j in range(3,6):
                turn=(v+j)%4
                m=(T,'quartz_pillar[axis=x]',K,'quartz_pillar[axis=z]')[turn]
                east.set(k*j,68,v,m)
    # 通用下墙的凸头退到顶跑内侧，不伸进上行的净空。
    for u in range(-18,19):
        if east.get(u,83,2)==C:east.set(u,83,2,A)
    for k in PAIR:
        for a in range(3,19):
            for v in range(1,21):
                h=level(a,v)
                y=68+h//2
                east.col(k*a,68,v,y,S)
                east.set(k*a,y,v,Q if v%5 else K)
                if h%2:east.set(k*a,y+1,v,QT)
        # 东面长短斜框与转头花板，靠中券的高台外墙下有束边。
        for v in (5,10,15,20):
            start,stop=(3,13) if v==5 else (8,18) if v==10 else (3,13) if v==15 else (3,18)
            for a in range(start,stop+1):
                btm=69 if v==20 else 69+(level(a,v+1)+1)//2
                top=68+(level(a,v)+1)//2
                for h in range(btm,top):
                    i=min(h-btm,top-h-1)
                    edge=a in (start,stop) or (a==14 if v!=15 else a==7)
                    m=G if h==69 else K if i==0 or edge else S
                    if i>0 and not edge and (h-btm==1 or top-h==2):m=Q
                    east.set(a*k,h,v,m)
                # 前两层虽有重合投影，花心各随本层平台定高。
                mid={5:6,10:16,15:5,20:16}[v]
                if abs(mid-a)<=1:
                    heart={5:81,10:77,15:74,20:71}[v]
                    for dh in range(-1,2):
                        if btm<=heart+dh<top:
                            n=abs(dh)+abs(mid-a)
                            east.set(a*k,heart+dh,v,(C,Q,K)[n])
                if 8<=a<=13 and top-btm>=3:
                    east.set(a*k,(top+btm)//2,v,C if a%2==0 else T)
        # 侧墙两方嵌花，一高一矮。北面十一幅、南面十三幅都见此处及两级台栏。
        for v0,h in ((1,80),(11,74)):
            for v in range(v0,v0+10):
                for y in range(69,h):
                    a=min(y-69,h-1-y,v-v0,v0+9-v)
                    mat=K if a==0 else Q if a==1 else S
                    if y==69:mat=G
                    if a>=1:
                        d=abs(2*v-2*v0-9)+abs(2*y-68-h)
                        if d<=2:mat=C
                        elif d in (3,4):mat=T
                        elif d in (5,6):mat=K
                    east.set(18*k,y,v,mat)
                if v not in (10,20):rim(18*k,v,2*(h-69),v in (1,11),v in (1,11))
        # 两级平台迎外的一大一小花板。大板以悬叶抱心，小板以角叶围心。
        # 披散细叶简为转角半阶，正反方向跟随南北面翻转。
        out=19*k
        for v in (5,6):
            east.set(out,74,v,'chiseled_sandstone')
            for j in PAIR:
                y=74+j
                east.set(out,y,v,'smooth_quartz_stairs[facing='+('west' if v==6 else 'east')+(',half=top]' if j==1 else ']'))
                east.set(out,74+2*j,v,'smooth_quartz_slab'+('[type=top]' if j<0 else ''))
                h=74+3*j
                east.set(out,h,v,'smooth_sandstone_stairs[facing='+('east' if v==6 else 'west')+(',half=top]' if j<0 else ']'))
                w=8 if v==6 else 3
                east.set(out,74+2*j,w,'smooth_quartz_stairs[facing='+('west' if v==6 else 'east')+(',half=top]' if j<0 else ']'))
                east.set(out,y,w,'smooth_sandstone_slab'+('[type=top]' if j>0 else ''))
                east.set(out,y,(w+v)//2,'smooth_quartz_stairs[facing='+('east' if v==6 else 'west')+(',half=top]' if j>0 else ']'))
            east.set(out,71,v+10,'smooth_quartz_stairs[facing='+('west' if v==6 else 'east')+']')
            for d in (-1,1):
                x=13 if v==5 else 18
                east.set(out if k<0 else 18,71+d,x,'smooth_sandstone_stairs[facing='+('east' if v==5 else 'west')+(',half=top]' if d<0 else ']'))
        if k<0:
            # 中转台正面的花框与折角，浮雕限于首跑内缘的一列，留出三列通行。
            for h in range(71,76):
                east.set(k*5,h,16,C if h==73 else K)
            for a in (4,6):
                side='north' if a==6 else 'south'
                east.set(k*a,73,16,'smooth_quartz_stairs[facing='+side+']')
                for j in PAIR:
                    east.set(k*a,73+j,16,'smooth_quartz_stairs[facing='+side+(',half=top]' if j==1 else ']'))
            east.set(k*5,71,16,'smooth_quartz_slab[type=top]')
            east.set(k*5,75,16,QT)
        # 第十二幅。回身台正柱有上、下两结，内侧墙是一整面削角素心。
        # 退入墙内一格做阴线，回身面在 Y77，不把中券甬道向内挤窄。
        east.col(k*3,69,16,76,J)
        east.set(k*3,69,16,G)
        east.set(k*3,76,16,Q)
        for h in (70,75):
            east.set(k*3,h,16,C)
        for h in (71,74):
            east.set(k*3,h,16,'chiseled_sandstone')
        for v in range(7,15):
            for h in range(69,77):
                m=G if h==69 else Q if v in (7,14) or h==76 else K
                if 8<=v<=13 and 70<=h<=75:
                    edge=v in (8,13)
                    if edge and h in (70,75):
                        m='smooth_quartz_stairs[facing='+('east' if v==8 else 'west')+(',half=top]' if h==75 else ']')
                    elif h in (70,75):
                        m='smooth_sandstone_slab'+('[type=top]' if h==75 else '')
                    elif edge:
                        m='quartz_pillar'
                    else:m=A
                    east.set(4*k,h,v,S)
                east.set(k*3,h,v,m)
            rim(k*3,v,16,v==14,False)
        # 内栏西头与券柱相交。
        rim(3*k,6,16,True,False)
        for v,a0,a1,piers in ((5,4,13,(4,8)),(10,8,18,(14,18)),(15,3,13,(3,7)),(20,3,18,(3,7,11,14,18))):
            for a in range(a0,a1+1):
                rim(k*a,v,level(a,v),a in piers,a in piers)
        # 顶部侧向护边在上房外挑台的左右收头。
        for a in range(4,19):
            east.col(a*k,69,1,83,K if a in (4,14,18) else S)
    hai_upper_returns187(east)
    # 下门在第四跑顶平台正下。保留台心通道，双门按开启状态分居两侧。
    east.box(-3,68,0,3,84,5,S)
    east.box(-2,68,-2,2,68,5,K)
    east.box(-2,69,-2,2,75,5,A)
    east.box(-2,76,5,2,78,5,K)
    east.box(-1,76,5,1,78,5,GL)
    east.box(-2,75,5,2,75,5,'stripped_dark_oak_log[axis=z]')
    east.box(-2,79,5,2,83,5,K)
    east.box(-3,84,0,3,84,5,Q)
    east.set(0,77,6,'chiseled_quartz_block')
    east.set(0,79,6,Q)
    east.set(0,80,6,K)
    east.set(0,81,6,C)
    east.set(0,82,6,'sandstone_wall')
    east.set(0,83,6,'smooth_quartz_slab')
    for k in PAIR:
        east.col(k*3,69,6,77,J)
        east.set(k*3,69,6,G)
        for y in (70,75,77):east.set(3*k,y,6,C)
        east.col(k*2,69,5,74,'stripped_dark_oak_log')
        # 图上合扇各有上下双圆饰，最下方是整块格心。为通行沿门洞折入。
        # 不另设活门，面上的色差只表示格纹，不能从铜版认定金属或木种。
        for v in (3,4):
            east.set(k*2,69,v,'dark_oak_trapdoor[open=true,facing='+('north' if k>0 else 'south')+']')
            east.set(k*2,70,v,'stripped_dark_oak_log[axis=x]')
            for h in (71,73):
                east.set(k*2,h,v,'dark_oak_stairs[facing='+('east' if v==4 else 'west')+(',half=top]' if h==73 else ']'))
            for h in (72,74):east.set(k*2,h,v,D)
        for y in (70,72,74):east.set(k*2,y,5,BR)
        east.set(k*2,71,6,'birch_button[face=wall,facing=east]')
        side='south' if k>0 else 'north'
        east.set(k*2,76,6,'smooth_quartz_stairs[facing='+side+']')
        east.set(k*2,77,6,Q)
        east.set(k*2,78,6,'smooth_quartz_stairs[facing='+side+']')
        east.set(k,79,6,Q)
        for x,y in ((2,79),(1,80),(2,81)):
            east.set(x*k,y,6,C if y%2 else Q)
    # 十二幅及无装订缝单幅，券内圆光独立于上面的双卷叶托。
    # 左右各一条向外斜落的檐线；中部收腰，不把圈饰认作机器或题字。
    east.set(0,77,7,'stone_button[face=wall,facing=east]')
    east.set(0,76,6,'smooth_sandstone_slab[type=top]')
    east.set(0,78,6,'cut_sandstone_slab')
    east.set(0,79,7,'smooth_quartz_slab[type=top]')
    east.set(0,80,7,'diorite_wall')
    east.set(0,81,7,'chiseled_sandstone')
    east.set(0,82,7,'smooth_sandstone_slab')
    for k in PAIR:
        outside='north' if k>0 else 'south'
        inside='south' if k>0 else 'north'
        east.set(k,76,6,'birch_stairs[facing='+outside+']')
        east.set(k,77,6,'birch_fence')
        east.set(k,78,6,'birch_stairs[half=top,facing='+outside+']')
        east.set(k,80,7,'smooth_quartz_stairs[facing='+outside+']')
        east.set(k,81,7,'smooth_sandstone_stairs[facing='+inside+',half=top]')
        east.set(2*k,79,7,'smooth_quartz_stairs[facing='+inside+',half=top]')
        east.set(2*k,80,6,'smooth_sandstone_stairs[facing='+inside+']')
        east.set(k,82,6,'smooth_quartz_stairs[facing='+inside+']')
        east.set(2*k,78,7,'smooth_quartz_slab[type=top]')
    # 十二幅双折梯顶两望柱间七个瓶形栏子，向两侧各放宽一个平栏位置。
    for a in range(-3,4):rim(a,5,32)
    # 东面石阶上贴三角框，卷尖向内。首跑外侧台身另有方框。
    # 浮出一格限在斜栏与踏步外缘，不进入中央甬道及各跑步面。
    for k in PAIR:
        outer='north' if k>0 else 'south'
        inner='south' if k>0 else 'north'
        for a in range(8,14):
            y=68+(level(a,20)+1)//2
            east.set(k*a,y,21,'smooth_sandstone_stairs[facing='+outer+',half=top]' if a%2 else 'cut_sandstone_slab[type=top]')
        face=20 if k>0 else 21
        east.set(k*10,70,face,QT if k<0 else T)
        east.set(k*11,70,face,'smooth_quartz_stairs[facing='+outer+']')
        east.set(k*12,70,face,C)
        east.set(k*13,70,face,'smooth_quartz_stairs[facing='+inner+']')
        east.set(k*12,71,21,'smooth_sandstone_slab')
        # 矮台的角叶与中花。高台板只在中跑外露的三角内收一道边。
        for a in (15,17):
            d=outer if a==15 else inner
            east.set(a*k,70,face,'smooth_quartz_stairs[facing='+d+',half=top]')
            east.set(a*k,72,face,'smooth_quartz_stairs[facing='+d+']')
        east.set(16*k,71,21,'chiseled_sandstone')
        if k<0:
            for a in range(9,13):
                h=68+(level(a,15)+1)//2
                east.set(a*k,h,16,'smooth_sandstone_stairs[facing='+inner+',half=top]' if a%2 else 'cut_sandstone_slab[type=top]')
            for a in (9,10):
                east.set(k*a,74,16,'chiseled_sandstone' if a==9 else QT)
        # 中台两侧立框上、下有叶形结，中部留素。
        for h in (70,75):east.set(3*k,h,16,C)
    # 第十二幅下缘，阶前两侧有石边，每边三株下宽上收的三层剪树。
    for k in PAIR:
        for u in range(3,19):
            east.set(k*u,68,21,G)
            east.set(k*u,68,22,K if u%2 else Q)
        for a in (9,16,22):
            x=a*k
            east.set(x,69,25,'spruce_fence')
            for j in PAIR:
                east.set(x+j,70,25,L)
                east.set(x,70,25+j,L)
                east.set(x+j,72,25,L)
                east.set(x,72,25+j,L)
                for d in PAIR:
                    east.set(x+j,70,25+d,L)
            east.set(x,70,25,L)
            east.set(x,71,25,'spruce_fence')
            east.set(x,72,25,L)
            east.set(x,73,25,L)
            east.set(x,74,25,L)
    north_turn_panel181(east)


def north_turn_panel181(east):
    # 故宫北面十一、东面十二。u 为向北的距离，v 为向东的距离。
    # 两段侧墙下沿同高，折到东立面既有石边。外一行按图中短缝概括。
    for v in range(2,22):
        east.set(19,68,v,G)
        east.set(20,68,v,K if v%2 else Q)
    # 上板两侧叶脊与角卷，中心大花两端外翻。只在有实背的部位加浅层。
    for v in (3,8):
        east.set(19,74,v,'chiseled_quartz_block')
        for h in (71,77):
            east.set(19,h,v,'smooth_sandstone_stairs[facing='+('east' if v==3 else 'west')+(',half=top]' if h==71 else ']'))
    for v in (4,7):
        east.set(19,74,v,'smooth_sandstone_slab[type=top]')
    # 低板的横叶向中花回抱，角叶收回墙皮，北面不留低于两格的悬角。
    for v in (13,18):
        east.set(19,71,v,'smooth_sandstone_stairs[facing='+('east' if v==13 else 'west')+']')
    for v in (14,17):
        east.set(19,71,v,'smooth_quartz_slab')
    for v,side in ((15,'east'),(16,'west')):
        east.set(19,72,v,'smooth_sandstone_stairs[facing='+side+',half=top]')
    # 东面中台外墙，中央方框的底边随踏面退，墙后保留完整石背。
    # 首跑贴墙一列为 v=16，转角柱仍在 u=3，不把方框和三角托伸到踏面上。
    for u,side in ((4,'north'),(6,'south')):
        east.set(u,72,15,'smooth_quartz_stairs[facing='+side+']')
        east.set(u,73,15,'smooth_sandstone_stairs[facing=west]')
        east.set(u,74,15,'smooth_quartz_stairs[facing='+side+',half=top]')
    east.set(5,72,15,'smooth_quartz_stairs[facing=west]')
    east.set(5,73,15,'chiseled_sandstone')
    east.set(5,74,15,'smooth_quartz_stairs[facing=west,half=top]')
    # 三角长框向北收尖。上斜边与首跑反坡，暗边取浅退半块，侧板不凿通。
    east.set(8,73,15,'smooth_sandstone_stairs[facing=west]')
    east.set(8,74,15,C)
    east.set(8,75,15,'smooth_sandstone_stairs[facing=west,half=top]')
    east.set(9,74,15,'chiseled_sandstone')
    east.set(10,74,15,'smooth_quartz_stairs[facing=west,half=top]')
    east.set(11,74,15,'smooth_sandstone_stairs[facing=south,half=top]')


def hai_landing183(r):
    # 故宫 620，梯顶上门心饰压在双层横楣上，两翼向外收。只在原柱间起伏。
    r.box(8,90,-1,8,90,1,'quartz_pillar[axis=z]')
    r.box(9,90,-1,9,90,1,'smooth_quartz_slab[type=top]')
    for k in PAIR:
        inward='north' if k>0 else 'south'
        r.set(9,91,k,'smooth_sandstone_stairs[half=top,facing='+inward+']')
        r.set(9,91,2*k,'smooth_quartz_slab')
    r.set(10,91,0,'smooth_quartz_stairs[half=top,facing=west]')
    r.set(10,92,0,'cut_sandstone_slab')
    # 南次间夹柱承梁。梁端至顶板原各空一层，在原柱线上沿进深收短木。
    for z in (3,11):
        r.box(-6,91,z,-5,91,z,'stripped_dark_oak_log[axis=x]')
    # 顺既有楼板下纵木，在柱脚、架脚下补两根搁栅，落在原三道横梁上。料径推拟。
    for x in (-6,-4):
        r.box(x,83,-2,x,83,12,'stripped_spruce_log[axis=z]')
    # 人工运桶见卷6文件106，搁担地点和木作推拟。双脚用横木相承，中枋嵌平。
    # 不在三格池口加坎。贴桶的空隙、担心下的净空、原折界两端和桶位照旧。
    for z in (3,5):
        r.box(-5,84,z,-3,84,z,'stripped_spruce_log[axis=x]')
    r.set(-4,84,4,'stripped_spruce_log[axis=z]')


def hai_east_lodge(r):
    """样094-4 东端三间。东向八壁柱夹四条垂饰，南北山面嵌花。"""
    # 西侧长檐连高池，照旧保留。重做东面及南北两山，当心门与梯顶对正。
    for x in range(-7,10):
        for z in range(-15,16):
            for y in range(85,102):
                if r.get(x,y,z) not in (None,A):r.set(x,y,z,A)
    r.box(-7,92,-15,9,92,15,K)
    r.box(-7,85,-13,-7,91,13,S)
    r.box(-7,85,-1,-7,89,1,A)
    r.box(-7,90,-1,-7,90,1,GL)
    # 让出绕轮的北侧过道，外层窗台压在池东原壁柱线上。
    r.box(-7,85,-11,-7,89,-3,A)
    # 南次间原窗与担桶分列，留出池侧窗洞。
    r.box(-7,86,6,-7,89,10,A)
    r.box(-7,85,6,-7,85,10,Q)
    r.box(-7,90,-11,-7,90,-3,'stripped_dark_oak_log[axis=z]')
    r.box(7,85,-13,7,91,13,S)
    r.box(7,85,-1,7,89,1,A)
    r.box(7,90,-1,7,90,1,GL)
    r.box(8,91,-14,8,91,14,Q)
    r.box(8,90,-1,8,90,1,K)
    r.set(8,91,0,C)
    for k in PAIR:
        inward='north' if k>0 else 'south'
        outward='south' if k>0 else 'north'
        # 一门两窗。檐下门头凸起，窗格用两种玻璃交错近似铜版的密格。
        r.col(7,85,2*k,89,'stripped_dark_oak_log')
        r.set(7,87,2*k,BR)
        # 十二幅上门闭合，两扇上部各露两重菱心。折转贴梃以让出三格通道，
        # 用明暗心钉示出上下间隔。铜版看不到下裙，收为素面。
        for y in (85,86,88):
            r.set(6,y,2*k,'dark_oak_trapdoor[open=true,facing=west]')
        for y in (87,89):
            r.set(6,y,2*k,'birch_button[face=wall,facing=west]')
        for a in range(6,10):
            for h in range(86,90):
                r.set(7,h,k*a,'cyan_stained_glass_pane' if (h+a)%2 else 'light_gray_stained_glass_pane')
            r.set(8,85,k*a,QT)
            r.set(8,90,k*a,K)
            if a in (6,9):
                r.set(8,89,k*a,'smooth_sandstone_stairs[half=top,facing='+(inward if a==9 else outward)+']')
            else:
                r.set(8,90,k*a,C)
                r.set(9,90,k*a,'smooth_quartz_stairs[half=top,facing=west]')
        # 成双曲柱、柱头垂叶，柱间两处窄框以错开的石半阶表交带。
        for a in (2,5,10,13):
            z=k*a
            r.col(8,85,z,90,J)
            r.set(8,85,z,G)
            r.set(8,89,z,C)
            r.set(8,90,z,Q)
            r.set(9,90,z,'smooth_quartz_stairs[half=top,facing=west]')
            r.set(9,89,z,'sandstone_wall')
            r.set(9,88,z,'smooth_sandstone_slab[type=top]')
        for a in (3,11):
            for d in (0,1):
                z=k*(a+d)
                r.col(7,86,z,90,'cut_sandstone')
                r.set(8,86,z,'smooth_sandstone_stairs[facing='+(inward if d else outward)+']')
                r.set(8,87+d,z,'smooth_quartz_slab[type=top]')
                r.set(8,89,z,'smooth_quartz_slab')
                r.set(8,90,z,C)
        # 十一、十三幅山面四道柱，中间花板。上窗、山面与屋下穿梁分开做。
        z=14*k
        r.box(-7,85,k*13,7,91,k*13,K)
        r.box(-7,85,z,7,85,z,Q)
        r.box(-7,91,z,7,91,z,Q)
        r.box(-2,86,z,2,90,z,S)
        for j in PAIR:
            for a in (4,7):
                x=a*j
                r.col(x,85,z,90,J)
                r.set(x,85,z,G)
                r.set(x,88,z,'diorite_wall')
                r.set(x,90,z,C)
                r.set(x,89,z+k,'smooth_quartz_stairs[half=top,facing='+inward+']')
            for a in (1,2):
                r.set(a*j,88,z,K if a==2 else Q)
                r.set(a*j,88,z+k,'smooth_quartz_stairs[half=top,facing='+('east' if j<0 else 'west')+']' if a==1 else 'smooth_quartz_slab')
            for h in (86,90):
                r.set(2*j,h,z,'smooth_quartz_stairs[facing='+('west' if j>0 else 'east')+(',half=top]' if h==86 else ']'))
                r.set(j,h,z,Q)
            for h in (87,89):
                r.set(2*j,h,z,C)
                r.set(j,h,z,'smooth_sandstone_stairs[facing='+('east' if j>0 else 'west')+(',half=top]' if h==89 else ']'))
                r.set(0,h,z+k,'smooth_quartz_slab'+('[type=top]' if h==87 else ''))
        r.col(0,86,z,90,Q)
        r.set(0,88,z+k,C)
    # 梁与轮架不互穿，灯借梁悬，窗口留出视野。内檐梁位和灯位仅供游观。
    for z in (-12,-4,4,12):
        r.box(-6,91,z,6,91,z,'stripped_dark_oak_log[axis=x]')
        for k in PAIR:
            r.set(6*k,90,z,'dark_oak_stairs[half=top,facing='+('east' if k>0 else 'west')+']')
            if abs(z)==4:r.set(4*k,90,z,'lantern[hanging=true]')
    # 南次间内檐框出提水用具所在开间，横向短枋在门边收住。
    for z in (3,11):
        r.col(-6,85,z,90,'stripped_dark_oak_log')
        r.set(-6,85,z,G)
        r.set(-5,90,z,'dark_oak_stairs[half=top,facing=west]')
    r.box(-6,90,4,-6,90,10,'stripped_dark_oak_log[axis=z]')
    # 样094-4右北下东。南次间靠池角有一条折线，与北次间的轮孔分开。
    # 图无剖面，以同高的地板换向收边表示分界，不立实隔墙，不定机械用途。
    r.box(-6,84,5,-2,84,5,'stripped_oak_log[axis=x]')
    r.box(-1,84,5,-1,84,12,'stripped_oak_log[axis=z]')
    # 东面檐宽三十一格，正脊净长约檐宽四成半。原版可见正中宝顶及檐口小卷头。
    for i,t in enumerate((0,0,1,1,2,3,4,6,8,10)):
        a,c,h=9-i,15-i,93+t//2
        for k in PAIR:
            r.box(max(-7,-a),93,c*k,a,h,c*k,R)
            if t%2:r.box(-a,h+1,c*k,a,h+1,c*k,'red_nether_brick_slab')
            if k*a<-7:continue
            r.box(k*a,93,-c,k*a,h,c,R)
            if t%2:r.box(k*a,h+1,-c,k*a,h+1,c,'red_nether_brick_slab')
        # 四坡瓦面先合拢，斜脊最后扣上，防止回铺半瓦时压住另一坡的脊。
        for k in PAIR:
            if k*a<-7:continue
            for j in PAIR:
                r.set(k*a,h+1,j*c,'waxed_cut_copper' if t%2 or i==0 else 'waxed_cut_copper_slab')
                if not i:r.set(k*a,h+2,j*c,'waxed_cut_copper_stairs[facing=east]')
    for k in PAIR:
        r.col(9,93,15*k,95,AU)
        r.col(8,93,14*k,95,Y)
    r.box(0,99,-6,0,99,6,'waxed_cut_copper')
    for k in PAIR:
        inward='north' if k>0 else 'south'
        r.set(0,100,6*k,'waxed_cut_copper_stairs[facing='+inward+']')
        r.set(0,100,2*k,'waxed_cut_copper_slab')
        r.set(0,100,k,'waxed_cut_copper_stairs[facing='+inward+']')
        r.set(9,94,k,'waxed_cut_copper_stairs[facing='+inward+']')
        r.set(9,93,k,'waxed_cut_copper')
        r.set(9,92,k,'smooth_quartz_stairs[facing='+inward+']')
        r.set(9,91,k,'smooth_quartz_slab[type=top]')
    r.col(9,91,0,92,C)
    r.set(9,93,0,'waxed_cut_copper')
    r.set(9,94,0,'mud_brick_wall')
    r.set(9,95,0,'waxed_cut_copper_slab')
    r.set(0,100,0,'waxed_exposed_cut_copper')
    r.set(0,101,0,'mud_brick_wall')
    r.set(0,102,0,'waxed_cut_copper_slab')


def hai_east_lower(r):
    """十一幅北面左端、十三幅南面右端。两明窗夹一券门，门上扇光，窗上圆光。"""
    for k in PAIR:
        z=19*k
        t=20*k
        inward='north' if k>0 else 'south'
        # 西梢间接高池旧壁，西边的柱子和窗套保持不动。
        for a in range(-8,11):
            for v in (18*k,z,t):
                for y in range(69,89):
                    if r.get(a,y,v) not in (None,A):r.set(a,y,v,A)
        r.box(-8,69,18*k,10,83,18*k,S)
        r.box(-8,69,z,10,69,z,G)
        r.box(-8,78,z,10,78,z,K)
        r.box(-8,83,z,10,83,z,K)
        r.box(-8,84,18*k,10,84,z,Q)
        r.box(-8,84,t,10,84,t,QT)
        r.box(-1,69,18*k,1,75,z,A)
        r.box(-1,76,18*k,1,77,18*k,GL)
        r.box(-1,75,z,1,75,z,'stripped_dark_oak_log[axis=x]')
        r.set(0,76,z,'birch_fence')
        r.set(0,78,z,C)
        r.col(0,79,z,80,K)
        r.set(0,79,t,C)
        r.set(0,80,t,QT)
        for a,m in ((19,Q),(20,G),(21,'polished_andesite')):
            r.box(-2,68,a*k,2,68,a*k,m)
        for a in (-3,3,10):
            r.col(a,69,z,82,J)
            for h,m in ((69,G),(70,C),(81,C),(82,Q)):
                r.set(a,h,z,m)
            r.set(a,83,t,'smooth_quartz_stairs[half=top,facing='+inward+']')
            r.set(a,81,t,C)
            r.set(a,80,t,'smooth_quartz_slab[type=top]')
        for j in PAIR:
            side='west' if j>0 else 'east'
            r.col(j*2,69,z,75,'stripped_dark_oak_log')
            r.set(j*2,72,z,BR)
            r.set(j*2,76,z,C)
            r.set(j*2,75,t,'smooth_quartz_slab[type=top]')
            r.set(j*2,76,t,'smooth_quartz_stairs[facing='+side+']')
            r.set(j*2,77,z,'smooth_quartz_stairs[facing='+side+']')
            r.set(j,77,z,'birch_stairs[half=top,facing='+('east' if j>0 else 'west')+']')
            r.set(j,77,t,'smooth_quartz_stairs[facing='+side+']')
            r.set(j,78,t,'smooth_quartz_stairs[facing='+side+']')
            c=j*7
            r.box(c-1,71,18*k,c+1,77,18*k,'cyan_stained_glass_pane')
            r.set(c,80,18*k,GL)
            r.box(c-1,70,z,c+1,70,z,Q)
            r.box(c-1,70,t,c+1,70,t,QT)
            r.box(c-1,78,z,c+1,78,z,Q)
            r.set(c,78,t,C)
            r.set(c,79,z,C)
            r.set(c,80,z,'cyan_stained_glass_pane')
            r.set(c,81,z,C)
            r.set(c,82,z,QT)
            for a in PAIR:
                if c+2*a>=-8:
                    r.col(c+2*a,70,z,77,K)
                    r.set(c+2*a,77,z,C)
                r.set(c+a,80,z,Q)
                for h in (79,81):
                    r.set(c+a,h,z,'smooth_quartz_stairs[facing='+('east' if a<0 else 'west')+(',half=top]' if h==79 else ']'))
        # 三段台沿为实雕栏板，四折阶另作透栏。
        r.box(-8,85,18*k,10,86,18*k,K)
        r.box(-8,87,18*k,10,87,18*k,QT)
        r.box(-8,85,z,10,85,z,CAP)
        # 十一、十三幅各见四柱。西角接中段，沿用转角原柱位。
        for a in (-9,-3,3,10):
            r.set(a,85,18*k,C)
            r.set(a,86,18*k,J)
            r.set(a,87,18*k,Q)
            r.set(a,88,18*k,'sandstone_wall' if a==10 else 'diorite_wall')
            if a!=-9:r.set(a,86,z,C)  # 西端外挑石沿不加前托，留出两格净高。
        for a in (-7,0,7):
            r.set(a,85,18*k,Q)
            r.set(a,86,18*k,C)
            r.set(a,86,z,K)
            for j in PAIR:
                r.set(a+j,86,z,'smooth_quartz_stairs[facing='+('east' if j<0 else 'west')+']')
                if a+j*2>=-8:r.set(a+j*2,86,18*k,Q)
        # 图十一、十三的东端三间。柱顶下两层垂饰，窗间两道横带，
        # 上带到门间即断，留出门上卷叶的整块素地。西端第一柱与退进的七间共转角。
        for x in (-10,-3,3,10):
            r.set(x,82,t,'smooth_quartz_slab')
            r.set(x,81,t,C)
            r.set(x,80,t,'diorite_wall')
            r.set(x,79,t,'smooth_sandstone_slab[type=top]')
        for x in (-7,7):
            for j in PAIR:
                e='east' if j<0 else 'west'
                # 窗额小卷向内，圆心设在上带稍下。三列长窗保持原有净光。
                r.set(x+j,78,t,'smooth_quartz_stairs[facing='+e+',half=top]')
                r.set(x+2*j,78,z,Q)
                r.set(x+2*j,80,z,'cut_sandstone_slab[type=top]')
                r.set(x+j,80,t,'smooth_sandstone_stairs[facing='+e+']')
                r.set(x+j,81,t,'smooth_quartz_stairs[facing='+e+',half=top]')
                r.set(x+2*j,82,z,'smooth_quartz_stairs[facing='+e+',half=top]')
                # 边间栏板一叶居中、两叶相望，栏板前托仅贴下一层。
                r.set(x+j,86,z,'smooth_quartz_stairs[facing='+e+']')
                if x+2*j>=-8:r.set(x+2*j,86,z,'smooth_sandstone_slab[type=top]')
            r.set(x,79,t,'cut_sandstone_slab[type=top]')
            r.set(x,81,t,'smooth_quartz_slab')
        # 中门从扇光向上伸出两道返卷，门上不添圆窗。
        for j in PAIR:
            e='east' if j<0 else 'west'
            r.set(j*2,78,z,Q)
            r.set(j,78,z,'smooth_quartz_slab[type=top]')
            r.set(j,79,z,'smooth_quartz_stairs[facing='+e+']')
            r.set(j,79,t,'smooth_sandstone_stairs[facing='+e+',half=top]')
            r.set(j*2,82,z,'smooth_quartz_stairs[facing='+e+',half=top]')
            r.set(j*2,86,z,'smooth_sandstone_slab[type=top]')
        r.set(0,80,t,'smooth_quartz_slab')
        r.set(0,77,z,'smooth_sandstone_slab[type=top]')
    # 资料6页105记两房地面有水石槽。东房只做浅槽石唇，不据未明东西的照片照搬端阶。
    # 四座石脚原落在通铺木板上。参资料152页223图2的石槽外沿和本楼西槽，
    # 在原架下按柱宽向两肩各放一格卧石，与木地板齐平。底层收在槽床旁，做法推拟。
    for z,lip in ((-10,-9),(-4,-5)):
        for x in (-2,2):
            r.box(x-1,67,z,x+1,67,z,'andesite')
            r.box(x-1,68,z,x+1,68,z,'stone_bricks')
            r.set(x,68,z,G)
        r.box(-5,67,lip,5,67,lip,'polished_andesite')
    for x in PAIR:
        r.box(x*5,67,-8,x*5,67,-6,'polished_andesite')
    r.box(-5,68,-9,5,68,-5,G)
    r.box(-4,67,-8,4,67,-6,'polished_andesite')
    r.box(-4,68,-8,4,68,-6,'polished_andesite_slab')
    for k in PAIR:
        r.box(-4,68,-7+2*k,4,68,-7+2*k,K)
        r.box(5*k,68,-8,5*k,68,-6,Q)
        # 低层横枋抵两端柱头，北段避开轮槽上口，南段留出抬担经过的中道。
        for a in (5,12):
            z=k*a
            if z==-5:z=-2
            # 东房下层。外枋两端贴墙，内枋西端止于高池东护壁。
            # 补原有六个空档。梁位、木料和短托均为构造推拟，非样094-4所注。
            r.box(-7 if a==5 else -9,82,z,9,82,z,'stripped_spruce_log[axis=x]')
            if a==5:
                # 中门两侧先接原木托，外枋下的墙背待双梯就位再验。
                r.set(9,81,z,'smooth_sandstone_stairs[half=top,facing=east]')
            for j in PAIR:
                r.set(-7 if j==-1 and a==5 else 8*j,81,z,'dark_oak_stairs[half=top,facing='+('west' if j<0 else 'east')+']')
                r.set(7*j,82,z,'stripped_dark_oak_log[axis=x]')
                if a==12:
                    r.set(6*j,81,z,'chain[axis=y]')
                    r.set(6*j,80,z,'lantern[hanging=true]')


def hai_east_seats185(r):
    """东房下层。第十一、十三幅的明窗在南北两面，第十二幅东面梯身紧贴下墙。"""
    for k in PAIR:
        # 通用底层在东面也画了两处拱窗。只收回被双梯背墙完全贴实的玻璃。
        # 待 pump_carving 落完梯身再核背衬，不改外梯、门膛或临高池的西面。
        c=12*k
        for z in range(c-3,c+4):
            for y in range(71,82):
                if r.get(10,y,z)==GL and r.get(11,y,z) in (S,K):
                    r.set(10,y,z,S)
        # 与门边两道短托同做法，石垫和挑深推配。既有木枋、暗木托都留原格。
        if r.get(10,81,c)==S and r.get(9,82,c)=='stripped_spruce_log[axis=x]':
            r.set(10,81,c,K)
            r.set(9,81,c,'smooth_sandstone_stairs[half=top,facing=east]')
        # 北面左端、南面右端。明窗上肩从圆饰下折到两侧，窗台端卷收进原框。
        # 只压在窗外石套上，不挪通光的玻璃和内侧走道。
        for j in PAIR:
            for a in PAIR:
                x=7*j+2*a
                side='east' if a<0 else 'west'
                r.set(x,70,19*k,C)
                r.set(x,78,20*k,QT)
                r.set(x,77,20*k,'smooth_quartz_stairs[half=top,facing='+side+']')


def hai_west_lodge(r):
    """094-4 号西端小楼。南北看山面，朝输水廊和高池各作一门。"""
    floor(r,7,13,84)
    # 长面留当心门，次间窗参同座东端第十二幅。池侧门框内收一格，池沿不占脚。
    r.box(-7,92,-13,7,92,13,Q)
    for k in PAIR:
        r.box(k*7,85,-13,k*7,91,13,S)
        r.box(k*7,85,-1,k*7,89,1,A)
        r.box(k*7,90,-1,k*7,90,1,GL)
        r.box(k*8,91,-14,k*8,91,14,K)
        r.box(k*8,92,-14,k*8,92,14,Q)
        r.box(k*8,90,-2,k*8,90,2,Q)
        r.set(k*8,91,0,C)
        for j in PAIR:
            r.col(k*7,85,2*j,89,'stripped_dark_oak_log')
            r.set(k*7,87,2*j,BR)
            r.box(k*8,89,2*j,k*8,89,3*j,C)
            c=8*j
            r.box(k*7,86,c-2,k*7,89,c+2,'cyan_stained_glass_pane')
            r.col(k*7,86,c,89,'dark_prismarine')
            r.box(k*8,85,c-2,k*8,85,c+2,Q)
            r.box(k*8,90,c-2,k*8,90,c+2,K)
            r.set(k*8,90,c,C)
            for z in (4,12):
                r.col(8*k,85,j*z,90,J)
                r.set(8*k,85,j*z,G)
                r.set(8*k,89,j*z,C)
                r.set(8*k,90,j*z,Q)
            # 梁下小托，檐下立面按侧见卷叶与同座东端类推。
            for z in (5,11):
                r.set(8*k,90,j*z,'smooth_quartz_stairs[half=top,facing='+('south' if (z-8)*j>0 else 'north')+']')
    # 北次间西窗外移入壁柱线，窗下让出一格。北山面闭合后仍可绕护栏至轮后。
    r.box(-7,85,-11,-7,89,-3,A)
    for z in (-11,-5,-3):
        r.col(-8,85,z,89,S)
    r.box(-8,86,-10,-8,89,-6,'cyan_stained_glass_pane')
    r.col(-8,86,-8,89,'dark_prismarine')
    r.box(-7,90,-11,-7,90,-3,'stripped_dark_oak_log[axis=z]')
    for z in (-12,-4,4,12):
        r.box(-6,91,z,6,91,z,'stripped_dark_oak_log[axis=x]')
        for k in PAIR:
            r.set(k*6,90,z,'dark_oak_stairs[half=top,facing='+('east' if k>0 else 'west')+']')
        if abs(z)==4:
            for k in PAIR:
                r.set(4*k,90,z,'lantern[hanging=true]')
    for k in PAIR:
        # 十一、十三幅均见四道曲脚壁柱和中央嵌花，不把山墙开成通门。
        z=14*k
        r.box(-7,85,13*k,7,91,13*k,K)
        r.box(-8,91,z,8,91,z,K)
        r.box(-8,92,z,8,92,z,Q)
        r.box(-7,85,z,7,85,z,G)
        r.box(-2,86,z,2,90,z,S)
        for j in PAIR:
            inward='west' if j>0 else 'east'
            for x in (4*j,7*j):
                r.set(x,85,z,C)
                r.col(x,86,z,89,J)
                r.set(x,88,z,'diorite_wall')
                r.set(x,90,z,C)
                r.set(x,91,z,Q)
                r.set(x,89,z+k,'smooth_quartz_stairs[half=top,facing='+('south' if k<0 else 'north')+']')
            r.col(j*2,87,z,89,C)
            for y in (86,90):
                r.set(j*2,y,z,'smooth_quartz_stairs[facing='+inward+(',half=top]' if y==86 else ']'))
                r.set(j,y,z,Q)
            for y in (87,89):
                r.set(j,y,z,K)
                r.set(j,y,z+k,'quartz_stairs[facing='+inward+(',half=top]' if y==87 else ']'))
            r.set(j,88,z+k,'quartz_stairs[facing='+inward+']')
            r.set(0,88+j,z+k,'smooth_quartz_slab'+('[type=top]' if j<0 else ''))
        r.col(0,86,z,90,Q)
        r.set(0,88,z+k,'chiseled_sandstone')
    # 屋面随十三幅山面瓦垄内收。色相借填彩本，脊饰作卷尖，半格起坡。
    r.box(-9,92,-15,9,92,15,K)
    for i,t in enumerate((0,0,1,1,2,3,4,6,8,10)):
        a,c=9-i,15-i
        h=93+t//2
        for k in PAIR:
            r.box(-a,93,c*k,a,h,c*k,R)
            r.box(a*k,93,-c,a*k,h,c,R)
            if t%2:
                r.box(-a,h+1,c*k,a,h+1,c*k,'red_nether_brick_slab')
                r.box(a*k,h+1,-c,a*k,h+1,c,'red_nether_brick_slab')
            for j in PAIR:
                r.set(j*a,h+1,k*c,'waxed_cut_copper' if t%2 or i==0 else 'waxed_cut_copper_slab')
                if not i:
                    r.set(j*a,h+2,k*c,'waxed_cut_copper_stairs[facing='+('east' if j>0 else 'west')+']')
    r.box(0,99,-6,0,99,6,'waxed_cut_copper')
    for k in PAIR:
        r.set(0,100,k*6,'waxed_cut_copper_stairs[facing='+('south' if k>0 else 'north')+']')
        for j in PAIR:
            r.set(j,99,k*6,'waxed_cut_copper_stairs[facing='+('west' if j>0 else 'east')+']')


def hai_west_faces(r):
    """西端突出三间，门上扇光，长窗上圆光。替换两端对应的通用楼面。"""
    for k in PAIR:
        z=19*k
        # 第十一、十三幅仅见一门、两格窗及两处窗上圆饰。雕石按半格收分。
        for a in (z,20*k):
            for x in range(-10,11):
                for y in range(69,89):
                    if r.get(x,y,a) is not None:r.set(x,y,a,A)
        r.box(-10,69,18*k,10,83,18*k,S)
        r.box(-10,69,z,10,69,z,G)
        r.box(-10,78,z,10,78,z,K)
        r.box(-10,83,z,10,83,z,K)
        r.box(-10,84,z,10,84,z,Q)
        r.box(-10,84,20*k,10,84,20*k,QT)
        r.box(-1,69,18*k,1,75,18*k,A)
        r.box(-1,69,z,1,75,z,A)
        r.box(-1,76,18*k,1,77,18*k,GL)
        r.box(-1,75,z,1,75,z,'stripped_dark_oak_log[axis=x]')
        r.set(0,76,z,'birch_fence')
        r.set(0,78,z,C)
        r.col(0,79,z,80,K)
        r.set(0,79,20*k,C)
        r.set(0,80,20*k,QT)
        # 与内外两路及轮下石槽同高。三横带取版画三层踏棱，不抬高既有地坪。
        for a,m in ((19,Q),(20,G),(21,'polished_andesite')):
            r.box(-2,68,a*k,2,68,a*k,m)
        for j in PAIR:
            toward='west' if j>0 else 'east'
            c=7*j
            r.col(2*j,69,z,75,'stripped_dark_oak_log')
            r.set(2*j,72,z,BR)
            r.set(2*j,76,z,C)
            r.set(2*j,75,20*k,'smooth_quartz_slab[type=top]')
            r.set(2*j,76,20*k,'smooth_quartz_stairs[facing='+toward+']')
            r.set(2*j,77,z,'smooth_quartz_stairs[facing='+toward+']')
            r.set(j,77,z,'birch_stairs[half=top,facing='+('east' if j>0 else 'west')+']')
            r.set(j,77,20*k,'smooth_quartz_stairs[facing='+toward+']')
            r.set(j,78,20*k,'smooth_quartz_stairs[facing='+toward+']')
            # 三列窄格，圆光上再压小卷头。原壁只留次间窗口。
            r.box(c-1,71,k*18,c+1,77,k*18,'cyan_stained_glass_pane')
            r.set(c,80,k*18,GL)
            r.box(c-2,70,z,c+2,70,z,Q)
            r.box(c-1,70,20*k,c+1,70,20*k,QT)
            r.box(c-1,78,z,c+1,78,z,Q)
            r.set(c,78,20*k,C)
            r.set(c,79,z,C)
            r.set(c,80,z,'cyan_stained_glass_pane')
            r.set(c,81,z,C)
            r.set(c,82,z,QT)
            for a in PAIR:
                r.col(c+2*a,71,z,77,K)
                r.set(c+2*a,77,z,C)
                r.set(c+a,80,z,Q)
                for y in (79,81):
                    r.set(c+a,y,z,'smooth_quartz_stairs[facing='+('east' if a<0 else 'west')+(',half=top]' if y==79 else ']'))
            # 两对通高壁柱、倒挂短叶。
            for x in (3*j,10*j):
                r.col(x,69,z,82,J)
                for y,m in ((69,G),(70,C),(81,C),(82,Q)):
                    r.set(x,y,z,m)
                r.set(x,83,20*k,'smooth_quartz_stairs[half=top,facing='+('north' if k>0 else 'south')+']')
                r.set(x,81,20*k,C)
                r.set(x,80,20*k,'smooth_quartz_slab[type=top]')
        # 三段浅浮雕实栏，四望柱。中两端部从花托分瓣，最外两端收尖。
        r.box(-10,85,18*k,10,86,18*k,K)
        r.box(-10,87,18*k,10,87,18*k,QT)
        r.box(-10,85,z,10,85,z,'cut_sandstone_slab')
        for x in (-10,-3,3,10):
            r.set(x,85,18*k,C)
            r.set(x,86,18*k,J)
            r.set(x,87,18*k,Q)
            r.set(x,88,18*k,'sandstone_wall' if abs(x)==10 else 'diorite_wall')
            r.set(x,86,z,C)
        for x in (-7,0,7):
            r.set(x,85,18*k,Q)
            r.set(x,86,18*k,C)
            r.set(x,86,z,K)
            for j in PAIR:
                r.set(x+j,86,z,'smooth_quartz_stairs[facing='+('east' if j<0 else 'west')+']')
                r.set(x+j*2,86,18*k,Q)


def hai_west_wheel(u, *, west=True):
    """旧轮静置。两端轮位、桶、轴与支架均属推拟。西轮收边按原楼板和护栏净空。"""
    for j in PAIR:
        for k in PAIR:
            side='east' if j>0 else 'west'
            for z in PAIR:
                if west:
                    # 以下只整轮缘，不动斗或轴。外轮最大角径 sqrt(6.5² + 1²)，
                    # 小于同层楼板的 sqrt(6.5² + 1.5²)。端面仍贴板，方轴不可硬转。
                    inner='west' if j>0 else 'east'
                    end=',half=top]' if k<0 else ']'
                    outer=',half=top]' if k>0 else ']'
                    u.set(6*j,81+k,z,'dark_oak_stairs[facing='+inner+end)
                    for x,h in ((5,1),(4,3),(3,4)):
                        u.set(x*j,81+k*h,z,'dark_oak_stairs[facing='+side+outer)
                    for x,h in ((5,2),(5,3),(3,5),(2,5)):
                        u.set(x*j,81+k*h,z,'dark_oak_planks')
                    u.set(j,81+k*5,z,'dark_oak_slab[type='+('top' if k>0 else 'bottom')+']')
                    for x in (1,2):
                        u.set(x*j,81+k*6,z,'dark_oak_slab[type='+('bottom' if k>0 else 'top')+']')
                else:
                    # 东轮维持原形。
                    for a in range(3):
                        u.set(a*j,81+6*k,z,'dark_oak_planks')
                        u.set(6*j,81+a*k,z,'dark_oak_planks')
                    for a in range(3,7):
                        u.set(a*j,81+k*(8-a),z,'dark_oak_planks')
                        u.set(a*j,81+k*(9-a),z,'dark_oak_stairs[facing='+('west' if j>0 else 'east')+(',half=top]' if k<0 else ']'))
            for a in range(1,6):
                u.set(a*j,81,0,'stripped_spruce_log[axis=x]')
                u.set(0,81+a*k,0,'stripped_spruce_log')
                if a<=3:
                    u.set(a*j,81+a*k,0,'spruce_planks')
                if 1<a<=4:
                    u.set(a*j,81+(a-1)*k,0,'spruce_stairs[facing='+side+(',half=top]' if k<0 else ']'))
    for x,y in ((0,6),(4,4),(6,0),(4,-4),(0,-6),(-4,-4),(-6,0),(-4,4)):
        u.box(x,81+y,-1,x,81+y,1,'barrel')
    # 两架石脚木柱。照明移至横枋挑端，避开槽口和轮心。
    for k in PAIR:
        z=3*k
        u.box(-3,80,z,3,80,z,'stripped_dark_oak_log[axis=x]')
        for a in (-2,2):
            u.set(a,70,z,'stripped_dark_oak_log')
            u.set(a,79,z,'stripped_dark_oak_log')
            u.set(a//2,79,z,'spruce_stairs[half=top,facing='+('east' if a>0 else 'west')+']')
            u.set(a//2,81,z,'dark_oak_stairs[facing='+('west' if a>0 else 'east')+']')
            if k>0:
                u.set(3*a//2,79,z,'chain[axis=y]')
                u.set(3*a//2,78,z,'lantern[hanging=true]')
        u.set(0,81,4*k,'stripped_dark_oak_log[axis=z]')
        u.set(0,80,4*k,'dark_oak_stairs[half=top,facing='+('north' if k>0 else 'south')+']')
        u.set(0,82,z,'dark_oak_slab')


def hai_tin_lining148(s):
    # 卷6文件105页记池周包锡，卷570文件153页记焊锡板底。沿用底色，只包临水四壁。
    # 两端门下各三格已单作护边，西端 (-28,82,0) 为原铜口。四个干角保留石芯。
    for z in (-7,6):
        s.box(-27,82,z,27,84,z,'iron_block')
    for x in (-28,28):
        s.box(x,82,-6,x,84,-2,'iron_block')
        s.box(x,82,2,x,84,5,'iron_block')


def water_house(b):
    # 东水车房，台高二丈五尺一寸约 16 格。十三间，中七间缩进，开敞高池（卷570第153页称锡海） 55 × 12 × 3。
    s=Site(b,*P(1067,450))
    storey(s,26,13,69,16,7,3,((3,),(1,),(3,),(1,)),S)
    for k in PAIR:
        r=s.at(36*k,0)
        storey(r,10,18,69,16,3,3,((1,),(1,),(1,),(1,)),S)
        for i in PAIR:
            r.box(i*10,69,-2,i*12,77,2,A)
            r.box(i*10,68,-2,i*12,68,2,G)
            rail(s,k*27,i*18,k*46,i*18,85)
        # 图57两端三间，卷3第105页推测小楼安水车。两端轮位、斗数及支架推拟。西轮收边，轴座仍作静置。
        r.box(-7,84,-13,7,84,13,Q)
        if k<0:
            hai_west_lodge(r)
        else:
            upper=r.at(0,0,3)
            storey(upper,13,7,85,8,3,1,((1,),(0,),(1,),(0,)),Y)
            roof(upper,15,9,93,5)
            hai_east_lodge(r)
        r.box(-6,83,-8,6,84,-6,A)
        for z in (-10,-4):
            for x in (-2,2):
                r.col(x,69,z,81,'stripped_spruce_log')
                r.set(x,69,z,G)
            r.box(-2,80,z,2,80,z,D)
            r.box(-5,85,z,5,85,z,'dark_oak_fence')
        # 两端沿用相同静止旧轮架，八个斗位均保留。不复装已拆的吸水铜管。
        hai_west_wheel(r.at(0,-7),west=k<0)
        r.box(0,81,-10,0,81,-4,'stripped_spruce_log[axis=z]')
        for x in (-6,6):
            r.box(x,85,-10,x,85,-4,'dark_oak_fence')
        for j in PAIR:
            hai_side_pool(s.at(k*34,j*40,2 if j<0 else 0),tree=k!=j)
            for x in (8,20,46):
                for z in (30,49):
                    cypress(s,k*x,j*z,10)
    # 卷四图57与第105页：夯土承台外包立面，四边保留窄廊。
    s.box(-21,69,-8,20,80,7,'packed_mud')
    # 卷四页105，土台周廊二米多。东端内壁收一格，净宽由三格增至四格。
    # 台面和池底不收，承侧壁的上缘留在原位。踏面与西端转角对应。
    for z in range(-8,8):
        s.set(21,68,z,G if z in (-8,-5,4,7) else 'andesite')
        for y,m in ((69,'andesite'),(72,'mud_bricks'),(76,'light_gray_terracotta'),(78,'mud_bricks'),(80,'andesite')):
            s.set(20,y,z,m)
        s.set(21,79,z,'mud_brick_slab[type=top]')
        s.set(21,80,z,G)
    for x in range(22,27):
        for z in range(-6,6):
            if s.get(x,80,z) in (None,A):
                s.set(x,80,z,G if x in (22,26) or z in (-6,5) else 'andesite')
            if x==22 and s.get(x,79,z) in (None,A):
                s.set(x,79,z,K)
    # 两道窄托只接池底边线，轮孔及承架仍在东房之内。
    for z in (-6,5):
        for x in (21,22):
            s.set(x,78,z,'polished_diorite_stairs[half=top,facing=west]')
            s.set(x,79,z,G)
        for x in (23,24):
            s.set(x,79,z,'cut_sandstone_slab[type=top]')
    for z in (-3,3):
        if s.get(24,71,z)==AU and s.get(25,71,z)==D:
            s.set(24,71,z,'stone_button[face=wall,facing=west]')
    # 实心衬槽，中心蓄水。侧面留检修步道
    s.box(-28,81,-7,28,84,6,'polished_andesite')
    s.box(-27,82,-6,27,84,5,W)
    # 锡海。资料 #570 页153 记池底焊锡板，#5 页259 记锡防水，借铁块色泽表现。
    # 两端门下护边上翻为推定，避开西侧 Y82 原管口。
    s.box(-27,81,-6,27,81,5,'iron_block')
    for x in (-28,28):
        s.box(x,83,-1,x,84,1,'iron_block')
        for z in (-1,0,1):
            if (x,z)!=(-28,0): s.set(x,82,z,'iron_block')
    hai_tin_lining148(s)
    hai_landing183(s.at(36,0))
    # 后期人工提水。东楼内南侧收放一担，搁架、挂索及桶制从简推拟。
    # 正中三格门道不设物，旧轮与池水不动。
    # 资料6文件106页只记人力运桶上楼。支架不与桶腰横接，薄木支脚向担心收。
    # 仍占两格旧架位，不另设歇脚台或在三格池门内落柱。
    for z,face in ((3,'north'),(5,'south')):
        s.col(32,85,z,86,'spruce_trapdoor[open=true,facing='+face+']')
    s.box(32,87,2,32,87,6,'spruce_trapdoor[half=bottom,facing=north]')
    for z in (2,6):
        s.set(32,86,z,'chain[axis=y]')
        s.set(32,85,z,'barrel[facing=up]')
    for z in (-7,6):
        rail(s,-28,z,28,z,85)
    hai_garden(s)
    water_fronts(s)
    for k in PAIR: light(s,0,10*k,84,4)
    hai_east_lower(s.at(36,0))
    east=s.at(46,0,3)
    pump_carving(east)
    hai_east_seats185(s.at(36,0))
    hai_court_thresholds(s)
    hai_south_roundel(s)
    hai_south_beds(s)
    east.mark('海晏堂·东水车房',0,46)


def hai_south_beds(s):
    """海晏堂南庭。西圆地接输水廊南阶，东圆地外折上双梯前路。"""
    # 图47给出两端走向；十三幅转角斜缝与直铺相接。顺门外现有地面放样。
    # 以高池中心为原点，路西端略折合圆地，东端留开原有三处立柱。
    for z in range(10,28):
        line=-53-min(3,max(0,(z-16)//2))
        for i in range(-2,3):
            x=line+i
            s.set(x,68,z,(K if (i+z)%3 else T) if abs(i)==2 else G)
    for x in range(-54,-50):
        for z in range(24,27):
            s.set(x,68,z,G if z==25 else K)
    for z in range(6,42):
        for x in range(72,77):
            s.set(x,68,z,G if 73<=x<=75 else (K if (x+z)%3 else T))
    for x in range(66,77):
        for z in range(38,43):
            if z<40 and x>=73:
                continue
            s.set(x,68,z,'quartz_pillar[axis=x]' if z==40 else G if z in (39,41) else K)
    # 两处圆地与八角池之间，石带到池外散水为止。原池身、支泉与中间圆栏不改。
    for k in PAIR:
        for x in (46,47):
            for z in range(38,43):
                s.set(k*x,68,z,G if abs(z-40)<2 else K)
        t=s.at(56*k,40)
        # 第十三幅树根外为辐射铺地，近侧有花瓣形树穴。东端只露一角，按西端仿补。
        for x,z in sorted(oval(0,0,8)):
            if max(abs(x),abs(z))<=1:
                continue
            if t.get(x,69,z)==QT:
                t.set(x,69,z,A)
            if abs(x)==abs(z) or x*z==0:
                mat=G
            elif min(abs(x),abs(z))<=2:
                mat='quartz_pillar[axis='+('x' if abs(x)>abs(z) else 'z')+']'
            else:
                mat=K if (x+z)%3 else T
            t.set(x,68,z,mat)
        for x,z in ((0,5),(-4,2),(4,2)):
            for i,j in ((0,-1),(0,1),(-1,0),(1,0)):
                t.set(x+i,68,z+j,Q)
            t.set(x,68,z,'moss_block')
            t.set(x,69,z,'potted_azalea_bush')
        # 曲叶下垂，辅枝错开，不压四座方盆上端。枝条高度与树种推拟。
        leaf='oak_leaves[persistent=true]'
        for u,v in ((0,5),(2,4),(4,2),(5,0),(4,-2),(2,-4),(0,-5),
                    (-2,-4),(-4,-2),(-5,0),(-4,2),(-2,4)):
            top=next((y for y in range(74,83) if t.get(u,y,v)==leaf),None)
            if top is not None:
                t.col(u,72+(u+v)%3,v,top,leaf)
        for i in PAIR:
            for j in PAIR:
                p=t.at(6*i,5*j)
                # 盆下石座收腰，四面花心，三盘细枝上出顶球。原座中心不动。
                for x in PAIR:
                    for z in PAIR:
                        p.set(x,70,z,'smooth_quartz_stairs[facing='+('east' if x<0 else 'west')+']')
                p.col(0,76,0,78,'spruce_log')
                for x,z in ((0,-1),(0,1),(-1,0),(1,0)):
                    p.set(x,77,z,L)
                p.set(0,79,0,L)
    # 十三幅页底横列九株。按圆栏前第六株为中间参照，保留南墙和沿墙旧步线。
    for i in range(9):
        t=s.at((i-5)*13,57)
        t.col(0,69,0,77,'spruce_log')
        for y,r in ((72,2),(73,1),(74,2),(75,1),(76,2),(77,1),(78,1),(79,0)):
            for x,z in sorted(oval(0,0,r)):
                if (x or z) or y>77:
                    t.set(x,y,z,L)


def hai_south_roundel(s):
    # 海晏堂南面。两条纵路的铺石只到池边，不应覆写贴水的八角内帮。
    for k in PAIR:
        p=s.at(k*34,40)
        for z in range(-4,5):
            x=-k*(7 if abs(z)==4 else 8)
            if p.get(x,67,z)==K and p.get(x,68,z)==G and p.get(x,69,z)==QT:
                p.set(x,68,z,K)
            # 支路还向池内多压一列。只退回有原池底、上无托座的七格。
            if abs(z)<=3:
                u=-7*k
                if p.get(u,67,z)==H and p.get(u,68,z)==G and p.get(u,69,z) in (None,A):
                    p.set(u,68,z,W)
    # 十三幅中门前，直铺外的斜带一直收到下阶外的横排。与横路同高。
    for k in PAIR:
        for z in range(18,24):
            s.set(k*2,68,z,K if z%2 else T)
    for x in range(-2,3):
        s.set(x,68,17,'quartz_pillar[axis=x]')
    # 样094-4的圆栏两耳近根窄、末弧宽。外端两角随弧回收一格。
    # 沿原有半高石带收头，未将两耳解释为井梯。球顶及栏内的格面均保留。
    a=s.at(0,40)
    for k in PAIR:
        for j in PAIR:
            a.set(k*7,68,j*3,Q)
            a.set(k*7,69,j*3,'smooth_sandstone_slab')
    # 十三幅前弧下的一圈短缝与外围辐射铺地分开。用石纹换向，
    # 按两侧直路收住环带，未据纹数推算石材和层厚。
    outer=oval(0,0,12,10)
    for k in PAIR:
        for x in range(-7,8):
            z=(6,6,6,5,5,4,4,4)[abs(x)]
            a.set(x,68,k*z,'quartz_pillar[axis=z]' if abs(x)<4 else Q)
            if abs(x) in (3,4):
                a.set(x,68,k*(z+1),Q if abs(x)==3 else 'quartz_pillar[axis=z]')
        for z in range(-3,4):
            x=8 if abs(z)==3 else 9
            a.set(k*x,68,z,'quartz_pillar[axis=x]' if abs(z)<3 else Q)
        for x in range(-6,7):
            for z in range(7,10):
                if (x,z) not in outer:continue
                if abs(x)>4 and z==9:continue
                a.set(x,68,k*z,T if round(8*atan2(x,z))%2 else K)


def oculus(s,x,y,z,r=2):
    # 置于山花或高窗上方的圆光，外圈券石与内圈金属框
    for i in range(-r-1,r+2):
        for j in range(-r-1,r+2):
            d=hypot(i,j)
            if d<=r+.36:
                s.set(x+i,y+j,z,GL if i*j else 'dark_prismarine')
            elif d<=r+1.25:
                s.set(x+i,y+j,z,C if i*j==0 else Q)
    s.set(x,y,z,O)


def screen_window(s,x,y,z,r,h,arched=True):
    # 内收玻璃格扇；长窗中横棂和檐下券石
    for j in range(-r,r+1):
        top=h-round((1-sqrt(max(0,1-(j/r)**2)))*r) if arched else h
        s.col(x+j,y,z,y+top-1,'dark_prismarine' if r>=2 and j==0 else GL)
        s.col(x+j,y,z+1,y+top-1,A)
        s.set(x+j,y+top,z+1,C if j==0 else Q)
        for a in (2,h-3):
            if 1<=a<top: s.set(x+j,y+a,z,'dark_prismarine')
    for k in PAIR:
        s.col(x+k*(r+1),y,z+1,y+h-(r if arched else 0),K)
        s.set(x+k*(r+1),y+h-(r if arched else 0),z+1,C)
    s.box(x-r-1,y-1,z+1,x+r+1,y-1,z+1,Q)
    s.box(x-r,y-1,z+2,x+r,y-1,z+2,QT)


def hai_tank_bays(u,k):
    """十一、十三幅中七间。窗上六圆饰，门上独用扇光与卷额。"""
    # 台沿每一实板正对一个开间。八条分界下接壁柱，六内柱顶花，端头为接翼石角。
    piers=(-26,-19,-11,-4,4,11,19,26)
    for x in range(-26,27):
        pier=x in piers
        u.set(x,85,13,C if pier else S)
        u.set(x,86,13,J if pier else K)
        u.set(x,87,13,QT)
        if pier:
            if abs(x)!=26:
                u.set(x,87,13,Q)
                u.set(x,88,13,'sandstone_wall')
                u.set(x,89,13,'smooth_sandstone_slab')
                u.set(x,85,14,'chiseled_sandstone')
                u.set(x,86,14,C)
                u.set(x,87,14,QT)
                u.set(x,69,14,G)
                u.col(x,70,14,81,J)
                u.set(x,81,14,C)
                u.set(x,82,14,K)
                u.set(x,83,14,Q)
                u.set(x,84,14,K)
                # 柱头垂叶短，柱身下段素净。
                u.set(x,80,15,'smooth_sandstone_slab[type=top]')
                u.set(x,81,15,'smooth_quartz_stairs[facing='+('north' if k>0 else 'south')+']')
                u.set(x,82,15,'chiseled_sandstone')
        elif abs(x)<25:
            u.set(x,84,14,Q)
    for a,b in zip(piers,piers[1:]):
        for x in range(a+1,b):
            if abs(x)>24:continue
            d=min(x-a,b-x)
            # 侧卷向中央合。七板同式，通栏勾边，不把叶心当透栏。
            side='east' if (x*2<a+b)==(k>0) else 'west'
            if d==1:
                u.set(x,85,14,'smooth_sandstone_stairs[facing='+side+',half=top]')
                u.set(x,86,14,'smooth_sandstone_stairs[facing='+side+']')
            elif abs(2*x-a-b)<=1:
                u.set(x,85,14,'chiseled_sandstone')
                u.set(x,86,14,C)
            else:
                u.set(x,85,14,CAP)
                u.set(x,86,14,'cut_sandstone_slab[type=top]')
    # 三列八层。三玻璃色只分格心与边，不作清代着色证据。
    for x in (-22,-15,-7,7,15,22):
        u.box(x-2,69,13,x+2,82,14,S)
        u.box(x-2,69,14,x+2,69,14,G)
        u.box(x-2,70,14,x+2,70,14,Q)
        u.box(x-1,70,15,x+1,70,15,QT)
        for dx in (-1,0,1):
            u.col(x+dx,71,14,78,A)
            for y in range(71,79):
                m=GL if (y+dx)%2 else 'light_gray_stained_glass' if dx else 'glass'
                u.set(x+dx,y,13,m)
        for j in PAIR:
            side='east' if j*k<0 else 'west'
            back='west' if side=='east' else 'east'
            u.col(x+j*2,71,14,77,K)
            u.set(x+j*2,78,14,C)
            u.set(x+j*2,78,15,'smooth_quartz_stairs[half=top,facing='+side+']')
            u.set(x+j,79,15,'smooth_quartz_stairs[facing='+side+']')
            u.set(x+j,80,15,'smooth_sandstone_stairs[half=top,facing='+back+']')
            u.set(x+j,81,15,'smooth_quartz_stairs[facing='+side+']')
        u.box(x-1,79,14,x+1,79,14,Q)
        u.set(x,79,15,'chiseled_sandstone')
        # 刻本深色小圆心内有相向的双卷，不能按独立明窗或通亮灯眼处理。
        u.set(x,80,14,'dark_prismarine')
        u.set(x,80,15,'dark_prismarine_slab')
        u.set(x,81,14,C)
        u.set(x,81,15,Q)
        u.set(x,82,15,QT)
        u.box(x-2,83,14,x+2,83,14,Q)
    # 门仍可穿行，双扇收至边梃。下扇上直楣，扇光居中二分，顶为上翻的卷叶。
    u.box(-2,69,13,2,82,14,S)
    u.box(-1,69,13,1,75,14,A)
    for j in PAIR:
        side='east' if j*k<0 else 'west'
        u.col(2*j,69,14,75,D)
        for y in (70,73,75):u.set(2*j,y,14,'stripped_dark_oak_log')
        u.set(j*2,71,15,A)
        u.set(j*2,72,15,'stone_button[face=wall,facing='+('south' if k==1 else 'north')+']')
        u.col(3*j,69,15,75,J)
        u.set(3*j,75,15,C)
        u.set(3*j,76,15,'smooth_quartz_stairs[facing='+side+']')
        u.set(j,77,14,'light_gray_stained_glass')
        u.set(j,77,13,GL)
        u.set(j*2,77,15,'smooth_quartz_stairs[facing='+side+']')
        u.set(j*2,78,15,'smooth_sandstone_slab')
        u.set(j,78,15,'smooth_quartz_stairs[facing='+side+']')
        u.set(j,79,15,'smooth_sandstone_stairs[facing='+side+']')
    u.box(-2,76,14,2,76,14,'stripped_dark_oak_log[axis=x]')
    u.set(0,77,14,'stripped_dark_oak_log')
    u.set(0,78,14,D)
    u.set(0,78,15,C)
    u.set(0,79,15,'chiseled_sandstone')
    u.set(0,80,15,QT)
    u.box(-3,83,14,3,83,14,Q)
    u.path(0,15,0,26,1)


def water_fronts(s):
    # 图十一、十三的水车房上壁明显高于窗头。中七间退入，外端三间凸出。
    for k in PAIR:
        u=s.at(0,0,0 if k==1 else 2)
        hai_tank_bays(u,k)
        for x in (-29,29,-36,36,-43,43):
            z=13 if abs(x)<26 else 18
            door=abs(x) in (0,36)
            if x*k<-26:
                if door:u.path(x,z+2,x,26,1)
                continue
            u.box(x-2,69,z,x+2,82,z+1,S)
            if door:
                u.box(x-2,71,z+2,x+2,71,z+2,A)
                arch(u,x,69,z+1,2,9,A,Q,2)
                for j in PAIR:
                    u.col(x+j*2,69,z+1,76,D)
                    u.set(x+j*2,72,z+2,BR)
                u.box(x-1,77,z+1,x+1,77,z+1,D)
                u.set(x,78,z+1,GL)
                u.path(x,z+2,x,26,1)
            else:
                screen_window(u,x,71,z,1,7,False)
            oculus(u,x,80,z+1,1)
            for side in PAIR:
                u.set(x+side*2,78,z+1,C)
                u.set(x+side*2,82,z+1,C)
            u.box(x-2,83,z+1,x+2,83,z+1,Q)
            u.box(x-2,84,z+1,x+2,84,z+1,K)
            if x%2==0:
                urn(u,x,85,z+1)
        # 树阵中的两喷一井，横路及方砖支路
        u.path(-50,25,50,25,1)
        u.path(-50,54,50,54,1)
        for x in (-26,-13,13,26):
            u.path(x,25,x,54,1)
    hai_west_faces(s.at(-36,0))
    hai_court_paving(s)


def rear_gallery(s):
    # 第十一、十三幅对看：每面西两券作盆花，靠水楼一券有额与门阶。
    # 主楼背面是平栏，至门上才升向蓄水楼，不再把廊顶作低平明槽。
    g=s.at(0,-28,3)   # X 3948，Z 648，沿东西轴
    g.box(-17,68,-4,17,68,4,G)
    g.box(-17,78,-4,17,80,4,S)
    for k in PAIR:
        u=g.at(0,k*4,0 if k==1 else 2)
        u.box(-17,69,0,17,78,0,S)
        u.box(-17,69,0,17,69,0,K)
        # 两瓶券是实壁上的浅饰，东券另开门，门框与门槛沿旧位置。
        x=11*k
        # 画面门扇有两叶，开启角度、内侧一级回落依通行推拟。
        u.box(x-2,70,0,x+2,75,0,A)
        for j in PAIR:
            u.col(x+3*j,70,1,75,J)
            u.col(x+2*j,70,0,75,D)
            for y in (71,74):u.set(x+2*j,y,0,BR)
            u.set(x+j,76,1,Q)
        u.box(x-2,75,1,x+2,75,1,K)
        u.set(x,76,1,C)
        u.box(x-3,69,0,x+3,69,1,Q)
        front='north' if k>0 else 'south'
        back='south' if k>0 else 'north'
        u.box(x-3,69,2,x+3,69,2,'quartz_stairs[facing='+front+']')
        u.box(x-1,69,-1,x+1,69,-1,'quartz_stairs[facing='+back+']')
        u.box(x-3,68,2,x+3,68,5,G)
        u.box(-17,79,1,17,79,1,Q)
    # 接二层地坪与水楼高台。四格差在一券宽内作半格踏步。
    for x in range(-17,18):
        h=80+min(4,max(0,(x-6)//2))
        tread=8<=x<=15 and x%2==0
        if h>80:g.box(x,80,-4,x,h-1,4,K)
        g.box(x,h,-3,x,h,3,'quartz_stairs[facing=east]' if tread else Q)
        for k in PAIR:
            if not tread:g.set(x,h,3*k,G)
            g.set(x,h,4*k,Q)
    # 地面通两端，廊上经主楼背门至水楼西端上房。
    g.box(-18,69,-1,-15,75,1,A)
    g.box(16,69,-1,19,75,1,A)
    g.box(-18,80,-1,-15,80,1,Q)
    g.box(-18,81,-1,-15,86,1,A)
    for x in (-12,-2,8,15):
        light(g,x,0,78,2)
    # 图48的水道循当心间至大贝壳。实心方块表管身与承托，直径、标高和节箍未见定尺。
    # 西端借层间架设，向东在最后一券上方抬升至锡海下缘，保留内外两处水面原状。
    run=((36,82),(14,82),(14,81),(12,81),(12,80),(10,80),(10,79),
         (-46,79),(-46,78),(-47,78))
    for (x,h),(u,v) in zip(run,run[1:]):
        g.box(x,h,0,u,v,0,'waxed_weathered_cut_copper')
    for x,h in ((-42,79),(-31,79),(-17,79),(2,79),(19,82),(26,82),(33,82)):
        g.set(x,h,0,BR)
    for x in (21,26,31):
        # 水线在西端小楼下面接槽，露明段以吊箍贴在梁下。
        g.set(x,81,0,'waxed_exposed_cut_copper_slab[type=top]')
        for z in PAIR: g.col(x,82,z,83,BR)
    gallery_service(g)
    gallery_levels(g)


def gallery_levels(g):
    # 十一、十三幅。水楼在东。由台端折回向西，廊上阶、栏板及其下三券分层。
    # 管身标高仍为示意，保留原铜管、池壁和口门。七格步面与水线分开。
    for k in PAIR:
        a=k*4
        for x in range(8,16):
            h=80+(x-6)//2
            tread=x%2==0
            # 栏下通长托带在门上转升，踏段边线跟随半格踏步。
            if 8<=x<=15:
                g.set(x,h,3*k,'polished_diorite_stairs[facing=east]' if tread else G)
                g.set(x,h-1,a,Q)
                if h>=82:g.set(x,h-2,a,S)
    # 西上房内管身进墙和出墙各收一端。管顶标高和包砌均属模型推拟。
    for x in (18,35):
        for k in PAIR:
            g.set(x,82,k,G)
            g.set(x,83,k,Q)
            g.set(x,81,k,'polished_andesite_stairs[half=top,facing='+('south' if k>0 else 'north')+']')
        g.set(x,81,0,G)
        g.set(x,83,0,Q)
    # 图57及图228。西端池底过周廊。顶带向外叠出，西门额下仍可转南北。
    r=g.at(36,0)
    for x in range(1,7):
        for z in range(-6,6):
            if r.get(x,80,z) in (None,A):
                r.set(x,80,z,G if x in (2,6) or z in (-6,5) else 'andesite')
        if x<=3:r.set(x,79,0,G)
        for k in PAIR:
            if x<=3:
                for y,d in ((76,2),(77,2),(78,1),(79,1)):
                    if r.get(x,y,k*d) in (None,A):
                        r.set(x,y,k*d,'polished_diorite_stairs[half=top,facing='+('south' if k>0 else 'north')+']' if y in (76,78) else G)
            elif x==4:
                for d in range(2,6):
                    z=d if k==1 else -d-1
                    if r.get(x,79,z) in (None,A):r.set(x,79,z,K)
    # 夯层在西山面转到两侧。台心保留实土，水平分层借色差概括。
    for x in range(7,50):
        for z in (range(-8,8) if x==7 else (-8,7)):
            for y,m in ((69,'andesite'),(72,'mud_bricks'),(76,'light_gray_terracotta'),(78,'mud_bricks'),(80,'andesite')):
                if r.get(x,y,z)=='packed_mud':r.set(x,y,z,m)
    # 两侧周廊从水车房内门折行。贴台铺边和顶下短托均不占窄廊脚位。
    for k,z in ((-1,-8),(1,7)):
        for x in range(6,50):
            if r.get(x,68,z+k) in (D,'birch_planks'):
                r.set(x,68,z+k,G if (x-6)%6==0 else 'andesite')
            if x>=7 and r.get(x,79,z+k) in (None,A):
                r.set(x,79,z+k,'mud_brick_slab[type=top]')
        for x in (4,5,6):
            if r.get(x,68,z) in (D,'birch_planks'):r.set(x,68,z,G)
        # 西端转角照明，链上端接过廊顶带。位置按游戏辨路推拟。
        r.col(5,76,z-2*k,79,'chain[axis=y]')
        r.set(5,75,z-2*k,'lantern[hanging=true]')
    for z in range(-7,7):
        if r.get(6,68,z) in (D,'birch_planks'):r.set(6,68,z,'andesite')
        if not -6<=z<=5:continue
        if r.get(6,79,z) in (None,A):
            r.set(6,79,z,K)
        if r.get(6,78,z) in (None,A):
            r.set(6,78,z,'cut_sandstone_slab[type=top]')


def hai_west_trough(r):
    """资料152页223图2，未注明东西房。只在模型原西槽转译两壁、侧缺和端阶。"""
    # 端阶外的平石与槽底。西沿外保留原站和通行面。
    r.box(-5,66,-2,5,68,2,G)
    r.box(-4,66,-1,4,66,1,'polished_andesite')
    r.box(-4,67,-1,4,68,1,'cave_air')
    for y,x in ((67,3),(68,4)):
        r.box(x,y,-1,x,y,1,'polished_diorite_stairs[facing=east]')
    r.box(4,67,-1,4,67,1,G)
    for x in (5,6):
        r.box(x,68,-1,x,68,1,G)
    # 照片远壁可辨上下两道大石，顶面另压短料。短料不作贯穿壁身的花格。
    r.box(-4,67,-2,4,67,-2,'andesite')
    r.box(-4,68,-2,4,68,-2,S)
    # 152 文件223图2，远壁左起约四成处有上下相接的石缝。用同色系两段表现，
    # 不在墙上留缝洞。照片未标东西，沿用本槽的视向，位置取至整格。
    r.box(-4,67,-2,-1,67,-2,'polished_andesite')
    r.box(-4,68,-2,-1,68,-2,'white_terracotta')
    r.box(-5,68,-3,5,68,-3,'stone_bricks')
    # 图2内长按九格配准，短料到约8.25格处止。浅深分缝只取整格可辨者。
    r.set(-5,69,-2,'polished_diorite_slab')
    for x in range(-4,4):
        cap='smooth_stone_slab' if x in (-4,-2,1,3) else 'polished_andesite_slab'
        r.set(x,69,-2,cap)
    # 最后一格连端阶外平石，不让压顶横过转角。
    r.box(4,69,-2,5,69,-2,A)
    r.box(4,68,-2,5,68,-2,G)
    # 近壁缺口右侧长石无可辨横缝，连续浅面收至端石。两边留凹肩，不设闸门。
    r.box(-1,68,2,4,68,2,'white_concrete')
    r.set(5,68,2,G)
    for x in (-5,5):r.set(x,69,2,A)
    r.box(-4,67,2,-3,68,2,'cave_air')
    r.box(-4,66,2,-3,66,2,'polished_andesite')
    for x,side in ((-5,'west'),(-2,'east')):
        r.set(x,68,2,'smooth_quartz_stairs[facing='+side+']')
    # 近壁之外有低暗带，照中未见去向。只在两端之间落半格，遇柱础即收，
    # 无活动水，不往远处续沟，不从暗部猜定进出方向。
    r.box(-5,67,3,5,67,3,'polished_andesite')
    r.box(-5,68,3,5,68,3,'polished_deepslate_slab')
    r.box(-4,66,3,-3,66,3,G)
    # 口外与相邻暗带同收半格，不在两肩间另起向南的级。阴面止于槽外一列。
    r.box(-4,67,3,-3,67,3,'polished_deepslate')
    for z in (-3,3):
        for x in (-2,2):
            r.set(x,68,z,G)
    r.box(-5,68,4,5,68,4,'polished_andesite')


def gallery_arcade(g,k):
    """海晏堂十一、十三。北图从右向左、南图从左向右同为两座瓶饰、一门。"""
    z=5*k
    # 地至平栏脚十二格，通长石脚占约两格。到门阶才断开，券间小柱立在石脚上。
    for a,b in ((-16,7),(15,16)):
        g.box(a,69,z,b,69,z,G)
        g.box(a,70,z,b,70,z,K)
    for x in (-16,-5,5,16):
        g.col(x,71,z,79,J)
        # 壁柱通至檐带。起券的短托只在旁边的窄脚上。
        for h,m in ((71,C),(79,K)):
            g.set(x,h,z,m)
        for j in PAIR:
            if abs(x+j)<=16:
                g.set(x+j,71,z,'smooth_quartz_stairs[facing='+('west' if j>0 else 'east')+']')
    # 中两壁柱与左右外券间各留一格，券肩在此接平带。
    for x in (-6,6):
        g.set(x,77,z,'cut_sandstone_slab[type=top]')
        g.set(x,78,z,K)
    for c in (-11,0,11):
        # 贴壁小柱之间，各券两脚有短横托。边圈外高内低，卷叶悬在锁石下面。
        for j in PAIR:
            outward='east' if j>0 else 'west'
            inward='west' if j>0 else 'east'
            u=c+4*j
            # 两套图上窄脚都收在平座，外侧紧靠通高柱，门侧另有直框。
            g.col(u,71,4*k,76,Q)
            g.set(u,71,z,K)
            g.col(u,72,z,75,'sandstone_wall')
            g.set(u,76,z,'smooth_quartz_stairs[half=top,facing='+('north' if k>0 else 'south')+']')
            g.set(u,77,z,Q)
            g.set(u,78,z,K)
            g.set(c+3*j,77,z,'smooth_quartz_stairs[half=top,facing='+outward+']')
            g.set(c+3*j,78,z,Q)
            g.set(c+2*j,78,z,'smooth_quartz_stairs[half=top,facing='+outward+']')
            g.set(c+j,78,z,'smooth_quartz_slab[type=top]' if k>0 else 'smooth_sandstone_stairs[half=top,facing='+inward+']')
        # 两面各三处锁石。图上卷饰下沿高于瓶顶，东间另留门额山花。
        g.set(c,78,z,'cut_sandstone_slab[type=top]')
        g.set(c,79,z,C)
        g.set(c,79,6*k,QT)
        g.set(c,78,6*k,C)
        for j in PAIR:
            inner='west' if j>0 else 'east'
            outer='east' if j>0 else 'west'
            g.set(c+j,79,6*k,QT)
            g.set(c+j,78,6*k,'smooth_sandstone_stairs[half=top,facing='+inner+']')
            g.set(c+2*j,78,6*k,'smooth_quartz_stairs[half=top,facing='+outer+']')
            g.set(c+3*j,78,6*k,'smooth_quartz_stairs[facing='+inner+']')
            g.set(c+3*j,77,6*k,'smooth_quartz_stairs[half=top,facing='+outer+']')
            g.set(c+4*j,77,6*k,'smooth_quartz_stairs[facing='+inner+']')
            g.set(c+4*j,76,6*k,'cut_sandstone_slab[type=top]')
        if c==11:
            # 门上小山花与券顶留缝。
            for j in PAIR:
                side='west' if j>0 else 'east'
                g.set(c+2*j,76,z,'quartz_stairs[facing='+side+']')
                g.set(c+j,77,z,'quartz_stairs[facing='+side+']')
            g.set(c,77,z,C)
            continue
        # 版上瓶足齐石脚上皮，花口低于倒叶。交颈和反卷以半阶塑轮廓。
        for y,m in enumerate((C,'sandstone_wall',C,'chiseled_sandstone','sandstone_wall',C),71):
            g.set(c,y,z,m)
        for j in PAIR:
            inward='west' if j>0 else 'east'
            away='east' if j>0 else 'west'
            for y,m in ((71,'smooth_sandstone_stairs[facing='+inward+']'),
                        (72,'smooth_quartz_stairs[half=top,facing='+inward+']'),
                        (73,'smooth_quartz_stairs[facing='+away+']'),
                        (74,'smooth_quartz_stairs[half=top,facing='+inward+']'),
                        (75,'smooth_sandstone_stairs[half=top,facing='+inward+']'),
                        (76,'smooth_quartz_stairs[facing='+away+']')):
                g.set(c+j,y,z,m)
            g.set(c+2*j,76,z,'smooth_sandstone_stairs[half=top,facing='+inward+']')
    # 上檐的水平线脚贯过三券，到水楼西壁才止。门上另起斜压沿。
    g.box(-16,80,6*k,16,80,6*k,QT)
    g.box(-16,80,z,7,80,z,QT)
    for x in range(8,17):
        h=80+min(4,(x-6)//2)
        g.col(x,80,z,h-1,S)
        g.set(x,h,z,'smooth_quartz_stairs[facing=east]' if x%2==0 and x<16 else QT)


def gallery_service(g):
    # 乾隆六十年有三处合拆吸水铜管之记，槽与现有示意出水管各自独立。
    hai_west_trough(g.at(28,-7))
    # 供水廊西侧两券为交缠的瓶足，东券门楣上起三角小山花，参第十一、十三幅。
    for k in PAIR:
        gallery_arcade(g,k)
        # 十一、十三幅廊上横栏三档、升段两档。平段各取五根瓶柱，
        # 斜段为保留原四格差，合并为每档三根。望柱上的细器与廊下花瓶分开。
        for x in range(-16,18):
            h=80+min(4,max(0,(x-6)//2))
            z=4*k
            if x==17:
                g.set(x,h+1,z,C)
                g.set(x,h+2,z,Q)
                g.set(x,h+3,z,QT)
            elif x in (-16,-8,0,7,11,15):
                g.set(x,h+1,z,C)
                g.set(x,h+2,z,'chiseled_sandstone')
                g.set(x,h+3,z,Q)
                g.set(x,h+4,z,'sandstone_wall')
                g.set(x,h+5,z,CAP)
            else:
                # 两列瓶颈与栏身上下交错，避免细杆横向连成厚实墙。栏首齐平时离踏面二格半。
                if x in (-15,-9,-7,-1,6):
                    side='west' if x in (-15,-7) else 'east'
                    g.set(x,h+1,z,'smooth_quartz_stairs[facing='+side+']')
                    g.set(x,h+2,z,'smooth_quartz_stairs[half=top,facing='+side+']')
                else:
                    g.set(x,h+1,z,'diorite_wall' if x%2==0 else F)
                    g.set(x,h+2,z,F if x%2==0 else 'diorite_wall')
                g.set(x,h+3,z,'smooth_quartz_stairs[facing=east]' if x in (9,13) else QT)
    # 侧柱与上部横梁对位，梁间保留旧管与吊箍。支承细部及照明概括。
    for x in (-5,5):
        g.box(x,77,-3,x,77,3,'stripped_dark_oak_log[axis=z]')
        for j in PAIR:
            g.col(x,69,3*j,76,J)
            g.set(x,69,3*j,G)
            g.set(x,76,3*j,C)
            side='south' if j>0 else 'north'
            g.set(x,76,2*j,'smooth_quartz_stairs[half=top,facing='+side+']')
    for x in (21,26,31):
        for j in PAIR:
            g.set(x,83,2*j,'stripped_dark_oak_log[axis=z]')
            g.set(x,82,2*j,'dark_oak_stairs[half=top,facing='+('north' if j>0 else 'south')+']')


def hai_rooms(s):
    # 厅堂内以两厢分区，开间分隔、内楼梯的位置均属推演。
    s.box(-43,80,-9,43,80,8,'birch_planks')
    for j in PAIR:
        s.box(-42,80,7*j,42,80,7*j,D)
        s.box(42*j,80,-6,42*j,80,6,D)
    for y in (69,81):
        for k in PAIR:
            r=s.at(k*26,0)
            r.box(0,y,-8,0,y+9,8,'dark_oak_fence')
            r.box(0,y,-2,0,y+6,2,A)
            r.box(0,y+7,-2,0,y+7,2,K)
            r.box(0,y+8,-8,0,y+9,8,D)
            for j in PAIR:
                for v in (3,8):
                    r.col(0,y,j*v,y+8,D)
                    for h in (1,7):r.set(0,y+h,j*v,BR)
                r.set(0,y+6,2*j,K)
                r.set(0,y+6,j,'cut_sandstone_slab[type=top]')
            for x in (28,42):
                light(s,k*x,2,y+11,3)
            # 两端门间留出四扇通道。桌面上用透色玻璃和红玉色半砖略示餐具。
            t=s.at(k*36,6)
            t.box(-1,y+1,-1,1,y+1,1,'dark_oak_slab[type=top]')
            for j in PAIR:
                t.col(j,y,-1,y+1,D)
                t.col(j,y,1,y+1,D)
                t.set(j,y+2,0,'polished_granite_slab')
                t.set(0,y+2,j,'orange_stained_glass_pane')
            t.set(0,y+2,0,'flower_pot')
            # 天花内凹，柱间用木梁横接，挂灯只占中部。
            for x in (6,12,22,26,36):
                if y==69 and x==36:continue
                s.box(x*k,y+10,-8,x*k,y+10,8,'spruce_planks')
                for j in PAIR:
                    s.set(x*k,y+9,6*j,C)
                    s.set(x*k,y+9,7*j,BR)
            s.box(0,y+10,7,42*k,y+10,7,D)
            s.box(0,y+10,-7,42*k,y+10,-7,D)
            for x in (12,28):
                for v in (-6,6):
                    pillar(s,k*x,y,v,10)
                    s.set(k*x,y+2,v,K)
            # 展廊两处灯枝和滴珠，不横穿门扇。
            x=k*18
            light(s,x,0,y+11,4)
            for j in PAIR:
                for v in PAIR:
                    s.set(x+j,y+7,v,BR)
                    s.set(x+j,y+6,v,'glass_pane')
                    s.set(x+j,y+5,v,'end_rod[facing=down]')
        light(s,0,0,y+11,3)
        s.box(-40,y,-2,40,y,2,'red_carpet')
        s.box(-40,y,0,40,y,0,'yellow_carpet')
        for k in PAIR:
            for x in range(-38,39):
                s.set(x,y,2*k,'orange_carpet' if x%3 else 'yellow_carpet')
                if x%4==2:s.set(x,y,k,'white_carpet')
    # 两翼各一梯，梯面真实朝向上行侧，梯井留够人物转身。
    for k in PAIR:
        face='south' if k>0 else 'north'
        for i in range(12):
            x=k*(29+i)
            s.box(x,68+i,-6,x,68+i,-4,D)
            s.box(x,69+i,-6,x,69+i,-4,'birch_stairs[facing='+face+']')
            if i>=7:
                s.box(x,70+i,-6,x,84,-4,A)
            for v in (-7,-3):
                s.set(x,69+i,v,D)
                s.set(x,70+i,v,'dark_oak_fence')
                if i in (0,6,11):s.set(x,71+i,v,'dark_oak_slab')
        for v in (-7,-3):
            s.box(k*36,81,v,k*40,81,v,'dark_oak_fence')
        s.box(k*35,81,-6,k*35,81,-4,'dark_oak_fence')
        s.box(k*41,80,-6,k*43,80,-4,D)
        s.box(k*41,68,-6,k*43,68,-4,D)



def hai_furnishing(s):
    # 书载楠木金字横匾、两座、南楼下人物挂屏。具体挂点和器玩排序推拟。
    s.box(-4,88,-9,4,90,-9,D)
    for j in PAIR:
        s.set(3*j,89,-9,AU)
        s.set(4*j,89,-8,'waxed_cut_copper_slab')
        t=s.at(19*j,-6)
        t.box(-3,81,-1,3,81,1,D)
        t.box(-2,82,-1,2,85,-1,'stripped_dark_oak_log')
        t.box(-1,82,0,1,82,1,'yellow_carpet')
        t.set(0,85,0,AU)
        for k in PAIR:
            t.col(2*k,82,0,83,BR)
            t.set(2*k,82,1,D)
            t.set(2*k,85,0,'waxed_cut_copper_slab')
            t.set(4*k,81,0,D)
            t.set(4*k,82,0,'potted_blue_orchid')
        # 下层长几上陈瓷瓶，北间另置表盘
        t.box(-4,69,0,4,69,1,D)
        if j<0:
            t.col(0,70,0,73,'stripped_spruce_log')
            t.set(0,72,1,'chiseled_sandstone')
            t.set(0,73,1,'cut_sandstone_slab')
        for k in PAIR:
            t.set(3*k,70,0,'blue_glazed_terracotta')
            t.set(3*k,71,0,'diorite_wall')
            t.set(3*k,72,0,QT)
    x,z=s.pos(0,-8)
    s.b.plaque(x,89,z,'海晏堂',facing='west')
    s.box(15,70,-9,23,78,-9,'crimson_hyphae')
    # 深色木雕挂屏，卷发、领饰、长衣用三层木色表现
    for dy,row in enumerate(('..ccc..','..cfc..','...f...','.ccscc.','.dsfsd.','..dss..','..dsd..')):
        for dx,v in enumerate(row):
            if v!='.':
                s.set(16+dx,77-dy,-8,{'c':K,'s':D,'f':S,'d':'spruce_planks'}[v])
    # 卷152 文件页218所记紫檀挂屏。只刻人物与框线，衣饰和面貌无原样可摹。
    t=s.at(19,-9)
    for k in PAIR:
        t.col(4*k,70,1,78,'stripped_dark_oak_log')
        t.box(-3,74+4*k,1,3,74+4*k,1,D)
        for j in PAIR:
            t.set(4*k,74+4*j,2,'waxed_cut_copper_slab')
            t.set(k,76+j,2,'spruce_stairs[facing=east'+(',half=top' if j>0 else '')+']')
        t.set(k,74,2,'birch_stairs[facing=east,half=top]')
        t.set(2*k,73,2,'spruce_stairs[facing=east]')
        t.set(k,72,2,'dark_oak_slab[type=top]')
    t.set(0,76,2,'birch_button[face=wall,facing=west]')
    t.set(0,73,2,'polished_blackstone_button[face=wall,facing=west]')
    # 两座靠背留衬心，席前收边。厅中钟表只具立架和面盘，不能走时。
    for j in PAIR:
        t=s.at(19*j,-6)
        t.box(-1,83,-1,1,84,-1,'chiseled_sandstone')
        t.box(-1,86,-1,1,86,-1,'dark_oak_slab')
        for k in PAIR:
            t.set(2*k,84,0,'dark_oak_stairs[facing=east]')
            t.set(2*k,83,1,'dark_oak_slab')
            t.set(3*k,82,0,'dark_oak_slab')
            t.set(k,85,0,'dark_oak_slab[type=top]')
            if j<0:
                t.col(k,70,0,73,'dark_oak_log')
                t.set(k,73,1,'waxed_cut_copper_slab')
                t.set(k,72,1,K)
        if j<0:
            t.set(0,71,1,BR)
            t.set(0,72,2,'stone_button[face=wall,facing=west]')
            t.set(0,74,0,'cut_sandstone_slab')


def hai_close(s):
    # 152第218、570第153页，宝座上皮花象牙席两块。用两色浅毯取意。
    for k in PAIR:
        for i in range(-1,2):
            for d in (0,1):
                s.set(k*19+i,82,-6+d,'white_carpet' if (i+d)%2 else 'light_gray_carpet')
        # 两端阳台门内侧的玻璃吊灯，靠原灯座加珠串，门与楼梯净空不动。
        for x in (28,42):
            t=s.at(k*x,2)
            for j in PAIR:
                t.set(j,89,1,BR)
                t.set(j,89,-1,BR)
                for i in PAIR:
                    t.set(j,88,i,'light_blue_stained_glass_pane')
                    t.set(j,87,i,'end_rod[facing=down]')
            t.set(0,87,0,'yellow_stained_glass_pane')
    # 北间几上青金色瓷器仅借卷571第130页的器形，未定实物原位。
    a=s.at(-19,-6)
    a.set(3,70,0,'blue_glazed_terracotta')
    a.set(3,71,0,'lapis_block')
    a.set(3,72,0,'waxed_cut_copper_slab')
    a.set(2,71,0,'stone_button[face=wall,facing=north]')
    a.set(4,71,0,'stone_button[face=wall,facing=south]')
    # 水池西侧由第十幅所见放射铺面接入正中直路，现有嵌条与池缘保持。
    for x in range(-48,49):
        for z in range(39,66):
            if s.get(x,68,z) not in (G,K) or s.get(x,69,z) not in (None,A): continue
            if (x+z)%8==0 or (x-z)%8==0:
                s.set(x,68,z,T)
            elif abs(x) in (3,4) or z in (61,62):
                s.set(x,68,z,K)

    hai_forecourt_courses(s)
    for k in PAIR:
        hai_outer_shells(s,k)


def hai_outer_shells(s,k):
    # 588 展品17、图1与第十幅。只取外沿高座前一、后两组，遮处不补。
    # 沿扇形铺地转向。果顶较卷叶高半格，低卷脚收至地面，不作喷口。
    for u,v in ((26,65),(33,56),(35,50)):
        back='west' if v==65 else ('south' if k>0 else 'north')
        s.set(k*u,69,v,'quartz_stairs[facing='+back+',half=top]')
        s.set(k*u,70,v,CAP)
        for j in PAIR:
            if v==65:
                a,b=k*(u+j),v
                facing='north' if k*j>0 else 'south'
            else:
                a,b=k*u,v+j
                facing='east' if j>0 else 'west'
            s.set(a,69,b,'quartz_stairs[facing='+facing+']')
    for u,v in ((24,65),(28,65),(33,58),(33,54),(34,54),(34,53),(35,53),(35,52),(35,48)):
        s.set(k*u,69,v,QT)


def hai_forecourt_courses(s):
    # 第十幅下缘。直路两侧长缝从中向外斜出，短缝隔行错开。
    # 只换干铺上皮；两面凡靠池沿、石座或水路的格都留原样。
    def dry(u,v):
        return s.get(u,68,v) in (T,G,K) and s.get(u,69,v) in (None,A)

    for a in range(5,23):
        for v in range(63,77):
            if not all(s.get(k*a,68,v) in (G,T) for k in PAIR):continue
            if not all(dry(k*(a+i),v+j) for k in PAIR
                       for i in (-1,0,1) for j in (-1,0,1)):
                continue
            course,off=divmod(v-a,3)
            short=(v+a+5*(course%2))%10
            stone=T if not off or short<2 else G
            for k in PAIR:
                s.set(k*a,68,v,stone)


def haiyan(b):
    s=Site(b,*P(1044,450),1)
    floor(s,44,10,68)
    for y in (69,81):
        # 保留背面通廊门，西面移出通用墙组，消除多层实心窗背。
        facade(s.at(0,-10,2),44,y,12,11,(5,),S)
        for k in PAIR:
            s.box(k*44,y,-10,k*44,y+10,10,S)
        s.box(-44,y+11,-10,44,y+11,10,Q)
    hai_roof(s)
    hai_front(s)
    hai_relief(s)
    hai_rooms(s)
    hai_furnishing(s)
    hai_clock(s)
    for k in PAIR:hai_wing(s,k)
    hai_close(s)
    water_house(b)
    rear_gallery(s)
    hai_link_front(s)
    hai_terrace_batter(Site(b,*P(1067,450)))
    hai_inner_returns(Site(b,*P(1067,450)))


def hai_inner_returns(s):
    """海晏堂锡海两端。图57折进，故宫611、612东翼短面一格实栏，下见圆饰与长框。"""
    for d in PAIR:
        x,h=26*d,25*d
        back='east' if d>0 else 'west'
        for k in PAIR:
            # 翼面外出五格。两柱间留素心，窗棂不可数，不延用大开间通透玻璃。
            # 西翼仅辨折线，柱间纹样参东翼。上下均止于转角，不占周廊踏面。
            s.box(x,71,14*k,x,82,17*k,S)
            for z in (14*k,18*k):
                s.set(h,69,z,G)
                s.set(h,70,z,C)
                s.col(h,71,z,80,J)
                s.set(h,81,z,'chiseled_sandstone')
                s.set(h,82,z,C)
            for z in (15*k,17*k):
                s.col(h,71,z,77,K)
                s.set(h,78,z,C)
                s.set(h,79,z,Q)
                s.set(h,80,z,'smooth_quartz_stairs[half=top,facing='+back+']')
                s.set(h,81,z,'smooth_quartz_stairs[facing='+back+']')
                s.set(h,82,z,S)
            mid=16*k
            s.set(h,71,mid,'smooth_quartz_stairs[facing='+back+']')
            s.col(h,72,mid,77,A)
            s.set(h,78,mid,'smooth_quartz_stairs[half=top,facing='+back+']')
            s.set(h,79,mid,'chiseled_sandstone')
            s.set(h,80,mid,'dark_prismarine')
            s.set(h,81,mid,C)
            s.set(h,82,mid,K)
            # 檐口从七间端柱转至三间前脸。东端原角柱在外一格，留原顶饰。
            for n in range(14,19):
                z=n*k
                s.set(h,83,z,K)
                s.set(h,84,z,Q)
                s.set(x,85,z,C if n==18 else S)
                s.set(x,86,z,J if n==18 else K)
                s.set(x,87,z,Q if n==18 and d<0 else QT)
                if n in (15,17):
                    side='south' if (n==15)==(k>0) else 'north'
                    s.set(h,85,z,'smooth_sandstone_stairs[half=top,facing='+side+']')
                    s.set(h,86,z,'smooth_sandstone_stairs[facing='+side+']')
                elif n==16:
                    s.set(h,85,z,'chiseled_sandstone')
                    s.set(h,86,z,C)

    # 东房西内壁两条竖凹原直露锡底。参西房同位压顶补齐两肩，门心三格留原净高。
    for z,m in ((-5,'andesite'),(5,G)):
        if s.get(27,80,z) in (None,A) and s.get(27,81,z)=='iron_block':
            s.set(27,80,z,m)

    # 套用东侧廊口已用的薄饰。只收木门框上通用整格金块，不作水工开关。
    for x,y,w,dx in ((-48,71,3,1),(-28,71,2,1),(-24,71,3,-1),(28,71,2,-1),(27,87,2,1)):
        for z in (-w,w):
            if s.get(x,y,z)==AU and s.get(x+dx,y,z)==D:
                side='west' if dx>0 else 'east'
                s.set(x,y,z,'stone_button[face=wall,facing='+side+']')


def hai_terrace_batter(s):
    """003 图56、576 图70、152 文件222及574第3576、3588秒。夯台上宽下窄，出挑分级转角。"""
    # 遗址影像只取轮廓。方格压成两次收分，初挑用倒阶过渡。台趾、四面门与池底不动。
    def course(x,z,y0,face):
        for y in range(y0,81):
            prev=s.get(x,y,z)
            if prev not in (None,A,'mud_brick_slab[type=top]'):
                continue
            if y==y0:
                m='mud_brick_stairs[half=top,facing='+face+']'
            elif y in (76,80):
                m='light_gray_terracotta' if y==76 else 'andesite'
            else:
                m='mud_bricks' if y==78 else 'packed_mud'
            s.set(x,y,z,m)

    for d,h in ((1,73),(2,77)):
        for x in range(-21-d,21+d):
            # 门心灯盏和两端原叠托各自留口，外道在角上回折。
            if d==2 and abs(x)<=2:
                continue
            course(x,-8-d,h,'south')
            course(x,7+d,h,'north')
        for z in range(-7-d,7+d):
            if d==2 and -7<=z<=6:
                continue
            course(-21-d,z,h,'east')
            course(20+d,z,h,'west')



def hai_link_front(s):
    """十一北面、十三南面相对读。短廊正对楼后东檐中门，三框与西面正楼另作。"""
    t=s.at(0,-10,3)   # 以正楼东墙中线为零，局部 x 向东，z 向南。
    # 门两侧到高窗、窗外到尽端各一束。分四节的壁柱衬在瓶饰以下，
    # 保留门扇后界、原窗棂、廊上两侧栏的端柱与栏顶。
    for k in PAIR:
        for p in (4,12):
            for j in (-1,0,1):
                z=p*k+j
                for h in range(82,92):
                    if p==4 and h<86:continue
                    if h in (82,85,88,91):
                        t.set(1,h,z,C)
                        t.set(2,h,z,'smooth_quartz_slab[type=top]' if j else 'quartz_stairs[facing=west,half=top]')
                    else:
                        t.set(1,h,z,J if j else K)
                        if j==0:t.set(2,h,z,'sandstone_wall')
        # 两高窗的直楣上是短三角山花，中央门楣另起卷花。
        c=k*8
        for j in PAIR:
            inward='south' if j<0 else 'north'
            t.set(2,89,c+2*j,Q)
            t.set(2,89,c+j,K)
            t.set(2,90,c+2*j,'smooth_quartz_stairs[facing='+inward+']')
            t.set(2,90,c+j,C)
            t.set(2,91,c+j,'quartz_stairs[facing='+inward+']')
        t.set(2,91,c,Q)
        t.set(2,89,k*2,'smooth_sandstone_stairs[facing='+('south' if k<0 else 'north')+']')
        t.set(2,90,k,'smooth_quartz_stairs[facing='+('north' if k<0 else 'south')+']')
    t.set(2,90,0,C)
    t.set(2,91,0,'chiseled_sandstone')
    # 只替换中段出檐的两行坡瓦。正墙上皮及里坡不断。
    t.box(2,92,-13,3,92,13,Q)
    t.box(2,93,-13,3,94,13,S)
    t.box(2,95,-13,4,95,13,Q)
    for z in range(-13,14):
        t.set(4,92,z,'smooth_quartz_slab[type=top]')
        # 北图正带可数十四托，近端转面另计，不挪上方四瓶的分界。
        if z%2:
            t.set(4,93,z,'smooth_sandstone_stairs[half=top,facing=west]')
            t.set(4,94,z,C)
    # 三个框心只有中缝可辨，做退进的浅面，不开通风孔。边框向外叠一层。
    for z in (-8,0,8):
        t.box(3,96,z-3,3,98,z+3,K)
        t.box(3,96,z-2,3,97,z+2,G)
        t.box(3,98,z-1,3,98,z+1,G)
        t.box(3,99,z-1,3,99,z+1,Q)
        t.set(4,96,z,'quartz_stairs[facing=west]')
        t.col(4,97,z,98,'sandstone_wall')
        for j in PAIR:
            inward='south' if j<0 else 'north'
            outward='north' if j<0 else 'south'
            t.set(4,96,z+j,QT)
            t.set(4,96,z+2*j,'quartz_stairs[facing='+outward+']')
            t.set(4,97,z+3*j,C)
            t.set(4,98,z+3*j,'smooth_quartz_slab')
            t.set(3,99,z+2*j,'smooth_sandstone_stairs[facing='+inward+']')
            t.set(4,98,z+2*j,'quartz_stairs[facing='+inward+']')
            t.set(4,99,z+j,'smooth_quartz_stairs[facing='+inward+']')
            t.set(3,100,z+j,'smooth_sandstone_slab')
        t.set(4,99,z,C)
        t.set(3,100,z,C)
        t.set(3,101,z,QT)
    for z in (-12,-4,4,12):
        t.col(3,96,z,98,J)
        t.set(4,96,z,K)
        t.set(4,97,z,'chiseled_sandstone')
        t.set(4,98,z,'smooth_quartz_stairs[facing=west,half=top]')
        t.set(3,99,z,'diorite_wall')
        t.set(3,100,z,C)
        t.set(3,101,z,'sandstone_wall')
        t.set(3,102,z,CAP)
    # 东券两面皆有双扇，图上合拢。折向内侧以留原三格门路，花板和木色概括。
    g=t.at(29,0)
    for k in PAIR:
        for j in PAIR:
            face='east' if j<0 else 'west'
            for y in range(70,75):
                for d in (2,3):
                    wood='spruce' if y in (71,73) else 'dark_oak'
                    g.set(2*j,y,d*k,wood+'_trapdoor[open=true,facing='+face+']')


def yuan_front(s):
    """第十四幅与卷五图232。三重檐庑殿，主顶出短脊与斜脊，殿内仅一层。"""
    s.box(-14,87,-13,14,87,13,K)
    # 第一重瓦面压在花柱上，腰檐在上面另挑一层。中坡以铜金错缝示鱼鳞。
    for y,w,d in ((87,15,14),(88,14,13),(89,13,12),
                  (90,13,12),(91,12,11),(92,11,10),(93,10,9),(94,9,8)):
        for k in PAIR:
            s.box(-w,y-1,k*d,w,y,k*d,Q if y==87 else R)
            s.box(k*w,y-1,-d,k*w,y,d,Q if y==87 else R)
            if 91<=y<=93:
                for x in range(1-w,w):
                    s.set(x,y,k*d,'waxed_cut_copper_slab' if (x+y)%2 else Y)
                for z in range(1-d,d):
                    s.set(k*w,y,z,'waxed_cut_copper_slab' if (z+y)%2 else Y)
            if y in (87,90):
                for j in PAIR:
                    s.set(j*w,y,k*d,K)
                    s.set(j*w,y+1,k*d,'smooth_sandstone_slab')
    # 第十四幅以梢间窗心修正退距。上檐在门槛上约二十格，主脊上再叠五格宝顶。
    s.box(-10,94,-9,10,94,9,K)
    for i in range(9):
        h=95+round(8*(i/8)**1.18)
        w,d=10-i,9-i
        for k in PAIR:
            s.box(-w,h-1,k*d,w,h,k*d,R)
            s.box(k*w,h-1,-d,k*w,h,d,R)
            # 图十四主顶的顺坡瓦垄。每隔两格起半格，表示筒瓦与板瓦的高差。
            for q in range(2-w,w-1):
                if q%2==0:s.set(q,h+1,k*d,'red_nether_brick_slab')
            for q in range(2-d,d-1):
                if q%2==0:s.set(k*w,h+1,q,'red_nether_brick_slab')
            for j in PAIR:
                s.col(k*w,h,j*d,h+1,K if i<2 else BR)
                if i==0:s.set(k*w,h+2,j*d,CAP)
    s.box(-2,103,-1,2,103,1,K)
    s.box(-2,104,-1,2,104,1,'waxed_cut_copper')
    s.box(-1,105,-1,1,107,1,Y)
    for k in PAIR:
        s.set(k,106,0,H)
        s.set(k,106,1,T)
        s.set(k*2,105,0,'waxed_cut_copper_slab')
        s.set(k,107,1,BR)
        s.set(k,108,0,CAP)
    s.set(0,106,1,BR)
    s.set(0,108,0,AU)
    # 奥尔默照片的圆光花心在独立花柱间挑高的女儿墙上，下半为花板。
    for x in range(-7,8):
        a=abs(x)
        h=93+round(sqrt(9-a*a)) if a<=3 else 87+(7-a)**2//3
        s.box(x,87,12,x,h,14,S)
        s.set(x,h,15,C if a in (0,4,7) else Q)
        s.set(x,h+1,15,QT)
        if 4<=a<=7:
            s.col(x,87,15,h,K)
            s.set(x,h,16,C)
    for k in PAIR:
        s.col(k*3,87,15,93,J)
        s.set(k*3,92,16,C)
        s.set(k*2,88,15,C)
        s.set(k*2,90,15,C)
        s.set(k,89,16,'quartz_stairs[facing=north]')
        s.set(k*6,88,16,CAP)
        s.set(k*7,87,16,C)
        s.set(k*7,87,17,'stone_button[face=wall,facing=south]')
    s.box(-1,88,15,1,90,15,K)
    s.col(0,88,16,90,C)
    # 圆光与下方花板分开，外环直径五格，花心以浅色石材镂瓣。
    for x in range(-2,3):
        for j in range(-2,3):
            r=hypot(x,j)
            if r<1.5:
                s.set(x,93+j,15,G if x*j else K)
            elif r<=2.3:
                s.set(x,93+j,15,Q)
                s.set(x,93+j,16,C if x*j==0 else T)
    for k in PAIR:
        s.set(k*3,93,16,J)
        s.set(k*2,89,16,K)
        s.set(k,88,16,'sandstone_wall')
    s.set(0,93,15,C)
    s.set(0,93,16,'stone_button[face=wall,facing=south]')
    s.set(0,96,15,C)
    s.set(0,97,15,CAP)
    # 进深分隔及天棚的内柱。
    for x in (-12,12):s.col(x,75,-5,86,D)
    s.box(-12,85,-5,12,86,-5,D)


def yuan_flank(a):
    """梢间。长坡前部立方亭，短栏、圆纹和攒尖小顶均低于中央宝顶。"""
    a.box(-6,75,-17,6,86,17,S)
    a.box(-5,75,-16,5,86,16,A)
    a.box(-7,86,-18,7,87,18,K)
    a.box(-7,87,-18,7,87,18,Q)
    for d in range(7):
        w=7-d
        y=88+d//2
        a.box(-w,y-1,-18+d,w,y,18-d,R)
        for k in PAIR:
            for j in PAIR:a.set(k*w,y,j*(18-d),BR)
    a.box(0,91,-12,0,91,12,K)
    for j in PAIR:
        a.box(-6,87,j*18,6,87,j*18,K)
        a.box(7*j,87,-18,7*j,87,18,K)
        a.box(-6,88,j*17,6,88,j*17,S)
    # 小亭的圆面在图中有花瓣，不据此安装可走时的钟。
    t=a.at(0,11)
    t.box(-3,89,-3,3,89,3,K)
    t.box(-2,90,-2,2,94,2,S)
    for j in range(4):
        u=t.at(0,0,j)
        # 铜版十四梢间方亭的栏板从角柱连续接到另一端。七个细栏形压入五格。
        for x in range(-2,3):
            u.set(x,90,3,'diorite_wall')
        for x in (-1,0,1):
            for y in (-1,0,1):
                u.set(x,92+y,2,GL if not x*y else Q)
        u.set(0,92,2,BR)
        for k in PAIR:
            u.col(k*2,90,2,94,J)
            u.set(k*3,90,3,C)
            u.set(k*3,91,3,QT)
        u.box(-3,94,3,3,94,3,K)
    for i in range(4):
        w=3-i
        h=95+i
        t.box(-w,h-1,-w,w,h,w,R)
        for j in PAIR:
            for k in PAIR:
                t.set(k*w,h,j*w,BR)
                if not i:t.set(k*w,h+1,j*w,CAP)
    t.set(0,98,0,K)
    t.set(0,99,0,BR)
    t.set(0,100,0,CAP)
    for x in PAIR:
        for z in PAIR:
            for i in (4,5):
                a.col(x*i,75,z*18,86,J if i==5 else K)
                for y in (76,85,86):a.set(x*i,y,z*18,C)
            for y in (81,83,84):
                a.set(x*5,y,z*19,C if y==84 else CAP)
            a.col(x*5,88,z*17,89,C)
            a.set(x*5,90,z*17,CAP)



def yuan_spouts(s):
    # 《圆明园的故事》文件页 226。十四图所见梢间正檐各二、内侧各一。
    # 背檐和外侧按开间分水。铜口只表现无雨时的形态。
    def head(t):
        back=('north','east','south','west')[t.i]
        out=('south','west','north','east')[t.i]
        t.set(0,87,-1,K)
        t.set(0,87,0,BR)
        t.set(0,87,1,'waxed_weathered_copper')
        for j in PAIR:
            t.set(j,87,1,f'waxed_exposed_cut_copper_stairs[facing={back},half=top]')
        t.set(0,86,1,f'waxed_weathered_cut_copper_stairs[facing={out},half=top]')
        t.set(0,86,2,BR)
        t.set(0,87,2,'waxed_exposed_cut_copper_slab')
        t.set(0,86,3,f'polished_blackstone_button[face=wall,facing={out}]')
    for k in PAIR:
        a=s.at(20*k,5)
        for x in (-5,5):
            head(a.at(x,19))
            head(a.at(x,-19,2))
        head(a.at(-8*k,14,1 if k==1 else 3))
        for z in (-17,-10,-3,4,11,17):
            head(a.at(8*k,z,3 if k==1 else 1))
        head(s.at(6*k,-14,2))


def yuan_carving(s,k):
    # 奥尔默照片与图十四。高花柱不贴门壁，串珠和卷叶沿柱前落下。
    x=k*6
    s.box(x-1,75,14,x+1,76,16,K)
    # 正面柱间有第二道浅壁柱。按图74门膀内侧投影取五格，束叶柱仍前立六格处。
    # 壁柱在门墙面内起浅色柱身，柱头、脚收在墙面。花柱背后留出一格阴缝。
    s.col(x,77,14,84,A)
    s.col(5*k,77,13,83,J)
    s.set(5*k,76,13,C)
    s.set(5*k,84,13,C)
    s.set(5*k,85,13,Q)
    s.col(x,77,15,86,J)
    for h in (77,81,85):
        s.set(x,h,15,C)
        s.set(x,h,16,T)
        for j in PAIR:
            s.set(x+j,h,15,'quartz_stairs[facing='+('east' if j<0 else 'west')+',half=top]')
            s.set(x+j,h,16,'smooth_quartz_slab[type=top]')
        if h!=77:
            s.set(x,h-1,16,C)
            s.set(x,h-2,16,'diorite_wall')
            s.set(x,h-3,16,'smooth_quartz_slab[type=top]')
    s.box(x-1,86,14,x+1,86,16,K)
    s.box(x-1,87,14,x+1,87,16,Q)
    # 图234。正面有两组扎束下垂的石叶。仅在原披叶之下收窄两侧，保留柱后空缝。
    for h in (79,83):
        for j in PAIR:
            s.set(x+j,h,15,'diorite_wall')
            s.set(x+j,h+2,16,'quartz_stairs[half=top,facing='+('east' if j<0 else 'west')+']')
    # 十四图一对前蹲、鬃毛环面的西式石狮。座、收腰、坐臀、双爪与短吻。
    a=s.at(x,19)
    a.box(-1,75,-2,1,75,2,G)
    a.box(-1,76,-1,1,76,1,K)
    a.box(-1,77,-2,1,77,2,C)
    a.box(-1,78,-1,1,78,0,T)
    a.box(0,78,-1,0,80,1,Q)
    for j in PAIR:
        a.set(j,78,1,Q)
        a.set(j,78,2,QT)
        a.set(j,79,-1,'quartz_stairs[facing=south]')
        a.set(j,79,1,T)
        a.set(j,80,1,C)
        a.set(j,80,2,'stone_button[face=wall,facing=south]')
        a.set(j,81,1,QT)
    a.set(0,81,1,T)
    a.set(0,80,2,'polished_diorite_slab')
    a.set(0,79,2,'smooth_quartz_slab[type=top]')
    a.set(0,80,0,T)


def yuan_glazing(s):
    # 图74上式，梢间南北端和南端折面各一槽。外墙两组宽窗各分两槽，再接一槽。
    # 152册225页的槽数可核，分槽是推拟，小方玻璃合格表示。
    def lattice(t,r,twins=False):
        t.box(-r-1,75,0,r+1,85,1,S)
        t.box(-r,76,1,r,76,1,K)
        t.box(-r,76,2,r,76,2,QT)
        t.set(0,75,1,C)
        for j in range(-r,r+1):
            h=84-(abs(j)==r)
            for y in range(77,h+1):
                m=GL if (y+j)%2 else 'light_gray_stained_glass'
                if y==81 or (not j and r>1):m='dark_prismarine'
                if not j and twins:m=J
                t.set(j,y,0,m)
                t.set(j,y,1,K if not j and twins else A)
            t.set(j,h+1,1,C if not j else Q)
        for k in PAIR:
            t.col(k*(r+1),77,1,82,J)
            t.set(k*(r+1),83,1,C)
            t.set(k*r,84,2,K)
            t.set(k,85,2,C)
        t.set(0,85,2,Q)
    def shell(t):
        # 喜仁龙旧照所见下实上扇的盲龛，左右挂花。具体墙段未定。
        t.box(-3,75,1,3,85,1,'bricks')
        t.box(-1,76,1,1,83,1,T)
        t.box(-1,76,2,1,76,2,K)
        t.set(0,75,2,C)
        for j in PAIR:
            t.col(3*j,75,2,85,J)
            for h in (76,83,85):t.set(j*3,h,2,C)
            t.set(j*3,82,3,C)
            t.set(j*3,81,3,'diorite_wall')
            t.set(j*3,80,3,'smooth_quartz_slab[type=top]')
            t.col(j*2,77,2,82,Q)
            t.set(j*2,82,2,C)
            t.set(j,83,2,K)
            t.set(j,84,2,Q)
            t.set(j,82,1,C)
        t.set(0,85,2,C)
        t.set(0,84,2,K)
        t.set(0,83,1,J)
        t.set(0,82,2,C)
        t.set(0,81,2,'diorite_wall')
        t.set(0,80,2,'smooth_quartz_slab[type=top]')
    for k in PAIR:
        a=s.at(20*k,5)
        lattice(a.at(0,17),2)
        lattice(a.at(0,-17,2),2)
        lattice(a.at(-6*k,13,1 if k==1 else 3),1)
        wallside=3 if k==1 else 1
        for z in (-7,-1):
            lattice(a.at(6*k,z,wallside),2,True)
        lattice(a.at(6*k,13,wallside),1)
        for z in (-14,6):shell(a.at(6*k,z,wallside))
    # 南三券有铜门。北面门窗的分扇按地样宽度推拟。
    for flip in (0,2):
        t=s.at(0,0,flip)
        t.box(-13,75,12,13,86,13,S)
        t.box(-13,75,13,13,76,13,K)
        t.box(-13,86,14,13,86,14,Q)
        for x in (-9,0,9):
            u=t.at(x,12)
            u.box(-1,75,0,1,81,1,A)
            u.box(-2,82,0,2,82,0,BR if not flip else D)
            u.box(-2,82,1,2,82,1,K)
            for j in range(-2,3):
                h=84-(abs(j)==2)
                u.col(j,83,0,h,GL if j else BR)
                u.col(j,83,1,h,A)
                u.set(j,h+1,1,C if not j else Q)
                u.set(j,h+1,2,K if j else C)
            for k in PAIR:
                u.col(3*k,75,2,83,J)
                u.set(3*k,76,2,K)
                u.set(3*k,83,2,C)
                u.set(3*k,84,2,Q)
                u.set(2*k,85,2,C)
                # 图74上式。六处门口内放外收，外宽三格，内宽五格。扇向两侧收起。
                u.col(2*k,75,0,80,A)
                u.col(3*k,75,0,81,K)
                u.set(3*k,75,0,G)
                face='east' if (k>0)==(not flip) else 'west'
                u.set(2*k,81,0,'smooth_quartz_stairs[half=top,facing='+face+']')
                # 图十四画的是南面合扇。
                # 中券通身铜纹板和上下两圆饰，次券每扇下约三分之一为纹板，上为方玻璃。
                if flip:
                    u.col(2*k,75,1,81,D)
                    for h in (77,78,80):
                        u.set(2*k,h,1,GL)
                    u.set(2*k,76,1,K)
                    u.set(2*k,79,2,'stone_button[face=wall,facing=north]')
                else:
                    u.col(2*k,75,1,81,'waxed_cut_copper')
                    if x:
                        for h in (77,78,80,81):
                            u.set(2*k,h,1,'light_gray_stained_glass' if h%2 else GL)
                        u.set(2*k,79,1,BR)
                        u.set(2*k,76,2,'stone_button[face=wall,facing=south]')
                    else:
                        for h in (76,80):
                            u.set(2*k,h,1,'waxed_exposed_cut_copper')
                        for h in (78,79):
                            u.set(2*k,h,2,'polished_blackstone_button[face=wall,facing=south]')
                        u.set(2*k,77,2,'waxed_cut_copper_slab[type=top]')
                        u.set(2*k,80,2,'waxed_cut_copper_slab')

                    u.set(k,85,3,C)
                    u.set(0,86,3,K)
                    u.set(0,85,3,Q)


def yuan_pictures(s):
    # 题据乾隆四十六年闰五月殿内匾。居中悬于北屏的具体位置为推拟。
    s.box(-3,81,-5,3,85,-5,BR)
    s.box(-2,82,-5,2,84,-5,GL)
    s.set(0,83,-5,'dark_prismarine')
    s.box(-1,86,-5,1,86,-5,Y)
    s.set(0,86,-5,AU)
    for k in PAIR:
        s.set(2*k,85,-5,AU)
        s.set(3*k,83,-5,AU)
        s.set(3*k,83,-4,'cut_sandstone_slab')
        s.set(4*k,83,-5,BR)
        s.set(4*k,82,-5,AU)
        s.col(4*k,77,-5,81,'red_terracotta')
        s.set(4*k,76,-5,AU)
        s.col(2*k,82,-6,84,O)
    x,z=s.pos(0,-4)
    s.b.plaque(x,83,z,'遠瀛觀',facing='south')

    # 通景题材有载，构图未详。沿内隔墙绘远阁、湖山，券门之间接近景人物。
    paint={'a':'light_blue_terracotta', 'c':T, 'm':'cyan_terracotta',
           'b':'blue_terracotta', 'g':'green_terracotta', 't':'dark_prismarine',
           's':S, 'd':D, 'r':'red_terracotta', 'k':K,
           'f':'white_terracotta', 'o':'orange_terracotta', 'w':H}
    landscapes=(
        ('aacccaaaaaaaaccaaaaaa',
         'acccaaaaamaaaaccaaraa',
         'aaaaaaammmmmaaaarrsrr',
         'agmaammmmbbmmaagsssss',
         'gggggmmmbbbmmgggsdsds',
         'tdttttwwwwwwwwwtttttt'),
        ('aaaaaccccaaaaaaaccaac',
         'aaraaaaacaamaaaaacaaa',
         'arrraaaammmbbmaaaaaag',
         'rsssrammmmbbbmmagaagg',
         'ssdssggmmbbbmmmgggggt',
         'tttttttwwwwwwwtttttdt'))
    people=(
        ('wwdddww','wwwfcww','wwcrrcw','tkfrrof','ksdrrks','ssdsdss','sddsdks'),
        ('wwcccww','wwfccww','kfcbcck','sgbbbfk','kbbbbbs','sbbbbbk','skddkss'))
    # 翼间的内墙和两道隔扇上部接绘拱桥、云树和楼阁。
    views=(
        ('ccaaaaccaaaaaaccaaaaa',
         'aaaaaaagaaacaaaagacca',
         'aaagaagggaaaaaagggamm',
         'aaggggtdtskkkkktdttmm',
         'gggtkskskswwwwskksskt',
         'ttwwwswwswwwwwwswwsww'),
        ('aaacccaaaacaacccaaaaa',
         'ggaaaaaaaaraaaaacccag',
         'gtggmaaaarrraaaaaamgg',
         'gdggmmrrsssrrrammggtg',
         'ttktggsdsdsdsdsggkkdt',
         'kkskkssksksksskkskkks'))
    lunettes=(
        ('aaaacacca','aagaaarra','agggarsrr','mgdgsssds','ttdtkkkks','wwwwwwwww'),
        ('accaaaaaa','aaaamacca','aammbbmaa','gmmmbbmmg','gggmggggt','tdtwwwwdt'))
    def draw(t,y,rows,mirror=False):
        for i,row in enumerate(rows):
            for j,p in enumerate(row[::-1] if mirror else row):
                t.set(j-len(row)//2,y-i,0,paint[p])
    for side,k in enumerate(PAIR):
        for offset,direction,scene in ((13,k,landscapes[side]),(15,-k,views[side])):
            a=s.at(offset*k,0,1 if direction==1 else 3)
            a.box(-11,82,0,11,86,0,D)
            draw(a,86,scene)
            for j in PAIR: a.set(11*j,86,0,BR)
            if offset==13:
                # 东券宽五格。画框退到券南实壁，须保留南半边口。
                p=a.at(7 if k==1 else 0,0)
                p.box(-4,75,0,4,82,0,D)
                draw(p,82,people[side])
                for j in PAIR: p.set(4*j,82,0,BR)
        for i,z in enumerate((4,14)):
            a=s.at(20*k,z)
            a.box(-5,82,0,5,86,0,D)
            draw(a,86,lunettes[(i+side)%2],side==1)
            for j in PAIR: a.set(4*j,86,0,O)


def yuan_rooms(s):
    """图74上式。轴号只定位，不将下式的碧纱橱、假门和高低床并入。"""
    post='stripped_dark_oak_log'
    lintel=post+'[axis=x]'
    runner=post+'[axis=z]'
    def lip(k):
        return 'dark_oak_stairs[half=top,facing='+('east' if k>0 else 'west')+']'

    # 3、6 轴内脸。东券位于两道分隔之间，两边木墙各有独立表面。
    for k in PAIR:
        t=s.at(k*13,0,1 if k==1 else 3)
        t.box(-11,75,-2,11,82,0,D)
        if k==1:
            # 圆券喉口约五格。券正面在 X+13，券内做两层木套。
            t.box(-2,74,-3,2,74,0,D)
            t.box(-2,75,-2,2,80,0,A)
            for j in PAIR:
                f='south' if j>0 else 'north'
                for x in (13,14,15):
                    s.col(x,75,j*3,79,post)
                    s.set(x,75,j*3,K)
                    s.set(x,79,j*3,BR)
                    s.set(x,79,j*2,'dark_oak_stairs[half=top,facing='+f+']')
                    s.set(x,80,j*2,runner)
                    s.set(x,80,j,'dark_oak_slab[type=top]')
            s.set(14,81,0,runner)
        else:
            # 图上南北两方口均向中厅放宽。西梢间侧两格，厅侧三格。
            for j in PAIR:
                z=j*9
                s.box(-15,75,z,-14,80,z-j,A)
                s.box(-13,75,z-1,-13,80,z+1,A)
                s.box(-15,74,z,-14,74,z-j,lintel)
                s.box(-13,74,z-1,-13,74,z+1,runner)
                for x in (-15,-14,-13):
                    for r in (-2,2 if x==-13 else 1):
                        s.col(x,75,z+j*r,80,post)
                        s.set(x,75,z+j*r,K)
                    s.box(x,81,z-2,x,81,z+2,runner)
                for r in PAIR:
                    s.set(-13,80,z+2*r,BR)
                s.set(-15,80,z+j,BR)
                s.set(-15,80,z-2*j,BR)

    # 上式两梢间各三道。F、E 都是落地罩，画端部短梃，净宽约为梢间的七成。
    for side in PAIR:
        a=s.at(side*20,0)
        for z in (-5,4):
            a.box(-5,75,z,5,81,z,A)
            for k in PAIR:
                a.col(4*k,75,z,81,post)
                a.set(4*k,75,z,K)
                a.col(5*k,75,z,81,'dark_oak_fence')
                for y in (75,77,80):
                    a.set(5*k,y,z,lintel)
                a.set(4*k,80,z,BR)
                a.set(3*k,79,z,lip(k))
                a.set(3*k,80,z,post)
                a.set(2*k,80,z,lip(k))
                a.set(k,80,z,'dark_oak_slab[type=top]')
            a.box(-5,81,z,5,81,z,lintel)
            if z==-5:
                # 北一道枋上不借南面的画心。横木与上部透格接顶。
                a.box(-5,82,z,5,85,z,'dark_oak_fence')
                for x in (-4,0,4):
                    a.col(x,82,z,85,post)
                a.box(-5,86,z,5,86,z,lintel)
                # 只用两点暖光提示北罩和床面，供夜间游览，不增设史料未载的吊灯。
                for k in PAIR:
                    a.set(2*k,82,z,O)
        # C 轴。西仅栏杆罩，东双门夹一窗，座床在中窗以南。
        a.box(-5,81,14,5,81,14,lintel)
        for k in PAIR:
            a.col(2*k,75,14,80,post)
            a.set(2*k,75,14,K)
            a.col(5*k,75,14,80,post)
            a.set(5*k,75,14,K)
            if side==-1:
                a.box(3*k,75,14,4*k,75,14,'dark_oak_fence')
                a.box(3*k,76,14,4*k,76,14,'dark_oak_slab')
                a.set(k,80,14,lip(k))
            else:
                a.box(3*k,75,14,4*k,80,14,A)
                a.set(2*k,80,14,BR)
        if side==1:
            a.box(-1,75,14,1,76,14,D)
            a.box(-1,77,14,1,80,14,'glass')
            a.box(-1,79,14,1,79,14,lintel)
            a.box(-1,76,14,1,76,14,lintel)

    def couch(a,r,depth=2):
        # 低靠、床面和窄扶手。位置和朝向据地样，木色、织物与足形属转译。
        a.box(-r,75,0,r,75,depth-1,D)
        a.box(1-r,76,1,r-1,76,depth-1,'red_carpet')
        a.box(-r,76,0,r,77,0,post)
        a.set(0,77,0,'red_terracotta')
        a.set(0,78,0,'dark_oak_slab')
        for j in PAIR:
            a.box(j*r,76,1,j*r,76,depth-1,'dark_oak_slab')
            a.set(j*r,77,0,'waxed_cut_copper')
            a.set(j*r,78,0,'dark_oak_slab')
            if r>2:
                a.set(j*(r-1),77,0,'red_terracotta')
                a.set(j,78,0,'dark_oak_slab')
    # F 轴中央屏后向北。东梢北床满间，南床只占窗心。西南角独立设一床。
    couch(s.at(0,-6,2),2)
    couch(s.at(20,-11),4,3)
    couch(s.at(20,15),1)
    couch(s.at(-25,18,3),3)
    # 资料3页126另述西壁雕饰背床。上式 E、F 间嵌在两方口之间，
    # 止于夹壁西皮，不在西梢另占一个床位，东面保留原人物壁饰。
    s.box(-15,75,-3,-14,80,3,A)
    # 在厅侧画面背后加一层薄木背板，床面只到夹壁西缘。
    s.box(-14,78,-3,-14,80,3,runner)
    couch(s.at(-14,0,1),3)
    s.box(-14,78,-3,-14,78,3,runner)
    for k in PAIR:
        s.col(-15,75,4*k,80,post)
        s.set(-15,75,4*k,K)
        s.set(-15,79,3*k,'dark_oak_stairs[half=top,facing='+('south' if k>0 else 'north')+']')
        s.set(-15,80,3*k,post)
        s.set(-15,80,2*k,'dark_oak_slab[type=top]')
    s.box(-15,81,-3,-15,81,3,runner)


def yuan_ceiling(s):
    # 卷5文件页263。中心西洋画、周围花边有载，图心人物、云天及花饰配色均推拟。
    # 贴着顶板设画心，原有两侧高墙通景画、后屏与花柱不动。
    sky='light_blue_terracotta'
    for x in range(-11,12):
        for z in range(-4,12):
            d=hypot(x/8,(z-3.5)/6)
            m='stripped_dark_oak_log' if abs(x)==11 or z in (-4,11) else S
            if d<1.04: m=BR
            if d<.935: m=sky
            if d>1.15 and (x+2*z)%5==0 and m==S: m=C
            s.set(x,87,z,m)
    # 云肩、衣褶、光轮，朝南门展开。
    colour={'w':T,'c':Q,'g':Y,'o':'orange_terracotta','r':'red_terracotta',
            'd':D,'f':'white_terracotta','b':'blue_terracotta','t':'cyan_terracotta'}
    panel=('.....ggg.....','....gdddg....','....gdffg....',
           '..f..wfw...cc','..rrwbbrrfccc','.ccrrbbr..ww.',
           '..wwtbbrrr...','...btbbbcc...','....wccw.....')
    for j,row in enumerate(panel):
        for i,p in enumerate(row):
            if p!='.': s.set(i-6,87,j-1,colour[p])
    for k in PAIR:
        for z in (-2,9):
            for x in (6,9):
                s.set(k*x,87,z,O if x==9 else C)
                for i in PAIR:
                    s.set(k*x+i,87,z,'green_terracotta')
                    s.set(k*x,87,z+i,'red_terracotta')
        # 两边挂灯让出仰观画心的视线
        light(s,9*k,3,87,4)
        for z in (-2,9):
            s.set(k*9,86,z,'yellow_stained_glass_pane')
    # 圆台三向踏步在板面留收口，台心木拼花。外月台以浅色条石分行。
    for x in range(-2,3):
        for z in range(-2,3):
            if abs(x)+abs(z)==2: s.set(x,76,z+1,D)
    s.set(0,76,1,'stripped_birch_log')
    for z in range(29,49):
        span=13+max(0,31-z)
        for x in range(-span,span+1):
            if s.get(x,72,z) in (G,K,Q,T):
                m=Q if (x+2*(z//2))%5 else T
                if abs(x) in (4,span): m=G
                s.set(x,72,z,m)


def yuan_terrace(s):
    # 图73南台收腰，两面弧梯绕向泉壁两肩。北台梯沿墙横向对下。
    s.box(-32,68,-14,32,72,40,S)
    s.box(-13,68,40,13,72,49,S)
    for z in range(-14,50):
        span=32 if z<=40 else 13
        for x in range(-span,span+1):
            m=Q if (x+z)%2 else T
            if z>25 and abs(x)>13:m=G if (x+2*z)%5 else T
            if z in (-14,40,49) or abs(x)==span:m=K
            s.set(x,72,z,m)
    # 殿基两翼南端切角，券门前三座低圆阶。台阶半格一道。
    for z in range(-13,26):
        span=27-max(0,z-22)
        s.box(-span,73,z,span,74,z,K)
        for x in range(-span+1,span):
            s.set(x,74,z,Q if z>12 and (x+z)%4 else G)
        s.set(span,74,z,Q)
        s.set(-span,74,z,Q)
    for x in (-9,0,9):
        for u in range(-3,4):
            v=26-(abs(u)==3)
            s.set(x+u,73,v,K)
            s.set(x+u,74,v,QT)
            s.set(x+u,73,v+1,Q)
            s.set(x+u,73,v+2,QT)
    # 十四图正栏五档、两肩各四档。26格正面在中档消化余数，避免东头挤出短栏。
    # 望柱上承瓶形小饰。栏心细瓶柱不及半米，细石与铁栏交替，借窄截面留孔。
    def baluster(x,y,z,post,odd):
        if post:
            s.col(x,y,z,y+1,C)
            s.set(x,y+2,z,'diorite_wall')
            s.set(x,y+3,z,QT)
        else:
            s.set(x,y,z,'iron_bars' if odd else 'diorite_wall')
            s.set(x,y+1,z,QT)
    for x in range(-13,14):
        baluster(x,73,49,abs(x) in (3,8,13),x%2)
    for k in PAIR:
        rail(s,32*k,-14,32*k,40,73,'diorite_wall',6)
        for x in range(13,33):
            baluster(k*x,73,40,x in (13,18,23,28,32),x%2)
        rail(s,32*k,-14,18*k,-14,73,'diorite_wall',5)
        for z in (41,47,48):
            baluster(k*13,73,z,False,z%2)
        # 第十四幅。中路两边的树在台上，从前向后错列；栏外落石。
        for x,z,h in ((13,37,11),(22,36,12),(28,32,10),(30,27,11)):
            s.box(x*k-1,72,z-1,x*k+1,72,z+1,K)
            s.set(x*k,72,z,'grass_block')
            for i,r in enumerate((1,2,2,2,1,1,0)):
                y=73+h-6+i
                if r:s.disk(k*x,y,z,r,L)
                else:s.set(k*x,y,z,L)
            s.col(k*x,73,z,73+h-2,'spruce_log')
        # 弧梯宽五格，每两格长度落半格。变曲点补齐两侧石栏。
        prev=44
        for i in range(16):
            x=k*(14+i)
            v=44+round(4*(i/15)**2)
            n=i//2
            y=72-n//2
            if y>69:s.box(x,68,prev-3,x,y-1,v+3,S)
            else:s.box(x,68,prev-3,x,68,v+3,G)
            s.box(x,y,prev-3,x,y,v+3,Q if n%2==0 else QT)
            for j in PAIR:
                w=v+j*3
                # 以踏面为准起栏，弯折处的掌面回一格，踏面宽和原进退不动。
                back=prev+j*3
                s.box(x,y,back,x,y,w,K)
                if w==51:
                    # 最外两点已在泉壁背石内，原收头不动。
                    s.set(x,y+1,back,K)
                    s.set(x,y+2,back,QT)
                    s.set(x,y+1,w,K)
                    s.set(x,y+2,w,C)
                    s.set(x,y+3,w,QT)
                    continue
                baluster(x,y+1,w,i%5==0,i%2)
                if back!=w:
                    s.set(x,y+1,back,'diorite_wall')
                    s.set(x,y+2,back,QT)
                if i and i%4==0:
                    # 踏面每四格落一整格。内侧补半格接头，使上下两道压手面接而非角触。
                    s.set(x,y+2,back,Q)
                    s.set(x,y+3,back,QT)
            prev=v
        for j,h in enumerate((2,4,3,6,2,3)):
            a=k*(30+j)
            v=43+(j+1)%3
            s.col(a,68,v,68+h,G)
            s.col(a,68,v+1,68+max(1,h-2),T)
            s.set(a,68+h,v,K)
            s.set(a,69+h,v,'polished_diorite_slab')
        s.path(k*30,48,k*38,48,1)
    # 北侧平台向两边落梯，不能直冲北门房。
    s.box(-13,68,-15,13,74,-14,K)
    s.box(-3,68,-19,3,74,-14,K)
    s.box(-3,74,-19,3,74,-14,Q)
    # 北横梯平台两端仍立高望柱。中间保留连续矮栏，站在槛内能越栏看五间房。
    for k in PAIR:
        s.col(3*k,75,-19,76,C)
        s.set(3*k,77,-19,QT)
    s.box(-2,75,-19,2,75,-19,'diorite_wall')
    for k in PAIR:
        for i in range(12):
            x=(4+i)*k
            y=74-(i+1)//2
            if y>68:s.box(x,68,-19,x,y-1,-16,S)
            s.box(x,y,-19,x,y,-16,QT if i%2==0 else Q)
            s.col(x,y,-19,y+1,K if i%4==3 else C)
            s.set(x,y+2,-19,QT)
        s.path(16*k,-17,16*k,-23,1)


def yuan_rear_bay(t,half,entry=False):
    """北部附屋统一的浅窗、深槛。窗心、用材和门宽为比例推拟。正向院内。"""
    if entry:
        t.box(-1,69,0,1,74,0,A)
        t.box(-1,68,0,1,68,0,G)
        t.box(-1,75,0,1,75,0,GL)
        t.box(-2,76,0,2,76,0,D)
        for k in PAIR:
            t.col(k*2,69,0,75,'stripped_dark_oak_log')
            t.set(k*2,69,0,G)
            t.set(k*2,75,0,D)
        return
    t.box(-half,70,0,half,70,0,K)
    t.box(-half,70,1,half,70,1,QT)
    for x in range(-half,half+1):
        t.col(x,71,0,75,GL if x else 'light_gray_stained_glass')
        if half>1 and not x:t.col(x,71,0,75,'stripped_spruce_log')
    t.box(-half,74,0,half,74,0,'spruce_planks')
    t.box(-half,76,0,half,76,0,Q)


def yuan_high_light(t,half,flush=False):
    # 北贴围墙，沿用北墙五间后身的高窗处理。木横枋、槛石和扇格为推拟。
    t.box(-half,72,0,half,72,0,K)
    if not flush:t.box(-half,72,1,half,72,1,'smooth_sandstone_slab[type=top]')
    t.box(-half,73,0,half,74,0,'light_gray_stained_glass')
    if half>1:t.col(0,73,0,74,'stripped_spruce_log')
    t.box(-half,75,0,half,75,0,'stripped_dark_oak_log[axis=x]')


def yuan_annex_entry(t):
    # 图73两院前墙穿门楼南份。左右砖垛夹三格通道，向内四格，出墙一格。
    # 图上只辨墩和通口，保留前稿券顶与灰瓦意向，券脚、披檐高度为推拟。
    for k in PAIR:
        t.box(2*k,69,-4,3*k,75,1,'stone_bricks')
        t.box(2*k,69,-4,3*k,69,1,G)
        for z in (-4,1):
            t.col(k*2,70,z,73,Q)
            t.set(k*2,73,z,K)
            t.set(k*3,75,z,Q)
        t.col(k*2,70,-1,73,'stripped_dark_oak_log')
        t.box(k,74,-4,k,74,1,'smooth_quartz_stairs[half=top,facing='+('west' if k<0 else 'east')+']')
        t.box(k,75,-4,k,75,1,Q)
    t.box(0,75,-4,0,75,1,Q)
    for z in (-4,1):t.set(0,75,z,K)
    t.box(-3,76,-4,3,76,1,'stone_bricks')
    for k in PAIR:
        t.box(k*4,76,-5,k*4,76,2,'stone_brick_slab[type=top]')
        e=-5 if k<0 else 2
        t.box(-3,76,e,3,76,e,'stone_brick_slab[type=top]')
    for z in range(-5,3):
        h=min(z+5,2-z)
        t.box(-4,77,z,4,77+h//2,z,'deepslate_tiles')
        if h%2:t.box(-4,78+h//2,z,4,78+h//2,z,'deepslate_tile_slab')
        for k in PAIR:t.set(k*4,78+h//2,z,'stone_brick_slab' if h%2==0 else 'stone_bricks')


def yuan_annex(t,side):
    # 图73。每院北列轴间按38、27、25、26、36像素缩为8、5、4、5、8格。
    # 图73两组北边长约150、154像素，通进深约115、117。取30×23轴格，北房进深7格。
    # 以两厢南端为准，向南收北房背墙一格。后围墙、厢房南端不挪，院内后巷净二格。
    t.box(-15,68,-14,15,68,14,S)
    t.path(0,-6,0,16,1)
    t.path(-7,5,7,5,1)
    t.box(-15,68,-13,15,68,-6,D)
    t.box(-15,77,-14,15,77,-6,K)
    t.box(-15,69,-13,15,76,-13,S)
    t.box(-7,69,-6,7,76,-6,S)
    def post(x,z):
        t.col(x,69,z,76,J)
        t.set(x,69,z,G)
        t.set(x,75,z,K)
        t.set(x,76,z,Q)
    for x in (-15,-7,-2,2,7,15):
        t.box(x,76,-13,x,76,-6,D)
        post(x,-13)
        if abs(x)<=7:post(x,-6)
    for x in (-11,-5,0,5,11):
        yuan_high_light(t.at(x,-13,2),2 if abs(x)==11 else 1)
    for k in PAIR:
        a=t.at(k*11,0)
        a.box(-4,68,-5,4,68,10,D)
        a.box(-4,77,-5,4,77,10,K)
        a.box(k*4,69,-12,k*4,76,10,S)
        a.box(-k*4,69,-5,-k*4,76,10,S)
        a.box(-3,69,10,3,76,10,S)
        # 北房与耳部共用过梁，在接缝下留通道，不向相邻室内开外窗。
        for z in (-6,2,10):
            a.box(-4,76,z,4,76,z,D)
            for i in PAIR:post(k*11+4*i,z)
        for z in (-9,-2,6):
            yuan_rear_bay(a.at(k*4,z,3 if k>0 else 1),2)
        yuan_rear_bay(a.at(0,10),2)
        yuan_rear_bay(a.at(-k*4,-2,1 if k>0 else 3),2)
        yuan_rear_bay(a.at(-k*4,5,1 if k>0 else 3),1,True)
        yuan_rear_bay(t.at(k*5,-6),1)
        # 沿用案、空陶盆与灯，未定附院用途。桌案随两段厢房归入各间。
        t.box(k*4,69,-12,k*12,69,-11,D)
        for x in (5,8,11):t.set(k*x,70,-11,'flower_pot')
        for z in (-2,6):
            a.box(k*2,69,z-1,k*3,69,z+1,D)
            for j in PAIR:a.set(k*2,70,z+j,'birch_slab')
        light(t,k*7,-10,77,2)
        light(a,0,4,77,2)
    yuan_rear_bay(t.at(0,-6),1,True)
    # 三面联檐。脊线在两角连续转折，取到檐边的短距，窠角与斜脊逐格合坡。
    for x in range(-16,17):
        for z in range(-14,12):
            r=abs(x)
            depth=min(16-r,15+z,11-z,max(-5-z,r-6))
            if depth<0:continue
            h=(78,78,79,79,80,81)[depth]
            if depth==0 or z==-14:t.set(x,77,z,K)
            t.col(x,max(78,h-1),z,h,R)
            if depth==5:t.set(x,h+1,z,'nether_brick_slab')
            elif r>=6 and (16-r in (15+z,11-z) or r-6==-5-z):
                t.set(x,h+1,z,'red_nether_brick_slab')
    # 图73另线包围。背檐出一格，檐口离后墙留一线。两厢向南保留原端点。
    for x in range(-15,16):
        t.set(x,76,-14,D if x in (-15,-7,-2,2,7,15) else K)

    # 两侧原近台短墙压进侧窗外槛。把墙线留在距梢间三格处，在月台后角收头。
    def curb(x,z,u,v,face):
        for i,j in segment(x,z,u,v):
            t.set(i,69,j,G)
            t.col(i,70,j,73,S)
            t.set(i,74,j,'smooth_sandstone_stairs[half=top,facing='+face+']')
            t.set(i,75,j,CAP)
    curb(-18,-16,18,-16,'south')
    for k in PAIR:
        outer=k==side
        curb(k*18,-16,k*18,13 if outer else 10,'east' if k<0 else 'west')
        t.set(k*18,74,-16,K)
        # 月台侧留至台背，南墙止于台西或台东，绝不覆盖月台本体。
        end=18 if outer else 15
        if not outer:curb(k*15,11,k*15,13,'east' if k<0 else 'west')
        curb(k*end,13,k*4,13,'north')
        t.set(k*end,74,13,K)
    yuan_annex_entry(t.at(0,13))
    t.path(0,10,0,17,1)
    yuan_annex_returns(t)


def yuan_annex_returns(t):
    # 图73。南墙在门楼外口往里一格，门垛间另有一道横线。
    # 踏面平齐，横线在旧木柱线上用通槛及过梁示位，不据此推门扇开启方向。
    for z in (9,14):
        t.box(-1,68,z,1,68,z,'smooth_stone')
    t.box(-1,68,12,1,68,12,K)
    t.box(-2,74,12,2,74,12,'stripped_dark_oak_log[axis=x]')
    for k in PAIR:
        t.set(2*k,69,12,K)
        for z in (9,14):
            t.set(3*k,69,z,K)
            t.set(2*k,74,z,K)
            t.set(2*k,75,z,Q)
            t.set(3*k,75,z,K)
        # 门两侧的短横线与厢尽端平齐。只沿地面收边，不截断夹巷。
        t.box(4*k,68,10,6*k,68,10,'polished_andesite')
        t.set(3*k,69,10,K)
        t.set(7*k,69,10,K)
        # 角间斜线从外角落向内角。下皮仅示交接方向，非实测梁架。
        # 退在四柱之间，留出旧过梁、灯链和连续的通道。
        last=-13
        for i in range(1,8):
            x=(15-i)*k
            z=-13+round(7*i/8)
            t.set(x,76,z,'stripped_dark_oak_log[axis=x]')
            if z!=last and i>1:
                t.set(x,76,last,'dark_oak_slab[type=top]')
            last=z


def yuan_north_foot157(t,axes):
    # 《长春园全图准底》北房分五间，两山与附院分开。联接原后巷基脚，
    # 按六道柱线把石础落至地面。贴山、窗下各一格散水及石色均属推拟。
    # 不扩向北垣，保留明间原南门和五格来路。
    for k in PAIR:
        t.box(k*19,68,-4,k*19,68,4,G)
        t.box(k*20,68,-6,k*20,68,6,G)
        for z in (-5,5):
            t.set(k*20,68,z,K)
        for x in range(3,20):
            t.box(k*x,68,5,k*x,68,6,G)
    for x in axes:
        t.set(x,68,-4,K)
        t.box(x,68,4,x,68,6,K)


def yuan_north_house(t):
    # 图73说明对读两张较晚总图。北门已改五间房，后墙封闭。开窗、梁架均作推拟。
    # 图91同一排上，五间约46像素，两院各约36、39。参照附院面阔30格，取38格。
    axes=(-19,-11,-4,4,11,19)
    floor(t,19,5,68)
    # 图91北线通贯五间。只在后墙脚与院垣脚之间合基，仍留原检视路的净空。
    # 六处轴线以同高异色石示意。图不能确定石料、铺缝或门桥撤除年份。
    t.box(axes[0],68,-7,axes[-1],68,-5,G)
    for x in axes:
        t.box(x,68,-7,x,68,-5,K)
    yuan_north_foot157(t,axes)
    t.box(-19,77,-5,19,77,5,K)
    for k in PAIR:
        t.box(-19,69,5*k,19,76,5*k,S)
        t.box(k*19,69,-5,k*19,76,5,S)
        t.box(-19,69,5*k,19,69,5*k,G)
        t.box(-19,75,4*k,19,75,4*k,D)
    t.box(-19,76,6,19,76,6,K)
    for k in PAIR:
        for x in (8,15):yuan_rear_bay(t.at(k*x,5),2)
        for x in (8,15):
            yuan_high_light(t.at(k*x,-5,2),1,flush=True)
        light(t,k*9,0,77,3)
    yuan_rear_bay(t.at(0,5),1,True)
    for x in axes:
        t.box(x,76,-5,x,76,6,D)
        for k in PAIR:
            t.col(x,69,k*4,75,'stripped_dark_oak_log')
            t.set(x,69,k*4,G)
            t.col(x,69,k*5,76,J)
            t.set(x,69,k*5,G)
            t.set(x,76,k*5,Q)
    # 南面明间开门，北段封轴，不把图73的桥门叠在较晚的五间房上。
    # 南边枋头逐一对轴。北面距总墙仅两格，后檐贴身收束，不将瓦搭在围墙上。
    t.box(-19,77,6,19,77,6,'stripped_dark_oak_log[axis=x]')
    t.box(-19,76,7,19,76,7,'smooth_sandstone_slab[type=top]')
    for x in axes:
        t.box(x,76,6,x,76,7,'stripped_dark_oak_log[axis=z]')
        t.set(x,75,6,'smooth_sandstone_stairs[half=top,facing=north]')
    # 不沿用正殿宝顶。平脊两坡的瓦色及檐口高度沿前稿。
    for z in range(-5,8):
        n=7-abs(z)
        h=78+((0,0,1,1,2,2,3,4)[n] if z>=0 else (0,0,1,2,3)[z+5])
        t.box(-20,max(78,h-1),z,20,h,z,R)
        for k in PAIR:
            t.col(19*k,77,z,h-1,S)
            t.set(20*k,h+1,z,'nether_brick_slab')
        if not n:t.box(-20,77,z,20,77,z,K)
    t.box(-20,83,0,20,83,0,'nether_brick_slab')


def yuan(b):
    s=Site(b,*P(1115,425))
    yuan_terrace(s)
    for k in PAIR:
        a=s.at(20*k,5)
        yuan_flank(a)
        light(a,0,13,86,3)
    yuan_front(s)
    yuan_glazing(s)
    for k in PAIR:yuan_carving(s,k)
    yuan_spouts(s)
    # 图74第一套装修。圆台径约九格，南及东西各留通行的踏跺。
    s.disk(0,75,1,5,K)
    s.disk(0,76,1,4,D)
    s.disk(0,76,1,3,'waxed_cut_copper')
    s.disk(0,76,1,2,'birch_planks')
    for k in PAIR:
        s.box(k*7,75,0,k*7,75,2,'dark_oak_slab')
        s.box(k*6,75,0,k*6,75,2,D)
        s.box(k*5,75,0,k*5,75,2,D)
        s.box(k*5,76,0,k*5,76,2,'dark_oak_slab')
        s.set(k*3,77,1,'lantern')
        # 图74上式，屏两端柱心距约五米。屏框直接收入柱侧，东西落地罩各留三格门。
        s.col(k*5,75,-5,86,'stripped_dark_oak_log')
        s.box(k*6,75,-5,k*11,84,-5,'dark_oak_fence')
        s.box(k*8,75,-5,k*10,81,-5,A)
        s.box(k*8,82,-5,k*10,82,-5,D)
        s.col(k*4,75,-5,82,Y)
        # 图74上式的前后两对木柱在三券门间的厚墙内，与屏柱约为同一纵轴。
        # 退回墙的内皮，不在圆台与铜门之间另设落地柱。石柱、壁柱在墙外另做。
        for z in (-12,12):
            s.col(k*5,75,z,86,'stripped_dark_oak_log')
            s.set(k*5,75,z,G)
            s.set(k*5,85,z,D)
            s.set(k*5,86,z,'stripped_dark_oak_log[axis=x]')
    s.box(-1,75,8,1,75,8,'dark_oak_slab')
    s.box(-1,75,7,1,75,7,D)
    s.box(-1,75,6,1,75,6,D)
    s.box(-1,76,6,1,76,6,'dark_oak_slab')
    for x in range(-3,4):
        for y in range(75,84):
            s.set(x,y,-5,'acacia_trapdoor[half=top]' if (x+y)%2 else 'dark_oak_fence')
    s.box(-4,83,-5,4,83,-5,D)
    yuan_rooms(s)
    yuan_pictures(s)
    yuan_ceiling(s)
    yuan_south_stone(s)
    yuan_screen(s)
    yuan_f_screen(s)
    s.mark('远瀛观',0,48,73)
    # 早图的两附院与较晚总图所记五间房。两院沿用至何时待考。
    for k in PAIR:
        yuan_annex(s.at(k*48,-25),k)
    yuan_north_house(s.at(0,-37))
    s.path(0,-32,0,-22)
    s.path(-16,-23,16,-23,1)


def yuan_south_stone(s):
    # 十四图、奥尔默正面照。南面三券外沿的反卷、下垂花穗及中门高起的叶冠。
    # 中券略大，两次券内侧在独立花柱处止。此处只作券外石刻。
    for x in (-9,0,9):
        t=s.at(x,0)
        t.set(0,84,15,'smooth_quartz_slab[type=top]')
        t.set(0,85,15,C)
        t.set(0,86,15,K)
        t.set(0,85,16,C if not x else 'smooth_quartz_slab[type=top]')
        for k in PAIR:
            inward='east' if k<0 else 'west'
            outward='west' if k<0 else 'east'
            t.set(k,85,15,'quartz_stairs[facing='+inward+']')
            t.set(2*k,84,15,'smooth_quartz_stairs[half=top,facing='+inward+']')
            t.set(2*k,85,15,'quartz_stairs[facing='+inward+']')
            t.set(2*k,84,16,'smooth_quartz_slab[type=top]')
            if x*k<0:continue
            t.set(3*k,84,15,C)
            t.set(3*k,83,15,'smooth_quartz_stairs[facing='+outward+']')
            t.set(3*k,82,15,'diorite_wall')
            t.set(3*k,81,15,'smooth_quartz_slab[type=top]')
            t.set(3*k,85,15,QT)
        if not x:
            t.set(0,86,16,C)
            t.set(0,86,17,'smooth_quartz_stairs[half=top,facing=north]')
            t.set(0,85,17,'smooth_quartz_slab[type=top]')
            for k in PAIR:
                t.set(k,85,16,'quartz_stairs[half=top,facing=north]')
                t.set(k,86,16,QT)
    # 两根花柱上方的檐枋向前挑出。横带回入柱间，保持柱后透空与原有圆光。
    s.box(-4,87,15,4,87,15,Q)
    s.box(-4,87,16,4,87,16,'smooth_quartz_slab[type=top]')
    for k in PAIR:
        inward='east' if k<0 else 'west'
        t=s.at(6*k,0)
        t.box(-1,86,17,1,86,17,'smooth_quartz_stairs[half=top,facing=north]')
        t.set(0,87,17,Q)
        t.set(-k,87,17,Q)
        t.box(-1,88,17,1,88,17,'cut_sandstone_slab')
        t.box(-1,88,16,1,88,16,K)
        t.set(0,89,16,'diorite_wall')
        t.set(0,90,16,QT)
        t.set(0,85,17,'smooth_quartz_slab[type=top]')
        # 第十四幅圆光下的托卷，两侧垂线由收腰转入花柱上台座。
        s.set(k*4,91,15,'quartz_stairs[facing='+inward+']')
        s.set(k*4,90,16,C)
        s.set(k*4,89,16,Q)
        s.set(k*5,89,16,'smooth_quartz_stairs[facing='+inward+']')
        s.set(k*2,96,16,'quartz_stairs[facing='+inward+']')
        s.set(k,96,16,QT)
        # 十四幅，门侧两组花饰在下檐之上。腰檐下见窄枋，上檐滴水随瓦垄起伏。
        for i in range(5,13):
            s.set(i*k,89,13,'cut_sandstone_slab[type=top]')
            s.set(i*k,90,13,QT)
        for i in range(4,11):
            s.set(i*k,94,10,'cut_sandstone_slab[type=top]')
            s.set(i*k,95,10,CAP if i%2 else 'waxed_cut_copper_slab')
        for i in (9,10,11):
            s.set(i*k,88,14,C if i==10 else 'smooth_quartz_stairs[facing='+('west' if (i-10)*k>0 else 'east')+']')
        s.set(10*k,89,14,QT)
        # 圆光顶上的三叶冠在中轴线上收尖。
        s.set(2*k,95,16,'smooth_quartz_stairs[half=top,facing='+inward+']')
        s.set(k,97,15,'quartz_stairs[facing='+inward+']')
        s.set(k,96,15,Q)
        # 花柱侧石叶，沿柱两旁落下，保留三门原净宽。
        for h in (80,84):
            for j in PAIR:
                t.set(j,h,15,'smooth_quartz_stairs[half=top,facing='+('east' if j<0 else 'west')+']')
        # 两梢间的长窗下为托花板，上接浅券与层迭压檐。龙头原线以上才起小花座。
        w=s.at(20*k,0)
        w.box(-3,86,24,3,86,24,'smooth_quartz_stairs[half=top,facing=north]')
        w.box(-3,87,24,3,87,24,CAP)
        w.set(0,85,24,C)
        w.set(0,75,24,C)
        for j in PAIR:
            face='east' if j<0 else 'west'
            w.set(j,75,24,'quartz_stairs[half=top,facing='+face+']')
            w.set(2*j,75,24,'cut_sandstone_slab[type=top]')
            w.set(j,85,24,'quartz_stairs[facing='+face+']')
            w.set(2*j,84,24,'quartz_stairs[half=top,facing='+face+']')
            w.set(2*j,85,24,QT)
            w.set(3*j,83,24,C)
            w.set(3*j,84,24,QT)
            w.set(5*j,86,24,'smooth_quartz_slab[type=top]')
            w.set(5*j,88,24,K)
            w.set(5*j,89,24,C)
            w.set(5*j,90,24,QT)
            for i in (4,6):
                w.set(i*j,88,24,'smooth_quartz_stairs[facing='+face+']')
                w.set(i*j,89,24,CAP)
            w.set(5*j,82,24,'diorite_wall')
            w.set(5*j,80,24,'smooth_quartz_slab[type=top]')
    s.set(0,97,15,C)
    s.set(0,98,15,QT)
    # 中顶宝座。瓦垄在五格宽下枋收头，腰里束入再出肩。三重檐的各层标高不变。
    for k in PAIR:
        for j in PAIR:
            s.set(k*2,104,j,'waxed_cut_copper_stairs[half=top,facing='+('east' if k<0 else 'west')+']')
            s.set(k*2,105,j,'waxed_cut_copper_slab')
            s.set(k*2,107,j,'waxed_cut_copper_slab[type=top]')
        s.set(k*2,107,0,'waxed_cut_copper')
        s.set(k*2,108,0,'waxed_cut_copper_slab')
        s.set(k,108,0,Y)
        s.set(k,108,1,CAP)
        s.set(k,107,1,H)
        s.set(k,105,1,BR)
        s.set(k,106,1,C)
    # 宝顶底座的上下挑边，收住短脊头。
    for k in PAIR:
        s.box(-2,103,2*k,2,103,2*k,'cut_sandstone_slab[type=top]')
        s.box(-2,104,2*k,2,104,2*k,'waxed_cut_copper_slab')
        s.box(k*3,103,-1,k*3,103,1,'cut_sandstone_slab[type=top]')
        s.box(k*3,104,-1,k*3,104,1,'waxed_cut_copper_slab')
    s.set(0,105,1,Y)
    s.set(0,107,1,AU)
    s.set(0,108,1,QT)


def yuan_f_screen(s):
    """图七十四上式。屏柱间天然式屏，屏两侧是落地罩，床向北。"""
    post='stripped_dark_oak_log'
    rail=post+'[axis=x]'
    edge='stripped_mangrove_log[axis=x]'
    def turn(facing,top=False,red=False):
        return ('mangrove' if red else 'dark_oak')+'_stairs[facing='+facing+',half='+('top' if top else 'bottom')+']'
    for k in PAIR:
        inside='west' if k>0 else 'east'
        outside='east' if k>0 else 'west'
        # 三至六轴间净面阔折算后，屏两侧短梃的间距各约四格。
        # 收掉原来的第二排栅面，柱外短梃止于六，墙边梃止于十一。
        s.col(7*k,75,-5,81,A)
        for u in (6,11):
            s.set(u*k,75,-5,K)
            s.col(u*k,76,-5,81,post)
            s.set(u*k,81,-5,edge)
            s.set(u*k,82,-5,rail)
        for u,f in ((7,inside),(10,outside)):
            s.set(u*k,81,-5,turn(f,True,True))
            s.set(u*k,82,-5,rail)
        # 屏柱向圆台一面另有短方出头。原样不标高度，用窄木靠柱承旧牙。
        s.set(5*k,75,-4,K)
        s.col(5*k,76,-4,83,'dark_oak_fence')
        # 保留旧匾和透孔，取屏心一长两短的曲折。木纹、牙头形状均推拟。
        s.set(3*k,77,-4,turn('north',False,True))
        s.set(3*k,78,-5,'stripped_mangrove_log[axis=z]')
        s.set(3*k,79,-4,turn('north',True,True))
        s.set(2*k,76,-4,turn(inside,False,True))
        s.set(2*k,80,-4,turn(inside,True,True))
        s.set(k,77,-5,turn(inside,False,True))
        s.set(k,79,-5,turn(inside,True,True))
        # 床背只靠在屏后，床面三格净宽。两端沿半格收足，正面下留空。
        s.set(2*k,75,-7,turn(outside,True))
        s.set(2*k,76,-7,'dark_oak_slab')
        s.set(2*k,76,-6,turn(inside,False,True))
        s.set(2*k,77,-6,turn('south',False,True))
        s.set(2*k,78,-6,A)
        s.set(k,78,-6,turn(inside,False,True))
    s.box(-1,75,-7,1,75,-7,'dark_oak_slab[type=top]')
    s.set(0,76,-6,edge)
    s.set(0,78,-6,'stripped_acacia_log[axis=z]')
    # 故宫 Y056 的一套按赠礼计，火前实悬数未核。只借东梢间一幅代示。
    # 木壁里层、正厅通景画、券口均不动。花纹、色带、挂位和尺度为推拟。
    threads=dict(b='brown',o='orange',y='yellow',t='cyan',g='green',w='white',r='red',a='light_blue')
    for y,row in enumerate(('booyoob','otgagto','ygwrwgy','otgagto','booyoob')):
        for col,tone in enumerate(row):
            s.set(15,80-y,11-col,threads[tone]+'_wool')
    yuan_cloth_batten189(s)


def yuan_cloth_batten189(s):
    """东梢间单幅示意的可撤压条。保留原织面、双层壁及券窗。"""
    # 故宫 Y056 只定位到殿内。木色横条与两端夹片均为陈列处理，
    # 不据六件套图题复制，也不套用展图《斗兽图》的尺寸和原样。
    for z in range(5,12):
        end=z in (5,11)
        s.set(16,81,z,'waxed_cut_copper_slab' if end else 'dark_oak_slab')
        if end:
            s.set(16,80,z,'dark_oak_slab[type=top]')


def yuan_screen(s):
    # 图74上式。天然刻样的照壁屏风在圆台北，宝座床在屏后向北。
    # 中心透孔、卷形及用色推拟。上部旧匾、后座和左右通道均保留。
    for i,row in enumerate(('TfUCUfT','fU.f.Uf','T.fCf.T','fL.f.Lf','TLBCBLT','HHHHHHH')):
        for j,v in enumerate(row):
            m={'T':'stripped_dark_oak_log','H':'stripped_dark_oak_log[axis=x]',
               'f':'dark_oak_fence','C':'stripped_acacia_log[axis=z]','B':BR,
               'U':'dark_oak_stairs[half=top,facing='+('east' if j<3 else 'west')+']',
               'L':'dark_oak_stairs[facing='+('west' if j<3 else 'east')+']','.':A}[v]
            s.set(j-3,80-i,-5,m)
    for k in PAIR:
        face='east' if k<0 else 'west'
        # 图74屏上中长、旁短三处曲线只取轮廓。中段沿旧透孔，两端收作窄身套框。
        # 后柱与落地罩相接。下脚以浅石代础，枋下两披作木牙。花样、配色未详。
        s.set(5*k,75,-5,K)
        s.set(6*k,75,-5,D)
        s.set(6*k,82,-5,D)
        s.set(7*k,82,-5,D)
        s.set(6*k,81,-5,'dark_oak_stairs[half=top,facing='+face+']')
        s.set(5*k,84,-4,'dark_oak_stairs[half=top,facing=north]')
        s.set(5*k,84,-6,'dark_oak_stairs[half=top,facing=south]')
        for h in (77,79):s.set(3*k,h,-5,'stripped_dark_oak_log')
        s.set(3*k,77,-4,'dark_oak_stairs[facing=north]')
        s.set(3*k,79,-4,'dark_oak_stairs[half=top,facing=north]')
        # 南面枋下垂牙，折枝脚托明间屏心。
        s.set(3*k,80,-4,'dark_oak_slab[type=top]')
        s.set(2*k,80,-4,'dark_oak_stairs[half=top,facing='+face+']')
        s.set(2*k,76,-4,'dark_oak_stairs[facing='+face+']')
        s.set(3*k,76,-4,'dark_oak_slab')
        s.set(3*k,75,-4,D)
        # 后座二侧收角，接旧靠背。足间有束腰，踏前仍可绕行。
        s.set(2*k,75,-7,'dark_oak_stairs[half=top,facing='+face+']')
        s.set(2*k,76,-7,'waxed_cut_copper_slab')
        s.set(k,77,-6,'stripped_acacia_log[axis=z]')
        s.set(k,78,-6,'dark_oak_stairs[facing='+face+']')
        # 只在原画边外缘落木枋和角牙，避开中央画心和两吊灯。
        s.box(11*k,86,-4,11*k,86,11,'stripped_dark_oak_log[axis=z]')
        for z in (-4,11):
            s.box(5*k,86,z,10*k,86,z,'stripped_dark_oak_log[axis=x]')
            s.set(10*k,85,z,'dark_oak_stairs[half=top,facing='+('west' if k<0 else 'east')+']')
            s.set(11*k,85,z,BR)
            s.set(11*k,84,z,'dark_oak_slab[type=top]')
    s.box(-5,86,11,5,86,11,'stripped_dark_oak_log[axis=x]')


# 第十五幅与索引3页124图73。每列五犬，按原水束在前的次序定位。
# 端部另有盘尾兽一对，不属十犬。水束固定在原鹿角及犬口，未给端兽另做喷流。
# 图73墨线。资料3原页124，池心 (4204,626)。两界为对称平均后取整的横断，单位为格。
# 跨图只用同一比例，圆弧石盆占去的水面按内线扣掉。图15石上的犬姿据遮挡关系推配。
_DASHUI_DOGS=((7,7),(16,9),(13,2),(19,-3),(9,-4))
_DASHUI_END=(28,4)
_DASHUI_N=(-18,-18,-18,-18,-18,-18,-18,-18,-18,-17,-17,-17,-17,-17,-17,-16,-16,-16,-16,-16,-15,-15,-15,-14,-14,-13,-13,-12,-12,-11,-11,-10,-9,-9,-8,-7,-6,-5,-4,-3,-2,0,2)
_DASHUI_S=(18,18,18,17,17,17,17,17,17,17,18,18,19,19,20,20,20,20,20,20,19,19,19,18,18,18,18,18,19,19,19,19,18,17,16,16,15,14,13,12,11,9,7)
_DASHUI_A=(-11,-11,-11,-12,-13,-14,-15,-15,-15,-14,-13,-12,-12,-12,-12,-12,-13,-13,-13,-13,-13,-11,-9,-9,-8,-8,-8,-8,-8,-8,-8,-7,-5,-4,-2,-1,-1,0,0,1,3)
_DASHUI_B=(16,16,15,15,15,15,14,14,15,15,15,15,16,16,17,17,18,18,18,17,17,17,16,16,16,16,15,16,16,16,16,16,15,14,14,13,12,11,10,8,6)


def pool73(s):
    pts=set()
    for x in range(-42,43):
        a=abs(x)
        for z in range(_DASHUI_N[a],_DASHUI_S[a]+1):
            if a<=40 and _DASHUI_A[a]<=z<=_DASHUI_B[a]:
                pts.add((x,z))
                continue
            s.col(x,67,z,68,Q)
            # 圆唇外侧浅色，内口阴线，在水上的卷沿厚半格。
            if a<=40 and z<_DASHUI_A[a]:
                s.set(x,69,z,T if z==_DASHUI_A[a]-1 else G)
                if z==_DASHUI_A[a]-1:
                    s.set(x,70,z,QT if a%3 else 'polished_diorite_slab')
            else:
                s.set(x,69,z,QT if z!=_DASHUI_S[a] or a%4 else 'polished_diorite_slab')
                if z==_DASHUI_S[a] and a%6==0:s.set(x,68,z,C)
    for x,z in sorted(pts):
        s.set(x,67,z,'sea_lantern' if (x%9,z%9)==(0,0) else H)
        s.set(x,68,z,W)
    for x,z in sorted(border(pts)):
        assert s.get(x,68,z) in (Q,C),(x,z)
    return pts


def hunting_group(s):
    # 地样线内的矩形石基和铜版中承足的岩头分别做。仅底座入水，上石两端有探头。
    s.box(-1,68,-2,1,68,2,G)
    for k in PAIR:
        for j,(x,z) in enumerate(_DASHUI_DOGS):
            u=s.at(k*x,z,1 if k==1 else 3)
            u.box(-1,68,-1,1,68,2,G)
            for i in (-1,0,1):
                for v in range(-3,4):
                    if abs(v)==3 and i and (j not in (1,4) or v>0):
                        m='andesite_slab'
                    else:
                        m='andesite' if abs(v)==3 else G if v in (-2,1) else 'stone'
                    u.set(i,69,v,m)
        a=s.at(k*_DASHUI_END[0],_DASHUI_END[1],1 if k==1 else 3)
        a.box(-1,68,-2,1,68,2,G)
        a.box(-1,69,-4,1,69,4,'stone')
        for t in PAIR:
            for v in (-4,4):a.set(t,69,v,'polished_diorite_slab')


def hunting_water(s):
    # 两角各自分出四道，从角尖出水。角根和口鼻不加水线。
    for k in PAIR:
        for x,y,z,u,v in ((2,82,0,2,-6),(3,82,1,5,-3),(2,82,2,6,3),(1,81,2,2,6)):
            spray(s,k*x,z,y,k*u,v,69,8)
        for j,(x,z) in enumerate(_DASHUI_DOGS):
            spray(s,k*(x-4),z,73,k*3 if j<3 else k*2,1 if j<3 else -1,73,1+x//9)


def grotto_trim(s):
    # 正中拱券、卷涡与鸟兽出水口。边墙上下曲线衬托双侧尖饰。
    for k in PAIR:
        for a in range(11,37):
            z=-17+round(7*(a/39)**2)
            y=76+round(2*cos((a-14)*.44))
            s.set(k*a,y,z,Q)
            s.set(k*a,y-1,z,K)
        for j in (11,19,26,32):
            z=-17+round(7*(j/39)**2)
            for dx,dy in ((0,0),(-1,1),(1,1),(0,2)):
                s.set(k*j+dx,74+dy,z,C if dx else Q)
    # 第十五幅与图235。石龛的两道券线在肩部内卷，上承扇形花冠。
    s.box(-7,78,-21,7,90,-17,S)
    for x in range(-7,8):
        a=abs(x)
        h=90+round(sqrt(49-a*a))
        s.box(x,89,-21,x,h,-17,K)
        s.box(x,h-1,-18,x,h,-15,Q)
        if a<=4:
            top=89+round(sqrt(16-a*a))
            s.box(x,78,-18,x,top,-17,G)
            s.col(x,top+1,-16,top+2,C if not x else S)
            if a<=2:s.set(x,top,-16,T)
    for k in PAIR:
        for j in (5,6,7):
            s.col(k*j,77,-16,90,K if j==6 else Q)
            s.set(k*j,89,-15,C)
        for i,(x,h) in enumerate(((7,92),(7,91),(6,90),(5,90),(4,91),(5,92),(6,92))):
            s.set(k*x,h,-16,Q)
            s.set(k*x,h,-15,K if i%2 else C)
        s.set(k*5,91,-15,G)
        s.set(k*5,91,-14,'stone_button[face=wall,facing=south]')
        s.col(k*5,86,-15,88,J)
        s.set(k*5,85,-15,'smooth_quartz_slab[type=top]')
        # 两侧高柱顶宝瓶修长，有开透的卷足和收颈。
        a=s.at(k*15,-16)
        a.box(-2,93,-2,2,93,2,K)
        a.box(-1,94,-1,1,94,1,C)
        for j in PAIR:
            a.col(j,95,0,96,Q)
            a.set(j,95,1,C)
            a.set(j,96,0,'quartz_stairs[facing='+('west' if j>0 else 'east')+']')
        a.col(0,96,0,98,J)
        a.set(0,98,0,C)
        a.set(0,99,0,QT)
        # 大瓶与龛间各一小瓶，侧坡起端再各一瓶。
        for j,y in ((10,81),(21,82)):
            z=-16+round(7*(j/39)**2)
            s.box(k*j-1,y-1,z-1,k*j+1,y-1,z,K)
            s.col(k*j,78,z-1,y-1,S)
            urn(s,k*j,y,z,K)
            s.set(k*j,y+2,z,'sandstone_wall')
        # 侧壁石带自高柱向远端下卷，取消平直女墙。
        for j in range(19,40):
            z=-18+round(7*(j/39)**2)
            h=80+round(4*cos((j-19)*pi/20))
            s.box(k*j,74,z,k*j,h,z,K)
            s.box(k*j,h,z,k*j,h,z+1,Q)
            s.set(k*j,h-1,z+1,C if j%2 else S)
            s.set(k*j,h+1,z,QT)
        for x,y in ((23,79),(24,80),(25,80),(26,79),(25,78),(24,77),(23,76)):
            z=-17+round(7*(x/39)**2)
            s.box(k*x,y,z-1,k*x,y,z+1,C)
    for j,w in enumerate((3,4,3,2,3,2,1)):
        y=96+j
        s.box(-w,y,-19,w,y,-16,K)
        for k in PAIR:
            s.set(k*w,y,-15,C)
            s.set(k*(w-1),y,-15,Q if j%2 else T)
        s.box(1-w,y,-15,w-1,y,-15,G if j%2 else K)
        s.set(0,y,-15,J if j%2 else C)
    s.set(0,103,-16,QT)
    for y in (93,94,95,96):
        s.set(0,y,-15,C)
        s.set(0,y,-14,K if y%2 else T)
    s.set(0,92,-15,'smooth_quartz_slab[type=top]')
    s.box(-1,87,-15,1,89,-14,BR)
    s.set(0,87,-13,'dark_prismarine')
    # 第十五幅高龛狮口，嘴前第一格留给水束。墙翼卷叶随内弧转折。
    s.box(-1,88,-15,1,90,-14,K)
    s.set(0,89,-13,BR)
    s.set(0,88,-13,'waxed_cut_copper_slab')
    s.set(0,91,-15,C)
    for k in PAIR:
        s.box(k*2,87,-16,k*2,90,-15,Q)
        s.set(k*2,90,-14,'waxed_cut_copper_slab')
        s.set(k*2,88,-14,C)
        s.set(k,89,-13,'stone_button[face=wall,facing=south]')
        s.set(k,87,-13,'waxed_exposed_cut_copper')
        s.set(k,86,-14,QT)
        s.set(k*3,89,-16,C)
        # 瓶座下各有一枚倒垂的长饰。
        s.col(15*k,83,-13,89,J)
        for y in (83,86,89):
            s.set(15*k,y,-13,C)
        s.set(15*k,82,-13,'diorite_wall')
        s.set(15*k,81,-13,'smooth_quartz_slab[type=top]')



def dog_pool(s):
    # 扇面南凹，中心鹿与环列十犬。背壁的水帘从兽口分束落到层盘。
    cells=pool73(s.at(0,5))
    pts={(x,z+5) for x,z in cells}
    hunting_group(s.at(0,5))
    for x in range(-39,40):
        f=round(7*(x/39)**2)
        z=-18+f
        top=79+max(0,8-abs(x)//3)+max(0,7-abs(x))
        if abs(x)>=19:top=79+round(4*cos((abs(x)-19)*pi/20))
        s.box(x,68,-22,x,top,z,PINK)
        s.set(x,top+1,z,Q)
        if abs(x) in (6,12,18,36):
            pillar(s,x,69,z+1,top-69)
        if 10<=abs(x)<35:
            s.set(x,76+round(1.5*cos(x*.4)),z+1,C)
    for k in PAIR:
        s.box(k*13,69,-20,k*17,90,-15,K)
        pillar(s,15*k,69,-14,22)
        s.box(k*12,91,-20,k*18,92,-14,Q)
        for x in (7,9): pillar(s,k*x,69,-17,22)
        # 图十五泉壁两端各植一丛。随水池最宽处放线，整排在石沿以外。
        bank=43
        for j in range(3):
            x,z=k*(bank+2+4*j),-6-4*j
            s.disk(x,68,z,1,'grass_block')
            cypress(s,x,z,12-j)
    s.box(-1,86,-16,1,88,-15,C)
    grotto_trim(s)
    # 第十五图的狮口叠瀑。先做七级弧盘，再沿盘唇之外逐层挂水帘。
    bowls=[]
    for i,y in enumerate((69,72,74,77,79,82,84)):
        r=8-i//2
        edge={}
        for x in range(-r,r+1):
            z=-7-i+round(2*sqrt(1-(x/r)**2))
            s.box(x,y,-16,x,y,z,Q)
            s.set(x,y,z,C if x%3==0 else T)
            edge[x]=z
        bowls.append((y,edge))
    s.col(0,68,-13,84,K)
    for (y,front),(high,back) in zip(bowls,bowls[1:]):
        for x in range(min(back)+1,max(back),2):
            z=back[x]+1
            s.col(x,y+1,z,high,JET)
            s.box(x,y+1,z,x,y+1,front[x],'white_stained_glass')
    for x in range(-2,3):
        spray(s,0,-12,87,x,-11,85,0)
    s.box(0,87,-16,0,87,-14,BR)


def water_spire(s):
    # 第十五图，方座的浪纹、上部收分格心和塔顶花形出水。池脚另有直喷。
    dashui_tower_pool(s)
    for j in range(13):
        a=5-j//3
        y=68+2*j
        s.box(-a,y,-a,a,y+1,a,S)
        s.box(-a,y+1,-a,a,y+1,a,K)
        for k in PAIR:
            for l in PAIR:
                s.set(k*a,y,l*a,J)
                s.set(k*a,y+1,l*a,C if j<12 else AU)
            for t in (s,s.at(0,0,1)):
                for i in range(1-a,a):
                    t.set(i,y,k*a,'chiseled_sandstone' if not i%2 else Y)
                    if j in (1,2) and (i+j)%3==0:
                        t.set(i,y,k*a,'prismarine')
    # 塔头八向外落。靠近塔身，不把池中直喷画成向塔顶内收的弧线。
    s.set(0,94,0,BR)
    for j in range(8):
        a=j*pi/4
        dx,dz=cos(a),sin(a)
        x,z=round(dx),round(dz)
        s.set(x,94,z,QT if j%2 else C)
        spray(s,x,z,95,round(9*dx),round(9*dz),69,13)
    # 152 第224页，池底大管八、小管八十。六尺约四格，按小管水束处理。
    # 喷口在池面层。大管高低关系照图，绝对高度推定。
    for n,r,top in ((48,14,72),(32,11,72),(8,12.5,79)):
        for j in range(n):
            a=2*pi*j/n
            x,z=round(r*cos(a)),round(r*sin(a))
            s.set(x,68,z,BR if n==8 else C)
            s.col(x,69,z,top-1,JET)
            s.set(x,top,z,'white_stained_glass')


def gs_step(t,x,y,z,d,top=False,m='smooth_quartz'):
    # 观水法正面朝北，局部 x 正向向西、z 正向向北。d 依次指局部 -z、+x、+z、-x。
    facing=('north','east','south','west')[(t.i+d)%4]
    t.set(x,y,z,m+'_stairs[facing='+facing+',half='+('top' if top else 'bottom')+']')


def gs_ribbon(t,mid):
    # 第十六幅的系带和甘博照片上的结扣，借横向半格和上反的角部表现。
    for k in PAIR:
        gs_step(t,k,84,1,1 if k>0 else 3,True,'smooth_sandstone')
        if mid:
            gs_step(t,2*k,83,1,1 if k<0 else 3,True,'smooth_sandstone')
        else:
            gs_step(t,k,83,1,1 if k<0 else 3,False,'smooth_sandstone')
    t.set(0,84,1,C)
    t.set(0,83,1,'sandstone_wall')


def gs_cross(t,start,span,forward=1):
    # 照片上两条斜线有前后压叠，交点处留一个凸心。端头转向。
    for sign in PAIR:
        for i in range(-span,span+1):
            if not i:continue
            x=i*sign*forward
            if abs(x)==2:t.set(x,start+i+span,1,J)
            gs_step(t,x,start+i+span,2 if abs(x)==2 else 1,1 if sign*forward>0 else 3,
                    i<0,'polished_diorite' if sign>0 else 'smooth_sandstone')
    t.set(0,start+span,1,C)


def trophy_screen(s,c,v):
    """五幅独立石心。由内向外依次取甘博1919年照片中的圆盾与交叉炮管、双鼓、单鼓三类轮廓。"""
    t=s.at(c,v)
    k=1 if c>=0 else -1
    # 资料200页19中扇外框约占轴距六成，1919年照片也见框外两段素地。
    # 柱间仍七格，屏心收为五格。框退一层，两角花穗与交叉长杆在框前。
    t.box(-3,73,-1,3,85,0,'white_terracotta')
    t.box(-1,74,0,1,84,0,G)
    for y in (73,85):
        t.box(-2,y,1,2,y,1,Q)
    for j in PAIR:
        t.col(2*j,74,0,84,J)
        t.col(2*j,74,1,84,'sandstone_wall')
        t.set(2*j,73,1,K)
        t.set(2*j,85,1,C)
        gs_step(t,2*j,86,1,1 if j<0 else 3)
        t.set(j,86,1,K)
        gs_step(t,j,87,1,1 if j<0 else 3,False,'smooth_sandstone')
        # 花穗沿框外侧落，避开屏心弓结。
        t.set(3*j,85,1,'smooth_sandstone_slab')
        t.set(3*j,84,1,'sandstone_wall')
        t.set(3*j,83,1,'smooth_sandstone_slab[type=top]')
    t.set(0,86,1,C)
    t.set(0,87,1,Q)
    t.set(0,86,2,'smooth_sandstone_slab[type=top]')
    t.set(0,87,2,'smooth_sandstone_slab')
    gs_ribbon(t,c==0)
    if not c:
        # 页134甘博照。两根长管在最下部交叉，圆盾约在自顶六成处，杆束在其上。
        gs_cross(t,74,2)
        t.set(0,74,1,G)
        for j in PAIR:
            t.set(j,74,1,'diorite_wall')
            t.set(j,74,2,'smooth_quartz_slab')
            # 管上方是饰边，盾面盖住上端，勿再叠一层交叉短兵。
            gs_step(t,j,77,2,1 if j<0 else 3,True)
            gs_step(t,j,78,2,1 if j>0 else 3,False,'smooth_sandstone')
            t.set(j,78,1,K)
            gs_step(t,j,79,1,1 if j<0 else 3,False)
            gs_step(t,j,80,1,1 if j>0 else 3,True,'polished_diorite')
            t.set(j,81,1,'diorite_wall')
            gs_step(t,j,82,1,1 if j<0 else 3,True,'smooth_sandstone')
        t.col(0,77,1,82,K)
        t.set(0,77,2,'smooth_quartz_slab[type=top]')
        t.set(0,78,2,C)
        t.set(0,79,2,QT)
        t.set(0,80,1,C)
        t.set(0,81,1,'diorite_wall')
        t.set(0,74,2,'diorite_wall')
        t.set(0,75,2,QT)
    elif abs(c)==8:
        # 两次扇各一对鼓，留出两鼓间的线缝。长带从偏外上端斜向内下端。
        # 第十六幅、1919年照片都能分开斜带与下部第二组结扎的器物。
        t.set(0,82,1,C)
        t.set(0,81,1,'diorite_wall')
        t.set(0,80,1,'sandstone_wall')
        for j in PAIR:
            t.set(j,81,1,'smooth_sandstone_slab')
            t.set(j,80,1,'smooth_quartz_slab[type=top]')
            gs_step(t,j,80,2,1 if j<0 else 3,True,'smooth_sandstone')
            t.set(j,81,2,'smooth_quartz_slab')
        gs_step(t,-k,82,1,1 if k>0 else 3,False,'polished_diorite')
        gs_step(t,k,82,1,1 if k<0 else 3,True)
        gs_cross(t,76,1,-k)
        t.set(k,79,1,'smooth_quartz_slab[type=top]')
        gs_step(t,0,79,1,1 if k>0 else 3,True,'smooth_sandstone')
        gs_step(t,-k,78,1,3 if k>0 else 1,False,'smooth_sandstone')
        t.set(0,78,1,'diorite_wall')
        t.set(0,75,1,'sandstone_wall')
        for j in PAIR:
            gs_step(t,j,75,1,1 if j>0 else 3,True,'smooth_sandstone')
            t.set(j,74,1,'smooth_sandstone_slab')
    else:
        # 边扇上方一束、两管口相背，过交点再到单鼓。下方为短杆和束口。
        for j in PAIR:
            gs_step(t,j,82,1,1 if j<0 else 3,True,'smooth_sandstone')
            t.set(j,81,1,'smooth_quartz_slab[type=top]')
            gs_step(t,j,80,1,1 if j>0 else 3,True,'polished_diorite')
            t.set(j,80,2,'smooth_sandstone_slab[type=top]')
            gs_step(t,j,79,1,1 if j<0 else 3,True,'smooth_sandstone')
            t.set(j,78,1,'smooth_quartz_slab[type=top]')
        t.set(0,82,1,K)
        t.set(0,81,1,C)
        t.set(0,80,1,'sandstone_wall')
        t.set(0,79,1,C)
        t.set(0,79,2,QT)
        gs_cross(t,76,1,-k)
        t.set(0,75,1,C)
        t.set(0,74,1,'diorite_wall')
        for j in PAIR:
            gs_step(t,j,74,1,1 if j>0 else 3,True,'smooth_sandstone')



def gs_pillar(t):
    # 幸存照片仍见长条立柱的垂花与下端小结。顶瓶按铜版接回。
    t.col(0,69,0,88,J)
    t.set(0,70,1,C)
    for h,m in ((69,G),(71,K),(72,Q),(73,C),(74,CAP),(83,'sandstone_wall'),
                (84,C),(85,K),(86,C),(87,Q),(88,K),(89,Q)):
        t.set(0,h,1,m)
    t.col(0,88,0,90,K)
    t.set(0,90,1,CAP)
    t.set(0,89,2,QT)
    t.set(0,84,2,'smooth_sandstone_slab[type=top]')
    # 柱面下结在座脚上方，顶下花串下垂，中段露出素柱。旧影上的墨号不刻。
    t.set(0,75,1,'diorite_wall')
    t.set(0,76,1,'smooth_quartz_slab')
    t.set(0,82,1,'smooth_sandstone_slab[type=top]')
    t.set(0,88,1,C)
    t.set(0,91,0,C)
    t.set(0,92,0,'sandstone_wall')
    t.set(0,93,0,C)
    t.set(0,94,0,'smooth_sandstone_slab')


def fountain_screen(s):
    """正面五折，屏背只延续压顶、分缝和座脚。端部各两瓶，中间四瓶。"""
    def face(x):
        return round(6*(x/20)**2)
    for x in range(-20,21):
        z=face(x)
        # 柱间正面另起浅框，砌体退到框后；背侧不仿毁后粗石砌墙。
        s.box(x,68,z-1,x,88,z,S)
        for y,m in ((68,G),(69,G),(70,K),(71,S),(72,Q),(87,K),(88,Q),(89,K)):
            s.box(x,y,z-1,x,y,z,m)
        s.set(x,89,z+1,Q)
        s.set(x,87,z+1,'smooth_sandstone_slab[type=top]')
        s.set(x,88,z+1,C if not x%2 else K)
        if (x+4)%8==0:
            s.col(x,73,z-1,86,J)
            s.set(x,88,z-1,C)
        if abs(x)%8!=4:
            s.set(x,69,z+1,G)
            s.set(x,70,z+1,C if x%4==0 else K)
            s.set(x,71,z+1,'smooth_quartz_slab[type=top]')
            s.set(x,72,z+1,Q)
    for c in (-16,-8,0,8,16):
        v=face(c)+1
        for i in range(-3,4):
            # 屏框以下的须弥座、束腰和上托顺弧相接。
            x=c+i
            h=face(x)
            s.box(x,72,min(h,v),x,72,max(h,v),Q)
            s.box(x,73,min(h,v-1),x,86,max(h,v-1),S)
            s.box(x,87,min(h,v),x,87,max(h,v),K)
            s.box(x,88,min(h,v),x,88,max(h,v),C if not i%2 else K)
            s.box(x,89,min(h,v),x,89,max(h,v),Q)
        trophy_screen(s,c,v)
        # 檐下牙子与连续檐线随屏面折转。
        for x in range(c-3,c+4):
            z=face(x)
            s.set(x,89,z+2,'smooth_quartz_slab[type=top]')
            s.set(x,88,z+2,'smooth_sandstone_slab[type=top]' if x%2 else 'sandstone_wall')
        # 五个开光的花心，花环下翻，下部镂空。
        z=face(c)
        for j in PAIR:
            for i in (2,3):
                u=c+i*j
                v=face(u)
                gs_step(s,u,90,v,1 if (i==3)==(j>0) else 3,False,'smooth_sandstone')
                s.set(u,90,v+1,QT)
            s.set(c+j,90,z,'sandstone_wall')
            gs_step(s,c+j,91,z,1 if j<0 else 3)
            s.set(c+2*j,91,face(c+2*j),QT)
        # 每段透孔正上方各有一花结，左右叶卷的低处仍坐在檐头。
        s.set(c,91,z,'smooth_quartz_slab[type=top]')
        s.set(c,92,z,CAP)
        for j in PAIR:
            gs_step(s,c+j*2,90,face(c+j*2)+1,3 if j>0 else 1,False)
            gs_step(s,c+j*3,91,face(c+j*3),1 if j>0 else 3,False,'smooth_sandstone')
        s.set(c,91,z+1,'smooth_sandstone_slab[type=top]')
        s.set(c,92,z+1,QT)
        s.set(c,90,z,'smooth_quartz_slab')
        for j in PAIR:
            gs_step(s,c+j,91,z+1,3 if j>0 else 1,False,'smooth_sandstone')
            gs_step(s,c+2*j,91,face(c+2*j)+1,1 if j>0 else 3,False,'smooth_sandstone')
    for j in PAIR:
        for x in (4,12,20):
            z=face(x)
            gs_pillar(s.at(j*x,z+1))
        # 端柱折向侧面，单列两只瓶头，背后做窄收边。
        s.box(21*j,68,5,21*j,88,6,K)
        gs_pillar(s.at(21*j,6))
        s.set(j*21,89,5,Q)
        s.set(j*21,89,6,K)
        s.set(j*21,90,6,Q)
    gs_screen_return(s,face)


def gs_screen_return(s,face):
    # 1919 年照片仅可见正面的旧砌体与石边。背面用素面接续座脚和压顶，
    # 不把五屏移回后所见的粗石护墙、栏杆、顶残缺或编号移作原制。
    for x in range(-21,22):
        z=face(min(20,abs(x)))-1
        for y,m in ((69,G),(70,K),(71,S),(72,Q),(87,K),(88,Q),(89,K)):
            s.set(x,y,z,m)
        # 露在壁外的两条薄檐随背弧转，转角处向回咬接一格。
        s.set(x,72,z-1,'smooth_quartz_slab[type=top]')
        s.set(x,88,z-1,'smooth_sandstone_slab[type=top]')
        s.set(x,89,z-1,QT)
        if abs(x) in (4,12,20):
            for h in (71,87):gs_step(s,x,h,z-1,2,True,'smooth_sandstone')
            s.set(x,73,z,Q)
            s.set(x,86,z,Q)
        if abs(x)==21:
            s.col(x,73,z,86,J)


def gs_palm(s,u,v):
    # 上部攒花坐在束腰的瓶形柱头上，三柱以折角一根共用。
    for h,m in ((70,Q),(71,C),(72,'diorite_wall'),(73,K),(74,C),(75,'sandstone_wall')):
        s.set(u,h,v,m)
    if v==7:
        s.set(u,70,v+1,G)
        s.set(u,71,v+1,QT)
        s.set(u,72,v+1,'smooth_sandstone_slab[type=top]')
        gs_step(s,u,73,v+1,0,True,'smooth_sandstone')
        s.set(u,74,v+1,'diorite_wall')
    for j in PAIR:
        if s.get(u+j,74,v) is None:
            gs_step(s,u+j,74,v,1 if j<0 else 3,False,'smooth_sandstone')


def gs_balustrade(t):
    """甘博照片与《谁收藏了圆明园》展藏原件，垂花、两叶反卷和斜垂花串之间留透孔。"""
    for x in range(-2,3):
        t.col(x,69,0,70,K)
        t.set(x,70,1,'polished_diorite_slab[type=top]')
        t.set(x,73,0,QT)
        t.set(x,71,0,'smooth_sandstone_slab')
    # 槽中阴影须能透出背景，正面不再叠一层满宽的倒阶。
    for k in PAIR:
        inner=1 if k<0 else 3
        gs_step(t,k,71,0,inner,False,'smooth_sandstone')
        gs_step(t,2*k,72,0,4-inner,True,'smooth_sandstone')
        t.set(k,72,0,'smooth_quartz_slab[type=top]')
        t.set(k,71,1,CAP)
        gs_step(t,k,72,1,inner,True,'smooth_sandstone')
    t.set(0,71,0,C)
    t.set(0,72,0,K)
    t.set(0,71,1,'sandstone_wall')
    t.set(0,72,1,C)
    t.set(0,73,1,QT)
    # 页134展藏栏板，垂花居上，两片卷叶在下心相向归拢。
    # 外缘斜串靠高处，中间花心和花梗不压满下部的透空。
    for k in PAIR:
        gs_step(t,k*2,72,1,1 if k<0 else 3,True,'smooth_sandstone')
        gs_step(t,k,71,1,1 if k>0 else 3,False)
    t.set(0,72,2,'stone_button[face=wall,facing=north]')


def gs_rails(s,k):
    # 从中间折向御座背后，横段的花柱同次段共用。栏脚与矮台齐平。
    gs_balustrade(s.at(11*k,7))
    for u,v in ((14*k,7),(8*k,7),(8*k,4)):
        gs_palm(s,u,v)
    for v in (5,6):
        s.col(k*8,69,v,70,K)
        gs_step(s,k*8,71,v,2 if v==5 else 0,False,'smooth_sandstone')
        gs_step(s,k*8,72,v,0 if v==5 else 2,True)
        s.set(k*8,73,v,QT)


def gs_arm(t,k):
    # 铜版可见向外昂起的扶手、反卷前足和口鼻。只取兽形，不另定种属。
    t.col(0,71,0,73,K)
    t.set(0,71,1,C)
    # 足内外的两道反卷在下承座，在上接向兽面，不将投影当作四条直腿。
    gs_step(t,0,72,1,1 if k<0 else 3,True,'smooth_sandstone')
    t.set(0,73,1,C)
    t.set(0,71,2,'stone_button[face=wall,facing=north]')
    t.set(0,73,2,'stone_button[face=wall,facing=north]')
    gs_step(t,k,71,0,1 if k<0 else 3)
    t.set(k,72,0,'sandstone_wall')
    gs_step(t,k,73,0,1 if k<0 else 3,True,'smooth_sandstone')
    t.box(0,73,-3,0,74,-1,K)
    t.set(0,74,0,C)
    t.set(0,75,0,K)
    # 两侧兽头向外，沿侧向只给短吻，不以扶手的近侧装饰判种。
    t.set(0,75,1,CAP)
    gs_step(t,k,75,0,1 if k<0 else 3,False,'smooth_sandstone')
    t.set(0,74,2,'smooth_sandstone_slab[type=top]')
    t.set(0,75,-1,CAP)
    t.set(0,74,1,'smooth_quartz_slab[type=top]')
    for z in (-1,-2,-3):
        t.set(-k,74,z,CAP)
    gs_step(t,0,75,-2,0,False,'smooth_sandstone')
    t.col(0,75,-3,76,C)
    gs_step(t,0,77,-3,2)
    gs_step(t,k,76,-3,3 if k>0 else 1,True)


def gs_seat(s):
    # 甘博照片的前沿有中垂贝叶和两道反卷，椅背、扶手则依第十六幅。
    s.box(-3,71,5,3,72,9,K)
    s.box(-2,73,5,2,73,5,K)
    for k in PAIR:
        gs_arm(s.at(k*4,9),k)
        # 正面两侧花垂向中间兜转。足内侧的卷瓣与较暗的垂花相隔一折。
        s.set(k*3,71,10,J)
        s.set(k*2,71,10,'chiseled_sandstone')
        gs_step(s,k*3,72,10,1 if k>0 else 3,True,'smooth_sandstone')
        gs_step(s,k*2,72,10,1 if k<0 else 3,False)
        s.set(k*3,71,11,'stone_button[face=wall,facing=north]')
        s.set(k*2,71,11,QT)
        s.set(k*3,73,9,CAP)
        s.set(k*2,73,9,'yellow_carpet')
    # 座前收出三级浅脚踏，第一步从原游览点起。正面仍见两翼束腰。
    # 甘博照倾倒石件仅核中央下垂贝叶、旁卷，几何以图十六正面为主。
    # 中垂贴进三格登座路的立面，半格高差不改，不另添足凳。
    s.set(0,71,11,CAP)
    s.set(0,71,10,C)
    s.set(0,72,9,CAP)
    for k in PAIR:
        s.set(k,71,11,QT)
        s.set(k,71,10,K)
        s.set(k,72,9,QT)
    for x in range(-3,4):
        for z in (6,7,8):
            s.set(x,73,z,'yellow_carpet' if abs(x)<3 else 'orange_carpet')
    # 靠背中间的圆形凸饰、上下两重花结和翻向两侧的弧肩，后边不延伸到屏心。
    for i in range(-3,4):
        h=(81,80,79,77)[abs(i)]
        s.col(i,73,5,h,K)
        if abs(i)<3:
            s.set(i,h,5,C)
            if abs(i)==2:s.set(i,h+1,5,CAP)
    for k in PAIR:
        for y in (75,77,79):
            gs_step(s,k*3,y,5,1 if k<0 else 3,y==75,'smooth_sandstone')
        s.set(k*3,78,5,'sandstone_wall')
        gs_step(s,k*3,80,5,1 if k<0 else 3,True,'smooth_sandstone')
        s.set(k*2,78,6,C)
        s.set(k*2,76,6,'diorite_wall')
        s.set(k*2,75,6,K)
        gs_step(s,k,75,6,1 if k<0 else 3,True)
        for y in (76,78):
            gs_step(s,k,y,6,1 if k<0 else 3,y==76)
        s.set(k,77,6,Q)
        gs_step(s,k,79,6,1 if k>0 else 3,True,'smooth_sandstone')
        gs_step(s,k,80,6,1 if k<0 else 3)
    s.col(0,74,6,80,C)
    s.set(0,76,6,K)
    s.set(0,77,6,AU)
    for k in PAIR:
        s.set(k,77,6,K)
        for h in (76,78):gs_step(s,k,h,6,1 if k<0 else 3,h==76,'smooth_sandstone')
        s.set(k*2,74,6,C)
        gs_step(s,k*2,76,6,3 if k>0 else 1,True,'smooth_sandstone')
        gs_step(s,k*2,78,6,3 if k>0 else 1,False,'smooth_sandstone')
        gs_step(s,k*3,77,6,1 if k>0 else 3,True,'smooth_sandstone')
        s.set(k*3,78,6,'cut_sandstone_slab')
        s.set(k*2,80,6,'sandstone_wall')
        gs_step(s,k*3,79,6,3 if k>0 else 1)
    s.set(0,78,6,K)
    s.set(0,79,6,K)
    s.set(0,80,6,C)


def gs_crane(s,k):
    """以座前两铜鹤衔横杆，喙朝内。长足、后翅、前翅和曲颈各用不同断面。"""
    a=s.at(k*6,8)
    # 第十六幅鹤下细足在座旁收住，足后与折栏间露地。没有可定宽大的石墩。
    # 依两处腿柱做窄承托，足边空隙按通行量取，不据此断原有绕行制度。
    a.set(0,71,0,C)
    gs_step(a,0,71,-1,1 if k<0 else 3,False,'smooth_sandstone')
    gs_step(a,0,71,1,0,False)
    a.set(-k,71,0,'smooth_quartz_slab')
    for y in (72,73):
        a.set(0,y,0,'nether_brick_fence')
        a.set(-k,y,-1,'nether_brick_fence')
    a.set(-k,71,-1,'waxed_exposed_cut_copper')
    a.set(-k,74,-1,'waxed_exposed_cut_copper')
    a.set(-k,74,0,'waxed_exposed_cut_copper')
    a.set(0,74,0,BR)
    # 躯体略向外斜，薄翼从两边上扬。铜的明暗是造型分色。
    a.col(0,75,0,76,'waxed_weathered_cut_copper')
    gs_step(a,-k,75,0,1 if k>0 else 3,True,'waxed_exposed_cut_copper')
    gs_step(a,k,75,0,3 if k>0 else 1,True,'waxed_weathered_cut_copper')
    gs_step(a,k,76,0,1 if k>0 else 3,False,'waxed_exposed_cut_copper')
    a.set(2*k,76,0,'waxed_exposed_cut_copper_slab[type=top]')
    gs_step(a,2*k,77,0,3 if k>0 else 1,False,'waxed_exposed_cut_copper')
    gs_step(a,k,77,0,1 if k>0 else 3,True,'waxed_weathered_cut_copper')
    a.set(-k,75,-1,'waxed_weathered_cut_copper')
    gs_step(a,-k,76,-1,3 if k>0 else 1,False,'waxed_cut_copper')
    a.set(-2*k,76,-1,'waxed_cut_copper_slab[type=top]')
    gs_step(a,-2*k,77,-1,3 if k>0 else 1,False,'waxed_exposed_cut_copper')
    a.set(-2*k,78,-1,'waxed_exposed_cut_copper_slab')
    a.set(-k,77,-1,'waxed_weathered_cut_copper_slab')
    gs_step(a,0,75,1,0,True,'waxed_weathered_cut_copper')
    a.set(0,76,1,'waxed_exposed_cut_copper')
    a.set(k,76,1,'waxed_weathered_cut_copper_slab[type=top]')
    a.col(0,77,1,78,'mud_brick_wall')
    gs_step(a,0,79,1,1 if k<0 else 3,True,'waxed_exposed_cut_copper')
    a.set(-k,79,1,'waxed_exposed_cut_copper_slab[type=top]')
    a.set(-k,79,0,'waxed_exposed_cut_copper_slab[type=top]')
    a.set(-k,80,0,'mud_brick_wall')
    a.set(-k,81,0,'waxed_exposed_copper')
    a.set(-k,81,1,'polished_blackstone_button[face=wall,facing=north]')
    a.set(0,81,0,'waxed_exposed_cut_copper_slab')


def crane_canopy(s):
    # 资料152文件页225和第十六幅。座背的卷顶两侧向前探，黄绸自前沿至横杆约一格。
    for k in PAIR:gs_crane(s,k)
    for x in range(-4,5):
        if abs(x)<4:
            s.set(x,81,6,K if abs(x)!=2 else C)
            gs_step(s,x,81,7,0,True,'smooth_sandstone')
            s.set(x,81,8,BR)
            if abs(x)>=2:s.set(x,82,7,'yellow_carpet')
            if abs(x)<2:s.set(x,82,8,'yellow_wool')
        else:
            s.set(x,81,8,'waxed_cut_copper')
    for k in PAIR:
        gs_step(s,k,82,6,1 if k<0 else 3)
        s.set(2*k,82,6,CAP)
        s.set(3*k,80,7,'smooth_quartz_slab[type=top]')
    s.set(0,82,6,C)
    # 另扫本170可数出十一垂，超高清本200有一垂压在折缝里。
    # 五色见记述。间以细链保留独立垂线，色序、六棱截面的简化和用链均为转译。
    for x in range(-5,6):
        if x%2:
            s.set(x,80,8,'mud_brick_wall' if abs(x)==5 else 'chain[axis=y]')
            s.set(x,79,8,'chain[axis=y]')
        else:
            col=('red','orange','yellow','green','purple')[x//2+2]
            s.set(x,80,8,col+'_terracotta')
            s.set(x,79,8,col+'_stained_glass_pane')
    # 横杆两端的卷头与小尖钮。鹤颈在垂线前弯入，留出眼与喙。
    for k in PAIR:
        s.set(5*k,80,9,'mud_brick_wall')
        s.set(4*k,82,8,'mud_brick_wall')
        s.set(4*k,83,8,'waxed_cut_copper_slab')
        gs_step(s,3*k,82,8,1 if k>0 else 3,False,'waxed_exposed_cut_copper')
        # 两端向外开，中央束起。中部上收是图上叠影可见的轮廓，层次推拟。
        gs_step(s,2*k,82,8,1 if k<0 else 3,False,'smooth_sandstone')
        gs_step(s,k,83,8,1 if k<0 else 3,False,'smooth_sandstone')
        s.set(k,82,7,'yellow_wool')
        s.set(k,83,7,'yellow_carpet')
    s.set(0,82,7,'yellow_wool')
    s.set(0,83,7,'yellow_wool')
    s.set(0,83,8,'yellow_terracotta')
    s.set(0,84,7,'waxed_exposed_cut_copper_slab')
    s.set(0,84,8,'waxed_cut_copper_slab')


def viewing_path(s):
    from zones.baroque57 import works
    assert s.pos(0,0)==(4204,696)
    works(s.b)
    gs_inner_gates(s.b)


def gs_inner_gates(b):
    """图48墙上两座矩形门，十六幅由前券内望弧阶。只收阶肩、墙脚及门后短径。"""
    for side in PAIR:
        mid=4204+49*side
        for hand in PAIR:
            # 末档半石曾压去整块墙脚。东门东翼退后一格，门前这一格仍是踏面。
            if not (side>0 and hand>0):
                b.set(mid+6*hand,69,708,G)

            # 柱座之前的外两列原来从70直上71。按弧鼻横向收住第四级，
            # 外缘向北多伸一格起步。边条石色与露明宽度是格化取舍。
            x=mid+5*hand
            b.set(x,68,703,S)
            b.set(x,69,703,'polished_diorite_slab')
            b.set(x,69,704,G)
            b.set(x,70,705,'polished_diorite_slab')
            b.set(mid+4*hand,70,705,QT)

        # 夹门背后各九格宽的旧梯落在五格横路尽端。临堂一侧已有铺地，
        # 只接外侧两列草地至异色收边。脚高仍69，保留原来两侧的转向。
        for j in (3,4):
            for z in range(714,720-j):
                b.set(mid+side*j,68,z,G if j+z==719 else 'polished_andesite' if z==714 else 'smooth_stone')


def gs_terrace(s):
    """图十六与图77。四层踏边中央外鼓，越向两端越收窄，直角收头，通向两侧低栏。"""
    for x in range(-14,15):
        a=abs(x)
        # 由最外一层到台面各退一格，两端的短踏步另缩一格。
        rim=(17,17,17,17,16,16,15,15,14,14,13,13,12,12,11)[a]
        for z in range(2,18):
            if z<7 and a>8:continue
            if z<round(6*(x/20)**2)+2:continue
            n=sum(z<=rim-i and a<=14-i for i in range(4))
            if 7<=z<=8 and a>=8:n=4
            if not n:continue
            y=68+n//2
            if n>1:
                mat=G if z<12 and (z in (5,10) or a in (3,7,12)) else K if z<=11 else Q
                s.col(x,69,z,y,mat if n==4 else Q)
            if n%2:s.set(x,y+1,z,QT)
            elif z==rim-n+1:s.set(x,y,z,Q)
    # 竖直栏脚后的石铺和台旁收头，不向弧形大道增铺带有高度的踏面。
    for k in PAIR:
        for x in range(9,15):
            for v in range(4,7):
                if v>round(6*(x/20)**2)+1:
                    s.col(x*k,69,v,70,K)
    s.box(-1,70,11,1,70,13,Q)
    s.col(0,69,12,70,G)  # 原御座游览点的座脚和踏石整列保留。


def gs_vessel(t):
    """两肩有盖立器。铜版可辨方石座、圆盘、兽首衔环和屈足。用途、材质、背足数未明。"""
    # 下枋、收颈、腹面花叶和上枋分开。维持方座五格原宽、托盘及钮顶标高。
    t.box(-2,68,-2,2,69,2,G)
    t.box(-1,70,-1,1,72,1,S)
    for i in range(4):
        a=t.at(0,0,i)
        for x in range(-1,2):
            gs_step(a,x,70,2,0,True,'smooth_sandstone')
            a.set(x,71,2,C if x==0 else K)
            gs_step(a,x,72,2,0,True)
            a.set(x,73,2,QT)
        gs_step(a,2,70,2,0,True,'smooth_sandstone')
        a.set(2,71,2,J)
        gs_step(a,2,72,2,0,False)
        a.set(2,73,2,CAP)
    for k in PAIR:
        t.set(k,71,2,'smooth_sandstone_slab[type=top]')
        gs_step(t,k,72,2,1 if k<0 else 3,True)
        gs_step(t,k,71,3,1 if k>0 else 3,False,'smooth_sandstone')
    # 盖器下的方座正面，双叶相背、下垂一结，底沿比束腰低一层。
    # 取叶脉和收分。铜版未给器名与材质，不由盖钮推定焚香功能。
    t.set(0,71,3,C)
    t.set(0,70,3,'smooth_sandstone_slab[type=top]')
    t.set(0,72,3,'smooth_quartz_slab')
    for k in PAIR:
        gs_step(t,k,72,3,1 if k<0 else 3,True,'smooth_sandstone')
        t.set(2*k,71,3,'smooth_sandstone_slab[type=top]')
    # 承盘后沿半格。保留两前一后投影，兽足下承屈膝和向外探出的趾。
    t.box(-1,73,-1,1,73,1,BR)
    t.set(0,73,-2,'waxed_exposed_cut_copper_slab[type=top]')
    for k in PAIR:
        t.set(k,74,1,'mud_brick_wall')
        gs_step(t,k,75,1,1 if k<0 else 3,True,'waxed_cut_copper')
    t.set(0,74,-1,'mud_brick_wall')
    t.set(0,75,-1,'waxed_exposed_cut_copper')
    t.col(0,75,0,78,BR)
    # 腹心垂饰、两兽面前伸，盖沿内收，顶珠下留细颈。
    for i in range(4):
        a=t.at(0,0,i)
        a.set(0,76,1,'waxed_weathered_cut_copper')
        if i:
            a.set(0,77,1,'waxed_cut_copper')
            gs_step(a,0,78,1,0,False,'waxed_exposed_cut_copper')
        a.set(1,76,1,BR)
        a.set(1,77,1,'waxed_exposed_cut_copper_slab[type=top]')
    for k in PAIR:
        inward=1 if k<0 else 3
        gs_step(t,2*k,76,0,inward,True,'waxed_exposed_cut_copper')
        t.set(2*k,77,0,'waxed_weathered_cut_copper_slab')
        gs_step(t,k,78,0,inward,False,'waxed_cut_copper')
    t.set(0,79,0,'mud_brick_wall')
    t.set(0,80,0,'waxed_cut_copper_slab')
    # 图十六两器都能辨出盖下双面，与腹侧较低的长吻分层。省去难分的耳鼻细刻。
    # 兽足以腿中段内折、趾向外伸，腹前有另垂的一道环状暗边。
    for k in PAIR:
        inside=1 if k<0 else 3
        gs_step(t,k,78,1,inside,True,'waxed_exposed_cut_copper')
        t.set(k,78,2,'waxed_cut_copper_slab')
        t.set(k,77,2,'mud_brick_wall')
        gs_step(t,2*k,76,2,inside,True,'waxed_exposed_cut_copper')
        t.set(k,76,2,'mud_brick_wall')
    t.set(0,76,2,'waxed_exposed_cut_copper_slab')
    # 两器独立铺方，铜版图十六下框可见斜纹底边。只在原草地顶层镶边，不抬步。
    for i in range(4):
        face=t.at(0,0,i)
        for j in range(-3,3):
            face.set(j,68,3,C if j==-3 else K if j%2 else G)
    # 方座侧面与正面花叶分作两框，内短边见一点凹心。
    for k in PAIR:
        f='west' if k>0 else 'east'
        t.set(3*k,71,0,'stone_button[face=wall,facing='+f+']')
        for j in PAIR:
            t.set(2*k,71,j,'smooth_sandstone_slab[type=top]')
            gs_step(t,2*k,72,j,2 if j<0 else 0,True,'smooth_sandstone')
    # 承盘在方座上四角退入，前弧下有一列垂珠。以三前两侧标节奏，不按图点数。
    for k in range(-1,2):
        t.set(k,73,2,BR)
        t.set(k,73,3,'birch_button[face=wall,facing=north]')
    for k in PAIR:
        t.set(2*k,73,0,BR)
        f='west' if k>0 else 'east'
        t.set(3*k,73,0,'birch_button[face=wall,facing='+f+']')
        # 足趾在盘上压低，膝后退。腹侧凸面下端另垂，留中心的盘上透空。
        t.set(k,74,2,'waxed_cut_copper_slab')
        t.set(2*k,76,1,'waxed_weathered_copper')
        t.set(3*k,76,1,'oak_button[face=wall,facing='+f+']')
    # 胸前束花与两侧兽面有高度差，两边绳结托上部。纹样只取起伏。
    t.set(0,77,1,BR)
    t.set(0,77,2,'birch_button[face=wall,facing=north]')
    t.set(0,78,1,'waxed_exposed_cut_copper_slab[type=top]')


def gs_obelisk(t):
    """十六幅，塔与两盆剪树共一长台。保持原塔心、阶前视线和靠角门的走道。"""
    # 两幅铜版的下枋外角都收向御座。下座移一格，台沿与两盆树保持原位。
    inner=1 if t.x>4204 else -1
    foot=t.at(inner,0)
    foot.box(-2,69,-2,2,70,2,S)
    t.box(-2,71,-2,2,71,2,S)
    for k in PAIR:
        foot.box(-2,69,2*k,2,69,2*k,G)
        for z in (-1,0,1):gs_step(foot,3*k,70,z,3 if k>0 else 1,True,'smooth_sandstone')
        t.box(-2,71,2*k,2,71,2*k,Q)
        t.box(4*k,71,-2,4*k,71,2,'smooth_quartz_slab[type=top]')
        # 靠屏一侧的北角与折返石柱共边，收去一格。
        t.box(5*k,71,-2,5*k,71,1 if (t.x-4204)*k>0 else 2,'smooth_quartz_slab[type=top]')
        for z in range(-2,3):
            gs_step(t,3*k,71,z,3 if k>0 else 1,True,'smooth_sandstone')
        t.box(-3,71,k*3,3,71,k*3,'smooth_quartz_slab[type=top]')
        # 北沿两侧在转角处退一格，保留台旁通路。
        foot.set(k,70,2,C)
        gs_step(foot,k,69,3,3 if k>0 else 1)
        # 两边各一座束腰花盆，盆口露一干，下宽上窄三簇。品种、颜色推拟。
        c=4*k
        t.set(c,72,0,'sandstone_wall')
        t.set(c,73,0,K)
        for h in (74,76,78):
            t.set(c,h,0,L)
            if h<78:t.set(c,h+1,0,'spruce_fence')
        for j in PAIR:
            t.set(c,74,j,L)
            t.set(c+j,74,0,L)
        t.set(c,76,1,L)
        # 侧卷低座高一格，上层伸出盘口。四盆在同一条台沿，不下堵台边的窄路。
        for side in PAIR:
            d=1 if side<0 else 3
            gs_step(t,c+side,72,1,d,False,'smooth_sandstone')
            gs_step(t,c+side,73,0,d,True,'smooth_sandstone')
        t.set(c,72,1,C)
        t.set(c,73,1,'smooth_quartz_slab[type=top]')
        # 顶簇狭长，下簇横伸，后枝折入上一级。标高仍取原图上塔高的约三分之二。
        t.set(c,77,-1,L)
        t.set(c,78,-1,L)
    foot.set(0,70,2,C)
    # 北望南，图上长台下口内收、外端斜出，上沿压一条横向花带。
    # 两侧倒阶承接由窄至宽的石面，正面小钮与下枋同移。
    for k in PAIR:
        foot.set(2*k,70,2,K)
        foot.set(2*k,70,3,'birch_button[face=wall,facing=north]')
        gs_step(t,2*k,71,3,3 if k>0 else 1,True,'smooth_sandstone')
        gs_step(foot,k,70,3,3 if k>0 else 1,True,'smooth_sandstone')
    foot.set(0,70,3,C)
    foot.set(0,70,4,'stone_button[face=wall,facing=north]')
    # 从长台面到顶珠共十格半。铜版近足、圈心约落在向上两格、六格处。
    # 束腰向上收，再以薄挑沿托塔足。相邻盆下保持独立的卷座。
    t.box(-1,72,-1,1,72,1,K)
    t.box(-1,73,-1,1,73,1,Q)
    for i in range(4):
        a=t.at(0,0,i)
        a.set(0,72,1,C if i!=2 else K)
        a.set(0,73,1,G)
        if i in (0,2):
            for k in PAIR:
                gs_step(a,k,72,2,1 if k<0 else 3,True,'smooth_sandstone')
                a.set(k,73,2,QT+'[type=top]')
            a.set(0,72,2,C if i==0 else K)
            a.set(0,73,2,QT+'[type=top]')
        else:
            a.set(0,72,2,'smooth_quartz_slab[type=top]')
    # 四角足跟与前探的趾分开。只刻正面能读出的爪尖，后足数沿四隅承托推拟。
    for i in range(4):
        a=t.at(0,0,i)
        a.set(1,74,1,'diorite_wall')
    for k in PAIR:
        t.set(k,74,2,'smooth_sandstone_slab')
    # 下口宽、上口窄，塔心和盆树间距不动。两翼内侧也能看到对应的小圈。
    t.box(-1,75,-1,1,76,1,Q)
    t.col(0,77,0,79,J)
    for i in range(4):
        a=t.at(0,0,i)
        a.set(1,77,1,'smooth_quartz_slab')
        a.set(0,77,1,Q)
        gs_step(a,0,78,1,0)
        if i==2:
            continue
        a.set(0,75,1,C if not i else K)
        a.set(0,76,1,'chiseled_sandstone')
        a.set(0,77,1,C)
        if not i:
            a.set(0,78,1,K)
            a.set(0,76,2,'birch_button[face=wall,facing=north]')
            a.set(0,77,2,'stone_button[face=wall,facing=north]')
            a.set(0,79,1,'birch_button[face=wall,facing=north]')
        else:
            f='east' if i==1 else 'west'
            a.set(0,77,2,'stone_button[face=wall,facing='+f+']')
    t.set(0,80,0,'sandstone_wall')
    t.set(0,81,0,Q)
    t.set(0,82,0,QT)


def gs_verges(s):
    """图十六门前。沿既有路床收边，不重放斜门、台基、门后夹道或沿路花坛。"""
    # 从座心往外量横距，纵数用全园 Z。旧直门与斜门路床的转弯位置不同。
    def stone(u, z, mat, prior):
        for k in PAIR:
            if s.get(k*u,68,696-z) in prior and s.get(k*u,69,696-z) in (None,A):
                s.set(k*u,68,696-z,mat)

    # 中路的石子在两弯之间折回，止于座前第一阶。
    pebble='cobblestone'
    for z in range(664,679):
        stone(4,z,pebble,('andesite',))
    if s.get(5,68,31)!=G:
        # 直门旧弧沿用原石边宽度。避开定点的踏石，保留原标高。
        for u in range(5,31):
            for z in range(666,679):
                if (u,z) not in ((9,674),(28,672)):
                    stone(u,z,pebble,('andesite',))
        return

    # 斜门前弧。卵石缘外尚有细线。同列已有卵石处保留外圈条石。
    # 两端并入梯帮。东器正面及两处近看点的脚石不动。
    for u in range(3,36):
        for start,stop in ((665,669),(673,677)):
            run=[z for z in range(start,stop+1) if s.get(u,68,696-z) in (G,pebble)]
            if len(run)==1 and (u,run[0])!=(17,666):
                stone(u,run[0],pebble,(G,))
    # 靠近东器的定点踏石，石子从其后绕一格。虚实交替的弧尾接上梯帮。
    stone(17,667,pebble,(Q,))
    stone(17,668,Q,(K,))
    stone(30,676,pebble,(G,))
    stone(34,670,pebble,(G,))
    # 每侧六个方心。中道外边先连成直线，五条横缝按弧向外逐渐斜收。
    for z in range(667,672):
        stone(3,z,Q,(K,))
        stone(5,z,K,(Q,))
    stone(4,671,K,(pebble,))
    stone(4,672,Q,(pebble,))
    seams=((10,668,671),(16,668,671),(21,669,672),(20,672,672),
           (26,670,673),(25,673,673),(31,671,674),(30,674,674))
    for u,lo,hi in seams:
        for z in range(lo,hi+1):
            stone(u,z,Q,(K,))

    # 篱下透出两列细干。侧排以窄木表现，保留内排、原根脚及叶冠高。
    # 不收紧贴券门的第一列，也不在树篱与方塔之间添枝。
    for k in PAIR:
        for i in (2,4,6,8,10):
            u=k*(36-round(i/3))
            for j in PAIR:
                if s.get(u+j,74,8-i)=='spruce_log' and s.get(u+j,75,8-i)==L:
                    s.set(u+j,74,8-i,'spruce_fence')

        # 第十六幅及填彩本。内篱下的土坡斜落向台前，保留塔外的平地与两端通路。
        # 仅衔接斜门原有土肩，限定在门内朝池的一侧。覆土宽度按本图格距收分。
        for i in range(11):
            z=8-i
            edge=35-round(i/3)
            if s.get(k*edge,75,z)!=L or s.get(k*edge,73,z) not in ('dirt','grass_block'):
                continue
            for d in range(1,5):
                u=edge-d
                top=min(73-d,68+2*(u-30))
                if top<=68:break
                x=k*u
                if any(s.get(x,y,z) not in (None,A,'dirt','grass_block') for y in range(68,75)):
                    continue
                if s.get(x,top,z) not in (None,A):continue
                if top>69:s.col(x,69,z,top-1,'dirt')
                s.set(x,top,z,'grass_block')


def gs_lower_apron(s):
    # 观水法朝北。图十六两段花栏之下是实心石台，甘博旧影及图77核对屏脚。
    # 止于 Y70，保留花栏、折屏、立器的替换格和所有踏面高度。
    for k in PAIR:
        # 台后内角随屏收分。九格处原落下整两格，四邻均为台石。
        s.col(9*k,69,3,70,K)
        # 压条下半格在内侧落到台身，外侧仍见出沿。两端做平直的抹头。
        for x in range(9,14):
            s.set(x*k,70,8,'smooth_sandstone_stairs[half=top,facing=south]')
        for x in (8,14):
            s.set(x*k,69,8,Q)
            s.set(x*k,70,8,K)
        # 边扇下枋在第十六图中露于花柱外侧，横框中一花，角柱脚另设小框。
        # 保留原中心刻石，以两色压边，两隅退进随现有屏脚，不把背墙作正面。
        for x,v in ((15,4),(17,5),(18,6),(19,6)):
            s.set(x*k,70,v,Q if x!=19 else 'chiseled_sandstone')
        # 两边立器后、台肩与屏之间可见错缝铺石，至旧通道南边即止。
        # 原立器铺方、弧路和塔下草基均不叠铺。板幅与分缝推拟。
        for v,end in ((5,15),(6,17),(7,19),(8,19)):
            for x in range(15,end+1):
                s.set(x*k,68,v,G if x==15 or x==end or (x+2*v)%4==0 else K)


def gs_step_border(s):
    # 第十六图。御道两侧卵石到此收住，阶前是短直缝的铺边，向外接盖器座。
    # 沿原四级下口布石。折处多一块使斜带不只角接，边宽和分缝推拟。
    for k in PAIR:
        for v, a, b in ((17,5,6), (16,6,8), (15,8,10), (14,10,12), (13,12,13)):
            for u in range(a,b+1):
                s.set(k*u,68,v,K if u==b else S)
        # 最下一层半阶下也用石托住。盖器原铺方止于 v=10，保留全幅。
        for u in range(4,14):
            s.set(k*u,68,18-u//2,K)
        s.set(k*14,68,9,G)
        # 侧面一列齐地接旧石坪，不升阶面、不增通口。
        for u in range(15,20):
            s.set(k*u,68,9,G if u in (15,19) else K)


def throne(s):
    # 局部原点 (4204,696)，正面朝北。保留原站位和屏柱轴距。先落踏步、后嵌屏、栏与宝座。
    viewing_path(s)
    gs_terrace(s)
    fountain_screen(s)
    for k in PAIR:
        gs_rails(s,k)
        gs_vessel(s.at(17*k,13))
        gs_obelisk(s.at(25*k,2))
    gs_seat(s)
    crane_canopy(s)
    gs_lower_apron(s)
    gs_step_border(s)
    s.mark('观水法·御座',0,12,71)


def hai_west_returns(b):
    """海晏堂西庭的贴壁花框，东水车房及西塔池之间的分界。"""
    t=Site(b,0,0)
    # 第十幅两边框心完整，方柱脚有两道出头，柱间上悬垂花。借原墙九格分档。
    # 北墙向南、南墙向北。两段仅在旧墙内皮起一格，不凿框心或改动墙顶。
    for x0,z in ((3839,581),(3836,707)):
        # 另本南墙脚下长边石，外接斜缝。贴墙三列与旧地齐平，铺地不向池座延伸。
        step=1 if z==581 else -1
        for u in range(55):
            x=x0+u
            t.set(x,68,z,G)
            for j in (1,2):
                t.set(x,68,z+j*step,K if (u+j)%4==0 else T)
        for i in range(7):
            x=x0+i*9
            t.set(x,69,z,G)
            t.set(x,70,z,K)
            t.col(x,71,z,74,J)
            t.set(x,75,z,C)
            t.set(x,76,z,CAP)
            if i==6:break
            for j in (1,8):
                fw_step(t,x+j,69,z,3 if j==1 else 1,False,'smooth_sandstone')
                fw_step(t,x+j,75,z,3 if j==1 else 1,True,'smooth_sandstone')
            for j in range(2,8):
                t.set(x+j,75,z,'smooth_sandstone_slab[type=top]')
            # 柱首小方花与框心下垂的成对卷叶分开。
            for j in (4,5):
                fw_step(t,x+j,75,z,1 if j==4 else 3,True)
                t.set(x+j,74,z,'sandstone_wall')
                fw_step(t,x+j,73,z,1 if j==4 else 3,True,'smooth_sandstone')
                t.set(x+j,72,z,'smooth_sandstone_slab[type=top]')

    # 图91、卷首图。接原西塔曲墙的西北折角和两条长墙。
    # 正路留原中口，北侧旧夹道三格照旧能走，压顶下以素过梁让行。
    wall(t,4112,581,4112,585)
    wall(t,4112,589,4112,596)
    for z in range(586,589):
        t.set(4112,74,z,G)
        t.set(4112,75,z,S)
        t.set(4112,76,z,Y)
        t.set(4112,77,z,CAP)
    wall(t,4112,654,4112,707)

    # 图47、48、91。南头先向池边折再转入观水法旧篱。版画可见篱下明隙。
    # 曲折和树高随现有株列推拟，收在旧篱前一格，篱脚原坡不动。
    row=[(x,654) for x in range(4113,4119)]
    x=4118
    for z in range(655,681):
        end=4118+round(9*sin((z-654)*pi/52))
        row.append((x,z))
        if end!=x:
            row.append((end,z))
            x=end
    for i,(x,z) in enumerate(row):
        if not i%2:
            t.set(x,69,z,'spruce_fence')
        t.col(x,70,z,76+max(0,(z-666)//4),L)


def fountain_walls(s):
    # 图73。院墙从两座附院外南伸，到月台下向外折，两翼曲墙围在塔池以北。
    # 台侧留原来进出的夹路。侧向通口为兼顾现状留设，通道宽度按格网取整。
    for k in PAIR:
        shoulder=-64 if k<0 else -60
        wall(s,70*k,-140,70*k,shoulder)
        wall(s,100*k,shoulder,70*k,shoulder)
        wall(s,70*k,-52,70*k,-47)
        wall(s,70*k,-47,92*k,-47)
        wall(s,92*k,-47,92*k,-10)
        s.path(92*k,-57,48*k,-57,1)
        s.path(48*k,-57,48*k,-49,1)
        for x in range(39,93):
            z=-45+round(35*(1-sqrt(max(0,1-((x-39)/53)**2))))
            next_z=-45+round(35*(1-sqrt(max(0,1-((x-38)/53)**2))))
            s.box(x*k,69,next_z,x*k,76,z,S)
            s.box(x*k,69,next_z,x*k,70,z,G)
            s.box(x*k,77,next_z,x*k,77,z,K)
            s.box(x*k,78,next_z,x*k,78,z,CAP)
            if (x-39)%8==0:
                s.col(x*k,69,z+1,76,J)
                s.set(x*k,76,z+1,C)
                s.set(x*k,77,z+1,Q)
    yuan_north_coping(s.at(0,-140))


def yuan_north_coping(s):
    # 十四幅，远瀛观两翼长墙齐檐转出。五间北墙按晚图闭合，背檐线脚类推。
    # 仅收原墙顶的两层，不改上皮、墙脚或夹路。两端在相邻墙头前收住。
    def trim(x,z,face):
        if s.get(x,75,z)==C:
            s.set(x,75,z,S)
        s.set(x,76,z,f'smooth_sandstone_stairs[facing={face},half=top]')
    # 内折与外折的角格均朝北，由连接处理按相邻梯块方向合角。
    for x in range(-70,71):
        trim(x,0,'north')
    for k in PAIR:
        run=76 if k<0 else 80
        for z in range(1,run):
            trim(70*k,z,'west' if k<0 else 'east')
        for x in range(70,100):
            trim(x*k,run,'north')


def tower_paving(s):
    # 第十五幅地面。中央纵横相交，塔池外各绕一周，砖心、白线与碎石边带分层。
    for k in PAIR:
        for z in range(-25,26):
            for x in range(36,87):
                r=hypot(x-61,z)
                if not 17.6<=r<25.5: continue
                a=atan2(x-61,z)*16/pi
                if r>=24.5 or r<18.5:
                    mat='andesite'
                elif r<19.5 or r>=23.5 or abs(a-round(a))<.11:
                    mat=Q
                else:
                    mat=K
                s.set(k*x,68,z,mat)
    for z in range(-3,8):
        for x in range(-41,42):
            d=abs(z-2)
            if hypot(abs(x)-61,z)<24 and d>=4: continue
            if d==5 and abs(x)<=3: continue
            mat='andesite' if d==5 else Q if d==4 or x%5==0 else K
            s.set(x,68,z,mat)
    for z in range(-8,36):
        for x in range(-4,5):
            if -2<=z<=6: continue
            mat='andesite' if abs(x)==4 else Q if abs(x) in (1,3) or z%5==2 else K
            s.set(x,68,z,mat)


def scroll_bed(t):
    # 以干为心，铜版十五、十六中的细边、左右回勾和分离种植的花丛。
    # 刻线只能确定卷草轮廓，石边和剪篱的分配按方块尺度转译。
    frame=set()
    for k in PAIR:
        for j in PAIR:
            spine=((0,5),(4,5),(6,4),(7,2),(9,2),(10,3),(11,3),(12,2),(12,1),(11,0))
            for a,c in zip(spine,spine[1:]):
                frame.update((k*x,j*z) for x,z in segment(*a,*c))
    for x,z in sorted(frame):
        t.set(x,68,z,'moss_block')
        t.set(x,69,z,'oak_leaves[persistent=true]')
    for x,z in sorted(border(frame)):
        t.set(x,68,z,S)
    for k in PAIR:
        for j in PAIR:
            for x,z in ((3,2),(8,5),(13,4)):
                for u,v in sorted(oval(k*x,j*z,1)):
                    t.set(u,68,v,'grass_block')
                    if (u,v)==(k*x,j*z):
                        t.set(u,69,v,'flowering_azalea_leaves[persistent=true]')
                    elif (u+v)%2:
                        t.set(u,69,v,'pink_tulip' if x==3 else 'allium')
                    else:
                        t.set(u,69,v,'white_tulip')
        for x,z in ((5,0),(10,0)):
            t.set(k*x,68,z,'grass_block')
            t.set(k*x,69,z,'azalea_leaves[persistent=true]')
    # 两个方向都能数到八盘一尖。定干、盘距、冠径按塔高与通视折算。
    t.disk(0,68,0,2,'moss_block')
    for y,r in ((73,5),(78,4),(82,3),(86,3),(90,3),(94,2),(98,2),(101,2)):
        t.disk(0,y,0,r,L)
        t.disk(0,y+1,0,r-1,L)
        if r>3: t.disk(0,y+2,0,r-2,L)
    t.disk(0,104,0,1,L)
    t.disk(0,105,0,1,L)
    t.set(0,106,0,L)
    t.col(0,69,0,104,'spruce_log')


def waterworks(b):
    s=Site(b,*P(1115,449))
    s.path(-93,0,103,0,3)
    s.path(0,-8,0,32,3)
    tower_paving(s)
    for k in PAIR:
        dashui_tower_pool(s.at(k*61,0))
        scroll_bed(s.at(k*24,15))
    fountain_walls(s)
    hai_west_returns(b)
    dog_pool(s.at(0,-23))
    throne(s.at(0,52,2))
    gs_verges(s.at(0,52,2))
    s.mark('大水法',0,3)
    basin_stone(s.at(0,-23))
    dashui_apron(s.at(0,-23))
    dashui_crest(s.at(0,-23))
    fine=getattr(b,'hide_dog_pool',False)
    dashui_lip(s.at(0,-23),fine)
    if not fine:
        hunting_water(s.at(0,-18))
        hunt_detail(s.at(0,-18))
    from zones.spire51 import native
    for k in PAIR:
        native(s.at(k*61,0),k,getattr(b,'hide_spires',False))
    yuan_east_close(b)


def yuan_east_close(b):
    """东隔墙南回篱、两塔池北弧篱与远瀛观夹道回墙。保留原中口和两处侧道。"""
    t=Site(b,0,0)
    # 图73的两个短折在门内侧。图91不细画侧道，依既有横墙放样，北门、桥均不据早图复设。
    for k in PAIR:
        x=4204+k*87
        z=580 if k<0 else 584
        wall(t,x,z+6,x,z+1)
        for u in range(-4,5):
            for v in range(586,z+11):
                # 东侧从墙头绕回，西侧只需加宽端头。原门下不另开洞。
                if v<=588 or abs(u)>=2 or v>=z+8:
                    t.set(x+u,68,v,G if abs(u)!=4 and v!=z+10 else 'andesite')
        t.set(x,68,z+7,K)
    # 第十五幅，塔北曲墙前石脚、露干和剪平的篱脊。按既有曲墙最外沿排，不埋柱身。
    for k in PAIR:
        row=[]
        prev=600
        for i in range(40,92):
            x=4204+k*i
            front=599+round(35*(1-sqrt(max(0,1-((i-38)/53)**2))))
            if (i-39)%8==0:
                front=max(front,600+round(35*(1-sqrt(1-((i-39)/53)**2))))
            z=max(prev,front+1)
            if prev<z:
                row.extend((x-k,v) for v in range(prev+1,z+1))
            row.append((x,z))
            prev=z
        # 图91，墙头转回。避开原有塔池圆路，中口宽度不缩。
        row.extend((4204+k*i,635) for i in range(89,86,-1))
        for i,(x,z) in enumerate(dict.fromkeys(row)):
            t.set(x,69,z,G)
            t.set(x,70,z,'stone_bricks')
            t.set(x,71,z,K)
            if i%2==0:
                t.set(x,72,z,'spruce_fence')
            t.col(x,73,z,79,L)
            if z<618 and t.get(x,78,z+1) in (A,None):
                t.set(x,78,z+1,L)
    # 图91和第十六幅。贴东墙的南折与观水法既有篱端相接，不垫高地面。
    row=[(x,657) for x in range(4295,4289,-1)]
    x=4290
    for z in range(658,681):
        u=4290-round(9*sin((z-657)*pi/46))
        row.append((x,z))
        if u!=x:
            row.append((u,z))
            x=u
    for i,(x,z) in enumerate(row):
        if not i%2:
            t.set(x,69,z,'spruce_fence')
        t.col(x,70,z,76+max(0,(z-666)//4),L)

    # 十四、十五幅两翼墙内可辨分叉高树。树干不在台栏内，距旧门前和旧路均留出空地。
    grove=((4246,555,81,1),(4263,555,80,-1),(4247,573,82,-1),(4264,570,81,1),
           (4144,557,82,-1),(4163,555,80,1),(4149,573,80,1),(4164,570,81,-1))
    for x,z,h,d in grove:
        tree=t.at(x,z)
        tree.col(0,69,0,h-1,'oak_log')
        for a,c,y in ((d*3,1,h-2),(-d*2,-2,h-1),(0,0,h+2)):
            if a:
                dx=1 if a>0 else -1
                tree.line(0,h-6,0,dx,h-6,0,'oak_log[axis=x]')
                tree.line(dx,h-6,0,dx,h-4,0,'oak_log')
                tree.line(dx,h-4,0,a,h-4,0,'oak_log[axis=x]')
                tree.line(a,h-4,0,a,h-4,c,'oak_log[axis=z]')
                tree.col(a,h-4,c,y-1,'oak_log')
            for u in range(-3,4):
                for v in range(-3,4):
                    for j in range(-3,4):
                        if 5*(u*u+v*v)+4*j*j>42+((x+u*3+v*5+j)%7):
                            continue
                        if tree.get(a+u,y+j,c+v) in (A,None):
                            tree.set(a+u,y+j,c+v,'oak_leaves[persistent=true]')


def dashui_crest(s):
    """第十五幅。柱头间距三十格，花冠约六格宽，狮面以上至冠心约十七格。"""
    # 背石由两肩向内束腰，再外展作七个瓣头；垂花与下层三瓣在前一层。
    # 不照残拱的断口降顶，也不把远瀛观屋顶当作龛冠。
    for y,r in enumerate((3,3,3,3,2,2,3,3,3,2,1),96):
        for x in range(-4,5):
            if abs(x)>r:
                if y<=103:
                    for z in range(-19,-14):
                        if s.get(x,y,z) in (K,C,G,T,J,QT,Q):s.set(x,y,z,A)
                continue
            s.box(x,y,-19,x,y,-16,K if y<101 else S)
            s.set(x,y,-15,T if not x else Q if abs(x)==r else G)
    for k in PAIR:
        face='west' if k==1 else 'east'
        # 拱背的花叶贴外弧上升。沿线收在两道圆涡以下，不填券心。
        for a,y in ((8,91),(8,92),(8,93),(7,93),(7,94),(6,95),(5,95),(5,96),(4,97),(4,98),(4,99)):
            s.box(k*a,y,-17,k*a,y,-16,Q if (a+y)%2 else K)
            s.set(k*a,y,-15,'smooth_quartz_stairs[facing='+face+']' if (a+y)%2 else C)
        for a,y in ((8,92),(7,94),(5,96),(4,98)):
            s.set(k*a,y,-15,C)
            s.set(k*a,y,-14,'polished_diorite_slab')
            s.set(k*a,y+1,-15,'smooth_quartz_stairs[facing='+face+']')
        # 狮上垂花，两翼内卷，花冠下两道反向小涡。
        for a,y in ((2,97),(3,97),(3,98),(3,99),(2,100),(1,100)):
            s.set(k*a,y,-14,C if a==2 else Q)
        s.set(k,98,-14,'smooth_quartz_stairs[half=top,facing='+face+']')
        s.set(k,99,-14,'smooth_quartz_stairs[facing='+face+']')
        s.set(k,101,-14,C)
        s.set(k,101,-13,'stone_button[face=wall,facing=south]')
        s.set(2*k,101,-14,'smooth_quartz_stairs[facing='+face+']')
        for a in (1,2,3):
            h=(106,105,104)[a-1]
            s.set(k*a,h-1,-15,C)
            s.set(k*a,h,-15,'smooth_quartz_stairs[facing='+face+']')
            s.set(k*a,h-1,-14,'stone_button[face=wall,facing=south]')
        s.set(k,102,-14,'quartz_stairs[facing='+face+']')
    for y in range(94,101):
        s.set(0,y,-14,C if y%2 else T)
        if y in (96,98,99):s.set(0,y,-13,QT if y!=98 else 'smooth_quartz_slab[type=top]')
    s.col(0,102,-14,103,Q)
    s.set(0,105,-15,C)
    s.set(0,105,-14,'stone_button[face=wall,facing=south]')
    s.set(0,106,-15,Q)
    s.set(0,107,-16,QT)


def dashui_lip(s,fine=False):
    """石鱼与卷尾铜兽分开。1927 年可见池后沿东端一鱼，另一侧对置为推拟。"""
    for k in PAIR:
        # 资料571页75至77。原件长宽高126、93、50厘米。盘尾与鱼嘴合三格，
        # 顺承水沿置，头出石唇，短鳍以半格表示。圆口只作暗眼，不另接水。
        u=s.at(k*34,-10)
        # 旧照片东端石沿的接头，承台伸至鱼腹下。尾后直抵墙脚。
        for j in (0,k):
            u.box(j,68,-2,j,68,0,G)
            u.box(j,69,-2,j,69,-1,K)
            u.set(j,69,0,'smooth_quartz_stairs[half=top,facing=north]')
        if not fine:
            side='east' if k==1 else 'west'
            u.set(0,70,-1,'smooth_quartz_stairs[facing='+side+']')
            u.set(0,70,0,C)
            u.set(0,70,1,Q)
            u.set(0,70,2,'polished_blackstone_button[face=wall,facing=south]')
            u.set(k,70,-1,'smooth_quartz_stairs[facing=south]')
            u.set(k,70,0,'quartz_stairs[facing=north]')
            u.set(k,70,1,'stone_button[face=wall,facing='+side+']')
            u.set(-k,70,0,A)
            u.set(-k,71,0,A)
        # 图十五鹿角两外侧的小花口正落在池后栏沿。分出扁圆台足与窄颈。
        x=13*k
        for a in PAIR:
            s.set(x+a,70,-12,'smooth_quartz_stairs[facing='+('west' if a==1 else 'east')+']')
            s.set(x+a,70,-11,'polished_diorite_slab')
        s.set(x,70,-11,QT)
        s.set(x,71,-12,'diorite_wall')
        s.set(x,72,-12,CAP)


def dashui_tower_foot(s):
    """第十五幅可见大管高座，细管仅低座。以原有管心两旁的石托为根，不占喷束。"""
    for j in range(8):
        a=j*pi/4
        x,z=round(12.5*cos(a)),round(12.5*sin(a))
        if x*z:offs=((1 if x>0 else -1,0),(0,1 if z>0 else -1))
        elif x:offs=((0,1),(0,-1))
        else:offs=((1,0),(-1,0))
        for dx,dz in offs:
            u,v=x+dx,z+dz
            face='west' if dx==1 else 'east' if dx==-1 else 'north' if dz==1 else 'south'
            # 方墩、细束、翻口与仰瓣。半阶取其侧影，非一管多嘴。
            s.set(u,69,v,K)
            s.set(u,70,v,'sandstone_wall')
            s.set(u,71,v,'smooth_sandstone_stairs[half=top,facing='+face+']')
            s.set(u,72,v,CAP)


def dashui_apron(s):
    """图73与遗石。横排半圆承水石盆并列于鹿犬池北沿，中间借用叠瀑最下盘。"""
    for k in PAIR:
        # 盆唇已随内弧分出。东、西翼各有小花口，未明水路的只作承座。
        for cx,z in ((13,-12),(33,-6)):
            s.col(k*cx,68,z,69,G)
            s.set(k*cx,70,z,C)
            s.set(k*cx,71,z,CAP)
        # 图十五石裙。以高柱间距定标。瓶下是花心对卷，外侧舒展贝叶沿斜带卷回。
        # 左右各有一束，避免把相邻的柱下垂饰也做成同样的大花。
        for j in range(7,25):
            z=-14+(j>=19)
            x=k*j
            s.box(x,73,z-3,x,79,z,S)
            s.set(x,73,z,K)
            if j<15:s.set(x,79,z,QT)
        # 内裙的放射瓣。低处在花心正下，两侧升到对卷的发端。
        for i in range(-3,4):
            x=k*(10+i)
            y=73+(0,0,1,2)[abs(i)]
            s.set(x,y,-13,Q if i%2 else T)
            s.set(x,y+1,-13,'smooth_quartz_stairs[facing='+('west' if k*i>0 else 'east')+']' if i else C)
            s.set(x,y-1,-13,'smooth_quartz_slab[type=top]')
            if abs(i)<3:s.set(x,y,-12,CAP)
        for a in PAIR:
            for i,y in ((3,79),(3,78),(3,77),(3,76),(2,76),(2,77)):
                x=k*(10+a*i)
                s.set(x,y,-13,Q if i==3 else C)
            s.set(k*(10+a*2),77,-12,'smooth_quartz_slab')
            s.set(k*(10+a),76,-13,T)
            s.set(k*(10+a),77,-13,'quartz_stairs[facing='+('east' if k*a<0 else 'west')+']')
        s.col(10*k,75,-13,77,C)
        s.set(10*k,76,-12,Q)
        s.set(10*k,76,-11,'stone_button[face=wall,facing=south]')
        # 高柱之下细长的垂叶，两边各起一道向外翻的石带。
        for h in range(74,80):
            s.set(15*k,h,-13,C if h%2 else T)
            if h in (75,78):
                for a in PAIR:s.set((15+a)*k,h,-13,QT)
        for h in (83,86,89):
            s.set(15*k,h,-12,QT)
            s.set(15*k,h-1,-12,'cut_sandstone_slab[type=top]')
            for a in PAIR:
                s.set((15+a)*k,h,-14,K)
                s.set((15+a)*k,h,-13,'smooth_quartz_stairs[facing='+('west' if k*a>0 else 'east')+']')
        # 外卷由柱脚外侧起，扇叶向斜上散开，外头以小卷收束。
        for i,(x,y) in enumerate(((17,79),(17,78),(17,77),(17,76),(18,75),(19,75),(20,76),(19,77),(18,77))):
            s.set(k*x,y,-13,Q)
            s.set(k*x,y,-12,C if i in (6,8) else T)
        for j,(x,h) in enumerate(((20,74),(21,74),(22,75),(23,76),(24,77),(24,78),(23,79),(22,79))):
            x=k*x
            s.set(x,h,-12,Q if j%2 else C)
            s.set(x,h,-11,'smooth_quartz_slab[type=top]' if j%2 else QT)
            if j in (1,2,3,4):
                s.set(x,h+1,-12,'quartz_stairs[facing='+('west' if k>0 else 'east')+']')
        s.col(k*21,76,-12,78,T)
        s.set(k*22,77,-12,Q)
        s.set(k*22,77,-11,CAP)


def basin_stone(s):
    rim={(k*x,z+5) for k in PAIR for x in range(43)
         for z in range(_DASHUI_N[x],_DASHUI_S[x]+1)}
    walked=set(rim)
    ring=rim
    for row in range(3):
        ring=border(ring)-walked
        walked.update(ring)
        for x,z in sorted(ring):
            if z<-9 or abs(x)>43 or s.get(x,69,z) not in (None,A):continue
            if s.get(x,68,z) in (None,A):
                s.set(x,68,z,'andesite' if row==2 else G if row==0 else T)
    for k in PAIR:
        # 第十五幅清楚画出高龛两旁承花盆的台沿。依既有水位在北沿内收。
        # 盆数按近龛可辨各三处，草叶与盆腹细部推拟。
        for i in range(9,29):
            for z in (-15,-14):
                if s.get(k*i,69,z) in (None,A):
                    s.set(k*i,68,z,G)
                    s.set(k*i,69,z,K)
            s.set(k*i,69,-13,Q)
        for j in (11,19,25):
            x=k*j
            s.box(x-1,70,-14,x+1,70,-13,G)
            s.set(x,71,-13,C)
            s.set(x,71,-14,K)
            for i in PAIR:
                s.set(x+i,71,-13,'smooth_quartz_stairs[half=top,facing='+('west' if i>0 else 'east')+']')
            s.set(x,72,-13,'azalea_leaves[persistent=true]')
        # 第十五幅，池前方盆与分层修剪的树冠。让出池沿至塔前的旧步线。
        for i,j in ((26,26),(36,25)):
            a=s.at(i*k,j)
            a.box(-1,68,-1,1,68,1,G)
            a.box(-1,69,-1,1,69,1,'polished_diorite_slab')
            a.set(0,69,0,K)
            a.set(0,70,0,C)
            a.box(-1,71,-1,1,71,1,K)
            a.set(0,71,0,'dirt')
            for v in range(4):
                b=a.at(0,0,v)
                b.set(0,70,1,'smooth_quartz_stairs[half=top,facing=north]')
                b.set(0,71,1,C)
                b.set(1,72,1,QT)
            a.col(0,72,0,76,'spruce_fence')
            for y in (72,74):
                for dx,dz in ((0,0),(-1,0),(1,0),(0,-1),(0,1)):
                    a.set(dx,y,dz,'spruce_leaves[persistent=true]')
            a.set(0,76,0,'spruce_leaves[persistent=true]')
            a.set(0,77,0,'spruce_leaves[persistent=true]')


def dashui_tower_pool(s):
    """图48。圆形铺地之内的池边四正出弧、四隅留角，保留直喷圈及原水面标高。"""
    pts=oval(0,0,16)
    # 底图西塔中心至正边约 68 图素，至角点两个分量约 56、59。
    # 取水线正向 16、角向 13，边石外侧在 17 与 14，外路仍为圆。
    pts.update((x,z) for x in range(-13,14) for z in range(-13,14))
    pts.update((x,z) for x in range(-14,15) for z in range(-14,15) if abs(x)+abs(z)<=26)
    pool(s,pts,high=True)
    edge=border(pts)
    for x,z in sorted(edge):
        if abs(x)==abs(z) or not x*z:s.set(x,68,z,C)
    for x,z in sorted(border(edge)-pts):
        if abs(x)==abs(z):
            s.col(x,67,z,68,C)
            s.set(x,69,z,QT)
        else:
            s.set(x,68,z,T)
    for x,z in sorted(border(border(edge))-pts-edge):
        if abs(x)!=abs(z):s.set(x,68,z,'andesite')


def dashui_tower_panel(t,hand,j):
    """第十五幅。南面水纹嵌板上鱼身向内游，边框四角内抹。两侧取同类波纹。"""
    normal=('south','west','north','east')[j]
    right=('east','south','west','north')[j]
    left=('west','north','east','south')[j]
    outward=right if hand>0 else left
    back=left if hand>0 else right
    for i in range(-4,5):
        x=i*hand
        for y in (69,73):t.set(x,y,5,Q)
        for y in range(70,73):
            t.set(x,y,5,K if abs(i)<4 else J)
        # 内框抹角与下栏翻浪。
        if abs(i)==4:
            t.set(x,70,6,'quartz_stairs[facing='+ (right if x>0 else left)+']')
            t.set(x,72,6,'quartz_stairs[half=top,facing='+ (right if x>0 else left)+']')
        else:
            y=71+(1,0,-1,-1,0,0,-1)[i+3]
            t.set(x,y,5,T if i%2 else G)
            if i in (-3,3):t.set(x,y,6,'polished_diorite_slab' if i<0 else QT)
            if i==-2:t.set(x,70,6,'smooth_quartz_slab[type=top]')
        t.set(x,73,6,'smooth_quartz_slab[type=top]')
        t.set(x,69,6,QT)
    # 一侧的鱼眼与尾鳍在版上可读，背面不另认题材。
    if j==0:
        t.set(hand,71,5,C)
        t.set(2*hand,71,5,S)
        t.set(2*hand,71,6,'stone_button[face=wall,facing='+normal+']')
        t.set(hand,71,6,'smooth_sandstone_stairs[half=top,facing='+outward+']')
        t.set(0,71,6,'cut_sandstone_slab[type=top]')
        t.set(-hand,71,6,'smooth_sandstone_stairs[facing='+back+']')
        t.set(-hand,72,6,CAP)
    # 塔身起脚的对卷，中央上挺，两端各落一个兽面。
    t.set(0,74,5,C)
    t.set(0,75,5,QT)
    for k in PAIR:
        t.set(2*k,74,5,'smooth_sandstone_stairs[facing='+ (left if k>0 else right)+']')
        t.set(k,74,5,CAP)
        t.set(3*k,74,5,QT)
        t.set(4*k,74,5,C)
        t.set(4*k,74,6,'smooth_quartz_slab')
        t.set(5*k,73,5,C)


def dashui_pipe_feet(s):
    """第十五幅的圈喷。大管座比小管座宽厚，抱口靠两瓣托住，原管心不改。"""
    for j in range(8):
        a=j*pi/4
        x,z=round(12.5*cos(a)),round(12.5*sin(a))
        # 直向两瓣并列，斜向两瓣转角，不覆盖邻圈喷口。
        if x*z:
            offs=((1 if x>0 else -1,0),(0,1 if z>0 else -1))
        elif x:offs=((0,1),(0,-1))
        else:offs=((1,0),(-1,0))
        for dx,dz in offs:
            u,v=x+dx,z+dz
            if s.get(u,68,v)!=W or s.get(u,69,v) not in (None,A):continue
            face='west' if dx==1 else 'east' if dx==-1 else 'north' if dz==1 else 'south'
            s.set(u,68,v,K)
            s.set(u,69,v,'smooth_sandstone_stairs[facing='+face+']')


def spire_carving(s,k):
    # 文字作十三级。铜版可逐层数的是下部框座以上十道斜格，按本稿既有层界表达。
    dashui_pipe_feet(s)
    for d in range(4):
        t=s.at(0,0,d)
        dashui_tower_panel(t,-k,d)
        right=('east','south','west','north')[d]
        left=('west','north','east','south')[d]
        for j in range(3,13):
            r=5-j//3
            y=68+2*j
            for x in range(1-r,r):
                # 格心与实框相间。上下层错半拍，边角上挑，层间压细线。
                t.set(x,y,r,'chiseled_sandstone' if (x+j)%2 else G)
                t.set(x,y+1,r,K)
                t.set(x,y+1,r+1,QT if x%2 else CAP)
            for m in PAIR:
                t.set(m*r,y,r,J)
                t.set(m*r,y+1,r,C)
                t.set(m*r,y+1,r+1,'smooth_quartz_stairs[facing='+ (left if m>0 else right)+']')
                t.set(m*r,y,r+1,'cut_sandstone_slab[type=top]')
        # 花冠八瓣绕原喷口，中央朝上。水束掠过花缘，禁止包实。
        t.set(0,94,2,C)
        t.set(0,95,2,QT)
        for m in PAIR:
            t.set(m,94,2,'cut_sandstone_slab')
            t.set(m*2,94,2,CAP)
    s.set(0,95,0,AU)
    s.set(0,96,0,CAP)


def dashui_stag(s):
    """第十五幅鹿正面窄胸、耳在角下、头低于分叉，图73侧形只取躯干走向。"""
    metal='waxed_weathered_copper'
    edge='waxed_exposed_cut_copper_slab'
    pale='waxed_weathered_cut_copper_slab'
    # 纵向分出臀、腹、肩。前后足拉开，左右各成一列。
    for k in PAIR:
        for z in (-2,1):
            s.set(k,69,z,'polished_blackstone')
            s.col(k,70,z,72,BR)
        s.set(k,70,1,'waxed_exposed_cut_copper')
        s.set(k,71,-1,edge+'[type=top]')
        s.set(k,72,-1,metal)
        s.set(k,72,0,pale+'[type=top]')
        s.set(k,73,-2,metal)
        s.set(k,73,1,metal)
        # 左右各五道水束的末端都贴上肩胛。仅在着水处向外斜挑。
        s.set(k*2,73,1,'waxed_weathered_cut_copper_stairs[facing='+('west' if k>0 else 'east')+']')
        s.set(k,74,-2,pale)
        s.set(k,74,1,'waxed_weathered_cut_copper_stairs[facing='+('west' if k>0 else 'east')+']')
        s.set(k,73,2,'waxed_exposed_cut_copper_stairs[facing=north]')
    s.box(-1,73,-1,1,73,0,metal)
    s.box(0,72,-2,0,74,1,metal)
    s.set(0,73,-3,edge+'[type=top]')
    s.set(0,74,-3,pale)
    s.col(0,73,2,75,BR)
    s.set(0,72,2,edge+'[type=top]')
    s.col(0,74,1,78,metal)
    s.set(0,75,0,pale)
    # 眉骨留整块承眼，面颊斜收。口鼻向前下垂，鹿角自额侧斜分。
    for k in PAIR:
        s.set(k,77,1,metal)
        s.set(k,77,2,'waxed_exposed_cut_copper_stairs[half=top,facing='+('west' if k>0 else 'east')+']')
        s.set(k,78,2,BR)
        s.set(k,78,3,'polished_blackstone_button[face=wall,facing=south]')
        s.set(k,78,1,'waxed_exposed_cut_copper')
        s.set(2*k,77,1,pale+'[type=top]')
        s.set(2*k,78,1,BR)
        s.set(2*k,78,2,edge+'[type=top]')
        s.set(k,75,1,pale)
        s.col(2*k,79,1,81,'dark_oak_fence')
        # 分枝纵横错列，四梢错开出水。
        for x,y,z in ((1,79,1),(3,80,1),(3,81,1),(2,79,0),(2,80,0),(2,81,0),(2,81,2),(1,79,2),(1,80,2)):
            s.set(k*x,y,z,'dark_oak_fence')
    s.col(0,77,2,78,metal)
    s.set(0,78,3,edge)
    s.set(0,77,3,BR)
    s.set(0,77,4,'polished_blackstone_button[face=wall,facing=south]')


def dashui_hound(t,k,i):
    """局部正向为向鹿。图73与铜版可见颈圈、蜷尾、卧伏与蹬跃，未逐只定名。"""
    bronze='waxed_weathered_copper'
    cut='waxed_weathered_cut_copper'
    toe='waxed_exposed_cut_copper_slab'
    coat='waxed_weathered_cut_copper_slab'
    fwd='west' if k>0 else 'east'
    rear='east' if k>0 else 'west'
    def stair(face,top=False):
        return 'waxed_exposed_cut_copper_stairs[facing='+face+(',half=top' if top else '')+']'
    # 原铜版犬的胸、腰、后腿并非一根方柱。留出前足与岩面之间的阴影。
    prone=i==0
    leap=i in (1,4)
    crouch=i==3
    y=71 if prone else 72
    t.box(0,y,-2,0,y,1,bronze)
    t.set(0,y-1,1,BR)
    t.set(0,y-1,-2,bronze)
    t.set(0,y,-3,BR)
    t.set(0,72,1,'waxed_cut_copper')
    t.set(0,73,1,'waxed_exposed_cut_copper')
    if prone:t.box(0,72,-2,0,72,0,coat)
    else:t.set(0,71,0,coat+'[type=top]')
    for a in PAIR:
        t.set(a,y,1,stair(fwd))
        t.set(a,y,0,coat)
        t.set(a,y,-1,coat+'[type=top]')
        t.set(a,y,-2,bronze)
        t.set(a,72,1,'waxed_cut_copper')
        # 跃犬前肢伸出，一足先着岩。伏犬腹部贴座，屈腿向前。
        if leap:
            h=71 if k*a>0 else 70
            t.set(a,71,1,BR)
            t.set(a,h,2,BR)
            t.set(a,h,3,toe)
            t.set(a,71,-2,stair(rear,True))
            t.set(a,70,-2,bronze)
            t.set(a,70,-3,toe)
        elif prone or crouch:
            t.set(a,70,-2,BR)
            t.set(a,70,-1,bronze)
            t.set(a,70,1,BR)
            t.set(a,70,2,toe)
            t.set(a,71,-2,bronze)
            t.set(a,71,1,BR)
            if crouch:
                t.set(a,71,-1,bronze)
                t.set(a,71,2,toe)
        else:
            t.set(a,71,-2,bronze)
            t.set(a,70,-2,stair(fwd))
            t.set(a,70,-1,toe)
            t.set(a,71,1,bronze)
            t.set(a,70,1,BR)
            t.set(a,70,2,toe)
        # 眼扣在两侧，立耳向后撇。开口正接原喷束。
        t.set(a,73,2,stair(rear,True))
        t.set(a,74,2,BR)
        t.set(a,74,1,stair(fwd))
        t.set(a,73,1,cut)
        face='south' if k*a>0 else 'north'
        t.set(a*2,74,2,'polished_blackstone_button[face=wall,facing='+face+']')
    t.col(0,73,2,74,bronze)
    t.set(0,74,1,bronze)
    t.set(0,75,1,coat)
    t.set(0,73,3,BR)
    t.set(0,74,3,'polished_blackstone_slab')
    # 尾梢绕回臀上，透一个小孔，五犬尾高稍异。靠岩处的低尾侧偏。
    if prone:
        t.set(0,71,-4,stair(fwd))
        t.set(0,72,-4,BR)
        t.set(0,73,-4,coat)
        t.set(0,73,-3,toe)
    else:
        t.set(0,72,-4,BR)
        t.set(0,73,-4,BR)
        t.set(0,74,-4,stair(fwd))
        t.set(0,74,-3,coat)
        if i!=2:t.set(0,74,-2,toe)


def dashui_end_beast(s,k):
    """图73两端为另绘大卷尾兽，不算作猎犬。铜版树后仅见一部，不另起水束。"""
    t=s.at(k*_DASHUI_END[0],_DASHUI_END[1],1 if k>0 else 3)
    green='waxed_weathered_copper'
    top='waxed_weathered_cut_copper_slab[type=top]'
    toe='waxed_exposed_cut_copper_slab'
    inward='west' if k>0 else 'east'
    for a in PAIR:
        t.box(a,70,-1,a,70,1,green)
        t.box(a,71,-1,a,71,1,BR)
        t.set(a,70,2,BR)
        t.set(a,70,3,toe)
        t.set(a,72,1,green)
        t.set(a,73,1,'waxed_exposed_cut_copper_slab[type=top]')
        t.set(a,73,2,green)
        t.set(a,74,2,BR)
        t.set(2*a,74,2,'polished_blackstone_button[face=wall,facing='+('south' if a*k>0 else 'north')+']')
    t.box(0,70,-2,0,71,1,green)
    t.set(0,70,-3,green)
    t.box(0,72,-1,0,72,2,BR)
    t.col(0,73,2,75,green)
    t.col(0,72,1,74,BR)
    t.set(0,74,3,green)
    t.set(0,75,3,'waxed_exposed_cut_copper_stairs[facing='+inward+']')
    t.set(0,75,4,'polished_blackstone_slab')
    # 外侧尾端高卷，中央留洞，梢端分开。
    t.set(0,70,-4,BR)
    t.col(0,71,-4,73,green)
    t.col(0,71,-2,73,BR)
    t.set(0,73,-3,BR)
    t.set(0,74,-4,BR)
    t.set(0,75,-4,toe)
    for a in PAIR:
        t.set(a,74,-4,top)
        t.set(a,75,-4,green)


def hunt_detail(s):
    dashui_stag(s)
    for k in PAIR:
        for i,(x,z) in enumerate(_DASHUI_DOGS):
            dashui_hound(s.at(k*x,z,1 if k==1 else 3),k,i)
        dashui_end_beast(s,k)


def screw_gate_wing(a,k):
    # 图59，坐标 x 正向为北，z 正向为东。南端开南、西南、东北，北端相反。
    # 六角穿堂内对角约八格。壁柱向中券搭接，方洞偏置在斜壁上。
    def hex_floor(y,r,stone):
        for x in range(-r,r+1):
            w=r+1-round(3*abs(x)/r)
            a.box(x,y,-w,x,y,w,stone)
    hex_floor(68,5,G)
    for y in range(69,84):
        hex_floor(y,5,K if y in (69,79,82) else S)
        if y<82: hex_floor(y,4,A)
    for j in PAIR:
        for x in (-5,5):
            pillar(a,x,69,j*3,14)
        pillar(a,0,69,j*6,14)
        a.set(0,84,j*6,C)
    a.box(3*k,69,-1,5*k,77,1,A)
    for j in PAIR:
        x=k*j*3
        a.box(x-1,69,-6*j,x+1,77,-2*j,A)
        for i in range(-1,2):
            z=-j*(6-round(3*abs(x+i)/5))
            a.set(x+i,78,z,C if i==0 else Q)
    for i in range(5):
        hex_floor(84+i,5-i,BR if i%2 else PINK)
    urn(a,0,89,0,AU)


def triple_gate(s,fancy=False):
    portal(s,4,12,PINK if fancy else K)
    for k in PAIR:
        a=s.at(k*12,0)
        if fancy:
            screw_gate_wing(a,k)
        else:
            a.box(-5,69,-2,5,83,1,S)
            a.box(-2,69,-2,2,77,1,A)
            a.box(-3,78,2,3,78,2,Q)
            for j in PAIR:
                pillar(a,4*j,69,2,14)
            # 图十七，大券两侧各一方门，门楣嵌卷叶。
            for j in PAIR:
                a.col(3*j,69,2,78,K)
                a.set(j,80,2,K)
                a.set(2*j,81,2,C)
                a.set(2*j,79,2,C)
            a.set(0,80,2,C)
            a.box(-4,82,2,4,82,2,Q)
            crest(a,0,83,1,5)
            urn(a,5*k,84,1)
    s.path(0,-6,0,6)


def hill(b):
    s=Site(b,*P(1183,450))
    s.path(-165,0,145,0,3)
    for k in PAIR:
        for x in (-108,-89,-72,-56,-48,48,61):
            for j in (13,26,39):
                cypress(s,x,k*j,10+(x+j)%3)
        for j in range(-5,5):
            cypress(s,j*8,k*48,11)
    # 西正门、东螺蛳牌楼
    triple_gate(s.at(-118,0,1))
    triple_gate(s.at(126,0,3),True)
    # 图237的入口涡卷石墩，及第十九幅门顶层叠花饰。
    for k in PAIR:
        a=s.at(-118,0,1)
        t=a.at(6*k,4)
        t.box(-1,68,-1,1,69,1,G)
        t.box(-1,70,-1,1,72,0,K)
        t.col(0,70,1,71,C)
        t.set(0,72,1,'quartz_stairs[facing=east]')
        t.box(-1,73,-1,1,73,1,Q)
        for i in PAIR:
            t.set(i,71,1,C)
            t.set(i,74,0,QT)
        t.set(0,74,0,K)
        u=s.at(126,0,3)
        for i in range(2,7):
            u.set(k*i,85-i//2,2,K)
            u.set(k*i,86-i//2,2,C)
        for y in (79,81):
            u.set(12*k,y,7,Q)
            u.set(12*k+1,y,6,K)
            u.set(12*k-1,y,6,K)
        u.set(k*12,80,7,C)
    for x in range(-142,-123):
        for z in range(-5,6):
            s.set(x,68,z,K if (x+z)%3 else G)
    for k in PAIR:
        panel_run(s.at(-118,18 if k>0 else -60,1),42,5,10)
        wall(s,80,k*7,80,k*60,8)
        wall(s,-180,k*9,-180,k*60,8)
        for x in (-71,80):
            s.box(x-2,69,7*k,x+2,77,53*k,L)
        a=oval(126,k*35,13,5)
        a.update(oval(120,k*33,12,4))
        pool(s,a,rim=G)
        for x in range(100,151,4):
            h=round(6+3*cos(x*.65))
            s.col(x,69,44*k,69+h,'andesite')
            s.col(x+1,69,45*k,71+h,'cobblestone')
            s.col(x+2,69,44*k,69+h,G)
            if x%8==0: cypress(s,x,50*k,11)
    # 保留旧土胎至第十八幅清单校验后。再按地样落实弧道及收坡。
    height=23
    for z in range(-44,45):
        for x in range(-44,45):
            d=hypot(x,z)
            if d>44: continue
            h=68+min(height,round((44-d)*height/33))
            if h>68: s.col(x,68,z,h-1,'dirt')
            s.set(x,h,z,'grass_block')
    octagon(s,9,92,12,body=K,open_sides=True)
    for j in range(4):
        u=s.at(0,0,j)
        crest(u,0,102,9,4)
    s.col(0,110,0,114,BR)
    urn(s,0,115,0,AU)
    s.mark('线法山',0,0,92)
    s.mark('线法山门',-139,0)
    s.mark('螺蛳牌楼',152,0)


def turning_hill(b):
    """图47、48的错口弧道。第十八图清单已依原土胎定位了亭身与山前树阵。"""
    t=Site(b,*P(1183,450))
    # 半格作标高单位。每层四段弧，东西进、南北出，下一层交换。
    # 25.6格一层的东口保留原观亭处，脚底 Y=83。
    steps=(0,6,12,20,28,34,40)
    pitch=5.4
    def grade(i,theta):
        if i<0: return 0
        if i>=6: return steps[6]
        a=theta if i%2==0 else pi/2-theta
        # 弧端缓坡，剩余高差分给横向口门。
        l=44.5-pitch*i
        u=(a*l-3)/(pi*l/2-6)
        lo=steps[i]+(2 if i else 0)
        hi=steps[i+1]-2
        return lo+round((hi-lo)*max(0,min(1,u)))

    def pavement(x,z,h,light=False):
        y=68+h//2
        if y>68: t.col(x,68,z,y-1,'dirt')
        t.set(x,y,z,S if light else 'polished_andesite')
        if h%2: t.set(x,y+1,z,'smooth_sandstone_slab' if light else 'polished_andesite_slab')

    # 琉璃在道旁。用黄身、绿色压顶分出短墙，坡差较大处以土石托墙。
    # 道面净宽约五尺，曲线由圆心距取样，避免方盒重叠形成反坎。
    berm=[]
    for x in range(-47,48):
        for z in range(-47,48):
            r=hypot(x,z)
            if r>47.7: continue
            # 清去原土胎和坡松。原亭自踏跺以上仍取自第十八图。
            if r<10: continue
            for y in range(69,109):
                m=t.get(x,y,z)
                if m in (L,'spruce_log','grass_block','dirt') or (y<=91 and r>10):
                    if m not in (None,A): t.set(x,y,z,A)
            if r<=14.22:
                d=max(abs(x),abs(z),abs(x)+abs(z)-5)
                h=max(41,min(46,55-d))
                pavement(x,z,h,True)
                y=68+h//2
                t.set(x,y,z,(Q,G,K,S,T,G)[46-h])
                if h%2: t.set(x,y+1,z,QT)
                continue
            i=min(6,max(0,round((47.2-r)/pitch)))
            a=atan2(abs(z),abs(x))
            dr=r-(47.2-pitch*i)
            off=abs(z) if i%2==0 else abs(x)
            if off<=2:
                rise=round(47.2-pitch*i)-max(abs(x),abs(z))
                pavement(x,z,steps[i]+(max(-2,min(2,rise)) if i else 0),True)
                continue
            if abs(dr)>1.08:
                h=grade(i if dr<0 else i-1,a)
                if dr<0 and (abs(z) if i%2 else abs(x))<=3 and abs(dr)<1.82:
                    h-=1
                pavement(x,z,h,abs(dr)<1.66)
                continue
            low,high=grade(i-1,a),grade(i,a)
            # 图47、48六弧，最内弧南北开口。第十八幅见台阶外的折铺边与土肩。
            # 六段弧坡之后的收口不再起第七圈黄墙。四正向原踏道和土肩松根照旧。
            berm_cell=dr>-.14 and high-low>=4
            if i==6 and (not berm_cell or (abs(z)<=14 and abs(x)+abs(z)<=20)):
                u,v=abs(x),abs(z)
                t.set(x,90,z,A)
                # 斜边多留内外相邻的两行错缝，格心可绕过八角，石色与坡厚推拟。
                if u+v<=19 or (u+v==20 and min(u,v)>=6):
                    t.col(x,68,z,87,'dirt')
                    t.set(x,88,z,G)
                    t.set(x,89,z,QT if u+v<20 else 'polished_diorite_slab')
                else:
                    t.col(x,68,z,86,'dirt')
                    t.set(x,87,z,'rooted_dirt')
                    t.set(x,88,z,'grass_block')
                    t.set(x,89,z,A)
                continue
            if berm_cell:
                y=68+(low+high+2)//4
                t.col(x,68,z,y-1,'dirt')
                t.set(x,y,z,'grass_block')
                if y>70: t.set(x,y-1,z,'rooted_dirt')
                if off>=5: berm.append((x,z,y,i))
                continue
            if off>=4 and high-low>=4:
                # 内弧的转折点，坡脚处压低女墙以见亭门。
                high-=max(1,4-min(abs(x),abs(z))//2)
            y=68+high//2
            t.col(x,68,z,y,'dirt')
            if high-low>3:
                t.set(x,y-1,z,'grass_block')
            t.set(x,y,z,G if off==3 else M)
            t.set(x,y+1,z,Y)
            t.set(x,y+2,z,'waxed_weathered_cut_copper' if high%2 else 'waxed_weathered_cut_copper_slab')

    # 植在弧墙外的土肩，主视面较密。两边均留出上下行的马道。
    planted=[]
    for x,z,y,i in sorted(berm,key=lambda a:(a[3],(a[0]*37+a[1]*23)%107,a)):
        if i==6 or i==0 and abs(z)>=44: continue
        if any(hypot(x-u,z-v)<(7 if x<0 else 10) for u,v in planted): continue
        if abs(z)<6 or abs(x)<4: continue
        planted.append((x,z))
        h=12+(7*x+5*z)%7
        t.col(x,y+1,z,y+h-1,'spruce_log')
        for j in range(4):
            r=(0,1,2,2)[j]
            u,v=round(cos(x+j*2)),round(sin(z-j*2))
            for du in range(-r,r+1):
                for dv in range(-r,r+1):
                    if du*du+dv*dv>r*r: continue
                    a=x+du+(u if j>=2 else 0)
                    c=z+dv+(v if j>=2 else 0)
                    for k in range(h-3*j,h-3*j+1+int(j>0 and du*du+dv*dv<=1)):
                        if k<6 or t.get(a,y+k,c) not in (None,A): continue
                        t.set(a,y+k,c,L)
    summit_trim(t)


def summit_trim(t):
    # 第十八图西面。门套退层、山花中的叶卷、斜面上下两组纹饰和檐角卷尾。
    for j in range(4):
        f=t.at(0,0,j)
        f.box(-3,99,8,3,99,8,'smooth_quartz_slab[type=top]')
        f.box(-2,100,9,2,100,9,'quartz_pillar[axis=%s]'%('z' if j%2 else 'x'))
        for k in PAIR:
            f.col(3*k,92,8,98,J)
            f.set(3*k,92,8,G)
            f.set(3*k,98,8,C)
            for y in (93,98): f.set(3*k,y,9,C)
            f.col(3*k,94,9,97,S)
            f.col(3*k,93,10,98,Q)
            f.set(3*k,93,10,G)
            f.set(3*k,98,10,C)
            f.set(3*k,99,10,T)
            f.set(4*k,98,10,K)
        # 先连檐下横线，再逐层退进。山花轮廓高宽取自第十八幅门楣。
        for x in range(-5,6):
            d=abs(x)
            f.set(x,100,11,C if d in (0,4) else 'smooth_quartz_slab[type=top]')
            f.set(x,101,11,Q)
            f.col(x,102,11,105,A)
            cap=(211,210,209,207,206,205)[d]   # 坡顶半格标高
            for y in range(102,(cap+1)//2):
                if 2*y+2>cap: tile=QT
                elif 2*y+3>=cap: tile=Q
                else: tile=K if d<3 else C
                f.set(x,y,11,tile)
        f.set(0,101,12,C)
        f.set(0,102,12,K)
        f.set(0,103,12,C)
        f.set(0,104,12,CAP)
        for k in PAIR:
            f.set(k,102,12,QT)
            # 折角壁板的深色衬地和上下花结。内壁的分格比外面简。
            for u in (6,7):
                z=13-u
                f.col(u*k,94,z,98,'light_gray_terracotta')
                f.col(u*k,94,z-2,98,K)
                for y in (94,98):
                    f.set(u*k,y,z,C)
                    f.set(u*k,y,z-2,Q)
                f.set(u*k,96,z+1,A)
            f.set(7*k,94,7,QT+'[type=top]')
            f.set(7*k,95,7,C)
            f.set(7*k,96,7,K)
            f.set(7*k,97,7,C)
            f.set(7*k,98,7,QT)
            f.col(5*k,94,5,98,C)
            f.set(5*k,96,5,BR)
            # 收脊上挑，卷首朝外。屋顶轮廓、宝顶和大檐高度沿用原位。
            f.set(5*k,108,12,BR)
            f.set(5*k,109,12,C)
            f.set(5*k,109,13,BR)
            f.set(5*k,110,13,CAP)
            f.set(5*k,108,13,QT+'[type=top]')
            for i,r in enumerate((10,8,7,6,5)):
                f.set(k*(4-i//2),108+i,r-1,BR)
    # 亭内地面仍取明暗方格，门内缘作深色镶带。
    for j in range(4):
        f=t.at(0,0,j)
        for x in range(-3,4):
            f.set(x,91,8,'polished_andesite' if abs(x)>2 else G)
            f.set(x,91,9,T if x%2==0 else 'polished_andesite')


def hill_facades(b):
    """在三份定位清单就位后收束门、山亭及池唇。各以原轴为准。"""
    t=Site(b,*P(1183,450))
    mountain_west(t.at(-118,0,1),t.at(-73,0,1))
    summit_returns(t)
    mountain_east(t.at(126,0,1))
    mountain_court(t)
    summit_eaves(t)
    east_shell(t.at(126,0,1))
    hill_crown(t)
    east_gables(t.at(126,0,1))
    hill_reliefs(t)
    summit_linings(t)
    summit_courses184(t)
    mountain_thresholds(t)
    hill_wall_elbows(t)
    hill_west_posts(t)
    hill_gate_reveals150(t)
    # 图62见薄层叠石。西口与草地之间补半格扁石，南北错一格，避开原树脚及两池。
    for k in PAIR:
        for v in ((26,27) if k<0 else (27,28)):
            lip=t.at(126-21,k*v)
            if lip.get(0,69,0) in (None,A) and lip.get(0,68,0) in (None,'grass_block'):
                lip.set(0,68,0,'tuff')
                lip.set(0,69,0,'andesite_slab' if v==27 else 'stone_slab')


def hill_wall_elbows(t):
    """线法山。只在原弧墙相邻断头之间，向土肩一侧收角。"""
    # 图47、48，最外弧东西有口，在南北不断。图91亦见相对开口。
    # 第十八幅山顶与树隙之间有成皮砖面。沿原黄墙接绿顶，半格折高推拟。
    # x、z 是相对亭心的两向距离，h 是黄墙层，半顶在表中另标。
    joints=((3,47,69,False),(4,47,70,True),(10,46,70,False),(11,46,70,False),
            (5,25,84,True),(6,25,84,False),(25,5,83,True),(25,6,83,False),
            (20,2,86,True),(20,3,86,False))
    for k in PAIR:
        for j in PAIR:
            for u,v,h,low in joints:
                x,z=k*u,j*v
                # 西边两株松的根占去外折脚，止在树前，留斜接。
                if t.get(x,h,z)=='spruce_log':
                    continue
                if u in (5,6) and v==25:
                    t.set(x,h-2,z,M)
                t.set(x,h-1,z,M)
                t.set(x,h,z,Y)
                t.set(x,h+1,z,'waxed_weathered_cut_copper_slab' if low else 'waxed_weathered_cut_copper')
            # 两道高差较大的直脸，原来在砖脚下夹一层外露草皮。
            # 仅接墙下见光的立面。坡外草肩及松根均按原土胎留存。
            for h,runs in ((75,((35,9,9),(34,10,12),(33,13,15))),
                           (79,((25,17,17),(26,15,16),(27,13,14),(28,11,12),
                                (29,8,10),(30,4,5),(30,7,7)))):
                for axis,a,b in runs:
                    for p in range(a,b+1):
                        x,z=(k*p,j*axis) if h==75 else (k*axis,j*p)
                        if t.get(x,h+1,z)==M and t.get(x,h,z)=='grass_block':
                            t.set(x,h,z,M)
            # 亭阶与换坡铺边各有一处露土直角，补立面，不增踏步。
            t.set(5*k,88,13*j,G)
            t.set(5*k,83,24*j,M)


def hill_west_posts(t):
    """十七、十八幅同一对夹道柱。篱外另两对小柱和山门本身不动。"""
    h=t.at(-73,0)
    for k in PAIR:
        s=h.at(0,4*k)
        # 老清单的柱芯向东伸到第二格，外衬又向西进两格。下两心进深五格，
        # 从侧面看成了一堵墙。收掉两端叠层，柱背只留原篱，不向山侧加柱。
        s.col(2,69,0,76,A)
        s.col(1,73,0,77,A)
        for a in PAIR:
            s.col(-1,70,a,71,A)
            s.set(1,70,a,A)
        # 外侧旧叶从第三层起，柱基收回一格后续两层篱脚，篱面在柱后收口。
        s.col(2,69,k,70,L)
        s.col(2,69,-k,70,A)
        s.col(1,71,k,76,A)
        s.col(0,73,k,77,A)
        # 图十七穿券可见两脚相向卷进。图十八柱身五格，上三格收。
        # 下方石脚以三格收方，保留五格通道；外侧靠篱，内角留出卷端。
        s.box(-1,69,-1,1,69,1,G)
        s.set(0,70,0,C)
        s.set(0,71,0,K)
        s.set(0,72,0,C)
        for a in PAIR:
            towards='north' if a==1 else 'south'
            axial='west' if a==1 else 'east'
            s.set(a,70,0,relief_turn(axial))
            s.set(a,71,0,relief_turn(axial,True,True))
            s.set(a,72,0,K if a==-1 else QT)
            s.set(0,70,a,relief_turn(towards,high=a==-k))
            s.set(0,71,a,relief_turn(towards,high=a==k,cream=True))
            s.set(0,72,a,QT)
        for y in range(73,78):
            x=-1 if y<=74 else 0
            s.set(0,y,0,C if y%2 else K)
            if x<0:s.set(-1,y,0,C if y%2 else K)
            # 方格内略凸的花心，用石粒点明。只作浮雕，无红石连接。
            s.set(x-1,y,0,'stone_button[face=wall,facing=west]')
            s.set(0,y,-k,'stone_button[face=wall,facing='+('north' if k>0 else 'south')+']')
        # 叶托上接旧瓶花，正面两端卷出，底部不再横穿第五层方心。
        s.set(0,78,0,C)
        for a in PAIR:
            s.set(0,78,a,relief_turn('north' if a==1 else 'south',True))
            s.set(a,78,0,CAP+'[type=top]')
        # 柱脚前横带和两柱之间的短铺面。中心保持旧路，铺色与分缝推拟。
        for u in (1,2):
            h.set(-1,68,u*k,Q)
            for x in (0,1,2):
                h.set(x,68,u*k,(T,S)[(u+x)%2])
            h.set(3,68,u*k,K)


def hill_gate_reveals150(t):
    """故宫铜版题十七。方洞侧壁的环纹与正面珠缘分层，沿用原门净口。"""
    w=t.at(-118,0,1)  # u 向南，v 向西。由院前朝东只见北洞北壁与南洞南壁。
    for k in PAIR:
        # 方门两壁的矮石脚落在原柱下，承石深度从现门身，不跨铺门道。
        for d in (9,13):
            w.box(k*d,68,-3,k*d,68,2,G)
        # 一列上下相对的环、束纹和中花。仅在可见的外帮嵌入，不向洞内出挑。
        back='north' if k<0 else 'south'
        for y in (71,74):
            w.set(k*13,y,0,relief_turn(back))
            w.set(k*13,y+1,0,relief_turn(back,True))
        w.set(k*13,73,0,C)


def mountain_thresholds(t):
    # 十七、十八幅均向东。西门地面中央窄直带贯圆坪，后段展宽至双柱。
    # 铺缝只换上表面材质，不动脚位。书口正压窄带，保留中线，不作高起门槛。
    for x in range(-139,-73):
        dx=x+124
        for u in range(-5,6):
            a=abs(u)
            if abs(x+85)<=1 and a<=1:  # 双柱前旧站的九格脚垫
                continue
            r=hypot(dx,a)
            if r<=5.65:
                if r>4.65:
                    m=G
                else:
                    m=(Q,T)[(x+a//2)&1]
            else:
                width=3 if x< -100 else 5
                if a>width:
                    continue
                if a<=(1 if width==3 else 2):
                    m=(Q,T)[(x//2+a//2)&1]
                else:
                    m=(S,G,K,S)[(x-a)%4]
            if not a:
                m=T if x%3==0 else Q
            if t.get(x,69,u) in (None,A):
                t.set(x,68,u,m)

    # 十九幅中券内皮。只见腹、分带、下托的侧影，依券腿内壁略作退晕。
    # 维持七格门洞，不另立花瓶。u 向南，v 向西。
    e=t.at(126,0,1)
    for k in PAIR:
        u=k*4
        for j in PAIR:
            edge='east' if j>0 else 'west'
            e.set(u,71,j,relief_turn(edge,True,True))
            e.set(u,72,j,Q)
            e.set(u,73,j,K)
            e.set(u,74,j,relief_turn(edge,True))
            e.set(u,75,j,relief_turn(edge))
            e.set(u,76,j,K)
        for y,m in enumerate((K,C,Q,J,Q,T,C),70):
            e.set(u,y,0,m)
        # 圆柱前的藤从两侧高足盆盘出，叶下另悬果点。仅摘明见的近柱和外柱。
        into='north' if k>0 else 'south'
        away='south' if k>0 else 'north'
        for a,y,m in ((6,74,relief_turn(away,True,True)),(6,75,C),(7,75,relief_turn(into,True)),
                      (7,76,relief_turn(away)),(7,77,C),(6,77,relief_turn(away)),
                      (6,78,relief_turn(into,True,True)),(7,78,QT),(8,78,relief_turn(into,True,True))):
            e.set(a*k,y,5,m)
        for a,y,m in ((17,73,C),(17,74,relief_turn(away,True)),(18,74,relief_turn(into)),
                      (17,75,relief_turn(into)),(17,76,C),(16,76,relief_turn(away)),
                      (16,77,relief_turn(away,True,True)),(17,77,QT)):
            e.set(a*k,y,6,m)
        for a,y,v in ((6,75,6),(7,77,6),(17,73,7),(17,76,7)):
            e.set(a*k,y,v,'stone_button[face=wall,facing=west]')
    # 两边回到起拱处，内弧暗花带在外圈十三花心之后。
    for u in range(-3,4):
        y=81-max(0,abs(u)-1)
        e.set(u,y,2,C if abs(u)%2 else K)
        e.set(u,y,1,Q if abs(u)%2 else T)
    for u in range(-3,4):
        e.set(u,68,4,T)


def summit_linings(t):
    """第十八幅。透西门能看见对面内框、两侧暗纹与短石沿，未题作坐凳。"""
    for i, inward in enumerate(('north','east','south','west')):
        f=t.at(0,0,i)
        # 亮框收进暗带内，模型仅取刻线层次。南北两面从东西轴推配。
        f.box(-3,100,7,3,100,7,Q)
        f.box(-4,101,7,4,101,7,'polished_andesite')
        f.box(-4,101,6,4,101,6,QT+'[type=top]')
        for k in PAIR:
            f.col(3*k,92,7,99,J)
            for y in (92,99):
                f.set(3*k,y,7,Q)
            f.col(4*k,92,7,100,'polished_andesite')
            for y in (93,96,99):
                f.set(4*k,y,7,C)
            f.set(4*k,96,6,'stone_button[face=wall,facing='+inward+']')
            # 门脚素沿止于斜壁，不连成整圈。保留两条五格宽的穿堂线。
            for u in (3,4):
                f.set(u*k,92,6,QT)
        # 亭基外镶边仅取门前段。三列铺石从坡口接往阶下，南北随旧踏跺收窄。
        for k in PAIR:
            f.set(2*k,89,13,G)
            f.set(2*k,89,14,'polished_diorite_slab')
            if i%2:
                f.set(2*k,88,15,G)
                f.set(2*k,88,16,'polished_diorite_slab')
        f.set(0,89,13,Q)
        f.set(0,89,14,'quartz_slab')


def hill_reliefs(t):
    """十七至十九幅的立面细部。局部门轴向西，画中左为北，门后双柱保留在山脚。"""
    w=t.at(-118,0,1)
    e=t.at(126,0,1)
    # 图47、48最内弧在南北留口。既有土肩距亭阶高一格半，南北各收一道
    # 短踏跺，上接亭门旧阶，两侧仍能转往东西。3 格净宽与级数属推拟。
    for k in PAIR:
        climb='smooth_sandstone_stairs[facing='+('north' if k>0 else 'south')+']'
        for u in (-1,0,1):
            t.set(u,87,k*16,climb)
            t.set(u,87,k*15,S)
            t.set(u,88,k*15,climb)
    stud='stone_button[face=wall,facing=west]'
    # 西门中券的束叶与两边反卷。拱上保留原券洞，仅在墙面外另分薄石边。
    for k in PAIR:
        inward='north' if k>0 else 'south'
        outward='south' if k>0 else 'north'
        for u,y in ((4,78),(3,79),(2,80),(1,81)):
            w.set(k*u,y,3,relief_turn(outward,True))
        w.set(k*4,78,4,QT)
        w.set(k*4,76,4,QT+'[type=top]')
        for y in (71,75):
            w.set(k*4,y,3,stud)
        # 拱心两侧的短扇叶由檐下分开，止于券背。中央纹样不题字。
        w.set(k*3,81,4,relief_turn(inward,True,True))
        w.set(k*2,82,4,relief_turn(inward,True))
        w.set(k,82,4,C)
        w.set(k,83,4,relief_turn(outward))
        w.set(k,84,4,relief_turn(inward,True,True))
        w.set(2*k,84,4,QT)
        # 两方门楣下的细珠沿顶边折向门腿。每格一点，仅取原物串珠的走向。
        bay=w.at(11*k,0)
        for u in range(-2,3):
            bay.set(u,77,3,Q)
            bay.set(u,77,4,stud)
        for i in PAIR:
            for y in range(70,77):
                bay.set(2*i,y,3,stud)
            # 卷尾上翻，翼片在门楣中央扇面下闭合。
            bay.set(i,78,4,relief_turn('south' if i>0 else 'north'))
            bay.set(2*i,79,4,relief_turn('north' if i>0 else 'south'))
            bay.set(i,80,4,relief_turn('north' if i>0 else 'south',True,True))
        # 四壁柱顶均有一小束三出叶环。只按主柱各立一束，不据重影另添柱列。
        for u in (6,16):
            p=w.at(k*u,0)
            p.set(0,87,1,K)
            p.set(0,87,2,relief_turn('east'))
            p.set(0,88,1,'sandstone_wall')
            p.set(0,89,1,QT)
            for i in PAIR:
                p.set(i,87,1,relief_turn('north' if i>0 else 'south'))
                p.set(i,88,1,QT)
            p.set(0,85,2,C)
            p.set(0,85,3,stud)
        # 侧楣小环的空心，旧横梁缩为一对翻卷。外檐尽端另挑一朵小花。
        bay.set(0,88,0,A)
        bay.set(0,89,0,A)
        bay.set(0,90,0,QT)
        bay.set(0,88,1,CAP)
        for i in PAIR:
            toward='north' if i>0 else 'south'
            bay.set(i,88,0,relief_turn('south' if i>0 else 'north'))
            bay.set(i,89,0,relief_turn(toward,True))
            bay.set(i,90,0,QT)
            bay.set(i*2,89,0,A)
            bay.set(i*2,88,0,relief_turn(toward))
            bay.set(3*i,89,1,A)
            bay.set(3*i,88,1,QT)
        w.set(k*18,86,0,relief_turn(inward,True))
        w.set(k*18,87,0,'sandstone_wall')
        w.set(k*18,88,0,QT)
        # 正中高环的花结在小山花后。环肩收弧，环内仍透天。
        w.set(k*2,90,0,T)
        w.set(k,91,0,QT+'[type=top]')
        w.set(k*2,91,0,relief_turn(inward,True))
        w.set(k*2,92,0,A)
        w.set(k,92,0,relief_turn(inward))
        w.set(k,89,1,relief_turn(inward))
        w.set(k*2,88,2,relief_turn(inward,True))
        w.set(k*3,87,2,relief_turn(inward,True))
        w.set(k,88,2,C)
        w.set(k,87,2,relief_turn(outward))
    w.set(0,83,4,C)
    w.set(0,84,4,S)
    w.set(0,85,4,QT)
    w.set(0,88,2,K)
    w.set(0,89,2,QT)
    w.set(0,90,0,QT)
    w.set(0,92,1,QT)

    # 山亭平楣下的一圈珠缘，截在门脚线以上。斜壁没有同样的门框，不绕至斜面。
    for j,face in enumerate(('south','west','north','east')):
        f=t.at(0,0,j)
        bead='stone_button[face=wall,facing='+face+']'
        for u in range(-3,4):
            f.set(u,100,11,C if u==0 else Q)
            f.set(u,100,12,bead)
        for k in PAIR:
            for y in range(93,100):
                f.set(3*k,y,11,bead)
            # 角柱头下垂的叶饰在正面，至半柱即止。尖瓣和石带错开。
            f.set(4*k,96,11,relief_turn(('north','east','south','west')[j],True,True))
            f.set(4*k,97,11,'sandstone_wall')
        # 上檐轮廓连续，下缘是短垂瓣。只作檐带，不凭卷端和细颈增设露台。
        for u in (-1,0,1):
            f.set(u,114,4,relief_turn(('north','east','south','west')[j],False,True))
            f.set(u,115,4,C if not u else Q)
    # 东牌楼中券花环。两侧各六心与券心一朵，往内壁还有细花，不与外圈合计。
    for u,y in ((0,82),(-1,82),(1,82),(-2,82),(2,82),(-3,81),(3,81),
                (-4,80),(4,80),(-4,79),(4,79),(-4,78),(4,78)):
        e.set(u,y,4,C)
        e.set(u,y,5,stud)
    for k in PAIR:
        e.set(3*k,80,4,relief_turn('south' if k>0 else 'north',True,True))
        e.set(2*k,81,4,relief_turn('south' if k>0 else 'north',True,True))
        e.set(k,83,4,relief_turn('north' if k>0 else 'south'))
    e.set(0,83,4,S)
    e.set(0,84,5,relief_turn('east'))


def hill_crown(t):
    """第十八幅亭顶。大檐以上沿两级收分，珠下小盖两角垂饰与花颈留出空隙。"""
    # 以穿门轴为心，顶饰与旧宝珠同高。重收上层檐板，削掉小盖下面原来伸出的十字肩。
    for u in range(-5,6):
        for v in range(-5,6):
            for y in range(113,124):
                if t.get(u,y,v) not in (None,A):
                    t.set(u,y,v,A)
    for y,r,d,core,edge in ((113,3,5,K,C), (114,4,6,Q,T), (115,4,5,K,C),
                            (116,3,4,K,Q), (117,2,3,S,C), (118,1,2,S,K),
                            (119,1,2,K,C), (120,1,1,Q,C), (121,0,0,J,C),
                            (122,1,2,K,Q), (123,0,0,BR,BR)):
        for u in range(-r,r+1):
            for v in range(-r,r+1):
                a,b=max(abs(u),abs(v)),abs(u)+abs(v)
                if b<=d:
                    t.set(u,y,v,edge if b==d or a==r else core)
    for j in range(4):
        f=t.at(0,0,j)
        inward=('north','east','south','west')[j]
        outward=('south','west','north','east')[j]
        # 门外柱脚有两道线脚。三道台阶和五格净门宽均不移。
        for k in PAIR:
            f.set(3*k,91,11,relief_turn(inward,True))
            f.set(4*k,91,11,Q)
            f.set(4*k,92,11,relief_turn(inward))
            f.set(3*k,92,11,QT)
            f.set(5*k,91,10,Q)
            f.set(5*k,92,10,QT)
        # 大檐弧脚，瓦当是缩写，不能按方块数计图上的细垄。
        for u in range(-4,5):
            f.set(u,107,12,'stone_button[face=wall,facing='+outward+']')
        for u in range(-3,4):
            if f.get(u,108,10) in (None,A):
                f.set(u,108,10,('red_nether_brick_slab' if u%2 else 'waxed_exposed_cut_copper_slab'))
        for y,v,span in ((108,9,3),(109,7,2),(110,6,2),(111,5,1)):
            for u in range(-span,span+1):
                if f.get(u,y,v)==R:
                    f.set(u,y,v,'red_nether_brick_stairs[facing='+inward+']')
        # 小檐下翻，檐腰每正面有一枚上指的叶心，转角翼尖向内收。
        for u in (-1,0,1):
            f.set(u,113,4,relief_turn(inward,True,True))
        for k in PAIR:
            f.set(k*2,115,4,QT)
            f.set(k*2,116,3,relief_turn(inward))
            f.set(k,118,2,relief_turn(inward,False,True))
        f.set(0,115,4,C)
        f.set(0,116,4,relief_turn(inward))
        f.set(0,116,3,C)
        f.set(0,117,3,relief_turn(inward,False,True))
        f.set(0,118,2,'sandstone_wall')
        f.set(0,119,2,QT)
        # 细颈上的伞形小盖。图只见两边下垂，依亭心旋转补背面。
        f.set(0,121,2,'sandstone_wall')
        f.set(0,122,2,CAP)
        for k in PAIR:
            f.set(k,122,2,QT)
        f.set(0,122,1,relief_turn(inward))
        f.set(0,123,1,relief_turn(inward,False,True))


def east_gables(e):
    """第十九幅由山前往东看。两个亭座均有上下两檐、下层双卷和盘结的花枝。"""
    for k in PAIR:
        # 西面读得出上小下大，折角下部的两枝回卷落在同一托带上。背面未照搬。
        p=e.at(12*k,0)
        for n in PAIR:
            into='north' if n>0 else 'south'
            out='south' if n>0 else 'north'
            p.set(n,83,6,relief_turn(into,True,True))
            p.set(n*2,83,6,C)
            p.set(n*3,83,5,relief_turn(into,True,True))
            p.set(n*3,84,5,relief_turn(into))
            p.set(n*2,84,5,relief_turn(out,True,True))
            p.set(n*2,85,5,relief_turn(into))
            p.set(n*2,85,4,C)
            p.set(n*2,86,4,QT)
            p.set(n*3,85,4,CAP)
            p.set(n,84,5,relief_turn(into,True))
            p.set(n,85,5,CAP)
            # 两重檐的夹缝中留一条暗缝。斜边随六角亭原折面转回。
            p.set(n,86,4,relief_turn('east',True,True))
            p.set(n,87,4,QT)
            p.set(2*n,87,3,relief_turn(into))
            p.set(n,88,2,relief_turn('east',False,True))
            p.set(n,89,2,QT)
        p.set(0,84,5,C)
        p.set(0,84,6,relief_turn('east',True,True))
        p.set(0,85,5,K)
        p.set(0,85,6,QT)
        p.set(0,86,4,C)
        p.set(0,87,4,QT)
        p.set(0,87,3,K)
        p.set(0,88,3,relief_turn('east'))
        p.set(0,88,2,C)
        p.set(0,89,2,K)
        p.set(0,89,3,QT)
        # 门前正铺至两侧，斜砖在两肩折向外侧止于树前。保持通轴、树脚和门槛。
        for u in range(4,18):
            for v in range(6,12):
                if e.get(k*u,69,v) not in (None,A):
                    continue
                if v==6 and u>13:
                    continue
                if v<10:
                    slab=Q if ((v+u//2)&1) else G
                else:
                    slab=S if (v+u)%3 else K
                e.set(k*u,68,v,slab)
        # 门旁两池外岸露石分两层，依图作断续的扁石，随原池折线，不伸入水面。
        for v in range(-4,20):
            for u in range(41,32,-1):
                if e.get(k*u,68,v)!=G or e.get(k*(u-1),68,v)!=W:
                    continue
                e.set(k*u,68,v,('tuff','andesite','stone','andesite')[(u+v)%4])
                if e.get(k*u,69,v) in (None,A) and (v+k)%5 in (0,1,2):
                    e.set(k*u,69,v,'andesite_slab' if (v+k)%5 else 'stone_slab')
                break


def relief_turn(to,high=False,cream=False):
    stone='smooth_sandstone' if cream else 'smooth_quartz'
    return stone+'_stairs[facing='+to+',half='+('top' if high else 'bottom')+']'


def mountain_west(w,h):
    # 第十七幅门楣上两副贝扇，弧脚卷出檐板。与东门三段弓形压檐分开处理。
    # 券顶花结。券脚内缘和方门净宽均不动。
    w.set(0,82,3,C)
    w.set(0,83,3,K)
    w.set(0,84,3,Q)
    w.set(0,84,4,QT+'[type=top]')
    w.set(0,85,3,C)
    for k in PAIR:
        bay=w.at(11*k,0)
        for i in PAIR:
            toward='north' if i>0 else 'south'
            bay.set(i*3,78,4,relief_turn(toward,True))
            bay.set(i*3,79,4,QT)
            bay.set(i*2,79,3,relief_turn(toward))
            bay.set(i,79,3,S)
            bay.set(i,80,3,relief_turn(toward,False,True))
            bay.set(i,81,3,QT)
            bay.set(i*2,80,3,QT)
            # 石环底两翼外展，保留当心透空。
            bay.set(i*2,87,1,relief_turn(toward,True))
            bay.set(i*3,87,1,C)
            bay.set(i*3,88,1,QT)
            bay.set(i*4,87,1,CAP)
        bay.set(0,79,3,C)
        bay.set(0,80,3,J)
        bay.set(0,81,3,C)
        bay.set(0,79,4,QT+'[type=top]')
        bay.set(0,80,4,QT)
        for u in (6,16):
            # 四道壁柱上原有薄石顶。补石环脚下的收分和两侧的折叶。
            for i in PAIR:
                w.set((u+i)*k,86,1,relief_turn('north' if k*i>0 else 'south'))
                w.set((u+i)*k,87,0,QT)
            w.set(u*k,86,2,C)
            w.set(u*k,87,1,'diorite_wall')
            w.set(u*k,88,0,QT)
        w.set(k,83,3,relief_turn('north' if k>0 else 'south',True))
        w.set(2*k,82,3,C)
        w.set(3*k,81,3,relief_turn('north' if k>0 else 'south'))
        # 第十八幅山脚两柱。涡脚、束腰、五层方心、叶托、瓶花，自下而上。
        p=h.at(4*k,0)
        p.set(0,70,1,relief_turn('east',True))
        p.set(0,71,1,C)
        p.set(0,72,1,K)
        for i in PAIR:
            p.set(i,71,1,relief_turn('north' if i>0 else 'south'))
            if p.get(i,72,0) in (None,A):p.set(i,72,0,QT)
        for y in range(73,78):
            # 向外的一面五道收口，底二层比上三层厚一格。
            depth=2 if y<=74 else 1
            p.set(0,y,depth-1,C)
            p.set(0,y,depth,relief_turn('east',False,y%2==0))
        p.set(0,78,0,C)
        p.set(0,78,1,relief_turn('east',True))
        p.set(0,79,0,'sandstone_wall')
        p.set(0,80,0,T)
        p.set(0,81,0,QT)
        for i in PAIR:
            p.set(i,76,0,A)
            p.set(i,77,0,relief_turn('north' if i>0 else 'south',True))
            p.set(i,78,0,QT)


def summit_returns(t):
    # 第十八幅台基三道出沿。保留原半格行走坡面，只在柱下补实及在回折处辨出白边。
    for j in range(4):
        f=t.at(0,0,j)
        for u in range(-5,6):
            f.set(u,90,11,Q)
            f.set(u,90,12,QT)
        # 退进门心两道原来分别低半格和一整格，穿堂净高由七格提到八格。
        f.box(-2,99,8,2,99,9,A)
        f.box(-2,100,8,2,100,8,K)
        for k in PAIR:
            f.set(k*3,91,10,Q)
            f.set(k*4,91,10,Q)
            f.set(k*3,92,10,Q)
            f.set(k*4,92,10,Q)
            f.set(k*4,93,11,QT)
            f.set(k*4,99,11,QT+'[type=top]')
            # 门内有退晕。门楣水平通过，不将四券之说径译为圆头。
            f.col(k*3,93,8,97,K)
            f.set(k*3,98,8,C)
            f.set(k*3,99,8,Q)
            f.col(k*3,94,9,97,J)
            f.set(k*3,99,9,C)
            # 大檐脊端下俯的兽首与反卷的脊尾，高度不逾原宝顶。
            f.set(k*5,108,13,relief_turn(('north','east','south','west')[j],True,True))
            f.set(k*5,109,13,K)
            f.set(k*5,109,14,relief_turn(('north','east','south','west')[j],True))
            f.set(k*5,110,13,relief_turn(('south','west','north','east')[j],False,True))
            f.set(k*5,110,14,QT)
            f.set(k*5,109,11,BR)
        # 折面另成山花。沿 45 度面分主绦、底边、斜边。两个正门之间只做一座。
        for u in range(5,11):
            v=15-u
            d=abs(2*u-15)
            f.set(u,100,v,K)
            f.set(u,101,v,Q)
            if d<5:
                f.set(u,102,v,K)
                f.set(u,103,v,Q if d==3 else C)
                f.set(u,104,v,QT if d==3 else Q)
            else:
                f.set(u,102,v,QT)
        for u in range(5,12):
            v=16-u
            d=abs(u-8)
            f.set(u,101,v,Q)
            f.set(u,102,v,C if d==0 else K if d<2 else Q if d==2 else QT)
            if d<2:f.set(u,103,v,K if not d else Q)
            if d<2:f.set(u,104,v,Q if not d else QT)
        f.set(8,105,8,QT)
        # 斜向格心上下分叶，不凿通未见透景的壁面。内侧低于灯底处仍留空。
        f.set(7,93,7,Q)
        f.set(7,94,7,K)
        f.set(7,95,7,C)
        f.set(7,96,7,T)
        f.set(7,97,7,C)
        f.set(7,98,7,K)
        f.set(7,99,7,Q)
        for x,z in ((6,8),(8,6)):
            f.set(x,94,z,QT+'[type=top]')
            f.set(x,95,z,'diorite_wall')
            f.set(x,97,z,'diorite_wall')
            f.set(x,98,z,QT)
        for x,z in ((6,7),(7,6)):
            f.set(x,96,z,'polished_andesite')
        # 柱间成对的花心和卷脚。内侧纹饰为依外面简化的推定。
        f.set(5,94,5,K)
        f.set(5,95,5,C)
        f.set(5,96,5,'light_gray_terracotta')
        f.set(5,97,5,C)
        f.set(5,98,5,K)
        f.set(6,93,6,S)
        f.set(5,93,5,QT+'[type=top]')
        for x,z in ((6,5),(5,6)):
            for y in (95,97):
                f.set(x,y,z,'polished_andesite')


def mountain_court(t):
    """第十七幅两翼园垣顺夹道退向篱端。第十八幅另见篱外两对低柱。"""
    w = t.at(-118,0,1)
    for k in PAIR:
        # west17 旧清单把八堂墙和一根小柱合放在门两侧，挡住了门后的树阵。
        # 只撤原屏及这一柱。外界墙、券口、原门廓和门前卷墩均沿用。
        for u in range(18,61):
            for v in (0,1):
                for y in range(69,81):
                    if w.get(k*u,y,v) not in (None,A):
                        w.set(k*u,y,v,A)
        for u in (22,23,24):
            w.col(u*k,69,2,76 if u==23 else 70,A)

        # 南北园墙原线分别在偏距 65、63。内衬贴近旧墙，外脸不凿孔。
        # 从西向东四宽、四窄相间，宽处有套框及浅心，窄处只有折角暗地。
        wall_z = 65 if k>0 else 63
        z,face = (wall_z-1)*k,(wall_z-2)*k
        a = t.at(-118,0)
        edges = (0,6,10,16,20,26,30,36,40)
        a.box(0,69,z,40,79,z,S)
        a.box(0,69,z,40,69,face,G)
        a.box(0,70,face,40,70,face,K)
        a.box(0,78,face,40,78,face,K)
        a.box(0,79,face,40,79,face,Q)
        a.box(0,80,z,40,80,face,CAP)
        for x in edges:
            a.set(x,70,face,Q)
            a.col(x,71,face,77,J)
            a.set(x,77,face,C)
            a.set(x,78,face,Q)
        for i,(p,q) in enumerate(zip(edges,edges[1:])):
            for x in range(p+1,q):
                side=min(x-p,q-x)==1
                for y in range(71,78):
                    if i%2:
                        m='light_gray_terracotta'
                    elif side or y in (71,77):
                        m='polished_andesite'
                    elif y in (72,76) and abs(x-p-3)==1:
                        m=T
                    else:
                        m=Q
                    a.set(x,y,z,m)
                if side:
                    to='west' if x==p+1 else 'east'
                    a.set(x,71,face,relief_turn(to))
                    a.set(x,77,face,relief_turn(to,True))
                    a.set(x,70,face,Q)
        # 内墙收向二柱之间的侧径。北、南不移旧界，墙头依旧墙压低。
        for x in range(41,45):
            h=79-(x-41)//2
            a.set(x,69,z,G)
            a.col(x,70,z,h-1,S)
            a.set(x,h,z,K)
            a.set(x,h+1,z,CAP)

        # 篱端的小瓶柱独立矮于中央五格石柱。露出瓶腹和花苞，不架过梁。
        for d in (54,61):
            u=k*d
            for dy,m in enumerate((G,K,C,J,K,'sandstone_wall',C,'diorite_wall')):
                w.set(u,69+dy,-45,m)
            w.set(u,71,-44,relief_turn('east',True,True))
            w.set(u,72,-44,QT)
            w.set(u,75,-44,relief_turn('east',True,True))
        # 绿篱上缘在第十八幅有向外挑的一线及内收顶。就原叶墙出沿。
        for d in range(7,54):
            w.set(k*d,75,-44,L)

        # 正门两翼大反卷，上接折边，下脚内扣。在低卷石外再留石台。
        into='north' if k>0 else 'south'
        out='south' if k>0 else 'north'
        for u in (18,19,20):
            w.set(u*k,69,1,G)
            w.set(u*k,70,1,K)
        w.col(k*20,69,2,70,G)
        for u,h in ((18,77),(19,74),(20,72)):
            w.col(k*u,71,1,h,S)
            w.set(k*u,h+1,1,relief_turn(into))
        for u,y,m in ((18,78,CAP),(18,77,C),(18,76,relief_turn(into,True)),
                      (19,74,relief_turn(into)),(19,73,relief_turn(out,True)),
                      (19,72,C),(20,71,relief_turn(out)),(20,72,relief_turn(into))):
            w.set(k*u,y,2,m)
        # 边柱心垂直三段，窄额枋内横向两叶夹花。门洞两脚的矮墩不重复加高。
        for u in (6,16):
            for y in ((73,76) if u==16 else (76,)):
                w.set(k*u,y,3,C)
            w.set(k*u,77,3,relief_turn('east',True,True))
            w.set(k*u,79,3,C)
            w.set(k*u,80,3,relief_turn('east',True))
            w.set(k*u,82,3,QT+'[type=top]')
            w.set(k*u,83,3,C)
        for u in (4,9,13):
            for y in (71,75):
                w.set(k*u,y,2,C)
        w.set(k*11,83,2,C)
        for n in PAIR:
            w.set(k*(11+n),83,2,J+'[axis=z]')
            w.set(k*(11+2*n),83,2,K)
        # 门顶花环外有两只下垂的小环。卷端落在原台上。
        for d in (8,14):
            w.set(k*d,88,1,'sandstone_wall')
            w.set(k*d,89,1,QT)
        w.set(17*k,85,1,'sandstone_wall')
        w.set(17*k,86,1,C)
        w.set(17*k,87,1,QT)


def summit_courses184(t):
    """第十八幅。瓦口下白线绕角，斜壁花带从两侧柱头折入。背面按同构推配。"""
    for j in range(4):
        f=t.at(0,0,j)
        # 八个脊端下接回内一行的檐板。直面留出原瓦当。
        for k in PAIR:
            f.set(k*5,106,12,Q)
            f.set(k*5,107,13,QT+'[type=top]')
        for u in range(6,12):
            f.set(u,106,17-u,QT+'[type=top]')
        # 斜面山花下，上层窄带咬住花心上沿。里外错一格，不能只在角上相碰。
        for u in (5,6,8,9):
            f.set(u,99,14-u,C if u in (5,9) else Q)
        for u in range(5,11):
            f.set(u,99,15-u,CAP+'[type=top]')
        # 亮框上楣顺两侧柱线，保持五格宽、八格高。亭内折角收边为推拟。
        axis='z' if j%2 else 'x'
        for u in (-2,-1,0,1,2):
            f.set(u,100,7,'quartz_pillar[axis='+axis+']' if u else C)
        for u in (-4,-3,3,4):
            f.set(u,100,6,'polished_andesite_slab[type=top]')
        for u,v in ((5,6),(5,5),(6,5)):
            f.set(u,101,v,QT+'[type=top]')


def summit_eaves(t):
    """第十八幅：相邻山花交接处有独立细瓶。门两旁柱头下接窄叶。"""
    for j in range(4):
        f=t.at(0,0,j)
        for k in PAIR:
            f.set(k*5,102,11,Q)
            f.set(k*5,103,11,'diorite_wall')
            f.set(k*5,104,11,C)
            f.set(k*5,105,11,'sandstone_wall')
            f.set(k*4,99,11,relief_turn(('north','east','south','west')[j],True,True))
            f.set(k*4,98,11,C)
            f.set(k*4,97,11,relief_turn(('north','east','south','west')[j],True))
            f.set(k*4,96,11,'sandstone_wall')
            # 门边连珠压在线脚内，不收窄五格通口。
            f.col(k*3,94,10,97,J)
            f.set(k*3,99,10,C)
            f.set(k*3,100,10,K)
            f.set(k*2,102,12,relief_turn(('east','south','west','north')[(j+int(k>0)*2)%4]))
            f.set(k,103,12,relief_turn(('east','south','west','north')[(j+int(k>0)*2)%4],True,True))


def east_shell(e):
    """第十九幅：正券楣顶盔甲下的短槽和两边反卷，中券腿上为两头大、中间小的长花心。"""
    # 中花两边各四道竖槽。薄肋取开立的浅色活板作断面，后衬暗石。
    # 槽脚向中央起拱，中央留给檐心花，不能把盔下全排都作成横窗。
    e.set(0,87,2,K)
    e.set(0,87,3,'sandstone_wall')
    e.set(0,88,3,QT)
    e.set(0,86,2,C)
    e.set(0,86,3,relief_turn('east',True))
    for k in PAIR:
        toward='north' if k>0 else 'south'
        for i in range(1,4):
            e.set(k*i,87,2,K)
            e.set(k*i,87,3,'birch_trapdoor[facing='+('south' if k>0 else 'north')+',open=true]')
            e.set(k*i,88,2,Q)
            e.set(k*i,88,3,QT)
            e.set(k*i,86,2,relief_turn(toward) if i==2 else K)
        e.set(k,86,3,QT+'[type=top]')
        e.set(k*4,86,3,C)
        e.set(k*4,86,2,K)
        e.set(k*4,86,1,C)
        e.set(k*4,87,1,relief_turn(toward))
        e.set(k*4,87,2,relief_turn(toward,False,True))
        e.set(k*4,87,3,relief_turn(toward,False,True))
        e.set(k*4,70,3,K)
        e.set(k*4,72,3,J)
        e.set(k*4,73,3,C)
        e.set(k*4,74,3,J)
        for y in (71,75):
            e.set(k*4,y,4,relief_turn('east',y==75,True))
        e.set(k*4,73,4,QT+'[type=top]')



def mountain_east(e):
    """第十九幅从西望东，正面景物依图，背后仍从清单。局部 u 向南，v 向西。"""
    # 盔甲、鼓面和斜出器仗。檐上三组高低有别，取石作轮廓，不立实物军旗。
    e.box(-3,88,-1,3,88,1,Q)
    e.box(-2,89,0,2,89,0,K)
    e.set(0,89,1,C)
    e.set(0,90,1,J)
    e.set(0,91,1,C)
    e.set(0,92,0,T)
    e.set(0,93,0,QT)
    e.set(0,92,1,'diorite_wall')
    e.set(0,93,1,QT)
    for k in PAIR:
        toward='north' if k>0 else 'south'
        e.set(3*k,89,0,relief_turn(toward))
        e.set(3*k,89,1,C)
        e.set(3*k,90,0,QT)
        e.set(2*k,89,1,J+'[axis=x]')
        e.set(2*k,90,0,K)
        e.set(2*k,91,0,'diorite_wall')
        e.set(k,90,1,relief_turn(toward,True,True))
        e.set(k,91,0,relief_turn(toward))
        e.set(k,91,1,relief_turn(toward,False,True))
        e.set(k,89,2,QT)
        # 中券收头，弧上花环至券脚的两根雕带。
        e.set(k,84,4,Q)
        e.set(2*k,83,4,relief_turn(toward))
        e.set(3*k,82,4,C)
        e.set(4*k,81,4,relief_turn(toward))
        e.set(4*k,80,4,C)
        e.set(4*k,79,4,QT+'[type=top]')
        e.set(4*k,78,4,Q)
        e.set(4*k,77,4,C)
        for y in (71,75):e.set(4*k,y,3,C)
        # 六处盆脚，上生盘柱藤枝。图上主、次门夹柱两边各一株，外柱内侧另有一株。
        for u,v,side in ((5,4,1),(9,5,-1),(18,5,-1)):
            p=e.at(u*k,0)
            lean=side*k
            bend='south' if lean>0 else 'north'
            p.set(0,69,v,G)
            p.set(0,70,v,C)
            p.set(0,71,v,'sandstone_wall')
            p.set(0,72,v,relief_turn('east',True,True))
            p.set(0,73,v,'diorite_wall')
            p.set(0,74,v,relief_turn(bend))
            p.set(lean,74,v,relief_turn(bend,True,True))
            p.set(lean,75,v,'sandstone_wall')
            p.set(lean,76,v,C)
            p.set(0,76,v,relief_turn(bend,True))
            p.set(0,77,v,'sandstone_wall')
            p.set(lean,77,v,relief_turn(bend))
            p.set(0,78,v,QT)
            p.set(0,76,v+1,QT+'[type=top]')
            p.set(0,77,v+1,CAP)
        e.set(10*k,72,6,C)
        e.set(10*k,74,6,'sandstone_wall')
        e.set(10*k,75,6,relief_turn(toward))
        e.set(10*k,76,6,K)
        for u,v in ((7,4),(17,5)):
            p=e.at(u*k,0)
            p.set(0,69,v,G)
            p.set(0,70,v,Q)
            p.col(0,71,v,76,J)
            p.set(0,77,v,C)
            p.set(0,78,v,K)
            p.set(0,79,v,T)
            p.set(0,80,v,Q)
            # 两内柱头为成对的束兵器，两外柱头以横卧石鼓为心。
            r=2 if u==7 else 3
            p.set(0,83,r,C)
            p.set(0,84,r,K)
            p.set(0,85,r,C if u==7 else J+'[axis=x]')
            p.set(0,86,r,'sandstone_wall')
            p.set(0,87,r,QT)
            for i in PAIR:
                p.set(i,84,r,relief_turn('north' if i>0 else 'south',True))
                p.set(i,85,r,relief_turn('north' if i>0 else 'south',False,True))
                p.set(i,86,r,QT)
            if u==17:p.set(0,85,r+1,J+'[axis=x]')
        # 方门上翻卷的断楣及扇贝，亭顶高瓶与两耳。两侧可斜穿，不堵亭内三门。
        p=e.at(15*k,0)
        for i in PAIR:
            a='north' if i>0 else 'south'
            p.set(i,77,7,QT+'[type=top]')
            p.set(i,78,7,relief_turn(a,False,True))
            p.set(i*2,78,6,relief_turn(a))
            p.set(i*2,79,6,QT)
        p.set(0,77,6,Q)
        p.set(0,78,6,C)
        p.set(0,78,7,C)
        p.set(0,79,6,K)
        p.set(0,79,7,QT)
        p=e.at(12*k,0)
        p.set(0,89,0,Q)
        p.set(0,90,0,C)
        p.set(0,91,0,'sandstone_wall')
        p.set(0,92,0,C)
        p.set(0,93,0,T)
        p.set(0,94,0,QT)
        for i in PAIR:
            a='north' if i>0 else 'south'
            p.set(i,90,0,Q)
            p.set(i,91,0,relief_turn(a,True,True))
            p.set(i,92,0,relief_turn(a))
            p.set(i,93,0,QT)
            p.set(0,92,i,relief_turn('east' if i>0 else 'west'))
            p.set(0,93,i,QT)
        # 两头窄壁的托瓶在外缘，附壁，不占通池的正南北口。
        p=e.at(20*k,0)
        p.set(0,71,7,relief_turn('east',True))
        p.set(0,72,7,K)
        p.set(0,73,7,'sandstone_wall')
        p.set(0,74,7,relief_turn('east',True,True))
        p.set(0,75,7,C)
        p.set(0,76,7,QT)
        p.set(0,77,6,J)
        p.set(0,78,6,C)
        p.set(0,79,6,K)
        p.set(0,80,6,Q)
        p.set(0,81,5,C)
        p.set(0,82,5,'sandstone_wall')
        p.set(0,83,5,QT)
        # 图59与释文：内对角一丈二尺。东西相对的内转角在中腰用半柱取 7.5 格。
        # 两个斜进门和朝池一门仍留开，斜角柱近棱落在 (1.5,3.5)。
        for h in PAIR:
            e.col(12*k,69,5*h,76,S)
            e.set(12*k,69,4*h,G)
            e.set(12*k,70,4*h,Q)
            e.col(12*k,71,4*h,75,'sandstone_wall')
            e.set(12*k,76,4*h,C)
            e.set(12*k,77,4*h,Q)
            # 正对两斜门的实墙向内退棱，仍保留进门折转处的三格宽。
            near=12-h
            e.col(k*near,69,4*h,77,S)
            e.set(k*near,69,4*h,G)
            e.set(k*near,76,4*h,K)
            for u in (8,16):
                e.col(k*u,69,2*h,77,J)
                e.set(k*u,69,2*h,G)
                e.set(k*u,70,2*h,Q)
                e.set(k*u,76,2*h,C)
        e.box(8*k,69,-1,8*k,77,1,S)
        e.box(8*k,69,-1,8*k,69,1,G)
        e.box(8*k,76,-1,8*k,76,1,K)
        e.box(8*k,77,-1,8*k,77,1,Q)
        # 窄壁托瓶之后现有洞口的退层，保持门内地坪、吊灯及净宽。
        for i in PAIR:
            for a in (18,21):
                e.set(a*k,69,i*2,Q)
                e.set(a*k,70,i*2,K)
                e.col(a*k,71,i*2,76,J)
                e.set(a*k,77,i*2,C)
            e.set(19*k,77,i*2,K)
    e.set(0,84,4,K)
    e.set(0,85,4,C)
    e.set(0,86,4,QT)


def fanghe_steps(s,e):
    """图59、图60及第二十幅。d 从岸线指向湖内，u 横向。先回折干阶，水下收至约十四格。"""
    t=s.at(e*145,0,1 if e>0 else 3)
    # 低于岸边地坪的折阶落在原矩形水面以外。按每一排台脚限地基高度，
    # 免得总装时原生泥面从踏石中冒出。四小段都在旧实心石基内。
    for side in PAIR:
        t.b.land(*t.pos(7*side,0),*t.pos(13*side,1 if e>0 else 0),65)
    # 同为圆转的踏跺，图59西阶顶第一道横线仅占通宽约三成，转角较早。
    # 图60下部有宽足台。这里用四道半宽和一整道足台保留这个差别。
    west=((5,4),(6,6,4),(7,7,6,5),(8,8,8,7,6))
    # 第二十幅东阶，顶、底两道端距约810:1377。各排由驳岸到临水前沿，
    # 依序给出同一标高在各列的半宽，前部短、两翼向岸回转。末级沿用水线石。
    east=((7,),(8,7),(9,8,7),(10,9,9,7),(11,10,10,9,7),
          (12,11,11,11,10,8),(13,13,13,12,12,11,9))
    for d in range(8):
        w=13-max(0,d-5)
        for u in range(-w,w+1):
            a=abs(u)
            if e<0:
                n=next((i for i,r in enumerate(west) if d<len(r) and a<=r[d]),max(4,d-1))
                if a==13:n=2 if not d else 3 if d<4 else 4
            else:
                n=next((i-1 for i,r in enumerate(east) if d<len(r) and a<=r[d]),6)
                if d==0:t.set(u,69,-1,QT)
            y=68-n//2
            t.col(u,62,d,65,G)
            if y>66:t.col(u,66,d,y-1,Q if y==69 else G)
            if y==65:
                # 两翼回入先前的石基，不替换水线的端石，也不动含水阶。
                if d==7:t.set(u,65,d,Q)
            else:
                tread=QT if n%2 else Q
                if a==13 and e<0:tread='polished_diorite_slab' if n%2 else G
                if not n and e<0 and not d and a<=3:tread=G
                if a in (3,9) and n%2 and d>1:tread='quartz_slab'
                # 东阶各级端头顺次回折。只在此级外缘削去下行侧半格，不在低一级上反起棱。
                if e>0 and n in (0,2,4) and (d or n==4) and a==east[n+1][d]:
                    face='east' if d==n+1 else 'north' if u>0 else 'south'
                    tread='smooth_quartz_stairs[facing='+face+']'
                if e<0 and n in (0,2) and d<=n and a==west[n][d]:
                    face='south' if u>0 else 'north'
                    tread='smooth_quartz_stairs[facing='+face+']'
                t.set(u,y,d,tread)
            if y<68:t.box(u,y+1,d,u,68,d,A)
    # 图59轴上各可分出约十一道线，深浅与实测时的水面没有题高。
    # 本池仍在 Y65。浅水的原第一道整阶不动，再以含水半石接两道落差和阶脚。
    # 图59西阶最外两道，按岸口27格取七条截面。阶脚外的两角接泥底，
    # 东阶另有反卷，不套用西侧。水下分层与土石用料均为推拟。
    west_toe=(13,13,12,12,11,10,7)
    west_inner=(12,12,11,10,9,6,-1)
    for d in range(8,15):
        w=min(13,24-d)
        for u in range(-w,w+1):
            a=abs(u)
            if d==8 and a<=10:rank=0
            elif d<=10 and a<=12 and d+a<=20:rank=1
            elif d<=12 and a<=12 and d+a<=22:rank=2
            else:rank=3
            if e<0:
                if a>west_toe[d-8]:
                    t.set(u,62,d,'gravel' if (u+2*d)%5<2 else 'clay')
                    t.set(u,63,d,W)
                    continue
                if a>west_inner[d-8]:
                    rank=3
            t.set(u,62,d,G)
            if rank<2:
                t.set(u,63,d,G)
                t.set(u,64,d,Q if not rank else 'smooth_quartz_slab[waterlogged=true]')
            else:
                t.set(u,63,d,Q if rank==2 else 'smooth_quartz_slab[waterlogged=true]')

    fanghe_submerged_returns(t,e)


def fanghe_submerged_returns(t,e):
    """图59两岸阶头回折。干阶在 d=6、7 收窄，水下石脚仍接两肩。"""
    # 图48和图91所示岸线不另开口。两端各补三列底石，均在水面之下。
    # 半级、埋深随现有足台推拟。东端回折迟一排，西端早收，不套成同一圆弧。
    half='smooth_quartz_slab[waterlogged=true]'
    for k in PAIR:
        for a,d,top in ((13,6,Q),(12,7,Q),(13,7,half)):
            t.col(k*a,62,d,63,G)
            t.set(k*a,64,d,top)
        if e>0:
            t.set(k*13,63,8,Q)
        else:
            # 旧地势在石阶回头上方尚压着一层泥砂。仅清踏缘，不动外侧泥滩。
            for a,d in ((13,8),(13,9),(12,9)):
                t.set(k*a,64,d,W)


def fanghe_revetment(s,e):
    # 第十九幅券洞内的错缝条石与第二十幅低矮驳岸。石缝和转折以格距推拟。
    # 四角仍压在原填石上，岸顶随斜肩折转，留出岸旁步道。
    stone=('smooth_stone',G,'smooth_stone',G,G,'polished_andesite')
    for j in PAIR:
        for v in range(14,49):
            z=j*v
            # 东北角旧水线在岸肩前尚有两格露土，照实砌到水边，不外占水面。
            edge=max(int(e>0 and j<0 and v>=41),v-42)
            for d in range(edge+1):
                u=e*(145-d)
                # 靠水一列坐实到水面下一格，与旧角石同深，低岸外不加地坪。
                s.set(u,64,z,G)
                for y in (65,66,67):
                    n=(v+d+y*2)//3
                    s.set(u,y,z,G if y==65 else stone[(n+y)%len(stone)])
                # 西面阶外条石平接栏前铺石。东面岸脚露出低条，斜驳岸上接画街。
                if d==edge:
                    if e>0:
                        s.set(u,67,z,S)
                        s.set(u,68,z,'smooth_sandstone_stairs[facing=east]')
                    else:s.set(u,68,z,Q if v%4!=1 else G)
                else:s.set(u,68,z,K if d+2<edge else G)
            if e>0:
                # 依画保留东岸矮沿，不沿用西岸柱瓶。外沿随池角折转，靠牌坊一侧不抬高。
                s.set(145,69,z,A)
                # 从长直段沿圆角收进，内缘错开半踏，避免叠在驳岸的上斜面。
                for cap in range(max(-1,edge-2),edge):
                    s.set(145-cap,68,z,Q)
                    s.set(145-cap,69,z,QT)

        if e>0:
            # 第二十幅近水压脚后，两个角各有两道折肩。从画街向池中量，
            # 低处贴旧驳岸，高处先退一小折再顺长岸。水面及伸入池内的阶不动。
            side='south' if j>0 else 'north'
            for v in range(36,49):
                z=j*v
                ledge=145-max(int(j<0 and v>=41),v-42)
                s.set(ledge,66,z,'polished_andesite')
                if v<40:continue
                half=(v in (41,42,45,46))
                # 水际一线暗石，以上两段斜切。两短肩面东，两肩之间与末尾转向长岸。
                slope='east' if v<=42 or v in (45,46) else side
                s.set(ledge,67,z,S)
                s.set(ledge,68,z,'smooth_sandstone_slab' if half else 'smooth_sandstone_stairs[facing='+slope+']')
                s.set(ledge+1,68,z,'smooth_sandstone_stairs[facing='+slope+']' if half else Q)
                s.set(ledge+1,69,z,A if half else QT)
                s.set(ledge+2,68,z,Q)
                if v>=43 or half:s.set(ledge+2,69,z,QT)
            for u in range(132,139):
                s.set(u,66,j*(49 if j<0 else 48),'polished_andesite')


def fanghe_long_edges(s):
    # 资料570文件页160述整齐条石，第20幅低岸坡脚。南侧陆面与预置铺石原差一列。
    # 接到出水口的外肩为止。条石拼缝、颜色仅为说明层次，不延改水口和长岸树行。
    for j,z in ((-1,-49),(1,48)):
        face='north' if j<0 else 'south'
        for u in range(-138,139):
            if j>0 and -14<=u<=11:continue
            s.set(u,65,z,G)
            for y in (66,67):
                course=(u+2*(y-66))%14
                mat=G if course<4 else 'smooth_stone' if course<8 else 'smooth_sandstone' if course<11 else 'smooth_stone'
                s.set(u,y,z,mat)
            s.set(u,68,z,'smooth_sandstone_stairs[facing='+face+']')


def fanghe_vases(t,posts):
    """图59西阶南十三档。按栏旁墨样收瓶足，扶手与地栿在望柱旁夹出透孔。"""
    for x,z in posts:
        # 原栏、瓶各占两格。借独立浅栅代窄足，窄石代瓶腹，不另叠瓶盖。
        t.set(x,71,z,'birch_fence')
        t.set(x,72,z,'diorite_wall')
    # 折角后石路与栏脚相隔一格草缝。沿栏嵌边到斜段原铺地，与后路同高。
    for v in range(10,35):
        t.set(-7,68,v,G if v in (10,12,15,17,20,23,26,30,34) else 'smooth_stone')

    # 图59西南内弧早于栏尾向东回折。下表是自原直岸向水心的外皮偏移，
    # 按阶轴以南每格约十像素读到 Z695，终点接南岸原有的斜脚。
    for v,stop in enumerate((1,2,3,4,5,5,6,7,8,9),38):
        for u in range(max(0,v-42)+1,stop+1):
            t.col(u,65,v,66,G if u==stop else 'smooth_stone')
            t.set(u,67,v,'smooth_sandstone' if u==stop else 'smooth_stone')
            t.set(u,68,v,G if u==stop else K)


def fanghe_west_rail(s):
    """样式房图59西南栏十三档。短边先随阶，向陆侧折，再沿长弧返向水边。北侧对设。"""
    # 坐标自西岸正中起，第一数向湖内，第二数向南。末档按南端可辨的横墨收住。
    # 图59以西蹬道轴为零。近阶两档短，向陆折出一档，长弧越过池角。
    # 原页南向 1648、1668、1693 像素间另有短档。最后一道横墨在约 1967，
    # 向园墙延伸的双线不再推置花瓶。栏高三尺一寸、瓶二尺八寸，分取两格。
    posts=((-1,6),(-1,9),(-2,12),(-6,12),(-6,15),(-6,17),(-6,20),
           (-6,23),(-6,26),(-5,30),(-4,34),(-2,38),(1,42),(5,46))
    t=s.at(-145,0)
    for k in PAIR:
        # 直线和斜档均顺着折线两向咬合，扶手、地栿不中断。
        def pave(x,v):
            t.set(x,68,k*v,G)
            t.set(x,67,k*v,'smooth_stone')
        for (x,v),(a,c) in zip(posts,posts[1:]):
            route=[(x,v)]
            for m,n in list(segment(x,v,a,c))[1:]:
                l,h=route[-1]
                if m!=l and n!=h:route.append((l,n))
                route.append((m,n))
            for i,(u,z) in enumerate(route[1:-1],1):
                pave(u,z)
                q,r=route[i-1] if 2*i<len(route) else route[i+1]
                face='east' if q>u else 'west' if q<u else 'south' if k*(r-z)>0 else 'north'
                at_post=i==1 or i==len(route)-2
                # 地样另有栏板立面草样，上下通枋之间交错短线与透空并列。
                # 南段档端上下牙对齐，北段沿旧，上面仍通手，较长斜档中部再设一交点。
                if at_post and len(route)>3:
                    opposite={'west':'east','east':'west','north':'south','south':'north'}[face]
                    t.set(u,69,k*z,'smooth_sandstone_stairs[facing='+face+']')
                    # 图59南栏草样孔口在档中，上牙与下脚同向靠柱，北段留旧。
                    top=face if k>0 else opposite
                    t.set(u,70,k*z,'smooth_quartz_stairs[facing='+top+',half=top]')
                elif len(route)>=6 and i==len(route)//2:
                    t.set(u,69,k*z,'smooth_sandstone_stairs[facing='+face+']')
                    t.set(u,70,k*z,'smooth_quartz_stairs[facing='+face+',half=top]')
                else:
                    t.set(u,69,k*z,'polished_diorite_slab')
                    t.set(u,70,k*z,'smooth_quartz_slab[type=top]')
        for x,v in posts:
            pave(x,v)
            t.set(x,69,k*v,J)
            t.set(x,70,k*v,C)
            # 柱顶收脚后出腹，不另叠顶珠。
            t.set(x,71,k*v,'sandstone_wall')
            t.set(x,72,k*v,C)
    # 栏后通行，折角内围出窄台，中心保留原石路和定位点。
    for k in PAIR:
        for v in range(4,50):
            rear=-8+max(0,v-32)//3
            for u in (rear-1,rear):
                t.set(u,68,k*v,K if u==rear else G)
            if v<=6:
                for u in range(-7,-2):
                    t.set(u,68,k*v,G if v==4 else K)
            # 图59西南角两弧同行。栏后路与岸路合拢前，消去夹出的短草缝。
            # 北端随原栏对设。只接平铺地，保留石栏、直段边地及原踏面高度。
            if 43<=v<=46:
                for d in range(rear+1,-2):
                    if t.get(d,68,k*v) is None:t.set(d,68,k*v,K)
            if v<10 or v>42:continue
            # 直段后移到靠近西阶折角处。铺石止于栏内，斜段顺岸收口。
            for d in range(-6,0):
                if t.get(d,67,k*v) is None:t.set(d,67,k*v,'smooth_stone')
                if t.get(d,68,k*v) is None:t.set(d,68,k*v,S if d>-4 else K)
        # 两肩低石接至栏外窄边，留两格从水边回到长岸侧面的落脚处。缓坡为通行推拟。
        for v in (12,13,14):
            t.set(-1,68,k*v,'polished_diorite_slab' if v==13 else G)
        t.set(0,68,k*14,'polished_diorite_slab')
    fanghe_vases(t,posts)


def river(b):
    s=Site(b,*P(1268,450))
    # 方河长45丈，宽15丈。两岸伸入的弧角蹬道及花瓶栏杆。
    b.water(*s.pos(-144,-48),*s.pos(143,47))
    for k in PAIR:
        for i,j in (((-147,147),) if k<0 else ((-147,-13),(10,147))):
            s.box(i,65,k*49,j,68,k*51,G)
            s.box(i,68,k*49,j,68,k*51,K)
        s.box(k*145,64,-48,k*147,68,48,G)
        s.box(k*145,68,-48,k*147,68,48,K)
        for i in range(-137,115,12):  # 两岸末三株随东岸角石安放，见 fanghe_edges。
            if k<0 or abs(i)>10: cypress(s,i,-55 if k<0 else 56,10+(i%3))
        if k>0:
            # 湖东旧清单以素坯的石阶与两道栏柱作校核，待画街安定再照图59收踏边。
            a=s.at(145,0,1)
            for v in range(9):
                w=13-max(0,v-5)
                a.box(-w,62,v,w,68-v//2,v,G)
                a.box(-w,68-v//2,v,w,68-v//2,v,Q)
            for j in PAIR:
                for u in range(14,47):
                    a.set(u*j,69,0,C)
        for x in range(6):
            for z in range(6-x):
                s.box(k*(144-x),64,-48,k*(144-x),68,-48+z,G)
                s.box(k*(144-x),64,48-z,k*(144-x),68,48-z,G)
    fanghe_outlet(s)
    luosi_pools(s.at(-214,0))
    s.path(-190,0,-147,0,3)
    s.path(147,0,161,0,3)
    fanghe_steps(s,-1)
    fanghe_revetment(s,-1)
    fanghe_west_rail(s)
    fanghe_long_edges(s)
    s.mark('方河',-149,0)


def fanghe_side_channel(b):
    """图59、91和卷588卷首。方河与北墙之间有另一条窄沟，贴东阶外折向南墙。"""
    # 只到长墙内侧。图未注起讫孔式及沟底标高，不凿墙，不使其并入方河。
    # 图59与图91东北角转弧不同，在阶前路外留两格浅槽。草岸与旧石铺高度不变。
    wet={(x,z) for x in range(4604,4959) for z in (591,592)}
    wet.update(((4604,590),(4605,590)))
    # 以折线近似圆转，中间各断面交叠，不能只靠对角通水。
    for z,a,c in ((591,4959,4961),(592,4959,4963),(593,4962,4964),
                  (594,4964,4965),(595,4965,4966),(596,4965,4967),
                  (597,4966,4967),(598,4966,4968),(599,4967,4968)):
        wet.update((x,z) for x in range(a,c+1))
    wet.update((x,z) for z in range(600,714) for x in (4967,4968))
    rim={(x+dx,z+dz) for x,z in wet for dx,dz in ((1,0),(-1,0),(0,-1),(0,1))}-wet
    for x,z in sorted(wet|rim):
        if (x,z) in wet:
            b.set(x,66,z,'gravel' if (x+2*z)%7<2 else 'stone')
            b.set(x,67,z,W)
        else:
            b.set(x,66,z,'andesite')
            b.set(x,67,z,'stone' if (x+z)%4 else 'tuff')
        # 蹬道和牌坊之间已有整段铺地，保留原砖作盖。弯头跨原岸路的短段同高收缝。
        if b.get(x,68,z) is not None or b.get(x,69,z) is not None:continue
        if (x,z) in wet:
            b.set(x,68,z,(G if z%3 else 'polished_andesite') if 596<=z<=699 else W)
        elif z not in (589,714):
            b.set(x,68,z,'andesite' if (x+2*z)%5<2 else 'stone')


def fanghe_outlet(s):
    # 图59南口西肩较舒，东肩稍急。原有十一格水道不移，喉前七排向外放宽。
    s.b.water(*s.pos(-5,48),*s.pos(5,67))
    lips=((12,9),(10,8),(9,7),(8,6),(7,6),(6,5),(6,5))
    for z in range(48,65):
        widths=lips[z-48] if z<55 else (5,5)
        for k,r in zip(PAIR,widths):
            if r>5:
                # 图59两肩收束，水下无满铺实证。贴岸留石脚，两格缓滩再落至槽底。
                # 泥砾分布及深度推拟，保留十一格中槽、水面与南墙水关。
                s.b.water(*s.pos(k*6,z),*s.pos(k*r,z))
                for d in range(6,r+1):
                    bank=r-d
                    cap='andesite' if not bank else 'gravel' if (d+z+k)%4<2 else 'clay'
                    bed=63 if bank>2 else 64
                    s.col(k*d,62,z,bed-1,'andesite')
                    s.set(k*d,bed,z,cap)
                    s.col(k*d,bed+1,z,65,W)
            # 岸肩压顶随水线向南转折，转角处连缝。西、东两端接原岸路。
            edge=r+1
            hi=(14 if k<0 else 11) if z<52 else (12 if k<0 else 10) if z<54 else edge+2 if z<=59 else edge
            s.box(k*edge,65,z,k*hi,68,z,G)
            s.box(k*edge,68,z,k*hi,68,z,K)
            s.col(k*edge,62,z,67,'andesite')
            s.set(k*edge,66,z,'polished_andesite')
            s.set(k*edge,68,z,Q if z in (48,55,59,64) else G)
            if z<=59:
                s.set(k*(edge+1),68,z,G if z%3 else 'polished_andesite')
    _fanghe_gate(s)


def _fanghe_gate(s):
    """样073-2北端水关，图48、59南口与图91墙线。沿既有岸线收口，不推演暗渠。"""
    b=s.b
    # 起自方河南岸的敞口留到 Z711。条石上下层别缝，肩线沿原图已落位的水面。
    for z in range(48,64):
        west,east=((12,9),(10,8),(9,7),(8,6),(7,6),(6,5),(6,5))[z-48] if z<55 else (5,5)
        for k,r in ((-1,west),(1,east)):
            a=k*(r+1)
            for y in (65,66,67):
                j=(z+r+2*(y-65))%9
                s.set(a,y,z,G if y==65 else 'polished_andesite' if j<4 else 'smooth_stone' if j<8 else G)
            s.set(a,68,z,'smooth_sandstone_stairs[facing=south]' if z==48 else
                  Q if z in (49,55,63) else G if z%4 else 'smooth_stone')
            if z>=55:
                s.set(a+k,68,z,K)
    # 护岸以下均为原河床。仅复述冻结格网已有的定水范围，防墙脚外扩把水误填。
    for x,z,u,v in ((4807,713,4822,713),(4807,714,4823,719),(4808,720,4823,721)):
        b.water(x,z,u,v)
    # 图91墙内外各收一次。墙心处两脚相隔18格，南口较窄水道中线偏西一格。
    for z in range(713,723):
        west=4806 if z<720 else 4807
        east=4823 if z==713 else 4824 if z<722 else 4825
        for k,x in ((-1,west),(1,east)):
            # 入水石脚，临溪两重束腰，转东南时随溪收为一道岸石。
            n=2 if z<=719 else 1
            top=68 if z<=719 else 67 if z<=721 else 66
            b.fill(x,61,z,x+n*k,top,z,G)
            b.set(x,65,z,'andesite')
            b.set(x,66,z,'polished_andesite')
            if top>66:b.set(x,67,z,'smooth_stone' if z%3 else G)
            if top>=68:b.set(x,68,z,Q if z in (714,719) else 'smooth_stone')
    # 样073-2外水关两道横收后接不齐石岸。只在转角上接条石与岸根，尽端不作码头。
    for a,c,z in ((4803,4806,719),(4824,4827,719),(4804,4807,720),
                  (4824,4826,720),(4806,4807,721),(4824,4825,721)):
        for x in range(a,c+1):
            b.set(x,68,z,('smooth_stone','andesite',G,'polished_andesite')[(x+z//2)%4])
            if z==719:b.set(x,67,z,'polished_andesite')
    # 上两排束口石取整段，下面石脚随溪面一侧先退、另一侧后退。
    for x in (4806,4824):
        b.set(x,68,719,Q)
    # 两翼短石基，原南墙柱、墙、压顶在此端齐。中间仅以无字素石墙带跨水。
    for a,c in ((4796,4805),(4825,4836)):
        b.fill(a,62,715,c,68,716,G)
        b.fill(a,67,715,c,67,716,'andesite')
        b.fill(a,68,715,c,68,716,'smooth_stone')
    for x in (4806,4824):
        b.fill(x,68,715,x,73,717,G)
        b.fill(x,69,718,x,71,718,'polished_andesite')
        b.set(x,72,718,'polished_diorite_slab')
        b.set(x,69,717,'polished_andesite')
        b.set(x,71,718,'smooth_stone')
    b.fill(4806,73,716,4824,75,716,S)
    b.fill(4806,76,716,4824,76,716,Q)
    b.fill(4806,77,716,4824,77,716,CAP)
    # 南脸从石根起收。两道短横线只定收口，不作闸楼、横栅、启闭机或第二处水口。
    for x in range(4807,4824):
        i=abs(x-4815)
        y=(71,71,71,71,70,70,69,68,67)[i]
        for z in (715,716,717,718):
            face=z==718
            h=72 if face or z==715 else 73
            b.fill(x,y,z,x,h,z,'polished_andesite' if not face else G)
            if face:
                b.set(x,y,z,Q if i==0 else 'smooth_stone' if i%2 else G)
                if i>2:b.set(x,y+1,z,'smooth_stone' if i%2 else 'andesite')
                if i in (3,5,6,7,8):
                    b.set(x,y-1,z,'smooth_quartz_stairs[half=top,facing='+('west' if x<4815 else 'east')+']')
            if z==715:
                b.fill(x,69,715,x,71,715,G if i in (1,6) else S)
                b.set(x,72,z,'smooth_stone')
    for x in range(4806,4825):
        b.set(x,73,717,'smooth_stone_slab')
        b.set(x,73,715,'smooth_stone_slab')
    # 北唇与岸路在窄段近墙处跨水。不往敞口池内另出桥头，低边沿方便看口。
    for k in PAIR:
        x=4805 if k<0 else 4825
        b.fill(x+k,62,712,x,68,714,G)
        b.fill(x+2*k,68,712,x+5*k,68,714,K)
        b.fill(x+2*k,68,713,x+5*k,68,713,'polished_andesite')
        b.fill(x+k,69,712,x+k,69,714,'polished_diorite_stairs[facing='+('east' if k<0 else 'west')+']')
        b.fill(x,69,712,x,69,714,Q)
        b.set(x,70,712,G)
        b.fill(x,70,715,x,75,715,J)
        b.set(x,75,715,C)
    for z in range(712,715):
        b.fill(4806,69,z,4824,69,z,K if z==714 else 'smooth_stone' if z==713 else G)
        if z==712:
            for x in range(4806,4825):
                b.set(x,70,z,'polished_diorite_slab' if x%4 else QT)
            for x in (4810,4822):
                b.fill(x,61,712,x,68,712,G)
                b.set(x,66,712,'polished_andesite')
                b.set(x,69,712,Q)
                b.set(x,70,712,G)
        for k in PAIR:
            a=4816+6*k if z==712 else 4806 if k<0 else 4823 if z==713 else 4824
            for n in (1,2):
                b.set(a-n*k,68,z,'smooth_quartz_stairs[half=top,facing='+('west' if k<0 else 'east')+']' if n==2 else Q)
    # 石口与长岸铺石相接，步道只收向原有岸路，逐段落地。
    for k in PAIR:
        a=4816+12*k
        for z in range(700,715):
            b.fill(a-1,68,z,a+1,68,z,K)
            if z%4==0:b.set(a,68,z,'smooth_stone')
    b.fill(4806,68,712,4810,68,712,G)
    b.fill(4822,68,712,4824,68,712,G)
    b.fill(4806,62,712,4809,67,712,'andesite')
    b.fill(4823,62,712,4824,67,712,'andesite')


def luosi_pools(t):
    # 以螺蛳牌楼为原点，图48、59及第十九幅。保留东门清单既有树石、池底灯及两池水线。
    # 图62见沟旁层叠扁石，近门低处只作浅滩，不另引水管。
    for k in PAIR:
        def water(x,v):
            return t.get(x,68,k*v)==W
        for x in range(-18,14):
            for v in range(29,41):
                if not water(x,v):
                    continue
                d=min((abs(i)+abs(j) for i in range(-2,3) for j in range(-2,3)
                       if abs(i)+abs(j)<=2 and not water(x+i,v+j)),default=3)
                if t.get(x,67,k*v)==H:
                    if d<3:
                        mat=('tuff','stone','andesite','clay')[(x//4+v//2+k)%4]
                    else:
                        # 图48中段向外鼓。水线不移，土色浅带随弯，不据此断定原底质。
                        bend=36-(x+2)**2//43
                        offset=v-bend
                        if -2<=offset<=0 or (offset==1 and -7<=x<2+k):
                            mat='clay'
                        else:
                            mat=('andesite','tuff','stone','tuff')[(x//5+offset//3+k)%4]
                    t.set(x,67,k*v,mat)
        for x in range(-17,13):
            v=next((j for j in range(28,38) if water(x,j)),None)
            if v is None:
                continue
            # 崖脚弧岸留一处可以直走到水边的低石面。
            z=k*(v-1)
            if t.get(x,68,z)!=G:
                continue
            stone=('andesite','stone','tuff','mossy_cobblestone')[(x//3+k)%4]
            t.set(x,68,z,'polished_andesite' if -1<=x<=1 else stone)
            t.set(x,67,z,'andesite')
            if -1<=x<=1:
                continue
            cap=t.get(x,69,z)
            if cap not in (None,A) and '_slab' not in cap:
                continue
            # 两端高，中部渐低。用受岸石承托的短挑石表现水线处的转折。
            ridge=((-16,-14),(-10,-7),(5,7),(10,11)) if k<0 else ((-15,-12),(-8,-6),(4,5),(9,11))
            high=any(a<=x<=b for a,b in ridge)
            slab='andesite_slab' if x%5 in (0,1,2) else 'stone_slab'
            if x in (-11,-5,3,8) and not high and cap in (None,A):
                continue
            t.set(x,69,z,stone if high else slab)
            if high:
                if t.get(x,69,z-k) in (None,A):
                    t.set(x,68,z-k,'tuff')
                    t.set(x,69,z-k,slab)
                if t.get(x,69,z+k) in (None,A):
                    t.set(x,69,z+k,'mossy_cobblestone_slab' if x%4==0 else slab)
            # 近水短峰和错开的层石。避开清单原有的树干、片石及亭前正路。
            spine=(-15,-8,6) if k<0 else (-13,-7,5,10)
            if x in spine and high and t.get(x,70,z) in (None,A):
                t.set(x,70,z,'mossy_cobblestone_slab' if x<0 else slab)
            if x in (-15,-9,6,10) and high and t.get(x,69,z-2*k) in (None,A):
                t.set(x,68,z-2*k,'andesite')
                t.set(x,69,z-2*k,'stone_slab')
        # 第十九幅。补外岸止于东弯前的石脚，顺水绕回两头，保留亭前低口及原灯。
        for x in range(-19,15):
            for v in range(28,42):
                if t.get(x,68,k*v)!=G or not any(water(x+i,v+j) for i,j in
                                                 ((1,0),(-1,0),(0,1),(0,-1))):
                    continue
                if t.get(x,67,k*v)==G:
                    t.set(x,67,k*v,'andesite')
                    t.set(x,68,k*v,('stone','andesite','tuff')[(x//3+v+k)%3])
        # 外沿叠石下层探出水面，北侧近水有凸石，南侧可见断阶。下列石数与挑度为推拟。
        lips=(-7,-6,-4,-3,5,6,8,9,10) if k<0 else (-8,-7,-5,-4,-3,-2,4,5,7,8,10,12)
        for x in lips:
            v=next((j for j in range(40,33,-1) if water(x,j)),None)
            if v is None or t.get(x,69,k*v) not in (None,A):
                continue
            foot=t.get(x,69,k*(v+1))
            if foot in ('andesite','stone','tuff','cobblestone','mossy_cobblestone'):
                stone='stone_slab' if foot in ('stone','tuff') else 'andesite_slab'
                if k<0 and x==-4:
                    stone='mossy_cobblestone'
                elif x in ((-7,6,9) if k<0 else (-8,-4,4,8)):
                    stone='andesite_stairs[facing='+('north' if k<0 else 'south')+']'
                t.set(x,69,k*v,stone)
        # 扁石沿亭前向岸口收束，仍保留两边行路。位置、石缝和铺法为推拟。
        for v,lo,hi in ((26,-2,1),(27,-1,2),(28,-1,1)):
            for x in range(lo,hi+1):
                z=k*v
                if t.get(x,68,z) is None and t.get(x,69,z) in (None,A):
                    t.set(x,68,z,G if (x+v)%3 else 'andesite')


def scene_panel(s,width,height,k,stage,thickness):
    """图59二至六号墙。局部原点为靠街一端的西面，窗套和檐口含在题注厚度内。"""
    # 第二十图北列有街门、山墙和短屋檐，南列有长窗、双层楼及连续券洞。
    split=width//2 if stage in (1,2) else width
    n=0
    while n<width:
        w=split if n==0 else width-n
        hue=(K,S,PINK,Y,'terracotta')[(stage+n+(k>0))%5]
        upper=height>=9
        eave=68+height-(2 if n else 0)
        gable=(stage+(k>0)+(n!=0))%2==0
        trim=G if k>0 else K
        for dx in range(w):
            x=k*(n+dx)
            # 屋脊、老虎窗及少数烟囱均为画面上的轮廓，不在墙后另建实屋。
            d=min(dx,w-1-dx)
            h=eave+1+(min(d,4) if gable else min((d+1)//2,2))
            roofmat=M if k>0 else 'deepslate_bricks'
            s.col(x,68,0,eave-1,hue)
            s.box(x,68,1-thickness,x,eave-1,-1,hue)
            s.box(x,eave,1-thickness,x,h,0,roofmat)
            s.set(x,h+1,0,'brick_slab' if k>0 else 'deepslate_brick_slab')
            s.set(x,eave,0,D)
            if not d:
                s.col(x,69,0,eave-1,trim)
                continue
            if upper:
                split_y=69+(eave-69)//2
                s.set(x,split_y,0,trim)
            else:
                split_y=eave
            if dx%3==1 or (stage==0 and dx%3==2):
                for low,high in ((70,split_y-2),(split_y+1,eave-2)):
                    if high<low: continue
                    for y in range(low,high+1):
                        s.set(x,y,0,A)
                        s.set(x,y,-1,B if y%3==0 else D)
                    s.set(x,low-1,0,Q)
                    s.set(x,high+1,0,K if stage!=4 else C)
            if not gable and stage<=2 and d==2:
                s.set(x,h,0,K)
                s.set(x,h+1,0,Q)
                s.set(x,h+2,0,M)
        # 严格留在画墙投影内，暗门只取画意。
        center=n+w//2
        high=min(eave-2,73+int(stage<2))
        for i in (-1,0,1):
            x=k*(center+i)
            y=high-int(i!=0)
            s.col(x,69,0,y,D if i==0 else B)
            s.set(x,y+1,0,C if i==0 else S)
        s.set(k*center,71,0,BR)
        n+=w


def distant_hills(s):
    # 表六题“长八丈、高三尺五寸”。矮墙上方山树以起伏的浅浮雕轮廓表现。
    s.box(-25,69,-2,25,70,0,K)
    for x in range(-25,26):
        h=round(5+1.9*sin(.6*x)+1.5*cos(x*.86)+abs(x)*.12)
        s.box(x,71,-2,x,70+h,-1,'cyan_terracotta')
        s.set(x,70+h,-1,'light_gray_terracotta')
        s.col(x,71,0,70+max(1,h-3),'gray_terracotta')
        if abs(x)<=4:
            s.col(x,69,0,70+(4-abs(x))//2,S)
        elif abs(x)<18 and x%4:
            s.set(x,71,0,'moss_block')
            if x%4==2: s.set(x,72,0,'moss_block')
        elif abs(x)>=18:
            s.col(x,69,0,72,S)
            s.set(x,73,0,M)
            if x%2: s.set(x,71,0,D)
    for k in PAIR:
        for x in (9,15,23):
            s.col(k*x,72,0,74,D)
            s.box(k*x-1,75,0,k*x+1,75,0,'moss_block')
            s.set(k*x,76,0,'moss_block')


def fanghe_edges(b):
    """第二十幅，曲肩外露土植树，背水一侧有一道低石沿。只接两转角附近。"""
    # 图47，两岸各一行。第二十幅近树脚直接落在斜石顶的草地上，
    # 中间隔着低石线才是高路。将原东端末三株移到水侧，斜脚和阶口照旧。
    # 北岸、南岸各留原有一格通路。端头折回留同高过路石，不占窄沟。
    # 北侧旧树脚露出后，接回北沟南唇的三块平石。与沟边交错的石色和高度相同。
    for x,stone in ((4931,'stone'),(4943,'stone'),(4955,'andesite')):
        if b.get(x,68,593) is None:b.set(x,68,593,stone)
    for side,bank,edge in ((-1,597,596),(1,698,699)):
        for x in range(4919,4954):
            if x<4952 and b.get(x,68,bank)==K:
                b.set(x,68,bank,'grass_block' if x%11 not in (1,6) else 'moss_block')
            # 端面一层顺砌，压顶退半级，转弯时石条交错。
            if b.get(x,68,edge) in (K,None):
                b.set(x,68,edge,G if (x+side)%5 else 'smooth_stone')
                # 最西四块在旧树低枝侧，压顶落平作过步石。
                if x>=4923:b.set(x,69,edge,QT if x not in (4923,4953) else 'smooth_sandstone_slab')
        for x,d in ((4952,0),(4953,0),(4955,0),(4956,0),(4956,1),(4957,1),(4957,2),
                    (4958,2),(4958,3),(4959,3),(4959,4),(4960,4)):
            z=bank-side*d
            if z==599:continue
            if b.get(x,68,z)==K and b.get(x,69,z) in (None,A):
                b.set(x,68,z,G if (x+d)%3 else 'smooth_stone')
        # 每侧取三株，冠形和间距取意。树脚不外探至驳岸，低枝下留出肩路净空。
        for n,x in enumerate((4930,4940,4950)):
            h=12+(n+side)%3
            for i in range(h):
                r=(0,0,0,1,2,2,3,2,2,2,1,1,1,0)[i] if i<h-1 else 0
                for u in range(-r,r+1):
                    for v in range(-r,r+1):
                        if u*u+v*v>r*r+1 or v*side>2:continue
                        m='spruce_log' if not (u or v) and i<h-3 else L
                        if b.get(x+u,69+i,bank+v) in (None,A):
                            b.set(x+u,69+i,bank+v,m)


def painted_store(t,k):
    """图59两排五间，局部正面朝画街。第570卷160页称收放替换画幅。"""
    # 不沿用画面街屋的假门券。明间净开五格，柱列内外平齐，纵向留搬运通道。
    # 图59以西山外皮为零。两排的第三、四道间缝都偏西，局部坐标以 k 镜转。
    # 柱间从西到东依次为 7、6、7、6、8 格。中门仍留原五格搬运通路。
    posts=tuple(sorted(-k*x for x in (-17,-10,-4,3,9,17)))
    brick='stone_bricks'
    wood='stripped_spruce_log'
    beam='stripped_dark_oak_log[axis=x]'
    cross='stripped_spruce_log[axis=z]'
    plaster='white_terracotta'
    t.box(-17,68,-4,17,68,4,'polished_andesite')
    for j in PAIR:
        t.box(-17,68,5*j,17,68,5*j,G)
        t.box(-17,69,4*j,17,74,4*j,plaster)
        t.box(-17,69,4*j,17,69,4*j,brick)
        t.box(-17,75,4*j,17,75,4*j,beam)
        t.box(17*j,69,-4,17*j,75,4,brick)
        t.box(17*j,71,-3,17*j,74,3,K)
        t.box(17*j,74,-1,17*j,74,1,'dark_oak_fence')
    for i in posts:
        for j in PAIR:
            t.set(i,69,j*4,G)
            t.col(i,70,j*4,75,wood)
            t.set(i,75,5*j,D)
        t.box(i,75,-4,i,75,4,cross)
        t.box(i,76,-2,i,76,2,cross)
        t.col(i,77,0,78,wood)
        # 柱缝用轻隔扇，中央三格通向梢间。
        if abs(i)<17:
            for j in PAIR:
                t.box(i,69,2*j,i,71,3*j,'spruce_planks')
                t.box(i,72,2*j,i,73,3*j,'dark_oak_fence')
                t.box(i,74,2*j,i,74,3*j,D)
            t.box(i,74,-1,i,74,1,cross)

    # 前檐支窗与合扇，后壁留高窗。透光处用浅色窗心，暗棂与明扇分层。
    for left,right in zip(posts,posts[1:]):
        if left<0<right:continue
        a,b=left+1,right-1
        t.box(a,70,4,b,70,4,K)
        t.box(a,71,4,b,73,4,'light_gray_stained_glass')
        t.box(a,74,4,b,74,4,beam)
        t.box(a,70,5,b,70,5,'polished_andesite_slab[type=top]')
        # 梢间多出的一格随山面收口，柱外不再留出旧轴线的白缝。
        mid=(a+b)//2 if k<0 else (a+b+1)//2
        t.box(mid-1,73,-4,mid+1,73,-4,'light_gray_stained_glass')
        t.box(a,74,-4,b,74,-4,beam)
        for i in (a,mid,b):
            t.col(i,71,4,73,wood)
            t.col(i,71,5,72,'dark_oak_fence')
        for i in range(a,b+1):
            t.set(i,73,5,'spruce_stairs[facing='+('north' if k==-1 else 'south')+',half=top]')
        t.set(mid,74,3,O)
        t.set(mid,73,3,'dark_oak_slab[type=top]')
    for j in PAIR:
        t.col(3*j,69,4,74,D)
        t.box(3*j,69,2,3*j,73,3,'spruce_planks')
        t.box(3*j,71,2,3*j,72,3,'dark_oak_fence')
        t.set(j*3,69,5,G)
        t.col(j*3,70,5,73,'dark_oak_fence')
        t.set(j*3,74,5,D)
    t.box(-2,69,4,2,73,4,A)
    t.box(-3,74,4,3,74,4,beam)
    t.box(-2,74,5,2,74,5,'dark_oak_slab[type=top]')
    t.box(-2,68,4,2,68,7,K)

    # 有山墙的低屋面，顶脊不伸入画街的远山轮廓。
    for z in range(-6,7):
        y=(79,78,78,77,77,76,76)[abs(z)]
        if abs(z)<5:
            for u in PAIR:
                t.col(u*17,76,z,y-1,brick)
        if z%2:
            t.box(-17,y-1,z,17,y-1,z,beam)
        t.box(-18,y,z,18,y,z,'deepslate_tiles')
        if abs(z)<6 and z%2:
            t.box(-18,y+1,z,18,y+1,z,'deepslate_tile_slab')
        if z==0:
            t.box(-18,80,0,18,80,0,'polished_blackstone_slab')
        for u in PAIR:
            t.set(18*u,y,z,'polished_deepslate')
    for j in PAIR:
        # 檐下长枋搭在六道柱线上，挑出椽端与压边。坡面与色调从简，不借画里的街屋作房样。
        t.box(-16,75,5*j,16,75,5*j,beam)
        for x in range(-16,17,2):
            t.set(x,75,5*j,cross)
            t.set(x,75,6*j,'spruce_slab[type=top]')
        for x in posts[1:-1]:
            t.set(x,75,5*j,cross)
            t.set(x,75,6*j,'spruce_stairs[half=top,facing='+('north' if j*k<0 else 'south')+']')
        t.set(j*18,80,0,'polished_blackstone')

    # 明间背板在东缝处借柱收边，西端独立设梃，不再压住东缝隔扇。
    t.box(-2,69,-3,2,74,-3,beam)
    t.col(k*3,69,-3,74,wood)
    t.set(k*3,69,-2,D)
    for j in PAIR:
        for x in (12,15):
            t.set(x*j,69,2,'dark_oak_fence')
        t.box(12*j,70,2,15*j,70,2,'spruce_slab')
    # 两排收存替换画的说法见资料570页160，装具及两件体量示意均未见实录。
    # 把背板收进房内，使后檐墙面连续。用两层表示地样的错排，留三格横道。
    t.box(-2,70,-3,2,73,-3,'light_blue_terracotta' if k<0 else 'white_terracotta')
    t.box(-2,69,-2,2,69,-2,'spruce_slab[type=top]')
    t.box(-2,74,-2,2,74,-2,'dark_oak_slab')
    if k<0:
        # 第二十幅中央高峰与左右两道低峰。前层岩岸压住远峰下部。
        for x,h in enumerate((3,2,4,2,3),-2):
            t.col(x,70,-3,69+h,'light_gray_terracotta')
            t.set(x,70,-2,'dark_prismarine')
        t.set(-2,71,-2,'prismarine_brick_stairs[facing=west]')
        t.set(-1,71,-2,'prismarine_brick_slab')
        t.set(0,71,-2,'cyan_terracotta')
        t.set(0,72,-2,'prismarine_brick_stairs[facing=east]')
        t.set(2,71,-2,'prismarine_brick_stairs[facing=east]')
    else:
        # 图59长墙一端有连排的矮屋。门止于板面，不向墙后开洞。
        t.box(-2,70,-2,2,71,-2,S)
        t.box(-2,72,-2,0,72,-2,'brick_slab')
        t.set(1,72,-2,'brick_stairs[facing=west]')
        t.set(2,72,-2,'brick_stairs[facing=east]')
        t.set(-1,72,-2,'brick_stairs[facing=east]')
        t.set(0,70,-2,D)
        for x in (-2,1):
            t.set(x,71,-2,'gray_terracotta')
    picture_frames(t,k,posts)


def picture_frames(t,k,posts):
    """五间房内的换画示意。高窗下留待装的绷框，内檐收边不压柱缝。"""
    beam='stripped_spruce_log[axis=x]'
    end='stripped_dark_oak_log[axis=z]'
    pale='stripped_birch_log[axis=z]'
    # 脊下设纵向木料。简化的梁托仅在原柱、原枋相交处出挑。
    t.box(-16,78,0,16,78,0,beam)
    for x in posts[1:-1]:
        for j in PAIR:
            t.set(x,73,j,'spruce_stairs[half=top,facing='+('south' if j*k<0 else 'north')+']')
            t.set(x,74,5*j,'dark_oak_stairs[half=top,facing='+('south' if j*k>0 else 'north')+']')
            t.set(x+j,74,4,beam)
            t.set(x+j,74,5,'spruce_slab[type=top]')
    # 明间两扇靠向左右，门上透棂，门口保留净五格宽、四格高。
    t.box(-2,73,4,2,73,4,'dark_oak_fence')
    t.box(-2,73,5,2,73,5,'spruce_slab[type=top]')
    for j in PAIR:
        t.set(3*j,70,2,'stripped_dark_oak_log')
        t.set(3*j,73,2,'stripped_dark_oak_log')
        t.set(3*j,74,3,'spruce_slab[type=top]')
        t.set(3*j,74,5,beam)
        t.set(3*j,75,5,end)
        # 图59两缝并不以明间门心互为镜像。按本侧三道柱线逐间收架，
        # 窗心下只做低排。换画有记述，卷具的摆法、高窗和绷框均系推拟。
        ribs=sorted(x*j for x in posts if x*j>0)
        for n,(p,q) in enumerate(zip(ribs,ribs[1:])):
            left,right=p+1,q-1
            middle=(left+right)//2
            for x in (left,right):
                t.col(x*j,69,-3,72,'stripped_spruce_log')
                t.set(x*j,69,-2,D)
                t.set(x*j,72,-2,'spruce_slab')
            t.box((left+1)*j,69,-3,(right-1)*j,69,-3,beam)
            t.box((left+1)*j,70,-3,(right-1)*j,70,-3,'spruce_planks')
            t.box(left*j,69,-2,right*j,69,-2,'spruce_slab[type=top]')
            # 原来并排两层中的上卷退到第二排，另一间留空档。梢间卷端不穿山面立框。
            for v,h in ((-2,70),(-3,71)):
                if v==-3 and (j==k)==(n==0):
                    t.box((left+1)*j,h,v,(right-1)*j,h,v,beam)
                    continue
                t.box(left*j,h,v,right*j,h,v,'stripped_birch_log[axis=x]')
                t.box((left+1)*j,h,v,(right-1)*j,h,v,'white_wool' if v==-2 else 'light_gray_wool')
                t.set(middle*j,h,v,'brown_wool')
            for x in (left,right):
                t.set(x*j,71,-2,'stripped_spruce_log')

        # 南北两屋的西梢间看绷框背面，东梢间看收起一半的画幅。
        x=j*16
        for z in (-2,3):
            t.col(x,69,z,73,'stripped_spruce_log')
            t.set(x,74,z,'dark_oak_fence')
        t.box(x,69,-1,x,69,2,end)
        t.box(x,73,-1,x,73,2,end)
        if j==k:
            t.box(x,70,-1,x,72,2,A)
            t.box(x,70,-1,x,70,2,pale)
            t.box(x,71,0,x,72,0,'dark_oak_fence')
            t.box(x,71,-1,x,71,2,'dark_oak_fence')
            t.box(x,72,1,x,72,2,'birch_slab[type=top]')
            # 靠窗案上留一轴与一幅素面。
            t.box(12*j,70,2,15*j,70,2,'spruce_planks')
            t.box(12*j,71,2,15*j,71,2,'white_carpet')
            t.set(15*j,71,2,'birch_slab')
        else:
            # 同一画街题材，只借色块表达半卷状态。梢间尺寸、装具均非确证。
            t.box(x,70,-1,x,70,2,pale)
            t.box(x,71,-1,x,72,2,'clay')
            if k<0:
                for z in (-1,0,1,2):
                    t.set(x,71,z,'cyan_terracotta' if z!=1 else 'moss_block')
                t.set(x,72,0,G)
                t.set(x,72,2,T)
            else:
                t.box(x,71,-1,x,71,2,S)
                t.set(x,71,1,'gray_terracotta')
                t.box(x,72,-1,x,72,1,'terracotta')
                t.set(x,72,2,'brick_slab')
            t.box(13*j,70,2,14*j,70,2,'spruce_planks')
            t.box(13*j,71,2,14*j,71,2,'birch_slab')


def screen_detail182(t):
    # 第二十幅，四窗一门之北。矮墙上有压边，几道浅斜笔向右散开。
    # 只在北三画面首皮内分明暗，保留背色，不向前地伸出独立实墙。
    for n in range(5):
        i=n-15
        for j in range(3):
            t.set(i,69+j,0,('polished_diorite','andesite','polished_andesite')[(n+j+(j==1)*(n%2))%3])
        t.set(i,74,0,K)
        t.set(i,75,0,'smooth_sandstone_stairs[facing=east]')
        t.col(i,76,0,78,'gray_terracotta')
    # 斜线的起笔在左下。下层四窗与圆窗、屋脊分别保留在原位。
    for i,h,d in ((-14,76,'south'),(-13,76,'south'),(-12,76,'north'),
                  (-14,77,'south'),(-12,77,'south'),(-11,77,'south'),(-12,78,'north')):
        t.set(i,h,0,'birch_stairs[facing='+d+(',half=top]' if h==76 else ']'))
    # 窗顶一道浅色檐唇，暗线在下。木纹只作画上的短笔。
    for i in range(-10,1):
        t.set(i,78,0,'stripped_oak_log[axis=z]')


def street_fronts(b):
    """照第二十幅辨出各段特征。门窗为画面凹口，层间没有楼板。"""
    dark='gray_terracotta'
    putty='white_terracotta'
    tile='deepslate_tiles'
    cap='deepslate_tile_slab'
    def slit(t,i,y,h,shadow=dark):
        t.col(i,y,0,h,A)
        t.col(i,y,-1,h,shadow)
        if h-y>=2:
            t.set(i,h,-1,'cyan_terracotta')
            t.set(i,y,0,'smooth_sandstone_slab')
    def dormer(t,i,y,w):
        t.box(i-1,y,0,i+1,y+1,0,w)
        t.col(i,y,0,y+1,dark)
        t.set(i,y+2,0,'polished_andesite')
        for j in PAIR:
            t.set(i+j,y+2,0,'andesite_slab')

    # 向东望时左手的短屋面、格眼圆窗。铜版为四窗夹一门，门不到屋檐。
    t=Site(b,4998,624,1)
    for i in range(16):
        n=-i
        if i<11:
            t.box(n,69,-3,n,77,0,S)
            t.set(n,69,0,G)
            t.set(n,78,0,'stripped_spruce_log[axis=z]')
            top=80+min(2,(min(i,10-i)+1)//2)
            t.box(n,78,-3,n,top,-1,tile)
            t.col(n,79,0,top,tile)
            t.box(n,top+1,-3,n,top+1,0,cap)
        else:
            t.col(n,69,0,78,putty)
    screen_detail182(t)
    for i in (-9,-7,-3,-1):
        slit(t,i,73,76)
    t.col(-5,69,0,76,D)
    t.set(-5,76,0,dark)
    dormer(t,-4,80,K)
    t.box(-15,80,0,-11,82,0,K)
    t.box(-14,80,0,-12,82,0,dark)
    t.col(-13,80,0,82,'dark_oak_fence')
    t.box(-14,81,0,-12,81,0,'dark_oak_fence')
    for i in range(-15,-10):
        h=84-abs(i+13)
        t.set(i,h,0,tile)
        t.set(i,h+1,0,cap)

    # 北四双折山墙和门外折阶。用台缘、深线与斜压顶画出栏板。
    t=Site(b,5012,633,1)
    for i in range(11):
        n=-i
        top=84-min(abs(i-4),abs(i-6))
        t.box(n,80,-3,n,top,0,K)
        t.box(n,top,-3,n,top,0,'polished_andesite')
        t.box(n,top+1,-3,n,top+1,0,'andesite_slab')
        if i%2:
            slit(t,n,76,78)
            if i!=5:
                slit(t,n,72,74)
        # 门扇抬到阶顶。面层下两格画阴缝，扶手向左右斜落。
        h=69+min(2,i,10-i)
        t.set(n,69,0,G)
        if h>69:
            t.set(n,70,0,'andesite')
            t.set(n,h,0,C if i in (2,8) else K)
        if i in (0,1,9,10):
            face='north' if i<5 else 'south'
            t.set(n,h+1,0,'quartz_stairs[facing='+face+']')
        else:
            t.set(n,h+1,0,QT)
    t.col(-5,72,-1,74,D)
    t.col(-5,73,0,74,'stripped_dark_oak_log')
    dormer(t,-14,80,S)
    for i in (-18,-15,-12):
        t.box(i,82,-2,i,84,-1,putty)
        t.set(i,83,-1,dark)
        t.set(i,85,-1,cap)

    # 南三取三窗楼和旁门，南四取七窗长楼。均按第二十幅望东时的先后。
    t=Site(b,4998,672,1)
    t.box(0,69,-3,8,80,0,K)
    t.box(0,81,-3,8,87,0,A)
    for i in range(9):
        h=81+min(i,8-i)//2
        t.box(i,81,-3,i,h,0,'terracotta')
        t.box(i,h+1,-3,i,h+1,0,'brick_slab')
    for i in (1,4,7):
        slit(t,i,76,79)
        if i==4:
            t.col(i,69,0,73,D)
        else:
            slit(t,i,71,73)
    t.box(10,69,-1,14,72,0,'andesite')
    t.box(10,69,0,14,72,0,'iron_bars')
    t.box(10,73,0,14,75,0,'white_terracotta')
    t.box(10,76,0,14,76,0,Q)

    t=Site(b,5012,663,1)
    t.box(0,69,-3,16,79,0,M)
    t.box(0,69,0,16,69,0,G)
    t.box(0,80,-3,16,80,0,K)
    t.box(0,81,-3,16,83,0,tile)
    t.box(0,84,-3,16,86,0,A)
    for i in range(2,16,2):
        slit(t,i,75,78,'light_gray_terracotta')
        if i==8:
            t.col(i,70,0,73,'stripped_dark_oak_log')
            t.set(i,69,0,'polished_andesite_slab')
        else:
            slit(t,i,71,73,'light_gray_terracotta')
    for i in (4,8,12):
        dormer(t,i,82,K)
    for i in (0,16):
        t.set(i,81,0,C)
        t.set(i,82,0,'sandstone_wall')
        t.set(i,83,0,C)
        t.set(i,84,0,CAP)

    # 南五临街栏栅与楼。栏在下层窗前，顶上仅取一列三个小窗。
    t=Site(b,5025,659,1)
    t.box(0,69,-3,6,79,0,'light_gray_terracotta')
    for i in range(7):
        h=82-abs(i-3)
        t.box(i,79,-3,i,h,0,putty)
        t.box(i,h+1,-3,i,h+1,0,cap)
    for i in (1,3,5):
        for h in (71,74,77):
            slit(t,i,h-1,h,putty)
    t.box(0,69,0,6,69,0,G)
    t.box(0,70,0,6,71,0,'iron_bars')
    t.box(0,72,0,6,72,0,'polished_andesite_slab')
    for i in (0,6):
        t.col(i,70,0,71,G)
    for i in (7,9,11):
        t.set(i,81,0,K)
        t.set(i,82,0,dark)
        t.set(i,83,0,cap)

    # 北五的拱心与券侧两扇窄门。最远一排保留原来的小屋和斜墙。
    t=Site(b,5025,637,1)
    t.box(-6,69,-1,0,75,0,S)
    for i in (-6,-4,0):
        t.col(i,69,0,74,J)
        t.set(i,75,0,C)
    t.box(-3,69,0,-1,73,0,'light_gray_terracotta')
    t.set(-2,74,0,'light_gray_terracotta')
    t.set(-2,75,0,C)
    for i in (-3,-1):
        t.set(i,73,0,'smooth_sandstone_stairs[facing='+('north' if i < -2 else 'south')+',half=top]')
    slit(t,-5,70,74)
    slit(t,-8,70,73)
    for i in (-6,-4,0):
        t.set(i,76,0,K)
        t.set(i,77,0,'sandstone_wall')
        t.set(i,78,0,CAP)


def end_valley(s):
    """第二十幅尽端。三层画意均纳入原长墙厚度，正数朝南。"""
    # 图59表六的长墙只有三尺五寸高。其上山城是画中比例。
    def profile(knots, x):
        for (a,h),(c,j) in zip(knots,knots[1:]):
            if a<=x<=c:
                return round(h+(j-h)*(x-a)/(c-a))

    # 对读第174卷中缝两侧，最远三峰、近冈、两边往谷内收的土坡分别描线。
    far=((-25,82),(-21,83),(-17,85),(-15,85),(-11,83),(-7,84),
         (-2,86),(3,83),(7,82),(12,85),(14,85),(20,82),(25,80))
    ridge=((-25,78),(-21,81),(-14,80),(-9,78),(-6,79),(-1,80),
           (4,77),(9,78),(14,77),(18,79),(22,77),(25,78))
    bank=((-25,77),(-21,77),(-17,75),(-14,76),(-10,74),(-6,73),
          (-3,71),(0,70),(3,72),(6,73),(10,76),(14,72),(19,74),(25,73))
    for x in range(-25,26):
        top=profile(far,x)
        near=profile(ridge,x)
        foot=profile(bank,x)
        # 街面向上逐步收为一线。底层仍保留全宽墙脚。
        for z,h in ((-2,top),(-1,near),(0,foot)):
            for y in range(h+1,94):
                if s.get(x,y,z) not in (None,A):
                    s.set(x,y,z,A)
        s.col(x,71,-2,top,'clay')
        if x not in (-25,25) and top<max(profile(far,x+j) for j in PAIR):
            s.set(x,top+1,-2,'diorite_slab')
        s.col(x,71,-1,near,'cyan_terracotta')
        s.col(x,69,0,foot,'tuff')
        d=x-(-16 if x<-9 else -2 if x<7 else 13)
        for y in range(near+1,top+1):
            r=top-y
            if r==0:
                m=T if d>=0 else G
            elif r==1+(d+2)//5 or (r>=4 and (r+d//3)%4==0):
                m='andesite' if d<0 else 'light_gray_concrete'
            elif d<0 and r<3:
                m='light_gray_concrete'
            else:
                m='clay'
            s.set(x,y,-2,m)
        for y in range(max(foot+1,71),near+1):
            r=near-y
            if r==0 or (x>=0 and r%3==1):
                s.set(x,y,-1,'andesite' if x<0 else 'light_gray_concrete')
        for y in range(69,foot+1):
            if abs(x)<=72-y:
                s.set(x,y,0,S)
            elif y==foot or x<0 and y==foot-2:
                s.set(x,y,0,'moss_block')
            elif abs(x)<9:
                s.set(x,y,0,'mossy_cobblestone' if y==foot-1 else 'andesite')

    # 北侧高楼五窗三层和尖顶，右邻小楼。南坡的低屋与斜墙不另立院落。
    for left,w,y,n,wall in ((-25,11,76,3,K),(-14,4,75,2,S),
                            (-10,7,73,2,'white_terracotta'),(4,3,73,1,K),
                            (7,5,74,1,'white_terracotta')):
        for i in range(w):
            x=left+i
            for a in range(69,y):
                d=y-a+(x//3)%3
                shade=('moss_block','mossy_cobblestone','tuff','andesite','tuff','cyan_terracotta')
                s.set(x,a,0,shade[(d-1)%6])
            s.col(x,y,0,y+2*n-1,wall)
            if i%2:
                for j in range(n):
                    s.set(x,y+2*j+1,0,'gray_terracotta')
            s.set(x,y+2*n,0,'andesite_slab' if i in (0,w-1) else 'polished_andesite')
            if i in (1,w-2):
                s.set(x,y-1,0,'moss_block')
    s.set(-20,76,0,D)
    s.set(-20,83,0,K)
    s.set(-20,84,0,'deepslate_tile_wall')
    for i in range(5):
        x=10+3*i
        h=72+i//2
        for y in range(69,h+1):
            # 从左下向右上错缝，压出一列斜收的墙垛。
            a=x+(y-69)//3
            for j,m in enumerate(('andesite',G,'light_gray_concrete')):
                s.set(a+j,y,0,m)
        s.box(x+1,h+1,0,x+3,h+1,0,K)
        s.set(x+2,h+1,0,'gray_terracotta')
        s.set(x+2,h+2,0,'deepslate_tile_slab')
    for x in (-23,-18,-12,-6,8):
        y=71+(abs(x)%2)
        s.set(x,y,0,'moss_block')
        s.box(x-1,y-1,0,x+1,y-1,0,'moss_block')
        s.set(x,y-2,0,'gray_terracotta')
    s.set(1,71,0,S)


def picture_gate(t):
    """湖东第二十幅、图59旁绘。向西一券，两墩各有三列石垛，外肩蹲兽按珠。"""
    # 局部 x 朝南，正面 z 朝西。沿用前稿的一丈余墩宽和五格通道。
    # 旧背面重出一列整柱，撤下一格深凸料。保留四格厚核，背面止于一道浅线脚。
    # 只清原门身，不向画墙或水面延伸。门下五格，拱顶距地十五格。
    for u in range(-9,10):
        for v in range(-5,6):
            for y in range(69,96):
                if t.get(u,y,v) not in (None,A):
                    t.set(u,y,v,A)
    # 故宫第二十幅。西面铺地连至坊座，券下不设高槛。
    t.box(-9,68,4,9,68,4,S)
    # 每墩三列共用一条平直座沿，向前错出仅自第二层柱脚起。
    for j in PAIR:
        t.box(3*j,69,-3,8*j,79,0,K)
        t.box(3*j,69,-4,8*j,69,3,G)
        t.box(3*j,70,-4,8*j,70,1,S)
        t.box(3*j,71,-3,3*j,79,0,J)
        t.box(3*j,79,-4,8*j,79,-4,Q)
        for i in (3,5,7):
            middle=i==5
            face=3 if middle else 2
            stone=S if middle else Q
            edge='smooth_sandstone' if middle else 'smooth_quartz'
            for b in (i,i+1):
                u=b*j
                t.set(u,70,2,'smooth_quartz_stairs[facing=east]')
                if middle:
                    t.set(u,70,2,Q)
                    t.set(u,70,3,'smooth_quartz_stairs[facing=east]')
                t.col(u,71,1,79,K)
                if middle:t.col(u,71,2,79,K)
                for y in (71,74,77):
                    t.set(u,y,face,stone)
                    t.set(u,y+1,face,edge+'_stairs[facing=east,half=top]')
                    t.set(u,y+2,face,edge+'_stairs[facing=east]')
                    # 背面是一层较浅的砌缝，无照可定其雕式。
                    t.set(u,y,-4,K)
                    t.set(u,y+1,-4,'smooth_sandstone_stairs[facing=west,half=top]')
                    t.set(u,y+2,-4,'smooth_sandstone_stairs[facing=west]')
        # 平出兽座与券脚在同一层，中垛从此另升三皮，上端为向街面翻卷的柱头。
        for i in (3,4):
            t.set(i*j,80,1,G)
            t.set(i*j,80,2,'smooth_quartz_stairs[half=top,facing=east]')
        t.box(j*5,80,-4,j*6,85,1,S)
        for i in (5,6):
            u=j*i
            for y in (80,81,82):
                t.set(u,y,2,S)
                t.set(u,y,3,'smooth_sandstone_stairs[facing=east,half=top]')
            t.set(u,83,2,Q)
            t.set(u,83,3,'quartz_slab')
            t.set(u,84,2,K)
            t.set(u,85,2,K)
            t.set(u,84,3,'sandstone_stairs[facing=east]' if i==5 else 'sandstone_wall')
            t.set(u,85,3,C if i==5 else 'smooth_quartz_stairs[half=top,facing=east]')
            t.set(u,86,3,'smooth_sandstone_stairs[half=top,facing=east]')
        t.set(5*j,85,4,'quartz_stairs[facing=east,half=top]')
        t.set(5*j,84,4,'smooth_quartz_slab[type=top]')
        t.set(6*j,84,2,C)
        for v in (1,2):
            t.set(7*j,85,v,'quartz_stairs[facing='+('north' if j>0 else 'south')+',half=top]')
        t.set(7*j,84,1,'sandstone_wall')
        # 兽座与柱顶分开。前足压球，尾在外侧，首向券口偏转。
        t.box(7*j,80,-2,9*j,80,3,Q)
        t.box(7*j,80,4,9*j,80,4,'smooth_quartz_slab[type=top]')
        t.box(7*j,79,0,8*j,79,2,S)
        t.set(9*j,79,1,'quartz_stairs[half=top,facing='+('north' if j>0 else 'south')+']')
        t.box(7*j,81,0,8*j,82,2,'cut_sandstone')
        t.set(9*j,81,0,'sandstone_stairs[facing=west]')
        t.set(9*j,82,0,'sandstone_wall')
        t.set(9*j,81,1,K)
        t.set(9*j,82,1,'smooth_sandstone_stairs[facing='+('north' if j>0 else 'south')+']')
        t.set(8*j,81,3,'smooth_sandstone_stairs[facing=east]')
        t.set(7*j,81,3,S)
        t.set(7*j,81,4,'quartz_block')
        t.set(7*j,82,4,'sandstone_stairs[facing=east]')
        t.set(7*j,82,3,'cut_sandstone')
        t.set(8*j,82,3,'sandstone_stairs[half=top,facing=east]')
        t.box(7*j,83,2,8*j,83,3,S)
        t.set(8*j,83,4,C)
        t.set(7*j,83,4,'smooth_sandstone_slab[type=top]')
        t.set(8*j,83,5,'sandstone_wall')
        t.set(7*j,83,5,'smooth_sandstone_slab[type=top]')
        t.set(8*j,84,5,'stone_button[face=wall,facing=west]')
        t.set(8*j,84,2,'sandstone_stairs[facing=west]')
        t.set(7*j,84,3,K)
        t.set(7*j,84,4,S)
        t.set(7*j,84,5,'stone_button[face=wall,facing=west]')
        t.set(8*j,84,3,K)
        t.set(8*j,84,4,S)
        t.set(7*j,85,3,'sandstone_stairs[facing=east]')
        t.set(8*j,85,3,'sandstone_stairs[facing=east]')
        t.set(8*j,85,4,'smooth_sandstone_slab')
        t.set(9*j,83,2,'sandstone_wall')
    # 双层券口。正面十一块放射券石，上口依次绕向中线，反面按背衬收口。
    # 上部截角板留素。五格宽、十五格中高均不改。
    t.box(-4,80,-3,4,85,0,'white_terracotta')
    t.box(-4,81,1,4,85,1,'light_gray_terracotta')
    for i in range(-2,3):
        a=abs(i)
        u='north' if i<0 else 'south'
        h=(84,83,82)[a]
        t.box(i,80,-4,i,h-1,2,A)
        t.box(i,h,-3,i,h,0,Q if not a else 'smooth_quartz_stairs[half=top,facing='+u+']')
        t.set(i,h,1,Q if not a else 'smooth_quartz_stairs[half=top,facing='+u+']')
        t.set(i,h,-4,S if not a else 'smooth_sandstone_stairs[half=top,facing='+u+']')
        t.set(i,h,2,QT+'[type=top]' if not a else 'quartz_stairs[facing='+u+',half=top]')
    for j in PAIR:
        out='south' if j>0 else 'north'
        inward='north' if j>0 else 'south'
        t.col(3*j,80,-4,82,S)
        t.set(4*j,80,-4,K)
        # 两端先横起，次两石转斜，最内两石向券心收窄，后退的石面留暗缝。
        for y in (81,82):
            t.set(3*j,y,1,Q)
        for n,points in enumerate((((4,81),(3,81)),((4,82),(3,82)),((4,83),(3,83),(4,84)),((3,84),(2,84),(3,85)),((2,85),(1,85),(1,84)))):
            for a,h in points:
                t.set(a*j,h,1,S if n%2 else Q)
                if n==0:m='smooth_quartz_stairs[facing=east]'
                elif n==1:m='smooth_sandstone_slab[type=top]'
                elif n==2:m='smooth_quartz_stairs[facing='+out+',half=top]' if a==3 else 'smooth_quartz'
                elif n==3:m='smooth_sandstone_stairs[facing='+out+']' if h==85 else 'smooth_sandstone_stairs[facing='+out+',half=top]'
                else:m='quartz_stairs[facing='+inward+']' if a==2 else Q
                t.set(a*j,h,2,m)
        t.set(3*j,82,3,'smooth_quartz_stairs[facing='+out+',half=top]')
        t.set(2*j,83,2,'smooth_quartz_stairs[facing='+out+',half=top]')
        t.set(4*j,85,1,K)
        t.set(2*j,86,2,S)
        t.set(j,86,2,'smooth_quartz_stairs[facing='+inward+']')
        t.set(3*j,86,2,CAP+'[type=top]')
        t.set(4*j,86,2,K)
    t.set(0,85,1,Q)
    # 第二十幅门口起券石。小柱头和外侧承兽板之间隔着高出的中垛。
    # 只在迎水面抹出内侧承板，两条水平线脚向门内转角，原有五列净道不收窄。
    for j in PAIR:
        out='south' if j>0 else 'north'
        inward='north' if j>0 else 'south'
        for i in (3,4):
            u=i*j
            t.set(u,79,2,'smooth_sandstone_stairs[half=top,facing=east]')
            t.set(u,80,2,Q)
            t.set(u,80,3,'smooth_quartz_slab[type=top]')
            if i==4:t.set(u,81,3,'smooth_sandstone_slab')
            t.set(u,81,2,'smooth_quartz_stairs[facing=east]')
        # 弧形内沿从券脚起，套在放射石下。内弧略退，外弧半格挑头贯通。
        for d in (-2,-1,0):
            t.set(3*j,80,d,Q)
            t.set(3*j,81,d,K)
        t.set(3*j,81,3,'smooth_quartz_stairs[facing=east]')
        t.set(3*j,82,3,'smooth_quartz_stairs[half=top,facing='+inward+']')
        t.set(2*j,82,3,'smooth_quartz_stairs[half=top,facing='+out+']')
        t.set(2*j,83,3,'smooth_quartz_stairs[facing='+inward+']')
        t.set(j,83,3,'smooth_quartz_stairs[half=top,facing='+out+']')
        t.set(j,84,3,'smooth_quartz_stairs[facing='+inward+']')
        t.set(2*j,82,2,'smooth_sandstone_stairs[half=top,facing='+out+']')
        t.set(j,83,2,'smooth_sandstone_stairs[half=top,facing='+out+']')
    t.set(0,84,2,K)
    t.set(0,84,3,Q)
    t.set(0,85,2,S)
    # 檐线三重。正面以十七格为尺。板面只分两边三角与中间上阔下狭的截角板。
    t.box(-8,86,-4,8,88,1,S)
    t.box(-8,86,2,8,86,2,Q)
    t.box(-8,87,2,8,87,2,G)
    t.box(-8,87,3,8,87,3,'cut_sandstone_slab')
    t.box(-8,88,2,8,88,2,Q)
    t.box(-8,88,3,8,88,3,'smooth_quartz_stairs[half=top,facing=east]')
    t.box(-8,88,-5,8,88,-5,Q)
    t.box(-8,87,-5,8,87,-5,'smooth_sandstone_slab[type=top]')
    for j in PAIR:
        t.box(8*j,87,-4,8*j,88,1,G)
        t.box(8*j,88,-4,8*j,88,1,Q)
    for y,r,m in ((89,7,2),(90,6,2),(91,5,3),(92,3,3)):
        t.box(-r,y,-4,r,y,2,K)
        t.box(-r,y,2,r,y,2,S)
        for j in PAIR:
            tilt='north' if j>0 else 'south'
            t.set((r+1)*j,y,2,'smooth_quartz_stairs[facing='+tilt+']')
            t.set(j*r,y,3,'smooth_quartz_stairs[facing='+tilt+']')
            t.set(j*m,y,3,'smooth_quartz_stairs[facing='+tilt+',half=top]' if y==91 else Q)
            if y==89:
                t.box(j*3,y,3,j*6,y,3,'smooth_quartz_slab')
    t.box(-3,92,3,3,92,3,'smooth_quartz_slab[type=top]')
    for j in PAIR:
        t.set(3*j,92,3,Q)
        t.set(3*j,93,3,'sandstone_wall')
        t.set(3*j,94,3,'smooth_sandstone_slab')
    # 图59旁绘把鳞果和肩钮分开。果体两旁留细肩，卷座落在板的正中。
    t.set(0,93,3,'sandstone_wall')
    t.set(0,94,3,'chiseled_sandstone')
    t.set(0,95,3,'smooth_sandstone_slab')
    for j in PAIR:
        t.set(j,93,3,'smooth_quartz_stairs[facing='+('north' if j>0 else 'south')+']')
    t.set(0,94,2,'chiseled_sandstone')


def inner_pictures(b):
    """第二十幅从双券内看过去的两段，不在地面摆真桌，不延长图59的墙体。"""
    # 北二。画面贴在三格厚度内，山尖下为长圆暗窗、支起斜板的格窗和窄案。
    n=Site(b,4990,605,1)
    n.box(0,69,-1,10,78,0,'white_terracotta')
    n.box(0,69,0,10,69,0,'andesite')
    n.box(0,70,0,10,70,0,K)
    n.box(0,79,0,10,79,0,'stripped_spruce_log[axis=z]')
    # 透过券口所见的一架格眼。栅口与纵棂放在背色前。
    n.box(0,73,-1,1,77,-1,'light_gray_terracotta')
    n.box(0,73,0,1,77,0,'spruce_fence')
    n=Site(b,4990,607,1)
    n.box(2,73,-1,6,77,-1,'light_gray_terracotta')
    n.box(2,73,0,6,77,0,'dark_oak_fence')
    for i in (2,6):
        n.col(i,73,0,77,'stripped_spruce_log')
    n.box(2,72,0,6,72,0,'smooth_sandstone_slab[type=top]')
    n.box(2,72,-1,6,72,-1,S)
    n.box(2,78,0,6,78,0,'stripped_spruce_log[axis=z]')
    for i in (4,5):
        n.col(i,79,0,81,K)
    n.col(4,79,0,80,'gray_terracotta')
    n.set(4,81,0,'sandstone_stairs[half=top,facing=north]')
    # 格眼上沿放开，斜板自画左高处向右下垂。下方一道细杆挑住板端。
    for i in range(5):
        u=4+i
        h=78-i
        n.set(u,h,0,'oak_stairs[facing=north]')
        n.set(u,h-1,0,'stripped_oak_log[axis=z]')
        n.set(u,h,-1,'stripped_spruce_log[axis=z]')
    for i in range(3):
        n.set(6+i,72+i//2,0,'spruce_slab[type='+('top' if i%2 else 'bottom')+']')
    for i in (3,4,5,6,7):
        n.set(i,71,0,'spruce_slab')
        if i in (3,7):
            n.col(i,69,0,70,'dark_oak_fence')
        else:
            n.set(i,70,0,'dark_oak_slab[type=top]')
    # 南二。北头窄扇、短出檐，旁侧的浅墙保留旧清单下半段不规则石纹。
    s=Site(b,4990,681,1)
    s.box(0,69,-1,3,77,0,K)
    s.box(0,69,0,0,75,0,J)
    s.col(2,69,0,75,'stripped_dark_oak_log')
    s.set(2,75,0,'gray_terracotta')
    for i in range(6):
        s.set(i,76,0,'smooth_sandstone_slab[type=top]')
        s.set(i,77,0,'brick_stairs[facing=east]')
        s.set(i,78,0,'bricks' if i%2 else 'terracotta')
    # 矮墙从短檐旁露天。树影收在墙厚内，仍让出上面的天空。
    for i in range(4,11):
        s.box(i,75,-2,i,84,0,A)
        s.box(i,73,-2,i,74,0,S)
        s.set(i,75,0,'cut_sandstone_slab')
        s.set(i,75,-1,'smooth_sandstone_slab')
    for i in (4,5):
        s.set(i,76,0,'white_terracotta')
        s.set(i,77,0,'brick_stairs[facing=east]')
        s.set(i,78,0,'bricks')
        s.box(i,75,-2,i,78,-1,S)
    for i in (6,7,8):
        s.col(i,75,-2,76+(i==7),'moss_block')
    s.set(7,75,-2,'stripped_oak_log')
    s.set(7,78,-2,'mossy_cobblestone_slab')
    s.set(9,76,-2,'moss_block')
    s.set(9,75,-2,'moss_block')


def receding_pictures(b):
    """图59第六道和铜版尽头。三段山面自外向街心递减，对面楼上露一座小塔。"""
    # 北六。只在十六格原墙以内画出三折，开口全有底，向南一端最低。
    n=Site(b,5039,640,1)
    n.box(-15,69,-3,0,81,0,A)
    n.box(-15,69,-3,0,72,0,'white_terracotta')
    for p,w,h in ((0,3,73),(3,3,74),(6,5,75),(11,5,74)):
        for i in range(w):
            x=-p-i
            top=h+min(i,w-1-i) if p!=11 else h+1
            n.box(x,73,-3,x,top,0,S if p==6 else 'white_terracotta')
            n.set(x,69,0,G)
            n.box(x,top+1,-3,x,top+1,0,'andesite_slab')
            if p!=11 and i!=w//2:
                n.set(x,top+1,0,'andesite_stairs[facing='+('north' if i<w//2 else 'south')+']')
            if p<6:
                if i==1:
                    n.col(x,69,0,h-1,'light_gray_terracotta')
                    n.set(x,h,0,'smooth_sandstone_stairs[half=top,facing=east]')
            elif p==6:
                if i%2==0:
                    n.col(x,73,0,74,'gray_terracotta')
            elif i in (1,3):
                n.col(x,71,0,73,'light_gray_terracotta')
    # 旁边一粒小顶在地样上可见，不另添房间。
    n.set(-13,76,0,'polished_diorite')
    n.set(-13,77,0,'sandstone_wall')
    n.set(-13,78,0,'andesite_slab')
    # 南六。远处两窗一栋、窄券一扇、三窗一栋。塔在右侧楼脊后方。
    s=Site(b,5039,656,1)
    s.box(0,69,-3,11,81,0,A)
    for i in range(12):
        h=(74,75,76,75,75,75,75,75,76,77,78,77)[i]
        m='light_gray_terracotta' if i<4 else K if i<7 else 'brown_terracotta'
        s.box(i,69,-3,i,h,0,m)
        s.set(i,69,0,G)
        s.box(i,h+1,-3,i,h+1,0,'andesite_slab')
        if i in (0,2,7,9,11):
            for y in (70,73):
                s.col(i,y,0,y+1,'white_terracotta' if i<4 else S)
    s.col(5,69,0,71,'gray_terracotta')
    s.set(5,72,0,'smooth_sandstone_stairs[half=top,facing=east]')
    s.col(5,73,0,74,'light_gray_terracotta')
    s.box(5,76,-2,7,78,-1,K)
    s.set(6,77,-1,'gray_terracotta')
    s.box(5,78,-2,7,78,-1,'polished_andesite')
    s.set(6,79,-1,'sandstone_wall')
    s.set(6,79,-2,S)
    s.box(6,80,-2,6,80,-1,'andesite_slab')
    for i in (5,7):
        s.box(i,79,-2,i,79,-1,'andesite_stairs[facing='+('south' if i==5 else 'north')+']')

    # 北五，门上三角山花夹两端小钮。落在原来三柱间的实墙内。
    n=Site(b,5025,637,1)
    n.box(-6,76,-1,0,76,0,'smooth_sandstone')
    n.set(-1,77,0,'smooth_sandstone_stairs[facing=north]')
    n.set(-2,77,0,'white_terracotta')
    n.set(-3,77,0,'smooth_sandstone_stairs[facing=south]')
    n.set(-2,78,0,'sandstone_wall')
    n.set(-2,79,0,'cut_sandstone_slab')


def rear_eaves182(t,k):
    # 图59两排各五间，山面与前后留地分开。梁头、窗下槛和滴水铺石均作工艺推拟。
    # 沿既有四道内柱线收梁，避免 Y75 梁与 Y77 瓦间仅靠相邻坡相连。
    for x in (-10,-4,3,9):
        for side in PAIR:
            t.set(-k*x,76,4*side,'stripped_spruce_log[axis=z]')
    # 原有四扇高窗各三格，下槛嵌在背墙内。明间后墙不凿出新门。
    for u in range(-16,17):
        if t.get(u,73,-4)=='light_gray_stained_glass':
            t.set(u,72,-4,'stripped_dark_oak_log[axis=x]')
    # 后檐正下原为土面，按原标高做一行滴水石，两山顺接山脚。不给无据水流定向。
    for u in range(-18,19):
        t.set(u,68,-6,G if abs(u)==18 else 'andesite' if abs(u)%4==2 else 'polished_andesite')


def store_ends(t,k):
    """图59山面双线、北屋明间四小格。门扇、砖檐与绷架是由结构关系推拟。"""
    # 主墙在十七格处。顺既有出檐处理第二道收头，勿加宽足迹。
    for j in PAIR:
        # 两端墙顶压住檩头。下方铺砖收边，旧高窗净宽三格。
        for i in range(-4,5):
            h=79-(abs(i)+1)//2
            t.set(j*17,69,i,'polished_andesite')
            t.set(j*17,h-1,i,'stone_bricks')
            t.set(j*18,h,i,'polished_deepslate')
            t.set(j*18,h+1,i,'polished_blackstone_slab' if i else 'polished_blackstone')
            if abs(i)>=2:
                t.col(j*17,70,i,74,'white_terracotta' if abs(i)==2 else 'stone_bricks')
            if abs(i)==4:
                t.col(j*17,70,i,75,'polished_andesite')
            if abs(i) in (2,4):
                t.set(j*18,h-1,i,'stone_brick_stairs[half=top,facing='+('west' if j*k<0 else 'east')+']')
        t.box(j*17,73,-1,j*17,73,1,'polished_diorite')
        t.box(j*17,75,-1,j*17,75,1,'stone_bricks')
        for v in (-3,3):
            t.set(j*18,75,v,'stone_brick_slab[type=top]')
        # 四扇向内分别靠两梃，格心分深浅，扇下留实板。五格明间仍可通人。
        for i in (2,3):
            t.set(j*3,69,i,'stripped_dark_oak_log')
            t.set(j*3,70,i,'dark_oak_planks')
            t.set(j*3,71,i,'dark_oak_fence')
            t.set(j*3,72,i,'spruce_fence')
            t.set(j*3,73,i,'stripped_dark_oak_log')
        t.set(j*3,73,4,'stripped_dark_oak_log')
        t.set(j*3,74,5,'stripped_dark_oak_log[axis=x]')
        for i in (1,2):
            t.set(j*i,73,4,'spruce_fence' if i==1 else 'dark_oak_fence')
        t.set(j*2,73,5,'dark_oak_fence')
        # 两道山面墨线相距约一格。以错出的砖端和压檐表现，不在山外另砌一间。
        for v in PAIR:
            t.set(17*j,75,4*v,'stone_bricks')
            t.set(18*j,75,4*v,'stone_brick_stairs[facing='+('east' if j*k>0 else 'west')+',half=top]')
            t.set(18*j,76,5*v,'polished_blackstone_slab[type=top]')
            t.set(18*j,76,6*v,'polished_deepslate_slab[type=top]')
            t.set(17*j,75,5*v,'stone_brick_stairs[facing='+('north' if k*v<0 else 'south')+',half=top]')
            t.set(17*j,75,6*v,'stone_brick_slab[type=top]')
            for h in (70,72,74):
                t.set(17*j,h,v*3,'andesite')
                t.set(17*j,h+1,v*3,'stone_bricks')
    # 图59北排中央小格作分扇提示。上槛用小柱划出四段，门后各两扇向内收。
    # 南排未画小格，沿用相同开扇方向，只留一层横楣。
    t.box(-2,74,5,2,74,5,'stripped_spruce_log[axis=x]')
    t.set(0,73,4,'stripped_dark_oak_log')
    t.box(-2,73,5,2,73,5,'dark_oak_fence' if k<0 else 'dark_oak_slab[type=top]')
    # 楣下留亮，转进屋后可辨前后两列檩托。版画未示库房立面，木色和瓦口均为推拟。
    for x in (-10,-4,3,9):
        u=-x*k
        for j in PAIR:
            side='south' if j*k<0 else 'north'
            t.set(u,76,3*j,'spruce_stairs[facing='+side+',half=top]')
            t.set(u,77,2*j,'stripped_spruce_log[axis=x]')
            t.set(u,77,j,'spruce_stairs[facing='+side+',half=top]')
        t.set(u,77,0,'stripped_dark_oak_log')

    # 图五十九。两屋与长墙留缝，山脚收至前后檐边，不将檐口接成院墙。
    # 旧院地在山面半途截断。只在檐下和紧邻的余地用原铺色收头，后绕的土径为示意。
    for j in PAIR:
        t.box(18*j,68,-5,18*j,68,5,G)
        t.box(19*j,68,-6,20*j,68,1,'packed_mud')
        t.set(19*j,68,-7,'packed_mud')
    t.box(-18,68,-7,18,68,-6,'packed_mud')

    # 图中仅北屋明间靠院一侧有四小格。门上留四孔，下收横楣，正中窄梃。
    # 小格的高度、所在构件无法由地样判定。在原上槛内处理，不压搬画通路。
    if k<0:
        for j in PAIR:
            t.box(j,73,4,2*j,73,4,A)
            face='west' if j<0 else 'east'
            t.set(j,73,5,'spruce_stairs[half=bottom,facing='+face+']')
            t.set(2*j,73,5,'spruce_slab')


def painted_finish(b):
    # 在 street20 清单核验后按图59收东岸临水石阶，画面收笔限于原轮廓。
    t=Site(b,*P(1268,450))
    fanghe_steps(t,1)
    fanghe_revetment(t,1)
    street_fronts(b)
    end_valley(Site(b,5075,648,1))
    # 先校原画街与方河清单，再依第二十幅收束双券。不改牌坊基址和画墙长度。
    for k in PAIR:
        picture_gate(Site(b,4982,648+34*k,1))
    inner_pictures(b)
    receding_pictures(b)
    fanghe_edges(b)
    # 两排房的明间与柱列沿用 perspective 的定位，清单核过后再收梁头。
    s=Site(b,*P(1304.5,450),1)
    for k in PAIR:
        rear_eaves182(s.at(k*50,-96,1 if k==1 else 3),k)


def perspective(b):
    # 图59及第二十图。近门架另列，二至六号画墙五对，东西退距按表六取整。
    s=Site(b,*P(1304.5,450),1)
    s.box(-48,68,-116,48,68,-1,'packed_mud')
    for i in range(113):
        r=max(3,29-round(.243*i))
        s.box(-r,68,-i,r,68,-i,S)
        if i%5==0:
            s.box(-r,68,-i,r,68,-i,K)
    for k in PAIR:
        t=s.at(34*k,-20)
        t.box(-8,69,-3,8,84,0,K)
        arch(t,0,69,0,4,12,A,S,4)
        for x in (-7,-5,5,7):
            pillar(t,x,69,1,15,K)
            for j in range(70,83,2): t.set(x,j,1,PINK)
        # 中央三角山花与两翼横向砌缝。保留通透牌坊，可从西看向后面的画屋。
        roof(t,9,4,85,4,Y)
        t.box(-8,84,1,8,84,4,Q)
        for x in range(-7,8):
            h=88-round(abs(x)*.5)
            t.box(x,85,1,x,h,4,S)
            t.set(x,h,4,C if not x else K)
        for x in (-7,7): urn(t,x,86,4)
        # 第二十幅近景券的放射形券石，左右石兽各据一珠，贴墩外肩。
        for x in range(-5,6):
            y=77+round(sqrt(max(0,16-x*x)))
            t.col(x,y,1,y+1,C if x%2 else S)
        for j in PAIR:
            a=t.at(j*8,1)
            a.box(0,76,-1,j,76,1,Q)
            a.col(0,77,0,80,G)
            a.set(0,77,1,C)
            a.set(j,77,0,K)
            a.set(j,78,0,'quartz_stairs[facing=east]')
            a.set(0,79,1,T)
            a.set(0,80,1,'smooth_quartz_slab')
        # 西立面退距、内缘横距、南长、北长、厚、檐高（格）。
        rows=((28,33,11,11,3,15),(36,24,16,16,4,13),(50,15,17,20,4,11),
              (63,11,13,12,4,9),(77,8,12,16,4,7))
        for j,(depth,offset,south,north,thick,h) in enumerate(rows):
            scene_panel(s.at(k*offset,-depth),south if k>0 else north,h,k,j,thick)
        for d,x in ((33,45),(47,38),(60,29),(74,26)):
            cypress(s,k*x,-d,9)
        # 东端南北各五间附房
        # 图59两排东山与尽端长墙大体齐平。西山近第六墙，房心各离轴五十格。
        t=s.at(k*50,-96,1 if k==1 else 3)
        painted_store(t,k)
        store_ends(t,k)
    distant_hills(s.at(0,-113))
    s.mark('线法墙·湖东线法画',0,-6)


def panel_run(s,length,n,h=7,paired=None,begin=0,end=None):
    # 图59东段第一堂放样和图说。画院内向的一面，成对的壁柱在各堂分界两侧。
    # paired 只在两坊至东墙的局部启用，保持方河西段及南墙水关接口。
    for i in range(begin,n if end is None else end):
        a=round(i*length/n)
        c=round((i+1)*length/n)
        s.box(a,69,0,c,68+h,0,S)
        s.box(a,69,0,c,69,0,G)
        s.box(a,69+h,0,c,69+h,0,Q)
        s.box(a,70+h,0,c,70+h,0,CAP)
        if paired and paired[0]<=i<paired[1]:
            # 两侧墩脚，中留明缝。转角由相邻两面共用角柱，连续的墙身不另开门。
            side=('north','east','south','west')[s.i]
            for x in (a+1,c-1):
                s.set(x,69,1,G)
                s.set(x,70,1,K)
                s.col(x,71,1,74,J)
                s.set(x,75,1,C)
                s.set(x,76,1,Q)
            # 叠涩线脚下出半格，顶条与柱头同高。两处直角内侧对接，角部不起悬挑。
            stop=c+int(i+1<paired[1])
            for x in range(a+1,stop):
                if x not in (a+1,c-1):
                    s.set(x,76,1,'smooth_quartz_stairs[half=top,facing='+side+']')
                s.set(x,77,1,CAP)
            # 画中的中心内框约为堂宽一半。压角在两层半阶间退一格，不以四块花砖代替折角。
            # 图59东垣首堂内外折角，外高约宽的九成。上缘止于叠涩下，
            # 框脚距地半格。南北墙仅零星残笔，不把东面高度套用到长岸。
            east=s.i==1 and n==9 and length==128
            inset=4 if c-a>=14 else 3
            lo,hi=a+inset,c-inset
            for x in range(lo,hi+1):
                d=min(x-lo,hi-x)
                if d==0:
                    s.col(x,72,1,73,Q)
                    if east:
                        inner='south' if x==lo else 'north'
                        s.set(x,71,1,'smooth_quartz_stairs[facing='+inner+',half=top]')
                        s.set(x,74,1,'smooth_quartz_stairs[facing='+inner+']')
                    else:
                        s.set(x,71,1,QT+'[type=top]')
                        s.set(x,74,1,QT)
                elif d==1:
                    # 内外转折反向，四角不留尖齿。
                    sign=-1 if x==lo+1 else 1
                    side_in=('east','south','west','north')[(s.i+(2 if sign<0 else 0))%4]
                    s.set(x,71,1,'smooth_quartz_stairs[facing='+side_in+']')
                    s.set(x,74,1,'smooth_quartz_stairs[half=top,facing='+side_in+']')
                    if east:
                        inner='south' if sign<0 else 'north'
                        s.set(x,70,1,'smooth_quartz_stairs[facing='+inner+',half=top]')
                        s.set(x,75,1,'smooth_quartz_stairs[facing='+inner+']')
                    else:
                        s.set(x,70,1,QT+'[type=top]')
                        s.set(x,75,1,QT)
                elif east:
                    s.set(x,69,1,QT+'[type=top]')
                    s.set(x,70,1,QT)
                    s.set(x,75,1,Q)
                else:
                    s.set(x,70,1,QT+'[type=top]')
                    s.set(x,75,1,QT)
            continue
        for x in (a,c):
            s.col(x,69,1,68+h,J)
            s.set(x,69,1,G)
            s.set(x,68+h,1,C)
            s.set(x,69+h,1,Q)
            s.set(x,70+h,1,CAP)
        for x in range(a+2,c-1):
            for y in range(70,68+h):
                d=min(x-a-2,c-2-x)
                e=min(y-70,67+h-y)
                if min(d,e)==0 and d+e>0:
                    s.set(x,y,0,K)
                elif d==e==1:
                    s.set(x,y,0,C)


def scene_walls(b):
    # 第十七幅山门两翼另计。方河区东九堂，北四十二堂，南侧保留原总图岸口。
    panel_run(Site(b,4602,588),482,42,paired=(32,42))
    panel_run(Site(b,5084,588,1),128,9,paired=(0,9))
    # 狮子林上游水关见样073-2，图91南墙连续。保留原先四十二堂，水关上方不添独立堂号。
    # 两端墙柱保持原坐标。水关左右各调三堂的堂宽，原格距在外侧不变。
    panel_run(Site(b,5084,716,2),248,24,paired=(0,11),end=21)
    panel_run(Site(b,4796,716,2),194,18,begin=3)
    panel_run(Site(b,4805,716,2),41,3)
    panel_run(Site(b,4867,716,2),42,3)


def west_foot_returns162(b):
    """西麓墙脚。十七幅的外柱短座、十八幅的竖边与压顶。"""
    # 长墙背皮本来就是通的。补嵌墙与西横隔之间漏掉的两列，不把墙拉到山门。
    for end,near in ((586,594),(712,702)):
        for x in (4403,4404):
            for y,m in enumerate((G,S,S,S,S,S,S,S,Q,K,CAP),69):
                b.set(x,y,end,m)
        # 角边退在瓶后。北柱挨墙，保留下半截旧衬；南墙内皮多退两格。
        face=end+(1 if end<near else -1)
        for y in range(74 if face==587 else 69,77):
            b.set(4404,y,face,G if y==69 else (K if y in (70,76) else J))
        # 挑线在两组旧柱后转过去。只在原过梁外出一格，不落槛，不降梁底。
        for z in range(min(face,near),max(face,near)+1):
            b.set(4404,77,z,Q if z==face else 'smooth_quartz_stairs[facing=east,half=top]')
            b.set(4404,78,z,CAP)

    # 外柱旁的小座向长墙收脚。只在原有余进深的南端放下，北端与内皮合用。
    for x in (4403,4404):
        b.set(x,69,710,G)
        b.set(x,70,710,K)
        b.set(x,71,710,'smooth_quartz_stairs[facing=north]')
    b.set(4403,69,711,G)
    b.set(4403,70,711,QT)

    # 西弧换坡处。两块见光草皮夹在同一皮砖面中，只收原立面，不改坡肩、踏步和墙帽。
    for z in (642,654):
        if b.get(4446,79,z)=='grass_block' and b.get(4446,80,z)==M:
            b.set(4446,79,z,M)


def hill_crosswalls(b):
    # 卷588总图、图48与91。沿三道既有横界收墙，中央的通口均照旧。
    t=Site(b,0,0)
    # 西端接大水法东隔墙。北端保留已铺夹路，短墙带跨过原路。
    wall(t,4296,709,4296,710,7)
    t.col(4297,69,711,75,S)
    t.set(4297,69,711,G)
    t.set(4297,76,711,Y)
    t.set(4297,77,711,CAP)
    for y,m in ((74,G),(75,S),(76,Y),(77,CAP)):
        t.box(4296,y,585,4296,y,587,m)

    for k in PAIR:
        # 第十八幅的绿篱面不动，芯部一线复墙。东面原墙被后植的五格篱覆盖。
        for d in range(7,54):
            z=648+k*d
            for x in (4405,4556):
                t.set(x,69,z,G)
                t.col(x,70,z,76,K if (d-7)%9==0 else S)
                t.set(x,77,z,Y if x==4556 else L)
        # 图59西墙口外缘略宽，用原篱内各三列收方端，保留十三格净口。
        z=648+k*7
        for x in (4555,4556,4557):
            t.set(x,69,z,G)
            t.col(x,70,z,75,J if x==4556 else K)
            t.set(x,76,z,C if x==4556 else S)
            t.set(x,77,z,Y)
            t.set(x,78,z,CAP)
        # 西篱尽头两对小瓶柱间留侧径，后面素墙的连续压顶见第十八幅。
        # 门额和净高推拟。下段退在原柱后两格，留出柱身和卷脚。
        end=65 if k>0 else 63
        for d in range(54,end):
            z=648+k*d
            if d==54 or d>=61:
                t.set(4405,69,z,G)
                t.col(4405,70,z,76,K if d in (54,61) else S)
            t.set(4405,77,z,Q)
            t.set(4405,78,z,Y)
            t.set(4405,79,z,CAP)
        for d in (54,61):
            z=648+k*d
            t.set(4404,69,z,G)
            t.col(4404,70,z,72,S)
            t.set(4404,73,z,K)
        # 篱肩收一段压顶，墙端保留长墙原帽。
        t.set(4405,77,648+k*53,Y)
        t.set(4405,78,648+k*53,CAP)
    # 东隔墙北段已经抵墙。南段延至长墙内皮，门仍在东侧原址。
    for z in range(709,715):
        t.set(4556,69,z,G)
        t.col(4556,70,z,76,K if z==709 else S)
        t.set(4556,77,z,Y)
        t.set(4556,78,z,CAP)


def precinct(b):
    # 各台地相互独立，方河与回水沟留空。外围夹墙由总装统一完成。
    for u,v,a,c in ((922,376,955,425),(916,436,963,458),(917,459,961,489),
                    (965,434,975,464),(980,433,1012,445),(980,450,1012,464),
                    (1017,434,1089,464),(1090,415,1139,464),
                    (1140,435,1231,465),(1305,436,1335,466),
                    (1231,435,1305,437),(1231,463,1305,466)):
        b.land(*P(u,v),*P(a,c))
    # 长轴十字路、间断院墙
    s=Site(b,*P(939,450))
    s.path(0,0,315,0,3)
    s.path(395,0,980,0,3)
    for pts in (((963,433),(976,433)),((1017,433),(1090,433)),((1097.5,414),(1132.5,414)),((1140,434),(1214.5,435)),
                ((1214.5,467),(1140,466),(1126,465)),((1104,465),(964,465)),
                # 图47、48和晚图91。两侧短垛止于内墙壁柱，不再横切西冈与南房夹道。
                ((916,459),(917.25,459)),((957,459),(960.25,459)),
                ((920,378),(920,424)),((958,378),(958,424))):
        for a,c in zip(pts,pts[1:]):
            wall(Site(b,0,0),*P(*a),*P(*c))
    scene_walls(b)
    # 图48、图91两道长墙连续。斜段每错开一格补外角，沿用原墙脚、墙帽。
    # 北段由西向东放，南段反向放，故均取下一列的横坐标、前一列的纵坐标。
    for a,c in (((1140,434),(1214.5,435)),((1214.5,467),(1140,466))):
        run=list(segment(*P(*a),*P(*c)))
        for (x,z),(u,v) in zip(run,run[1:]):
            if z!=v:
                for y in range(69,78):
                    b.set(u,y,z,b.get(x,y,z))
    # 图59南垣“门”略偏螺蛳牌楼中线以西。门址据墨线，净宽、素过梁与平石推拟。
    # 只开末段素墙，东侧 X4602 起的壁柱和各堂原样留存。墙外不续造直路。
    south=Site(b,4600,716)
    south.box(-1,69,0,1,73,0,A)
    south.box(-1,74,0,1,74,0,G)
    south.box(-1,68,-1,1,68,1,K)
    south.box(-1,68,0,1,68,0,G)
    # 西洋楼南口、西花园道
    # 第二图中北水法与正楼通视，保持十字径开敞
    s.path(0,30,0,42,2)
    for k in PAIR:
        for x in range(330,390,15):
            cypress(s,x,43*k,10)
    maze_inlet(b)
    line_clock(b)


def maze_bank_gate(u,k):
    """第五幅东西桥。局部 r 沿出园方向，r=8 为围墙。"""
    # 铁花门与外墙两处墙门分设。夹道接两岸石脚，桥面平通。
    u.box(-3,68,-4,3,68,4,'birch_planks')
    u.box(-3,68,5,3,68,9,G)
    u.box(-2,69,7,2,74,9,A)
    if k>0:
        u.box(-3,66,5,3,67,5,'stone_bricks')
        u.box(-3,67,6,3,67,6,'stone_bricks')
        u.box(-2,68,10,2,68,12,G)
    else:
        u.box(-2,68,10,2,68,10,'birch_planks')
    for r in (-6,-5):
        u.box(-3,68,r,3,68,r,G if r==-6 else 'andesite')
    # 桥帮各四柱，岸侧两短段夹一长段。两道细支脚各对齐一根中柱。
    for h in PAIR:
        x=h*3
        u.col(x,61,10,68,G)
        u.col(x,69,10,71,C)
        u.set(x,72,10,'lantern')
        u.set(x,69,9,'dark_oak_fence')
        u.set(x,70,9,CAP)
        u.set(x,69,5,'polished_andesite_slab')
        for r in (-2,2):
            u.col(x,63,r,67,'stripped_spruce_log')
        for r in range(-4,5):
            if r in (-4,-2,2,4):
                u.set(x,69,r,'dark_oak_fence')
                u.set(x,70,r,'stripped_spruce_log' if r in (-2,2) else 'dark_oak_fence')
                u.set(x,71,r,'dark_oak_slab' if r in (-2,2) else 'spruce_trapdoor')
            else:
                u.set(x,69,r,'spruce_fence')
                u.set(x,70,r,'spruce_slab[type=top]' if -2<r<2 else 'spruce_slab')
        # 门脚散石、压条、淡墙和卷边。两个门的外脸都不压到外侧既有门屋。
        for r in range(6,9):
            u.set(x,68,r,G)
            u.set(x,69,r,'cobblestone' if r==7 else 'andesite')
            u.set(x,70,r,'andesite' if r==7 else 'cobblestone')
            u.set(x,71,r,G)
            u.col(x,72,r,76,S if r==7 else Q)
    for r in (-2,2):
        u.box(-2,68,r,2,68,r,'stripped_oak_log[axis=z]')
    u.box(-2,68,5,2,68,5,'gravel')
    u.box(-2,68,6,2,68,6,'polished_andesite')
    u.box(-3,75,6,3,75,8,Q)
    u.box(-2,76,6,2,76,8,S)
    u.box(-3,77,6,3,77,8,K)
    u.box(-3,78,6,3,78,8,S)
    u.box(-3,79,7,3,79,7,Q)
    # 墙线南北，山面朝南北。沿墙出檐一格，双坡各两级。
    for x in range(-4,5):
        for r in (5,6,8,9):
            facing='east' if (r-7)*k<0 else 'west'
            tile='polished_andesite' if abs(x)>=3 else 'stone_brick'
            u.set(x,80-abs(r-7),r,tile+'_stairs[facing='+facing+']')
        u.set(x,80,7,'polished_andesite_slab')

    if k>0:
        # 版五右侧。东桥两短坡夹平梁，桥东落平后另起一段上门的石坡；
        # 反面被门屋挡住，短坡下接原外路。支脚与水线均留在旧格。
        # 抬起桥腹，柱间梁底随桥面升起一格，桥下净水不改。
        u.box(-3,68,-2,3,68,2,A)
        for h in PAIR:
            for r in (-2,2):u.set(h*3,68,r,'stripped_spruce_log')
        for x in range(-2,3):
            for r in range(-3,4):
                u.set(x,69,r,'birch_slab' if abs(r)==3 else 'stripped_oak_log[axis=x]' if abs(r)==2 else 'birch_planks')
            u.set(x,68,4,G)
            u.set(x,68,5,'andesite' if abs(x)==2 else G)
            for r in (6,7,8):
                u.set(x,69,r,'polished_diorite_slab' if r!=7 else G)
        for h in PAIR:
            x=h*3
            for r in range(-3,4):
                u.set(x,69,r,'spruce_slab' if abs(r)==3 else 'stripped_spruce_log' if abs(r)==2 else D)
                u.set(x,70,r,'dark_oak_fence' if abs(r)==2 else 'spruce_fence')
                u.set(x,71,r,'spruce_slab' if abs(r)==3 else 'dark_oak_fence' if abs(r)==2 else 'dark_oak_slab')
                if abs(r)==2:u.set(x,72,r,'flower_pot')
            # 版中门洞的石裙上下有细勒脚，上层留素，墙脚与桥东落地石相连。
            for r in (-4,4):u.set(x,71,r,'flower_pot')
            u.set(x,69,5,G)
            for r in (6,7,8):
                u.set(x,69,r,G)
                u.set(x,70,r,'andesite' if r==7 else 'cobblestone')
                u.set(x,71,r,'cobblestone' if r==7 else 'andesite')
                u.set(x,72,r,G)
            u.set(x,73,6,Q)
            u.set(x,74,6,Q)
            u.set(x,75,6,J)
            # 山面两端有直线勒边，横勒石嵌入两侧墙肩。顶口保持原双坡。
            u.set(x,76,6,Q)
            u.set(x,77,6,G)
            for r in (6,7,8):
                u.set(x,77,r,G)
                u.set(x,78,r,Q)
            u.set(h*4,69,8,G)
            u.set(h*4,70,8,'andesite')
            u.set(h*4,71,8,'cobblestone')
            u.set(h*4,72,8,G)
        east_ditch_landing(u)
    else:
        west_ditch_masonry(u)


def west_ditch_masonry(u):
    # 图五左侧。墙门上素下石，门外两翼的散石缝贯至压顶。图91只取门轴，
    # 不把相邻的蕊珠宫门合成一门。北止水口南脚，保留原墙基、檐帽和闸孔。
    palette=('andesite','stone','polished_andesite','andesite','polished_andesite')
    for z in range(394,545):
        d=z-477
        if abs(d)<=3:
            continue
        for y in range(70,76):
            j=(z+(y%3)+int(1.7*sin(z*.49+y)))//3
            u.set(d,y,8,palette[(j*3+(y+(j%3))//2+int(2*sin(j)))%len(palette)])
        u.set(d,76,8,K)
    for h in PAIR:
        for r in (6,7,8):
            u.set(3*h,71,r,'andesite' if r==7 else 'cobblestone')
            u.set(3*h,72,r,G)
        u.set(3*h,75,6,J)
        u.set(3*h,77,6,G)
        u.set(3*h,77,7,G)
        u.set(3*h,77,8,G)
    # 旧线227、422从桥中及北边过。踏面仍齐69，梁底挑起半级，
    # 两根边柱与桩同轴。桥内三格透栏，两边各一短格，端柱收小圆钮。
    for i in range(-3,4):
        for r in range(-2,3):
            if abs(r)==2 and abs(i)==3:
                u.set(i,68,r,'stripped_spruce_log')
            else:
                u.set(i,68,r,'oak_slab[type=top]' if abs(r)==2 else 'birch_slab[type=top]')
        for h in PAIR:
            u.set(i,68,3*h,'birch_stairs[half=top,facing='+('west' if h>0 else 'east')+']')
    for h in PAIR:
        i=3*h
        for r in (-4,-2,2,4):
            u.set(i,69,r,'dark_oak_fence')
            u.set(i,70,r,'dark_oak_fence' if abs(r)==4 else 'stripped_spruce_log')
            u.set(i,71,r,'flower_pot')
        # 中间一段的两道横档与短端衔接，柱间留透空。
        for r in (-1,0,1):
            u.set(i,70,r,'spruce_slab')
        for r in (-3,3):
            u.set(i,70,r,'spruce_trapdoor')
    # 图五左桥落地处，下承紧贴沟缘。原有土岸等体积换皮，水线外只收一列。
    for i in range(-3,4):
        u.set(i,66,5,'andesite' if i%3 else 'tuff')
        u.set(i,67,5,'cobblestone' if abs(i)==3 else 'polished_andesite')
    # 外岸先有一带碎石，再接另起的坡脚。以齐面横缝标界，不抬旧门路。
    for i,stone in enumerate(('andesite','cobblestone','gravel','cobblestone','andesite'),-2):
        u.set(i,68,5,stone)
        u.set(i,68,6,'smooth_stone' if abs(i)<2 else G)
        u.set(i,68,7,'polished_andesite' if abs(i)<2 else G)


def east_ditch_landing(u):
    # 第五幅右缘。桥上落平，另起短坡入墙门。只收岸上两肩，不延长桥板。
    # u 的第二轴向东，r=5 在水线外。绕门的踏面和外沿半级为通行推拟。
    for h in PAIR:
        u.set(3*h,69,5,'polished_diorite_slab')
        for r in (5,6,7):
            u.set(4*h,68,r,'andesite' if r==5 else G)
            if r>5:
                u.set(4*h,69,r,'polished_andesite_slab')
        u.set(4*h,66,5,'tuff')
        u.set(4*h,67,5,'andesite')
        u.set(5*h,68,5,'andesite_slab')
        u.set(4*h,76,8,K)

    # 门身上素下石，夹墙的散石缝一直到压顶。墙位、勒脚、转折和檐高照旧。
    # 顺墙取疏密不等的石块，色差示接缝；石种、分块和背面同色均属推拟。
    palette=('andesite','polished_andesite','stone','andesite','polished_andesite')
    for z in range(360,545):
        d=405-z
        if abs(d)<=4:
            continue
        for y in range(70,76):
            j=(z+(y%3)+int(1.7*sin(z*.49+y)))//3
            stone=palette[(j*3+(y+(j%3))//2+int(2*sin(j)))%len(palette)]
            u.set(d,y,8,stone)
        u.set(d,76,8,K)



def maze_east_head(b):
    """林丘东沟北段。图91沟头向西北折，图47上、下两横断分别在阵外与阵旁。"""
    # 北端经 northcanal59 补齐与卷首进水口之间的穿垣水，旧亭路从西肩外一格经过。
    # 近岸浅一格，中间略深，南端接原沟的八格水面。
    reaches=((248,249,3565,3568),(250,253,3565,3569),(254,256,3565,3570),
             (257,357,3566,3571),(358,359,3566,3572),(360,361,3565,3572))
    for start,end,left,right in reaches:
        b.water(left,start,right,end)
        for z in range(start,end+1):
            for x in range(left,right+1):
                c=(7*x+z*3+x*z)%13
                bed=('gravel','clay','dirt','clay','stone','gravel','dirt')[c%7]
                b.set(x,63,z,bed)
                b.set(x,64,z,bed if z<250 or (x in (left,right) and c<10) else W)
                b.set(x,65,z,W)
                # 原地中央两列草脊比岸高一格，清至原草尖，不削两侧山脚。
                b.fill(x,66,z,x,70 if x in (3568,3569) else 69,z,A)
            # 两岸沿原地面收脚，断续露石。入口和林丘侧保留原来步高。
            for x in (left-1,right+1):
                phase=(x*3+z*7+z//5)%17
                for y in range(65,69):
                    if y==68:
                        m='grass_block' if phase<11 else 'coarse_dirt' if phase<15 else 'andesite'
                    elif phase<5 and y>=67:
                        m='dirt'
                    else:
                        m=('andesite','tuff','stone','mossy_cobblestone','dirt')[(phase+y//2)%5]
                    b.set(x,y,z,m)
    # 北头三面收束，挡土石埋至水线，北侧夹道离此仍有六格。
    for x in range(3565,3569):
        b.fill(x,65,247,x,67,247,'andesite' if x%2 else 'tuff')
        b.set(x,68,247,'moss_block' if x%2 else 'grass_block')
        b.set(x,69,247,A)
    # 北段只据横跨画平板，材料、尺度及端座推拟。两头落岸，不另开墙门。
    for x in (3565,3572):
        for z in range(340,345):
            b.fill(x,65,z,x,67,z,'andesite')
            b.set(x,68,z,G if z in (340,344) else 'polished_andesite')
    for z in (340,344):
        b.fill(3566,67,z,3571,67,z,'spruce_log[axis=x]')
    b.fill(3566,68,340,3571,68,344,'birch_planks')


def maze_north_partition147(b):
    # 《长春园全图准底》西北短隔与样1309摹图。南接既有角门东肩，北端停在横道南侧。
    # 夹道已向东折，依路随坡退墙；逐格咬角，隔线不到北垣，不从短框凿门。
    prev = 3433
    for z in range(139,214):
        x = 3433 - max(0,min(9,round((z-172)*9/30)))
        for u in range(x,prev+1):
            b.set(u,68,z,'andesite')
            b.set(u,69,z,'stone_bricks')
            b.set(u,70,z,'polished_andesite' if z%3==0 else 'andesite')
            b.fill(u,71,z,u,74,z,'light_gray_terracotta')
            b.set(u,75,z,'deepslate_tiles')
            b.set(u,76,z,'deepslate_tile_slab')
        prev = x

    # 角门东肩 Y77 留有一格石帽，底下是半瓦。由北面添实座，与原南墙同高托住两端。
    for z in (212,213):
        b.set(3424,76,z,G)
        b.set(3424,77,z,'smooth_stone_slab')

    # 东贴狭长框只取平面。以低砖基和半级外缘显轮廓，门向、屋顶、用途都未定。
    # 旧土坡在北端高一格。两块低石接坡，保留西侧夹道、北侧横道的原路幅。
    for x in range(3434,3437):
        if x<3436:
            b.set(x,68,138,'andesite')
            b.set(x,69,138,'andesite_slab')
        for z in range(139,163):
            b.set(x,68,z,'dirt')
            b.set(x,69,z,'moss_block' if (z+x*2)%11==0 else 'grass_block')
        for z in range(163,173):
            b.set(x,68,z,'andesite')
            b.set(x,69,z,'stone_bricks')
            rim=x==3436 or z in (163,172)
            b.set(x,70,z,'polished_andesite_slab' if rim else 'stone_brick_slab')


def maze_return_walls(b):
    # 卷首图、图47和图91。两座沟桥外的内墙向北绕林丘，与外层园墙各自成圈。
    # 墙脚按 studyD 的地面逐段起落，不铺平台。第五幅近沟端到压顶下都露石缝。
    stone=('andesite','stone','polished_andesite','andesite','polished_andesite')

    def pier(x,z,foot,cap=77,corner=False):
        # 地形合成会避让新增墙柱，丘坡上的基础须埋到常地面，防止坡脚悬空。
        for y in range(69,foot):
            b.set(x,y,z,'cobblestone')
        b.set(x,foot,z,G)
        for y in range(foot+1,cap-1):
            course=y-69
            joint=(x+z+2*(course%2)+course//3)//3
            b.set(x,y,z,K if corner else stone[(joint*3+course+joint%3)%5])
        b.set(x,cap-1,z,K)
        b.set(x,cap,z,CAP)

    # 北墙在内丘与北夹道之间。西墙依图91直下到沟外，接旧门。
    for x in range(3424,3577):
        raised=3425<=x<=3428 or 3431<=x<=3432 or 3568<=x<=3569 or x>=3574
        pier(x,236,70 if raised else 69,corner=x in (3424,3576))
    for z in range(237,354):
        foot=69
        for a,c,h in ((273,287,70),(288,298,71),(299,336,72),(337,344,73),
                      (345,347,72),(348,349,71),(350,353,70)):
            if a<=z<=c:
                foot=h
                break
        top=79 if 295<=z<=347 else 78 if 284<=z<=350 else 77
        pier(3424,z,foot,top)
    pier(3424,354,70)
    for z in range(355,360):
        pier(3424,z,68 if z in (357,358) else 69)
    for z in range(237,360):
        foot=71 if 274<=z<=314 else 70 if z<=346 else 68 if 355<=z<=358 else 69
        pier(3576,z,foot,78 if 274<=z<=314 else 77)

    # 西侧先沿横沟外岸向西，避开三孔进水、无栏板桥与花园门西翼花框。
    for z in range(545,552):
        pier(3424,z,69 if z==545 else 68)
    for x in range(3411,3425):
        foot=70 if 3414<=x<=3416 else 68 if x>=3421 else 69
        pier(x,552,foot,corner=x in (3411,3424))
    for z in range(553,589):
        pier(3411,z,68 if 579<=z<=583 else 69,corner=z==588)

    # 样986横沟过界处有束口。现版在这里铺低路。墙端停在原九列踏面及其两侧护肩外，
    # 不架梁，避免上空投影也触发总装的两格退路。通口位置据图，宽度按路幅推拟。
    for z in range(545,573):
        if 552<=z<=564:
            continue
        foot=69 if z==545 or z>=567 else 67 if 548<=z<=551 else 68
        pier(3576,z,foot,corner=z in (551,565))
    for x in range(3576,3585):
        pier(x,573,69,corner=x in (3576,3584))
    for z in range(574,580):
        pier(3584,z,69)


def grove_foot(x,z):
    """晚期准底图91及故宫全图。亭前两坡分开，东沟旁另留斜谷。"""
    # 以亭为原点，沿几支土脊取控制点。高程为推拟；避开原山径、回墙和东沟岸。
    # 每点为中心、两向半宽、沿 x 的偏转及相对草地的高度。脊间取高，不叠加。
    if abs(x)<7 or z>52 or z<-54:
        return 0
    rise=0.
    for a,c,w,d,k,h in (
        (-46,-40,13,14,-.22,4), (-35,-42,19,11,.12,4.5),
        (-48,-24,11,21,.24,5), (-45,-13,14,14,.38,5.5),
        (-47,  4,12,20,-.18,5), (-45, 23,14,22,-.32,6),
        (-50, 37, 9,14,.12,3.5), (-39, 37,17,15,.21,5.3),
        (-29, 42,14,11,-.21,4), (-24, 32, 9,17,.32,4.8),
        ( 28,-34,16,14,.52,4), ( 43,-22,13,21,.53,5),
        ( 47, -9,11,19,.18,4), ( 50,  4, 9,12,.31,3),
        ( 28, 30,13,17,-.73,5.5), ( 43, 36,15,11,.42,4.2),
        ( 29, 42,18,10,-.14,3.8), ( 16, 41,10,10,.15,3)):
        u=x-a
        if abs(u)>=w:
            continue
        r=hypot(u/w,(z-c-k*u)/d)
        if r<1:
            rise=max(rise,h*(1-r**1.5))
    if rise<=0:
        return 0
    ripple=.35*sin(x*.44+z*.23)+.19*cos(z*.71-x*.29)
    return max(0,round(rise+min(1.,rise)*ripple))


def grove_eave190(t):
    """北亭。铜版第五幅自南望北，西柱内侧另有一干。挂落只按正面可辨段调疏密。"""
    # 旋转出枋时最后一根横木盖掉了东南柱头的一截。四根角柱齐止于枋下。
    t.set(6,88,6,'red_terracotta')
    for i in PAIR:
        # 原花心占掉了南向枋头。复出短枋，仍以原花心饰其端面。
        t.set(i*6,89,7,'stripped_spruce_log[axis=z]')
        t.set(i*6,89,8,'acacia_button[face=wall,facing=south]')
        for k in PAIR:
            # 双向枋头之间咬一块承木，上接角梁和瓦底。背面收法随方亭推拟。
            t.set(i*7,89,k*7,'stripped_spruce_log')
            t.set(i*7,91,k*7,'dark_oak_planks')
        # 双树之间能连续数四滴，留两侧柱旁长饰，不改其余三面。
        t.set(i*2,86,6,A)
        t.set(i*2,87,6,'spruce_trapdoor[half=top]')
    # 近直干落在西石肩外旧草坡，向西上方分枝，留出正中的仰视缝。
    t.col(-3,80,13,92,'oak_log')
    t.col(-3,93,13,98,'oak_wood')
    t.col(-4,89,13,92,'oak_wood')
    t.col(-4,92,12,95,'oak_wood')
    t.col(-5,95,12,96,'oak_wood')
    t.col(-3,94,14,96,'oak_wood')
    t.col(-3,96,15,99,'oak_wood')
    for u,h,v in ((-5,96,12),(-3,98,13),(-3,99,15)):
        for x in range(u-2,min(u+3,-1)):
            for z in range(v-2,v+3):
                for y in range(h-1,h+2):
                    if (x-u)**2+(z-v)**2+2*(y-h)**2<=5 and t.get(x,y,z) in (None,A):
                        t.set(x,y,z,'oak_leaves[persistent=true]')


def north_grove(b):
    """第五幅远景：阵北林中中式小亭和曲折土冈。小亭形制为推拟。"""
    s=Site(b,*P(939,364))
    b.land(*P(923,347),*P(955,376))
    def core(x,z):
        a=hypot(x*.88,z)
        return 68+max(0,round(min(12,(49-a)/3.1+min(a/16,1)*sin(x*.16)*sin(z*.12))))
    def level(x,z):
        return max(core(x,z),68+grove_foot(x,z))
    for x in range(-59,60):
        for z in range(-54,54):
            y=level(x,z)
            if y<=68: continue
            s.col(x,68,z,y-1,'dirt')
            s.set(x,y,z,'grass_block')
    for i in range(-4,5):
        for j in range(-4,5):
            x,z=i*12+round(3*sin(i+j)),j*11+round(2*cos(i-j))
            if hypot(x,z)<17 or (z>=0 and abs(x)<9): continue
            y=level(x,z)
            # 根脚随土脊上移。保持树位，抬坡处给枝下留出净空。
            h=max(7,8+(i*7-j*11)%7-(y-core(x,z)))
            s.col(x,y+1,z,y+h,'oak_log')
            for k in range(-2,4):
                s.disk(x,y+h+k,z,5-abs(k),'oak_leaves[persistent=true]')
    # 北门后直段接林丘，转折与高程为推拟。让中路连续半级登山。
    for j in range(10,63):
        x=round(2*sin((j-10)*pi/26))
        p=max(0,min(24,round((49-j)*2/3)))
        y=68+p//2
        for u in range(x-2,x+3):
            s.col(u,68,j,y-1 if y>68 else y,'dirt')
            s.col(u,y+1,j,y+4,A)
            s.set(u,y,j,G if abs(u-x)==2 else 'andesite')
            if p%2:s.set(u,y+1,j,'polished_diorite_slab' if abs(u-x)==2 else 'andesite_slab')
    t=s.at(0,0)
    # 长春园全图准底与三园地盘河道全图均见内外方线。保留台宽、柱距、
    # 两面踏步及原石脚。下坪只补四隅，低于坪面的土肩上铺一层承石。
    for y in (78,79):
        t.disk(0,y,0,10,'stone_bricks')
    for x in range(-10,11):
        for z in range(-10,11):
            if level(x,z)<80:
                t.set(x,79,z,'stone_bricks')
            t.set(x,80,z,G)
    # 山径上段两边收石。五格路中只改中间踏面的铺缝，保留原高程和站位。
    for j in range(11,31):
        x=round(2*sin((j-10)*pi/26))
        p=min(24,round((49-j)*2/3))
        h=68+p//2
        for k in PAIR:
            u=x+k*3
            if level(u,j)>h:s.col(u,h+1,j,level(u,j),A)
            s.col(u,h-1,j,h,'stone_bricks')
            if p%2:s.set(u,h+1,j,'stone_brick_slab')
        if j%4==0:
            for i in range(-1,2):
                s.set(x+i,h+(p%2),j,'smooth_stone_slab' if p%2 else 'smooth_stone')
    # 图上土冈遮住柱脚。原石坪上抬一格作台明，前后各两半级，不添门扇。
    for x in range(-7,8):
        for z in range(-7,8):
            c=max(abs(x),abs(z))
            t.set(x,81,z,Q if c==7 else K if c==6 else S if c==5 else G)
    for k in PAIR:
        t.box(-2,80,k*9,2,80,k*9,'polished_andesite')
        t.box(-2,81,k*8,2,81,k*8,'polished_diorite_slab')
        for i in PAIR:
            t.set(3*i,81,k*8,'chiseled_stone_bricks')
            t.set(3*i,81,k*9,'stone_brick_slab')
    # 第五幅树隙间只见正面柱列。四柱保留，柱头置短雀替，柱间做下垂连弧。
    for j in range(4):
        a=t.at(0,0,j)
        a.set(6,81,6,'chiseled_stone_bricks')
        a.set(6,82,6,J)
        a.col(6,83,6,88,'red_terracotta')
        a.set(6,89,6,D)
        a.box(-6,88,6,5,88,6,'stripped_dark_oak_log[axis='+('z' if j%2 else 'x')+']')
        a.box(-5,89,6,5,89,6,'red_terracotta')
        a.box(-6,90,6,6,90,6,D)
        for k in PAIR:
            a.set(k*4,87,6,'dark_oak_stairs[half=top,facing='+('west','north','east','south')[(j+(2 if k>0 else 0))%4]+']')
            a.set(k*6,89,7,'stripped_spruce_log[axis='+('x' if j%2 else 'z')+']')
            a.set(k*6,90,8,'spruce_slab[type=top]')
            a.set(k*5,90,7,'spruce_planks')
        for x in range(-5,6):
            if x%2:
                a.set(x,87,6,'acacia_fence')
                a.set(x,86,6,'dark_oak_fence')
                a.set(x,89,6,'stripped_spruce_log')
                a.set(x,88,7,'acacia_slab')
            else:
                if abs(x)==2:
                    a.set(x,87,6,'dark_oak_fence')
                    a.set(x,86,6,'spruce_fence')
                else:
                    a.set(x,87,6,'spruce_trapdoor[half=top]')
                a.set(x,88,7,'mangrove_slab[type=top]')
            if j%2==0 and abs(x)<2:continue
            post=abs(x) in (2,5)
            a.set(x,82,6,'stripped_dark_oak_log' if post else 'mangrove_fence')
            a.set(x,83,6,'dark_oak_planks' if post else 'spruce_slab')
            if post:a.set(x,84,6,'dark_oak_slab')
        for x in range(-8,9):
            a.set(x,90,8,'spruce_slab[type=top]' if x%2 else D)
    for x in range(-7,8):
        for z in range(-7,8):
            d=max(abs(x),abs(z))
            t.set(x,90,z,'stripped_spruce_log' if d in (2,5) else 'dark_oak_planks')
    for j in range(4):
        a=t.at(0,0,j)
        for z in range(1,10):
            y=(97,96,95,94,93,92,92,91,91)[z-1]
            for x in range(-z,z+1):
                e=abs(x)
                a.set(x,y,z,R if e%2 else 'nether_bricks')
                if e==z:
                    a.set(x,y+1,z,'brick_slab')
                if z>=8 and e>=z-1:
                    a.col(x,y+1,z,y+1+int(e==z),'bricks')
                if z==9 and e==z:
                    a.set(x,y+3,z,'brick_slab')
                if z==9 and e<z-1:
                    a.set(x,y,z,'nether_brick_slab' if e%2 else 'bricks')
                if 5<=z<=8 and e<z-1 and e%2==0:
                    a.set(x,y+1,z,'brick_slab')
                if z<=6:
                    a.set(x,y-1,z,R)
        # 瓦面中部有短横脊与一组反卷，树后不可见的背面照正面收束。
        a.set(0,94,4,'bricks')
        a.set(0,95,4,'brick_slab')
        for k in PAIR:
            a.set(2*k,94,4,'bricks')
            a.set(2*k,95,4,'brick_slab')
            a.set(k,94,4,'brick_stairs[facing='+('west','north','east','south')[(j+(2 if k>0 else 0))%4]+']')
            a.set(k*8,93,9,'brick_slab')
    # 从瓦顶到顶珠有收腰和一圈透空。小尺度以铜色托座和细颈表示。
    t.col(0,96,0,98,'bricks')
    t.set(0,99,0,'waxed_exposed_cut_copper')
    for j in range(4):
        a=t.at(0,0,j)
        a.set(0,98,1,'brick_slab')
        a.set(0,99,1,'waxed_exposed_cut_copper_slab[type=top]')
    t.col(0,101,0,102,'sandstone_wall')
    # 版五正面檐垂与瓦垄。小尺寸隔垄取样，顶珠下再露一道细颈和束环。
    t.set(0,100,0,'waxed_cut_copper')
    t.set(0,103,0,AU)
    t.set(0,104,0,'waxed_cut_copper_slab')
    light(t,0,0,90)
    # 图五中式小亭。前坡中央的回卷短脊有独立鼓起的一点，上方再收一线；
    # 宝珠下另见短领和两卷。只补朝阵的一面，不臆作文字题额。
    t.set(0,95,4,'bricks')
    t.set(0,96,4,'brick_slab')
    t.set(0,95,5,'polished_granite_slab')
    t.set(0,94,5,'bricks')
    for k in PAIR:
        f='west' if k>0 else 'east'
        t.set(k,94,5,'brick_stairs[facing='+f+']')
        t.set(2*k,94,5,'brick_slab')
        t.set(k,98,2,'brick_stairs[half=top,facing='+f+']')
        t.set(k,99,2,'brick_slab')
        t.set(k,100,0,'waxed_exposed_cut_copper_slab')
    t.set(0,98,2,'bricks')
    t.set(0,99,2,'brick_stairs[facing=north]')
    t.set(0,98,3,'brick_slab[type=top]')
    # 檐垂之上另有一排向下收尖的花心，短带不挡柱间。
    for x in range(-6,7,2):
        t.set(x,89,7,'acacia_button[face=wall,facing=south]')
    # 第五幅林亭南檐。瓦头与七个收尖花心之间，两行短格错开。
    # 上下半格一进一退，隔数垄取一个瓦当。柱头下另有窄长饰，与檐垂分开。
    for x in range(-7,8):
        if x%2:
            t.set(x,90,8,'spruce_stairs[half=top,facing=north]')
        else:
            t.set(x,90,8,'dark_oak_stairs[facing=north]')
            t.set(x,91,10,'acacia_button[face=wall,facing=south]')
    for k in PAIR:
        t.set(6*k,88,7,'acacia_stairs[half=top,facing=north]')
        t.set(6*k,87,7,'dark_oak_fence')
        # 西梢昂起回卷，东梢入树，借西梢取势。其余三面未见，留原构。
        t.set(9*k,94,9,'brick_stairs[facing='+('east' if k>0 else 'west')+']')
        t.set(9*k,93,10,'acacia_button[face=wall,facing=south]')
    # 正面有两株斜干叠在亭柱与瓦面之前。基脚被土坡挡住，
    # 以旧坡寻根，保留踏步、旧灯和中央仰视缝。树种、枝向均依画意。
    for k in PAIR:
        z=14 if k>0 else 13
        base=level(7*k,z)
        def limb(a,d):
            u,y,v=a
            w,Y1,h=d
            left,front=s.pos(k*u,v)
            right,back=s.pos(k*w,h)
            b.branch(left,y,front,right,Y1,back,'oak_log' if u==w and v==h else 'oak_wood')
        knots=((7,base+1,z),(7,84,z),(6,86-k,z),(6,89,z+1),(5 if k>0 else 6,91,z+1),(6,94,z+2),(7,97,z+2))
        for a,d in zip(knots,knots[1:]):
            limb(a,d)
        limb((6,89,z+1),(10,94,z+3))
        limb((6,94,z+2),(5,98,z+3))
        limb((7,84,z),(11,90+k,z+2))
        for u,y,v,h in ((10,94,z+3,3),(7,97,z+2,3),(5,98,z+3,2),(11,90+k,z+2,2)):
            for j in range(-h,h+1):
                for a in range(-h,h+1):
                    for d in range(-h,h+1):
                        if j*j+a*a+2*d*d>h*h+1 or u+j<4:continue
                        if s.get(k*(u+j),y+d,v+a) in (A,None):
                            s.set(k*(u+j),y+d,v+a,'oak_leaves[persistent=true]')
    grove_eave190(t)
    # 图79两处阵墙铁门同在腰部。第五幅与图47上，东沟桥在东门的北面。
    # 以图47阵墙南北两端作基准，东沟桥在距北墙约 0.21 阵长处。
    for k in PAIR:
        u=s.at(68*k,173,1 if k<0 else 3)
        u.box(-3,68,-10,3,68,-7,'birch_planks')
        for hand in PAIR:
            u.col(hand*3,61,-10,68,G)
            u.col(hand*3,69,-10,73,Q)
            u.set(hand*3,71,-10,C)
            for r in (-9,-8,-7):
                u.col(hand*3,69,r,71+(r<-7),'iron_bars')
                u.set(hand*3,73,r,'dark_oak_fence' if r<-7 else A)
    maze_bank_gate(s.at(-68,173,1),-1)
    maze_bank_gate(s.at(68,101,3),1)
    # 东铁门外落地后沿岸向北通桥。土石纹和宽度为推拟。
    for z in range(105,177):
        for x in (62,63):
            s.set(x,68,z,'andesite' if (x+z)%5==0 else 'coarse_dirt')
    s.box(64,68,170,64,68,176,G)
    # 第五幅近岸石驳断续露头。保留八格沟宽，干岸内削半级，沟面不挑石。
    for k in PAIR:
        x=64*k
        for z in range(72,240):
            if abs(z-(173 if k<0 else 101))<=4 or (k>0 and abs(z-173)<=4):
                continue
            grain=round(4*sin(z*.27)+3*cos(z*.63+k)+2*sin(z*.81+k))
            if grain<-4:continue
            u=(z+2*k+abs(grain))%5
            s.set(x,66,z,'andesite' if u<2 else 'tuff')
            s.set(x,67,z,('andesite','mossy_cobblestone','tuff','cobblestone','andesite')[u])
            if grain<0:continue
            if u==0:
                s.set(x,68,z,'cobblestone_slab')
            elif u<3:
                s.set(x,68,z,'andesite_stairs[facing='+('west' if k>0 else 'east')+']')
            else:
                s.set(x,68,z,'tuff' if u==3 else 'cobblestone')


def build(b):
    precinct(b)
    maze(b)
    north_grove(b)
    maze_return_walls(b)
    maze_north_partition147(b)
    xie(b)
    cage(b)
    cage_bank_close(b)
    xie_lines(b)
    fangwai(b)
    haiyan(b)
    yuan(b)
    waterworks(b)
    hill(b)
    from zones.west17 import apply as place_west_gate
    place_west_gate(b)
    from zones.summit18 import apply as place_summit
    place_summit(b)
    turning_hill(b)
    from zones.east19 import apply as place_eastern_gate
    place_eastern_gate(b)
    hill_facades(b)
    river(b)
    perspective(b)
    from zones.street20 import apply as build_street20
    build_street20(b)
    painted_finish(b)
    fangwai_and_luosi_stones(b)
    fanghe_side_channel(b)
    # 线法山门两侧绿篱。低顶上原来相隔一格的叶尖仍归于原丛。
    for z in (609,687):
        if b.get(4404,77,z) in (A,None) and b.get(4404,76,z)==L and b.get(4404,78,z)==L:
            b.set(4404,77,z,L)
    hill_crosswalls(b)
    west_foot_returns162(b)
    xie_north_rockeries(b)
    maze_east_head(b)
