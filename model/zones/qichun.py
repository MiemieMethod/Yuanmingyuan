"""绮春园。P() 只用于底图点位，柱网、间架、装修尺寸一律为格。"""
from math import pi, cos, sin, hypot
from random import Random

from voxel import P
from timber import hall, gallery, pavilion, wall, gate

RED = "stripped_mangrove_log"
INK = "dark_oak_planks"
STONE = "stone_bricks"
PALE = "smooth_stone"
GOLD = "gold_block"
GREEN = "dark_prismarine"
RIM = "polished_deepslate"
WHITE = "smooth_quartz"
WOOD = "spruce_planks"
DIR = ("south", "west", "north", "east")


def steps(pts):
    return zip(pts, pts[1:])


def land(b,u,v,U,V):
    b.land(*P(u,v),*P(U,V))


def path(b,*pts,w=5,mat="andesite"):
    # Rounded paving along a centreline, a contrasting one-block edge.
    r=w//2
    for p,q in steps(pts):
        x,z=P(*p)
        X,Z=P(*q)
        n=max(1,abs(X-x),abs(Z-z))
        ax,az=(1,0) if abs(X-x)<abs(Z-z) else (0,1)
        for i in range(n+1):
            a=x+round((X-x)*i/n)
            c=z+round((Z-z)*i/n)
            b.fill(a-ax*r,68,c-az*r,a+ax*r,68,c+az*r,mat)
            for j in (-r,r):
                b.set(a+ax*j,68,c+az*j,STONE)


def fence(b,*pts,c="white",h=5):
    for p,q in steps(pts):
        x,z=P(*p)
        wall(b,x,69,z,*P(*q),height=h,color=c)


def walk(b,*pts,w=5):
    for p,q in steps(pts):
        x,z=P(*p)
        gallery(b,x,69,z,*P(*q),width=w)


def door(b,u,v,f="s",w=13,style="garden"):
    x,z=P(u,v)
    gate(b,x,69,z,w=w,d=7,facing=f,style=style)


def ting(b,u,v,w=13,n=4):
    x,z=P(u,v)
    pavilion(b,x,69,z,w,sides=n)


def eye(b,name,u,v,y=69):
    x,z=P(u,v)
    if y==69:
        b.fill(x-1,68,z-1,x+1,68,z+1,PALE)
    b.mark(name,x,y,z)


def rock(b,u,v,r=5,h=8):
    x,z=P(u,v)
    rng=Random(x*731+z)
    for i in range(7):
        a=x+(rng.randint(-r,r) if i else 0)
        c=z+(rng.randint(-r,r) if i else 0)
        R=rng.randint(1,max(2,r//2))
        # 岸脚随石座往下收根，临水处一直落到池底，保留已有铺路。
        for dx in range(-R+1,R):
            for dz in range(-R+1,R):
                depth=max(abs(dx),abs(dz))
                if b.get(a+dx,68,c+dz) is None:
                    b.fill(a+dx,61+min(7,depth*4),c+dz,a+dx,68,c+dz,"tuff")
        for j in range(h if not i else rng.randint(2,h)):
            if j%3==2:
                a+=rng.randint(-1,1)
            k=max(0,R-j*R//h)
            b.fill(a-k,69+j,c-k,a+k,69+j,c+k,rng.choice(("tuff","andesite","cobblestone","mossy_cobblestone")))


def tree(b,u,v,t="cherry"):
    x,z=P(u,v)
    rng=Random(x*173+z)
    trunk="oak_log" if t=="maple" else t+"_log"
    crown="azalea_leaves[persistent=true]" if t=="maple" else t+"_leaves[persistent=true]"
    h=rng.randrange(7,12)
    b.fill(x,69,z,x,68+h,z,trunk)
    for i in range(6):
        a=x+rng.randrange(-4,5)
        c=z+rng.randrange(-4,5)
        y=69+h+rng.randrange(-3,3)
        b.branch(x,65+h,z,a,y,c,trunk)
        for dx in range(-3,4):
            for dz in range(-3,4):
                if dx*dx+dz*dz>rng.randrange(8,16):
                    continue
                k=2 if dx*dx+dz*dz<=5 else 1
                for dy in range(-1,k+1):
                    if not b.get(a+dx,y+dy,c+dz):
                        s=crown
                        if t=="maple" and dy>=0 and rng.random()<.45:
                            s=rng.choice(("red_wool","orange_wool","red_mushroom_block"))
                        b.set(a+dx,y+dy,c+dz,s)


def garden(b,*pts,t="cherry"):
    for p in pts:
        tree(b,*p,t=t)


def basin(b,x,y,z,a,c):
    # A fully contained, one block deep basin, with two collars of stone.
    b.fill(x-a,y-1,z-c,x+a,y,z+c,PALE)
    b.fill(x-a+1,y,z-c+1,x+a-1,y,z+c-1,"water[level=0]")


class Room:
    """u is across the bays, v points out of the main entrance."""
    def __init__(self,b,x,z,facing):
        self.b,self.x,self.z,self.k=b,x,z,"swne".index(facing)

    def pt(self,u,v):
        dx,dz=((u,v),(-v,u),(-u,-v),(v,-u))[self.k]
        return self.x+dx,self.z+dz

    def put(self,u,y,v,s):
        self.b.set(self.pt(u,v)[0],y,self.pt(u,v)[1],s)

    def fill(self,u,y,v,U,Y,V,s):
        a,c=self.pt(u,v)
        A,C=self.pt(U,V)
        self.b.fill(a,y,c,A,Y,C,s)

    def seat(self,u,y,v,k=2,t="spruce"):
        self.put(u,y,v,f"{t}_stairs[facing={DIR[(k+self.k)%4]}]")

    def couch(self,u,y,v,color):
        self.fill(u-2,y,v,u+2,y,v+2,INK)
        self.fill(u-2,y+1,v,u+2,y+1,v,RED)
        self.fill(u-2,y+1,v+1,u+2,y+1,v+2,color+"_carpet")
        self.put(u-1,y+1,v+1,"white_carpet")
        self.put(u+1,y+1,v+1,"white_carpet")

    def desk(self,u,y,v):
        self.fill(u-1,y,v,u+1,y,v,"dark_oak_slab[type=top]")
        self.put(u-1,y+1,v,"potted_bamboo")
        self.put(u+1,y+1,v,"lantern")
        self.seat(u,y,v-1)

    def screen(self,u,y,d):
        # 碧纱橱与板壁，留贯通门口。
        for k in (-1,1):
            self.fill(u,y,k*2,u,y+3,k*(d-1),"birch_trapdoor[half=bottom,open=true,facing="+DIR[(3+self.k)%4]+"]")
            self.fill(u,y,k*2,u,y+4,k*2,INK)
            self.fill(u,y,k*3,u,y,k*(d-1),WOOD)
        self.fill(u,y+4,1-d,u,y+4,d-1,INK)

    def figure(self,u,y,v,s=GOLD):
        self.fill(u-2,y,v-1,u+2,y,v+1,"chiseled_sandstone")
        self.fill(u-1,y+1,v-1,u+1,y+1,v+1,"red_nether_bricks")
        self.fill(u-1,y+2,v,u+1,y+3,v,s)
        self.fill(u,y+4,v,u,y+5,v,s)
        self.put(u,y+6,v,"lapis_block")
        self.put(u,y+2,v+1,s)
        for a in (-1,1):
            self.put(u+a,y+3,v+1,"cut_sandstone_slab")
            self.put(u+a,y+4,v,GOLD)
            self.put(u+a*2,y+1,v+1,"lantern")

    def arrange(self,kind,a,d,y,two=False):
        p,f=self.put,self.fill
        if not kind or a<5 or d<3:
            return
        left,right=3-a,a-(6 if two else 3)
        if kind in ("sleep","silk","winter","audience","library","theatre") and a>=11 and d>=5:
            self.screen(left//2,y,d)
            self.screen(-left//2,y,d)
        if kind in ("silk","sleep","winter","theatre"):
            col={"sleep":"light_blue","silk":"pink","winter":"red","theatre":"yellow"}[kind]
            self.couch(left,y,1-d,col)
            if kind=="winter":
                f(right-1,y,1-d,right+1,y,1-d,"bricks")
                p(right,y+1,1-d,"smoker")
                p(right,y+2,1-d,"flower_pot")
            elif kind=="theatre":
                self.couch(right,y,1-d,"green")
                for u in (-3,0,3):
                    self.seat(u,y,d-2,2,"dark_oak")
            else:
                self.desk(right,y,3-d)
                p(left,y,d-1,"barrel")
                p(left,y+1,d-1,"potted_azalea_bush")
            if kind=="silk":
                for u in (left-2,left+2):
                    f(u,y+1,1-d,u,y+4,1-d,"mangrove_fence")
                    f(u,y+1,3-d,u,y+4,3-d,"mangrove_fence")
                f(left-2,y+5,1-d,left+2,y+5,3-d,"crimson_slab")
        elif kind=="library":
            f(1-a,y,1-d,1-a,y+3,d-1,"bookshelf")
            f(2-a,y,1-d,-4,y+2,1-d,"bookshelf")
            self.desk(right,y,0)
            p(left,y,0,"lectern")
            p(left+1,y,d-1,"cartography_table")
        elif kind in ("temple","buddhas","river"):
            n=5 if kind=="buddhas" else 3 if kind=="temple" else 1
            for i in range(n):
                self.figure(round((i-(n-1)/2)*min(10,(2*a-5)/max(n-1,1))),y,3-d,
                            "waxed_oxidized_copper" if kind=="river" else GOLD)
            f(-3,y,6-d,3,y,6-d,INK)
            for u in (-3,3):
                p(u,y+1,6-d,"red_candle[candles=3,lit=true]")
            p(0,y+1,6-d,"flower_pot")
            if kind=="river":
                for side in (-1,1):
                    for j in range(d-2):
                        p(side*(a-2),y,j,"cyan_glazed_terracotta")
        elif kind=="audience":
            f(-3,y,1-d,3,y,4-d,INK)
            f(-3,y+1,1-d,3,y+4,1-d,"red_terracotta")
            for u in (-3,0,3):
                f(u,y+2,1-d,u,y+3,1-d,GOLD)
            for u in (-1,0,1):
                self.seat(u,y+1,2-d,2,"dark_oak")
            for u in (-4,4):
                f(u,y,2-d,u,y+1,2-d,GREEN)
                p(u,y+2,2-d,"lantern")
            f(-1,y,5-d,1,y,d-1,"red_carpet")
            if a>11:
                self.desk(left,y,1)
                self.couch(right,y,1-d,"yellow")
        elif kind in ("tea","banquet","view","music"):
            for u in ([left,right] if kind=="banquet" else [left]):
                self.desk(u,y,0)
                self.seat(u,y,1,0)
                p(u,y+1,0,"flower_pot")
            if kind!="banquet":
                f(right-1,y,1-d,right+1,y,1-d,WOOD)
                p(right,y+1,1-d,"potted_flowering_azalea_bush")
                if kind=="music":
                    f(right-1,y,1,right+1,y,1,"note_block")
                else:
                    self.seat(right,y,1,2,"bamboo")
        elif kind in ("store","recipes","medicine","guards"):
            f(1-a,y,1-d,1-a,y+1,0,"barrel")
            p(right,y,1-d,{"store":"crafting_table","recipes":"smoker",
                         "medicine":"brewing_stand","guards":"fletching_table"}[kind])
            if kind=="recipes":
                p(right-1,y,1-d,"furnace")
                p(right+1,y,1-d,"cauldron")
            if kind=="medicine":
                f(left,y,1-d,left+2,y,1-d,INK)
                for i,t in enumerate(("red_mushroom","fern","dandelion")):
                    p(left+i,y+1,1-d,"potted_"+t)
            elif kind=="guards":
                self.couch(right,y,0,"gray")
        if two:
            self.desk(left,y+9,0)

def house(b,u,v,w=25,d=13,n=5,kind="tea",*,f="s",roof="xie",style="garden",
          h=8,tile="gray",up=False,base=1,porch=False,openhall=False):
    x,z=P(u,v)
    a,c=w//2,d//2
    y=69+base
    if up:
        h=9
    hall(b,x,69,z,w,d,bays=n,levels=2 if up else 1,roof=roof,tile=tile,
         style=style,facing=f,base=base,h=h,overhang=3 if d>=13 else 2,interior=False)
    t=Room(b,x,z,f)
    # 配合木构库的前檐内退，敞厅撤去槛墙，寝殿后檐另出廊。
    front=min(3,(d-7)//2) if d>=11 and w>=11 and style!="service" else 0
    rear=2 if d>=17 and style in ("palace","garden","study") else 0
    spacing=max(1,min(n,2*a//3))
    if spacing%2==0:
        spacing-=1
    half=[round(2*a*i/(spacing+.27))-a for i in range(spacing//2+1)]
    cols=half+[-i for i in reversed(half)]
    if openhall:
        for v,inner in ((c,c-front),(-c,-c+rear)):
            if inner!=v:
                t.fill(-a+1,y,inner,a-1,y+h-4,inner,"air")
            for i in range(1-a,a):
                if i in cols:
                    continue
                t.fill(i,y,v,i,y+h-4,v,"air")
                if abs(i)>3:
                    t.put(i,y,v,"mangrove_fence")
            for i in cols:
                t.put(i,y+h-3,v,GREEN)
        for j in (-a,a):
            t.fill(j,y,1-c,j,y+h-4,c-1,"air")
            t.fill(j,y,1-c,j,y,c-1,"mangrove_fence")
        front=rear=0
    elif porch and not rear and not up:
        # 檐柱保留原位，将槛墙和窗扇一同内移。
        for i in range(1-a,a):
            p,q=t.pt(i,-c)
            for j in range(y,y+h-2):
                block=b.get(p,j,q)
                if block:
                    t.put(i,j,2-c,block)
            if i not in cols:
                t.fill(i,y,-c,i,y+h-4,-c,"air")
        rear=2
    if w>=23 and h>=8:
        for i in (cols[1],cols[-2]):
            if up and i>0:
                continue
            t.put(i,y+h-2,0,INK)
            t.put(i,y+h-3,0,"lantern[hanging=true]")
    cx,cz=t.pt(0,(rear-front)//2)
    Room(b,cx,cz,f).arrange(kind,a,c-(front+rear+1)//2,y,up)
    return t


def minor(b,u,v,w=17,d=9,kind="store",f="s",n=3):
    return house(b,u,v,w,d,n,kind,f=f,h=7,roof="gable",style="service")


def shrine(b,u,v,w=31,d=15,n=5,kind="temple",f="s",base=2,**opts):
    return house(b,u,v,w,d,n,kind,f=f,base=base,style="temple",
                 porch=True,h=11,**opts)


def tower(b,u,v,r=11,sides=4,closed=False):
    """Two eaves about a single tall space. Ribs follow the hips."""
    x,z=P(u,v)
    upper=89 if closed else 86
    normals=[(sin(2*i*pi/sides),cos(2*i*pi/sides)) for i in range(sides)]
    def polygon(a):
        R=a/cos(pi/sides)
        return [(round(R*sin((2*i+1)*pi/sides)),round(R*cos((2*i+1)*pi/sides))) for i in range(sides)]
    for a in range(-r-3,r+4):
        for c in range(-r-3,r+4):
            t=max(a*i+c*j for i,j in normals)
            if t<=r+1.35:
                b.set(x+a,69,z+c,PALE if t>r+1e-6 else "polished_andesite")
            for R,low,E in ((r+3,r-4,79),(r-1,0,upper)):
                if t>R+.34 or t<low-.5:
                    continue
                k=R-t
                tip=(hypot(a,c)-t)/(1/cos(pi/sides)-1)
                dy=round(.59*k+.87*k*k/R+max(0,tip-R+4)**1.18*.91)
                b.set(x+a,E+dy//2,z+c,"deepslate_tiles" if dy%2 else "deepslate_tile_slab")
                b.set(x+a,E+dy//2-1,z+c,RIM if dy else INK)
    for R,y,E in ((r,70,79),(r-4,70,upper)):
        corners=polygon(R)
        for i,(a,c) in enumerate(corners):
            A,C=corners[i-1]
            for Y,s in ((E-2,GREEN),(E-1,INK)):
                b.line(x+a,Y,z+c,x+A,Y,z+C,s)
            # 文殊亭下层外檐封槛设窗，阁内金柱通高。其余敞亭外圈置坐槛。
            if R==r and closed:
                for Y in range(y,77):
                    mat=PALE if Y<72 else "orange_stained_glass" if 73<=Y<=75 else RED
                    b.branch(x+a,Y,z+c,x+A,Y,z+C,mat)
                for f in (1,2):
                    p=x+round((a*f+A*(3-f))/3)
                    q=z+round((c*f+C*(3-f))/3)
                    b.fill(p,72,q,p,76,q,RED)
            elif R==r:
                b.line(x+a,y,z+c,x+A,y,z+C,"mangrove_fence")
            else:
                for Y in range(79,upper-1):
                    b.line(x+a,Y,z+c,x+A,Y,z+C,
                           "orange_stained_glass" if Y in (81,82) else RED)
            b.fill(x+a,y,z+c,x+a,E-3,z+c,RED)
            b.set(x+a,E-3,z+c,GREEN)
            if sides==4 and R>=6:
                for k in (1,2):
                    p=x+round((a*k+A*(3-k))/3)
                    q=z+round((c*k+C*(3-k))/3)
                    b.fill(p,y,q,p,E-3,q,RED)
                    b.set(p,y,q,PALE)
                    b.set(p,E-3,q,GOLD)
            if R==r and not closed:
                # 灯悬檐枋之下，避开角柱。
                b.set(x+(a+A)//2,76,z+(c+C)//2,"lantern[hanging=true]")
        # 封闭多边形的末段也会写入起点，柱础在整圈坐槛或墙身收口后安装。
        for a,c in corners:
            b.set(x+a,y,z+c,PALE)
    for j in (-1,1):
        b.fill(x-1,70,z+j*(r-5),x+1,75,z+j*r,"air")
        b.fill(x+j*r,70,z-1,x+j*(r-5),75,z+1,"air")
    top=upper+round(1.46*(r-1))//2
    # 雷公柱下接各垂脊，避免攒尖顶陡收时仅角接。
    b.fill(x,top-3,z,x,top-2,z,INK)
    b.fill(x,top,z,x,top+1,z,GOLD)
    b.set(x,top+2,z,"lightning_rod[facing=up]")


def bridge(b,u,v,U,V,w=7,rise=3,wood=False,covered=False,wet=True,treads=False):
    x,z=P(u,v)
    X,Z=P(U,V)
    assert x==X or z==Z
    n=max(abs(X-x),abs(Z-z))
    dx,dz=(X-x)//n,(Z-z)//n
    a=w//2
    def pt(i,j):
        return x+i*dx+j*dz,z+i*dz-j*dx
    if wet:
        b.water(*pt(5,-a-1),*pt(n-5,a+1))
    for p in (0,n):
        A,C=pt(p,-a)
        B,D=pt(p,a)
        b.land(min(A,B)-1,min(C,D)-1,max(A,B)+1,max(C,D)+1)
    piers={round(i*n/5) for i in range(6)} if covered else set(range(2,n,14))
    for i in range(n+1):
        m=min(i,n-i)
        y=68+min(rise,(m+1)//2)
        for j in range(-a,a+1):
            A,C=pt(i,j)
            if not wood:
                base=61 if m<4 else y-1-round(5*(1-2*m/n)**3)
                b.fill(A,base,C,A,y-1,C,STONE)
            elif abs(j)==a and (i in piers or i in (0,n)):
                b.fill(A,61,C,A,y-1,C,"stripped_spruce_log")
            b.set(A,y,C,WOOD if wood else PALE)
            if abs(j)==a:
                if m%6==0 or i in (0,n):
                    b.fill(A,61 if m<2 else y+1,C,A,y+2,C,RED if wood else "chiseled_stone_bricks")
                    b.set(A,y+3,C,"dark_oak_slab" if wood else "smooth_stone_slab")
                else:
                    b.set(A,y+1,C,"mangrove_fence" if wood else "andesite_wall")
    if treads:
        # 只替换栏间整级的顶层。两格进深消去一格高差，保持桥冠、桥下与栏板原高。
        # 木桥用同木材，石桥与寺北桥踏跺同色。步数依模型，非样图实测。
        assert not covered and rise and 4*rise<n
        for side,facing in ((1,"east" if dx else "south"),(-1,"west" if dx else "north")):
            for h in range(1,rise+1):
                i=(0 if side>0 else n)+side*(2*h-1)
                for j in range(1-a,a):
                    A,C=pt(i,j)
                    b.set(A,68+h,C,("spruce" if wood else "stone_brick")+"_stairs[facing="+facing+"]")
    if covered:
        # Flat timber deck, five equal bays.
        for i in range(n+1):
            for j in range(-a-2,a+3):
                A,C=pt(i,j)
                k=a+2-abs(j)
                if abs(j)==a:
                    b.set(A,75,C,INK)
                    if i in piers:
                        b.fill(A,69,C,A,74,C,RED)
                        b.set(A,74,C,GREEN)
                if k and k%2==0:
                    b.set(A,75+k//2,C,"dark_oak_log[axis="+("x" if dx else "z")+"]")
                b.set(A,76+k//2,C,RIM if j==0 else "deepslate_tiles" if k%2 else "deepslate_tile_slab")
            if i in piers:
                A,C=pt(i,-a)
                B,D=pt(i,a)
                b.fill(A,75,C,B,75,D,INK)


def dock(b,u,v,side="s",n=10):
    t=Room(b,*P(u,v),side)
    for j in range(n):
        t.fill(-3,68,j,3,68,j,WOOD)
        if j in (0,n-1) or j%6==0:
            for i in (-3,3):
                t.fill(i,61,j,i,69,j,"spruce_log")
                if j==n-1:
                    t.put(i,70,j,"lantern")
    b.water(*t.pt(-4,3),*t.pt(4,n))


def lake_landing(b,u,v,side="s",*,stone=False):
    """接湖面的登舟踏跺。踏面依次 69、68、67，尽端留三格平段。"""
    t=Room(b,*P(u,v),side)
    w=5 if stone else 3
    deck=PALE if stone else WOOD
    post=STONE if stone else "spruce_log"
    face=DIR[(t.k+2)%4]
    stair=("stone_brick_stairs" if stone else "spruce_stairs")+f"[facing={face}]"
    # 岸石与踏步的临水端不外伸，落脚点前第二格避开地坪自动外扩。
    b.water(*t.pt(-w-2,3),*t.pt(w+2,13))
    for j in range(10):
        h=68-(j>4)-(j>6)
        t.fill(1-w,h,j,w-1,h,j,stair if j in (4,6) else deck)
        if j in (4,6):
            t.fill(1-w,h-1,j,w-1,h-1,j,post if stone else WOOD)
        for s in (-1,1):
            # 两侧帮石逐层收低。木埠在换步处立桩，水下留空。
            a=s*w
            t.put(a,h,j,post if stone else WOOD)
            if stone:
                t.put(a,h+1,j,"smooth_stone_slab")
            if j in (0,3,6,9):
                t.fill(a,61,j,a,h+1,j,post)
                if stone:
                    t.put(a,h+1,j,"chiseled_stone_bricks")
                elif j==9:
                    t.put(a,h+2,j,"lantern")


def through(b,u,v,w=3,d=1):
    x,z=P(u,v)
    b.fill(x-w,69,z-d,x+w,72,z+d,"air")
    b.fill(x-w,68,z-d,x+w,68,z+d,PALE)


def lion(b,x,z):
    b.fill(x-1,71,z-1,x+1,72,z+1,"chiseled_stone_bricks")
    b.fill(x-1,73,z-1,x+1,73,z+1,PALE)
    b.fill(x,74,z-1,x,75,z+1,"andesite")
    for i in (-1,1):
        b.fill(x+i,74,z,x+i,75,z+1,PALE)
        b.set(x+i,76,z,"stone_brick_slab")
    b.fill(x,76,z,x,77,z+1,"chiseled_stone_bricks")
    b.set(x,76,z+2,"smooth_stone_slab[type=top]")


def move_screen(t,cols,old,new,beam,*,outer=False):
    """内外檐柱列之间移置整槽装修，柱础、额枋与屋架不动。"""
    for i in range(cols[0],cols[-1]+1):
        x,z=t.pt(i,old)
        for y in range(71,beam):
            if i not in cols or not outer:
                t.put(i,y,new,t.b.get(x,y,z) or "air")
            if i not in cols or not outer:
                t.put(i,y,old,"air")


def imperial_front(t):
    """样 086-1 道光二十年九月准样。柱内坐卧、抱柱栏杆和东梢间提装。"""
    # 提高顶格照明间。地皮至顶格一丈四尺三寸约九格，保留金柱和穿枋。
    for a in range(-19,20):
        for c in range(-8,9):
            x,z=t.pt(a,c)
            if t.b.get(x,80,z) in (None,"air"):
                s="birch_planks"
                if a in (-12,-5,5,12) or c in (-6,6):
                    s=INK
                elif c in (-5,5) or a in (-11,-6,6,11):
                    s="stripped_birch_log[axis=x]"
                t.put(a,80,c,s)
    # 西次间西缝两短段抱柱栏，原注四尺一寸高、三尺宽。
    for s in (-1,1):
        t.fill(-12,71,s*7,-12,71,s*8,INK)
        t.fill(-12,72,s*7,-12,72,s*8,"dark_oak_fence")
        t.fill(-12,73,s*7,-12,73,s*8,"dark_oak_slab")
    # 西山长床由北到南，进深四尺一寸。前后两隅各接一小床。
    t.fill(-19,71,-8,-17,71,8,INK)
    t.fill(-19,72,-8,-19,72,8,"mangrove_planks")
    t.fill(-18,72,-8,-17,72,8,"cyan_carpet")
    for v in (-8,6):
        t.fill(-16,71,v,-14,71,v+2,WOOD)
        t.fill(-16,72,v,-14,72,v+2,"green_carpet")
        t.fill(-18,72,v+1,-17,72,v+1,"white_carpet")
    # 三槽前檐床移入金柱内，靠背一侧朝窗，明间南北贯通。
    for a,lo,hi,col in ((-9,-11,-6,"yellow"),(9,6,11,"red"),(16,13,19,"light_blue")):
        t.fill(lo,71,6,hi,71,8,INK)
        t.fill(lo,72,8,hi,72,8,"mangrove_planks")
        t.fill(lo,72,6,hi,72,7,col+"_carpet")
        t.put(a,72,7,"white_carpet")
    # 东次间靠北的床罩，压脚在两端，向中部敞开。
    t.fill(6,71,-4,11,71,-2,INK)
    t.fill(6,72,-3,11,72,-2,"orange_carpet")
    for a in (6,11):
        t.fill(a,71,-4,a,76,-4,RED)
    t.fill(6,71,-4,11,72,-4,"mangrove_planks")
    t.fill(6,76,-4,11,76,-4,INK)
    t.fill(7,75,-4,10,75,-4,"dark_oak_slab[type=top]")
    # 移门在东梢间西缝，按北挪的记载留在前床以北，南北两板夹短床。
    t.fill(12,71,-8,12,77,8,INK)
    t.fill(12,72,-7,12,76,1,"birch_planks")
    t.fill(12,71,3,12,75,5,"air")
    # 西缝短床六尺四寸乘二尺五寸，板隔随床北让。两端仍让南侧门及北侧过道。
    for v in (-3,2):
        t.fill(13,71,v,14,75,v,WOOD)
        t.fill(13,73,v,14,74,v,"birch_planks")
    t.fill(13,71,-2,14,71,1,INK)
    t.fill(13,72,-2,14,72,1,"pink_carpet")
    # 后部提装。东边留出开口，卧具和提装细部仅按图形补配。
    t.fill(13,71,-5,19,76,-5,"birch_planks")
    t.fill(18,71,-5,19,74,-5,"air")
    t.fill(14,71,-8,17,71,-7,INK)
    t.fill(14,72,-8,17,72,-8,"mangrove_planks")
    t.fill(15,73,-8,16,74,-8,"birch_planks")
    t.put(14,72,-7,"flower_pot")
    t.put(17,72,-7,"lantern")
    # 东山留小玻璃窗。前廊东头题为添开廊门，保留接外廊的平台。
    t.fill(20,73,-1,20,75,1,"white_terracotta")
    t.fill(20,74,0,20,74,0,"glass")
    for c in (10,13):
        t.fill(20,71,c,20,76,c,RED)
    t.fill(20,76,10,20,76,13,INK)
    # 图87、图88的后檐圆光门。按净七格逐层收角，过门接穿堂。
    for h,w in enumerate((1,2,3,3,2,1)):
        for s in (-1,1):
            t.fill(4*s,71+h,-12,(w+1)*s,71+h,-12,INK)
        t.fill(-w,71+h,-12,w,71+h,-12,"air")
    for s in (-1,1):
        way="west" if s<0 else "east"
        for j in (0,1):
            a=s*(2+j)
            t.put(a,71+j,-12,"spruce_stairs[facing="+way+"]")
            t.put(a,76-j,-12,"spruce_stairs[half=top,facing="+way+"]")
        t.fill(4*s,73,-12,4*s,74,-12,"stripped_spruce_log")
    t.fill(-4,77,-12,4,77,-12,INK)
    # 退一格避外檐，抬高穿堂接口处的矮横木，与廊口净高一致。
    t.fill(-3,74,-13,3,74,-13,"air")
    t.fill(-3,75,-13,3,75,-13,"dark_oak_log[axis=x]")
    t.fill(-3,70,-12,3,70,-12,"stripped_dark_oak_log[axis=x]")
    # 084-7-1 记明间西缝碧纱橱八扇，两侧各一樘方窗。086-1 西缝仍见分扇。
    # 中留三格交通，每旁四扇。下裙板交替收边，纱上设楣，方窗各净二格。
    for j in (-1,1):
        t.fill(-5,71,2*j,-5,77,7*j,INK)
        t.fill(-5,73,6*j,-5,74,7*j,"white_stained_glass_pane")
        for k in range(2,6):
            t.put(-5,72,k*j,"mangrove_planks" if k%2 else WOOD)
            t.fill(-5,73,k*j,-5,75,k*j,"lime_stained_glass_pane")
            t.put(-5,76,k*j,"stripped_spruce_log" if k%2 else "dark_oak_log")
        t.fill(5,72,2*j,5,76,3*j,WOOD)
        t.fill(5,73,2*j,5,75,3*j,"lime_stained_glass_pane")
    t.fill(-5,76,-1,-5,76,1,"dark_oak_log[axis=z]")
    # 东梢间后部提装及方窗，东侧仍是入口。后床北仍按地盘保留小间。
    t.fill(14,72,-5,17,76,-5,INK)
    t.fill(15,73,-5,16,74,-5,"white_stained_glass_pane")
    t.fill(14,76,-8,17,76,-8,INK)
    for a in (14,17):
        t.fill(a,76,-8,a,76,-5,INK)
        t.fill(a,72,-8,a,75,-8,RED)
    # 前殿后檐外东梢北侧「炉坑」。只砌平口和封盖，不补造烟道。
    t.fill(15,68,-18,17,68,-16,STONE)
    t.put(16,68,-17,RIM)
    t.put(16,69,-17,"dark_oak_trapdoor[half=bottom,open=false]")
    # 图88东山廊口。内侧木扇敞开，避开前床。
    for v in (10,13):
        t.fill(19,71,v,19,75,v,INK)
        t.fill(18,71,v,18,75,v,"spruce_trapdoor[open=true,facing=north]")
    _fuchun_window_bays(t)


def _fuchun_window_bays(t):
    """图88 样086-1。前檐四槽退至金柱缝，后檐仍分内外两线。"""
    # 两梢间合扇，两次间靠明间一扇上支下摘。分料、铰点和启闭取景推拟。
    for lo,post,hi in ((-19,-16,-13),(-11,-9,-6),(6,8,11),(13,16,19)):
        t.fill(lo,77,9,hi,77,9,"stripped_dark_oak_log[axis=x]")
        for a,b in ((lo,post-1),(post+1,hi)):
            t.fill(a,74,9,b,74,9,"stripped_spruce_log[axis=x]")
            if a not in (-8,6):
                continue
            # 摘扇后可见邻床，横枨上两格留通风口，支起的格扇出挑不及檐柱。
            t.fill(a,73,9,b,73,9,"air")
            t.fill(a,75,9,b,76,9,"air")
            t.fill(a,76,9,b,76,11,"mangrove_trapdoor[half=top,facing=south,open=false]")
            for u in (a,b):
                t.put(u,76,10,"spruce_stairs[half=top,facing=north]")
        # 后檐外窗在檐柱缝，支摘窗类型据图87释文。两次间的内口另在金柱缝。
        t.fill(lo,71,-13,hi,72,-13,"mangrove_planks")
        t.fill(lo,73,-13,hi,75,-13,"white_stained_glass_pane")
        t.fill(lo,74,-13,hi,74,-13,"stripped_spruce_log[axis=x]")
        t.fill(lo,76,-13,hi,76,-13,"mangrove_fence")
        back=15 if post==16 else post
        t.fill(back,73,-13,back,76,-13,"mangrove_planks")
        t.fill(lo,77,-9,hi,77,-9,"stripped_dark_oak_log[axis=x]")
    # 图88西山封至后角，东山端墙中段留窄口。圆光门保持原状。
    for u in (-20,20):
        t.fill(u,71,-12,u,76,-10,"white_terracotta")
        t.fill(u,71,-12,u,71,-10,STONE)
        t.put(u,77,-12,"white_terracotta")
    t.fill(20,73,-11,20,75,-11,"white_stained_glass_pane")
    # 西次间近明间一扇向北启，东次间中段不画扇线。东梢北口紧靠山柱。
    for lo,hi in ((-7,-7),(7,9),(19,19)):
        t.fill(lo,71,-9,hi,75,-9,"air")
        t.fill(lo,76,-9,hi,76,-9,INK)
        for jamb in (lo-1,hi+1):
            if jamb!=20:
                t.fill(jamb,71,-9,jamb,76,-9,"stripped_spruce_log")
    t.fill(-8,71,-10,-8,75,-10,"spruce_trapdoor[open=true,facing=west]")
    # 两次间接梢间各有短框，东梢另有一道板隔，北抵窗梃，南到提装后侧。
    for u in (-12,12):
        for v in (-12,-10):
            t.fill(u,71,v,u,76,v,INK)
        t.fill(u,76,-11,u,76,-11,INK)
    t.fill(15,71,-12,15,75,-10,"birch_planks")
    t.fill(15,76,-12,15,76,-10,INK)
    t.fill(15,73,-9,15,76,-9,"mangrove_planks")
    t.fill(16,73,-9,16,75,-9,"white_stained_glass_pane")
    t.put(16,76,-9,"mangrove_fence")


def imperial_rear(t):
    """样 084-7-1 后殿及表九。中柱间槛窗前后设座，绕两端通行。"""
    t.fill(-2,71,0,2,77,0,INK)
    t.fill(-1,74,0,1,76,0,"white_stained_glass")
    t.fill(-2,73,0,2,73,0,"mangrove_planks")
    t.fill(-2,76,0,2,76,0,GREEN)
    for s in (-1,1):
        t.fill(-2,71,s,2,71,3*s,INK)
        t.fill(-2,72,s,2,72,3*s,"yellow_carpet")
        t.fill(-2,72,s,2,72,s,"mangrove_planks")
        t.fill(-1,73,s,1,73,s,"yellow_terracotta")
        for a in (-2,2):
            t.put(a,72,2*s,"dark_oak_slab")
            t.put(a,73,s,"chiseled_sandstone")
        # 次间中缝碧纱橱南北分隔，留近明间一口。南窗下设宝座床。
        t.fill(9*s,71,0,11*s,77,0,INK)
        t.fill(9*s,73,0,11*s,76,0,"lime_stained_glass")
        t.fill(6*s,77,0,11*s,77,0,INK)
        t.fill(6*s,71,8,11*s,71,10,INK)
        t.fill(6*s,72,8,11*s,72,9,"yellow_carpet")
        t.fill(6*s,72,10,11*s,72,10,"mangrove_planks")
        t.fill(8*s,73,10,9*s,74,10,"yellow_terracotta")
        for a in (6,11):
            t.fill(a*s,72,8,a*s,76,8,RED)
        t.fill(6*s,76,8,11*s,76,8,INK)
        t.fill(7*s,75,8,10*s,75,8,"dark_oak_slab[type=top]")
    # 东山墙前大镜，位置让开东梯。西梢为方门旁的假窗，保留近梯入口。
    t.fill(19,71,-9,19,74,-5,INK)
    t.fill(19,72,-8,19,73,-6,"waxed_weathered_copper")
    t.fill(18,71,-9,18,71,-5,"spruce_slab[type=top]")
    t.fill(-19,71,7,-13,76,7,WOOD)
    t.fill(-18,73,7,-16,74,7,"white_stained_glass")
    t.fill(-15,71,7,-14,74,7,"air")
    t.fill(-19,71,3,-18,71,6,INK)
    t.fill(-19,72,3,-18,72,6,"light_blue_carpet")
    # 西梢间后金柱下的宝座床受仙楼所限，留出登楼的转身处。
    t.couch(-16,71,-10,"red")
    t.couch(16,71,8,"light_blue")


def _fuchun_loft(t,s):
    # 图87梯段沿面阔，在梢间中缝北侧。两端都从靠次间的一侧起步。
    # 阁面仍在 Y75，楼梯间与南侧卧具以板墙隔开，另从次间入楼下。
    t.fill(s*13,75,-10,s*19,75,-3,WOOD)
    t.fill(s*13,76,-10,s*13,76,-3,"dark_oak_fence")
    t.fill(s*13,76,-3,s*16,76,-3,"dark_oak_fence")
    t.fill(s*13,71,0,s*19,77,0,INK)
    t.fill(s*14,72,0,s*18,76,0,"birch_planks")
    t.fill(s*13,71,-3,s*19,74,-3,WOOD)
    # 真、假门及方窗在本尺度以侧门、封板和明格区分。
    t.fill(s*14,71,-3,s*15,74,-3,INK)
    t.fill(s*17,72,-3,s*18,73,-3,"white_stained_glass")
    t.fill(s*12,71,-10,s*12,74,-3,INK)
    t.fill(s*12,71,-7,s*12,74,-6,"air")
    # 表九后进深，东西次间向梢间各有不同装修。西为碧纱橱方口，东为板墙。
    t.fill(s*12,72,-5,s*12,73,-4,"lime_stained_glass" if s<0 else "birch_planks")
    if s<0:
        t.fill(-12,72,-9,-12,73,-8,"lime_stained_glass")
        t.fill(-12,74,-7,-12,74,-6,"dark_oak_log[axis=z]")
    else:
        t.fill(12,72,-9,12,73,-8,"birch_planks")
    t.fill(s*12,71,-2,s*12,76,-1,"air")
    t.fill(s*12,77,-2,s*12,77,0,INK)
    up,down=("east","west") if s==1 else ("west","east")
    for j in range(5):
        x=s*(13+j)
        t.fill(x,71+j,-2,x,73+j,-1,"air")
        t.fill(x,71+j,-2,x,71+j,-1,"spruce_stairs[facing="+up+"]")
        if j:
            t.fill(x,70+j,-2,x,70+j,-1,"dark_oak_stairs[facing="+down+",half=top]")
    t.fill(18*s,75,-2,19*s,75,-1,WOOD)
    t.fill(19*s,71,-2,19*s,74,-1,INK)
    t.fill(s*12,71,0,s*12,77,10,INK)
    t.fill(s*12,71,4,s*12,75,5,"air")
    t.fill(s*12,72,2,s*12,74,3,"lime_stained_glass" if s<0 else "birch_planks")
    t.fill(s*12,72,7,s*12,75,9,"lime_stained_glass" if s<0 else "birch_planks")
    # 明间纵向四道飞罩，角牙留在头顶。两次间近中缝的碧纱橱留侧口。
    for v in (-1,1):
        t.fill(s*5,71,v,s*5,76,v*9,"air")
        t.fill(s*5,77,v,s*5,77,v*9,INK)
        t.fill(s*5,76,v,s*5,76,v*9,"spruce_slab[type=top]")
        for k in (1,9):
            t.put(s*5,75,v*k,"dark_oak_stairs[half=top,facing="+("south" if (v>0)==(k==9) else "north")+"]")
    t.fill(5*s,71,0,5*s,77,0,RED)
    t.fill(12*s,71,1,12*s,76,1,INK)


def _wenyue_rear(t):
    # 图86问月楼。北檐柱内也有廊，窗槛不与最外一列柱同线。
    # 东梢现用折梯让出后廊，留原先的两跑和层高。梯式、扇格推拟。
    cols=(-18,-11,-4,4,11,18)
    t.fill(15,70,-6,17,77,1,"air")
    t.fill(16,78,-4,16,78,1,WOOD)
    # 通式里临后墙的矮案及方凳会堵廊和梯口，不据此添加楼中陈设。
    t.fill(11,70,-6,13,71,-6,"air")
    t.put(12,70,-1,"air")
    for y in (70,79):
        for a,c in zip(cols,cols[1:]):
            t.fill(a+1,y,-7,c-1,y+5,-7,"air")
            t.fill(a+1,y,-5,c-1,y+5,-5,"air")
            if a!=-4:
                t.fill(a+1,y,-5,c-1,y,-5,STONE)
                t.fill(a+1,y+1,-5,c-1,y+1,-5,WOOD)
                t.fill(a+1,y+2,-5,c-1,y+4,-5,"white_stained_glass_pane")
                t.fill(a+1,y+5,-5,c-1,y+5,-5,"dark_oak_fence")
                for u in (a+3,c-3):
                    t.fill(u,y+2,-5,u,y+4,-5,"stripped_spruce_log")
            else:
                for u in (-3,3):
                    t.fill(u,y,-5,u,y+4,-5,"spruce_trapdoor[open=true,facing="+("west" if u>0 else "east")+"]")
                t.fill(-3,y+5,-5,3,y+5,-5,INK)
        t.fill(-18,y+6,-5,18,y+6,-5,"dark_oak_log[axis=x]")
        for u in cols:
            t.put(u,y,-5,PALE)
            t.fill(u,y+1,-5,u,y+5,-5,RED)
            t.fill(u,y+5,-7,u,y+5,-6,"stripped_spruce_log[axis=z]")
        for u in (-18,18):
            t.fill(u,y,-6,u,y+4,-6,"air")
    # 图86东接游廊。由既有东山窗格取南一格作梯前侧口，旁留明柱。
    t.fill(18,70,1,18,73,1,"air")
    t.put(18,74,1,"dark_oak_log[axis=z]")
    # 两跑之间的横踏面在后槛内，踏步下加倒梯板，二层口沿内侧设栏。
    t.fill(16,73,-4,17,73,-4,WOOD)
    for u,first,j,n,d in ((17,70,0,4,-1),(16,74,-3,5,1)):
        up,back=("south","north") if d>0 else ("north","south")
        for i in range(n):
            v,h=j+i*d,first+i
            t.fill(u,h+1,v,u,min(h+3,80),v,"air")
            t.put(u,h,v,"spruce_stairs[facing="+up+"]")
            if h>70:
                t.put(u,h-1,v,"dark_oak_stairs[half=top,facing="+back+"]")
    t.fill(15,79,-3,15,79,1,"dark_oak_fence")
    t.fill(17,79,-3,17,79,1,"dark_oak_fence")
    t.fill(15,79,-4,17,79,-4,"dark_oak_fence")


def _rear_partitions(t):
    # 图87、表九。梢间梯屏靠次间一头辟真口，方窗与假扇仍封。
    for s in (-1,1):
        t.fill(s*13,71,-3,s*13,73,-3,"air")
        t.put(s*13,71,-3,"spruce_slab")
        t.put(s*13,74,-3,"dark_oak_log[axis=x]")
        t.fill(s*14,71,-3,s*14,74,-3,"stripped_dark_oak_log")
        t.fill(s*15,72,-3,s*15,73,-3,"birch_planks")
        t.fill(s*16,71,-3,s*16,74,-3,"stripped_dark_oak_log")
    # 西梢中柱板墙上假方窗不凿通。东梢南窗床罩前另有一槽几腿罩。
    t.fill(-17,72,0,-16,73,0,"birch_planks")
    t.fill(-15,72,0,-15,74,0,INK)
    t.fill(-18,71,0,-15,71,0,"dark_oak_log[axis=x]")
    for a,c,v,h in ((14,18,6,76),(13,17,-8,74)):
        for u,i,f in ((a,1,"west"),(c,-1,"east")):
            t.fill(u,71,v,u,h-1,v,"stripped_dark_oak_log")
            t.put(u,71,v,INK)
            t.put(u+i,h-1,v,"dark_oak_stairs[half=top,facing="+f+"]")
        t.fill(a,h,v,c,h,v,"dark_oak_log[axis=x]")
    # 后金柱间为落地罩。东山镜及镜前踏板仍贴山墙。
    t.put(16,75,6,"dark_oak_slab[type=top]")
    for u in (13,17):
        t.fill(u,74,-8,u,74,-4,"dark_oak_log[axis=z]")


def royal_rooms(b):
    # 样 084-7-1、086-1。前殿明间交通，东梢间西缝门北挪。
    for rear,v in ((False,1027),(True,1014)):
        t=Room(b,*P(1020,v),"s")
        # 前殿两廊各六尺，中进深二丈八尺。后殿多一重内柱。
        c=11 if rear else 9
        a=15 if rear else 13
        cols=(-20,-12,-5,5,12,20)
        # 图2-2B-84只见前殿朝南、后殿朝北各一中阶。两小院从穿堂明间出入。
        # 奇数次间柱跨，负侧阶心取下整，须连两边垂带一并收去。
        for direction in (-1,1):
            for centre in (-9,8):
                t.fill(centre-2,69,(a+2)*direction,centre+2,70,(a+3)*direction,"air")
        move_screen(t,cols,2-a,-c,78 if rear else 77)
        move_screen(t,cols,a-3,c,78 if rear else 77)
        for j in (-1,1):
            t.fill(j*20,71,c+1,j*20,76,a-1,"air")
            t.fill(j*20,71,1-a,j*20,76,-c-1,"air")
            x=j*5
            t.fill(x,71,1-c,x,77,c-1,INK)
            t.fill(x,72,1-c,x,76,c-1,"birch_planks")
            for k in (1-c,0,c-1):
                t.fill(x,71,k,x,78,k,RED)
            t.fill(x,71,-1,x,75,1,"air")
            t.fill(x,73,-5,x,75,-3,"white_stained_glass")
            # 上悬楣子与隔扇，明间行走线保持通畅。
            t.fill(j*3,77,-5,j*3,78,4,GREEN)
            t.fill(x,77,1-c,x,77,c-1,"dark_oak_fence")
        for z in (-4,3):
            t.fill(-4,77,z,4,78,z,INK)
            t.put(0,76,z,"lantern[hanging=true]")
        t.fill(-1,71,1-c,1,71,c-1,"red_carpet")
        if not rear:
            imperial_front(t)
        else:
            imperial_rear(t)
            for j in (-1,1):
                _fuchun_loft(t,j)
    # 三间连廊与前后殿同标高，两侧槛窗，两端穿行。
    x,z=P(1020,1014)
    for k in range(16,39):
        b.fill(x-4,69,z+k,x+4,69,z+k,STONE)
        b.fill(x-4,70,z+k,x+4,70,z+k,WOOD)
        b.fill(x-2,71,z+k,x+2,75,z+k,"air")
        for j in (-4,4):
            b.fill(x+j,71,z+k,x+j,76,z+k,RED if k in (16,23,31,38) else "white_stained_glass_pane")
            b.set(x+j,71,z+k,"mangrove_planks")
            b.set(x+j,76,z+k,GREEN)
        if k in (16,23,31,38):
            b.fill(x-4,76,z+k,x+4,76,z+k,INK)
        if 25<=k<=29:
            for side in (-1,1):
                b.fill(x+4*side,71,z+k,x+4*side,74,z+k,"air")
                b.set(x+5*side,69,z+k,"stone_brick_stairs[facing="+("west" if side>0 else "east")+"]")
                b.set(x+4*side,70,z+k,"stone_brick_stairs[facing="+("west" if side>0 else "east")+"]")
        if k in (23,31):
            b.set(x,75,z+k,"lantern[hanging=true]")
    # 图87三间穿堂有二道落地罩。开间端部不再通片落玻璃。
    for k in (23,31):
        for s in (-1,1):
            b.fill(x+3*s,71,z+k,x+3*s,75,z+k,INK)
            b.fill(x+2*s,74,z+k,x+2*s,75,z+k,"dark_oak_fence")
            b.set(x+s,75,z+k,"dark_oak_stairs[half=top,facing="+("west" if s<0 else "east")+"]")
        b.fill(x-3,70,z+k,x+3,70,z+k,"stripped_dark_oak_log[axis=x]")
    for s in (-1,1):
        for k in (18,21,33,36):
            b.fill(x+4*s,72,z+k,x+4*s,75,z+k,"stripped_spruce_log")
        for k in (24,30):
            b.fill(x+4*s,71,z+k,x+4*s,75,z+k,INK)
            b.fill(x+3*s,71,z+k,x+3*s,74,z+k,
                   "spruce_trapdoor[open=true,facing="+("north" if k==24 else "south")+"]")
        b.fill(x+4*s,75,z+25,x+4*s,75,z+29,"spruce_slab[type=top]")
        # 旧廊的朝心挑头正落在两槽隔扇中央。两翼收至门梃，留通长门楣。
        b.set(x+3*s,73,z+27,"air")
        for k in (24,30):
            b.set(x+3*s,74,z+k,"dark_oak_stairs[half=top,facing="+("south" if k==24 else "north")+"]")
        # 图87 连廊次间双间框支摘窗。上、下两段用横枨分开，内外留细边。
        # 用同槛上两组小间窗表现支摘，扇数、分料推拟。
        for first in (17,32):
            for k in range(first,first+6):
                a=x+4*s
                if k in (18,21,33,36):
                    continue
                b.set(a,73,z+k,"stripped_spruce_log[axis=z]")
                b.set(a,75,z+k,"mangrove_fence")
        # 明间两槽隔扇均用收扇表达，不另压阶线。
        for k in (24,30):
            b.fill(x+4*s,72,z+k,x+4*s,74,z+k,"mangrove_planks")
            b.fill(x+5*s,71,z+k,x+5*s,74,z+k,
                   "spruce_trapdoor[open=true,facing="+("north" if k==24 else "south")+"]")
    # 图87后殿东梢南檐外小方框和两条接线，图86同处亦见方框。
    # 檐边短石颈和盖口推拟。无题签可定用途，不将前殿的炉坑题签移来。
    b.fill(x+15,68,z+17,x+17,68,z+19,STONE)
    b.set(x+16,68,z+17,PALE)
    b.set(x+16,68,z+18,RIM)
    b.set(x+16,69,z+18,"dark_oak_trapdoor[half=bottom,open=false,facing=north]")
    # 档案地盘名与文献所记易名有别，前殿不强挂单一匾面。


def _crescent_span(b,x,z):
    # 样097-2、100-3同见两岸张口，088-1东半为签所遮。按岸线收放，
    # 勿将桥面两侧的斜线作第二座桥。两头旧半级和中心纵断面不变。
    for d in (-10,10):
        b.land(x-6,z+d-1,x+6,z+d+1)
    for d in range(-10,11):
        v=z+d
        r=abs(d)
        a=max(2,min(5,r-1))
        m=10-r
        h=68+min(2,(m+1)//2)
        foot=61 if m<4 else h-1-round(5*(r/10)**3)
        b.fill(x-a,foot,v,x+a,h-1,v,STONE)
        b.fill(x-a,h,v,x+a,h,v,PALE)
        if r in (8,10):
            b.fill(x-a+1,h+1,v,x+a-1,h+1,v,"smooth_stone_slab")
        # 斜折接出翼墙，转角一格与下一段共边，桥栏不靠角点悬接。
        for k in (-1,1):
            u=x+a*k
            if r in (3,6,10):
                b.fill(u,foot if r==10 else h+1,v,u,h+2,v,"chiseled_stone_bricks")
                b.set(u,h+3,v,"smooth_stone_slab")
            else:
                b.set(u,h+1,v,"andesite_wall")
            if 4<=r<=6:
                b.set(u-k,h+1,v,"andesite_wall")


def royal_stream(b):
    # 总装地形另有一条概略支汊，干岸只压平墙内残沟，并向两侧收口。
    land(b,1001,1096,1049,1105)
    x,z=P(1025,1105)
    for i in range(-96,97):
        # 近桥平缓，两外端折向原有东、西支流。
        offset=max(0,(abs(i)-27))
        c=z-round(22*(offset/69)**1.45)
        b.water(x+i,c-5,x+i,c+5)
        for s in (-1,1):
            b.fill(x+i,62,c+s*6,x+i,68,c+s*6,STONE)
            b.set(x+i,68,c+s*6,PALE)
            if abs(i)>9 and abs(i)%8 in (2,3,4):
                b.set(x+i,66,c+s*6,"mossy_stone_bricks")
        # 修正干岸内原有中线铺装，桥面下方只留石券。
        if abs(i)<5:
            b.fill(x+i,66,c-5,x+i,69,c+5,"air")
    # 东西院墙穿河设券口；植树与卵石只放在堤岸背水侧。
    for i in (-64,64):
        c=z-round(22*((abs(i)-27)/69)**1.45)
        b.fill(x+i,66,c-5,x+i,70,c+5,"air")
        b.fill(x+i,71,c-6,x+i,71,c+6,STONE)
    _crescent_span(b,x,z)
    for s in (-1,1):
        for v in (1099,1109):
            tree(b,1025+s*8,v,"oak")
        for i in (13,27,43):
            c=z-round(22*(max(0,i-27)/69)**1.45)
            a=x+s*i
            b.fill(a,68,c+7,a+1,69,c+8,"andesite")
            b.set(a,70,c+7,"andesite_slab")


def east_lane(b,*corners,w=3):
    # 宫门东路。几处折角贴总墙，按施工格取点，仍用园内小径的收边。
    path(b,*[(64+x/4,288+z/4) for x,z in corners],w=w)


def side_entry(b,x,z,f="s",wide=1):
    # 小墙门，直过明间。门顶沿用院墙压瓦。
    t=Room(b,x,z,f)
    t.fill(-wide,69,0,wide,72,0,"air")
    t.fill(-wide,68,0,wide,68,0,PALE)
    for i in (-wide-1,wide+1):
        t.put(i,69,0,STONE)
        t.fill(i,70,0,i,72,0,"stripped_spruce_log")
    t.fill(-wide-1,73,0,wide+1,73,0,INK)


def _provision_openings(t,cols,pairs,v=3,rear=-3):
    # 小院及长房均不通向外河。后檐以槛和墙围合，光从院内引入。
    # 图83仅给间架，门窗分配依通路拟配。先收掉公共模板的当心门阶。
    for i in (-1,1):
        t.fill(-3,69,i*(abs(v)+2),3,69,i*(abs(v)+2),"air")
    _su_face(t,cols,rear,lights=())
    _su_face(t,cols,v,pairs)
    beam="dark_oak_log[axis="+("x" if t.k%2==0 else "z")+"]"
    for a,c in zip(cols,cols[1:]):
        if any(a<i<=j<c for i,j in pairs):
            continue
        t.fill(a+1,73,v,c-1,73,v,beam)
        if c-a>=5:
            t.fill((a+c)//2,71,v,(a+c)//2,72,v,WOOD)
    t.fill(cols[0],75,0,cols[-1],75,0,beam)


def provision_room(b,x,z,f,n,w):
    t=minor(b,64+x/4,288+z/4,w,7,None,f,n)
    cols={15:(-7,-3,3,7),25:(-12,-7,-3,3,7,12)}[w]
    _provision_openings(t,cols,((-1,1),))
    return t


def _supply_north(b,x,z,n):
    # 样100-3两院北屋正背各有一道细分的长条，与两厢画法不同。
    # 五间、三间分别收进两格，在檐柱与槛窗间留前后连续通路。
    cols=(-14,-9,-3,3,9,14) if n==5 else (-11,-4,4,11)
    a=cols[-1]
    t=minor(b,64+x/4,288+z/4,2*a+1,11,None,"s",n)
    for v in (-5,5):
        t.fill(-a-1,69,v+(-2 if v<0 else 2),a+1,69,v+(-2 if v<0 else 2),"air")
        t.fill(-a,70,v,-a,74,v,"stripped_spruce_log")
        t.fill(a,70,v,a,74,v,"stripped_spruce_log")
        t.fill(-a,70,4*v//5,a,74,4*v//5,"air")
        for lo,hi in zip(cols,cols[1:]):
            t.fill(lo+1,70,v,hi-1,74,v,"air")
        for u in cols:
            t.fill(u,74,v,u,74,0,"dark_oak_log[axis=z]")
    # 离墙近，不在后檐另开门，廊头各通往前院。
    _provision_openings(t,cols,((-1,1),))
    # 三格进深处的门窗在内檐，默认门前台阶恰落在廊下。两面补足同高铺地。
    for v in (-5,5):
        t.fill(-a,69,v,a,69,v,STONE)
    t.fill(-2,69,7,2,69,7,"stone_brick_stairs[facing=north]")
    for j in (-1,1):
        v=3*j
        for u in cols:
            t.put(u,70,v,PALE)
            t.fill(u,71,v,u,74,v,"stripped_spruce_log")
        t.fill(-a,74,v,a,74,v,"dark_oak_log[axis=x]")
    for u in (cols[1],cols[-2]):
        t.fill(u,70,-2,u,73,-2,"stripped_spruce_log")
        t.fill(u,74,-2,u,74,3,"dark_oak_log[axis=z]")
    if n==5:
        # 案面与器架贴两山。未见交接柜、灶眼和售卖窗口，保留中间的净空。
        for u in (-13,13):
            for v in (-2,1):
                t.fill(u,70,v,u,73,v,"stripped_spruce_log")
            for h in (70,72):
                t.fill(u,h,-1,u,h,0,"spruce_slab[type=top]")
                t.put(u,h+1,-1,"flower_pot")
        t.fill(5,70,-2,8,70,-2,"polished_andesite")
        t.put(6,71,-2,"cauldron")
        t.put(8,71,-2,"flower_pot")
        t.put(11,70,1,"barrel")
        kitchen_range(t,-6,True)
    else:
        t.fill(-10,70,-2,-5,70,-2,INK)
        for i in (-9,-6):
            t.put(i,71,-2,"flower_pot")
        t.put(-9,70,1,"cauldron")
        kitchen_range(t,7,False)
    t.put(0,74,0,"lantern[hanging=true]")
    return t


def kitchen_range(t,u,n):
    # 靠后檐的冷灶、案台与器皿。口向室内。无火，无流动水。
    face=DIR[t.k]
    t.fill(u-2,70,-2,u+2,70,-2,"bricks")
    for i in (-1,1):
        t.put(u+i,70,-2,"furnace[facing="+face+"]")
        t.put(u+i,71,-2,"cauldron" if i<0 else "flower_pot")
    t.put(u,71,-2,"cut_sandstone_slab")
    if n:
        t.fill(u-2,73,-2,u+2,73,-2,"brick_slab[type=top]")
        for i in (-2,2):
            t.fill(u+i,71,-2,u+i,72,-2,"bricks")
        t.fill(u-1,74,-2,u+1,74,-2,"bricks")


def _kitchen_end(b):
    # 样100-3东尽头五间前后两条细分，取和茶院北房相同的读法。
    # 西檐向长院，东廊在夹墙内，不能穿到茶院。北山西柱接短隔。
    x,z=4081,3406
    t=minor(b,64+x/4,288+z/4,25,11,None,"w",5)
    cols=(-12,-7,-3,3,7,12)
    for j in (-1,1):
        t.fill(-3,69,7*j,3,69,7*j,"air" if j>0 else STONE)
        t.fill(-12,70,4*j,12,74,5*j,"air")
        t.fill(-12,69,5*j,12,69,5*j,STONE)
        t.fill(-12,74,5*j,12,74,5*j,"dark_oak_log[axis=z]")
        for a in cols:
            for v in (3*j,5*j):
                t.put(a,70,v,"andesite")
                t.fill(a,71,v,a,73,v,"stripped_spruce_log")
            t.fill(a,74,j*3,a,74,j*5,"dark_oak_log[axis=x]")
    _provision_openings(t,cols,((-1,1),))
    for v in (3,-3):
        t.fill(-12,74,v,12,74,v,"dark_oak_log[axis=z]")
    t.fill(-1,74,3,1,74,3,"white_stained_glass_pane")
    # 内檐装修和靠墙用具保留，廊下收齐明间台明，院阶退到檐外。
    for j in (-1,1):
        t.fill(-3,69,5*j,3,69,5*j,STONE)
        t.fill(6*j,70,-2,11*j,70,-2,WOOD)
        t.fill(8*j,71,-2,11*j,71,-2,"barrel")
        t.fill(9*j,70,1,11*j,70,1,"hay_block")
        t.put(5*j,70,-2,"cauldron")
    t.fill(-1,69,7,1,69,7,"stone_brick_stairs[facing=east]")
    t.put(0,74,0,"lantern[hanging=true]")


def pantry_rows(b):
    # 样100-3。每排十五间，第八间东界分四局和膳房。西段第六间单出一格。
    # 旧通脊的加宽明间在分隔墙西侧，改按两排等距柱列，保持原有南北中心。
    for front,z in (("s",3396),("n",3416)):
        t=minor(b,64+4027/4,288+z/4,91,7,None,front,15)
        sign=1 if front=="s" else -1
        # 以同一柱线收两排。木构默认的内侧柱缝在这里会偏一格，连梁一起复位。
        cols=tuple(range(-45,46,6))
        for j in (-3,3):
            t.fill(-45,74,j,45,74,j,WOOD)
            t.fill(-45,75,j,45,75,j,"dark_oak_log[axis=x]")
            for i in cols:
                t.put(i,70,j,"andesite")
                t.fill(i,71,j,i,74,j,"stripped_spruce_log")
        for i in (-16,-10,-4,4,10,16):
            for j in (-2,-1,1,2):
                t.put(i,75,j,"air")
        for i in cols:
            t.fill(i,75,-3,i,75,3,"dark_oak_log[axis=z]")
        doors=(-36,-12,12,36)
        # 膳房东段各留一整间可收扇的大口，方便长案前通过。门洞宽度属推拟。
        _provision_openings(t,cols,tuple((a-2,a+2) if a*sign==36 else (a-1,a+1) for a in doors))
        for a in doors:
            east_lane(b,(4027+a,3406),(4027+a,z+sign*5))
            t.put(a,74,0,"lantern[hanging=true]")
        # 实隔止于两排屋身。两段内部分别留三格过道，灶架不占分界。
        t.fill(3*sign,70,-2,3*sign,74,2,"spruce_planks")
        for absolute in (-21,21):
            i=absolute*sign
            t.fill(i,73,-2,i,73,2,"dark_oak_log[axis=z]")
            for v in (-2,2):
                t.fill(i,70,v,i,74,v,"stripped_spruce_log")
                t.put(i,72,v,"birch_trapdoor[open=true,facing="+DIR[(t.k+1)%4]+"]")
        # 四局分案收存，南北檐案具错置，西门至夹墙间的过道不占用。
        for a in (-42,-26,-18,-6):
            k=a*sign
            t.fill(k-1,70,-2,k+1,70,-2,WOOD)
            t.put(k-1,71,-2,"barrel" if a in (-42,-18) else "flower_pot")
            t.put(k+1,71,-2,"lantern" if a==-26 else "spruce_slab")
        if front=="s":
            t.fill(-34,70,-2,-30,70,-2,"dark_oak_slab[type=top]")
            t.put(-32,71,-2,"flower_pot")
            t.seat(-31,70,-1)
            t.fill(-2,70,-2,2,71,-2,"barrel")
        else:
            t.fill(30,70,-2,34,70,-2,"stripped_oak_wood")
            t.fill(30,71,-2,34,71,-2,"gray_carpet")
            t.put(32,71,-2,"white_carpet")
            t.put(0,70,-2,"crafting_table")
        # 膳房分设砖灶、冷案、缸和木架。
        for a in (9,29):
            kitchen_range(t,sign*a,front=="s")
        for a in (17,40):
            k=sign*a
            t.fill(k-2,70,-2,k+2,70,-2,"stripped_oak_wood")
            t.put(k+1,71,-2,"flower_pot")
            t.put(k-1,71,-2,"spruce_slab")
            t.put(k+2,70,-1,"cauldron" if a==40 else "barrel")
    # 西门框下进院先遇影壁。画样北排西数第六间的外挑与门同宽，旧檐下是土路，
    # 以一间有台明的浅抱檐表示。后面三段短墙只隔后檐小空地，不另加房数。
    b.fill(4012,69,3400,4018,69,3402,STONE)
    b.fill(4013,69,3403,4017,69,3403,"stone_brick_stairs[facing=north]")
    for a in (4012,4018):
        b.set(a,69,3402,PALE)
        b.fill(a,70,3402,a,73,3402,"stripped_spruce_log")
        b.fill(a,74,3399,a,74,3402,"spruce_log[axis=z]")
        b.fill(a,70,3400,a,70,3401,"dark_oak_slab")
    b.fill(4012,74,3402,4018,74,3402,"dark_oak_log[axis=x]")
    b.fill(4011,75,3401,4019,75,3402,"deepslate_tiles")
    b.fill(4011,75,3403,4019,75,3403,"deepslate_tile_slab")
    b.fill(4011,76,3400,4019,76,3401,"deepslate_tile_slab")
    b.fill(4012,74,3401,4018,74,3401,"dark_oak_log[axis=x]")
    b.set(4015,73,3401,"lantern[hanging=true]")
    # 南排背后三隔，西起第五、八、十一间东缝。中隔与长院界墙同轴。
    for x in (4012,4030,4048):
        wall(b,x,69,3420,x,3423,height=4)
    wall(b,4076,69,3389,4076,3394,height=5)
    # 长院入口内收有短进深，影壁南北都可绕行。
    for z in (3402,3410):
        b.fill(3972,69,z,3975,69,z,PALE)
        b.fill(3972,70,z,3975,72,z,"white_terracotta")
        for x in (3972,3975):
            b.fill(x,70,z,x,73,z,"stripped_spruce_log")
        b.fill(3972,73,z,3975,73,z,"dark_oak_log[axis=x]")
    b.fill(3975,73,3402,3975,73,3410,"dark_oak_log[axis=z]")
    b.fill(3971,74,3401,3976,74,3411,"deepslate_tiles")
    for x in (3971,3976):
        b.fill(x,74,3401,x,74,3411,"deepslate_tile_slab")
    b.fill(3973,75,3401,3974,75,3411,"deepslate_tile_slab")
    b.set(3975,72,3406,"lantern[hanging=true]")
    wall(b,3979,69,3402,3979,3410,height=4)
    b.fill(3979,69,3402,3979,69,3410,"chiseled_stone_bricks")
    b.fill(3979,72,3403,3979,72,3409,"polished_andesite")
    wall(b,4030,69,3400,4030,3412,height=5)
    side_entry(b,4030,3406,"e")
    for j in (3401,3411):
        east_lane(b,(3976,3406),(3976,j),(3984,j),(3984,3406))
        # 绕行线在长房台明外一格，穿过壁后转回正中。
        b.fill(3981,68,j,3985,68,j,"andesite")
    east_lane(b,(3984,3406),(4076,3406))
    _kitchen_end(b)


def supply_court(b,x,z,span,n):
    # 样100-3东段两个三合院，正房自西向东五、三间，左右小厢各三间。
    # 样088-1只题茶房。分工、朝向、家具和屏墙的高度均按用途推拟。
    rear=z-17
    front=z+17
    for j in (rear,front):
        wall(b,x-span,69,j,x+span,j,height=5)
    wall(b,x+span,69,rear,x+span,front,height=5)
    side_entry(b,x,front)
    east=x+(5 if n==5 else 4)
    wall(b,east,69,front+1,east,front+4,height=4)
    wall(b,x-3,69,front+4,east,front+4,height=4)
    east_lane(b,(x-6,front+7),(x-6,front+2),(x,front+2),(x,z-6))
    _supply_north(b,x,z-10,n)
    for s in (-1,1):
        a=x+s*(span-7)
        room=provision_room(b,a,z+4,"e" if s<0 else "w",3,15)
        east_lane(b,(x,z+4),(a-s*5,z+4))
        if s<0:
            room.fill(-6,70,-2,-3,71,-2,"barrel")
            room.fill(2,70,-2,6,70,-2,"stripped_oak_wood")
            room.put(4,71,-2,"flower_pot")
            room.put(6,71,-2,"lantern")
            room.put(-5,70,2,"cauldron" if n==5 else "composter")
        else:
            room.desk(-4,70,-1)
            room.fill(3,70,-2,6,70,-1,WOOD)
            room.fill(3,71,-2,6,71,-1,"brown_carpet" if n==5 else "green_carpet")
            room.seat(-4,70,1,0)
        room.put(0,74,0,"lantern[hanging=true]")


def _east_return_house(b):
    # 样100-3与088-1均在栅外值房南、总墙内折处另画三间，未题用途。
    # 两排近齐，直房在墙西，横房在墙东山脚。明间向南，借西山墙下的空地接内路。
    x,z=3996,3332
    hall(b,x,69,z,13,7,bays=3,h=7,base=1,style="service",
         roof="gable",overhang=2,interior=False)
    t=Room(b,x,z,"s")
    cols=(-6,-2,2,6)
    _su_face(t,cols,-3,lights=())
    _su_face(t,cols,3,((-1,1),))
    for a in cols:
        t.fill(a,74,-3,a,74,3,"dark_oak_log[axis=z]")
    for a in (-4,4):
        t.fill(a,71,3,a,72,3,"stripped_spruce_log")
        t.fill(a-1,70,4,a+1,70,4,"spruce_slab")
    t.fill(-2,74,0,2,74,0,"dark_oak_log[axis=x]")
    t.put(0,73,0,"lantern[hanging=true]")
    t.fill(-2,68,5,2,68,6,STONE)
    t.fill(-1,68,7,1,68,8,"andesite")
    # 山脚横路在墙东收口。短阶与散水按地势推拟，转角不凿墙门。
    b.fill(3985,68,3322,3986,68,3339,"andesite")
    b.fill(3985,68,3339,3994,68,3340,"andesite")
    b.fill(3985,69,3322,3986,69,3322,"stone_brick_stairs[facing=north]")
    # 顺宫内角门到山脚的原路线，从北边踅上约两格土脊再下。石踏方向从高。
    b.fill(3985,68,3301,3986,68,3305,"coarse_dirt")
    b.fill(3985,68,3306,3986,68,3321,"dirt")
    b.fill(3985,69,3305,3986,69,3305,"stone_brick_stairs[facing=south]")
    b.fill(3985,69,3306,3986,69,3321,"packed_mud")
    b.fill(3985,70,3308,3986,70,3308,"stone_brick_stairs[facing=south]")
    b.fill(3985,70,3309,3986,70,3309,"coarse_dirt")
    b.fill(3985,70,3310,3986,70,3310,"stone_brick_stairs[facing=north]")


def _court_side_bays(b,x,z,face,half,depth):
    # 样100-3角上的短格，只表示分间。借背墙搭单坡短檐，不给炉、井或坐具。
    t=Room(b,x,z,face)
    beam="x" if face=="s" else "z"
    tie="z" if face=="s" else "x"
    t.fill(-half,68,1,half,68,depth,STONE)
    t.fill(1-half,68,1,half-1,68,depth-1,"andesite")
    for a in (-half,0,half):
        for v in (1,depth):
            t.put(a,69,v,PALE)
            t.fill(a,70,v,a,72,v,"stripped_spruce_log")
        t.fill(a,73,1,a,73,depth,f"dark_oak_log[axis={tie}]")
        if a:
            t.fill(a,69,2,a,69,depth-1,STONE)
            t.fill(a,70,2,a,72,depth-1,"white_terracotta")
            t.fill(a,72,depth-1,a,72,depth-1,WOOD)
    for v in (1,depth):
        t.fill(-half,73,v,half,73,v,f"dark_oak_log[axis={beam}]")
    # 后高前低，每两格收半格。尽头封护，前檐外挑一格。
    for v in range(depth+2):
        rise=(depth+1-v)//2
        y=74+rise//2
        if y>74:
            t.fill(-half,74,v,half,y-1,v,WOOD)
        tile="deepslate_tiles" if rise%2 else "deepslate_tile_slab"
        t.fill(-half,y,v,half,y,v,tile)
    for a in (-half+1,half-1):
        t.put(a,72,depth,"spruce_slab[type=top]")


def _service_corners(b):
    # 样100-3，茶房东墙外两组与北墙、西墙交角处的一组。墙脚不穿门。
    _east_palisade_rooms(b)
    _court_side_bays(b,3977,3389,"s",4,4)
    # 西北角向长房后檐留一个敞口，柱下齐平，不在后墙凿洞。
    b.fill(3981,69,3391,3981,72,3392,"air")
    wall(b,4197,69,3375,4204,3375,height=5)
    _court_side_bays(b,4200,3375,"s",4,5)
    _court_side_bays(b,4196,3394,"e",5,7)
    # 西门堂内原隔两格草皮，补齐至绕影壁的纵路。
    b.fill(3973,68,3405,3975,68,3407,STONE)
    b.fill(3973,68,3406,3975,68,3406,"andesite")
    # 北房东山收至北墙。三处贴线小格按同图墙门读，前两处通，第三处扇合。
    # 不开膳房与茶房的跨院捷径。窄夹道只做小门，东屋北廊照旧。
    for x in (4072,4076,4088):
        b.fill(x,68,3390,x,68,3392,PALE)
        b.fill(x,69,3390,x,71,3392,"stripped_spruce_log")
        b.fill(x,72,3390,x,72,3392,"dark_oak_log[axis=z]")
        b.fill(x,73,3390,x,73,3392,"deepslate_tiles")
        b.fill(x,74,3390,x,74,3392,"deepslate_tile_slab")
        b.fill(x,69,3391,x,71,3391,INK if x==4088 else "air")
    b.fill(4071,68,3391,4077,68,3391,PALE)
    b.set(4077,69,3392,"stone_brick_stairs[facing=south]")
    # 西小院门前的折壁横段墨线中断，不能凭这一点开门。东院的横段更短。
    for x,j,d in ((4116,3415,5),(4170,3409,4)):
        b.fill(x-3,69,j+4,x+d,69,j+4,"polished_andesite")
        for i in (x-3,x+d):
            b.fill(i,70,j+4,i,71,j+4,STONE)
        b.fill(x+d,69,j+1,x+d,69,j+3,"polished_andesite")
        b.fill(x-1,73,j,x+1,73,j,"dark_oak_log[axis=x]")
        for side in (-1,1):
            b.fill(x-2,73,j+side,x+2,73,j+side,"deepslate_tile_slab")
        b.fill(x-2,74,j,x+2,74,j,"deepslate_tile_slab")
    _east_return_house(b)
    _outer_west_enclave(b)


def palace_supplies(b):
    # 在总墙南与外河北之间收合。外河由西南折向东北，两座小院随岸北让。
    # 不改外墙、河槽和桥位。原丁字横路向东直冲墙身，出木栅后沿外侧转南。
    east_lane(b,(3930,3376),(3930,3394),(3944,3406),(3972,3406),w=5)
    east_lane(b,(3965,3406),(3965,3427),(4089,3427),(4096,3422),
              (4118,3422),(4126,3420),(4135,3417),(4154,3416),(4164,3416))
    wall(b,3972,69,3389,4088,3389,height=5)
    wall(b,3972,69,3423,4088,3423,height=5)
    wall(b,3972,69,3389,3972,3423,height=5)
    side_entry(b,3972,3406,"e",2)
    wall(b,4088,69,3381,4088,3423,height=5)
    wall(b,4144,69,3375,4144,3381,height=5)
    pantry_rows(b)
    supply_court(b,4116,3398,28,5)
    supply_court(b,4170,3392,26,3)
    _service_corners(b)



def _mirror_door(b,x):
    # 样100-3南岸榭左右各有一墙门。依墙转瓦，扇向山侧打开，不另起门殿。
    z=3271
    side_entry(b,x,z)
    b.fill(x-1,68,z,x+1,68,z,PALE)
    for k in (-1,1):
        b.set(x+2*k,69,z+1,"chiseled_stone_bricks")
        b.fill(x+2*k,70,z+1,x+2*k,72,z+1,INK)
        b.fill(x+2*k,70,z+2,x+2*k,72,z+2,
               "spruce_trapdoor[open=true,facing="+("east" if k<0 else "west")+"]")
        b.set(x+2*k,73,z-1,"dark_oak_stairs[half=top,facing=south]")
    b.fill(x-2,73,z+1,x+2,73,z+1,"dark_oak_log[axis=x]")
    for k in (-1,1):
        b.fill(x-3,74,z+k,x+3,74,z+k,"deepslate_tile_slab")
    b.fill(x-3,74,z,x+3,74,z,RIM)


def _mirror_shore(b):
    # 样100-3临水横屋三间。总阔取北轩的七成，明间稍宽。
    # 北面短线随墙穿过，作浅外檐。明间朝水，两次间只设低槛。
    t=house(b,1068,1106.5,15,9,3,None,f="n",roof="juan",h=7)
    back_sash(t,4,2)
    for side in (-1,1):
        a,c=sorted((4*side,6*side))
        t.fill(a,70,4,c,73,4,"air")
        t.fill(a,73,4,c,73,4,"spruce_trapdoor[open=true,facing=north]")
        t.fill(a,70,4,c,70,4,"mangrove_fence")
        t.fill(a,70,2,c,70,2,"dark_oak_slab")
        t.fill(a,70,-3,c,70,-3,"spruce_slab")
        t.fill(side*3,74,-3,side*3,74,3,"dark_oak_log[axis=z]")
        t.fill(side*3,70,-3,side*3,73,-2,INK)
        t.fill(side*3,71,-2,side*3,72,-2,"birch_trapdoor[open=true,facing=north]")
        t.fill(side*3,73,-1,side*3,73,2,"spruce_slab[type=top]")
        # 槛端收头，留出临水连走的一线。山墙压条止于台边。
        t.fill(side*3,70,2,side*3,73,2,RED)
        t.fill(side*7,70,-3,side*7,70,3,INK)
        t.fill(side*7,71,-3,side*7,71,3,WOOD)
        for j in (-2,2):
            t.fill(side*7,71,j,side*7,74,j,"stripped_spruce_log")
        t.fill(side*7,74,-3,side*7,74,3,INK)
    t.fill(-6,69,3,6,69,3,"polished_andesite")
    t.fill(-2,70,-3,2,70,-3,"spruce_slab[type=top]")
    t.fill(-2,71,-3,2,71,-3,RED)
    t.fill(-2,70,-2,2,70,-2,"spruce_slab")
    t.fill(4,70,-1,5,70,-1,"dark_oak_slab[type=top]")
    t.put(5,71,-1,"flower_pot")
    t.fill(-6,75,0,6,75,0,"spruce_log[axis=x]")
    t.put(0,74,0,"lantern[hanging=true]")


def _mirror_return(b):
    # 两图都在东尽端向北折，带两小格。此屋另架二间，靠山一面封闭。
    # 北端短笔所指未明，不续造第三间。
    t=minor(b,1076,1104,9,5,None,"w",1)
    for sign in (-1,1):
        v=2*sign
        t.put(0,70,v,PALE)
        t.fill(0,71,v,0,74,v,"stripped_spruce_log")
        for i in (-3,1):
            sash(t,i,i+2,v)
        t.fill(-3,69,4*sign,3,69,4*sign,"air")
    t.fill(0,75,-2,0,75,2,"dark_oak_log[axis=x]")
    t.fill(1,70,2,3,73,2,"air")
    t.fill(1,69,4,3,69,4,"stone_brick_stairs[facing=east]")
    t.fill(-3,70,-1,-1,70,-1,"spruce_slab[type=top]")
    t.put(-3,71,-1,"lantern")
    t.fill(1,70,-1,3,70,-1,"dark_oak_slab")


def mirror_bank(b):
    # 南岸小院。水榭北檐内的横线与东西墙齐，明间踏跺朝水。
    _mirror_shore(b)
    _mirror_return(b)
    wall(b,3988,69,3271,4008,3271,height=5)
    wall(b,4024,69,3271,4048,3271,height=5)
    wall(b,4048,69,3269,4048,3271,height=5)
    for x in (3998,4035):
        east_lane(b,(x,3268),(x,3282))
        _mirror_door(b,x)
    east_lane(b,(3998,3268),(4035,3268),(4041,3266),(4044,3266))
    east_lane(b,(3998,3282),(4014,3284),(4035,3282))
    # 从大宫门东角门内穿值房南。借院墙开小门，转过山脚至榭西，
    # 不凿总墙，不在心镜轩岛南另加跨河桥。
    side_entry(b,3908,3295,"e")
    east_lane(b,(3880,3292),(3880,3295),(3920,3295),(3948,3301),
              (3983,3301),(3996,3293),(3998,3282))


def _mirror_sill(t,u,U,v,h=74):
    # 低槛，中央明透，两侧装格扇，过梁下是横披。窗格、油色据复原画作小比例转译。
    t.fill(u,70,v,U,70,v,INK)
    for i in range(u,U+1):
        if i in (u,U):
            t.fill(i,71,v,i,h-1,v,RED)
        else:
            t.fill(i,71,v,i,h-1,v,"white_stained_glass_pane")
        t.put(i,h,v,"spruce_trapdoor[half=top,open=true,facing="+DIR[t.k]+"]")
    t.fill(u,h+1,v,U,h+1,v,INK)


def _mirror_north(b):
    # 样100-3与088-1北殿。前后各见一道窄带，前檐是两折廊的横向通道。
    t=house(b,1068,1087,21,11,3,None,roof="gable",openhall=True)
    for s in (-1,1):
        lo,hi=sorted((5*s,9*s))
        for v in (-3,2):
            _mirror_sill(t,lo,hi,v)
            t.fill(4*s,70,v,4*s,75,v,RED)
        t.fill(4*s,75,-4,4*s,75,3,"dark_oak_log[axis=z]")
        t.fill(s*10,70,-3,s*10,70,2,INK)
        t.fill(s*10,71,-3,s*10,74,2,"white_terracotta")
        t.fill(s*10,71,-1,s*10,73,1,"light_gray_stained_glass_pane")
        t.fill(s*10,70,3,s*10,73,4,"air")
        t.fill(s*10,70,-4,s*10,73,-4,"air")
        t.fill(s*4,70,-2,s*4,73,-2,WOOD)
        t.fill(s*4,74,-2,s*4,74,1,"spruce_slab[type=top]")
        for j in (-1,1):
            t.put(s*4,73,j,"dark_oak_stairs[half=top,facing="+("south" if j>0 else "north")+"]")
        t.fill(s*4,76,-2,s*4,76,1,GREEN)
        for v in (-3,2):
            t.fill(-3,75,v,3,75,v,INK)
            t.fill(-3,74,v,3,74,v,GREEN)
            t.fill(s*3,70,v,s*3,73,v,"spruce_trapdoor[open=true,facing="+("south" if v>0 else "north")+"]")
    # 窗下侧案退入房内，屋后通走，不虚拟寝间。
    t.fill(-9,70,-2,-5,70,-2,"dark_oak_slab")
    t.fill(-9,70,-1,-9,70,0,"dark_oak_slab")
    t.fill(5,70,-2,9,70,-2,"spruce_slab[type=top]")
    t.put(8,71,-2,"flower_pot")
    t.fill(7,70,1,9,70,1,"dark_oak_slab")
    t.fill(-3,69,-3,3,69,2,"stripped_spruce_log[axis=z]")
    t.fill(-10,69,-4,10,69,-4,"polished_andesite")
    t.fill(-9,69,3,9,69,4,"polished_andesite")
    t.fill(-9,69,3,9,69,3,PALE)
    t.fill(-3,74,5,3,74,5,INK)
    b.plaque(4016,74,3202,"心鏡軒")


def _mirror_west(b):
    # 两图均绘东西窄檐带。三间南北排，面东。西后檐接桥头，东廊折向北殿。
    t=house(b,1062.75,1091.5,19,11,3,None,f="e",roof="gable",openhall=True)
    for s in (-1,1):
        lo,hi=sorted((4*s,8*s))
        _mirror_sill(t,lo,hi,-3)
        # 内檐移入。东次间留宽口望院，沿外檐走不必穿堂。
        t.fill(lo,70,3,hi,70,3,INK)
        t.fill(lo,74,3,hi,74,3,GREEN)
        t.fill(8*s,71,3,8*s,73,3,"spruce_trapdoor[open=true,facing=east]")
        for v in (-3,3):
            t.fill(s*3,70,v,s*3,74,v,RED)
            t.fill(s*3,74,v,8*s,74,v,GREEN)
            t.fill(s*3,75,v,8*s,75,v,"dark_oak_log[axis=z]")
        t.fill(3*s,75,-4,3*s,75,4,"dark_oak_log[axis=x]")
        t.fill(3*s,74,-2,3*s,74,2,"spruce_slab[type=top]")
        t.fill(3*s,70,-2,3*s,73,-2,INK)
        t.fill(9*s,70,-3,9*s,70,3,INK)
        t.fill(9*s,71,-3,9*s,74,3,"white_terracotta")
        t.fill(9*s,71,-1,9*s,73,1,"light_gray_stained_glass_pane")
        t.fill(9*s,70,-4,9*s,73,-4,"air")
        t.fill(9*s,70,4,9*s,73,4,"air")
        # 旧台外即桥头北行的窄道。明间踏跺嵌在台边，不再向两侧展宽。
        t.fill(-2,69,7*s,2,69,7*s,"air")
        t.fill(-2,69,6*s,2,69,6*s,"stone_brick_stairs[facing="+("west" if s>0 else "east")+"]")
        t.fill(-9,69,s*4,9,69,s*4,"polished_andesite")
        t.fill(-2,74,3*s,2,74,3*s,"spruce_slab[type=top]")
        for a in (-2,2):
            t.fill(a,70,3*s,a,73,3*s,"spruce_trapdoor[open=true,facing="+("east" if s>0 else "west")+"]")
    t.fill(9,70,2,9,73,4,"air")
    t.fill(-8,70,-2,-4,70,-2,"dark_oak_slab")
    t.fill(-8,70,2,-4,70,2,"spruce_slab")
    t.fill(5,70,-2,7,70,-2,"dark_oak_slab[type=top]")
    t.put(7,71,-2,"lantern")
    t.fill(-1,69,-3,1,69,3,"stripped_spruce_log[axis=x]")


def _mirror_ting(b):
    # 方亭约为北殿一间之宽，四柱，东西两面设坐槛。
    ting(b,1072,1092,7,4)
    x,z=P(1072,1092)
    for s in (-1,1):
        b.fill(x+s*3,70,z-2,x+s*3,70,z+2,"mangrove_fence")
        b.fill(x+s*2,70,z-2,x+s*2,70,z+2,"dark_oak_slab")
    b.fill(x-2,69,z-2,x+2,69,z+2,"polished_andesite")
    b.fill(x-1,69,z-1,x+1,69,z+1,PALE)


def mirror_eaves(b):
    # 前檐横向通廊，西折后到西殿东北角，东折向南入方亭。
    for s,x,z in ((-1,3998,3205),(1,4032,3213)):
        end=4016+s*11
        gallery(b,end,69,3201,x,3201,width=5)
        gallery(b,x,69,3201,x,z-1,width=5)
        # 入廊处退让原山端，檐柱落在外缘，穿行足下齐平。
        b.fill(end,69,3200,end,69,3202,PALE)
        if s<0:
            b.fill(x-1,69,z-1,x,69,z,PALE)
        else:
            b.fill(x-1,69,z-2,x+1,69,z,PALE)
            for c in (-2,2):
                b.fill(x+c,70,3204,x+c,70,3211,"mangrove_fence")
                for j in (3207,3212):
                    b.set(x+c,70,j,PALE)


def _mirror_shore_return(b):
    # 样100-3、088-1均画渡至岛西的短桥，桥岸曲折。以下按现有河口折算。
    # 岛西北角收低两层。只改原矩形干地，保留现水线、折廊和后檐下的原路。
    for j,low,mid in ((3188,3992,3996),(3189,3989,3994),(3190,3988,3992),
                      (3191,3987,3990),(3192,3986,3989),(3193,3985,3987),
                      (3194,3985,3986),(3195,3984,3986),(3196,3984,3985),
                      (3197,3984,3985)):
        b.land(3984,j,low,j,66)
        b.land(low+1,j,mid,j,67)
    b.land(3984,3198,3984,3201,67)
    # 西面缓坡两处露石为游戏折算，非图上石阶或码头。
    for a,c,material in ((3984,3189,"tuff"),(3985,3188,"andesite"),
                         (3986,3188,"gravel"),(3991,3188,"tuff"),
                         (3984,3192,"andesite"),(3984,3196,"gravel")):
        b.set(a,66,c,material)
    b.set(3985,67,3193,"andesite_slab")
    b.set(3987,68,3193,"stone_slab")
    # 西桥头只在土肩与高岸之间设露石，北侧低滩保留。
    b.set(3956,68,3208,"andesite_slab")
    b.set(3953,68,3208,"coarse_dirt")
    b.set(3952,68,3208,"andesite")
    b.set(3951,68,3209,"stone")
    for c in range(3210,3215):
        b.set(3951,68,c,"andesite" if c in (3210,3214) else "gravel")


def _mirror_bridge(b):
    # 桥板和横材同层表达，两股行板连续过梁位，原中线与水上净高不变。
    _mirror_shore_return(b)
    bridge(b,1052,1091,1061,1091,wood=True,rise=1)
    # 样100-3桥口见石岸，088-1山石退后。只在西桥板下原干土外露处
    # 以散石收脚。留表土与石砾，不伸到水里，不作砌岸立面。
    for j,base,top in ((3209,"tuff","andesite"),(3210,"tuff",None),
                       (3211,"andesite","stone"),(3212,"stone","tuff"),
                       (3213,"tuff","tuff"),(3214,None,"andesite"),
                       (3215,"andesite",None)):
        if base:
            b.set(3956,66,j,base)
        if top:
            b.set(3956,67,j,top)
    b.set(3956,68,3209,"andesite")
    b.set(3956,68,3212,"tuff")
    x,z=P(1052,1091)
    for i in range(1,36):
        if not i%6:
            b.fill(x+i,69,z-2,x+i,69,z+2,"stripped_spruce_log[axis=z]")
            # 中股从西桥头接至旧线起点。西段横木面嵌平板，不改旧线与水下桩梁。
            if i in (6,12):
                b.set(x+i,69,z,WOOD)
        if 2<=i<=34:
            for side in (-1,1):
                b.set(x+i,69,z+side,INK)
        for s in (-1,1):
            b.set(x+i,69,z+s*3,"dark_oak_log[axis=x]")
            if i%6==0:
                b.set(x+i,72,z+s*3,"dark_oak_slab")
            elif i%6==3:
                b.set(x+i,70,z+s*3,"stripped_mangrove_log")
    for c,face in ((0,"east"),(36,"west")):
        b.fill(x+c,68,z-2,x+c,68,z+2,INK)
        a=x+c+(1 if c==0 else -1)
        b.fill(a,69,z-2,a,69,z+2,"spruce_stairs[facing="+face+"]")
        # 两端望柱与踏步对齐，柱脚向桥内收一格。给桥东留两格北转净道。
        for s in (-1,1):
            edge=z+3*s
            b.fill(x+c,69,edge,x+c,71,edge,"air")
            # 西头转角与岸道齐平。旧栏柱的截面不再露在路上，踏步两端设石脚。
            if c==0:
                b.set(x,68,edge,"andesite")
            if c==0 or s>0:  # 岛北角原有甬路铺底
                b.set(a,68,edge,"andesite")
            b.fill(a,69,edge,a,71,edge,RED)
            b.set(a,72,edge,"dark_oak_slab")
    # 桥头距北廊较图略偏南。走岸侧小径向北，也可进西殿明间。
    east_lane(b,(3989,3214),(3988,3214),(3988,3197),(4002,3197),(4002,3199))
    b.fill(4001,69,3198,4003,69,3198,"stone_brick_stairs[facing=south]")

def _outer_screen(b,x,z):
    # 样100-3 南栅正中嵌一字壁。近三十米按石座五十九格计。
    # 复原画仅辨浅壁深边，墙心留素。檐下两面同做散水，不穿外河。
    for side,face in ((-1,"south"),(1,"north")):
        b.fill(x-30,68,z+3*side,x+30,68,z+3*side,"polished_andesite")
        b.fill(x-29,69,z+2*side,x+29,69,z+2*side,
               f"stone_brick_stairs[facing={face}]")
    b.fill(x-29,69,z-1,x+29,69,z+1,STONE)
    b.fill(x-28,70,z-1,x+28,70,z+1,"polished_andesite")
    b.fill(x-28,71,z-1,x+28,76,z+1,"tuff")
    for side in (-1,1):
        a=z+side
        b.fill(x-27,71,a,x+27,76,a,"white_terracotta")
        b.fill(x-28,71,a,x-28,76,a,"tuff")
        b.fill(x+28,71,a,x+28,76,a,"tuff")
        b.fill(x-29,70,z+2*side,x+29,70,z+2*side,"stone_brick_slab")
        b.fill(x-29,77,z+2*side,x+29,77,z+2*side,"polished_deepslate")
    b.fill(x-29,77,z-1,x+29,77,z+1,"polished_deepslate")
    b.fill(x-29,78,z-1,x+29,78,z+1,"deepslate_tiles")
    b.fill(x-29,79,z,x+29,79,z,"deepslate_tiles")
    b.fill(x-29,80,z,x+29,80,z,"polished_deepslate_slab")
    for side,face in ((-1,"south"),(1,"north")):
        for d in (1,2,3):
            b.fill(x-29,80-d,z+d*side,x+29,80-d,z+d*side,
                   f"deepslate_tile_stairs[facing={face}]")
        b.set(x+29*side,80,z,"polished_deepslate")


def _outer_road(b):
    # 图83 两股近等宽，只开东西栅口，丁字横路以南留空地。
    x,z=P(1025,1132)
    # 石狮以内接旧门阶。广场空地覆盖底图伸向影壁的路迹，外侧道路止于散水。
    path(b,(1025,1113),(1025,1117),w=11,mat=PALE)
    b.fill(x-5,68,z-59,x+5,68,z-5,"grass_block")
    path(b,(1025,1117.25),(1025,1132),w=9,mat=PALE)
    b.fill(x-7,68,z+5,x+7,68,z+52,"grass_block")
    path(b,(993,1132),(1046.5,1132),w=9)
    b.fill(x-74,68,z-3,x+74,68,z+3,PALE)
    b.fill(x-3,68,z-4,x+3,68,z-4,PALE)
    for sign in (-1,1):
        # 木栅按南北段分别匀分，接墙与转角共用一柱，栅口两边下石座。
        a=x+sign*75
        for lo,hi,n in ((-69,-5,8),(5,56,7)):
            posts={lo+round((hi-lo)*i/n) for i in range(n+1)}
            for v in range(lo,hi+1):
                _outer_rail(b,a,z+v,v in posts,abs(v)==5)
        for i in range(30,75):
            _outer_rail(b,x+i*sign,z+56,i in (30,38,45,53,60,68))
        b.fill(a-1,68,z-4,a+1,68,z+4,"polished_andesite")
        for k in (-1,1):
            b.fill(a-1,68,z+4*k,a+1,68,z+4*k,STONE)
    _outer_screen(b,x,z+56)


def _outer_rail(b,x,z,post,end=False):
    if not post:
        b.fill(x,69,z,x,70,z,"mangrove_fence")
        return
    b.set(x,69,z,"polished_andesite")
    b.fill(x,70,z,x,71+int(end),z,RED)
    b.set(x,72+int(end),z,"dark_oak_slab")


def _riverside_lodge(b,k):
    # 088-1两纵排贴东西垣，后檐并墙。南山留角门绕路，北山不越驳岸。
    # 两次间各以一对槛窗示意，后墙不开门。门侧是值守用案榻，非图载陈设。
    t=minor(b,1025+k*15,1109,17,9,None,"e" if k<0 else "w")
    cols=(-8,-3,3,8)
    # 后檐共墙，台明不可穿入斜垣小院。去掉原墙帽伸进室内的半瓦。
    t.fill(-9,69,-5,9,69,-5,"air")
    t.fill(-7,73,-3,7,73,-3,"air")
    _su_face(t,cols,-4,lights=())
    _su_face(t,cols,4,((-1,1),))
    for j in (-1,1):
        t.fill(-8,74,4*j,8,74,4*j,"dark_oak_log[axis=z]")
        t.fill(4*j,73,4,7*j,73,4,"dark_oak_log[axis=z]")
        t.fill(3*j,74,-4,3*j,74,4,"dark_oak_log[axis=x]")
        # 前檐柱间贴扇收在明间两边，后半间留一道短隔，正中横向贯通。
        t.fill(2*j,70,3,2*j,72,3,WOOD)
        t.fill(3*j,70,-3,3*j,73,-2,"stripped_spruce_log")
        t.fill(3*j,73,-1,3*j,73,2,"dark_oak_log[axis=x]")
        t.fill(3*j,70,2,3*j,73,2,"stripped_spruce_log")
    t.fill(-1,74,4,1,74,4,"white_stained_glass_pane")
    t.fill(-3,74,-1,3,74,-1,"dark_oak_log[axis=z]")
    t.put(0,73,-1,"lantern[hanging=true]")
    t.fill(-7,70,-3,-4,70,-3,WOOD)
    t.fill(-7,71,-3,-7,72,-3,"barrel")
    t.fill(-6,71,-3,-4,71,-3,"spruce_slab")
    t.fill(4,70,3,7,70,3,"dark_oak_slab[type=top]")
    for u in (4,7):
        t.put(u,70,3,WOOD)
    t.put(7,71,3,"flower_pot")
    t.seat(6,70,2,2)
    t.fill(4,70,-3,7,70,-2,INK)
    t.fill(4,71,-3,7,71,-2,"light_gray_carpet")


def _forecourt_on_duty(t,k):
    # 斜垣内两横屋各三间。
    cols=(-8,-3,3,8)
    a=cols[-1]
    _su_face(t,cols,-3,lights=())
    t.fill(-3,69,-5,3,69,-5,"air")
    t.fill(-3,69,5,3,69,5,"air")
    _su_face(t,cols,3,((-1,1),))
    for j in (-1,1):
        t.fill(j*(a-1),73,3,j*(cols[-2]+1),73,3,"dark_oak_log[axis=x]")
        t.fill(j*cols[-2],70,-2,j*cols[-2],74,-2,"stripped_spruce_log")
        t.fill(j*cols[-2],74,-2,j*cols[-2],74,3,"dark_oak_log[axis=z]")
    t.fill(-cols[-2],74,-1,cols[-2],74,-1,"dark_oak_log[axis=x]")
    t.put(0,73,-1,"lantern[hanging=true]")
    # 一端用带矮槛的架格，另一端是靠山木榻。留出沿窗值守的通道。
    for u in (4,7):
        t.fill(k*u,70,-2,k*u,73,-2,"stripped_spruce_log")
    for y in (70,72):
        t.fill(k*5,y,-2,k*6,y,-2,"spruce_slab[type=top]")
    t.put(k*5,71,-2,"barrel[facing=south]")
    t.fill(-7*k,70,-2,-6*k,70,2,"dark_oak_planks")
    t.fill(-7*k,71,-2,-6*k,71,2,"gray_carpet")
    t.fill(-7*k,71,-2,-6*k,71,-2,"white_carpet")
    t.fill(-3*k,70,-2,-3*k,73,-1,WOOD)
    t.fill(-3*k,70,2,-3*k,73,2,WOOD)


def _gate_lodges(b,k):
    # 门座、角门和御河不移。图89“值房”签在西侧斜垣以内，未把它移到朝房。
    # 两张地盘均见内排三间，东西两侧垣外另有各三间横房和靠墙小格。
    wallx=3844+64*k
    side=wallx+27*k
    c=wallx+13*k
    _riverside_lodge(b,k)
    # 小院后墙夹接横房。南侧总墙高且近，斜垣依地势分三段收口。
    wall(b,wallx,69,3278,c-8*k,3278,height=4)
    wall(b,c+8*k,69,3278,side,3278,height=4)
    wall(b,side,69,3278,side,3301,height=4)
    for lo,hi,z in ((0,7,3299),(7,18,3300),(18,27,3301)):
        wall(b,wallx+k*lo,69,z,wallx+k*hi,z,height=4)
    if k<0:
        side_entry(b,wallx,3295,"e")
        east_lane(b,(3808,3295),(c,3295))
    else:
        # 留心镜轩西南原转角，旧路自西向东略偏南。不把翼墙落在原有转弯处。
        side_entry(b,side,3298,"e")
    east_lane(b,(c,3295),(c,3286))
    t=minor(b,64+c/4,288+3281/4,17,7,None,"s")
    _forecourt_on_duty(t,k)
    # 一格构筑紧贴边墙，西偏南、东偏北。仅以开敞的短披表达，未题用途。
    z=3296 if k<0 else 3291
    for dz in (-3,3):
        b.fill(side,69,z+dz,side-5*k,69,z+dz,STONE)
        b.fill(side-5*k,70,z+dz,side-5*k,72,z+dz,"stripped_spruce_log")
        b.fill(side,73,z+dz,side-5*k,73,z+dz,"dark_oak_log[axis=x]")
    b.fill(side-k,68,z-3,side-5*k,68,z+3,"stone_bricks")
    b.fill(side-5*k,73,z-3,side-5*k,73,z+3,"dark_oak_log[axis=z]")
    b.fill(side,73,z-3,side,73,z+3,"dark_oak_log[axis=z]")
    b.fill(side-k,73,z-3,side-k,73,z+3,"deepslate_tiles")
    b.fill(side-3*k,73,z-3,side-3*k,73,z+3,"deepslate_tiles")
    for dx in range(1,7):
        b.fill(side-k*dx,74 if dx<4 else 73,z-3,side-k*dx,74 if dx<4 else 73,z+3,
               "deepslate_tiles" if dx%3!=0 else "deepslate_tile_slab[type=top]")
    b.fill(side-5*k,73,z-3,side-5*k,73,z+3,"dark_oak_log[axis=z]")


def _yinghui_link(b,side):
    # 样100-3、样088-1。两条廊从周围廊北出，在中和堂前檐收头。
    # 两廊轴距约等于迎晖殿面阔。柱间通透，东西院花木隔廊可见。
    x=3844+side*17
    b.fill(x-2,69,3137,x+2,69,3167,STONE)
    gallery(b,x,70,3137,x,3167,width=5)
    for j in (-2,2):
        b.fill(x+j,70,3137,x+j,70,3167,PALE)
    b.fill(x-1,70,3137,x+1,70,3167,"polished_andesite")


def _yinghui_flank(b,k):
    # 图83正文记五间前后廊。沿两列檐柱各通五间，前后隔扇独立，中缝通行。
    # 山墙和灰瓦卷棚参卷四宫门区复原画，具体油饰和内檐家具无档。
    f="e" if k<0 else "w"
    t=house(b,1025+k*12,1089,31,13,5,None,f=f,roof="juan",style="palace",porch=True,h=9)
    cols=(-15,-9,-4,4,9,15)
    for j in (-15,15):
        # 通用木构的后廊内退后，山端仍有一格旧墙。开到廊头，柱脚不动。
        t.fill(j,70,-5,j,75,-5,"air")
        t.fill(j,70,-4,j,70,-4,WHITE)
        t.fill(j,71,-4,j,75,-4,"red_terracotta")
        t.fill(j,74,-6,j,74,-4,"stripped_mangrove_log[axis=x]")
    # 样100-3、088-1前后廊均为窄带，取等深两格。槛窗向院移一格，上部额枋一同移。
    t.fill(-14,70,3,14,75,3,"air")
    for u in range(-14,15):
        if u in cols:
            continue
        x,z=t.pt(u,3)
        for y in (76,77):
            t.put(u,y,4,b.get(x,y,z) or "air")
            t.put(u,y,3,"air")
    for j in (-15,15):
        t.put(j,70,3,STONE)
        t.fill(j,71,3,j,75,3,"white_terracotta")
        t.put(j,70,4,WHITE)
        t.fill(j,71,4,j,75,4,"red_terracotta")
        t.fill(j,74,4,j,74,6,"stripped_mangrove_log[axis=x]")
    for v in (-4,4):
        for u in cols:
            t.put(u,70,v,WHITE)
            t.fill(u,71,v,u,75,v,"red_terracotta")
        t.fill(-3,70,v,3,75,v,"air")
        t.fill(-3,75,v,3,75,v,"stripped_mangrove_log[axis=z]")
        for sign in (-1,1):
            # 明间门扇收边。两梢各留一长窗，内扇退开门心。
            t.fill(sign*3,70,v,sign*3,73,v,"mangrove_planks")
            t.fill(sign*3,72,v,sign*3,73,v,"mangrove_fence")
            for a,d in ((5,8),(10,14)):
                t.fill(sign*a,70,v,sign*d,70,v,"polished_andesite")
                t.fill(sign*a,71,v,sign*d,71,v,"mangrove_planks")
                t.fill(sign*a,72,v,sign*d,74,v,"white_stained_glass_pane")
                t.fill(sign*a,75,v,sign*d,75,v,"mangrove_fence")
                t.fill(sign*7 if a==5 else sign*12,72,v,sign*7 if a==5 else sign*12,74,v,RED)
        for u in (-9,-4,4,9):
            t.fill(u,75,min(v,0),u,75,max(v,0),"dark_oak_log[axis=x]")
    for u in cols:
        t.fill(u,76,-6,u,76,6,"stripped_mangrove_log[axis=x]")
    # 仅列倚山屏、矮座与窄案，不分茶房、书库等专用陈设。
    for sign in (-1,1):
        t.fill(sign*14,70,-3,sign*14,70,2,INK)
        t.fill(sign*14,71,-2,sign*14,72,1,WOOD)
        t.fill(sign*13,70,-2,sign*13,70,1,"spruce_slab[type=top]")
        t.fill(sign*13,71,-2,sign*13,71,1,"light_gray_carpet")
        t.fill(sign*7,70,-3,sign*5,70,-3,"dark_oak_slab[type=top]")
        for u in (5,7):
            t.put(sign*u,70,-3,INK)
        t.put(sign*6,71,-3,"flower_pot")
        t.fill(sign*9,70,-3,sign*9,74,-3,RED)
        t.fill(sign*9,70,3,sign*9,74,3,RED)
        for v in (-1,0):
            t.fill(sign*9,75,v,sign*9,76,v,"dark_oak_log[axis=x]")
        t.put(sign*9,74,0,"lantern[hanging=true]")
    for v in (-6,6):
        t.fill(-3,75,v,3,75,v,"dark_prismarine")


def _palace_threshold(b,first):
    # 样100-3、088-1。两座五间只见北廊。沿用门殿原梁架，南檐装修归至檐柱。
    x,z=P(1025,1113 if first else 1096)
    t=Room(b,x,z,"s")
    end,inner=(17,11) if first else (15,9)
    for v in (-3,3,5):
        t.fill(1-end,71,v,end-1,77,v,"air")
    for k in (-1,1):
        t.fill(k*end,71,-4,k*end,77,-4,"air")
        t.fill(k*end,71,3,k*end,71,4,STONE)
        t.fill(k*end,72,3,k*end,78,4,"white_terracotta")
        for u in (end,inner,4):
            for v in (-5,-3,5):
                t.put(k*u,71,v,WHITE)
                t.fill(k*u,72,v,k*u,77,v,"red_terracotta")
        if first:
            # 两端槛窗参图82。次间与明间连通，尽间向内开口，不在月台另开一路。
            for v in (-3,5):
                t.fill(k*(inner+1),71,v,k*(end-1),72,v,"polished_andesite")
                t.fill(k*(inner+1),73,v,k*(end-1),73,v,"mangrove_planks")
                t.fill(k*(inner+1),74,v,k*(end-1),76,v,"mangrove_fence")
                t.fill(k*(inner+1),77,v,k*(end-1),77,v,"mangrove_planks")
                t.fill(k*14,74,v,k*14,76,v,RED)
            for lo,hi in ((-2,-1),(3,4)):
                t.fill(k*inner,71,lo,k*inner,76,hi,"mangrove_planks")
            t.fill(k*inner,77,-2,k*inner,77,4,RED)
            # 木扇开向室内，后廊通长。仅表示开放状态，不指定门钉、彩画与值守人。
            for u in (3,5,inner-1):
                t.fill(k*u,71,-3,k*u,76,-2,"mangrove_planks")
                t.fill(k*u,71,-1,k*u,76,-1,RED)
    # 南北踏步。二门按图82南面留中阶，首门南阶移到大月台前沿。
    for d,face in ((-1,"south"),(1,"north")):
        if d==1 and first:
            continue
        center=(inner+4)//2
        sideways=() if d==1 else ((-center,1),(center,1))
        for i in (0,1):
            v=d*(7+i)
            t.fill(-11,69,v,11,70,v,"air")
            for a,r in ((0,3),)+sideways:
                t.fill(a-r-1,69,v,a+r+1,70-i,v,PALE)
                t.fill(a-r,70-i,v,a+r,70-i,v,f"stone_brick_stairs[facing={face}]")
    if first:
        # 月台投影约为门宽的0.52–0.57，两隅成对小方框随台面抬高。
        t.fill(-17,69,6,17,69,23,STONE)
        t.fill(-17,70,6,17,70,23,PALE)
        t.fill(-16,70,7,16,70,22,"polished_andesite")
        for i in (0,1):
            for a,r in ((0,3),(-7,2),(7,2)):
                t.fill(a-r-1,69,24+i,a+r+1,70-i,24+i,PALE)
                t.fill(a-r,70-i,24+i,a+r,70-i,24+i,"stone_brick_stairs[facing=north]")
        for k in (-1,1):
            lion(b,x+k*14,z+20)


def _forecourt_wall_port(b,x,z):
    # 图83两殿侧墙各有东西小门。二门旁同样用墙门，勿另搭一座三间殿。
    b.fill(x-2,68,z-1,x+2,68,z+1,PALE)
    b.fill(x-2,69,z,x+2,72,z,"air")
    for k in (-1,1):
        b.set(x+k*3,69,z,PALE)
        b.fill(x+k*3,70,z,x+k*3,72,z,RED)
        b.fill(x+k*2,69,z-1,x+k*2,72,z,"mangrove_planks")
    b.fill(x-3,73,z,x+3,73,z,RED)
    b.fill(x-3,74,z-1,x+3,74,z+1,"deepslate_tiles")
    b.fill(x-3,75,z,x+3,75,z,"deepslate_tile_slab")


def _forecourt_returns(b,k):
    # 角门后折墙开口向外侧，保留与总墙相合的原门洞。
    x=3844+k*36
    wall(b,x-k*5,69,3300,x-k*5,3294,height=5,color="red")
    wall(b,x-k*5,69,3294,x+k*5,3294,height=5,color="red")
    b.fill(x-2,68,3296,x+2,68,3309,PALE)
    b.fill(x,68,3296,x+k*8,68,3298,"polished_andesite")
    b.fill(x+k*7,68,3292,x+k*9,68,3298,"polished_andesite")
    # 两横墙分别接迎晖殿后廊内柱和中和堂前廊内柱一带。
    for z in (3171,3131):
        _forecourt_wall_port(b,3844+k*44,z)


def _outer_audience_house(b,k):
    # 两座朝房轴长约为门宽的九成，前后廊各约二格。明间穿行，沿山只留便座。
    f="e" if k<0 else "w"
    t=house(b,1025+k*15,1126,31,15,5,None,f=f,porch=True,roof="gable")
    for side in (-1,1):
        # 檐柱外排保留，内排两边等深。垂直于门面的枋承两廊。
        t.fill(-15,70,side*6,15,75,side*6,"air")
        t.fill(-15,70,side*5,15,75,side*5,"air")
        t.fill(-14,70,side*7,14,75,side*7,"air")
        t.fill(-14,70,side*4,14,75,side*4,"air")
        t.fill(-15,75,side*5,15,75,side*5,"dark_oak_log[axis=z]")
        for u in (-15,-9,-4,4,9,15):
            t.fill(u,76,side*7,u,76,side*4,"stripped_mangrove_log[axis=x]")
            for v in (side*7,side*5):
                t.put(u,70,v,PALE)
                t.fill(u,71,v,u,75,v,RED)
        for j in (-1,1):
            for a,d,c in ((5,8,7),(10,14,12)):
                t.fill(j*a,70,side*5,j*d,70,side*5,STONE)
                t.fill(j*a,71,side*5,j*d,71,side*5,WOOD)
                t.fill(j*a,72,side*5,j*d,74,side*5,"white_stained_glass_pane")
                t.fill(j*c,72,side*5,j*c,74,side*5,RED)
            t.fill(j*3,70,side*5,j*3,74,side*5,WOOD)
        t.fill(side*14,70,-3,side*14,70,3,"spruce_slab[type=top]")
        for v in (-3,0,3):
            t.put(side*14,70,v,INK)


def _outer_watch(b,k):
    # 样088-1门外两张值房签，另在栅外。样100-3也见三间横排，与折墙内横排相隔。
    # 同图南面小格分间不一，不连成一列。用房主次与内檐装修均无详注。
    x,z=3844+k*96,3311
    hall(b,x,69,z,13,7,bays=3,h=7,base=1,style="service",
         roof="gable",overhang=2,interior=False)
    t=Room(b,x,z,"s")
    cols=(-6,-2,2,6)
    _su_face(t,cols,-3,lights=())
    _su_face(t,cols,3,((-1,1),))
    for u in (-2,2):
        t.fill(u,70,-2,u,74,-2,"stripped_spruce_log")
        t.fill(u,74,-2,u,74,3,"dark_oak_log[axis=z]")
        t.fill(2*u,71,3,2*u,72,3,WOOD)
        t.fill(u*2-1,70,-2,u*2+1,70,-2,"spruce_slab[type=top]")
        t.put(u*2,70,-2,WOOD)
    t.fill(-2,74,0,2,74,0,"dark_oak_log[axis=x]")
    t.put(0,73,0,"lantern[hanging=true]")
    t.fill(-2,68,5,2,68,6,STONE)


def entrance(b):
    # 100-3 号图与 088-1 号地盘。门外朝房、丁字道、影壁。
    land(b,1006,1110,1044,1145)
    land(b,1009,1067,1041,1099)
    _outer_road(b)
    path(b,(1025,1113),(1025,1065),w=9,mat=PALE)
    for k in (-1,1):
        _outer_audience_house(b,k)
        _yinghui_flank(b,k)
        fence(b,(1025+k*4.5,1113),(1025+k*16,1113),(1025+k*16,1096),
              (1025+k*16,1080.75),(1025+k*4.75,1080.75),c="red")
        fence(b,(1025+k*15,1080.75),(1025+k*15,1070.75),(1025+k*5.75,1070.75))
        for zz in (1113,1096):
            through(b,1025+k*9,zz,2)
        through(b,1025+k*16,1085,1,2)
        path(b,(1025,1089),(1025+k*11,1089))
        rock(b,1025+k*11,1076,6,7)
        tree(b,1025+k*7,1077,"oak")
        _yinghui_link(b,k)
    for v,w,d,n in ((1113,35,11,5),(1096,31,11,5),(1082,37,15,5),(1070,45,15,7)):
        house(b,1025,v,w,d,n,"silk" if v==1070 else None,
              roof="juan_xie" if v==1113 else "xie",style="palace",h=10,base=2,porch=True)
    _palace_threshold(b,True)
    _palace_threshold(b,False)
    # 《昔日的夏宫》163–164。第一道门的内檐悬额，后面两殿为外檐。
    for v,off,word in ((1113,3,"綺春園"),(1082,7,"迎暉殿"),(1070,7,"中和堂")):
        x,z=P(1025,v)
        lintel(b,x,77,z+off,word)
    # 迎晖殿周围廊。两山墙内退三格，东西两侧出廊与前后廊贯通。
    t=Room(b,*P(1025,1082),"s")
    for side in (-1,1):
        for v in range(-5,5):
            x,z=t.pt(18*side,v)
            for y in range(71,78):
                t.put(15*side,y,v,b.get(x,y,z) or "air")
                t.put(18*side,y,v,"air")
        for v in (-5,4):
            t.fill(side*15,71,v,side*18,71,v,PALE)
            t.fill(side*15,72,v,side*18,76,v,"air")
            for u in (15,18):
                t.fill(side*u,72,v,side*u,77,v,RED)
            t.fill(side*16,71,v,side*17,71,v,"air")
        t.fill(side*18,78,-7,side*18,78,7,GREEN)
        t.fill(side*18,79,-7,side*18,79,7,INK)
        # 侧墙止于外台边，山廊内两列通行，不再开横穿院墙的旧廊口。
        fence(b,(1025+side*4,1096),(1025+side*16,1096),c="red")
        through(b,1025+side*9,1096,2)
        _forecourt_wall_port(b,*P(1025+side*9,1096))
        _forecourt_returns(b,side)
        # 大宫门左右角门与总墙门洞同轴。外墙厚五格，内墙离它四格。
        # 外券只留净空，两面在本区沿门口落框，不向墙身叠砌门座。
        a,c=P(1025+side*9,1114)
        for i in range(-2,3):
            b.fill(a+i,69,c-2,a+i,75-abs(i),c+2,"air")
        for j in (-3,3):
            b.fill(a+j,69,c+3,a+j,70,c+3,PALE)
            b.fill(a+j,71,c+3,a+j,75,c+3,RED)
        b.fill(a-3,76,c+3,a+3,76,c+3,GREEN)
        b.fill(a-4,77,c+3,a+4,77,c+3,INK)
        b.fill(a-4,78,c+3,a+4,78,c+3,RIM)
        b.fill(a-4,77,c+4,a+4,77,c+4,"deepslate_tile_slab")
    # 样088-1迎晖殿前台与两山齐，南伸约殿宽的三分之一。三路踏跺参图82。
    t.fill(-18,69,8,18,69,20,STONE)
    t.fill(-18,70,8,18,70,20,PALE)
    t.fill(-17,70,9,17,70,19,"polished_andesite")
    for k in range(2):
        for a,w in ((-10,2),(0,3),(10,2)):
            t.fill(a-w-1,69,21+k,a+w+1,70-k,21+k,PALE)
            t.fill(a-w,70-k,21+k,a+w,70-k,21+k,"stone_brick_stairs[facing=north]")
    Room(b,t.x,t.z-1,"s").arrange("audience",15,4,71)
    royal_stream(b)
    for k in (-1,1):
        _gate_lodges(b,k)
        _outer_watch(b,k)
    # 迎晖殿前两路夹道分去配殿。白石引边与前朝院界分明。
    x,z=P(1025,1089)
    for sign in (-1,1):
        for i in range(6,41):
            b.fill(x+sign*i,68,z-2,x+sign*i,68,z+2,"polished_andesite")
            for q in (-3,3):
                b.set(x+sign*i,68,z+q,PALE)
    # 宫东小园，环水敞轩。
    land(b,1060,1085,1073,1095)
    # 心镜轩，样100-3及088-1。北殿通廊向南折，西接水殿东接凉亭。
    _mirror_north(b)
    _mirror_west(b)
    _mirror_ting(b)
    mirror_eaves(b)
    east_lane(b,(4001,3214),(4016,3214),(4016,3203))
    east_lane(b,(4016,3214),(4026,3221),(4032,3221))
    rock(b,1063,1095,3,4)
    tree(b,1066,1090.5)
    _mirror_bridge(b)
    mirror_bank(b)
    palace_supplies(b)


def well_head(b,u,v,*,against_eave=False):
    # 图90另两处小方井。先砌封底短井筒，隔水玻璃和活动盖板均为行走安全补配。
    x,z=P(u,v)
    b.fill(x-1,66,z-1,x+1,68,z+1,STONE)
    b.set(x,66,z,"blue_stained_glass")
    b.set(x,67,z,"cave_air")
    for a in range(-2,3):
        for c in range(-2,3):
            r=max(abs(a),abs(c))
            if against_eave and (a,c)==(1,-2):
                continue
            if r==2 and min(abs(a),abs(c))==2:
                continue
            b.set(x+a,68,z+c,"polished_andesite")
            if r==1:
                b.set(x+a,69,z+c,"chiseled_stone_bricks" if a*c else PALE)
            elif r==0:
                b.set(x,68,z,"black_stained_glass")
                b.set(x,69,z,"dark_oak_trapdoor[half=top,open=false]")
    for a in (-1,1):
        if against_eave and a>0:
            continue
        # 北边踏石向西收一格，给南房西门外的石路留脚。
        b.fill(x-1,69,z+a*2,x+(0 if against_eave else 1),69,z+a*2,"stone_brick_slab")
    if against_eave:
        # 南抵七间房台明，东为踏步，从西侧添落脚石。
        b.fill(x-2,69,z-1,x-2,69,z+1,"stone_brick_slab")


def _west_limestone(t,a,c,r,h,lean,face=1):
    """叠石的根、束腰、探头和透孔。探头随层错移，每层与下面一层相搭。"""
    for j in range(h):
        d=lean*((j+1)//4)
        k=1 if 2*j<h else 0
        u=r if j<2 or h-4<=j<h-1 else max(1,r-1)
        # 根厚、偏向山体，顶层露出挑石。每块石材以整层而非逐格换色。
        for i in range(-u,u+1):
            outer=c+face*((u-abs(i)+k)//2)
            inner=c-face*(1+k+int(abs(i)<u))
            m=("andesite","tuff","andesite","cobblestone")[(a//3+c+j//3+i//3)%4]
            t.fill(a+d+i,69+j,inner,a+d+i,69+j,outer,m)
    if h>=6 and r>=2:
        # 山石垛局部前后透空，横过洞顶的石条落在两肩。
        for j in range(h-4,h-2):
            x=a+lean*((j+1)//4)
            t.fill(x,69+j,c-face,x,69+j,c+2*face,"air")


def _weizao_ledge(t):
    # 资料6第132、179页，太湖石堆山及殿基阶石。精确高程无载。
    # 柱网之下满托，岩麓在南北两面出入，不给殿基套一圈平直砌墙。
    for u in range(-20,21):
        for v in range(-15,16):
            if abs(u)<=4 and v< -10:continue
            k=max(abs(u)-17,abs(v)-10,0)
            if k:
                f=1.6*sin(u*.68+v*.31)+.8*cos(v*1.2-u*.41)
                h=min(6,7-round(1.7*k+max(0,abs(u)+abs(v)-25)*.86+f))
            else:h=6
            if h<=0:continue
            t.fill(u,69,v,u,68+h,v,"andesite" if (u//4+v//3)%3 else "tuff")
    # 图86与图2-2B-84均见后檐外、略偏东的山石，短峰朝东北收头。
    # 留开横路和北阶。与南面的连石分开，不把台前石环整圈转到背后。
    for a,c,r,h,l in ((7,-14,2,4,1),(10,-15,2,5,1),(13,-15,2,6,0),
                      (16,-15,2,5,1),(18,-16,2,4,1),(20,-17,1,3,0)):
        _west_limestone(t,a,c,r,h,l,-1)
    for a,c,r,h,l in ((-16,11,3,7,-1),(-12,13,3,5,-1),(-8,12,2,7,1),
                      (-4,13,2,6,-1),(0,14,3,5,0),(4,13,2,7,1),
                      (8,13,2,4,-1),(11,12,3,7,1),(16,11,3,5,-1),
                      (-19,5,2,8,1),(-19,-3,2,7,-1),(18,5,2,6,1),
                      (-15,-11,3,6,-1),(-8,-12,3,9,-1),(7,-12,2,8,1),(11,-11,3,6,1)):
        _west_limestone(t,a,c,r,h,l,1 if c>0 else -1)


def _weizao_north_steps(t):
    # 贾珺图2-2B-84，北凸的短笔约占一明间，石阶据残迹记述推定。
    # 两端与明间柱线相接。五格踏面、两格垂带，七级中留一歇脚。
    for k,y in enumerate((75,74,73,72,71,71,70,69),11):
        t.fill(-3,69,-k,3,y,-k,"andesite")
        t.fill(-2,y,-k,2,y,-k,PALE if k==15 else "stone_brick_stairs[facing=south]")
        for a in (-1,1):
            t.put(a*3,y,-k,PALE)
            t.put(a*3,y+1,-k,"smooth_stone_slab")
            # 垂带外缘靠石根入山，阶口收束在后廊两柱之间。
            if y>69:
                t.fill(a*4,69,-k,a*4,y-1,-k,"tuff")
                t.put(a*4,y,-k,"andesite")
    for a in (-1,1):
        t.put(a*2,76,-9,"air")
        t.put(a*3,76,-9,PALE)
        t.put(a*3,77,-9,"smooth_stone_slab")
        t.put(a*3,76,-10,"smooth_stone_slab")
        t.put(a*3,69,-19,"smooth_stone_slab")
    t.fill(-3,75,11,3,75,11,"air")


def _weizao_foothill(b):
    # 占黛亭后这一带与内宫门南面的寿山分离。图86为山坡轮廓，
    # 图2-2B-84在坡南另作疏石。只在土坡边缘断续收脚，不砌连续墙。
    # 各组按亭与北廊之间的图距落点，峰高、束腰透隙和材色推拟。
    for x,z,h,hand in ((3727,2821,4,-1),(3734,2819,5,1),(3744,2820,5,-1),
                       (3762,2816,6,1),(3768,2818,4,-1),(3773,2812,4,-1)):
        # 石背只掩根，不往北挖平原来的土山。峰身到肩收腰，前探一层。
        for u in range(-3,4):
            ht=max(1,h-2-abs(u)//2)
            b.fill(x+u,69,z-1,x+u,68+ht,z-1,"dirt")
            b.set(x+u,68+ht,z-1,"grass_block")
        for x0,z0,d in ((x-2*hand,z+1,h-2),(x+2*hand,z,h-1),(x,z,h)):
            for j in range(d):
                px=x0+(hand if j>=4 else 0)
                pz=z0+(1 if j>=d-2 and d>=4 else 0)
                r=0 if j==d-1 or (d>=5 and j==d-3) else 1
                b.fill(px-r,69+j,pz-1,px+r,69+j,pz,"tuff" if j%4==0 else "andesite")
                if j==d-2:b.set(px-hand,69+j,pz+1,"cobblestone")
        b.set(x-2*hand,h+67,z+1,"cobblestone_slab")
        b.set(x+2*hand,h+68,z+int(h>=5),"cobblestone_slab")


def _weizao_turn(b):
    # 图86，自占黛亭脚东行稍偏南，过堂后阶口，再短折向南入北岔敞间。
    # 收回原来紧贴石根的一字铺道。原直行脚面保留作平草，不封死山脚。
    b.fill(3738,68,2843,3760,68,2845,"grass_block")
    for x in range(3738,3783):
        z=2839 if x<=3741 else 2840 if x<=3750 else 2841 if x<=3761 else 2844
        b.fill(x,68,z-1,x,68,z+1,"andesite")
        b.set(x,68,z,STONE)
    b.fill(3736,68,2839,3737,68,2839,STONE)
    b.set(3741,68,2840,STONE)
    b.set(3751,68,2840,STONE)
    b.fill(3760,68,2840,3762,68,2845,"andesite")
    b.fill(3761,68,2841,3761,68,2844,STONE)
    b.fill(3746,68,2841,3750,68,2845,"andesite")
    b.fill(3748,68,2841,3748,68,2844,STONE)
    b.fill(3746,68,2845,3750,68,2845,PALE)


def _weizao_inner(t):
    # 假山北缘的游廊从东头入后檐。槛墙前移两格，使廊内有三格净深。
    for a in range(-15,16):
        for y in range(76,83):
            t.put(a,y,-5,t.b.get(t.x+a,y,t.z-7) or "air")
        t.fill(a,76,-7,a,81,-7,"air")
    for u in (-16,16):
        t.fill(u,76,-8,u,81,-6,"air")
    for u in (-16,-10,-4,4,10,16):
        for v in (-5,-9):
            t.fill(u,77,v,u,82,v,RED)
            t.put(u,76,v,PALE)
    for a in range(-15,16):
        if abs(a) not in (4,10):
            if abs(a)>3:t.put(a,76,-9,"mangrove_fence")
            t.put(a,76,9,"mangrove_fence")
    t.fill(-16,76,-8,-16,76,-6,"mangrove_fence")
    t.fill(-3,76,-5,3,81,-5,INK)
    # 资料570第166页仅记宝座床。三围屏背、木屉与短罩皆为转译。
    t.fill(-1,78,-4,1,79,-4,"yellow_terracotta")
    t.put(0,79,-4,"chiseled_sandstone")
    t.fill(-2,76,-4,2,76,-3,INK)
    t.fill(-1,77,-3,1,77,-2,"yellow_carpet")
    t.fill(-1,76,-1,1,76,-1,"dark_oak_slab")
    t.fill(-1,76,-2,1,76,-2,"dark_oak_stairs[facing=north,half=top]")
    t.fill(-1,77,-4,1,77,-4,"stripped_spruce_log[axis=x]")
    t.fill(-1,80,-4,1,80,-4,"stripped_spruce_log[axis=x]")
    t.fill(-1,77,-5,1,80,-5,"stripped_spruce_log[axis=x]")
    t.fill(-3,76,-5,3,76,-5,"dark_oak_log[axis=x]")
    t.fill(-3,81,-5,3,81,-5,"dark_oak_log[axis=x]")
    for j in (-1,1):
        t.put(2*j,76,-2,"stripped_dark_oak_log")
        t.put(2*j,77,-2,"dark_oak_slab")
        t.fill(2*j,77,-3,2*j,78,-3,"dark_oak_trapdoor[open=true,facing="+("west" if j==1 else "east")+"]")
        t.fill(2*j,77,-4,2*j,79,-4,INK)
        t.put(2*j,78,-4,"cut_sandstone")
        t.fill(3*j,76,-4,3*j,80,-4,INK)
        t.put(3*j,76,-2,INK)
        t.fill(3*j,77,-2,3*j,79,-2,"dark_oak_fence")
        t.fill(3*j,80,-4,3*j,80,-2,"dark_oak_log[axis=z]")
        t.put(3*j,79,-3,"dark_oak_stairs[facing=north,half=top]")
        t.put(2*j,79,-2,"dark_oak_stairs[half=top,facing="+("east" if j==1 else "west")+"]")
        t.fill(5*j,76,-3,6*j,76,-2,"dark_oak_slab[type=top]")
        t.put(5*j,77,-3,"lantern")
        # 梢间半隔扇，后侧通往廊下，前侧为看庭的坐槛。
        t.fill(10*j,76,-4,10*j,80,-2,"birch_trapdoor[open=true,facing=east]")
        t.fill(10*j,76,3,10*j,80,5,"birch_trapdoor[open=true,facing=east]")
        for v in (-2,3): t.fill(10*j,76,v,10*j,81,v,INK)
        t.fill(10*j,81,-4,10*j,81,5,"dark_oak_log[axis=z]")
        t.fill(11*j,76,5,15*j,76,5,"spruce_slab")
        t.fill(15*j,76,2,15*j,76,4,"spruce_slab")
        t.fill(4*j,83,3,10*j,83,3,"dark_oak_log[axis=x]")
        t.put(6*j,82,3,INK)
        t.put(6*j,81,3,"lantern[hanging=true]")
        t.fill(3*j,76,6,3*j,81,6,"mangrove_planks")
        t.fill(3*j,78,6,3*j,80,6,"birch_trapdoor[open=true,facing=east]")
        for v in (6,-5):
            t.fill(5*j,81,v,9*j,81,v,"mangrove_fence")
    t.fill(-3,80,-2,3,80,-2,"stripped_spruce_log[axis=x]")
    t.fill(-1,79,-2,1,79,-2,"spruce_trapdoor[half=top]")
    t.fill(-2,81,-4,2,81,-2,"spruce_slab")
    # 两处通往后廊的侧口。正面床在中，不穿床背另开对称门。
    for u in (-8,8):
        t.fill(u-1,76,-5,u+1,80,-5,"air")
        t.fill(u-1,81,-5,u+1,81,-5,INK)
    # 图86北通廊入东山一带，堂檐高于爬廊，短枋过肩承廊端。
    for j in (-1,1):
        t.fill(j*16,81,-8,j*16,81,-6,"dark_oak_log[axis=z]")
        t.put(j*16,80,-8,"dark_oak_stairs[half=top,facing=north]")
        t.put(j*16,80,-6,"dark_oak_stairs[half=top,facing=south]")
        for u in (4,10):
            t.fill(j*u,82,-8,j*u,82,-6,"dark_oak_log[axis=z]")
            t.put(j*u,81,-8,"dark_oak_stairs[half=top,facing=north]")
            t.put(j*u,81,-6,"dark_oak_stairs[half=top,facing=south]")
    lintel(t.b,t.x,82,t.z+9,"蔚藻堂")


def _weizao_north_link(b):
    """图86、图2-2B-84。北岔敞间外三折，入问月楼南廊的西端。"""
    # 北行三十、东十一、北十三、东十。两图在第二折以东有出入，
    # 不把图86多出的一圈格线也做成屋廊。方角另计，穿行处不落柱。
    roof={}
    def bay(north,axis,lo,hi,frames,lamps=()):
        along="z" if north else "x"
        cross="x" if north else "z"
        for i in range(lo,hi+1):
            for j in range(-3,4):
                x,z=(axis+j,i) if north else (i,axis+j)
                if abs(j)<=2:
                    b.set(x,69,z,PALE if abs(j)==2 else "polished_andesite")
                    if i in frames:b.set(x,74,z,"dark_oak_log[axis="+cross+"]")
                if abs(j)==2:
                    b.set(x,74,z,"dark_oak_log[axis="+along+"]")
                    if i in frames:
                        b.set(x,70,z,PALE)
                        b.fill(x,71,z,x,72,z,RED)
                        b.set(x,73,z,GREEN)
                if j==0 and i in lamps:
                    b.set(x,73,z,"lantern[hanging=true]")
                roof[x,z]=min(roof.get((x,z),3),abs(j))

    # 长段八分距。与敞间共用南端一架。原图北段狭长，不添侧室。
    bay(True,3784,2808,2836,(2808,2811,2815,2818,2822,2825,2829,2832,2836),(2815,2825,2832))
    bay(False,2806,3786,3793,(3786,3788,3791,3793),(3791,))
    bay(True,3795,2795,2804,(2795,2798,2801,2804),(2798,))
    bay(False,2793,3797,3805,(3797,3800,3803,3805),(3800,))
    for u,v,sx,sz in ((3784,2806,1,1),(3795,2806,-1,-1),(3795,2793,1,1)):
        # 每个转角的两道横架联成井字。内角一根共柱，另一侧顺檐落柱。
        for i in (-2,2):
            b.fill(u-2,74,v+i,u+2,74,v+i,"dark_oak_log[axis=x]")
            b.fill(u+i,74,v-2,u+i,74,v+2,"dark_oak_log[axis=z]")
            for j in (-2,2):
                b.set(u+i,70,v+j,PALE)
                b.fill(u+i,71,v+j,u+i,72,v+j,RED)
                b.set(u+i,73,v+j,GREEN)
        for i in range(-3,4):
            for j in range(-3,4):
                d=max(abs(i),abs(j))
                x,z=u+i,v+j
                if d<=2 and (x,z) not in roof:
                    b.set(x,69,z,PALE if d==2 else "polished_andesite")
                # 正脊沿两条廊心交接，背角依离廊心的距离收坡。
                if i*sx>=0:d=min(d,abs(j))
                if j*sz>=0:d=min(d,abs(i))
                roof[x,z]=min(roof.get((x,z),3),d)
    for (x,z),d in roof.items():
        # 收坡处沿纵横脊线搭瓦，下皮齐原敞间。楼前檐下留两格并行。
        b.set(x,75,z,"deepslate_tile_slab" if d==3 else "deepslate_tiles")
        if d<2:b.set(x,76,z,RIM if d==0 else "deepslate_tile_slab")


def _weizao_north_bay(b):
    # 图86北岔向东凸出。图2-2B-84西列是南北穿廊，东边另有两间，
    # 同治图111也保留这道中缝。按敞廊处理，不给这两格定名或安置神位。
    # 北端接原有问月楼西廊，南边收住爬廊六级踏步。廊心仍取 x3784。
    a,c,d=3782,3786,3793
    z0,m,z1=2836,2841,2846
    b.fill(a,69,z0,d,69,z1,"polished_andesite")
    # 收回原直廊终点一跨的檐柱，内缝在 c，北接点不动。
    b.fill(a,70,z0,c,74,2844,"air")
    for x in (a,c,d):
        b.fill(x,69,z0,x,69,z1,PALE)
        b.fill(x,74,z0,x,74,z1,"dark_oak_log[axis=z]")
    for z in (z0,m,z1):
        b.fill(a,74,z,d,74,z,"dark_oak_log[axis=x]")
        for x in (a,c,d):
            b.set(x,70,z,PALE)
            b.fill(x,71,z,x,72,z,RED)
            b.set(x,73,z,GREEN)
        for x,face in ((c+1,"west"),(d-1,"east")):
            b.set(x,73,z,"dark_oak_stairs[facing="+face+",half=top]")
    # 西侧下阶在中柱以南，横路从南间穿堂。东侧向问月楼前环石出檐。
    for x,side in ((a,"east"),(d,"west")):
        b.fill(x,70,z0+1,x,70,m-1,"mangrove_fence")
        b.set(x,70,m+1,"mangrove_fence")
        u=x+(-1 if x==a else 1)
        b.fill(u,69,m+2,u,69,z1-1,"stone_brick_stairs[facing="+side+"]")
    # 后一段坐槛及两山栏杆只限东侧，旁边留通行的明缝。
    for z in (z0,z1):
        b.fill(c+1,69,z,d-1,69,z,PALE)
        b.fill(c+1,70,z,d-1,70,z,"mangrove_fence")
    b.fill(c+2,70,z0+1,d-1,70,z0+1,"spruce_slab")
    b.fill(d-1,70,z0+2,d-1,70,m-1,"spruce_slab")
    b.set(3789,73,m,"lantern[hanging=true]")
    # 通廊脊与两间投出的坡面相接。檐枋上皮同高，坐槛上不另起楼。
    for x in range(a-1,d+2):
        u=abs(x-3784)
        if u<=3:
            h=75+(3-u)//2
            top=RIM if u==0 else "deepslate_tiles" if u%2==0 else "deepslate_tile_slab"
            if x==c+1:top="deepslate_tiles"
            b.fill(x,75,z0,x,h,z1,"deepslate_tiles")
            b.fill(x,h,z0,x,h,z1,top)
        if x<c:continue
        k=min(x-c+1,d+1-x)
        h=75+k//2
        for z in range(z0-1,z1+2):
            for j in range(75,h+1):
                if j==h and k%2==0 and k<4:
                    if b.get(x,j,z) not in ("deepslate_tiles",RIM):
                        b.set(x,j,z,"deepslate_tile_slab")
                else:
                    b.set(x,j,z,RIM if j==h and k==4 else "deepslate_tiles")
    # 角上的挑枋接内柱，西北廊接回原有檐口。
    for z in (z0,z1):
        b.fill(c,74,z,d+1,74,z,"dark_oak_log[axis=x]")


def _climb_gallery(b):
    # 图86、图2-2B-84。后殿西北角西出、北折、再西入堂后檐。
    # 主段随三级斜坡升六格。北岔顺坡降到问月楼西廊的合流点。
    def frame(x,z,y,across,post,open_sides=(),step=None):
        cross="x" if across else "z"
        along="z" if across else "x"
        for i in range(-3,4):
            X,Z=(x+i,z) if across else (x,z+i)
            if abs(i)<=2:
                if y>69:b.fill(X,69,Z,X,y-1,Z,"tuff" if abs(i)==2 else STONE)
                b.set(X,y,Z,PALE if abs(i)==2 else
                      "stone_brick_stairs[facing="+step+"]" if step else "polished_andesite")
                if post:b.set(X,y+5,Z,"dark_oak_log[axis="+cross+"]")
            if abs(i)==2 and i not in open_sides:
                if post:
                    b.set(X,y+1,Z,PALE)
                    b.fill(X,y+2,Z,X,y+3,Z,RED)
                    b.set(X,y+4,Z,GREEN)
                else:b.set(X,y+1,Z,"mangrove_fence")
                b.set(X,y+5,Z,"dark_oak_log[axis="+along+"]")
            # 转角以较高的檩瓦为准。脊上不重复铺一层平瓦。
            r=3-abs(i)
            top=y+6+r//2
            for h in range(y+6,top+1):
                if b.get(X,h,Z)=="polished_deepslate":continue
                mat=RIM if i==0 and h==top else "deepslate_tile_slab" if h==top and r%2==0 else "deepslate_tiles"
                b.set(X,h,Z,mat)
        if post and ((across and z in (2863,2882)) or (not across and x in (3773,3795))):
            b.set(x,y+4,z,"lantern[hanging=true]")

    # 图86短格逐段对齐。堂东六分距，后殿西出五分距。长段两折之间七分距。
    # 廊端不占檐柱与穿行面，两折的方角另计。
    for x in range(3765,3785):
        frame(x,2857,75,False,x in (3767,3770,3773,3776,3779,3782),(-2,2) if x>3782 else ())
    for x in range(3784,3803):
        frame(x,2891,69,False,x in (3786,3789,3792,3795,3798,3801),(-2,) if x<3786 else ())
    up=(2885,2884,2876,2875,2867,2866)
    down=(2847,2848,2849,2850,2851,2852)
    for z in range(2847,2894):
        if z<2857:
            y=69+sum(z>=c for c in down)
        else:y=69+sum(z<=c for c in up)
        opened=[]
        if z>=2890:opened.append(2)
        if 2856<=z<=2858:opened.append(-2)
        post=z in (2853,2855,2859,2863,2868,2872,2877,2882,2886,2889,2893)
        frame(3784,z,y,True,post,opened,
              "north" if z in up else "south" if z in down else None)
        # 宽明缝衔接错台的檐枋与护栏。石束腰随踏道层层退进。
        if z in up+down:
            for x in (3782,3786):
                b.set(x,y+4,z,"dark_oak_log[axis=z]")
                b.set(x,y-1,z,"andesite")
    # 西出后殿须先落一级。后檐两列柱之间只有三格，不改后殿柱位。
    b.fill(3802,70,2890,3802,70,2892,"stone_brick_stairs[facing=east]")
    b.fill(3782,70,2893,3786,70,2893,"mangrove_fence")
    for x in (3782,3786):
        b.set(x,70,2893,PALE)
    # 廊中收分一道，原图转折中段有一道横笔，不定门额或门扇。
    for x in (3782,3786):
        b.fill(x,74,2872,x,77,2872,RED)
        b.set(x,73,2872,PALE)
    b.fill(3782,78,2872,3786,78,2872,INK)
    b.fill(3783,77,2872,3785,77,2872,"dark_oak_slab[type=top]")
    _weizao_north_bay(b)
    # 山石沿上段外护，坡脚收小，留出可仰望爬廊的庭地。
    t=Room(b,3784,2856,"s")
    for a,c,r,h,l in ((-7,4,3,6,-1),(-4,9,1,4,0),(-6,13,2,3,0),(5,0,2,6,1),(5,5,1,4,0)):
        _west_limestone(t,a,c,r,h,l)


def hill_hall(b):
    # 以道光三十年图86相对后殿定位，咸丰加长，后记南向五间。
    # 不以同治十三年的两卷殿装修样决定咸丰时的屋顶、床罩或外檐。
    t=Room(b,3748,2864,"s")
    _weizao_ledge(t)
    hall(b,t.x,75,t.z,33,19,bays=5,h=9,base=1,style="garden",roof="juan",interior=False)
    _weizao_inner(t)
    _weizao_north_steps(t)
    _climb_gallery(b)


def _west_palace(b):
    # 西外院与庭园分界。图86北后排、五间排房、西房和院中小房可辨，
    # 独立房的用途、开门方位和室内用具参图2-2B-84值房、朝房作简化。
    b.land(3660,2823,3719,2905)
    _siyi_wall(b,3660,2836,3718,2836,(3696,))
    _siyi_wall(b,3660,2836,3660,2903)
    _siyi_wall(b,3718,2836,3718,2903,(2869,))
    _siyi_wall(b,3660,2903,3768,2903,(3692,3748))
    _siyi_wall(b,3684,2836,3684,2825)
    _siyi_wall(b,3708,2836,3708,2825)
    _siyi_range(b,3696,2827,"s",3,6,(1,),(),"shelf",3)
    _siyi_range(b,3696,2845,"s",5,6,(0,2,4),(1,4))
    _siyi_range(b,3666,2865,"e",5,6,(1,3),(2,3))
    _siyi_range(b,3676,2897,"n",3,6,(1,),())
    _siyi_range(b,3712,2891,"w",3,6,(1,),(1,),"shelf",3)
    # 院中独立三间，借原土坡的高差略抬台明，南入北出。
    hall(b,3697,69,2868,21,11,bays=3,base=2,h=7,roof="gable",style="study",interior=False)
    t=Room(b,3697,2868,"s")
    t.desk(-6,71,0)
    t.fill(5,71,-3,9,71,-2,INK)
    t.fill(5,72,-3,9,72,-2,"light_gray_carpet")
    for a in (-4,4):
        t.fill(a,71,-4,a,74,-2,"birch_trapdoor[open=true,facing=east]")
        t.fill(a,71,-2,a,74,-2,INK)
    # 值房院北门、朝房和通向山台西侧的小门。
    def lane(*points):
        for (x,z),(u,v) in steps(points):
            assert x==u or z==v
            r=1 if x==u else 0
            b.fill(x-r,68,z+r-1,u+r,68,v+1-r,"andesite")
    lane((3696,2829),(3696,2855),(3697,2855),(3697,2891),(3692,2891),(3692,2905))
    lane((3670,2859),(3676,2859),(3676,2894))
    lane((3676,2859),(3697,2859))
    lane((3676,2859),(3676,2838),(3696,2838))
    lane((3676,2885),(3697,2885))
    lane((3676,2855),(3715,2855),(3715,2869),(3726,2869),(3726,2886),(3748,2886))
    lane((3676,2891),(3708,2891))
    # 毗邻南园的东西隔墙。堂前经过一扇便门，南院独立方亭不与廊架相穿。
    lane((3748,2886),(3748,2968))
    lane((3710,2931),(3768,2931))
    lane((3748,2978),(3748,3000),(3724,3000),(3724,2992))
    lane((3724,2992),(3724,2984),(3748,2984))
    _siyi_wall(b,3718,2903,3718,2919)
    _siyi_wall(b,3768,2903,3802,2903)
    _siyi_wall(b,3718,2919,3718,2942,(2931,))
    b.land(3700,2917,3717,2944)
    t=house(b,990.75,1020.75,19,11,3,None,f="e",roof="juan")
    for a in (-8,8):
        t.fill(a,70,-4,a,70,1,"spruce_slab")
        t.fill(a,71,-4,a,72,-3,"spruce_fence")
    t.fill(-1,70,-5,1,74,-5,"spruce_planks")
    t.fill(-1,72,-5,1,73,-5,"white_stained_glass")
    t.fill(-2,69,-7,2,69,-7,"air")
    # 镜绿亭。方形有外檐，东、西各留出通向游廊与院门的空当。
    pavilion(b,3748,69,2931,13,sides=4,h=8)
    for a in (-1,1):
        px=3748+a*6
        b.fill(px,70,2929,px,70,2933,"air")
        b.set(px-a,70,2931,"air")
        b.fill(3748+a*8,69,2930,3748+a*8,69,2932,
               "stone_brick_stairs[facing="+("west" if a>0 else "east")+"]")
        for c in (-4,4):
            b.fill(px-a,70,2931+c-1,px-a,70,2931+c+1,"spruce_slab")
            b.fill(px-2*a,70,2931+c,px-2*a,70,2931+c,"dark_oak_slab")
    # 西廊围成三个边，东头各起一级接入前后殿廊下。
    for z in (2917,2967):
        gallery(b,3768,69,z,3802,z)
        b.fill(3802,70,z-1,3802,70,z+1,"stone_brick_stairs[facing=east]")
    gallery(b,3768,69,2917,3768,2967)
    gallery(b,3718,69,2943,3718,2967)
    gallery(b,3718,69,2967,3768,2967)
    lane((3724,2931),(3724,2946),(3721,2946))
    b.fill(3721,69,2945,3721,69,2947,"stone_brick_stairs[facing=west]")
    # 南轩在折廊外缘。原签与后人释名有出入，按小轩处理，不挂额。
    hall(b,3748,69,2975,15,9,bays=3,base=1,h=7,style="garden",roof="juan",interior=False)
    t=Room(b,3748,2975,"s")
    t.fill(-2,70,-4,2,74,-4,"air")
    t.fill(-2,69,-6,2,69,-6,PALE)
    for a in (-1,1):
        t.fill(a*3,70,3,a*6,70,3,"spruce_slab")
        t.fill(a*6,70,-3,a*6,70,-1,"dark_oak_slab")
    for x,z,d in ((3765,2931,"east"),(3771,2931,"west"),(3748,2964,"south")):
        if x==3748:b.fill(x-1,69,z,x+1,69,z,"stone_brick_stairs[facing=south]")
        else:b.fill(x,69,z-1,x,69,z+1,"stone_brick_stairs[facing="+d+"]")
    pavilion(b,3724,69,2992,11,sides=6)
    # 占黛亭在堂后偏西，靠北山坡。东路横穿西廊接问月楼前甬路。
    t=Room(b,3736,2829,"s")
    for a in range(-11,11):
        for c in range(-9,9):
            if c>=6 and abs(a)<=2:continue
            d=hypot((a+.5*cos(c))*.85,(c+1)*1.02)
            h=min(3,round((9.8-d)*.7+sin((a+c)*.66)*.4))
            if h>0:
                t.fill(a,69,c,a,68+h,c,"dirt")
                t.put(a,68+h,c,"grass_block")
    t.fill(-5,69,-5,5,71,5,"tuff")
    for a in (-1,1):
        _west_limestone(t,5*a,5,2,3,a)
        t.fill(3*a,71,5,5*a,71,5,"andesite")
    pavilion(b,t.x,72,t.z,9,sides=4,h=7)
    for j in range(4):
        t.fill(-2,69,6+j,2,72-j,6+j,"andesite")
        t.fill(-1,72-j,6+j,1,72-j,6+j,"stone_brick_stairs[facing=north]")
    lane((3736,2838),(3736,2844))
    _weizao_turn(b)
    _weizao_foothill(b)
    lane((3736,2844),(3726,2844),(3726,2869))
    b.fill(3781,69,2843,3781,69,2845,"stone_brick_stairs[facing=east]")
    # 上亭后沿入土，取消向山内悬挑的单级。
    t.fill(-1,72,-6,1,72,-6,"air")
    t.fill(-3,73,-4,3,73,-4,"dark_oak_fence")
    garden(b,(995.75,1016.5),(1010,1020),(991,1032),t="oak")
    hill_hall(b)
    _western_service121(b)


def _western_service121(b):
    # 图86与故宫两图。西院东界外的两小格在山堂西径旁，贴旧墙，南头止于小门北。
    # 取单面开向山堂的两间，不借门旁屋再穿西院墙。东檐台阶不压甬路正中。
    t=_siyi_range(b,3721,2860,"e",2,6,(0,1),(),depth=2)
    # 原墙勒脚与门边柱照旧，压入后檐的瓦边以实墙收山，不留面壁的假窗。
    b.fill(3718,69,2853,3718,69,2866,STONE)
    b.set(3718,69,2867,"stripped_spruce_log")
    for u in (-3,3):
        t.fill(u-1,71,-2,u+1,74,-2,"white_terracotta")
    t.fill(0,70,-1,0,74,-1,"stripped_spruce_log")
    t.fill(-5,70,-1,-2,70,-1,"spruce_slab")
    t.fill(2,70,-1,5,70,-1,"dark_oak_slab[type=top]")
    t.put(4,71,-1,"white_carpet")
    # 南园西侧横排。东西向隔墙落在东山墙和原转廊西柱之间，两面踏跺通明间。
    b.land(3678,2952,3698,2962)
    t=_siyi_range(b,3688,2957,"s",3,6,(1,),())
    t.fill(-1,70,-4,1,73,-4,"air")
    t.fill(-2,74,-4,2,74,-4,INK)
    t.fill(-1,69,-6,1,69,-6,"stone_brick_stairs[facing=south]")
    _siyi_wall(b,3698,2955,3715,2955,(3704,))
    b.set(3698,69,2955,PALE)
    b.fill(3702,73,2955,3706,73,2955,"dark_oak_log[axis=x]")
    b.fill(3702,74,2954,3706,74,2956,"deepslate_tile_slab")
    b.fill(3702,74,2955,3706,74,2955,RIM)
    # 接廊只从柱间下一级。西轩南山面留空，墙上小口与轩不在同轴。
    b.fill(3715,69,2946,3715,69,2948,"stone_brick_stairs[facing=east]")

    # 六方亭以西，坡内一长排，偏东两短排，保留三座之间的空隙和山外旧路。
    # 图89不绘最西小框。图86的西侧附屋与浅院短墙见末段 west_court161。
    b.land(3690,2973,3700,2999)
    _siyi_range(b,3695,2986,"e",4,6,(1,2),(1,3))
    # 样088-1、Y007均在横房与长排之间作短接。东排后檐与六方亭分离。
    _siyi_wall(b,3697,2962,3697,2973)
    for x,z in ((3709,2995),(3710,3017)):
        b.land(x-4,z-10,x+4,z+10)
        _siyi_range(b,x,z,"w",3,6,(1,),(2,),depth=3)

    def lane(x,z,u,v):
        # 踏道只补在屋脚、门口和相接的短段，院子保留草地。
        dx,dz=int(x==u),int(z==v)
        b.fill(x-dx,68,z-dz,u+dx,68,v+dz,"andesite")
        b.fill(x,68,z,u,68,v,"stone_bricks")
    lane(3688,2947,3714,2947)
    lane(3688,2947,3688,2951)
    lane(3704,2947,3704,2967)
    lane(3688,2963,3688,2967)
    lane(3703,2967,3704,2967)
    lane(3703,2967,3703,3017)
    for z in (2983,2989):lane(3701,z,3703,z)
    lane(3703,2995,3704,2995)
    lane(3703,3017,3705,3017)
    lane(3703,3006,3724,3006)
    lane(3724,3000,3724,3008)
    b.fill(3703,68,2954,3705,68,2956,PALE)
    # Y007 分出山内屋脚和山外点线。用低土脊收回布房后被地形退让带压平的坡，
    # 保留两侧的草脚，不覆盖西路铺面，也不以院墙代山。高程按原坡起伏推拟。
    crest=((2946,3672,2),(2951,3671,4),(2958,3672,4),(2965,3676,3),
           (2970,3680,4),(2976,3681,3),(2982,3683,3),(2989,3685,2),
           (2994,3686,1),(2999,3688,0))
    for (z,x,h),(end,u,H) in steps(crest):
        for v in range(z,end):
            p=(v-z)/(end-z)
            crown=x+(u-x)*p+.54*sin(.76*v)
            for a in range(round(crown)-7,min(3689,round(crown)+8)):
                n=round(h+(H-h)*p-.61*abs(a-crown)+.29*cos(.68*a+.87*v))
                if n<1 or b.get(a,68,v) or b.get(a,69,v):continue
                if n>1:b.fill(a,69,v,a,67+n,v,"dirt")
                b.set(a,68+n,v,"grass_block")
    # 图86/图2-2B-84。蔚藻堂东转廊北侧的山脚，贴原台明逐级收成低坡。
    # 不在北阶与敞间之间的折路上堆石，廊柱、踏步均沿用。
    _talus121(b,((3767,2854,3),(3770,2854,4),(3773,2853,2),(3775,2854,5),
                 (3779,2854,3),(3781,2852,2)),True)


def _west_court161(b):
    # 图86南短排西侧小框有一分线，山侧只有两格。另核书00005462，不套北排值房签。
    # 保留斜路，西山脚渐收。用南短排北端定位，进深四格、每间三格，东向低檐推拟。
    for z in range(3008,3015):
        b.fill(3697,68,z,3701,68,z,STONE)
        if 3008<z<3014:
            b.fill(3698,68,z,3700,68,z,WOOD)
        for x in (3697,3701):
            if z in (3008,3011,3014):
                b.set(x,69,z,PALE)
                b.fill(x,70,z,x,72,z,"stripped_spruce_log")
                b.fill(3698,73,z,3700,73,z,"dark_oak_log[axis=x]")
            elif x==3701 and z in (3012,3013):
                b.set(x,68,z,WOOD)
                b.set(x,72,z,INK)
            else:
                b.set(x,69,z,STONE)
                b.fill(x,70,z,x,72,z,"white_terracotta")
                if x==3701:
                    b.set(x,70,z,WOOD)
                    b.fill(x,71,z,x,72,z,"white_stained_glass_pane")
            b.set(x,73,z,"dark_oak_log[axis=z]")
    for z in (3008,3014):
        b.fill(3698,69,z,3700,69,z,STONE)
        b.fill(3698,70,z,3700,72,z,"white_terracotta")
        b.fill(3698,74,z,3700,74,z,"white_terracotta")
        b.set(3699,75,z,"white_terracotta")
    b.fill(3698,69,3009,3700,69,3013,"air")
    b.set(3699,72,3011,"lantern[hanging=true]")
    for z in range(3007,3016):
        b.set(3699,76,z,"dark_oak_log[axis=z]")
        b.set(3699,77,z,"deepslate_tiles" if z in (3007,3015) else "deepslate_tile_slab")
        for j in (-1,1):
            for i in range(1,4):
                x,y=3699+j*i,77-i
                b.set(x,y-1,z,"deepslate_tiles" if i==2 else "deepslate_tile_slab[type=top]")
                b.set(x,y,z,"deepslate_tiles" if i==1 else "deepslate_tile_slab")
    # 图89、书00004168两短排西缘有接线，图86又有北横线和小折口。
    # 两短排之间只接西端，自南排山墙顺北檐接小屋。沿用既有夹道和一格低口。
    def cap(x,z,axis):
        b.set(x,73,z,"dark_oak_log[axis="+axis+"]")
        b.set(x,74,z,"deepslate_tile_slab")
    def jamb(x,z,wall=False):
        b.fill(x,70,z,x,72,z,"white_terracotta" if wall else "stripped_spruce_log")
    for z in (2986,3008):
        if z==2986:
            jamb(3700,z,True)
            b.set(3701,69,z,PALE)
            jamb(3701,z)
        else:
            jamb(3706,z,True)
            b.set(3705,69,z,PALE)
        jamb(3705,z)
        for x in (range(3700,3706) if z==2986 else range(3702,3707)):
            cap(x,z,"x")
    for z in (3005,3006,3007):
        if z!=3006:
            jamb(3706,z)
        cap(3706,z,"z")
    # 图86自中排西墙向西折回的细线与山线可分，取比房檐低的院界。
    # 北端收短，不另造第三座门。留出中排阶前通路，南端在小屋东北柱收口。
    b.fill(3701,69,2992,3701,69,3007,STONE)
    b.fill(3701,70,2992,3701,71,3007,"white_terracotta")
    b.fill(3701,72,2992,3701,72,3007,RIM)
    b.fill(3701,73,2992,3701,73,3006,"deepslate_tile_slab")
    b.set(3701,73,3007,"dark_oak_log[axis=z]")
    b.fill(3705,70,2992,3705,71,2992,"white_terracotta")
    b.set(3705,72,2992,RIM)
    b.set(3705,73,2992,"deepslate_tile_slab")
    # 故宫两地盘均示山尾南转，靠小屋西山脚渐收，不动山外石路。
    for z,left,right,crest in ((2998,3687,3688,0),(2999,3687,3689,0),
            (3000,3688,3691,0),(3001,3689,3693,3691),(3002,3690,3694,3692),
            (3003,3691,3695,3693),(3004,3692,3696,3694),(3005,3693,3696,3694),
            (3006,3693,3695,3694),(3007,3694,3696,3695),(3008,3694,3696,0),
            (3009,3695,3696,0),(3010,3695,3696,0),(3011,3696,3696,0)):
        for x in range(left,right+1):
            if x==crest:
                b.set(x,69,z,"dirt")
            b.set(x,69+int(x==crest),z,"grass_block")

def west_court161(A,low,ox=0,oz=0):
    # 末段局部接脚，先核底材。既有柱、台明、铺路与山脚以外地势均不覆写。
    import numpy as np
    from voxel import B
    from blockstates import sid,NAME,PLANT
    from connections import repair
    b=B()
    _west_court161(b)
    a,c=3684,2983
    view=A[c-oz:3019-oz,65-low:81-low,a-ox:3710-ox]
    assert view.shape==(36,16,26)
    buf=view.copy()
    for (x,y,z),s in b.blocks.items():
        p=(z-c,y-65,x-a)
        v=int(view[p])
        if v and v!=sid(s) and not (PLANT[v] or y==68 and NAME[v]=="grass_block"):
            raise ValueError(("西园坡脚",x,y,z,NAME[v]))
        buf[p]=sid(s)
    x,y,z=np.asarray(list(b.blocks),dtype="i4").T
    repair(buf,x-a,y-65,z-c)
    n=int(np.count_nonzero(buf!=view))
    view[:]=buf
    return n

def _talus121(b,stones,north=False):
    # 石背与原有坡体相接。背面稍高，口外散收半石，避开已绘构件及路面。
    for x,z,h in stones:
        for across,deep,cut in ((0,0,0),(-1,0,1),(1,0,2),(0,1,2),(-1,1,3),(0,2,4)):
            u=x+(across if north else -deep)
            v=z+(-deep if north else across)
            if b.get(u,68,v) not in (None,"grass_block","dirt","tuff"):continue
            height=h-cut
            if height<1:continue
            for k in range(height):
                if b.get(u,69+k,v) is None:
                    b.set(u,69+k,v,"tuff" if (u+v+k)%3 else "andesite")
            if (u+v)%3 and b.get(u,69+height,v) is None:
                b.set(u,69+height,v,"andesite_slab")


def _shou_foot(b):
    # 图86标西山口。西坡夹口面也是叠石，向南岔出一支，石脚止于旧有甬路以北。
    t=Room(b,3816,3084,"s")
    for i,j,r,h,k in ((-39,-6,2,4,1),(-37,-3,2,6,-1),(-37,1,2,6,1),
                      (-36,4,2,5,1),(-35,7,2,5,1),(-35,10,2,3,0)):
        _west_limestone(t,i,j,r,h,k)
    for z in range(3091,3102):
        reach=3102-z
        for x in range(3763+(z-3091)//2,3783):
            h=round(min(reach*.51,4.5-abs(x-3774)*.45)+.42*sin(x+z*.8))
            if h>0:
                b.fill(x,69,z,x,68+h,z,"dirt")
                b.set(x,68+h,z,"grass_block")
    for i,j,r,h,k in ((-48,12,2,3,1),(-44,13,2,4,0),(-40,15,2,3,1),
                      (-36,16,2,2,1),(-34,16,1,2,0)):
        _west_limestone(t,i,j,r,h,k)

    # 西山口东壁接主石脊。沿原有石背凸出低石，不侵山口七格甬道。
    _talus121(b,((3796,3079,2),(3795,3081,3),(3795,3084,2),
                 (3794,3087,3),(3796,3090,2),(3797,3092,2)))

    # 中和堂西北、寿山西南麓。图86三格，咸丰样088-1画成一排较密的小格。
    # 沿晚图北侧窄带退入槛窗，按五小格而不坐实开间数或同治“值房”的身份。
    x,z=3772,3122
    hall(b,x,69,z,19,9,bays=5,base=1,h=6,style="service",roof="gable",
         facing="n",interior=False,overhang=1)
    r=Room(b,x,z,"n")
    cols=(-9,-6,-2,2,6,9)
    for v in (-6,6):
        r.fill(-3,69,v,3,69,v,"air")
    _su_face(r,cols,-4,lights=())
    _su_face(r,cols,4,((-1,1),),inset=2)
    for u in cols:
        r.fill(u,74,2,u,74,4,"dark_oak_log[axis=z]")
    for side in (-1,1):
        r.fill(side*9,70,3,side*9,73,3,"air")
        r.fill(side*8,70,-3,side*8,70,0,"spruce_slab")
        r.fill(side*6,70,-3,side*3,70,-3,"spruce_slab[type=top]")
        r.put(side*6,70,-3,WOOD)
        r.put(side*3,70,-3,WOOD)
        r.fill(side*4,74,-4,side*4,74,2,"dark_oak_log[axis=z]")
        r.put(side*4,73,0,"lantern[hanging=true]")
        # 仅留向山脚伸出的短边，不堵东西横路。墙头、坡度与门窗均属推读。
        u=x+side*9
        wall(b,u,69,3118,u,3111 if side<0 else 3109)
        b.set(u,69,3118,PALE)
        b.fill(u,70,3118,u,73,3118,"stripped_spruce_log")
        b.set(u,74,3118,"dark_oak_log[axis=z]")
    b.fill(3771,68,3109,3773,68,3116,"andesite")


def _shou_mound(b):
    # 图86内宫门南。西山口在西土山和石山间，石山隔断正视，东尾向南收。
    # 中和堂与内宫门沿用各自基准轴，御路从堂北折向山脚，不剖开山心。
    path(b,(1020,1056),(1015,1055.75),(1012,1056.25),(1011,1058),
         (1010.75,1061.5),(1011.25,1063),(1013,1064),(1025,1065),(1025,1070),w=7)
    # 门前石地向山北凹口延出短路。东端留出山外余地，不另定东山口券门。
    path(b,(1021,1055.75),(1022.25,1057.25),(1022.25,1059),w=3)
    t=Room(b,3816,3084,"s")
    # 横剖面取北脚、南脚与峰高，土坡和山石分开起伏。
    def ridge(knots,soil):
        for (x,n,s,h),(X,N,S,H) in steps(knots):
            for a in range(x,X):
                r=(a-x)/(X-x)
                lo=round(n+(N-n)*r+.78*sin(a*1.07))
                hi=round(s+(S-s)*r+.94*cos(a*.71))
                if hi<lo:continue
                for c in range(lo,hi+1):
                    v=(c-lo+.5)/(hi-lo+1)
                    mass=(1-abs(2*v-1)**(1.45 if soil else 2.6))**(.77 if soil else .55)
                    cut=.75*sin(a*.83+c*.29)+.35*cos(c*1.86-a*.38)
                    d=max(1,round((h+(H-h)*r)*mass+cut))
                    if soil:
                        t.fill(a,69,c,a,68+d,c,"dirt")
                        t.put(a,68+d,c,"grass_block")
                    else:
                        t.fill(a,69,c,a,68+d,c,"tuff" if (a//5+c//3)%3 else "andesite")
                        if (a+2*c)%7==0:t.put(a,68+d,c,"mossy_cobblestone")
                        if 2<d and (a-c*3)%8==0:t.put(a,69+d,c,"andesite_slab")
    ridge(((-54,-4,3,1),(-48,-7,6,5),(-42,-9,9,7),(-38,-3,10,4),(-35,6,11,2),(-34,10,10,1)),True)
    ridge(((-21,-3,5,2),(-17,-7,8,6),(-9,-8,9,8),(-1,-6,8,10),(6,-4,7,6),
           (11,0,7,4),(16,4,9,7),(21,3,9,5),(26,-2,9,8),(33,0,12,5),
           (38,8,16,3),(44,14,17,1)),False)
    # 两面叠出石峰，峰间保留凹龛和不贯通的石缝。
    for a,c,r,h,l in ((-19,4,2,6,0),(-14,8,2,8,1),(-9,7,2,6,0),(-5,8,3,9,-1),
                      (0,5,3,12,1),(6,6,2,7,0),(14,8,2,5,-1),(20,7,2,9,-1),
                      (27,8,3,8,1),(35,11,2,6,1),(-15,-7,3,7,-1),(-7,-5,2,10,-1),
                      (1,-6,2,8,1),(9,0,2,5,0),(28,0,3,9,1)):
        _west_limestone(t,a,c,r,h,l,1 if c>0 else -1)
    # 图86、图2-2B-84石山东南拖尾。有意沿原有石脊的转折留高低相间的
    # 自然石面，供攀行至东峰；位置与落脚高度属游览推拟，不作有券洞的御路。
    # 高差单位半格。逐层贴着原有山坯起石，不向两侧铺开为整齐台阶。
    def shelf(a,c,dx,dz,levels):
        for half in levels:
            top=68+half//2
            for h in range(69,top+1):
                if t.b.get(t.x+a,h,t.z+c) in (None,"air","andesite_slab"):
                    t.put(a,h,c,"tuff" if (a+c)%3 else "andesite")
            if half%2:t.put(a,top+1,c,"andesite_slab")
            a+=dx
            c+=dz
    shelf(39,16,0,-1,(1,2,3,4,5,6,6,7,7))
    shelf(38,8,-1,0,(8,8,8,8,8,9,10))
    shelf(32,7,0,-1,(11,12,12,12,13))
    shelf(31,3,-1,0,(14,14,14,14,14))
    shelf(27,2,0,-1,(15,16))


def moon_court(b):
    """道光三十年八月二十四日地盘图 86。问月楼前环石，穿山甬路。"""
    x,z=P(1020,985)

    def line(knots,c):
        for (p,u),(q,v) in steps(knots):
            if p<=c<=q:
                return u+round((v-u)*(c-p)/(q-p))
        raise ValueError(c)

    # 先北偏西，再绕西山嘴转东而复归楼前。c 自楼心往南，长路接后殿。
    main=[(10,0),(22,-1),(36,-2),(45,-1),(51,1),(58,3),(63,2),
          (69,-2),(75,-5),(81,-4),(91,-1),(97,0)]
    for c in range(10,96):
        a=line(main,c)
        for u in range(min(-3,a-2),max(3,a+2)+1):
            b.set(x+u,68,z+c,STONE if abs(u-a)==2 else 'andesite' if abs(u-a)<2 else 'grass_block')
    # 西折达爬山廊北岔敞间，东接楼东南的亭前，横路和南北甬路只在环石之南相交。
    cross=[(-29,56),(-27,56),(-22,53),(-18,50),(-14,46),(-3,44),(4,44),(15,45),(27,47),(34,48),(40,48)]
    for a in range(-29,41):
        c=line(cross,a)
        for j in (-1,0,1):
            if abs(a-line(main,c+j))>2:
                b.set(x+a,68,z+c+j,'andesite' if j==0 else 'stone_bricks')

    # 图上两圈皆留白，不能判定是池或花坛。以低矮的围石、原土和稀疏地被表现。
    for i,(u,v) in enumerate(((-13,35),(10,34))):
        for a in range(-9,10):
            for c in range(-8,9):
                r=hypot((a+.35*sin(c+i))/7.6,(c-.51*sin(a*.7))/6.0)
                if r>1.12:continue
                X,Z=x+u+a,z+v+c
                n=(a*17+c*29+23*i)%31
                b.set(X,68,Z,'rooted_dirt' if n<7 else 'moss_block' if r>.54 else 'grass_block')
                if r<.81:
                    if .57<r<.77 and (2<a-c+i<6 or c-a>5):
                        b.set(X,69,Z,'azalea_leaves[persistent=true]')
                    continue
                rock=('andesite','tuff','stone','mossy_cobblestone')[(n//3)%4]
                b.set(X,69,Z,rock if n>=5 else 'andesite_slab')
                if n>22 and r<1.05:
                    b.set(X,70,Z,'stone_slab' if n<29 else 'andesite')

    # 按图中西长东短两组山石的走向，青灰石根从地面起，每层向内收。
    peaks=[(-8,57,4,4,6),(-10,60,5,5,10),(-8,64,5,4,8),(-13,66,5,5,6),
           (-18,68,4,3,4),(-11,69,3,4,5),(-9,66,3,2,4),
           (9,62,4,4,5),(10,65,5,5,8),(14,68,6,4,6),(19,69,3,3,4),(10,72,5,2,4)]
    tops={}
    for k,(u,v,w,d,h) in enumerate(peaks):
        for a in range(u-w,u+w+1):
            for c in range(v-d,v+d+1):
                if abs(a-line(main,c))<=3:continue
                s=hypot((a-u)/w,(c-v)/d)+.08*sin(1.53*c+.94*a)
                if s>1:continue
                m=round(h*(1-.89*s*s))
                if m>=1 and m>tops.get((a,c),(0,0))[0]:
                    tops[a,c]=m,k
    for (a,c),(h,k) in tops.items():
        b.set(x+a,68,z+c,'tuff')
        for j in range(h):
            p=(k+int((a+2*c)/4)+j//3)%8
            mat=('stone','andesite','tuff','andesite','stone','tuff','cobblestone','andesite')[p]
            if h<=3 and p==2:mat='mossy_cobblestone'
            b.set(x+a,69+j,z+c,mat)
        if (a+3*c)%5==0:
            b.set(x+a,69+h,z+c,'andesite_slab')
        if h==1 and (a+c)%4==0:
            b.set(x+a,70,z+c,'oak_leaves[persistent=true]')



# 东南所均用矮硬山，以下按样088-6-1逐扇调柱、装修。室内地坪69，梁底75。
def sash(t,u,U,v):
    # 寝房后檐或不开门的槛窗。只在柱间施作。
    t.fill(u,70,v,U,70,v,STONE)
    t.fill(u,71,v,U,71,v,WOOD)
    t.fill(u,72,v,U,72,v,"white_stained_glass_pane")
    t.fill(u,73,v,U,73,v,WOOD)


def back_sash(t,d,m):
    sash(t,-m,m,-d)
    t.fill(-m,69,-d-2,m,69,-d-2,"air")


def inner_leaf(t,u,start,stop):
    # 板隔分中开门，门洞三格。隔扇有裙板，门楣接梁底。
    t.fill(u,73,start,u,74,stop,WOOD)
    for v in range(start,stop+1):
        if abs(v)<=1:
            continue
        t.put(u,70,v,"stripped_oak_wood")
        t.fill(u,71,v,u,72,v,"birch_trapdoor[open=true,facing=east]")
        if abs(v)==2:
            t.fill(u,70,v,u,74,v,"stripped_oak_log")


def lid_grid(t,u,U,v,V):
    # 木顶格的格眼与糊纸浅底。边枋上接原梁。
    for j in range(v,V+1):
        t.fill(u,74,j,U,74,j,"birch_planks" if (j-v)%3 else "stripped_spruce_log[axis=x]")
    for i in range(u,U+1,3):
        t.fill(i,74,v,i,74,V,"stripped_spruce_log[axis=z]")


def eave_bed(t,u,U,v,V,color,kang=False,hang=True):
    # 床木以橡木色近似。挂檐沿床炕内缘落两抹，前檐与后檐相反。
    t.fill(u,70,v,U,70,V,"bricks" if kang else "stripped_oak_wood")
    t.fill(u,71,v,U,71,V,color+"_carpet")
    outer,inner=(V,v) if v>0 else (v,V)
    if not kang:
        t.fill(u+1,71,outer,U-1,71,outer,"white_carpet")
    if hang:
        t.fill(u,74,inner,U,74,inner,"stripped_oak_log[axis=x]")
        for i in (u,U):
            t.fill(i,74,v,i,74,V,"stripped_oak_log[axis=z]")
            t.fill(i,71,outer,i,73,outer,"stripped_oak_log")
            t.put(i,73,inner,"oak_stairs[half=top,facing="+("west" if i==u else "east")+"]")


def short_wing(b,u,v,f,kind):
    # 面阔两间的东厢与短排房。通用奇数间框架本会把两间收成一间。
    t=minor(b,u,v,11,7,kind,f,1)
    for j in (-3,3):
        t.put(0,70,j,"andesite")
        t.fill(0,71,j,0,74,j,"stripped_spruce_log")
        for i in (-4,1):
            sash(t,i,i+3,j)
    t.fill(0,75,-3,0,75,3,"dark_oak_log[axis="+("z" if f in "sn" else "x")+"]")
    # 向院开一扇，背面贴墙。蔡常在东房南间开门，北间临窗设炕。
    door=2 if f=="w" else -3
    t.fill(door,70,3,door+1,73,3,"air")
    t.fill(-3,69,5,3,69,5,"air")
    t.fill(door,69,5,door+1,69,5,"stone_brick_stairs[facing="+DIR[(t.k+2)%4]+"]")
    # 后阶与院墙同线。恢复墙脚，贴墙旧通道不再穿越卧房。
    t.fill(-3,69,-5,3,69,-5,STONE)
    return t


# 样088-6-1。小房按各院开口重做槛窗、纸隔及踏跺，不把所有明间贯通。
def _su_face(t,cols,v,doors=(),*,lights=None,inset=0):
    # doors 为门洞左右净边，方向取屋内面向檐外。lights 以各间左柱定位。
    line=v-inset
    axis="z" if t.k%2 else "x"
    sign=1 if v>0 else -1
    t.fill(-2,69,v+2*sign,2,69,v+2*sign,"air")
    if inset:
        for a in cols:
            t.fill(a,70,line,a,74,line,"stripped_spruce_log")
        t.fill(cols[0],74,line,cols[-1],74,line,f"dark_oak_log[axis={axis}]")
    for a,c in zip(cols,cols[1:]):
        if inset:
            t.fill(a+1,70,v,c-1,73,v,"air")
        t.fill(a+1,70,line,c-1,70,line,STONE)
        if lights is None or a in lights:
            t.fill(a+1,71,line,c-1,72,line,"white_stained_glass_pane")
            t.fill(a+1,73,line,c-1,73,line,WOOD)
            if c-a>=5:
                t.fill((a+c)//2,71,line,(a+c)//2,72,line,WOOD)
        else:
            t.fill(a+1,71,line,c-1,73,line,"white_terracotta")
        for i,j in doors:
            if not a<i<=j<c:
                continue
            t.fill(a+1,70,line,c-1,72,line,"stripped_spruce_log")
            t.fill(i,70,line,j,72,line,"air")
            t.fill(i,73,line,j,73,line,f"stripped_oak_log[axis={axis}]")
            t.fill(i,74,line,j,74,line,"white_stained_glass_pane")
            face=DIR[(t.k+(2 if sign>0 else 0))%4]
            t.fill(i,69,v+2*sign,j,69,v+2*sign,f"stone_brick_stairs[facing={face}]")


def _su_leaf(t,u,a,c,mid=0):
    # 纸面、下裙与横披用浅色方块表达。仅有墨线的隔断，其开口宽度推拟。
    axis="x" if t.k%2 else "z"
    t.fill(u,70,a,u,70,c,"stripped_oak_wood")
    t.fill(u,71,a,u,72,c,"white_stained_glass")
    t.fill(u,73,a,u,73,c,f"stripped_oak_log[axis={axis}]")
    t.fill(u,74,a,u,74,c,"birch_planks")
    if mid is not None:
        for j in (mid-2,mid+2):
            t.fill(u,70,j,u,74,j,"stripped_oak_log")
        t.fill(u,70,mid-1,u,72,mid+1,"air")
        t.fill(u,74,mid-1,u,74,mid+1,"white_stained_glass_pane")


def _su_corner(b,x,z):
    # 南北墙上小角门，敞开向院。墙脊压住过门枋，门洞净三格。
    b.fill(x,69,z-1,x,72,z+1,"air")
    b.fill(x-1,68,z-1,x+1,68,z+1,PALE)
    for j in (z-2,z+2):
        b.set(x,69,j,"polished_andesite")
        b.fill(x,70,j,x,72,j,"stripped_spruce_log")
    b.fill(x,73,z-2,x,73,z+2,"dark_oak_log[axis=z]")


_SU_FIVE=(-12,-7,-3,3,7,12)
_SU_THREE=(-8,-3,3,8)


def _su_fold(t,v,edge):
    # 样088-6-1 常嫔东房等明间连续四格，留中央通道，两边各一正扇和一折扇。
    # 横披、隔心、下裙与开启角度只取示意。
    for k in (-1,1):
        u=k*edge
        t.fill(u,70,v-1,u,70,v,INK)
        t.fill(u,71,v-1,u,72,v,"white_stained_glass")
        t.put(u,73,v-1,"stripped_spruce_log[axis="+("x]" if t.k%2 else "z]"))
        t.put(u,73,v,"dark_oak_planks")
    t.fill(1-edge,70,v,edge-1,72,v,"air")


def _su_paper(t,x,v,V,a,c):
    # 槛下铺板，隔心糊纸。小框开在靠前檐处，两边门梃上接横披。
    _su_leaf(t,x,v,V,None)
    for i in (a-1,c+1):
        t.fill(x,70,i,x,74,i,"stripped_spruce_log")
    t.fill(x,70,a,x,72,c,"air")
    t.fill(x,74,a,x,74,c,"white_stained_glass_pane")


def _su_chang(b):
    # 常嫔西侧是两墙间的曲折门道。道光总图所见南侧横排未沿用。
    wall(b,3912,69,3017,3912,3053)
    wall(b,3909,69,3053,3940,3053)
    wall(b,3905,69,3047,3912,3047)
    b.fill(3911,68,3006,3937,68,3017,STONE)
    b.fill(3907,68,3000,3909,68,3020,STONE)
    b.fill(3905,68,3037,3911,68,3041,"andesite")
    path(b,(1045,1038),(1045,1039),(1041.5,1039),(1041.5,1044),
         (1041.25,1044),(1041.25,1047.75),(1039.5,1047.75),w=3)
    path(b,(1041.25,1044.5),(1045,1044.5),(1045,1042.5),w=3)
    path(b,(1045,1044.5),(1045,1048),(1046.25,1048),w=3)
    _su_corner(b,3905,3039)
    _su_corner(b,3912,3026)
    # 南面明间开门。后檐东次小框断线，试作闭合双扇，西次有贯线取槛窗。
    # 正房西山与西角门墙平，东山抵东界；五间原柱跨24另接四格墙，今五间足跨。
    t=minor(b,1045.5,1041,29,9,None,n=5)
    cols=(-14,-9,-3,3,9,14)
    t.fill(-15,69,-5,-15,69,5,"air")
    _su_face(t,cols,-4,((5,6),),lights=(-9,))
    for i,side in ((5,"left"),(6,"right")):
        for y,half in ((70,"lower"),(71,"upper")):
            t.put(i,y,-4,f"spruce_door[facing=north,half={half},hinge={side},open=false]")
    t.fill(5,72,-4,6,72,-4,"stripped_oak_log[axis=x]")
    _su_face(t,cols,4,((-1,1),))
    _su_sidelight(t,4,(-2,-2),(2,2))
    # 明间两侧各一短框。东尽间隔断另有北、南窄框及中间长框。
    # 北框挨低铺，不再开通，采用南框推作偏门。各框内隔心的纹样不详。
    # 西尽间仅一条通线，隔断材质和入口未题。保留西侧通行，明间两口后移一格。
    _su_leaf(t,-9,-3,3)
    for i in (-3,3):
        _su_paper(t,i,-3,3,-1,0)
    _su_paper(t,9,-3,3,1,2)
    t.fill(9,70,-2,9,74,-2,"stripped_spruce_log")
    t.fill(9,71,-1,9,72,-1,"birch_trapdoor[facing=east,open=true]")
    t.put(9,73,-3,"spruce_planks")
    t.put(9,73,-1,"spruce_planks")
    # 后门是原有推测。窗下槛连续，门两扇间保持可开。增补分开的内檐糊纸横披。
    for a,c in ((-8,-4),(4,8)):
        t.fill(a,74,-4,c,74,-4,"birch_planks")
    t.fill(-6,70,-3,-4,70,-3,"spruce_slab[type=top]")
    t.put(-6,70,-3,WOOD)
    t.put(-4,70,-3,WOOD)
    t.put(-6,71,-3,"flower_pot")
    # 西端纵线带点，东端后檐横线带点。取顺山与后檐两种低铺，床炕不定。
    t.fill(-13,70,-3,-12,70,3,WOOD)
    t.fill(-13,71,-3,-12,71,3,"gray_carpet")
    t.fill(-13,71,-3,-12,71,-3,"white_carpet")
    resident_room(t,10,13,"light_blue")
    t.fill(-2,70,-3,2,70,-3,"dark_oak_slab[type=top]")
    for i in (-2,2):
        t.put(i,70,-3,"dark_oak_stairs[half=top,facing="+("west" if i<0 else "east")+"]")
    t.put(-1,71,-3,"flower_pot")
    for u in (-6,6):
        t.fill(u,74,-3,u,74,3,"dark_oak_log[axis=z]")
        t.put(u,73,1,"lantern[hanging=true]")
    # 东南角三间题“女子住”，门向西。说帖“东西房三间”未写“各”。
    # 底样东厢三间南山抵院界，东后檐与边墙共线。西侧无另一排房。
    r=minor(b,1048.25,1048.25,25,7,None,"w")
    posts=(-12,-5,5,12)
    for v,j in ((-3,-5),(3,5)):
        r.fill(-3,69,j,3,69,j,"air")
        _su_face(r,posts,v,((-2,2),) if v>0 else (),lights=() if v<0 else None)
    _su_fold(r,3,3)
    for i in (-5,5):
        _su_leaf(r,i,-2,2)
        r.fill(i,74,-3,i,74,3,"dark_oak_log[axis=x]")
    # 题女子住，次间以顺山低铺示意，不往此处增搭火炕。
    for k in (-1,1):
        r.fill(k*10,70,-2,k*11,70,2,WOOD)
        r.fill(k*10,71,-2,k*11,71,2,"light_gray_carpet")
        r.fill(k*10,71,-2,k*11,71,-2,"white_carpet")
        r.fill(k*7,70,-2,k*9,70,-2,"spruce_slab[type=top]")
        r.put(k*9,70,-2,WOOD)
        r.put(k*9,71,-2,"birch_slab")
    r.fill(-3,70,-2,3,70,-2,"spruce_slab[type=top]")
    for i,face in ((-3,"north"),(3,"south")):
        r.put(i,70,-2,f"spruce_stairs[half=top,facing={face}]")
    r.put(2,71,-2,"flower_pot")
    r.fill(0,74,-3,0,74,3,"dark_oak_log[axis=x]")
    r.put(0,73,0,"lantern[hanging=true]")
    b.fill(3928,68,3040,3932,68,3042,STONE)


def _su_cai(b):
    # 蔡常在正房三间。明间做木顶格，左右后檐短线只配低铺。
    t=minor(b,1044.75,1025,17,9,None)
    # 图90前檐明间门两旁短划，后檐通线无窗记。两内门偏前，不贯穿低铺。
    _su_face(t,_SU_THREE,-4,lights=())
    _su_face(t,_SU_THREE,4,((-1,1),))
    for i in (-3,3):
        _su_paper(t,i,-3,3,1,2)
        x=i//3
        t.put(2*x,70,4,STONE)
        t.fill(2*x,71,4,2*x,72,4,"white_stained_glass")
        t.fill(4*x,70,3,5*x,70,3,"spruce_slab[type=top]")
        t.put(4*x,70,3,WOOD)
        t.put(4*x,71,3,"flower_pot" if x<0 else "light_gray_carpet")
    lid_grid(t,-3,3,-3,3)
    # 明间前门内收，顶格下加横披，灯只挂在次间前侧，不占两道偏门。
    for i in (-6,6):
        t.fill(i,74,-4,i,74,4,"dark_oak_log[axis=z]")
        t.put(i,73,1,"lantern[hanging=true]")
    # 顶格止于明间。后壁下置低案，两次间无顶格，低铺概括原图带点短线。
    t.fill(-1,70,-3,1,70,-3,"dark_oak_slab[type=top]")
    for i in (-1,1):
        t.put(i,70,-3,INK)
    t.put(1,71,-3,"flower_pot")
    resident_room(t,-7,-4,"gray")
    resident_room(t,4,7,"light_gray")
    # 北间朱线约占半间，图边的“共添”只列搭炕一铺。以短砖台表示，不推火道。
    r=short_wing(b,1047.75,1029.5,"w",None)
    _su_face(r,(-5,0,5),-3,lights=())
    _su_face(r,(-5,0,5),3,((2,3),))
    _su_sidelight(r,3,(1,1),(4,4))
    # 东房北间一短划在朱线旁，北段临炕收窗、南段留墙。南间小门带双侧窗。
    r.fill(-4,71,3,-1,73,3,"white_terracotta")
    _su_sidelight(r,3,(-3,-2))
    r.fill(-2,74,-3,-2,74,3,"dark_oak_log[axis=x]")
    r.put(-2,73,0,"lantern[hanging=true]")
    # 朱线北侧一铺的沿面与侧案。火路及灶口不详。
    r.fill(-3,70,-2,-3,70,2,"polished_granite")
    _su_leaf(r,0,-2,2)
    r.fill(-4,70,-2,-4,70,2,"bricks")
    r.fill(-4,71,-2,-3,71,2,"gray_carpet")
    r.fill(-4,71,-2,-4,71,-1,"white_carpet")
    r.put(-4,71,1,"dark_oak_slab")
    r.fill(-2,70,-2,-1,70,-2,WOOD)
    r.put(-1,71,-2,"spruce_slab")
    r.fill(2,70,-2,4,70,-2,"spruce_slab[type=top]")
    r.put(4,70,-2,WOOD)
    r.put(4,71,-2,"flower_pot")
    # 门外旧院墙与厢房贴得很近，北、南山墙均抵东界，背后不辟通道。
    for zz in (2961,2971):
        b.fill(3938,69,zz,3940,73,zz,"white_terracotta")
        b.fill(3938,74,zz,3940,74,zz,"deepslate_tile_slab")
    # 图90未题南房东山短墙至李院的角门。旧稿的口子略宽，补梃和过门枋。
    _su_corner(b,3940,2996)
    # 东南所地盘另绘南侧三间，门在南檐。说帖未列入蔡常在名下。
    q=minor(b,1044.75,1034,17,7,None)
    _su_face(q,_SU_THREE,-3,lights=())
    _su_face(q,_SU_THREE,3,((-1,1),(6,7)))
    _su_sidelight(q,3,(-2,-2),(2,2),(4,5))
    _su_leaf(q,3,-2,2,None)
    wall(b,3932,69,2986,3940,2986)
    path(b,(1044.75,1035.25),(1044.75,1038),w=3)


def jia_lodging(b):
    # 样088-6-1，西山与两处角门同线。五间约占东西院宽的四百比四百九十。
    # 北夹道在成嫔南房背后，不能以佳院前面的角门兼作北夹道口。
    wall(b,3900,69,3054,3900,3061)
    wall(b,3900,69,3073,3900,3100)
    wall(b,3926,69,3061,3932,3061)
    for z in (3057,3083):
        _su_corner(b,3900,z)
        # 双扇贴内侧门框。扇幅和木色均推拟。
        for j in (z-2,z+2):
            b.fill(3901,69,j,3901,72,j,"dark_oak_planks")
            b.fill(3901,70,j,3901,71,j,"spruce_planks")
    t=minor(b,1042.25,1054.75,27,13,None,n=5)
    cols=(-13,-8,-3,3,8,13)
    _su_face(t,cols,-6,lights=())
    _su_face(t,cols,6,((-1,1),(-5,-4)),inset=2)
    for i in cols:
        t.fill(i,74,4,i,74,6,"dark_oak_log[axis=z]")
    _su_fold(t,4,2)
    _su_sidelight(t,4,(-7,-6))
    # 说帖明两间顶格，取西次和明间。西次与明间之间双实线无框，西两间另入。
    lid_grid(t,-8,3,-5,3)
    _su_full_panel(t,-3,-5,3)
    _su_paper(t,-8,-5,3,-1,0)
    _su_paper(t,8,-5,3,-1,0)
    # 西尽后部短框在内线，外檐不另开窗。取板心下裙、中央一道可入的短隔。
    t.fill(-12,70,-4,-9,70,-4,WOOD)
    t.fill(-12,71,-4,-9,72,-4,"white_stained_glass")
    t.fill(-12,73,-4,-9,73,-4,"stripped_oak_log[axis=x]")
    t.fill(-12,74,-4,-9,74,-4,"birch_planks")
    t.fill(-11,70,-4,-10,72,-4,"air")
    # 后檐两处墨点同南房，低铺只表示位置。两处朱线床与西炕依图旁批和说帖试作挂檐。
    for a,c in ((-7,-4),(9,12)):
        t.fill(a,70,-5,c,70,-4,WOOD)
        t.fill(a,71,-5,c,71,-4,"gray_carpet")
        t.fill(a,71,-5,a,71,-4,"white_carpet")
    eave_bed(t,-2,2,-5,-4,"cyan")
    eave_bed(t,9,12,2,3,"light_blue")
    eave_bed(t,-12,-9,2,3,"light_gray",kang=True)
    for i in (-1,1):
        t.fill(8*i,74,-2,10*i,74,-2,"dark_oak_log[axis=x]")
    for a in (-10,-5,0,10):
        t.fill(a,74,-2,a,74,0,"dark_oak_log[axis=z]")
        t.put(a,73,0,"lantern[hanging=true]")

    # 南房北向三间，后檐随院界，井在东尽间以南。北面门框偏东，两道短划在其西。
    r=minor(b,1042.5,1062.25,17,7,None,f="n")
    _su_face(r,_SU_THREE,-3,lights=())
    _su_face(r,_SU_THREE,3,((-1,0),))
    _su_sidelight(r,3,(1,2))
    for i in (-3,3):
        _su_paper(r,i,-2,2,-1,0)
    for i in (-7,6):
        r.fill(i,70,-2,i+1,70,2,WOOD)
        r.fill(i,71,-2,i+1,71,2,"light_gray_carpet")
        r.fill(i,71,2,i+1,71,2,"white_carpet")
    r.fill(-3,74,0,3,74,0,"dark_oak_log[axis=x]")
    r.put(0,73,0,"lantern[hanging=true]")


def cheng_lodging(b):
    # 成嫔北房西三间与东两间分户，挂檐床分在西三间之中和东尽间。
    t=minor(b,1037.5,1039.5,25,9,None,n=5)
    # 西三间明间四连格，东两间小框两侧有短划。后檐墨线连贯，不比照前面开窗。
    _su_face(t,_SU_FIVE,-4,lights=())
    _su_face(t,_SU_FIVE,4,((-6,-4),(5,5)))
    _su_sidelight(t,4,(4,4),(6,6))
    for i in (-6,-4):
        t.put(i,74,4,"stripped_oak_log")
        t.fill(i,70,3,i,70,3,INK)
        t.fill(i,71,3,i,72,3,"white_stained_glass")
        t.put(i,73,3,"dark_oak_log[axis=z]")
    t.fill(3,70,-3,3,74,3,"white_terracotta")
    for i in (-7,-3,7):
        _su_leaf(t,i,-3,3,1)
    eave_bed(t,-6,-4,-3,-2,"light_gray")
    eave_bed(t,8,11,-3,-2,"light_gray")
    resident_room(t,4,6,"gray")
    resident_room(t,8,11,"gray",True)
    # 北界另留一角门。两院贴近，东山台明收窄一格，门内沿山墙入院。
    t.fill(13,69,-5,13,69,5,"air")
    t.fill(13,68,-6,14,68,6,PALE)
    wall(b,3906,69,3002,3906,3000)
    wall(b,3906,69,3000,3909,3000)
    b.fill(3907,69,3000,3908,72,3000,"air")
    for i in (3906,3909):
        b.fill(i,70,3000,i,72,3000,"stripped_spruce_log")
    b.fill(3906,73,3000,3909,73,3000,"dark_oak_log[axis=x]")
    # 七间南房。依粗界分作二、三、二，分别向北开门。中组三间题女子住。
    r=minor(b,1037,1050.5,35,7,None,f="n",n=7)
    cols=(-17,-12,-8,-3,3,8,12,17)
    _su_face(r,cols,-3,lights=())
    # 北向，东西两组的小框均在靠明间一间，框两侧有短划。中组四格，西旁二划。
    _su_face(r,cols,3,((-10,-10),(-1,1),(10,10)))
    _su_sidelight(r,3,(-11,-11),(-9,-9),(9,9),(11,11),(2,2))
    for i in (-8,8):
        _su_leaf(r,i,-2,2,None)
    _su_paper(r,-3,-2,2,0,1)
    _su_paper(r,3,-2,2,-1,0)
    # 西次组、东尽间的短纵线和中组东间的短横线。
    for a,c in ((-16,-15),(6,7)):
        r.fill(a,70,-2,c,70,2,WOOD)
        r.fill(a,71,-2,c,71,2,"gray_carpet")
    r.fill(-7,70,-2,-4,70,-1,WOOD)
    r.fill(-7,71,-2,-4,71,-1,"light_gray_carpet")


_SU_WIDE=(-16,-10,-4,4,10,16)


def _su_side(b,side,z,tea):
    # 二间短屋的背檐靠墙。茶院两座的开门互错，药院图只见分格，保留原来的进院门位。
    facing="e" if side<0 else "w"
    # 图90两院短厢墨线长度近同。两院皆二间，各占横屋面阔约四成。
    a=6
    t=minor(b,1051.5+3.5*side,z/4+288,2*a+1,7,None,facing,1)
    for v in (-3,3):
        t.put(0,70,v,"andesite")
        t.fill(0,71,v,0,74,v,"stripped_spruce_log")
    t.fill(0,75,-3,0,75,3,"dark_oak_log[axis=x]")
    door=2 if tea or side>0 else -3
    t.fill(-4,69,5,4,69,5,"air")
    t.fill(-3,69,-5,3,69,-5,"air")
    # 单层房后檐的台明紧接院墙，收回木构默认的背阶和门口。
    t.fill(1-a,69,-4,a-1,69,-4,STONE)
    t.fill(1-a,70,-4,a-1,72,-4,"white_terracotta")
    _su_face(t,(-a,0,a),-3,lights=())
    _su_face(t,(-a,0,a),3,((door,door+1),))
    # 六格一间，扣掉门口与两边立柱，开间上沿有横披。
    for u in (-6,0,6):
        t.fill(u,74,-3,u,74,3,"dark_oak_log[axis=x]")
    if tea:
        # 题签两侧房的小门分南北，门上下的短划按两旁槛窗。
        _su_sidelight(t,3,(1,1),(4,5))
        t.fill(-3,74,-3,-3,74,3,"dark_oak_log[axis=x]")
        t.put(-3,73,0,"lantern[hanging=true]")
    _su_leaf(t,0,-2,2)
    # 封尽间贴墙处的窄缝，隔扇内两间相通。两院题签不能指定茶灶、药柜所在。
    ends=(-a,a)
    for a in ends:
        t.fill(a,69,-4,a,69,-3,STONE)
        t.fill(a,70,-4,a,73,-3,"white_terracotta")
        t.fill(a,74,-4,a,74,-3,"deepslate_tile_slab")
    # 两厢只用素木矮凳示意可坐处。茶院未画门的一间，窗旁收实。
    if tea:
        t.fill(-5,71,3,-1,73,3,"white_terracotta")
        _su_sidelight(t,3,(-4,-2))
    t.fill(-4,70,-2,-2,70,-2,"spruce_slab")


# 图90两横屋分间相近。与抱厦共三间对缝，两山靠墙。
_SU_SERVICE=(-17,-10,-3,3,10,17)


def _su_bays(t,d,porch=False):
    # 两横屋与抱厦共用近等五开间的内三跨。移排架时连同梁头与托木一并归缝。
    def member(u,y,v):
        x,z=t.pt(u,v)
        return t.b.get(x,y,z) or "air"
    for side in (-1,1):
        for a,c in (((4,3),) if porch else ((4,3),(11,10))):
            a*=side
            c*=side
            for v in range(1-d,d):
                for y in (75,76):
                    left,right=member(a,y,v),member(c,y,v)
                    t.put(a,y,v,right)
                    t.put(c,y,v,left)
            for j in (-1,1):
                v=j*d
                t.fill(a,70,v,a,73,v,"air")
                t.put(a,74,v,"spruce_planks")
                t.put(a,75,v,"dark_oak_log[axis=x]")
                t.put(c,70,v,"andesite")
                t.fill(c,71,v,c,74,v,"stripped_spruce_log")
                t.put(c,75,v,"dark_oak_log[axis=z]")
                for y in (74,75):
                    row=[member(a+k,y,v+j) for k in (-1,0,1)]
                    t.put(a+side,y,v+j,"air")
                    for k,part in enumerate(row,-1):
                        t.put(c+k,y,v+j,part)


def _su_opening(t):
    # 收扇靠明间两柱内侧，不压檐柱。明间仍留五格净宽。
    for u in (-3,3):
        t.put(u,70,2,INK)
        t.fill(u,71,2,u,72,2,"white_stained_glass")
        t.put(u,73,2,"stripped_spruce_log[axis=z]")


def _su_tea(b):
    # 样088-6-1前檐柱线内尚有一线，按门扇退入两格、檐下横通处理。
    # 明间四连格，东西尽间各一个偏东小框，框西各有两短划。后檐不画窗。
    t=minor(b,1051.5,1054.5,35,11,None,n=5)
    _su_bays(t,5)
    t.fill(-3,69,-7,3,69,-7,"air")
    t.fill(-16,69,-6,16,69,-6,STONE)
    t.fill(-16,70,-6,16,72,-6,"white_terracotta")
    _su_face(t,_SU_SERVICE,-5,lights=())
    doors=((-12,-11),(-2,2),(14,15))
    t.fill(-3,69,7,3,69,7,"air")
    _su_face(t,_SU_SERVICE,5,doors,inset=2)
    _su_opening(t)
    # 明间按四格门全开。两梢门各靠所在开间东端，西边留槛窗。
    for i in (-15,11):
        t.fill(i,70,3,i+1,70,3,STONE)
        t.fill(i,71,3,i+1,72,3,"white_stained_glass_pane")
        t.fill(i,73,3,i+1,73,3,"stripped_oak_log[axis=x]")
    for i in _SU_SERVICE:
        t.fill(i,74,3,i,74,5,"dark_oak_log[axis=z]")
    for u in (-10,10):
        _su_leaf(t,u,-4,2,None)
    # 横房正中间缝依前廊排架，尽间仍由檐下分门入室。
    for u in (-3,3):
        t.fill(u,70,-1,u,74,-1,"stripped_spruce_log")
        t.fill(u,74,-5,u,74,3,"dark_oak_log[axis=z]")
    t.fill(-10,74,-1,10,74,-1,"dark_oak_log[axis=x]")
    # 廊内两梢分门，挂灯靠内檐前一步，保留两处门旁的光口。
    for i in (-12,14):
        t.fill(i,74,-1,i,74,2,"dark_oak_log[axis=z]")
        t.put(i,73,1,"lantern[hanging=true]")
    for u in (-7,7):
        t.put(u,73,-1,"lantern[hanging=true]")
    for u in (-15,12):
        t.fill(u,70,-4,u+3,70,-4,"spruce_slab")
    # 东厢南山在东墙角门以北，北山外留出横屋小门到院中的通道。
    _su_side(b,-1,3084,True)
    # 样088-6-1 两厢南北山均不取齐。东厢稍北，北山台明内收，
    # 檐下压实为地坪，保留从横屋东小门西折进院的平路。
    _su_side(b,1,3083,True)
    b.fill(3960,69,3076,3967,69,3076,"air")
    b.fill(3960,68,3076,3967,68,3076,"andesite")


def _su_pharmacy(b):
    # 样088-6-1 横五间和南抱厦三间同缝。图仅画轮廓，留旧稿南北门通行，
    # 在抱厦外檐开南门，不把两山的空隙另当作两条穿院甬路。
    t=minor(b,1051.5,1063,35,9,None,n=5)
    _su_bays(t,4)
    r=minor(b,1051.5,1065,21,7,None)
    _su_bays(r,3,True)
    t.fill(-3,69,-6,3,69,-6,"air")
    _su_face(t,_SU_SERVICE,-4,((-1,1),),lights=(-10,3))
    r.fill(-3,69,5,3,69,5,"air")
    _su_face(r,_SU_SERVICE[1:-1],3,((-2,2),))
    _su_opening(r)
    t.fill(-10,69,3,10,69,6,STONE)
    t.fill(-9,70,4,9,74,5,"air")
    for u in _SU_SERVICE[1:-1]:
        t.put(u,70,4,"andesite")
        t.fill(u,71,4,u,74,4,"stripped_spruce_log")
        t.fill(u,74,4,u,74,6,"dark_oak_log[axis=z]")
    # 两梢另有一格被抱厦后檐的台明切开，按图将前墙收到抱厦边柱。
    for i in (-11,11):
        t.put(i,70,4,STONE)
        t.fill(i,71,4,i,74,4,"white_terracotta")
    for v in (4,5):
        t.fill(-10,74,v,10,74,v,"dark_oak_log[axis=x]")
        t.fill(-10,75,v,10,75,v,"dark_oak_log[axis=x]")
        for i in _SU_SERVICE[1:-1]:
            t.put(i,75,v,"dark_oak_log[axis=z]")
    for i in (-1,1):
        # 保留两梢间的轻隔，家具只取素凳，不据院名设成药局。
        _su_paper(t,10*i,-3,3,0,2)
        t.fill(i*12,70,-3,i*15,70,-3,"spruce_slab")
        t.put(i*7,73,5,"lantern[hanging=true]")
        # 接缝外侧补短槛，折角不留墙缝。
        t.fill(10*i,70,5,10*i,73,5,"stripped_spruce_log")
        _su_side(b,i,3130 if i<0 else 3129,False)
    # 抱厦两次间同横屋通缝。南面只作低槛及横披，具体扇式无详图。
    for i in (-7,7):
        r.fill(i,74,-3,i,74,3,"dark_oak_log[axis=z]")
    for a,c in ((-9,-4),(4,9)):
        r.fill(a,73,3,c,73,3,"stripped_oak_log[axis=x]")
        r.fill(a,74,3,c,74,3,"birch_fence")


def _su_tea_well(b):
    # 角门、影壁、井同轴。图90影壁长约一间，较井圈宽约一倍。
    # 方井外砌短石沿，仅以深色玻璃隔出封底浅井，翻盖能合拢，不另添井亭。
    x,z=P(1057.25,1061)
    _su_corner(b,x-5,z)
    b.fill(x-6,68,z-1,x-3,68,z+1,PALE)
    for side in (-1,1):
        v=z+2*side
        b.fill(x-6,69,v,x-4,69,v,"polished_andesite")
        b.fill(x-6,70,v,x-4,72,v,"stripped_spruce_log")
        b.fill(x-6,73,v,x-4,73,v,"dark_oak_log[axis=x]")
        b.fill(x-6,73,z-1,x-6,73,z+1,"dark_oak_log[axis=z]")
        b.fill(x-4,73,z-1,x-4,73,z+1,"dark_oak_log[axis=z]")
        # 井到夹门的路分走影壁两端，避免踏上壁座。
        b.fill(x-3,68,z+side,x-3,68,z+5*side,"andesite")
        b.fill(x-3,68,z+5*side,x+3,68,z+5*side,"andesite")
        b.fill(x+3,68,z,x+3,68,z+5*side,"andesite")
    # 图90按角门到井的总长分段，影壁轴心略过半程。
    x+=1
    wall(b,x,69,z-3,x,z+3)
    b.fill(x,69,z-3,x,69,z+3,"polished_andesite")
    b.fill(x,70,z-3,x,70,z+3,STONE)
    b.fill(x,71,z-2,x,72,z+2,"white_terracotta")
    for v in (z-3,z+3):
        b.fill(x,71,v,x,72,v,"polished_andesite")
    for i in (-1,1):
        b.fill(x+i,69,z-3,x+i,69,z+3,"stone_brick_slab")
        b.fill(x+i,73,z-3,x+i,73,z+3,"deepslate_tile_slab[type=top]")
    x+=5
    b.fill(x-2,68,z-2,x+2,68,z+2,"polished_andesite")
    for k in (-1,1):
        b.fill(x+k,66,z-1,x+k,69,z+1,STONE)
        b.fill(x,66,z+k,x,69,z+k,STONE)
        b.fill(x+k,69,z-1,x+k,69,z+1,PALE)
        b.set(x,69,z+k,PALE)
        b.fill(x-1,69,z+2*k,x+1,69,z+2*k,"stone_brick_slab")
        for j in (-1,1):
            b.set(x+k,69,z+j,"chiseled_stone_bricks")
    b.set(x,66,z,"blue_stained_glass")
    b.set(x,67,z,"cave_air")
    b.set(x,68,z,"black_stained_glass")
    b.set(x,69,z,"dark_oak_trapdoor[half=top,open=true,facing=west]")


def _su_service(b):
    # 两列横房两头抵墙。山墙与院墙相贴，墙顶不横穿山面。
    _su_tea(b)
    _su_pharmacy(b)
    for u in (3932,3968):
        for z,d in ((3066,5),(3100,4)):
            b.fill(u,69,z-d,u,69,z+d,STONE)
            b.fill(u,70,z-d,u,73,z+d,"white_terracotta")
            b.fill(u,74,z-d,u,74,z+d,"deepslate_tile_slab")
    _su_tea_well(b)


def _su_medicine_gate(b):
    # 样088-6-1南墙内方框，南入、东折。北边短划取槛窗，顶式推拟。
    x,z=P(1051.5,1074.25)
    b.fill(x-3,69,z+2,x+3,74,z+4,"air")
    hall(b,x,69,z,7,7,bays=1,roof="gable",style="service",base=0,h=6,
         overhang=1,interior=False)
    t=Room(b,x,z,"s")
    t.fill(-2,69,-3,2,69,-3,STONE)
    t.fill(-2,70,-3,2,71,-3,"white_stained_glass_pane")
    # 北檐三划取三扇槛窗。南口并列两框，扇叶收向门内两侧。
    for i in (-1,1):
        t.fill(i,70,-3,i,71,-3,"stripped_spruce_log")
        t.fill(2*i,69,1,2*i,71,2,"dark_oak_planks")
        t.put(2*i,70,1,"stripped_spruce_log")
    t.fill(-2,72,-3,2,72,-3,WOOD)
    t.fill(3,69,-1,3,71,1,"air")
    for i in (-2,2):
        t.fill(i,69,3,i,72,3,"stripped_spruce_log")
        t.fill(3,69,i,3,72,i,"stripped_spruce_log")
    # 东口单框短于南边双框。门边收进一格，东净二格，南净三格。
    t.fill(3,69,1,3,72,1,"stripped_spruce_log")
    t.fill(3,72,-1,3,72,0,"dark_oak_log[axis=z]")
    t.fill(-1,72,3,1,72,3,"dark_oak_log[axis=x]")
    t.fill(-1,68,0,1,68,4,PALE)
    t.fill(1,68,-1,4,68,1,PALE)
    t.fill(0,73,-3,0,73,3,"dark_oak_log[axis=z]")
    t.put(0,72,-1,"lantern[hanging=true]")


def _su_shed(t,cols):
    # 样088-1的灰棚。只取可读的短边和柱距，向里靠墙搭浅披。
    a,c=cols[0],cols[-1]
    axis="z" if t.k%2 else "x"
    cross="x" if t.k%2 else "z"
    t.fill(a,68,1,c,68,5,"andesite")
    for u in cols:
        t.put(u,69,5,"polished_andesite")
        t.fill(u,70,5,u,72,5,"stripped_spruce_log")
        t.fill(u,73,1,u,73,5,f"dark_oak_log[axis={cross}]")
    for j in (1,5):
        t.fill(a,73,j,c,73,j,f"dark_oak_log[axis={axis}]")
    t.fill(a,74,1,c,74,3,"andesite")
    t.fill(a,74,4,c,74,6,"polished_andesite_slab")
    for u in (a,c):
        t.fill(u,69,1,u,69,4,STONE)
        t.fill(u,70,1,u,72,4,"white_terracotta")


def _su_sidelight(t,v,*spans):
    # 短划在小门框两旁或偏一侧，低槛不断。扇数和横披颜色只作示意。
    lintel="stripped_oak_log[axis="+("z]" if t.k%2 else "x]")
    for a,c in spans:
        t.fill(a,70,v,c,70,v,STONE)
        t.fill(a,71,v,c,72,v,"white_stained_glass_pane")
        t.fill(a,73,v,c,73,v,lintel)


def _su_east_yard(b):
    # 样088-1。五间值房西山抵夹院，过门在东梢外、与前檐同线。
    fence(b,(1064,979),(1074,979),(1074,1016),(1064,1016))
    through(b,1065.25,1016,1)
    # 南门折东入，与东所中段隔墙不另开门。两排灰棚之间的横界在图89可辨，
    # 小门仅据图86早期夹院在中段留口，不作咸丰确证。
    wall(b,4010,69,2912,4010,2903)
    wall(b,4000,69,2903,4010,2903)
    _su_corner(b,4010,2907)
    _su_corner(b,4040,2842)
    framed_way(b,4005,69,2912)
    wall(b,4000,69,2820,4040,2820)
    through(b,1068.5,993,1)
    framed_way(b,4018,69,2820)
    path(b,(1067,1017.75),(1065.25,1017.75),(1065.25,1014.75),(1071.5,1014.75),(1071.5,1006),
         (1073.25,1006),(1073.25,999),(1068.5,999),(1068.5,991.5),
         (1073.25,991.5),(1073.25,981),w=3)
    path(b,(1073.25,998.5),(1074,998.5),w=3)
    for v in (982,989,1001):
        _,z=P(1068.5,v)
        wall(b,4000,69,z+4,4002,z+4)
        wall(b,4034,69,z+4,4040,z+4)
        b.fill(4001,69,z-4,4001,73,z+3,"white_terracotta")
        t=minor(b,1068.5,v,33,9,None,n=5)
        for j in (-6,6):
            t.fill(-3,69,j,3,69,j,"air")
        _su_face(t,_SU_WIDE,-4,lights=())
        _su_face(t,_SU_WIDE,4,((-12,-11),(-1,1),(14,15)))
        _su_sidelight(t,4,(-15,-14),(11,12),(-3,-2),(2,3))
        through(b,1073.25,v+1,1)
        framed_way(b,4037,69,z+4)
        # 两梢另开门。铺板、值案与器架只为区分三处值守空间，无入住者题签。
        for side in (-1,1):
            _su_leaf(t,10*side,-3,3,None)
            t.fill(11*side,70,-3,15*side,70,-2,WOOD)
            t.fill(11*side,71,-3,15*side,71,-2,"gray_carpet")
            t.fill(15*side,71,-3,15*side,71,-2,"white_carpet")
            i=4*side
            t.fill(i,74,-4,i,74,4,"dark_oak_log[axis=z]")
            t.put(i,73,0,"lantern[hanging=true]")
            if v==989:
                t.fill(5*side,70,-3,9*side,71,-3,"barrel[facing=south]")
                t.fill(5*side,72,-3,9*side,72,-3,"spruce_slab")
            elif v==982:
                t.fill(6*side,70,-3,9*side,70,-3,WOOD)
                t.put(7*side,71,-3,"flower_pot")
            else:
                t.fill(9*side,70,-3,9*side,70,1,WOOD)
                t.put(9*side,71,1,"flower_pot")
        t.fill(-2,70,-3,2,70,-3,"dark_oak_slab[type=top]")
        for i in (-2,2):
            t.put(i,70,-3,WOOD)
        path(b,(1065.5,v+1.75),(1073.25,v+1.75),w=3)
    q=minor(b,1065.25,1010.25,13,7,None,f="e")
    _su_face(q,(-6,-2,2,6),-3,lights=())
    _su_face(q,(-6,-2,2,6),3,((-1,1),))
    q.fill(-5,70,-2,-4,70,2,WOOD)
    q.fill(-5,71,-2,-4,71,2,"gray_carpet")
    q.fill(5,70,-2,5,70,2,"barrel")
    path(b,(1066.5,1010.25),(1071.5,1010.25),w=3)
    # 灰棚共十六间，北头一小格、次排背披五间、中段一加二与东二，
    # 南院西侧二加一、东二。小格归属与坡向推读。
    _su_shed(Room(b,4018,2800,"n"),_SU_WIDE)
    for z in (2770,2818,2899):
        _su_shed(Room(b,4000,z,"e"),(-2,2))
    wall(b,4000,69,2883,4003,2883)
    _su_shed(Room(b,4004,2883,"n"),(-4,0,4))
    for x,z,f in ((4000,2824,"e"),(4040,2824,"w"),(4040,2885,"w")):
        _su_shed(Room(b,x,z,f),(-4,0,4))


def inner_palace_gate(b):
    # 道光图86及《中国皇家园林》图2-2B-84。宫门三间，次间有槛，明间中通。
    # 门宽约11米，不能按通用门函数以宽度推为五间。前檐退柱距依图86。
    x,z=P(1020,1052)
    hall(b,x,69,z,23,13,bays=3,style="palace",base=1,h=8,overhang=2,interior=False)
    # 南面与门同宽的矩形按石铺地处理，不假定另有一级高台。
    b.fill(x-11,68,z+7,x+11,68,z+15,"polished_andesite")
    for i in (-11,11):
        b.fill(x+i,68,z+7,x+i,68,z+15,PALE)
    # 两厢和门殿以山墙为界，隔墙不穿入室内。
    for a,c in ((-44,-38),(-14,-12),(12,14),(38,68)):
        wall(b,x+a,69,z,x+c,z,height=5)
    # 内宫门中门两旁收扇，细分槛窗，留出中间五格直穿。
    t=Room(b,x,z,"s")
    for s in (-1,1):
        t.fill(3*s,70,-1,3*s,75,2,INK)
        t.fill(3*s,71,0,3*s,74,2,"mangrove_planks")
        for j in (-5,2):
            t.fill(4*s,70,j,4*s,75,j,RED)
            t.fill(4*s,76,j,10*s,76,j,"dark_oak_log[axis=x]")
        for c in (-6,3):
            t.fill(5*s,74,c,10*s,74,c,"spruce_trapdoor[half=top,open=true,facing="+("north" if c<0 else "south")+"]")
            t.fill(7*s,71,c,7*s,74,c,RED)
            t.fill(8*s,71,c,8*s,74,c,RED)
        t.fill(6*s,70,-4,9*s,70,-4,"dark_oak_slab")
        t.fill(6*s,70,1,9*s,70,1,"dark_oak_slab[type=top]")
    t.fill(-4,76,-1,4,76,-1,"dark_oak_log[axis=x]")
    t.fill(-2,69,-5,2,69,5,"polished_andesite")


def _fuchun_side(b,s):
    # 样088-6-1东顺山房四间，图86两翼。北侧檐下退一步，南背封闭。
    t=minor(b,1020+s*6.5,1052,25,7,None,n=5)
    t.fill(-11,70,-3,11,74,3,"air")
    for z in (-5,5):
        t.fill(-3,69,z,3,69,z,"air")
    t.fill(-11,70,3,11,70,3,STONE)
    t.fill(-11,71,3,11,74,3,"white_terracotta")
    # 图90顺山房西尽较窄，东四间实线与断线不一。西翼无此分格证据。
    cols=(-12,-7,0,6,12) if s>0 else (-12,-6,0,6,12)
    for x in cols:
        for z in (-3,-2,3):
            t.put(x,70,z,"andesite")
            t.fill(x,71,z,x,74,z,"stripped_spruce_log")
        t.fill(x,74,-3,x,74,3,"dark_oak_log[axis=z]")
    # 四间柱网重排檐下挑头，后续接廊的转角另按通道落柱。
    for c,face in ((-4,"south"),(4,"north")):
        for x in (-7,-3,3,7):
            t.put(x,74,c,"air")
        for x in cols[1:-1]:
            t.put(x,74,c,"dark_oak_stairs[half=top,facing="+face+"]")
    t.fill(-11,74,-2,11,74,-2,"dark_oak_log[axis=x]")
    t.fill(-11,74,3,11,74,3,INK)
    for a,c in zip(cols,cols[1:]):
        sash(t,a+1,c-1,-2)
    if s>0:
        # 成嫔院西屏门以东，顺山房东尽前檐小框夹短划。按小门及两侧槛窗。
        # 西面宫门旁沿用一个院内入口。第三间原门改窗，两侧各自入室。
        t.fill(-10,70,-2,-9,72,-2,"air")
        t.fill(-10,69,-5,-9,69,-5,"stone_brick_stairs[facing=south]")
        t.fill(9,70,-2,10,72,-2,"air")
        _su_sidelight(t,-2,(7,7),(11,11))
        for i in (-10,9):
            t.fill(i,69,-2,i+1,69,-2,"dark_oak_log[axis=x]")
            t.fill(i,73,-2,i+1,73,-2,"stripped_oak_log[axis=x]")
        t.fill(8,70,-2,8,73,-2,"stripped_spruce_log")
        # 两道实线用板隔。西隔留便门是推拟，东侧断线只落梁与后靠。
        t.fill(0,70,-1,0,73,2,WOOD)
        _su_paper(t,-7,-1,2,0,1)
        t.fill(6,70,2,6,73,2,INK)
        t.fill(6,73,-1,6,73,1,"spruce_slab[type=top]")
        t.fill(-11,70,2,-8,70,2,"spruce_slab")
        t.fill(-5,70,2,-2,70,2,"dark_oak_slab[type=top]")
        t.put(-3,71,2,"lantern")
        t.fill(2,70,2,5,70,2,"spruce_slab")
        t.fill(7,70,2,11,70,2,"dark_oak_slab[type=top]")
        t.put(9,71,2,"barrel")
        return
    for x in (-9*s,3*s):
        t.fill(x-1,70,-2,x+1,73,-2,"air")
        t.fill(x-1,69,-5,x+1,69,-5,"stone_brick_stairs[facing=south]")
    t.fill(0,70,-1,0,73,2,WOOD)
    for x in (-6,6):
        t.fill(x,70,2,x,73,2,INK)
        t.fill(x,73,-1,x,73,1,"spruce_slab[type=top]")
    # 房名可读，室内只以长凳、案和木格表示歇息收纳，未定住人。
    t.fill(-10*s,70,2,-7*s,70,2,"spruce_slab")
    t.fill(-4*s,70,2,-2*s,70,2,"dark_oak_slab[type=top]")
    t.fill(2*s,70,2,5*s,70,2,"spruce_slab")
    t.fill(7*s,70,2,11*s,70,2,"dark_oak_slab[type=top]")
    t.put(-3*s,71,2,"lantern")
    t.put(9*s,71,2,"barrel")


def _screen_return130(b):
    """样088-6-1。屏门和角门分列。屏扇折收形制、接台与甬路用材推拟。"""
    # 配殿南山和屏门之间的断台。东侧踏步接角门前小路，不占原巷。
    b.fill(3859,69,3039,3861,69,3039,PALE)
    b.set(3862,69,3039,"stone_brick_stairs[facing=west]")
    b.fill(3863,68,3039,3863,68,3041,"andesite")
    b.fill(3864,68,3040,3865,68,3043,"andesite")
    b.fill(3864,68,3042,3865,68,3042,"polished_andesite")
    # 东配殿外廊南端贴阶，补山面通往配殿东檐的三格宽踏步。
    b.fill(3863,69,3032,3863,69,3034,"stone_brick_stairs[facing=west]")
    # 图上分线朝东，取两端收扇，各配一列扇心和上下抹头。净口仍为三格。
    for z in (3041,3045):
        e=3860 if z==3041 else 3859
        face="south" if z==3041 else "north"
        b.fill(3859,70,z,e,72,z,"mangrove_trapdoor[open=true,facing="+face+"]")
        b.fill(3859,71,z,e,71,z,"dark_oak_trapdoor[open=true,facing="+face+"]")
        b.fill(3859,73,z,e,73,z,"dark_oak_log[axis=x]")
        b.set(3858,71,z,"stripped_mangrove_wood")
    for z in (3047,3049,3051):
        b.fill(3858,70,z,3858,72,z,"stripped_mangrove_log")
    b.fill(3858,70,3048,3858,70,3050,INK)
    # 西来小径沿原草路北缘落在过口北列，不改穿院旧路中线。
    b.fill(3845,68,3031,3845,68,3041,"andesite")
    b.fill(3845,68,3042,3856,68,3042,"andesite")


def west_screen(b):
    # 样088-6-1“收拾屏门”在东配殿与南房之间。用已有廊柱收边。
    x,z=P(1028.5,1048.75)
    b.fill(x,73,z-2,x,73,z+2,"dark_oak_log[axis=z]")
    for i in (-2,2):
        b.fill(x,70,z+i,x,72,z+i,"mangrove_planks")
        b.set(x,71,z+i,"stripped_mangrove_log")
    b.fill(x,70,z+4,x,73,z+8,"mangrove_planks")
    b.fill(x,71,z+5,x,72,z+7,"stripped_mangrove_wood")
    # 图90屏门各格在东面，取折收一对，不以图上分线坐实扇数。
    b.fill(x,69,z-1,x,69,z+1,"dark_oak_log[axis=z]")
    for a in (z-2,z+2):
        b.fill(x+1,70,a,x+1,72,a,"dark_oak_planks")
        b.set(x+1,71,a,"stripped_mangrove_wood")
        b.set(x+1,73,a,"dark_oak_log[axis=x]")
    # 屏门南头接顺山房前檐门梃，杜绝从柱后横穿两院。
    b.fill(x,70,z+10,x,73,z+10,"stripped_spruce_log")
    b.set(x,74,z+10,"dark_oak_log[axis=z]")
    for d in (-1,1):
        X=x+2+3*d
        b.fill(X,69,z-1,X,69,z+1,"stone_brick_stairs[facing="+("east" if d<0 else "west")+"]")


def _cheng_corner_gate(b):
    # 样088-6-1 配殿南山旁另题角门，狭巷东界接成嫔正房西山。道光图已见同位短接线。
    # 现两屋间距偏大。先就朝房南山收窄巷口，再沿北房山脚折接，保东阶。
    x,z=3866,3037
    wall(b,x,69,3010,x,z)
    wall(b,x,69,3010,3880,3010)
    # 正房西山柱前有一格台明，端头卧墙接柱，避开原挑檐。
    b.fill(3881,70,3010,3881,72,3010,"white_terracotta")
    b.set(3881,73,3010,"deepslate_tiles")
    for u in (x-3,x):
        b.set(u,69,z,"polished_andesite")
        b.fill(u,70,z,u,72,z,"stripped_spruce_log")
    b.fill(x-3,73,z,x,73,z,"dark_oak_log[axis=x]")
    b.fill(x-3,74,z,x,74,z,"deepslate_tile_slab")
    b.fill(x-2,68,z-2,x-1,68,z+2,"andesite")
    b.fill(x-2,68,z,x-1,68,z,"polished_andesite")
    # 门扇向巷内贴东墙，门枢位置与瓦披推拟。
    b.fill(x-1,69,z-2,x-1,72,z-1,"dark_oak_trapdoor[open=true,facing=west]")
    b.fill(x-1,70,z-2,x-1,71,z-1,"spruce_trapdoor[open=true,facing=west]")
    # 接明间外阶，巷里不再另起一级。
    b.fill(x-2,68,3026,x-1,68,z-3,"andesite")


def chamber_gate(b):
    # 图86和图2-2B-84：三间东向，门殿凸出于东西两路之间的墙线。
    # 宫墙接后檐，西接原廊。门额沿用旧稿实录，移至新门正中。
    x,z=P(1033,1016)
    b.fill(x,69,z-2,x,75,z+2,"air")
    hall(b,x+2,69,z,19,9,bays=3,facing="e",style="palace",base=1,h=8,
         overhang=2,interior=False)
    # 西侧接廊的平座，收掉朝廊内的一级踏步。
    b.fill(x-5,69,z-2,x-3,69,z+2,PALE)
    b.fill(x-4,70,z-2,x,74,z+2,"air")
    for j in (-1,1):
        # 门扇收向两边，门心留足三格。其余两间明窗，不附会值房用途。
        b.fill(x+3,70,z+j*2,x+5,74,z+j*2,"mangrove_planks")
        b.fill(x+3,71,z+j*2,x+5,71,z+j*2,INK)
        b.fill(x+3,74,z+j*2,x+5,74,z+j*2,INK)
    b.fill(x+6,75,z-2,x+6,75,z+2,INK)
    b.fill(x+9,68,z-1,x+11,68,z+6,"andesite")
    b.plaque(x+7,75,z,"翠雲崇靄",facing="east")


def chamber_store(b):
    # 道光三十年图86东宫门南侧五格长屋，图2-2B-84明标“库房”。
    # 西面两道门，面向夹道。收存品类未详，器物仅示收储。
    x,z=P(1034.25,1023.5)
    b.fill(x-4,68,z-18,x-3,68,z+13,"andesite")
    edge=[(j,b.get(x+4,69,z+j))for j in range(-2,3)]
    t=minor(b,1034.25,1023.5,25,5,None,"w",5)
    # 图2-2B-84两短口分在西面约四分之一处，东面通线贴墙。
    # 后檐封护，前檐两个门洞各净二格。扇、槛与库内外高差推拟。
    cols=(-12,-7,-3,3,7,12)
    _su_face(t,cols,-2,lights=())
    for j,old in edge:
        b.set(x+4,69,z+j,old or "air")
    _su_face(t,cols,2,((-6,-5),(5,6)),lights=(-12,7))
    for j in (-1,1):
        t.fill(4*j,70,2,4*j,72,2,"dark_oak_planks")
        t.fill(4*j,70,1,4*j,72,1,"stripped_spruce_log")
        t.fill(5*j,69,2,6*j,69,2,"dark_oak_log[axis=z]")
        # 西侧原踏步紧抵边墙，纵向夹道不能接上台明。台明两头各设一返步。
        t.fill(14*j,68,0,14*j,68,4,"andesite")
        t.fill(14*j,69,0,14*j,69,3,"stone_brick_stairs[facing="+("north" if j>0 else "south")+"]")
    t.fill(-13,69,4,13,69,4,"air")
    for u in (-10,0,10):
        t.fill(u-1,70,-1,u+1,70,-1,INK)
        t.fill(u-1,72,-1,u+1,72,-1,INK)
        for k in (-1,1):
            t.fill(u+k,71,-1,u+k,71,-1,"barrel")
        t.put(u,71,-1,"spruce_slab")
        t.put(u,73,-1,"mangrove_slab")
    for u in (-8,8):
        t.fill(u,70,-1,u,74,-1,"stripped_spruce_log")
        t.fill(u,70,1,u,71,1,"barrel")


def _yishou_corner(t,s):
    # 样088-6-1以「角门」标出集禧堂东墙一口，在东配殿北山以西。
    # 西侧缺口近西端，据图2-2B-84收在墙西三分之一，两口不镜翻。
    # 廊接北檐，南墙接前金柱。院墙压顶不穿配殿及廊口。
    gate_u=27 if s>0 else -31
    a=s*35
    t.fill(a,69,-4,a,69,14,STONE)
    t.fill(a,70,-4,a,72,14,"white_terracotta")
    t.fill(a,73,-4,a,73,14,"deepslate_tiles")
    t.fill(a,74,-4,a,74,14,"deepslate_tile_slab")
    for j in (-1,1):
        t.fill(a+j,73,-4,a+j,73,13,"deepslate_tile_slab")
    t.fill(20*s,69,6,a,69,6,STONE)
    t.fill(20*s,70,6,a,72,6,"white_terracotta")
    t.fill(20*s,73,6,a,73,6,"deepslate_tiles")
    t.fill(20*s,74,6,a,74,6,"deepslate_tile_slab")
    for z in (5,7):
        t.fill(21*s,73,z,a-s,73,z,"deepslate_tile_slab")
    # 门净宽三格，槛平铺，走过夹院上一格接北廊。门高、压顶、踏步皆推拟。
    t.fill(gate_u-1,69,6,gate_u+1,72,6,"air")
    t.fill(gate_u-1,68,-4,gate_u+1,68,12,"andesite")
    t.fill(gate_u-1,68,6,gate_u+1,68,6,PALE)
    t.fill(gate_u-1,69,-4,gate_u+1,69,-4,"stone_brick_stairs[facing=north]")
    for j in (-1,1):
        u=gate_u+2*j
        t.put(u,69,6,PALE)
        t.fill(u,70,6,u,72,6,RED)
        t.fill(u,69,5,u,72,5,"mangrove_planks")
        t.fill(u,73,5,u,73,7,"dark_oak_log[axis=z]")
    t.fill(gate_u-1,73,6,gate_u+1,73,6,"dark_oak_log[axis=x]")
    t.fill(gate_u-2,74,5,gate_u+2,74,7,"deepslate_tile_slab")
    t.fill(gate_u-2,74,6,gate_u+2,74,6,"deepslate_tiles")
    t.fill(gate_u-2,75,6,gate_u+2,75,6,"polished_deepslate_slab")


def yishou_hall(b):
    # 道光三十年图86前殿五间，#570 记穿堂。礼案、垫位取临时陈设，
    # 不在南北门中间添常设宝座，亦不在朝房指派具体值守衙署。
    # 图86两条横廊止于后檐。以敷春堂及图2-2B-84比例尺互校。
    # 外柱轴面阔38、进深18，前后各三格廊。礼殿两面均只在明间出阶。
    t=house(b,1020,1039,39,19,5,None,porch=True,style="palace",base=2,h=10)
    cols=(-19,-12,-5,5,12,19)
    move_screen(t,cols,-7,-6,78)
    for j in (-1,1):
        _yishou_corner(t,j)
        for c in (-9,8):
            t.fill(c-2,69,11*j,c+2,70,12*j,"air")
        # 后廊两端各一道踏步。低廊比堂面低一格，退至台明外一格起步。
        t.fill(j*19,71,-8,j*19,77,-7,"air")
        t.fill(j*19,71,-6,j*19,77,-6,RED)
        t.put(j*19,71,-6,WHITE)
        t.fill(j*21,70,-8,j*21,70,-7,
               "stone_brick_stairs[facing="+("west" if j>0 else "east")+"]")
        # 明间退至内檐柱。收扇留七格过人，门限与铺地齐平。
        z=6*j
        t.fill(-3,70,z,3,70,z,"dark_oak_log[axis=x]")
        for h in (-1,1):
            t.fill(4*h,71,z,4*h,76,z,"mangrove_planks")
            t.fill(4*h,73,z,4*h,75,z,"mangrove_fence")
            t.fill(4*h,71,z-j,4*h,76,z-j,INK)
            t.fill(4*h,73,z-j,4*h,75,z-j,"spruce_trapdoor[open=true,facing="+("west" if h<0 else "east")+"]")
    t.fill(-1,71,-4,1,71,3,"red_carpet")
    for s in (-1,1):
        # 明间两旁收边，楣下留出到次间的过道。
        a=s*5
        for j in (-4,3):
            t.fill(a,71,j,a,77,j,RED)
            t.put(a,71,j,"chiseled_sandstone")
            t.put(a,76,j+(1 if j<0 else -1),"dark_oak_stairs[half=top,facing="+("north" if j<0 else "south")+"]")
        t.fill(a,77,-4,a,77,3,INK)
        for j in (-2,1):
            t.fill(s*6,71,j,s*8,71,j,"red_carpet")
            t.put(s*7,71,j,"yellow_carpet")
        # 礼案沿两侧摆列，案头匣与盖布概括。两列均不封梢间。
        for j in (-3,1):
            t.put(s*13,71,j,INK)
        t.fill(s*13,72,-3,s*13,72,1,"dark_oak_slab[type=top]")
        for j,face in ((-3,"north"),(1,"south")):
            t.put(s*13,72,j,f"dark_oak_stairs[facing={face},half=top]")
        t.put(s*13,73,-2,"mangrove_slab")
        t.put(s*13,73,0,"yellow_carpet")
        t.put(s*13,73,-1,"spruce_slab")
        t.put(s*13,73,1,"flower_pot")


def _southwest_xuan147(b):
    """图86，西园南轩以东、前殿西南双廊的外股。按三间带檐廊概括，不题额。"""
    from timber import _Frame, _brackets, _roof
    # 原有东股在3792，西股穿过轩的东檐。两端接旧横廊，南头循西山墙收口。
    gallery(b,3782,69,2967,3782,2997)
    gallery(b,3780,69,2997,3788,2997)
    # 南端的两个短格随廊分柱，不另起门楼。东墙上端与原廊柱并肩收住。
    b.fill(3789,70,2999,3789,73,2999,RED)
    # 南侧夹道地坪低一格，以廊柱间一道素踏步接入，宽与料推拟。
    b.fill(3783,69,3000,3786,69,3000,"stone_brick_stairs[facing=north]")
    # 进至轩内以轩柱兼承廊梁，去掉压窗、压明间的三根重复短柱。
    for z in (2979,2985,2991):
        b.fill(3780,70,z,3780,73,z,"air")
        b.set(3781,73,z,"air")
    # 图86南北短边各一道内线。两侧槛窗、明间开扇、卷棚和花心式样推拟。
    t=Room(b,3776,2984,"w")
    cols=(-8,-3,3,8)
    t.fill(-10,69,-3,10,69,6,STONE)
    t.fill(-9,69,-3,9,69,5,PALE)
    t.fill(-8,69,-3,8,69,3,WOOD)
    t.fill(-2,69,7,2,69,7,"stone_brick_stairs[facing=east]")
    for u in cols:
        t.fill(u,75,-5,u,75,5,"dark_oak_log[axis=x]")
        t.put(u,74,-4,INK)
        for v in (-5,-3,3,5):
            t.put(u,70,v,PALE)
            t.fill(u,71,v,u,74,v,RED)
            t.put(u,75,v,GREEN)
    for v in (-5,-3,3,5):
        t.fill(-8,76,v,8,76,v,"dark_oak_log[axis=z]")
    for side in (-1,1):
        u=8*side
        t.fill(u,70,-2,u,70,2,STONE)
        t.fill(u,71,-2,u,74,2,"white_terracotta")
        t.fill(u,76,-5,u,76,5,INK)
        t.fill(7*side,70,-2,7*side,70,2,"spruce_slab")
        for v in (-3,3):
            t.fill(4*side,70,v,7*side,70,v,INK)
            t.fill(4*side,71,v,7*side,73,v,"white_stained_glass_pane")
            for a in (4,7):
                t.fill(a*side,71,v+v//3,a*side,73,v+v//3,"spruce_trapdoor[open=true,facing="+("north" if (a==4)==(side==1) else "south")+"]")
            t.fill(-8,74,v,8,74,v,INK)
            t.fill(-8,75,v,8,75,v,GREEN)
            t.fill(2*side,70,v,2*side,73,v,"dark_oak_trapdoor[open=true,facing="+("south" if side>0 else "north")+"]")
        t.fill(5*side,75,-3,5*side,75,3,"dark_oak_log[axis=x]")
        t.put(5*side,74,0,"lantern[hanging=true]")
    f=_Frame(b,3776,2984,"w")
    for j in (-1,1):
        _brackets(f,cols,5*j,j,69,77,"garden",2)
    _roof(f,77,21,11,2,"juan","gray","garden",cols)
    # 图2-2B-84补读短隔及南折线。横隔两端抵柱，透窗为工艺推拟，未在墙上开门。
    for x in (3784,3790):
        b.set(x,70,2982,PALE)
        b.fill(x,71,2982,x,73,2982,RED)
    b.fill(3785,69,2982,3789,69,2982,STONE)
    b.fill(3785,70,2982,3789,72,2982,"white_terracotta")
    b.fill(3786,71,2982,3788,71,2982,"dark_oak_fence")
    b.set(3787,72,2982,"dark_oak_fence")
    b.fill(3785,73,2982,3789,73,2982,"deepslate_tiles")
    b.fill(3785,74,2982,3789,74,2982,"deepslate_tile_slab")
    b.fill(3780,69,2992,3780,69,3003,STONE)
    b.fill(3780,70,2992,3780,72,3003,"white_terracotta")
    b.fill(3780,73,2993,3780,73,3003,"deepslate_tiles")
    b.fill(3780,74,2993,3780,74,3003,"deepslate_tile_slab")
    for z in (2992,2995,2999):
        b.fill(3780,70,z,3780,73,z,RED)
        b.set(3780,74,z,"dark_oak_log[axis=z]")


def _yishou_west(b):
    # 图86西侧三段短接线。图2-2B-84补看四处断口，二山各留小口。
    # 西墙中口和朝房西阶对正，南段短接线偏南开门。东院屏门另作。
    def cut_wall(x,z,along_x,lo,hi,r):
        for j in range(lo,hi+1):
            u,v=(x+j,z) if along_x else (x,z+j)
            b.set(u,68,v,PALE)
            if abs(j)<=r:
                b.fill(u,69,v,u,72,v,"air")
                b.set(u,72,v,"dark_oak_log[axis="+("x" if along_x else "z")+"]")
            elif abs(j)==r+1:
                b.set(u,69,v,PALE)
                b.fill(u,70,v,u,72,v,"stripped_spruce_log")
            else:
                b.set(u,69,v,STONE)
                b.fill(u,70,v,u,72,v,"white_terracotta")
            b.set(u,73,v,"deepslate_tiles")
            b.set(u,74,v,"deepslate_tile_slab")
    cut_wall(3780,3028,False,-2,2,1)
    for z in (3019,3037):
        cut_wall(3782,z,True,-2,3,1)
    # 顺山房西尽间东缝收墙。两端与山墙及檐柱接实，不隔断南房明门。
    cut_wall(3792,3046,False,-8,6,1)
    b.fill(3792,70,3053,3792,73,3053,"stripped_spruce_log")
    # 西园踏出短铺接朝房阶下，夹道转南经小门。材质及收边推拟。
    # 570第165页只说通往西路花园。沿现有缓坡脚接西园旧路，曲折未见丈尺。
    b.fill(3749,68,2983,3766,68,2985,"andesite")
    # 旧坡脚在交会处高出路心一格，清出三列脚位，不动两侧树根。
    b.fill(3761,69,2983,3763,69,2985,"air")
    for z in range(2985,3028):
        x=3767+max(0,z-3001)//6
        b.fill(x-1,68,z,x+1,68,z,"andesite")
    b.fill(3766,68,2984,3768,68,2986,"andesite")
    b.fill(3770,68,3027,3783,68,3029,"andesite")
    b.fill(3781,68,3017,3783,68,3046,"andesite")
    b.fill(3782,68,3045,3795,68,3047,"andesite")
    b.fill(3794,68,3048,3796,68,3050,"andesite")
    for z in (3019,3037):
        b.fill(3781,68,z,3783,68,z,PALE)
    for x,z in ((3780,3028),(3792,3046)):
        b.fill(x,68,z-1,x,68,z+1,PALE)


def yishou_duty(b,side):
    # 颐寿轩东西朝房，穿堂中通。两端作候值及暂放文匣之处。
    # 图86两座配殿各三间，前后均画柱线。取前后各两格廊，明间可由内外对穿。
    f="w" if side>0 else "e"
    x,z=P(1020+side*8,1045)
    hall(b,x,69,z,19,13,bays=3,style="service",base=1,h=7,facing=f,
         roof="juan",overhang=2,interior=False)
    t=Room(b,x,z,f)
    posts=(-9,-3,3,9)
    for v,inner in ((-6,-4),(6,4)):
        _yishou_front(t,posts,v,((-2,2),),2)
        # 图90东配殿前后明间的门线短于柱间。收扇贴门梃，西配比照。
        for u in (-2,2):
            face="north" if u*side>0 else "south"
            t.put(u,70,inner,"spruce_trapdoor[open=true,facing="+face+"]")
            t.fill(u,71,inner,u,72,inner,"birch_trapdoor[open=true,facing="+face+"]")
            t.put(u,73,inner,"stripped_dark_oak_log")
        t.fill(-2,74,inner,2,74,inner,"mangrove_fence")
        # 朝房沿用寝宫前院的朱柱青枋。色彩无独立做法单。
        t.fill(-9,74,v,9,74,v,"cyan_terracotta")
        for u in posts:
            t.fill(u,71,v,u,73,v,RED)
            t.fill(u,74,v,u,74,inner,"dark_oak_log[axis=x]")
        t.fill(-2,74,v,2,74,v,"dark_oak_log[axis=z]")
        t.put(0,73,v,"lantern[hanging=true]")
    if side>0:
        # 样088-6-1，配殿南山接屏门。两格短隙上接廊端，保留屏门三格净开口。
        b.fill(3858,69,3038,3858,69,3039,STONE)
        b.fill(3858,70,3038,3858,73,3039,"mangrove_planks")
        b.fill(3858,71,3038,3858,72,3039,"stripped_mangrove_wood")
        b.fill(3858,74,3038,3858,74,3039,"dark_oak_log[axis=z]")
        b.fill(3858,75,3038,3858,75,3039,"deepslate_tiles")
    for u in (-3,3):
        t.fill(u,75,-3,u,75,3,INK)
        for v in (-3,3):
            t.fill(u,70,v,u,74,v,RED)
            t.fill(u,71,2 if v>0 else -2,u,73,2 if v>0 else -2,"birch_trapdoor[open=true,facing=north]")
            t.put(u,70,2 if v>0 else -2,INK)
    # 两翼朝向相反，案和榻都置于同一地理方位。
    a=side*5
    t.fill(a,70,-1,a,70,1,"dark_oak_slab[type=top]")
    t.put(a,70,-1,"dark_oak_stairs[half=top,facing="+("east" if side>0 else "west")+"]")
    t.put(a,70,1,"dark_oak_stairs[half=top,facing="+("west" if side>0 else "east")+"]")
    t.put(a,71,-1,"spruce_slab")
    t.seat(a+side,70,0,3 if side>0 else 1)
    t.fill(a+side*2,70,2,a+side*2,71,3,"barrel")
    a=-side*6
    t.fill(a-1,70,-3,a+1,70,1,WOOD)
    t.fill(a-1,71,-3,a+1,71,1,"gray_carpet")
    t.fill(a-1,71,-3,a+1,71,-3,"white_carpet")
    t.put(a,71,0,"dark_oak_slab")


def rear_bedchamber(t):
    # 样084-7-1后殿及表九。明间槛窗前后相背，床宽随现有绕行空间取五格。
    # 端头留二格绕行。背屏与窗格用深浅分层，宝座床不是三把并排坐椅。
    for s in (-1,1):
        t.fill(-2,71,3*s,2,71,3*s,"stripped_dark_oak_log[axis=x]")
        t.fill(-1,73,s,1,73,s,"yellow_terracotta")
        t.put(0,74,s,"chiseled_sandstone")
        for k in (-2,2):
            t.put(k,72,2*s,"dark_oak_stairs[facing="+("west" if k<0 else "east")+"]")
            t.put(k,72,3*s,"dark_oak_slab")
            t.fill(k,72,s,k,74,s,INK)
            t.put(k,75,s,"cut_sandstone_slab")
        # 明间前金柱间落地罩。只占两边与上楣，三格中路全通。
        # 次间与梢间的几腿床罩不向北压入走道。
        t.fill(s*4,71,7,s*4,77,7,INK)
        t.fill(s*3,75,7,s*3,76,7,"mangrove_fence")
        t.put(s*3,74,7,"dark_oak_stairs[half=top,facing="+("west" if s<0 else "east")+"]")
        for u in (6,11):
            t.fill(s*u,76,8,s*u,76,10,INK)
            t.fill(s*u,72,10,s*u,75,10,INK)
            t.put(s*u,73,9,"dark_oak_fence")
            t.put(s*u,72,9,"dark_oak_slab")
        t.fill(s*7,76,10,s*10,76,10,INK)
        for u in (7,10):
            t.put(s*u,75,8,"dark_oak_stairs[half=top,facing="+("west" if (u==7)==(s>0) else "east")+"]")
        t.fill(s*7,73,10,s*10,73,10,"stripped_dark_oak_log[axis=x]")
        t.fill(s*8,73,10,s*9,74,10,"yellow_terracotta")
        # 次间碧纱橱的裙板、绦环板和分扇，靠明间的三格仍可前后通行。
        for u in (9,11):
            t.fill(u*s,73,0,u*s,76,0,"birch_trapdoor[open=true,facing=south]")
        t.put(s*10,76,0,INK)
    t.fill(-4,77,7,4,77,7,INK)
    t.fill(-2,76,7,2,76,7,"dark_oak_slab[type=top]")
    # 东梢间南窗前另见床罩。保留梯道及转身处。
    for i in (14,18):
        t.fill(i,72,8,i,76,8,INK)
        t.fill(i,76,8,i,76,10,INK)
        t.fill(i,72,10,i,75,10,INK)
    t.fill(14,76,8,18,76,8,INK)
    t.fill(15,75,8,17,75,8,"dark_oak_slab[type=top]")
    t.fill(15,73,10,17,74,10,"yellow_terracotta")
    # 表九。东梢间中柱板墙前另安开关床罩，西梢留假方窗，西山顺墙设床。
    t.fill(14,71,1,18,71,3,INK)
    t.fill(14,72,1,18,72,1,"stripped_mangrove_log[axis=x]")
    t.fill(15,72,2,17,72,3,"yellow_carpet")
    for a in (14,18):
        t.fill(a,72,1,a,76,1,INK)
        t.fill(a,72,3,a,76,3,INK)
        t.fill(a,76,1,a,76,3,"dark_oak_log[axis=z]")
        t.fill(a,73,2,a,75,2,"birch_trapdoor[open=true,facing=east]")
    t.fill(14,76,3,18,76,3,INK)
    t.fill(15,75,3,17,75,3,"spruce_slab[type=top]")
    t.fill(15,73,1,17,74,1,"yellow_terracotta")
    t.fill(-18,72,0,-16,74,0,INK)
    for c in (2,6):
        t.fill(-18,72,c,-18,76,c,INK)
        t.fill(-19,76,c,-18,76,c,INK)
        t.fill(-19,73,c,-19,75,c,"birch_trapdoor[open=true,facing=east]")
    t.fill(-18,76,2,-18,76,6,"dark_oak_log[axis=z]")
    t.fill(-19,71,2,-18,71,2,INK)
    t.fill(-19,72,3,-19,72,5,RED)
    t.fill(-19,73,3,-19,74,5,"yellow_terracotta")
    # 西梢间后金柱下的几腿罩。短腿托仙楼，低床朝前。
    for a in (-18,-14):
        t.fill(a,72,-8,a,74,-8,INK)
        t.fill(a,74,-10,a,74,-8,INK)
    t.fill(-17,74,-8,-15,74,-8,"spruce_slab[type=top]")
    _rear_partitions(t)


def resident_room(t,a,c,col,front=False):
    # 原图只画短横及圈点的间，按铺位处理，不据此推成火炕或挂檐床。
    v,V=(1,2) if front else (-3,-2)
    t.fill(a,70,v,c,70,V,"spruce_planks")
    t.fill(a,71,v,c,71,V,col+"_carpet")
    t.fill(a,71,v,a,71,V,"white_carpet")
    t.put(c,71,v,"light_gray_carpet")


def _su_full_panel(t,u,a,c):
    # 粗双线无门框的隔断。用浅木板心和下裙表示糊饰，不让邻间床铺透见。
    _su_leaf(t,u,a,c,None)
    t.fill(u,71,a,u,72,c,"stripped_birch_wood")
    for j in (a,0,c):
        t.fill(u,70,j,u,73,j,"stripped_spruce_log")


def _su_lodging_lane(b):
    # 样088-6-1。东列两院之间是横夹道，入口在东墙。北排西端一道、
    # 其余三排东端各一道短墙与屋山相接，横夹道内无第二道贯通的隔墙。
    wall(b,3940,69,2934,3948,2934)
    for z in (2951,2978,2989):
        wall(b,3980,69,z,3988,z)
    _su_corner(b,3988,2961)
    # 路面顺屋山留宽，西折后可分行两院。东角门以外仍接旧路。
    b.fill(3944,68,2960,3988,68,2962,"andesite")
    b.fill(3943,68,2946,3945,68,2983,"andesite")
    for z in (2946,2983):
        b.fill(3945,68,z-1,3965,68,z+1,"andesite")


def attendant_row(b,v,north):
    # 两处“女子住”排房的两梢均有北向小框，框旁是短划。外框偏西，进屋面南，
    # 这里以面北的屋架定位，故西为正。用两侧独门而非从明间穿越四间卧铺。
    t=minor(b,1055,v,33,9,None,f="n",n=5)
    for j in (-6,6):
        t.fill(-3,69,j,3,69,j,"air")
    _su_face(t,_SU_WIDE,-4,() if north else ((-1,1),),lights=())
    _su_face(t,_SU_WIDE,4,((-12,-11),(-1,1),(13,14)))
    _su_sidelight(t,4,(-15,-14),(11,12),(-3,-2),(2,3))
    for i in (-4,4):
        _su_paper(t,i,-3,3,0,2)
    for i in (-10,10):
        _su_full_panel(t,i,-3,3)
    # 图中北排南房西次间无圈点，南排则四铺齐。短线只表示低铺，材料未详。
    for a,c in ((-15,-11),(-9,-5),(11,15)):
        resident_room(t,a,c,"gray" if a<0 else "light_gray")
    if north:
        t.fill(5,70,-3,9,70,-3,"spruce_slab[type=top]")
        t.put(5,70,-3,WOOD)
        t.put(9,70,-3,WOOD)
        t.put(5,71,-3,"flower_pot")
        t.put(8,71,-3,"birch_slab")
        t.fill(-1,70,-3,1,70,-3,WOOD)
        t.put(0,71,-3,"flower_pot")
    else:
        resident_room(t,5,9,"light_gray")
    for i in (-13,-7,7,13):
        u=i-2 if abs(i)==13 else i
        t.put(u,70,3,"barrel")
        t.put(u,71,3,"spruce_slab")
    for i in (-13,0,13):
        t.fill(i,74,-3,i,74,3,"dark_oak_log[axis=z]")
        t.put(i,73,0,"lantern[hanging=true]")


def two_lodgings(b):
    # 咸丰九年说帖及样088-6-1。北房五间。横线下明间有四格，外让一线檐廊。
    _su_lodging_lane(b)
    for na,v in ((True,1022.5),(False,1031.75)):
        t=minor(b,1055,v,33,9,None,n=5)
        t.fill(-3,69,-6,3,69,-6,"air")
        _su_face(t,_SU_WIDE,-4,lights=())
        t.fill(-3,69,6,3,69,6,"air")
        _su_face(t,_SU_WIDE,4,((-14,-13),(-2,2)) if na else ((-2,2),),inset=1)
        _su_fold(t,3,3)
        # 那院东扇全收在前沿，明间东侧仍供人转入次间。
        if na:
            t.fill(3,70,2,3,73,2,"air")
        t.fill(-4,74,4,4,74,4,"dark_oak_log[axis=x]")
        for u in _SU_WIDE:
            t.fill(u,74,3,u,74,4,"dark_oak_log[axis=z]")
        # 次间开口偏前，后部留给挂檐床或低铺。那常在西尽间是通长双线，
        # 由前檐另开门。李常在西尽间与西次间则仍以短框相通。
        for i in (-4,4,10):
            _su_paper(t,i,-3,2,0,1)
        if na:
            _su_full_panel(t,-10,-3,2)
            _su_sidelight(t,3,(-15,-15),(-12,-11))
            eave_bed(t,11,15,-3,-2,"blue")
            eave_bed(t,5,9,-3,-2,"red",kang=True)
            for l,r in ((-15,-11),(-9,-5),(-3,3)):
                t.fill(l,74,-2,r,74,-2,"stripped_oak_log[axis=x]")
                for i in (l,r):
                    t.put(i,73,-2,"oak_stairs[half=top,facing="+("west" if i==l else "east")+"]")
            resident_room(t,-15,-11,"cyan")
            resident_room(t,-9,-5,"green")
            t.put(5,71,-3,"white_carpet")
            t.put(8,71,-3,"dark_oak_stairs[half=top,facing=north]")
            t.put(8,72,-3,"flower_pot")
            for i,face in ((11,"east"),(15,"west")):
                t.fill(i,71,-2,i,72,-2,"warped_trapdoor[open=true,facing="+face+"]")
            t.fill(12,71,-3,14,71,-3,"white_carpet")
            t.fill(11,70,2,12,70,2,"dark_oak_slab[type=top]")
            t.put(11,70,2,WOOD)
            t.put(11,71,2,"flower_pot")
            t.put(15,70,2,"barrel")
        else:
            _su_paper(t,-10,-3,2,0,1)
            # 西尽间的点在前，西次间和东尽间在后。仅按铺板布置，未题床炕。
            resident_room(t,-15,-11,"brown",front=True)
            resident_room(t,-9,-5,"green")
            resident_room(t,11,15,"light_gray")
            t.fill(5,70,-3,9,70,-3,"dark_oak_slab[type=top]")
            for i in (5,9):
                t.put(i,70,-3,WOOD)
            t.put(7,70,-2,"spruce_stairs[facing=south]")
            t.put(5,71,-3,"flower_pot")
            t.put(8,71,-3,"spruce_slab")
            t.fill(14,70,2,15,71,2,"barrel")
        # 案面靠在两端落腿上。留出正中明间转身的地面。
        t.fill(-2,71,-3,2,71,-3,"dark_oak_slab[type=top]")
        for i in (-2,2):
            t.fill(i,70,-3,i,71,-3,INK)
        t.put(1,72,-3,"flower_pot")
        t.put(-1,72,-3,"mangrove_slab")
        for i in (-13,0,13):
            t.fill(i,74,-1,i,74,2,"dark_oak_log[axis=z]")
            t.put(i,73,1,"lantern[hanging=true]")
    attendant_row(b,1026.5,True)
    attendant_row(b,1036,False)


def _yishou_front(t,cols,v,doors=(),inset=0,blind=False):
    # 撤去原式明间多余的踏步，在实际开口前重新放阶。套院前后廊深度可异。
    d=1 if v>0 else -1
    t.fill(-3,69,v+d*2,3,69,v+d*2,"air")
    _su_face(t,cols,v,doors,lights=() if blind else None,inset=inset*d)
    if inset:
        axis="z" if t.k%2 else "x"
        t.fill(cols[0],74,v,cols[-1],74,v,f"dark_oak_log[axis={axis}]")
        for u in cols:
            t.fill(u,74,v,u,74,v-d*(inset-1),f"stripped_spruce_log[axis={'x' if t.k%2 else 'z'}]")
            t.put(u,70,v,PALE)
    # 檐下门框顶枋由墙柱承托，格心与折扇只作示意。
    for a,c in doors:
        for i in (a-1,c+1):
            t.put(i,70,v-inset*d,INK)
            t.fill(i,71,v-inset*d,i,72,v-inset*d,"stripped_oak_log")


def _double_gate(b,x,z):
    b.fill(x-1,69,z,x+1,72,z,"air")
    b.fill(x-1,68,z-1,x+1,68,z+1,PALE)
    framed_way(b,x,69,z)


def _double_annex(b):
    # 图86、样088-1东所第四进东山墙的浅附间。接正房不穿南界，房门推拟在内。
    t=Room(b,3988,2820,"s")
    t.fill(1,69,-4,4,69,4,STONE)
    t.fill(1,69,-3,3,69,3,WOOD)
    t.fill(4,70,-4,4,73,4,"white_terracotta")
    for v in (-4,0,4):
        t.fill(4,70,v,4,73,v,"stripped_spruce_log")
        t.fill(1,74,v,4,74,v,"dark_oak_log[axis=x]")
        if v:
            t.fill(1,70,v,3,73,v,"white_terracotta")
            t.fill(4,71,v//2-1,4,72,v//2+1,"white_stained_glass_pane")
    t.fill(1,74,-4,2,74,4,"spruce_planks")
    t.fill(3,74,-4,4,74,4,INK)
    t.fill(1,75,-4,2,75,4,"polished_andesite")
    t.fill(3,75,-4,5,75,4,"polished_andesite_slab")
    t.fill(0,70,-1,0,72,1,"air")
    t.fill(0,73,-2,0,73,2,"dark_oak_log[axis=z]")
    for v in (-2,2):
        t.fill(0,70,v,0,72,v,"stripped_spruce_log")


def _double_wards(b,x,z,j,east):
    # 道光三十年图86细分间，咸丰图89定檐线和隔院门。三四进均前后廊，五进仅南廊。
    cols=((-27,-21,-15,-10,-4,4,10,15,21,27),(-15,-9,-4,4,9,15),
          (-16,-10,-4,4,10,16),(-16,-10,-4,4,10,16),
          (-21,-15,-9,-4,4,9,15,21),(-14,-9,-3,3,9,14))[j-1]
    r=cols[-1]
    d=(5,5,6,6,5,3)[j-1]
    hall(b,x,69,z,2*r+1,2*d+1,bays=len(cols)-1,h=7,base=1,style="service",
         roof="gable",overhang=1 if j in (1,6) else 2,interior=False)
    t=Room(b,x,z,"s")
    centre=((-2,2),)
    if j==1:
        _yishou_front(t,cols,5,((-19,-17),(-2,2),(17,19)),2)
        _yishou_front(t,cols,-5,centre)
        # 九间横贯全宽，明间穿堂。两侧隔成若干组，靠院墙的两头不另通隔院。
        for k in (-1,1):
            for u in (4,15,21):
                _su_paper(t,k*u,-4,2,-1,0)
            t.fill(k*22,70,-4,k*26,70,-2,WOOD)
            t.fill(k*22,71,-4,k*26,71,-2,"gray_carpet")
            t.fill(k*6,70,-3,k*9,70,-3,"dark_oak_slab[type=top]")
            t.seat(k*7,70,-2,2)
            t.fill(k*11,70,2,k*13,71,2,"barrel[facing=north]")
    elif j==2:
        _yishou_front(t,cols,5,((-1,1),),blind=True)
        _yishou_front(t,cols,-5,((-7,-6),(-2,2),(6,7)),2)
        # 图89两签及资料570页166均作穿堂殿。北面开扇，南面仅留明间通口，宽窄推拟。
        for k in (-1,1):
            _su_leaf(t,k*4,-2,4,None)
            _su_paper(t,k*9,-2,4,-1,1)
            a=k*12
            resident_room(t,a-2,a+2,"gray",front=True)
            t.fill(k*5,70,3,k*8,70,3,"spruce_slab[type=top]")
        for k in (-1,1):
            t.fill(k*3,70,2,k*3,70,4,INK)
            t.put(k*3,71,3,"lantern")
    elif j in (3,4):
        for v in (-6,6):
            _yishou_front(t,cols,v,centre,2)
        for k in (-1,1):
            _su_leaf(t,k*4,-3,3)
            _su_paper(t,k*10,-3,3,0,2)
            # 稿本梢间横线不一定是火炕，取不带灶的铺板。次间门前留通道。
            a=k*13
            resident_room(t,a-2,a+2,"light_gray" if j==3 else "cyan")
            t.fill(k*6,70,-3,k*9,70,-3,"dark_oak_slab[type=top]")
            t.seat(k*8,70,-2,2)
            if not (east and j==4 and k>0):
                t.fill(k*15,70,2,k*15,71,3,"stripped_spruce_wood")
                t.put(k*15,72,2,"spruce_slab")
            if j==4:
                t.fill(k*5,70,2,k*8,70,3,"stripped_oak_wood")
                t.fill(k*5,71,2,k*8,71,3,"gray_carpet")
        if east and j==4:
            _double_annex(b)
    elif j==5:
        _yishou_front(t,cols,5,((-13,-11),(-1,1),(11,13)),2)
        _yishou_front(t,cols,-5,blind=True)
        for k in (-1,1):
            _su_leaf(t,k*9,-4,2,None)
            for u in (4,15):
                _su_paper(t,k*u,-4,2,-1,1)
            a=k*18
            resident_room(t,a-2,a+2,"light_gray")
            t.fill(k*5,70,-4,k*8,70,-2,WOOD)
            t.fill(k*5,71,-4,k*8,71,-2,"gray_carpet")
            t.fill(k*11,70,-3,k*13,70,-3,"spruce_slab[type=top]")
        t.fill(-3,70,-4,3,70,-4,WOOD)
        t.fill(-3,71,-4,3,71,-4,"light_gray_carpet")
    else:
        _yishou_front(t,cols,3,((-12,-11),(-1,1),(11,12)))
        _yishou_front(t,cols,-3,blind=True)
        for k in (-1,1):
            _su_leaf(t,k*3,-2,2,None)
            _su_leaf(t,k*9,-2,2)
            if east:
                t.fill(k*4,70,-2,k*8,70,-1,WOOD)
                t.fill(k*4,71,-2,k*8,71,-1,"gray_carpet")
            else:
                t.fill(k*4,70,-2,k*8,70,-2,"barrel[facing=south]")
                t.fill(k*4,71,-2,k*8,71,-2,"spruce_slab")
    a=3 if j==6 else 4
    t.fill(-a,74,0,a,74,0,"dark_oak_log[axis=x]")
    for u in (-a,a):
        t.put(u,75,0,"dark_oak_log[axis=z]")
    for u in (-2,2) if j in (1,3,4) else (0,):
        t.put(u,73,0,"lantern[hanging=true]")


def _quarter_shelter(t,n):
    # 图89沿墙窄棚。每间取三格，图只给轮廓和横隔，不按住屋加槛窗。
    span=n*3
    axis="z" if t.k%2 else "x"
    depth="x" if t.k%2 else "z"
    t.fill(0,68,1,span,68,3,"andesite")
    for u in range(0,span+1,3):
        t.put(u,69,3,PALE)
        t.fill(u,70,3,u,71,3,"stripped_spruce_log")
        t.fill(u,72,1,u,72,3,f"dark_oak_log[axis={depth}]")
    t.fill(0,72,3,span,72,3,f"dark_oak_log[axis={axis}]")
    t.fill(0,73,1,span,73,2,"andesite")
    t.fill(0,73,3,span,73,4,"polished_andesite_slab")
    for u in (0,span):
        t.fill(u,69,1,u,69,2,STONE)
        t.fill(u,70,1,u,71,2,"white_terracotta")


def _east_rear125(b):
    # 样088-1东所两排住签。只依南檐短框调开口，不拿签位当分户线。
    # 末排左右尽间的小框均偏在各间东部。保留原柱，用东柱兼门框。
    for x in (3961,3984):
        z=2771
        b.set(x-2,70,z,STONE)
        b.fill(x-2,71,z,x-2,72,z,"white_stained_glass")
        b.set(x-2,73,z,WOOD)
        b.set(x-1,70,z,INK)
        b.fill(x-1,71,z,x-1,74,z,"stripped_oak_log")
        b.fill(x,70,z,x+1,72,z,"air")
        b.fill(x,73,z,x+1,73,z,"stripped_oak_log[axis=x]")
        b.fill(x,74,z,x+1,74,z,"white_stained_glass_pane")
        b.set(x-1,69,2773,"air")
        b.fill(x,69,2773,x+1,69,2773,"stone_brick_stairs[facing=north]")
        b.fill(x,68,2773,x+1,68,2773,STONE)
        b.fill(x,68,2774,x+1,68,2776,"andesite")
        b.fill(x-1,70,2770,x-1,72,2770,"spruce_trapdoor[open=true,facing=west]")
    # 图86第五进后部，东西尽间、次间有短横，明间无同样记号。
    # 梢间铺板贴后檐，不作火炕。中间撤掉误套的长铺，保留中路。
    b.fill(3969,70,2785,3975,71,2785,"air")
    for x in (3952,3988):
        b.fill(x,70,2785,x+4,70,2785,WOOD)
        b.fill(x,71,2785,x+4,71,2785,"light_gray_carpet")
    # 说帖的糊饰按纸面和直棂概括。五进南廊不立新槛，原有三门相通。
    for z,pairs in ((2792,((3952,3956),(3964,3967),(3977,3980),(3988,3992))),
                    (2771,((3964,3968),(3976,3980)))):
        for l,r in pairs:
            b.fill(l,71,z,r,72,z,"white_stained_glass")
            b.fill(l,73,z,r,73,z,"stripped_spruce_log[axis=x]")
            for x in range(l+1,r,2):
                b.fill(x,71,z-1,x,72,z-1,"spruce_trapdoor[open=true,facing=north]")
    for z,doors in ((2792,(3960,3972,3984)),(2771,(3972,))):
        for x in doors:
            for k,f in ((-2,"west"),(2,"east")):
                b.fill(x+k,70,z-1,x+k,72,z-1,"spruce_trapdoor[open=true,facing="+f+"]")
            b.fill(x-1,73,z,x+1,73,z,"dark_oak_log[axis=x]")
            b.fill(x-1,74,z,x+1,74,z,"white_stained_glass")
    # 院内踏道顺原门心接既有横甬，止于其边。具体铺面及开扇方向推拟。
    for x in (3960,3972,3984):
        b.fill(x-1,68,2796,x+1,68,2796,STONE)
        b.fill(x-1,68,2797,x+1,68,2799,"andesite")
    # 五进东西角门按敞扇示意，既有净口不减。说帖未逐门定位修理处。
    for x in (3948,3996):
        for k,f in ((-2,"west"),(2,"east")):
            b.fill(x+k,70,2791,x+k,72,2791,"spruce_trapdoor[open=true,facing="+f+"]")


def _double_quarters(b):
    # 样088-1 两所各六进。控制四界，不把第一进排房与南门合为一座。
    for a in (3888,3944,4000):
        wall(b,a,69,2764,a,2912)
    for z in (2764,2912):
        wall(b,3888,69,z,4000,z)
    for x in (3916,3972):
        east=x==3972
        # 支路绕第二进两山。三、四进的门前横墙抵梢间，东四进只取西口。
        for z in (2778,2801,2843,2864,2887):
            b.fill(x-21,68,z-1,x+21,68,z+1,"andesite")
        for a,c in ((2768,2793),(2801,2916)):
            b.fill(x-1,68,a,x+1,68,c,"andesite")
        for k in (-1,1):
            m=x+k*21
            b.fill(m-1,68,2843,m+1,68,2887,"andesite")
            if not (east and k>0):
                b.fill(m-1,68,2801,m+1,68,2843,"andesite")
            a=x+k*24
            b.fill(a-1,68,2778,a+1,68,2801,"andesite")
            for z in (2778,2801):
                b.fill(m,68,z-1,a,68,z+1,"andesite")
            for z,r in ((2771,14),(2792,21),(2826,16),(2858,16),(2871,15)):
                wall(b,x+k*(r+1),69,z,x+k*28,z)
                if z!=2826 or not (east and k>0):
                    _double_gate(b,a if z==2792 else m,z)
            # 二进靠两山各一小灰棚，退让侧门踏石。
            _su_shed(Room(b,x+k*28,2875,"e" if k<0 else "w"),(-3,0,3))
        for j,z in enumerate((2897,2876,2852,2820,2789,2768),1):
            _double_wards(b,x,z,j,east)
        # 第六进北檐压院界。堂屋通用踏道会误凿北墙，图86、89的短门记只在南面。
        b.fill(x-15,69,2764,x+15,69,2764,STONE)
        b.fill(x-2,70,2764,x+2,72,2764,"white_terracotta")
        # 夹院口已有踏石，沿门心接到横甬，铺地推拟，不开北门。
        for a in (x-21,x+21):
            b.fill(a-1,68,2773,a+1,68,2776,"andesite")
        b.fill(x-2,69,2912,x+2,72,2912,"air")
        b.fill(x-2,68,2911,x+2,68,2913,PALE)
        for a in (x-3,x+3):
            b.set(a,69,2912,PALE)
            b.fill(a,70,2912,a,72,2912,"stripped_spruce_log")
        b.fill(x-3,73,2912,x+3,73,2912,"dark_oak_log[axis=x]")
    # 西所北端另隔出一条窄院。北墙后没有另凿园门。
    wall(b,3902,69,2772,3902,2783)
    for a,z,f,n in ((3895,2912,"n",2),(3943,2912,"n",2),
                    (3948,2912,"n",1),(3999,2912,"n",1),
                    (3944,2825,"e",2),(3944,2839,"w",3),
                    (3888,2778,"e",2),
                    # 样088-1 北界两角各一浅格，共墙两侧各半，互不串通。
                    (3889,2764,"s",1),(3940,2764,"s",1),
                    (3945,2764,"s",1),(3996,2764,"s",1)):
        _quarter_shelter(Room(b,a,z,f),n)
    # 东所第五进西山墙对面的贴墙小格。外檐挑到甬路边，短墙、柱脚让出三格。
    t=Room(b,3944,2788,"e")
    t.fill(0,68,1,3,68,2,"andesite")
    for u in (0,3):
        t.put(u,69,1,STONE)
        t.fill(u,70,1,u,71,1,"white_terracotta")
        t.put(u,69,2,PALE)
        t.fill(u,70,2,u,71,2,"stripped_spruce_log")
        t.put(u,72,1,"dark_oak_log[axis=x]")
    t.fill(0,72,2,3,72,2,"dark_oak_log[axis=z]")
    t.fill(0,73,1,3,73,1,"andesite")
    t.fill(0,73,2,3,73,3,"polished_andesite_slab")
    b.fill(3937,68,2800,3951,68,2802,"andesite")
    _su_corner(b,3944,2801)
    _east_rear125(b)


def _east_store_row(b):
    # 问月楼以东。图86和展品3十格连檐，研究平面分七与三，各自南出。
    # 旧版在相近经度已建的是东宫门以南另一列五间库房，两处不能合一。
    x,z=3866,2780
    from timber import _Frame, _brackets, _roof
    t=Room(b,x,z,"s")
    f=_Frame(b,x,z,"s")
    # 十间非奇数柱网，挑檐、梁架与槛墙同轴。东西各一门，隔扇与收贮板架推拟。
    t.fill(-20,69,-4,20,69,4,"andesite")
    t.fill(-19,69,-3,19,69,3,STONE)
    cols=(-19,-15,-11,-7,-3,1,5,8,11,16,19)
    t.fill(-19,70,-3,19,74,3,"air")
    for j in (-1,1):
        _brackets(f,cols,3*j,j,70,75,"service",1)
        t.fill(19*j,70,-3,19*j,74,3,"white_terracotta")
        t.fill(-19,74,3*j,19,74,3*j,"dark_oak_log[axis=x]")
        for a,c in zip(cols,cols[1:]):
            t.fill(a+1,70,3*j,c-1,73,3*j,"white_terracotta")
            if j==1 and a not in (-7,11):
                t.fill(a+1,72,3,c-1,72,3,"spruce_trapdoor[half=top,open=true,facing=north]")
                t.fill(a+1,73,3,c-1,73,3,WOOD)
    for u in cols:
        for j in (-3,3):
            t.put(u,70,j,PALE)
            t.fill(u,71,j,u,73,j,"stripped_spruce_log")
        t.fill(u,74,-3,u,74,3,"dark_oak_log[axis=z]")
    _roof(f,75,39,7,1,"gable","gray","service",cols)
    t.fill(8,70,-2,8,73,2,WOOD)
    for a,c in ((-7,-3),(11,16)):
        t.fill(a+1,70,3,c-1,72,3,"air")
        t.fill(a+1,73,3,c-1,73,3,INK)
        t.fill(a+1,69,5,c-1,69,5,"stone_brick_stairs[facing=north]")
        t.fill(a,74,0,c,74,0,"dark_oak_log[axis=x]")
        t.put(a+2,73,0,"lantern[hanging=true]")
        t.fill(a+1,68,6,c-1,68,9,"polished_andesite")
    for a,c in zip(cols,cols[1:]):
        t.fill(a+1,70,-2,c-1,70,-2,"spruce_slab[type=top]")
        t.fill(a+1,72,-2,c-1,72,-2,"spruce_slab[type=top]")
        if (c-a)==4:t.put(a+2,71,-2,"barrel[facing=south]")
    # 长排东北仅一短排值房。北墙转南贴西山，院口见于平面西段断笔。
    wall(b,3843,69,2777,3846,2777,height=4)
    # 西段落在楼东山边，把墙帽向内收，留出原楼角柱。
    for v in range(2778,2782):
        b.set(3843,69,v,STONE)
        b.fill(3843,70,v,3843,71,v,"white_terracotta")
        b.set(3843,72,v,"deepslate_tiles")
        b.set(3843,73,v,"deepslate_tile_slab")
        b.set(3844,72,v,"deepslate_tile_slab")
    wall(b,3886,69,2777,3887,2777,height=4)
    wall(b,3874,69,2764,3887,2764,height=4)
    for lo,hi in ((2764,2771),(2775,2776)):
        wall(b,3874,69,lo,3874,hi,height=4)
    b.fill(3874,72,2771,3874,72,2775,"dark_oak_log[axis=z]")
    b.fill(3874,73,2771,3874,73,2775,"deepslate_tile_slab")
    b.fill(3871,68,2772,3882,68,2774,"andesite")
    hall(b,3880,69,2767,11,5,bays=3,h=6,base=1,style="service",
         roof="gable",overhang=1,interior=False)
    q=Room(b,3880,2767,"s")
    _su_face(q,(-5,-2,2,5),-2,lights=())
    _su_face(q,(-5,-2,2,5),2,((-1,1),))
    # 通式后阶会吞掉贴墙的三格，按北墙通线复位，不向后山另开口。
    b.fill(3879,69,2764,3881,69,2764,STONE)
    b.fill(3879,70,2764,3881,71,2764,"white_terracotta")
    b.fill(3879,72,2764,3881,72,2764,"deepslate_tiles")
    q.fill(-4,70,-1,-3,70,1,"spruce_slab[type=top]")
    q.fill(3,70,-1,4,70,0,WOOD)
    q.put(0,73,0,"lantern[hanging=true]")
    b.fill(3879,68,2771,3881,68,2774,PALE)
    # 院隔分内外，值房从楼后西口入。后坡沿地势在距墙一格前收低。
    b.fill(3886,68,2773,3887,68,2776,"andesite")
    b.fill(3886,68,2778,3887,68,2790,"andesite")
    for u in range(3848,3874):
        for v in range(2752,2773):
            h=int(7.55-hypot((u-3861-.35*(v-2763))*.46,(v-2763)*.69))
            h=min(h,3874-u,2773-v)
            if h>0:
                b.fill(u,68,v,u,67+h,v,"dirt")
                b.set(u,68+h,v,"grass_block" if (u+3*v)%13 else "tuff")
    b.fill(3860,68,2789,3886,68,2790,"andesite")
    b.fill(3878,68,2790,3880,68,2810,"andesite")


def _eastern_study(b):
    # 书3图86、书4图2-2B-84。澄光榭三间，北边廊道贴檐穿过。
    x,z=3864,2816
    gallery(b,3879,69,2812,3879,2827,width=5)
    gallery(b,3878,69,2812,3879,2812,width=5)
    hall(b,x,69,z,13,9,bays=3,h=8,base=1,style="garden",roof="juan",
         overhang=2,interior=False)
    # 西东檐柱各留一支作廊口。南檐次间为低槛，明间通庭。
    t=Room(b,x,z,"s")
    t.fill(-6,70,-5,6,75,-2,"air")
    t.fill(-6,75,-4,6,75,-4,"dark_oak_log[axis=x]")
    for j in (-6,-2,2,6):
        t.fill(j,76,-4,j,76,4,"dark_oak_log[axis=z]")
        for v in (-5,-2,4):
            t.put(j,70,v,PALE)
            t.fill(j,71,v,j,74,v,RED)
            t.put(j,75,v,GREEN)
    for j in (-1,1):
        t.fill(j*6,70,-1,j*6,74,3,"white_terracotta")
        t.fill(j*6,71,0,j*6,73,2,"white_stained_glass_pane")
        t.fill(j*3,70,4,j*5,74,4,"air")
        t.fill(j*3,70,4,j*5,70,4,WOOD)
        t.fill(j*3,74,4,j*5,74,4,INK)
        t.fill(j*3,70,-2,j*5,74,-2,"spruce_planks")
        t.fill(j*3,71,-2,j*5,73,-2,"white_stained_glass_pane")
        t.fill(j*4,71,-2,j*4,73,-2,"stripped_spruce_log")
    t.fill(-1,70,-5,1,73,4,"air")
    t.fill(-1,74,-2,1,74,-2,INK)
    t.fill(-1,74,4,1,74,4,INK)
    t.put(0,75,0,"lantern[hanging=true]")
    for j,face in ((-1,"south"),(1,"north")):
        t.fill(-1,69,6*j,1,69,6*j,"stone_brick_stairs[facing="+face+"]")
    # 甬道接榭北阶与库门。西口接原问月楼东廊，东口沿北廊转南至协性斋。
    b.fill(3863,68,2790,3865,68,2809,"andesite")
    b.fill(3863,68,2823,3865,68,2836,"andesite")
    b.fill(3871,69,2811,3872,69,2813,STONE)
    b.fill(3871,70,2811,3872,73,2813,"air")
    # 协性斋内折在西北，长边在南。取三面围石，后接折廊，南面由阶落地。
    for x0,z0,x1,z1 in ((3874,2827,3881,2832),(3869,2832,3881,2840)):
        b.fill(x0-1,69,z0-1,x1+1,69,z1+1,PALE)
        b.fill(x0,69,z0,x1,69,z1,WOOD)
        b.fill(x0,70,z0,x1,74,z1,"air")
    for a,c,u,v in ((3869,2832,3874,2832),(3874,2827,3874,2832),
                    (3874,2827,3881,2827),(3881,2827,3881,2840),
                    (3869,2840,3881,2840),(3869,2832,3869,2840)):
        b.fill(a,70,c,u,74,v,"white_terracotta")
        b.fill(a,75,c,u,75,v,"dark_oak_log[axis="+("x]" if a!=u else "z]"))
        if a==u:b.fill(a,71,c+1,u,73,v-1,"white_stained_glass_pane")
        else:b.fill(a+1,71,c,u-1,73,v,"white_stained_glass_pane")
    for x0,z0 in ((3869,2832),(3874,2832),(3874,2827),(3881,2827),
                  (3881,2832),(3881,2836),(3881,2840),(3869,2840),
                  (3869,2836),(3874,2840),(3878,2840),(3877,2827)):
        b.set(x0,70,z0,PALE)
        b.fill(x0,71,z0,x0,74,z0,RED)
        b.set(x0,75,z0,GREEN)
    for x0,z0 in ((3879,2827),(3876,2840)):
        b.fill(x0-1,70,z0-1,x0+1,73,z0+1,"air")
        b.fill(x0-1,74,z0,x0+1,74,z0,INK)
    for x0 in (3874,3878):
        b.fill(x0,75,2828,x0,75,2839,"dark_oak_log[axis=z]")
    for z0 in (2832,2836):
        b.fill(3870,75,z0,3880,75,z0,"dark_oak_log[axis=x]")
    b.fill(3870,70,2834,3870,70,2838,"spruce_slab[type=top]")
    b.set(3874,74,2836,"lantern[hanging=true]")
    b.set(3878,74,2832,"lantern[hanging=true]")
    # 两坡交叠取较高者，接成曲尺。图档没有檩高和彩色。
    for xx in range(3867,3884):
        for zz in range(2825,2843):
            a=min(xx-3872,3883-xx,zz-2825,2838-zz)
            c=min(xx-3867,3883-xx,zz-2830,2842-zz)
            if max(a,c)<0:continue
            h=max(min(xx-3872,3883-xx,zz-2825) if a>=0 else -1,c)
            h=min(6,h)
            y=76+h//2
            b.fill(xx,76,zz,xx,y,zz,"deepslate_tiles")
            if h>=5:b.set(xx,y+1,zz,"polished_deepslate_slab")
            elif h%2:b.set(xx,y+1,zz,"deepslate_tile_slab")
    wall(b,3882,69,2840,3887,2840,height=4)
    for x0,z0,h in ((3871,2829,3),(3874,2825,4),(3867,2833,2),
                    (3867,2838,3),(3871,2842,4),(3880,2842,3),(3884,2843,2),(3886,2845,1)):
        for a in range(-1,2):
            for c in range(-1,2):
                n=h-abs(a)-abs(c)
                if n<1 or (x0+a<=3865) or (x0==3874 and a==1):continue
                b.fill(x0+a,69,z0+c,x0+a,68+n,z0+c,("tuff","andesite","cobblestone")[(x0+a+c)%3])


    # 转角斋与南面套殿间无连檐。留出斋前空地，石路分至两楼门。
    b.fill(3875,69,2842,3877,69,2842,"stone_brick_stairs[facing=north]")
    b.fill(3875,68,2843,3877,68,2849,"andesite")
    b.fill(3867,68,2848,3877,68,2850,"andesite")
    b.fill(3867,68,2851,3869,68,2875,"andesite")
    b.fill(3854,68,2859,3881,68,2861,"andesite")
    b.fill(3879,68,2861,3881,68,2876,"andesite")
    _east_bends157(b)


def _east_bends157(b):
    # 书3图86，书4图2-2B-84。问月楼折廊两处短头并为角间。
    # 仍用楼东廊的台明高和原榭的高檐，梁柱对位与踏步为适配格距。
    xb,zb="dark_oak_log[axis=x]","dark_oak_log[axis=z]"
    tile,edge="deepslate_tiles","deepslate_tile_slab"
    def post(x,z):
        b.set(x,70,z,PALE)
        b.fill(x,71,z,x,72,z,RED)
        b.set(x,73,z,GREEN)
    for x,z in ((3854,2812),(3856,2814),(3862,2810),(3868,2810),
                (3874,2810),(3874,2814),(3881,2812),
                (3878,2810),(3879,2810),(3880,2810),(3878,2814),(3880,2814)):
        b.fill(x,70,z,x,73,z,"air")
    b.fill(3854,69,2813,3855,69,2814,STONE)
    b.fill(3854,74,2813,3854,74,2814,zb)
    b.fill(3855,74,2814,3857,74,2814,xb)
    b.fill(3854,75,2813,3856,75,2814,tile)
    b.fill(3853,75,2813,3853,75,2814,edge)
    b.fill(3854,75,2815,3855,75,2815,edge)
    b.set(3855,76,2813,edge)
    b.fill(3856,75,2809,3857,75,2809,tile)
    post(3854,2814)
    b.set(3855,73,2812,"air")
    b.set(3855,73,2814,"dark_oak_stairs[facing=west,half=top]")
    b.set(3854,73,2813,"dark_oak_stairs[facing=south,half=top]")
    b.fill(3881,69,2810,3881,69,2811,STONE)
    b.fill(3881,74,2810,3881,74,2811,zb)
    b.fill(3881,75,2810,3881,75,2811,tile)
    b.fill(3882,75,2810,3882,75,2811,edge)
    b.set(3881,75,2809,edge)
    b.fill(3876,75,2812,3876,75,2814,tile)
    b.set(3880,76,2812,edge)
    b.fill(3878,75,2815,3879,75,2815,tile)
    b.set(3880,73,2812,"air")
    b.set(3880,73,2810,"dark_oak_stairs[facing=east,half=top]")
    b.set(3880,73,2814,"dark_oak_stairs[facing=east,half=top]")
    for z in (2811,2813):
        b.set(3874,73,z,"air")
        for x in (3878,3880):
            b.set(x,73,z,"air")
    b.set(3879,73,2811,"air")
    for x in (3873,3877,3881):
        post(x,2810)
        post(x,2814)
        b.fill(x,74,2811,x,74,2813,zb)
        b.set(x,73,2811,"dark_oak_stairs[facing=north,half=top]")
        b.set(x,73,2813,"dark_oak_stairs[facing=south,half=top]")
    # 库前细线向西错进一间穿廊，沿斋西山石向榭南折。只在脚下间置散石。
    b.fill(3878,68,2799,3880,68,2810,"grass_block")
    b.fill(3874,68,2796,3880,68,2798,"andesite")
    b.fill(3874,68,2799,3876,68,2809,"andesite")
    b.fill(3874,69,2809,3876,69,2809,"stone_brick_stairs[facing=south]")
    b.fill(3874,69,2815,3876,69,2815,"stone_brick_stairs[facing=north]")
    for x,z in ((3875,2816),(3874,2817),(3875,2819),(3874,2821),(3872,2822),
                (3871,2824),(3870,2825),(3868,2826),(3868,2828),(3866,2830)):
        b.set(x,68,z,"andesite")
    for x,z,h in ((3876,2818,1),(3876,2819,2),(3876,2820,1),(3876,2822,1),
                  (3875,2823,2),(3876,2823,2),(3875,2824,3),(3875,2825,1),
                  (3872,2827,2),(3872,2828,2),(3872,2829,1),(3867,2835,1),
                  (3867,2836,2),(3882,2842,1),(3883,2842,2),(3885,2844,1)):
        b.fill(x,69,z,x,68+h,z,("tuff","andesite","cobblestone")[(x+z)%3])
    # 协性斋外转两面留檐步，内线随折角退入。内檐隔扇和两门槛石推拟。
    for a,c in ((2828,2831),(2833,2835),(2837,2839)):
        b.fill(3881,70,a,3881,70,c,WOOD)
        b.fill(3881,71,a,3881,74,c,"air")
    for a,c in ((3870,3873),(3879,3880)):
        b.fill(a,70,2840,c,70,2840,WOOD)
        b.fill(a,71,2840,c,74,2840,"air")
    b.fill(3878,69,2827,3880,69,2827,"polished_andesite")
    b.fill(3875,69,2840,3877,69,2840,"polished_andesite")
    for a,c,u,v in ((3878,2829,3878,2838),(3871,2838,3878,2838),
                    (3871,2834,3871,2838),(3871,2834,3876,2834),
                    (3876,2829,3876,2834),(3876,2829,3878,2829)):
        b.fill(a,74,c,u,74,v,INK)
    for x,z in ((3878,2829),(3878,2834),(3878,2838),(3874,2838),
                (3871,2838),(3871,2834),(3876,2834),(3876,2829)):
        b.set(x,70,z,PALE)
        b.fill(x,71,z,x,73,z,"stripped_spruce_log")
    for a,c,u,v in ((3878,2830,3878,2833),(3872,2838,3873,2838)):
        b.fill(a,70,c,u,70,v,WOOD)
        b.fill(a,71,c,u,73,v,"white_stained_glass_pane")
    b.set(3877,74,2832,"lantern[hanging=true]")


def _east_upper_court(b):
    # 图86楼西北有套殿，南接后殿东廊。复用原有两层楼，楼东另有两间。
    gallery(b,3856,69,2875,3856,2887,width=5)
    hall(b,3856,69,2870,13,13,bays=3,h=7,base=1,style="study",
         roof="juan",overhang=1,interior=False)
    b.fill(3855,70,2874,3857,73,2878,"air")
    b.fill(3854,69,2878,3858,69,2878,WOOD)
    b.fill(3855,68,2857,3857,68,2862,"andesite")
    _cui_bays162(b,2882)
    b.fill(3879,68,2888,3881,68,2893,"andesite")
    # 补齐二层楼南檐至东门西廊间三格落差。小轩南面短折墙止于西所界。
    gallery(b,3868,69,2891,3868,2896,width=5)
    b.fill(3867,69,2891,3869,69,2896,PALE)
    wall(b,3876,69,2894,3887,2894,height=4)
    wall(b,3876,69,2895,3876,2895,height=4)


def _cui_bays162(b,z,porch=False):
    # 东轩前后两檐用两间柱网，西间朝庭，东间作槛窗。
    from timber import _Frame, _brackets, _roof
    t=Room(b,3882,z,"s")
    f=_Frame(b,3882,z,"s")
    t.fill(-5,69,-5,5,69,5,PALE)
    t.fill(-4,69,-4,4,69,4,STONE)
    t.fill(-4,70,-4,4,74,4,"air")
    for j in (-4,4):
        t.fill(j,70,-3,j,73,3,"white_terracotta")
        t.fill(-4,74,j,4,74,j,"dark_oak_log[axis=x]")
        _brackets(f,(-4,0,4),j,j//4,70,75,"garden",1)
        for u in (-4,0,4):
            t.put(u,70,j,PALE)
            t.fill(u,71,j,u,74,j,RED)
            t.fill(u,74,-4,u,74,4,"dark_oak_log[axis=z]")
        _su_face(t,(-4,0,4),j,((-3,-1),),inset=j//2 if porch else 0)
    _roof(f,75,9,9,1,"juan","gray","garden",(-4,0,4))
    t.fill(2,70,-1 if porch else -3,3,70,1 if porch else 2,"spruce_slab[type=top]")
    t.put(0,73,0,"lantern[hanging=true]")

def _cui_join162(b):
    # 图86以阁进深约12格计，轩心北出8格，西间通庭。两檐按浅廊处理。
    _cui_bays162(b,2876,True)
    b.fill(3879,68,2882,3881,68,2887,"andesite")
    b.fill(3878,69,2888,3878,69,2890,"stone_brick_stairs[facing=west]")
    # 阁东南折至宫门后。就旧西廊东缘收接，不向所墙另开门。
    for z in range(2892,2910):
        edge=3874 if z<2902 else 3872
        b.fill(3871,69,z,edge,69,z,PALE)
        if z<2903:
            b.set(3874,74,z,"dark_oak_log[axis=z]")
            b.fill(3872,75,z,3874,75,z,"deepslate_tiles")
            b.set(3875,75,z,"deepslate_tile_slab")
            b.set(3873,76,z,"deepslate_tile_slab")
        else:
            b.set(3872,75,z,"deepslate_tile_slab")
    b.fill(3872,75,2891,3874,75,2891,"deepslate_tiles")
    b.set(3873,76,2891,"deepslate_tile_slab")
    b.set(3875,75,2891,"deepslate_tile_slab")
    b.set(3874,74,2891,"dark_oak_log[axis=z]")
    for z in (2892,2897,2902):
        b.set(3874,70,z,PALE)
        b.fill(3874,71,z,3874,73,z,RED)
        b.fill(3871,74,z,3873,74,z,"dark_oak_log[axis=x]")
    # 北山墙止于门屋，不使院垣穿过整间。保留三间门屋进深和门额。
    for z in range(2904,2910):
        b.fill(3876,70,z,3876,74,z,"air")
        for x in (3875,3877):
            b.set(x,73,z,"air")
    # 图86与展品3的套殿西南短折。贴后殿东北檐收脚，原殿台高一格。
    for z in range(2874,2888):
        b.fill(3844,69,z,3846,69,z,PALE)
        b.fill(3844,75,z,3846,75,z,"deepslate_tiles")
        b.set(3845,76,z,"deepslate_tile_slab")
        for x in (3844,3846):
            if x==3846 and z==2875:
                continue
            b.set(x,74,z,"dark_oak_log[axis=z]")
            if z in (2874,2876,2881,2886):
                b.set(x,70,z,PALE)
                b.fill(x,71,z,x,73,z,RED)
                b.set(3845,74,z,"dark_oak_log[axis=x]")
    for x in (3847,3848):
        b.fill(x,69,2874,x,69,2876,PALE)
        b.fill(x,75,2874,x,75,2876,"deepslate_tiles")
        for z in (2874,2876):
            b.set(x,74,z,"dark_oak_log[axis=x]")
    b.fill(3845,76,2875,3848,76,2875,"deepslate_tile_slab")
    b.fill(3844,70,2887,3845,70,2887,"stone_brick_stairs[facing=south]")
    b.fill(3844,75,2888,3846,75,2888,"deepslate_tiles")
    b.fill(3844,74,2888,3846,74,2888,"dark_oak_log[axis=x]")
    b.set(3845,76,2888,"deepslate_tile_slab")
    b.fill(3849,75,2874,3849,75,2876,"deepslate_tiles")
    b.set(3848,70,2876,PALE)
    b.fill(3848,71,2876,3848,73,2876,RED)
    b.fill(3843,75,2874,3843,75,2888,"deepslate_tile_slab")
    b.fill(3847,75,2877,3847,75,2888,"deepslate_tile_slab")
    b.fill(3843,75,2873,3848,75,2873,"deepslate_tile_slab")
    # 图86套殿南、阁西墨石两丛。保留中间的空隙，低处不挡套殿南口。
    for x,z,h in ((3848,2882,1),(3849,2882,2),(3848,2883,3),(3849,2883,1),
                  (3847,2884,2),(3848,2884,2),(3847,2885,1),(3851,2885,1),
                  (3851,2886,2),(3852,2886,2),(3852,2887,3),(3851,2888,1),
                  (3852,2888,2),(3853,2888,1),(3852,2889,1)):
        b.fill(x,69,z,x,68+h,z,"tuff")
        b.set(x,68+h,z,("andesite","stone","stone_slab")[(x+z+h)%3])

def cui_return162(A,low,ox=0,oz=0):
    # 旧轩与阁重用一列台明。仅剔旧轩自有的格子，再补贴檐和转折。
    import numpy as np
    from voxel import B
    from blockstates import sid,NAME,PLANT
    from connections import repair
    a,c=3840,2867
    view=A[c-oz:2913-oz,65-low:83-low,a-ox:3890-ox]
    assert view.shape==(46,18,50)
    buf=view.copy()
    old=B()
    _cui_bays162(old,2882)
    for (x,y,z),s in old.blocks.items():
        if s=="air" or (x==3877 and y==69):
            continue
        p=(z-c,y-65,x-a)
        if NAME[int(view[p])]==NAME[sid(s)]:
            buf[p]=0
    b=B()
    _cui_join162(b)
    for (x,y,z),s in b.blocks.items():
        p=(z-c,y-65,x-a)
        v=int(buf[p])
        if v and NAME[v]!=NAME[sid(s)] and not (PLANT[v] or y==68 and NAME[v]=="grass_block"
                or 2904<=z<=2909 and s=="air" and NAME[v] in ("white_terracotta","deepslate_tiles","deepslate_tile_slab")):
            raise ValueError(("翠合轩",x,y,z,NAME[v],s))
        buf[p]=sid(s)
    z,y,x=np.nonzero(buf!=view)
    if x.size:
        repair(buf,x,y,z)
        n=int(np.count_nonzero(buf!=view))
        view[:]=buf
        return n
    return 0

def _east_palisade_rooms(b):
    # 栅外三间值房以南的小直房。三十年图分二，咸丰图重线之间见三格。
    # 取西向，不接入总墙，也不延用值房签。
    x,z=3957,3334
    hall(b,x,69,z,13,7,bays=3,h=6,base=1,style="service",facing="w",
         roof="gable",overhang=1,interior=False)
    t=Room(b,x,z,"w")
    _su_face(t,(-6,-2,2,6),-3,lights=())
    _su_face(t,(-6,-2,2,6),3,((-1,1),))
    for u in (-4,4):
        t.fill(u-1,70,-2,u+1,70,-1,"spruce_slab[type=top]")
    t.put(0,73,0,"lantern[hanging=true]")
    b.fill(3940,68,3333,3952,68,3335,"andesite")
    b.fill(3939,68,3317,3941,68,3333,"andesite")
    # 栅口外的横路原向南折往四局。北行沿栅东侧空地走到两排房前，窄土径为推拟。
    b.fill(3930,68,3334,3931,68,3371,"coarse_dirt")
    b.fill(3932,68,3334,3939,68,3335,"packed_mud")
    # 山脚旧土路的盲端留在墙内，去掉西侧穿墙的路头。
    for v,a in ((3314,3972),(3315,3971),(3316,3970),(3317,3971),(3318,3972)):
        b.fill(a,68,v,3977,68,v,"grass_block")
    # 直房南梢的两格土边，绕山墙到屋后。东面不接园内横房。
    b.fill(3950,68,3336,3951,68,3343,"coarse_dirt")
    b.fill(3952,68,3342,3963,68,3343,"coarse_dirt")
    # 南梢向折角外侧过渡为草土，保留原看屋脚位的地面。
    b.fill(3964,68,3343,3975,68,3343,"grass_block")
    b.fill(3975,68,3337,3975,68,3342,"grass_block")
    b.set(3975,68,3336,"coarse_dirt")


def palace(b):
    # 寝宫总平面图 86，以工字殿为基准，问月楼北瞰东湖。
    land(b,1006,986,1034,1052)
    land(b,1035,980,1072,1016)
    land(b,1036,1016,1060,1045)
    path(b,(1020,976),(1020,1056),w=7)
    fence(b,(1009,1039),(1009,1052))
    fence(b,(1033,1012),(1033,1037),(1037,1037))
    inner_palace_gate(b)
    for j in (-1,1):
        _fuchun_side(b,j)
        yishou_duty(b,j)
        if j>0:
            walk(b,(1020+j*9,1051),(1020+j*9,1048))
        else:
            _yishou_west(b)
        walk(b,(1020+j*9,1037.25),(1020+j*5.25,1037.25))
        walk(b,(1020+j*5.25,1029.75),(1020+j*8,1029.75),(1020+j*8,1033),
             (1020+j*8,1037.25))
        path(b,(1020,1045),(1020+j*8,1045))
    yishou_hall(b)
    walk(b,(1020,1017.75),(1020,1023.75),w=9)
    house(b,1020,1027,41,27,5,None,style="palace",base=2,h=9,porch=True)
    house(b,1020,1014,41,31,5,None,style="palace",base=2,h=10,porch=True)
    royal_rooms(b)
    rear_bedchamber(Room(b,*P(1020,1014),"s"))
    moon_court(b)
    garden(b,(1014,1004),(1025,995),(1014,991),(1034.5,1001.75),(1030,1031))
    t=house(b,1020,985,37,15,5,"view",up=True,porch=True)
    # 570 第 166 页记楼下设宝座床。取西次间向南，中央保留到北埠的出路。
    t.fill(-11,70,-4,-5,70,-2,INK)
    t.fill(-11,71,-4,-5,71,-4,"mangrove_planks")
    t.fill(-10,71,-3,-6,71,-2,"yellow_carpet")
    t.fill(-10,72,-4,-6,73,-4,INK)
    t.fill(-9,72,-4,-7,73,-4,"yellow_terracotta")
    for a in (-11,-5):
        t.fill(a,71,-3,a,71,-2,"dark_oak_slab")
        t.put(a,72,-4,"chiseled_sandstone")
    _wenyue_rear(t)
    a,c=P(1020,985)
    lintel(b,a,85,c+7,"問月樓")
    # 问月楼北以一段甬路直抵岸头，取消落在岸内小水槽的另一截木埠。
    path(b,(1020,982),(1020,972.5),w=5)
    lake_landing(b,1020,972.5,"n")
    _weizao_north_link(b)
    walk(b,(1025,985),(1028,985),(1028,991),(1034,991))
    # 东园的楼、斋和转折曲廊，西园三路。
    house(b,1031,1009,17,13,3,"music",up=True)
    house(b,1030,1022,23,11,5,"library",f="w",roof="juan")
    walk(b,(1031,1012),(1031,1018))
    _east_store_row(b)
    _eastern_study(b)
    _east_upper_court(b)
    walk(b,(1025.25,1017.25),(1028,1017.25),(1028,1010))
    walk(b,(1025.25,1029.75),(1032,1029.75),(1032,1034),(1028,1034))
    # 东山廊门有图88原注，横廊比台明低一级。外侧两格对中门口。
    x0,z0=P(1020,1027)
    b.fill(x0+22,70,z0+11,x0+22,70,z0+12,"stone_brick_stairs[facing=west]")
    chamber_gate(b)
    _west_palace(b)
    _southwest_xuan147(b)
    _double_quarters(b)
    _su_east_yard(b)
    # 样 088-6-1，咸丰九年至十年修房底样。原图各小院宽窄参差，
    # 北部蔡常在三间院与东列两个五间院相邻。图中“女子住”排房在南。
    fence(b,(1035,1020),(1061,1020),(1061,1038),(1041,1038),
          (1041.25,1038),(1041.25,1043),(1040.25,1043),(1040.25,1049.75))
    fence(b,(1035,1020),(1035,1037))
    fence(b,(1049,1020),(1049,1051.25))
    fence(b,(1041,1020),(1041,1034),(1041.25,1034),(1041.25,1038))
    fence(b,(1041,1025),(1035,1025))
    # 李院南界中央原有通道接茶药院方向，图90未标角门，按既有穿行暂留。
    for u,v in ((1038,1020),(1045,1020),(1038,1025),(1045,1038),(1055,1038)):
        through(b,u,v,1)
        framed_way(b,P(u,v)[0],69,P(u,v)[1])
    for u,v in ((1035,1027),(1041,1034),(1061,1028.25),
                (1049,1037)):
        through(b,u,v,1,2)
    path(b,(1033,1017.75),(1066,1017.75),w=3)
    path(b,(1066,1017.75),(1066,1028.25),(1061,1028.25),w=3)
    path(b,(1035,1027),(1038,1027),(1038,1034),(1042,1034),w=3)
    path(b,(1045,1035),(1045,1039),w=3)
    chamber_store(b)
    two_lodgings(b)
    _su_cai(b)
    _su_chang(b)
    cheng_lodging(b)
    west_screen(b)
    _cheng_corner_gate(b)
    _screen_return130(b)
    # 井下沿贴成嫔南房前檐，位于头两间之交偏西，避开门前踏步。
    well_head(b,1033.75,1049.25,against_eave=True)
    b.fill(3880,68,3042,3883,68,3042,"polished_andesite")
    b.fill(3881,68,3043,3883,68,3044,"polished_andesite")
    # 寿茶房、寿药房和西侧佳嫔院。两院以抱厦房分前后，外有井和影壁。
    fence(b,(1047,1053),(1056,1053),(1056,1075),(1047,1075),(1047,1053))
    wall(b,3900,69,3100,3906,3100)
    wall(b,3922,69,3100,3932,3100)
    through(b,1056,1061,1,2)
    _su_medicine_gate(b)
    path(b,(1051.5,1056),(1051.5,1072.5),(1053,1072.5),(1053,1074.25),
         (1051.5,1074.25),(1051.5,1077),w=3)
    path(b,(1039,1058.75),(1042.25,1058.75),(1042.25,1055),w=3)
    path(b,(1042.25,1058.75),(1042.5,1058.75),(1042.5,1061),w=3)
    jia_lodging(b)
    well_head(b,1044.5,1065)
    _su_service(b)
    garden(b,(1030,1058),(1059,1054),(1058,1069))
    _shou_mound(b)
    _shou_foot(b)


def _tianxin_house(b):
    # 样097-2、086-4画出横长的五间身、两面各出短抱厦。三间共缝，前后同一台明。
    x,z=P(935,992)
    t=Room(b,x,z,"s")
    hall(b,x,69,z,33,15,bays=5,h=9,base=1,roof="juan",overhang=2,
         interior=False,style="garden")
    # 身内五间通开，山面参复原画留白。外两间檐下设槛，避开明间对景。
    t.fill(-15,70,-7,15,76,7,"air")
    t.fill(-15,69,-7,15,69,7,"polished_andesite")
    for s in (-1,1):
        for v in range(-7,8):
            t.put(s*16,70,v,STONE)
            t.fill(s*16,71,v,s*16,76,v,"white_terracotta")
        for v in (-7,-2,2,7):
            t.put(s*16,70,v,PALE)
            t.fill(s*16,71,v,s*16,76,v,RED)
        for v,y in ((-5,78),(-4,79),(-2,80),(0,81),(2,80),(4,79),(5,78)):
            t.put(s*16,y,v,"dark_oak_log[axis=z]")
        t.fill(s*10,77,-7,s*10,77,7,"dark_oak_log[axis=z]")
        t.fill(s*4,77,-7,s*4,77,7,"dark_oak_log[axis=z]")
        # 进深只出四格。梁下三间可互通，靠山一面两端收以短墙。
        t.fill(-11,69,7*s,11,69,12*s,PALE)
        t.fill(-10,69,7*s,10,69,11*s,"polished_andesite")
        t.fill(-3,69,0,3,69,11*s,"stripped_spruce_log[axis=z]")
        t.fill(-3,69,13*s,3,69,13*s,
               "stone_brick_stairs[facing="+("north" if s>0 else "south")+"]")
        for side in (-1,1):
            t.fill(4*side,69,12*s,4*side,69,13*s,PALE)
            t.put(4*side,70,12*s,"smooth_stone_slab")
            a,c=sorted((side*11,side*15))
            t.fill(a,70,7*s,c,70,7*s,INK)
            t.fill(a,76,7*s,c,76,7*s,"dark_oak_log[axis=x]")
            t.fill(a,75,7*s,c,75,7*s,GREEN)
            t.fill(a,74,7*s,c,74,7*s,
                   "spruce_trapdoor[open=true,facing="+("south" if s>0 else "north")+"]")
            t.fill(a,70,6*s,c,70,6*s,"spruce_slab")
            t.fill(10*side,70,s*8,10*side,70,s*10,STONE)
            t.fill(10*side,71,s*8,10*side,75,s*10,"white_terracotta")
            t.fill(10*side,76,s*8,10*side,76,s*10,INK)
            lo,hi=sorted((side*5,side*9))
            t.fill(lo,70,11*s,hi,70,11*s,"mangrove_fence")
            t.fill(lo,70,10*s,hi,70,10*s,"dark_oak_slab")
            t.fill(3*side,70,s*11,3*side,74,s*11,
                   "spruce_trapdoor[open=true,facing="+("east" if side<0 else "west")+"]")
        for v in (7,11):
            t.fill(-10,76,s*v,10,76,s*v,"dark_oak_log[axis=x]")
            t.fill(-10,75,s*v,10,75,s*v,GREEN)
            for u in (-10,-4,4,10):
                t.put(u,70,s*v,PALE)
                t.fill(u,71,s*v,u,75,s*v,RED)
                for j in (-1,1):
                    if abs(u+j)<10:
                        t.put(u+j,74,s*v,"dark_oak_stairs[half=top,facing="+("east" if j<0 else "west")+"]")
        # 抱厦短坡顺接正身，收掉相交处原有的悬檐及内向踏跺。
        t.fill(-11,77,6*s,11,79,9*s,"air")
        t.fill(-16,77,7*s,16,77,7*s,"dark_oak_log[axis=x]")
        for v,h in ((6,79),(7,79),(8,79),(9,78),(10,78),(11,78),(12,78),(13,77)):
            t.fill(-11,h,s*v,11,h,s*v,"deepslate_tiles" if v in (9,10,13) else "deepslate_tile_slab")
            if h>77:
                t.fill(-11,h-1,s*v,11,h-1,s*v,"deepslate_tiles")
            for side in (-1,1):
                t.put(side*11,h,s*v,RIM if v in (9,10,13) else "polished_deepslate_slab")
        for u in (-10,-4,4,10):
            t.fill(u,77,s*7,u,77,s*12,"dark_oak_log[axis=z]")
        for u in (-7,7):
            t.put(u,74,s*11,"lantern[hanging=true]")
        lintel(b,x,75,z+11*s,"天心水面" if s<0 else "玩鶴亭",north=s<0)
    # 靠山两端分设窄案、低凳。未见室内图或陈设清册，不作特定寝居。
    for a in (-15,15):
        t.fill(a,70,-4,a,70,4,"dark_oak_slab")
        t.fill(a,71,-4,a,71,4,"spruce_trapdoor[open=true,facing="+("east" if a<0 else "west")+"]")
        t.fill(a,70,-1,a,70,1,"spruce_slab[type=top]")
        t.put(a,71,0,"lantern")
    for u in (-10,10):
        t.fill(u,76,-6,u,76,6,"dark_oak_log[axis=z]")
        for v in (-6,6):
            t.put(u,75,v,"dark_oak_stairs[half=top,facing="+("south" if v<0 else "north")+"]")


def _jianbi_ring163(b,x,z):
    # 故宫书00004168与展品3。方亭的两根中分线通到外檐，廊深约占边长一成。
    # 下层调柱与上槛对缝，上层围护仍内收一格，以短梁承接。外檐、匾和轴线不移。
    for k,face in enumerate("swne"):
        t=Room(b,x,z,face)
        axis,cross=(("x","z") if k%2==0 else ("z","x"))
        t.fill(-11,69,11,11,69,11,"polished_andesite")
        t.fill(-12,69,12,12,69,12,"andesite")
        for u in (-11,-4,4,11):
            t.fill(u,70,11,u,76,11,"air")
        for u in (-12,-5,5,12):
            t.fill(u,69,12,u,70,12,PALE)
            t.fill(u,71,12,u,76,12,RED)
        t.fill(-12,77,12,12,77,12,"dark_oak_log[axis="+axis+"]")
        for side in (-1,1):
            # 上部窗带随中柱分间，廊枋不再横挪一格再折回。
            u=side*5
            t.put(side*4,76,12,"air")
            t.put(u,76,13,"dark_oak_stairs[half=top,facing="+DIR[(k+2)%4]+"]")
            t.put(side*4,77,11,GREEN)
            t.put(side*4,78,11,"dark_oak_log[axis="+axis+"]")
            t.fill(side*4,81,11,side*4,82,11,"orange_stained_glass")
            t.put(side*4,83,11,RED)
            t.fill(u,81,11,u,82,11,RED)
            t.put(u,83,11,GOLD)
            t.fill(u,77,11,u,77,15,"dark_oak_log[axis="+cross+"]")
            t.put(side*11,77,11,INK)
            t.fill(side*11,81,11,side*11,82,11,RED)
            t.put(side*11,77,12,"dark_oak_log[axis="+axis+"]")
            t.put(side*12,77,12,INK)
            # 旧石阶五格，檐下原只有三格宽。把栏端收至阶外，不增门扇。
            t.put(side*2,70,15,"air")
            t.put(side*3,70,15,"stripped_mangrove_log")
            t.put(side*3,71,15,"dark_oak_slab")
            # 外圈坐槛两边间在转角处相接。内侧留一路。
            t.put(side*14,70,14,"dark_oak_slab")
            t.put(side*6,70,14,"dark_oak_stairs[facing="+DIR[(k+side)%4]+"]")
    # 南北登舟位置承旧推拟。木踏两肩露土处换为错缝岸石，桩距、踏级与水界不变。
    for face in ("s","n"):
        t=Room(b,x,z,face)
        for side in (-1,1):
            t.put(3*side,67,40,"spruce_log[axis=z]")
            t.put(3*side,66,41,"spruce_log[axis=z]")
        # 两排旧桩间垫桁，最低一排利用原木垫层，水面不新增桩。
        t.fill(-2,67,39,2,67,39,"spruce_log[axis=x]")
        t.fill(-2,66,42,2,66,42,"spruce_log[axis=x]")

def jianbi_sills163(A,low,ox=0,oz=0):
    # 样097-2、书00004168的两正石组。只在两埠肩已有的十二列土唇换皮，
    # 不加入屋基占地，不造新口，不下探水床。若底材有异则整段不写。
    from blockstates import NAME,sid
    plan=[]
    for s in (-1,1):
        for d in (-1,1):
            for u,v,a,c in ((4,37,"stone","tuff"),(4,38,"mossy_cobblestone",None),
                            (5,38,"stone",None)):
                x,z=3568+d*u,3108+s*v
                for y,t in enumerate(("tuff" if u==5 else "andesite",)*2+(a,c),65):
                    if not t:
                        continue
                    p=(z-oz,y-low,x-ox)
                    val=int(A[p])
                    if val==sid(t):
                        continue
                    if NAME[val] not in ("dirt","grass_block","gravel","tuff","moss_block"):
                        raise ValueError(("鉴碧亭埠肩",x,y,z,NAME[val]))
                    plan.append((p,sid(t)))
    for p,val in plan:
        A[p]=val
    return len(plan)

def jianbi(b):
    # 方形小岛，临水廊。南北各一座登舟台，不以陆堤分湖。
    land(b,947,1056,965,1074)
    x,z=P(956,1065)
    # 岸线从旧图，山石驳岸参 570 页 169 雪景及公园记录。压低近岸峰石，
    # 四面仍能由廊下望见湖水。岸脚收在原方岛以内，不占周围航道。
    for a in range(-36,37):
        for c in range(-36,37):
            d=max(abs(a),abs(c))
            if d<16:
                continue
            X,Z=x+a,z+c
            t=a if abs(c)==d else c
            k=abs(t)
            if d<=18:
                b.set(X,68,Z,"smooth_stone" if d==18 else "polished_andesite")
            elif d>=31 and k>4:
                bend=sin(a*.45+c*.11)+cos(c*.67-a*.21)
                h=round(.83*bend+(.6 if k>21 else 0))
                if d==36:
                    b.fill(X,63,Z,X,67,Z,"andesite")
                    b.set(X,66,Z,"mossy_cobblestone" if h<0 else "tuff")
                    b.set(X,68,Z,"tuff" if h<=0 else "stone")
                    if h>0:
                        b.set(X,69,Z,"andesite_slab")
                elif d>=34-h:
                    b.set(X,68,Z,"tuff")
                    if h>=0:
                        b.fill(X,69,Z,X,69+min(1,h),Z,"stone" if h==1 else "andesite")
                        if h==2:
                            b.set(X,71,Z,"andesite_slab")
            elif d>=35:
                b.fill(X,63,Z,X,68,Z,"andesite")
            elif d==28 and k<23:
                b.set(X,68,Z,"gravel")
    # 书00004168与样097-2。东西岸正中补石脚，方岛四隅收一层，
    # 两端埠头、原水界和通向亭身的十字路均不外推。
    for sign in (-1,1):
        # 半腰原低唇的八个露土端点。仅换覆面，不填相邻水格。
        for j in (-36,-4,4,36):
            u,v=x+37*sign,z+j
            b.land(u,v,u,v,67)
            b.fill(u,65,v,u,66,v,"andesite")
            b.set(u,67,v,"mossy_cobblestone" if abs(j)==36 else "tuff")
        for j in range(-4,5):
            u,v=x+36*sign,z+j
            b.set(u,65,v,"mossy_cobblestone" if j%3==0 else "tuff")
            b.set(u,66,v,"stone" if j%2 else "andesite")
            b.set(u,67,v,"tuff" if j%3 else "stone")
            b.set(u,68,v,"andesite" if abs(j)<2 else "tuff")
            if abs(j)>1:
                b.set(u-sign,69,v,"stone" if j in (-3,2) else "andesite_slab")
                if j in (-3,2):
                    b.set(u,69,v,"stone_slab")
        for s in (-1,1):
            for a in range(32,37):
                for c in range(32,37):
                    if a+c<69:
                        continue
                    u,v=x+sign*a,z+s*c
                    b.fill(u,69,v,u,71,v,"air")
                    b.set(u,68,v,"andesite_slab" if a+c>70 else "tuff")
                    if a+c==69:
                        b.set(u,69,v,"stone_slab")
    # 四角只在低石背后略补草木，坐槛与中轴不设障。
    for a,c,r in ((-24,-25,4),(23,-29,3),(-28,19,3),(29,22,2),(19,30,3),(-31,-15,2)):
        for u in range(-r,r+1):
            for v in range(-r,r+1):
                q=u*u+v*v
                if q>r*r+sin(u+2*v)*r:
                    continue
                X,Z=x+a+u,z+c+v
                b.set(X,68,Z,"moss_block")
                if q<r*r*.55:
                    b.set(X,69,Z,"azalea_leaves[persistent=true]")
                    if q<=r and 2*u+v<2:
                        b.set(X,70,Z,"flowering_azalea_leaves[persistent=true]" if a<0 else "oak_leaves[persistent=true]")
    # 立石偏置，给迎面看亭和东西两侧望水留足空处。
    for a,c,r in ((-29,-24,4),(25,-27,3),(-26,22,2),(25,28,3)):
        for j in range(r):
            b.fill(x+a-1,69+j,z+c,x+a+1,69+j,z+c,"tuff")
            if j<r-1:
                b.fill(x+a,69+j,z+c-1,x+a,69+j,z+c+1,"andesite")
        b.set(x+a-1,69+r,z+c,"stone_slab")
    path(b,(956,1056),(956,1074))
    path(b,(947,1065),(965,1065))
    lake_landing(b,956,1056,"n")
    lake_landing(b,956,1074)
    tower(b,956,1065,15)
    # 照方亭四向的廊口收石踏步，南北通埠，东西到岸为止。
    for i,face in enumerate("swne"):
        t=Room(b,x,z,face)
        t.fill(-2,69,17,2,69,17,"stone_brick_stairs[facing="+DIR[(i+2)%4]+"]")
        for side in (-1,1):
            t.put(side*3,69,17,PALE)
            t.fill(side*6,70,14,side*13,70,14,"dark_oak_slab")
        # 内外两匝柱脚分清。外圈三间等分，短梁在内柱线上错一格搭接。
        # 周廊有记载，梁枋、抹角与柱脚做法仅示意，不取今桥和现代装修。
        axis="x" if i%2==0 else "z"
        cross="z" if i%2==0 else "x"
        t.fill(-11,77,11,11,77,11,GREEN)
        t.fill(-11,78,11,11,78,11,"dark_oak_log[axis="+axis+"]")
        t.fill(-10,69,11,10,69,11,"andesite")
        t.fill(-14,69,15,14,69,15,"andesite")
        for side in (-1,1):
            for u,v in ((5,15),(15,15),(4,11),(11,11)):
                t.put(side*u,69,v,PALE)
            t.fill(side*4,77,11,side*5,77,11,"dark_oak_log[axis="+axis+"]")
            t.fill(side*5,77,12,side*5,77,15,"dark_oak_log[axis="+cross+"]")
            t.put(side*5,76,14,"dark_oak_stairs[half=top,facing="+DIR[i]+"]")
            t.put(side*4,76,12,"dark_oak_stairs[half=top,facing="+DIR[(i+2)%4]+"]")
            t.put(side*4,77,12,INK)
            t.fill(side*11,77,11,side*11,77,15,"dark_oak_log[axis="+cross+"]")
            for j in (11,12,13,14):
                t.fill(side*j,77,j,side*(j+1),77,j,INK)
            # 样097-2在四正及转角分绘石组。外缘既有一道低一格的土唇，
            # 只在陆上原高度以两皮石收边。北面空过临水缺口，四面均留中口。
            for lo,hi in ([(5,7),(10,35)] if i==2 and side==1 else [(5,35)]):
                b.land(*t.pt(lo*side,37),*t.pt(hi*side,37),67)
                for j in range(lo,hi+1):
                    u=j*side
                    t.put(u,66,37,"andesite" if (j+2*i)%5<3 else "tuff")
                    course=("tuff","stone","andesite","cobblestone","mossy_cobblestone")
                    t.put(u,67,37,course[(j//3+(j//5)*side+i)%5])
            # 上下石皮错缝，沿四边保留原台阶和块石高低。
            for a,c in ((5,10),(25,31)):
                for j in range(a,c+1):
                    u=j*side
                    t.put(u,67,36,"tuff" if (j+i)%3 else "cobblestone")
                    if j in (a,a+2,c):
                        t.put(u,66,36,"andesite")
                    if j in (a+1,a+2,a+3):
                        t.put(u,68,36,"andesite" if j%2 else "mossy_cobblestone")
    _jianbi_ring163(b,x,z)
    lintel(b,x,76,z+15,"鑑碧亭")
    t=Room(b,x,z,"s")
    # 亭心与四面门口相通。西北低案从轴线移开，临水一面只留坐槛。
    t.desk(-7,70,-6)
    t.fill(5,70,8,9,70,8,"dark_oak_slab")
    t.fill(9,70,5,9,70,7,"dark_oak_slab")
    for j in range(4):
        u,v=((0,1),(1,0),(0,-1),(-1,0))[j]
        for a in (-7,7):
            b.set(x+u*16+a*v,68,z+v*16+a*u,PALE)
    # 天心水面
    land(b,930,990,940,998)
    _tianxin_house(b)
    path(b,(935,994),(935,1000),w=7)
    dock(b,935,999,"s",12)
    rock(b,931,996)
    tree(b,939,996,"oak")


def lintel(b,x,y,z,text,stone=False,north=False):
    """匾额用整根横枋作背衬，默认向南。"""
    b.fill(x-2,y,z,x+2,y,z,"smooth_sandstone" if stone else INK)
    if not stone:
        for s in (-2,2):
            b.set(x+s,y,z,"chiseled_sandstone")
    b.plaque(x,y,z-1 if north else z+1,text,facing="north" if north else "south")


def _jue_side_entry(b,side):
    # 样086-4南墙三口、绮春园平面图和旧照。旁门外移到八字墙外侧。
    x,z=P(893,1136)
    t=Room(b,x,z,"s")
    def face(u,y,v,mat):
        t.put(side*u,y,v,mat)
    # 矮接墙、撇墙和回头。折线按方块阶收，壁心以灰砖团花代浮雕。
    # 内角贴山墙，向外逐渐离开中轴。两端门外均可见，东壁纹样从西比拟。
    t.fill(side*16,69,-1,side*34,76,1,"air")
    for u in range(15,34):
        v=max(0,min(5,(u-16)//3))
        if u>=32:
            v=(4,2)[u-32]
        lo=max(0,min(5,(u-17)//3)) if u<32 else v
        hi=v if u<32 else (5,4)[u-32]
        h=75 if 18<=u<=32 else 73
        for c in range(lo,hi+1):
            t.fill(side*u,69,c,side*u,h-1,c,"red_terracotta")
            face(u,69,c,STONE)
            face(u,70,c,"polished_andesite")
            if h==75:
                d=abs(u-25)
                face(u,70,c,"smooth_sandstone")
                for y in range(71,75):
                    m=abs(2*y-145)
                    if d>=7 or d==6 and m==3:
                        face(u,y,c,"smooth_sandstone")
                    elif d<=3 and 2*d+m<=7:
                        face(u,y,c,"chiseled_stone_bricks" if d+m in (1,4) else "polished_andesite")
                face(u,75,c,"smooth_sandstone")
            else:
                face(u,73,c,STONE)
            face(u,h+1,c,"deepslate_tiles")
            face(u,h+2,c,"deepslate_tile_slab")
        for j in (-1,1):
            face(u,h+1,(lo-1 if j<0 else hi+1),"deepslate_tile_slab")
        if u in (18,32):
            face(u,h+2,hi,"polished_deepslate")
    # 单开间入口，门柱立在门墩上。双扇全开，外檐垂脊低于主门。
    c=38*side
    t.fill(c-4,69,-1,c+4,76,1,"air")
    t.fill(c-4,68,-3,c+4,68,3,"polished_andesite")
    t.fill(c-3,69,-2,c+3,69,2,PALE)
    for j in (-1,1):
        a=c+j*3
        t.fill(a,70,-2,a,70,2,"polished_andesite")
        t.fill(a,71,-2,a,73,2,"red_terracotta")
        t.fill(a+j,69,0,a+j,74,2 if a+j==34*side else 0,"red_terracotta")
        if a+j==34*side:
            t.fill(a+j,69,0,a+j,69,2,STONE)
        t.put(a+j,69,0,STONE)
        t.fill(c+j*2,70,-2,c+j*2,70,2,"smooth_sandstone")
        t.fill(c+j*2,71,-1,c+j*2,73,1,"mangrove_planks")
        t.fill(c+j*2,74,-2,c+j*2,74,2,"dark_oak_log[axis=z]")
        for k in (-2,2):
            t.fill(c+j*2,71,k,c+j*2,73,k,RED)
        t.fill(c-1,69,j*3,c+1,69,j*3,
               "stone_brick_stairs[facing="+("south" if j<0 else "north")+"]")
        for u in (-2,2):
            t.put(c+u,69,j*3,"smooth_stone_slab")
        t.fill(c-3,74,2*j,c+3,74,2*j,"dark_oak_log[axis=x]")
        t.fill(c-3,75,2*j,c+3,75,2*j,GREEN)
        t.fill(c-3,75,j,c+3,75,j,INK)
    t.fill(c-3,74,0,c+3,74,0,"stripped_mangrove_log[axis=x]")
    t.fill(c-4,75,0,c+4,76,0,INK)
    for u in range(-5,6):
        for k in range(-3,4):
            r=max(abs(k),abs(u)-2)
            h=75+(4-r)//2
            edge=abs(u)==r+2
            t.put(c+u,h-1,k,(GREEN if abs(u) in (2,3) else INK) if r==3 else RIM)
            t.put(c+u,h,k,"deepslate_tiles" if r%2==0 or edge else "deepslate_tile_slab")
            if edge or not r:
                t.put(c+u,h+1,k,"polished_deepslate_slab")
    # 延长两条纵向甬路，在门内折入。两侧灯的光源藏于门枋内。
    t.fill(c-1,68,-10,c+1,68,-3,"andesite")
    t.fill(c-1,68,3,c+1,68,6,"andesite")
    t.fill(c,68,-11,32*side,68,-9,"andesite")
    for k in (-1,1):
        t.put(c,75,k,"ochre_froglight")


def _jue_yemen(b,side):
    # 《全貌图》其他视角6，两门与大殿同在横墙上。院墙收在门座两边。
    u=893+8*side
    door(b,u,1120,w=11,style="temple")
    t=Room(b,*P(u,1120),"s")
    # 不让横墙的瓦垄穿门。两面旧格心的泛用窗改为实墙、退进的门扇。
    t.fill(-4,73,-1,4,74,1,"air")
    t.fill(-5,75,0,5,75,0,"dark_oak_log[axis=x]")
    for k in (-1,1):
        t.fill(k*5,70,-2,k*5,74,2,"red_terracotta")
        t.fill(k*5,70,-2,k*5,70,2,STONE)
        t.fill(k*6,70,0,k*6,73,0,"red_terracotta")
        t.put(k*6,70,0,STONE)
        t.fill(k*3,70,0,k*4,73,0,"red_terracotta")
        # 横墙至门楣封严，两扇向院内开启。边梃接门柱，底枋与门外石阶分开。
        t.fill(k*3,74,0,k*4,74,0,"red_terracotta")
        t.fill(k*2,70,-2,k*2,73,-1,"mangrove_planks")
        for y in (70,73):
            t.fill(k*2,y,-2,k*2,y,-1,"stripped_mangrove_log[axis=z]")
        t.fill(k*2,74,-2,k*2,74,2,"dark_oak_log[axis=z]")
        t.fill(k*2,70,0,k*2,73,0,RED)
        for j in (-1,1):
            t.fill(k*3,70,j*3,k*4,73,j*3,"red_terracotta")
            t.fill(k*3,70,j*3,k*4,70,j*3,"polished_andesite")
            t.fill(k*3,71,j*3,k*4,71,j*3,"mangrove_planks")
            t.put(k*2,69,5*j,"smooth_stone_slab")
        t.fill(-4,74,k*3,4,74,k*3,GREEN)
    t.fill(-2,74,0,2,74,0,"stripped_mangrove_log[axis=x]")


def monastery_gate(b):
    # 《乾隆御品圆明园》图 138。石勒脚、红墙，中为通券，次间只做浅壁龛。
    t=house(b,893,1136,29,13,3,None,style="temple",base=2,h=12)
    t.fill(-13,71,3,13,79,3,"air")
    for side in (-1,1):
        # 墙体两格厚。次间券内缩一格，石面下接勒脚。
        t.fill(-13,71,5*side,13,72,5*side,"polished_andesite")
        t.fill(-13,73,5*side,13,80,5*side,"red_terracotta")
        for a in range(-14,15):
            for y in range(71,81):
                mat="red_terracotta" if y>72 else "polished_andesite"
                off=min((-9,0,9),key=lambda d:abs(d-a))
                k=abs(a-off)
                if k<=3:
                    top=75+(3,3,2,0)[k]
                    if y<=top and (not off or y>=73):
                        if y==top or k==3:
                            mat="smooth_sandstone"
                        else:
                            mat="air"
                            if off:
                                t.put(a,y,5*side,"smooth_stone")
                t.put(a,y,6*side,mat)
        # 消去普通门殿的内退格扇，补满红山墙及白石券的内壁。
        t.fill(-13,71,4*side,13,79,4*side,"air")
        for j in (-14,14):
            t.fill(j,71,-5,j,72,5,"polished_andesite")
            t.fill(j,73,-5,j,80,5,"red_terracotta")
        t.fill(-2,71,5*side,2,76,5*side,"air")
        t.fill(-1,77,5*side,1,77,5*side,"air")
        # 图138。中券白边连续收头，次间龛下起石枋，石座角及压面另作。
        for center in (-9,0,9):
            for j in (-1,1):
                t.put(center+3*j,76,6*side,"smooth_sandstone")
                t.put(center+2*j,78,6*side,"sandstone_stairs[facing="+("west" if j>0 else "east")+"]")
                if center:
                    t.put(center+j*2,73,6*side,"smooth_stone_slab")
        for k in (-1,1):
            t.fill(k*14,71,5*side,k*14,72,6*side,"smooth_sandstone")
            t.fill(k*6,70,7*side,k*14,70,7*side,PALE)
            t.fill(k*6,69,7*side,k*14,69,7*side,"polished_andesite")
            for u in (7,10,13):
                t.put(k*u,69,7*side,"chiseled_stone_bricks")
        t.figure(side*9,71,0,"waxed_exposed_copper")
        t.fill(side*12,71,-1,side*12,77,-1,"nether_brick_fence")
        t.put(side*12,78,-1,"gilded_blackstone")
    # 图138南立面。次间中缝距中券约两倍净门宽。背面无同比例照片。
    # 盲券只内退一格，石板不挖通。用窄梃和两道浅灰板面示意中缝。
    for j in (-1,1):
        a=8*j
        t.fill(j*4,73,5,j*13,78,6,"red_terracotta")
        for d in range(-2,3):
            r=abs(d)
            top=78-(0,1,3)[r]
            t.fill(a+d,73,5,a+d,top,5,PALE)
            if r==2:
                t.fill(a+d,73,6,a+d,top,6,"smooth_sandstone")
                t.put(a+d,76,5,"smooth_sandstone")
                t.put(a+d,76,6,"smooth_sandstone")
            else:
                t.fill(a+d,73,6,a+d,top-1,6,"air")
                t.put(a+d,73,6,"smooth_sandstone")
                t.put(a+d,top,6,"smooth_sandstone")
        t.fill(a,74,6,a,76,6,"sandstone_wall")
        t.put(a,77,6,"smooth_sandstone")
        for d in (-1,1):
            t.put(a+d,76,6,"sandstone_stairs[half=top,facing="+("east" if d>0 else "west")+"]")
            t.put(a+d,78,6,"sandstone_stairs[facing="+("west" if d>0 else "east")+"]")
        # 通券仍留五格过门。朱扇收入两侧券脚内，开启状态供游线。
        u=3*j
        t.fill(u,71,3,u,76,5,"mangrove_planks")
        for h in (71,74,76):
            t.fill(u,h,3,u,h,5,"stripped_mangrove_log[axis=z]")
        t.put(u,73,3,"dark_oak_log[axis=x]")
        # 转角勒脚下的侧面台帮，避开两撇墙接头。
        for v in (-6,-5,-4,-3,-2,2,3,4,5,6):
            t.put(15*j,69,v,"andesite" if abs(v)%3 else "cobblestone")
            t.put(15*j,70,v,PALE)
    lintel(b,t.x,79,t.z+6,"正覺寺",stone=True)
    # 三段石踏步和两侧垂带。
    for i in (-1,1):
        for a in range(-5,6):
            for n in range(3):
                height=70-(n==2)
                t.fill(a,69,i*(7+n),a,height,i*(7+n),"polished_andesite")
                if abs(a)<5 and n:
                    t.put(a,height,i*(7+n),"stone_brick_stairs[facing="+("north" if i>0 else "south")+"]")
                if abs(a)==5:
                    t.put(a,height+1,i*(7+n),"smooth_stone_slab")


    # 样086-4南墙两角接园垣。西角既有墙基与压顶，中有七格高缝。
    # 东端已接，不把西边墙脚下的斜路误当第四个门口。
    b.set(3246,70,3392,"polished_andesite")
    b.fill(3246,71,3392,3246,75,3392,"red_terracotta")
    b.set(3246,76,3392,"deepslate_tiles")
    # 中阶外沿接两旁门，随现有横向步线，宽度、石材推拟。
    for side in (-1,1):
        t.fill(5*side,68,10,39*side,68,12,"andesite")
        t.fill(37*side,68,7,39*side,68,10,"andesite")
    # 西南斜墙东侧原路至西旁门，贴旧路中心收短，止于墙前空地。
    for x in range(3245,3277):
        mid=3402+round((3276-x)*.18)
        b.fill(x,68,mid-2,x,68,mid+2,"andesite")
        b.set(x,68,mid-2,"polished_andesite")
        b.set(x,68,mid+2,"polished_andesite")

    for x in range(3242,3245):
        b.fill(x,68,3407,x,68,3410,"andesite")
    # 转至西旁门处原有斜线，留石铺收边，免剩下几段离散石块。
    b.fill(3264,68,3400,3276,68,3401,"andesite")
    b.set(3280,68,3400,"andesite")
    b.fill(3280,68,3401,3299,68,3401,"andesite")
    b.fill(3281,68,3400,3298,68,3400,"andesite")
    b.fill(3288,68,3399,3296,68,3399,"polished_andesite")

    # 南院外原路在台前断两行。随已铺路幅和地面起伏收至北岸，
    # 不把总图上的西偏水口移至中轴。坡折和铺面分色均为通行拟合。
    b.land(3313,3462,3323,3464,67)
    b.land(3313,3461,3323,3461,67)
    b.land(3314,3465,3323,3466,67)
    b.land(3315,3465,3321,3466,66)
    b.land(3313,3467,3323,3468,66)
    b.land(3313,3469,3314,3469,66)
    for z in range(3417,3469):
        x=3316+(z>=3429)+(z>=3451)
        h=68+(3430<=z<=3438)-(z>=3461)-(z>=3465)
        for d in range(-3,4):
            mat=STONE if abs(d)==3 else ("polished_andesite" if z%6==0 else PALE)
            if z in (3430,3438,3460,3464):
                mat="stone_brick_stairs[facing="+("south" if z==3430 else "north")+"]"
            if h==69:
                b.set(x+d,68,z,STONE)
            b.set(x+d,h,z,mat)


def manjusri(b):
    # 《成府村志》神台南北长，狮长一丈四尺、高八尺，两尊站像也在台上。
    # 通高三丈按整体取约十九格；衣折、纹饰合并。坐像面南，左足在东。
    x,z=P(893,1084)
    t=Room(b,x,z,"s")
    for y,w,d,mat in ((70,4,0,WHITE),(71,3,1,"quartz_bricks"),
                      (72,3,1,"chiseled_quartz_block"),(73,4,0,WHITE)):
        t.fill(-w,y,-8,w,y,-d,mat)
        if not d:
            t.fill(-3,y,-9,3,y,-9,mat)
    for i in (-1,1):
        t.fill(i*4,71,-8,i*4,71,0,"smooth_quartz_slab")
        t.fill(i*4,72,-8,i*4,72,0,"smooth_quartz_slab[type=top]")
    t.fill(-3,71,0,3,71,0,"smooth_quartz_slab")
    t.fill(-3,72,0,3,72,0,"smooth_quartz_slab[type=top]")
    # 石青狮，四肢、项圈、胸饰、鞍毯和上卷的尾端。拨金以断续金边代。
    blue="blue_concrete"
    mane="blue_glazed_terracotta[facing=south]"
    tassel="red_nether_bricks"
    ochre="yellow_terracotta"
    t.fill(-1,76,-7,1,77,-3,blue)
    for i in (-1,1):
        for v in (-7,-3):
            t.fill(i,74,v,i,76,v,blue)
            t.put(i,74,v+1,"dark_prismarine_slab")
        t.fill(2*i,76,-6,2*i,77,-4,tassel)
        t.put(i*2,76,-5,GOLD)
        t.put(i*2,75,-5,"end_rod[facing=down]")
    t.fill(0,77,-8,0,78,-8,blue)
    t.put(0,78,-7,mane)
    t.fill(-1,76,-2,1,78,-2,mane)
    t.fill(-1,76,-1,1,76,-1,"red_concrete")
    t.put(0,75,-1,tassel)
    t.fill(-1,77,-1,1,78,-1,blue)
    for i in (-1,1):
        # 旧照与志书所记颈饰。用小钟的缩尺轮廓表示金铃。
        t.put(i,75,-1,"bell[attachment=ceiling,facing=south]")
        t.put(i*2,76,-2,tassel)
        t.put(i*2,75,-2,"bell[attachment=ceiling,facing=south]")
        t.put(i,78,-1,"gilded_blackstone")
        t.put(i,77,0,"prismarine_brick_slab")
        t.put(i,79,-1,"dark_prismarine_slab")
    t.put(0,74,-1,"bell[attachment=ceiling,facing=south]")
    t.put(0,77,0,"polished_blackstone")
    t.put(0,78,-1,mane)
    # 两胁侍。东执缰，西甲胄执杵，五格取八尺。缺手处据志书补姿势。
    t.fill(4,74,-1,4,75,-1,"cyan_terracotta")
    t.put(4,76,-1,tassel)
    t.put(4,77,-1,"brown_terracotta")
    t.put(4,78,-1,"warped_wart_block")
    t.put(4,78,0,"red_nether_brick_slab")
    t.put(4,76,0,ochre)
    t.put(3,76,-1,"brown_terracotta")
    t.put(2,76,-1,"chain[axis=x]")
    t.fill(-4,74,-1,-4,75,-1,GREEN)
    t.put(-4,76,-1,"waxed_weathered_cut_copper")
    t.put(-4,77,-1,"cut_sandstone")
    t.put(-4,78,-1,GOLD)
    t.put(-3,76,-1,"cut_sandstone")
    t.put(-4,76,0,ochre)
    t.put(-4,75,0,"end_rod[facing=down]")
    t.put(-4,77,0,"end_rod[facing=up]")
    # 莲台与左足下的支莲分开。右腿横盘，右手抬至胸前，左手伸于腹前。
    t.fill(-2,78,-6,2,78,-4,ochre)
    t.fill(-2,79,-6,2,79,-4,"cut_sandstone")
    for i in (-2,0,2):
        if i!=2:
            t.put(i,79,-3,"cut_sandstone_slab[type=top]")
        t.put(i,79,-4,GOLD)
    t.put(2,77,-3,GREEN)
    t.put(2,78,-3,"pink_terracotta")
    t.put(2,79,-3,GOLD)
    t.fill(-2,80,-5,2,81,-4,GOLD)
    t.fill(-2,80,-3,0,80,-3,ochre)
    t.fill(2,80,-3,2,81,-3,ochre)
    t.fill(-1,82,-5,1,84,-4,GOLD)
    for i in (-1,1):
        t.fill(i*2,82,-4,i*2,84,-4,ochre)
        t.put(i*2,84,-3,"cut_sandstone_slab")
        t.put(i,84,-3,ochre)
        if i<0:
            t.put(i,82,-3,ochre)
    t.fill(-2,82,-3,-2,83,-3,GOLD)
    t.put(-1,83,-3,GOLD)
    t.fill(1,82,-3,2,82,-3,GOLD)
    t.put(1,82,-2,"cut_sandstone_slab")
    t.put(0,83,-3,"chiseled_sandstone")
    # 旧影中冠与背光分出两层，莲瓣状背光在后；不以传说塑帝容。
    t.fill(-1,85,-5,1,86,-4,GOLD)
    t.fill(-1,85,-3,1,86,-3,"cut_sandstone")
    t.put(0,85,-3,ochre)
    t.put(0,86,-3,GOLD)
    t.fill(-1,87,-5,1,87,-4,ochre)
    t.fill(-2,87,-4,2,87,-4,GOLD)
    t.fill(-1,87,-3,1,87,-3,GOLD)
    for i in (-2,0,2):
        t.put(i,88,-4,"cut_sandstone_slab")
    for y,w in enumerate((2,3,4,4,4,4,4,4,4,3,2,1,0),79):
        t.fill(-w,y,-6,w,y,-6,"gilded_blackstone")
        for i in (-1,1):
            t.put(i*w,y,-6,GOLD)
            if w>=2:
                t.put(i*(w-1),y,-6,tassel if y%2 else ochre)
    # 金勋记火焰背光十二朵西番莲。花位以两侧各六枚金黄釉纹方心概写，
    # 位置与纹样为转译，冠后两枚上收。保留原北金柱、背光尖与手印。
    for k in (-1,1):
        for y,u in ((79,3),(81,4),(83,4),(85,4),(87,4),(89,2)):
            t.put(k*u,y,-6,GOLD)
            t.put(k*u,y,-5,"yellow_glazed_terracotta[facing=south]")
    # 《成府村志》另述勾金彩漆供桌、鼎炉及黄绢木框联。
    # 雕漆收成一层，金边仅示两角。借南面一对金柱挂联，不拟写字。
    t.fill(-3,70,5,3,70,5,"mangrove_slab[type=top]")
    for i in (-1,1):
        t.put(i*3,70,5,"red_nether_bricks")
        t.put(i*2,70,5,"gilded_blackstone")
        t.fill(i*4,72,10,i*4,77,10,INK)
        t.fill(i*4,73,10,i*4,76,10,"yellow_wool")
        t.put(i*3,71,5,"yellow_candle[candles=3,lit=true]")
        t.put(i*2,71,5,"flower_pot")
    t.put(0,71,5,"cauldron")


def monastery_tower(b,side):
    # 图示方楼，原型的梯位及钟鼓架细部未详。檐下三间，外侧设折梯。
    x,z=P(893+13*side,1128)
    t=Room(b,x,z,"s")
    # 圆明园正觉寺总平图3-1，朝庭两短出彼此相对。石作试取平接，
    # 阶下承石与下檐柱隔一格台沿，保持两楼原踏步脚面及旧路。
    t.fill(-side*9,68,-3,-side*10,68,3,"polished_andesite")
    t.fill(-side*9,68,-1,-side*10,68,1,PALE)
    # 接已有的纵甬路。楼前七格只铺三格宽，不改门道和阶下原条石。
    t.fill(-side*11,68,-1,-side*17,68,1,"andesite")
    for k in (-1,1):
        t.fill(-side*11,68,2*k,-side*17,68,2*k,"polished_andesite")
    t.fill(-8,69,-8,8,69,8,PALE)
    t.fill(-7,69,-7,7,69,7,"polished_andesite")
    t.fill(-7,78,-7,7,78,7,WOOD)
    # 上下檐柱、楼枋、楼板。下檐仅围在平座以外，保留梯道全高。
    for s in (-1,1):
        for h,mat in ((70,"mangrove_fence"),(76,GREEN),(77,INK),(78,RED),
                      (79,"mangrove_fence")):
            t.fill(s*7,h,-7,s*7,h,7,mat)
            t.fill(-7,h,s*7,7,h,s*7,mat)
        for k in (-7,-2,2,7):
            for a,c in ((s*7,k),(k,s*7)):
                t.put(a,70,c,PALE)
                t.fill(a,71,c,a,75,c,RED)
                t.fill(a,79,c,a,80,c,RED)
        if s!=side:
            t.fill(s*7,70,-1,s*7,70,1,"air")
            face="east" if s<0 else "west"
            t.fill(s*8,69,-1,s*8,69,1,f"stone_brick_stairs[facing={face}]")
        t.fill(-1,70,s*7,1,70,s*7,"air")
        face="south" if s<0 else "north"
        t.fill(-1,69,s*8,1,69,s*8,f"stone_brick_stairs[facing={face}]")
        for h,mat in ((79,RED),(80,RED),(81,"orange_stained_glass"),(82,"orange_stained_glass"),
                      (83,RED),(84,GREEN),(85,INK),(86,INK)):
            t.fill(s*5,h,-5,s*5,h,5,mat)
            t.fill(-5,h,s*5,5,h,s*5,mat)
        for k in (-5,-2,2,5):
            t.fill(s*5,79,k,s*5,83,k,RED)
            t.fill(k,79,s*5,k,83,s*5,RED)
        t.fill(-1,79,s*5,1,82,s*5,"air")
    t.fill(-side*5,79,-1,-side*5,82,1,"air")
    for k in (-5,-2,2,5):
        t.fill(k,77,-7,k,77,7,INK)
    for k in (-2,2):
        t.fill(k,70,-5,k,76,-5,RED)
        t.fill(k,70,5,k,76,5,RED)
        t.fill(k,76,-7,k,76,7,GREEN)
    # 570 第188页的复原鸟瞰中，楼下南面见内退的红墙及横列亮窗。
    # 柱廊与门路仍可通行。楼外侧让开折梯，以梯侧的外檐柱作收头。
    for u in (-5,-4,-3,3,4,5):
        t.put(-side*5,70,u,"polished_andesite")
        t.fill(-side*5,71,u,-side*5,75,u,RED)
        if abs(u)<5:
            t.fill(-side*5,73,u,-side*5,74,u,"white_stained_glass_pane")
    for j in (-1,1):
        for u in (-5,-4,-3,3,4,5):
            t.put(u,70,5*j,"polished_andesite")
            t.fill(u,71,5*j,u,75,5*j,RED)
            if abs(u)<5:
                t.fill(u,73,5*j,u,74,5*j,"white_stained_glass_pane")
        t.fill(-5,75,j*5,5,75,j*5,"stripped_mangrove_log[axis=x]")
        t.fill(-side*5,70,2*j,-side*5,74,2*j,RED)
        t.put(-side*5,70,2*j,PALE)
        t.put(j*2,70,5,PALE)
        t.put(j*2,70,-5,PALE)
        t.fill(side*7,71,3*j,side*7,75,6*j,RED)
        t.fill(side*7,73,3*j,side*7,74,6*j,"white_stained_glass_pane")
        t.put(side*7,72,3*j,"mangrove_planks")
        t.put(side*7,72,6*j,"mangrove_planks")
        t.fill(-5,83,5*j,5,83,5*j,"stripped_mangrove_log[axis=x]")
        t.fill(5*j,83,-4,5*j,83,4,"stripped_mangrove_log[axis=z]")
        for k in (-1,1):
            t.put(7*k,75,7*j,GREEN)
            t.put(6*k,75,7*j,INK)
            t.put(7*k,75,6*j,INK)
            t.put(5*k,83,5*j,GREEN)
            t.put(4*k,84,4*j,INK)
            t.put(4*k,83,4*j,"lantern[hanging=true]")
            t.put(5*k,76,5*j,GREEN)
            t.put(4*k,76,6*j,INK)
            t.put(4*k,75,6*j,"lantern[hanging=true]")
            t.put(k*2,69,8*j,"polished_andesite")
        t.put(-side*8,69,j*2,"polished_andesite")
    t.fill(-side*5,75,-4,-side*5,75,4,"stripped_mangrove_log[axis=z]")
    t.fill(7*side,71,-1,7*side,75,1,RED)
    t.fill(7*side,73,-1,7*side,74,1,"white_stained_glass_pane")
    t.fill(7*side,72,-1,7*side,72,1,"mangrove_planks")
    for j in (-1,1):
        # 上层窄窗槛口，红色立梃与外平座分开。
        for u in (-4,-3,3,4):
            t.put(u,80,5*j,"mangrove_planks")
            t.put(j*5,80,u,"mangrove_planks")
            t.fill(u,81,5*j,u,82,5*j,"white_stained_glass_pane")
            t.fill(5*j,81,u,5*j,82,u,"white_stained_glass_pane")
    # 570第188页仅作窗带参考，南面上层收中格，出平座仍经朝院面和北面。
    for u in range(-1,2):
        t.put(u,79,5,RED)
        t.put(u,80,5,"mangrove_planks")
        t.fill(u,81,5,u,82,5,"white_stained_glass_pane")
        t.fill(5*side,81,u,5*side,82,u,"white_stained_glass_pane")
        t.put(u,74,5,"mangrove_fence")
    # 折梯歇脚板抵北墙，外跨的一扇只留高亮。下方封山，免与平台枋冲突。
    for j in (-5,5):
        t.put(6*side,70,j,"polished_andesite")
        t.fill(6*side,71,j,6*side,74,j,RED)
        t.put(6*side,75,j,"stripped_mangrove_log[axis=x]")
    if side<0:
        # 清理记述中西鼓楼尚有券门和窗。取朝院一面试复券口，不移作东钟楼。
        for j in (-1,1):
            t.fill(5,70,2*j,5,74,2*j,"smooth_sandstone")
            t.put(5,74,j,"smooth_sandstone")
            t.put(5,73,j,"sandstone_stairs[facing="+("south" if j>0 else "north")+",half=top]")
            t.fill(5,71,3*j,5,71,4*j,"polished_andesite")
            t.fill(5,72,3*j,5,72,4*j,"mangrove_planks")
            t.put(5,75,2*j,RED)
        t.put(5,74,0,"smooth_sandstone_slab[type=top]")
    # 两跑分别四级、五级，第二跑上口外留两格，落脚后转向明间。
    t.fill(side*3,77,-2,side*4,78,1,"air")
    t.fill(side*3,73,-4,side*6,73,-3,WOOD)
    t.fill(side*3,73,-5,side*6,73,-5,INK)
    t.fill(side*3,74,-5,side*4,74,-5,"white_stained_glass_pane")
    for k in (3,6):
        t.fill(k*side,70,-4,k*side,72,-4,INK)
    for j in range(4):
        t.fill(side*5,70+j,1-j,side*6,70+j,1-j,"spruce_stairs[facing=north]")
        if j:
            t.fill(side*5,69+j,1-j,side*6,69+j,1-j,INK)
    for j in range(5):
        t.fill(side*3,74+j,j-2,side*4,74+j,j-2,"spruce_stairs[facing=south]")
        t.fill(side*3,73+j,j-2,side*4,73+j,j-2,INK)
    t.fill(side*2,79,-3,side*2,79,1,"dark_oak_fence")
    t.fill(side*2,79,-3,side*4,79,-3,"dark_oak_fence")
    for j in (-1,1):
        t.fill(0,79,j*2,0,83,j*2,INK)
        t.fill(-1,83,2*j,1,83,2*j,"dark_oak_log[axis=x]")
        t.put(0,83,3*j,"dark_oak_slab[type=top]")
    t.fill(0,84,-5,0,84,5,INK)
    if side>0:
        # 钟钮接抬梁，钟身收肩，下口外撇；不代刻梵字。
        # 旧钟已失，钮与吊件只交代受力关系，不以小型铜铃当吊扣。
        t.fill(0,84,-2,0,84,2,"dark_oak_log[axis=z]")
        t.put(0,83,0,"chain[axis=y]")
        t.put(0,82,0,"waxed_weathered_copper")
        t.fill(-1,80,-1,1,81,1,"waxed_weathered_cut_copper")
        t.put(0,80,0,"air")
        for u in (-1,1):
            for v in (-1,1):
                t.put(u,80,v,"waxed_oxidized_cut_copper_stairs[facing="+("north" if v>0 else "south")+"]")
        for s in (-1,1):
            for a,c in ((s,0),(0,s)):
                t.put(a,82,c,"waxed_weathered_cut_copper_slab")
                t.put(a,80,c,"waxed_oxidized_cut_copper")
            for j in (-1,1):
                t.put(s,81,j,"waxed_weathered_cut_copper_stairs[facing="+("west" if s>0 else "east")+"]")
    else:
        # 鼓横承于两架之间，皮面朝庭，鼓腰漆红。材色、鼓径推拟。
        t.fill(0,80,-2,0,80,2,INK)
        t.fill(0,80,-1,0,82,1,"red_nether_bricks")
        t.fill(-1,79,0,1,79,0,INK)
        t.put(0,83,0,"red_nether_brick_slab")
        # 西鼓下承。鼓架下枋止在两柱内，柱脚横木不伸入折梯和环道。
        for j in (-1,1):
            t.fill(-1,79,j*2,1,79,j*2,"dark_oak_log[axis=x]")
            t.put(0,80,j*2,"stripped_dark_oak_log[axis=z]")
            t.put(0,79,j,"dark_oak_stairs[facing="+("south" if j>0 else "north")+"]")
        for s in (-1,1):
            for c,h in ((0,80),(-1,81),(0,81),(1,81),(0,82)):
                t.put(s,h,c,"stripped_birch_log[axis=x]")
            for j in (-1,1):
                face="south" if j<0 else "north"
                t.put(s,80,j,f"birch_stairs[facing={face},half=top]")
                t.put(s,82,j,f"birch_stairs[facing={face}]")
    # 方攒尖与平座腰檐。挑角收脊，檐柱支承枋底，平座不穿瓦。
    for a in range(-10,11):
        for c in range(-10,11):
            r=max(abs(a),abs(c))
            corner=min(abs(a),abs(c))
            for radius,low,e in ((10,8,76),(9,0,86)):
                if not low<=r<=radius:
                    continue
                dy=round(.6*(radius-r)+.095*(radius-r)**2+max(0,corner-radius+3)**1.3*.9)
                h=e+dy//2
                t.put(a,h-1,c,INK if dy<2 else RIM)
                t.put(a,h,c,"deepslate_tiles" if dy%2 else "deepslate_tile_slab")
                if corner==r:
                    t.put(a,h,c,"deepslate_tiles")
                    t.put(a,h+1,c,"polished_deepslate_slab")
    t.fill(0,90,0,0,92,0,INK)
    t.fill(0,93,0,0,94,0,GOLD)
    t.put(0,95,0,"lightning_rod[facing=up]")
    if side>0:
        _east_bell158(t)


def _east_bell158(t):
    # 正觉寺东楼。接收记述只提台明和南檐墙，保留旧口和阶线，不套西楼券门。
    # 门下墁平条石，阶下各收一条承石，不从阶前引出新甬路。
    for j in (-1,1):
        t.fill(-1,69,5*j,1,69,5*j,PALE)
        t.fill(-2,68,9*j,2,68,9*j,"polished_andesite")
        t.fill(-1,68,9*j,1,68,9*j,PALE)
    t.fill(-5,69,-1,-5,69,1,PALE)
    # 东面梯间封护至台面。原七格外柱线的栏杆不宜藏在实墙之下。
    for a,b in ((-6,-3),(-1,1),(3,6)):
        t.fill(7,70,a,7,70,b,"polished_andesite")
    for a,b in ((-4,-3),(3,4)):
        t.fill(a,71,5,b,71,5,"stone_bricks")
        t.fill(a,72,5,b,72,5,"mangrove_planks")
    t.fill(-1,74,5,1,74,5,"dark_oak_log[axis=x]")
    # 悬钟承架为工艺推拟。楼板下短枋搭向两根既有纵梁，上设卧木和短撑。
    # 保留铜钟、吊链、钟口、梯井及外平座原位，钟身不刻字。
    for z in (-2,2):
        t.fill(-1,77,z,1,77,z,"dark_oak_log[axis=x]")
        t.fill(-1,79,z,1,79,z,"dark_oak_log[axis=x]")
        t.fill(0,80,z,0,82,z,"stripped_dark_oak_log[axis=y]")
        for x,face in ((-1,"east"),(1,"west")):
            t.put(x,82,z,f"dark_oak_stairs[facing={face},half=top]")


def _jue_lights(t,grid,v,y,h,back=False):
    # 纸窗、楣下绦环板和门旁折扇。旧照中的券口没有可靠断代，不照搬。
    x=grid[-1]
    top=y+h-4
    for a,c in zip(grid,grid[1:]):
        if a<0<c:
            t.fill(a+1,y,v,c-1,top,v,"air")
            for u in (a+1,c-1):
                t.fill(u,y,v,u,top,v,"mangrove_planks")
                t.fill(u,y+2,v,u,top-1,v,"mangrove_fence")
            t.fill(a+1,top,v,c-1,top,v,INK)
            continue
        t.fill(a+1,y,v,c-1,y,v,STONE)
        t.fill(a+1,y+1,v,c-1,y+1,v,INK if back else "mangrove_planks")
        t.fill(a+1,y+2,v,c-1,top-1,v,"white_stained_glass_pane")
        t.fill(a+1,top,v,c-1,top,v,"dark_oak_fence" if back else "mangrove_fence")
        # 对开窗置中梃，偶数格时以细棂代。后檐添腰枋，前檐高窗做上亮。
        u=(a+c)//2
        if (a+c)%2==0:
            t.fill(u,y+2,v,u,top,v,INK if back else "mangrove_planks")
        elif not back:
            t.fill(u,y+2,v,u+1,top-2,v,"mangrove_fence")
        if h>=10:
            t.fill(a+1,top-1,v,c-1,top-1,v,INK if back else "mangrove_planks")
        if back:
            t.fill(a+1,y+1,v,c-1,y+2,v,"spruce_planks")
    # 里外两排的柱础与梁下收头分开，过道上不设浮槛。
    for u in grid:
        t.put(u,y,v,"polished_andesite")
        t.fill(u,y+1,v,u,top,v,RED)
    t.fill(-x,top+1,v,x,top+1,v,GREEN if not back else INK)
    t.fill(-x,top+2,v,x,top+2,v,"stripped_mangrove_log[axis=z]")


def _jue_image(t,u):
    # 背屏前低座。十尊按东西分列试作各五，面貌、手印及逐尊身份不详。
    t.fill(u-2,71,-1,u+2,71,0,"chiseled_sandstone")
    t.fill(u-1,71,1,u+1,71,1,"cut_sandstone")
    t.fill(u-1,72,-1,u+1,72,1,"red_nether_bricks")
    for j in (-1,1):
        t.put(u+2*j,72,0,"cut_sandstone_slab")
        t.fill(u+2*j,74,-1,u+2*j,76,-1,"red_nether_bricks")
        t.put(u+2*j,76,-1,INK)
        t.put(u+j,77,-1,"yellow_terracotta")
    t.fill(u-1,73,-1,u+1,76,-1,"red_terracotta")
    t.fill(u-1,73,0,u+1,74,0,GOLD)
    t.fill(u-1,73,1,u+1,73,1,"yellow_terracotta")
    t.put(u,74,1,"smooth_sandstone_slab")
    for j in (-1,1):
        t.put(u+j,74,1,"cut_sandstone_slab")
        t.put(u+j,75,0,"yellow_terracotta")
    t.fill(u,75,0,u,76,0,GOLD)
    t.put(u,77,0,"lapis_block")
    t.put(u-1,75,0,GOLD)
    t.put(u,73,1,GOLD)
    t.put(u,77,-1,"yellow_terracotta")
    t.put(u,78,-1,"cut_sandstone_slab")
    t.put(u,76,-1,"ochre_froglight")


def monastery_five(b,i,f):
    # 《昔日的夏宫圆明园》188 及吴凤春文。五间歇山，僧房异说见说明。
    t=shrine(b,893+i*13,1110,31,15,5,None,f)
    grid=(-15,-9,-4,4,9,15)
    # 园方图3-1，五开间朝院只见明间一处踏道。两次间都是槛墙，
    # 收去通用台基在封窗前后出的两对小阶。后檐明间仍可出入。
    for k in (-1,1):
        for side in (-1,1):
            t.fill(k*5,69,side*9,k*9,70,side*10,"air")
    _jue_lights(t,grid,4,71,11)
    _jue_lights(t,grid,-5,71,11,True)
    # 两厢侧向坐落。小额、穿插枋依现有六条柱线收头，梁下退一格，廊仍通长。
    for u in grid:
        t.fill(u,79,5,u,79,6,"stripped_mangrove_log[axis=x]")
        t.put(u,79,-6,"stripped_mangrove_log[axis=x]")
    # 供座与槅扇之间不对穿。背屏后留两格通道，两端各留两格绕行。
    t.fill(-12,71,-2,12,77,-2,INK)
    t.fill(-12,78,-2,12,78,-2,"dark_oak_slab")
    for u in (-10,-5,0,5,10):
        _jue_image(t,u)
    for u in (-7,0,7):
        t.fill(u-1,71,2,u+1,71,2,"dark_oak_slab[type=top]")
        if u:
            t.put(u,72,2,"red_candle[candles=2,lit=true]")
        else:
            t.put(0,72,2,"flower_pot")
    # 仅西殿有旧梁双龙戏珠彩画的记载。用短折金线表示对向及珠心。
    if i<0:
        t.fill(-4,78,4,4,79,4,"blue_terracotta")
        t.put(0,78,4,"ochre_froglight")
        for j in (-1,1):
            for u,y in ((1,79),(2,78),(3,79)):
                t.put(j*u,y,4,"yellow_terracotta")
            t.put(j*4,78,4,GREEN)
            t.put(j*2,79,4,"light_blue_terracotta")
        t.fill(-3,77,4,3,77,4,INK)
        _west_five_colour(t)


def _west_five_colour(t):
    # 588 页55、56图1–2、58图4下。西五佛殿内檐，选段配跨及前后次序推拟。
    # u 向北，进深 v 向东。保留明间外侧的珠心与上亮，只画朝室内的一面。
    indigo="blue_terracotta"
    lotus="white_glazed_terracotta"
    flower="blue_glazed_terracotta"
    woven="cyan_glazed_terracotta"
    cinnabar="red_terracotta"
    pale="light_blue_terracotta"
    for u in range(-14,15):
        k=abs(u)
        side="north" if u>0 else "south"
        # 正面内侧。白杵锦地居中，两旁旋眼、隔线、盒子与青绿箍头。
        if k<=3:
            lower=flower if k%2 else indigo
            body=indigo if k%2 else flower
            top=cinnabar if k!=0 else lotus
            t.put(u,79+k%2,2,"birch_button[face=wall,facing=west]")
            if k%2:
                t.put(u,78,3,"birch_button[face=ceiling,facing=north]")
        elif k in (4,9,14):
            lower=body=top=indigo
        elif k in (5,6,7):
            lower,body,top=flower,indigo,cinnabar
            if k==6:
                # 红金旋眼、黄金菱角地分色。压低看梁底也能辨识。
                lower,body,top="yellow_terracotta","gold_block",flower
                t.put(u,80,2,"acacia_button[face=wall,facing=west]")
                t.put(u,78,3,"acacia_button[face=ceiling,facing=south]")
        elif k==8:
            lower=body=top=GREEN
        else:
            top=lower=indigo
            body=cinnabar
            if k in (11,12):
                top=cinnabar
                body=lower=lotus if u>0 else "orange_glazed_terracotta"
                t.put(u,78,3,"polished_blackstone_button[face=ceiling,facing="+side+"]")
        for y,block in enumerate((lower,body,top),79):
            t.put(u,y,3,block+("[facing="+side+"]" if block.endswith("_glazed_terracotta") else ""))

        # 背屏后。图4下由上而下绿地黑叶、丹地行粉、编织锦。柱线留青。
        if k in (4,9,14):
            t.fill(u,79,-4,u,81,-4,indigo)
        else:
            t.put(u,81,-4,GREEN)
            if k%2:
                t.put(u,81,-3,"polished_blackstone_button[face=wall,facing=east]")
            t.put(u,80,-4,cinnabar if k%2 else "red_glazed_terracotta[facing=north]")
            if k%2==0:
                t.put(u,80,-3,"birch_button[face=wall,facing=east]")
            t.put(u,79,-4,woven+"[facing="+side+"]" if k%2 else pale)
            if k%2:
                t.put(u,78,-4,"birch_button[face=ceiling,facing="+side+"]")

    # 明间两道横材的底面在通路抬头可见，压缩示旋花与香色盒子，灯架仍取原材。
    for u in (-4,4):
        for v,block in enumerate((GREEN,flower,"yellow_terracotta","orange_glazed_terracotta",flower,GREEN),-3):
            t.put(u,80,v,block)
        for j in (-1,1):
            face="north" if j>0 else "south"
            t.put(u+j,80,-1,"acacia_button[face=wall,facing="+face+"]")
        t.put(u,79,-1,"acacia_button[face=ceiling,facing=south]")


def monastery_wings(b,i,f):
    # 图 7·43、图 2-2B-1 在文殊亭两侧画出加宽的一段，前后收窄。
    # 当中宽段对亭，北段五间接转角房。南段从双墙说，不再安一座殿。
    u=893+i*13
    t=house(b,u,1084,33,15,5,None,f=f,style="temple",base=2,h=10)
    grid=(-16,-10,-4,4,10,16)
    _jue_lights(t,grid,4,71,10)
    _jue_lights(t,grid,-7,71,10,True)
    # 内檐沿两梢间各收一道短隔，设矮柜。中部屏案不照后楼安置五方佛。
    t.fill(-5,71,-4,5,76,-4,"spruce_planks")
    t.fill(-5,77,-4,5,77,-4,"dark_oak_slab")
    for k in (-1,1):
        t.fill(k*5,71,-4,k*5,76,-4,INK)
        t.fill(k*3,72,-4,k*3,75,-4,"mangrove_planks")
        t.fill(k*4,71,-2,k*4,71,-2,INK)
        t.fill(k*10,71,-6,k*10,77,-1,INK)
        t.fill(k*10,73,-5,k*10,75,-2,"dark_oak_fence")
        t.fill(k*10,78,-7,k*10,78,4,"dark_oak_log[axis=x]")
        t.fill(k*15,71,-5,k*15,72,-1,"spruce_planks")
        t.fill(k*15,73,-5,k*15,73,-1,"dark_oak_slab")
        for v in (-4,-2):
            t.put(k*15,72,v,"barrel[facing=up]")
        t.fill(k*13,71,-1,k*12,71,-1,"spruce_slab")
        t.fill(k*13,71,-4,k*12,71,-3,"gray_carpet")
    t.fill(-4,72,-2,4,72,-2,"dark_oak_slab")
    t.fill(-3,71,0,3,71,0,"gray_carpet")
    # 内屏中扇留素，两边设透棂。陈设位置与色泽无逐件记载。
    for k in (-1,1):
        t.fill(k*4,72,-4,k*4,75,-4,"dark_oak_fence")
        t.fill(k*2,72,-4,k*2,75,-4,"dark_oak_fence")
        t.fill(k*2,76,-4,k*4,76,-4,GREEN)
        t.fill(k,72,-4,k,75,-4,INK)
        t.fill(k*3,78,-5,k*3,78,0,"dark_oak_log[axis=x]")
        t.put(k*3,77,-2,INK)
        t.put(k*3,76,-2,"lantern[hanging=true]")
        t.fill(k*4,78,-7,k*4,78,7,"stripped_mangrove_log[axis=x]")
        t.fill(k*4,77,4,k*4,77,7,GREEN)
        t.put(k*4,76,6,"chiseled_sandstone")
    # 最上楼前配殿五间。明间前后开门，两侧留空，不据殿名给像定数。
    n=house(b,u,1075.75,27,11,5,None,f=f,style="temple",base=1,h=9,roof="gable")
    grid=(-13,-8,-3,3,8,13)
    n.fill(-13,70,3,13,76,3,"air")
    _jue_lights(n,grid,2,70,9)
    _jue_lights(n,grid,-5,70,9,True)
    for k in (-1,1):
        n.fill(k*8,70,-4,k*8,75,-2,INK)
        n.fill(k*8,72,-3,k*8,74,-3,"dark_oak_fence")
        n.fill(k*8,76,-5,k*8,76,4,"dark_oak_log[axis=x]")
        n.fill(k*12,70,-3,k*12,71,0,WOOD)
        n.fill(k*12,72,-3,k*12,72,0,"spruce_slab")
        n.fill(k*9,70,-3,k*10,70,-2,"light_gray_carpet")
        n.fill(k*4,70,-3,k*6,70,-2,INK)
        n.fill(k*4,71,-3,k*6,71,-3,"spruce_slab")
        n.fill(k*4,70,0,k*6,70,0,"gray_carpet")
        n.fill(k*3,76,-5,k*3,76,5,"stripped_mangrove_log[axis=x]")
        n.fill(k*3,75,-4,k*3,75,-3,INK)
        n.put(k*3,74,-3,"lantern[hanging=true]")
    # 北翼五间，前廊六架接内外柱。两架间保留原净道。
    for u1 in grid:
        n.fill(u1,76,2,u1,76,5,"dark_oak_log[axis=x]")
        n.fill(u1,75,4,u1,75,5,GREEN)
        n.put(u1,74,5,RED)
    # 斜折一档接两组檐廊，低台 Y69，高台 Y70。两端坡面收头。
    for j in (-1,1):
        n.fill(j*13,70,2,j*13,75,2,RED)
        n.fill(j*13,76,2,j*13,76,5,GREEN)
    c=Room(b,*P(u,1084),"s")
    a=-i
    for v,lo,hi in ((-20,2,6),(-19,2,6),(-18,3,7)):
        c.fill(a*lo,69,v,a*hi,69,v,"polished_andesite")
    c.fill(a*4,70,-17,a*6,70,-17,"stone_brick_stairs[facing=south]")
    for v,y in ((18,70),(19,69)):
        c.fill(a*5,69,v,a*7,y,v,STONE)
        c.fill(a*5,y,v,a*7,y,v,"stone_brick_stairs[facing=north]")
    # 低檐最后一架向外挑托，递升至高殿山面下，避开踏步。
    c.fill(5*a,77,-20,5*a,77,-17,"dark_oak_log[axis=z]")
    c.fill(5*a,78,-17,5*a,78,-16,GREEN)
    c.fill(4*a,78,-18,6*a,78,-18,"dark_oak_log[axis=x]")
    c.fill(4*a,79,-18,6*a,79,-18,RED)
    # 园方图3-1、4-3：两重墙自翼殿南山接至正觉殿横墙，南段不添屋。
    # 转角压入原横墙一格。保留东西过口，东口对准现有通东院路线。
    x,z=P(u,1084)
    j=x+2*a
    wall(b,j,69,z+17,j,z+68,height=6,color="red")
    c.fill(a*2,69,58,a*2,72,62,"air")
    c.fill(a*2,73,57,a*2,73,63,"dark_oak_log[axis=z]")
    for v in (57,63):
        c.put(a*2,69,v,PALE)
        c.fill(a*2,70,v,a*2,72,v,RED)
    if i>0:
        # 东夹院原门与甬路间约三十二格草地。取旧过口中线，止于原门脚。
        path(b,(901.5,1099),(909.5,1099),w=3)
    # 南北两次间为槛窗，撤通用台基两面多出的成对副阶，留下原明间踏道。
    # 六缝柱头向檐口接梁，收窄成托。廊中二格仍连贯。
    for side in (-1,1):
        for k in (-1,1):
            t.fill(k*5,69,side*9,k*9,70,side*10,"air")
    for a1 in grid:
        t.fill(a1,78,5,a1,78,7,"stripped_mangrove_log[axis=x]")
        if abs(a1)!=4:
            t.fill(a1,77,6,a1,77,7,GREEN)
            t.put(a1,76,7,RED)
    # 南北接两处旧甬路。侧阶从文殊亭原有侧门进入，不另开洞。
    path(b,(893+i*8,1075.75),(893+i*11,1075.75),w=3)
    path(b,(893+i*11,1084),(893+i*3.75,1084),w=5)
    path(b,(893+i*11.5,1089),(893+i*11.5,1090),w=3)
    x,z=P(893,1084)
    for dz,d in ((0,15),(-24,5),(24,5)):
        b.fill(x+i*d,69,z+dz-1,x+i*d,69,z+dz+1,
               "stone_brick_stairs[facing="+("east" if i<0 else "west")+"]")


def monastery_corner(b,side):
    # 《圆明园全貌图》视角六，及《昔日的夏宫》161 页寺北折角。
    # 后楼旁顺山殿三间，北端横房按此试排。纵房三间与夹道门按空地推定。
    cx,cz=P(893,1071)
    t=Room(b,cx,cz,"s")
    minor(b,893+13*side,1070,19,11,None,"e" if side<0 else "w")
    minor(b,893+9*side,1068.5,19,7,None,"s")
    # 顺山面收头。相交处不留夹缝，转角内门穿过两排柱墙，横房明间可前后进出。
    t.fill(26*side,70,-8,26*side,75,-7,"stripped_spruce_log")
    t.fill(26*side,76,-8,26*side,78,-7,RIM)
    t.fill(46*side,69,-13,46*side,69,-7,STONE)
    for v in (-13,-7):
        t.fill(46*side,70,v,46*side,74,v,"stripped_spruce_log")
    t.fill(46*side,70,-12,46*side,74,-8,"spruce_planks")
    t.fill(46*side,75,-13,46*side,75,-7,"dark_oak_log[axis=z]")
    t.fill(45*side,70,-11,47*side,73,-9,"air")
    t.fill(45*side,74,-11,47*side,74,-9,"dark_oak_log[axis=z]")
    for v in (-12,-8):
        t.fill(46*side,70,v,46*side,73,v,INK)
    # 靠山小柜、铺席和低案不指定所属。纵房北端留转身地，南端为坐处。
    t.fill(28*side,70,-12,28*side,72,-8,INK)
    for v in (-11,-9):
        t.fill(28*side,71,v,28*side,72,v,"bookshelf" if side<0 else "barrel[facing=up]")
    t.fill(28*side,73,-12,28*side,73,-8,"dark_oak_slab")
    t.fill(30*side,70,-11,31*side,70,-9,"light_gray_carpet")
    t.fill(32*side,70,-11,32*side,70,-9,"spruce_slab")
    t.fill(51*side,70,1,55*side,70,4,WOOD)
    t.fill(51*side,71,4,55*side,71,4,INK)
    t.fill(51*side,71,2,54*side,71,3,"gray_carpet")
    t.fill(53*side,71,1,53*side,71,3,"dark_oak_slab")
    t.fill(56*side,70,-11,56*side,72,-8,"spruce_planks")
    for v in (-11,-8):
        t.put(56*side,71,v,"barrel[facing=up]")
    t.fill(47*side,75,-10,57*side,75,-10,"dark_oak_log[axis=x]")
    t.put(52*side,74,-10,INK)
    t.put(52*side,73,-10,"lantern[hanging=true]")
    # 横房两侧窗分扇，以双层窗格取代扁缝。转角内门仍通北段。
    for v in (-13,-7):
        for c in (30,42):
            t.fill((c-2)*side,72,v,(c+2)*side,73,v,"white_stained_glass_pane")
            t.fill(c*side,72,v,c*side,73,v,INK)
            t.fill((c-2)*side,74,v,(c+2)*side,74,v,INK)
    # 纵房南两间收窗入内，柱外台口与北间接平。
    a=-side
    r=Room(b,*P(893+13*side,1070),"s")
    r.fill(5*a,70,4,5*a,74,8,"air")
    r.fill(3*a,70,9,4*a,74,9,"air")
    for v in (-3,3,9):
        r.fill(2*a,70,v,2*a,74,v,"stripped_spruce_log")
        r.fill(2*a,74,v,5*a,74,v,INK)
    r.fill(2*a,70,4,2*a,70,8,STONE)
    r.fill(2*a,71,4,2*a,71,8,WOOD)
    r.fill(2*a,72,4,2*a,73,8,"white_stained_glass_pane")
    r.fill(2*a,72,6,2*a,73,6,INK)
    r.fill(2*a,74,-3,2*a,74,9,"dark_oak_log[axis=z]")
    # 横房与纵房相交处，台帮斜收，檐下递出托木。保留内转门和北夹道。
    for h in (0,1,2):
        r.fill(6*a,69,-2+h,(8-h)*a,69,-2+h,"polished_andesite")
        r.fill(5*a,74,-3+h,(7-h)*a,74,-3+h,INK)
    r.fill(6*a,69,1,6*a,69,2,"andesite")
    r.put(8*a,69,-1,"stone_brick_stairs[facing=north]")
    inward="west" if side<0 else "east"
    r.fill(7*a,69,0,7*a,69,2,"stone_brick_stairs[facing="+inward+"]")
    # 顺山三间外檐。对照 4/212 左下侧低檐，廊进深借原台口。
    # 檐下四柱避开中阶，转角一柱落在原内转门外侧。
    t.fill(27*side,75,-6,45*side,75,-6,"dark_oak_log[axis=x]")
    for post in (27,33,39,45):
        t.put(post*side,70,-6,PALE)
        t.fill(post*side,71,-6,post*side,74,-6,RED)
        t.fill(post*side,74,-7,post*side,74,-6,GREEN)
        t.fill(post*side,75,-7,post*side,75,-6,"dark_oak_log[axis=z]")
    # 两纵房衔接处收在金刚殿北首柱。东西各有两格廊道。
    r.fill(a*5,75,3,a*5,75,9,"dark_oak_log[axis=z]")
    r.fill(a*3,75,9,a*5,75,9,GREEN)
    path(b,(893+9*side,1067),(893+5*side,1067),(893+5*side,1068),w=3)
    path(b,(893+11*side,1070),(893+8*side,1070),w=3)


def monastery_rear(t):
    # 祁爽、张凤梧表3-1，面阔七间进深三间，二层硬山。复建照2-2B-93
    # 仅比勘廊端山面、下碱与上廊窗槛，不取今台前花饰。东梯在墙内。
    for k in (-25,25):
        t.fill(k,71,-8,k,72,8,PALE)
        t.fill(k,73,-8,k,86,8,"red_terracotta")
        t.fill(k,87,-8,k,87,8,"dark_oak_log[axis=z]")
        # 山墙处无出挑游廊。木构通例的转侧栏止于上下层外檐角柱。
        u=k+(1 if k>0 else -1)
        t.fill(u,79,-9,u,80,9,"air")
        for v in (-9,9):
            t.put(k,80,v,"mangrove_planks")
        # 随硬山排瓦收尖，原有脊檩、瓦口保留。
        for v in range(-8,9):
            for h in range(88,98):
                x,z=t.pt(k,v)
                if t.b.get(x,h,z) in ("white_terracotta","chiseled_sandstone"):
                    t.put(k,h,v,"red_terracotta")
    grid=(-25,-18,-11,-4,4,11,18,25)
    for y in (71,80):
        for a,c in zip(grid,grid[1:]):
            # 迎庭明间通廊，余六间木心屉分开，上层改木槛。
            if a<0<c:
                for u in (a+1,c-1):
                    t.fill(u,y,5,u,y+5,5,"mangrove_planks")
                    t.fill(u,y+2,5,u,y+4,5,"mangrove_fence")
                t.fill(a+1,y+5,5,c-1,y+5,5,INK)
                continue
            for j in range(1,c-a):
                u=a+j
                t.put(u,y,5,PALE if y==71 else "mangrove_planks")
                t.put(u,y+1,5,"mangrove_planks")
                t.fill(u,y+2,5,u,y+4,5,"white_stained_glass_pane" if j in (1,3,4,6) else RED)
                t.put(u,y+5,5,"mangrove_fence" if j in (1,3,4,6) else RED)
    # 金勋所记下层五色见《昔日的夏宫》189页。按七间柱线 ±4、11、18、25，
    # 明间与次、梢间各一尊。两尽间分别安置西山经柜、东梯。
    for i,color in zip((-15,-8,0,8,15),(WHITE,"red_concrete",GOLD,"blue_concrete","green_concrete")):
        t.fill(i-2,71,-5,i+2,71,-2,"red_nether_bricks")
        t.fill(i-1,72,-4,i+1,72,-2,"chiseled_sandstone")
        for k in (-2,2):
            t.put(i+k,71,-2,"chiseled_sandstone")
            t.put(i+k,72,-2,"cut_sandstone_slab")
        # 须弥座后接金边背板，各尊同式，以通身五色相别。面、衣褶作块面。
        for a in range(-2,3):
            cap=77-(abs(a)==2)
            t.fill(i+a,72,-5,i+a,cap-1,-5,GREEN if abs(a)<2 else INK)
            t.put(i+a,cap,-5,GOLD)
        t.fill(i-1,73,-4,i+1,73,-2,color)
        t.fill(i-1,74,-4,i+1,75,-3,color)
        t.fill(i,76,-4,i,76,-3,color)
        t.put(i,77,-3,"lapis_block")
        t.put(i,74,-2,"smooth_sandstone_slab")
        for k in (-1,1):
            t.put(i+k,74,-2,color)
            t.put(i+k,75,-2,"smooth_sandstone_slab")
        t.fill(i-2,71,0,i+2,71,0,INK)
        t.put(i,72,0,"flower_pot")
        for k in (-2,2):
            t.put(i+k,72,0,"red_candle[candles=3,lit=true]")
    # 西山顺墙一排带框经柜，板壁与柜面之间留二格可走。坐床朝东，三面围子。
    t.fill(-24,71,-7,-24,76,4,INK)
    for v in (-6,-3,0,3):
        t.fill(-24,72,v,-24,74,v+1,"bookshelf")
        t.fill(-24,75,v,-24,75,v+1,"spruce_planks")
    t.fill(-21,71,-4,-21,76,2,"spruce_planks")
    for v in (-4,2):
        t.fill(-21,71,v,-21,76,v,"dark_oak_log")
    t.fill(-21,76,-3,-21,76,1,"dark_oak_log[axis=z]")
    t.fill(-20,71,-3,-19,71,1,INK)
    t.fill(-20,72,-3,-20,72,1,RED)
    t.fill(-19,72,-2,-19,72,0,"yellow_carpet")
    for v in (-3,1):
        t.put(-19,72,v,"dark_oak_slab")
        t.put(-20,73,v,"mangrove_slab")
    # 《成府村志》转引有东西楼梯、小门和两山经柜。东梯照旧，西梯
    # 在原坐床板壁与经柜之间朝北登楼。梯宽、方向、护木及分柜推拟。
    for j in range(9):
        v=2-j
        if j>=4:
            t.fill(-23,79,v,-22,79,v,"air")
        t.fill(-23,71+j,v,-22,71+j,v,"spruce_stairs[facing=north]")
        if j:
            t.fill(-23,70+j,v,-22,70+j,v,"dark_oak_stairs[facing=south,half=top]")
    # 西梯由南入，东梯从北入。原板壁收在西门内侧。门口通至下踏步。
    t.fill(-21,77,-4,-21,77,4,INK)
    # 两梯上口各让出最后一行顶板，斜行时头顶也留三格。
    t.fill(23,79,-2,24,79,-2,"air")
    t.fill(-21,75,3,-21,76,4,WOOD)
    t.fill(22,71,-5,22,77,-5,"dark_oak_log")
    t.fill(22,75,-7,22,77,-6,WOOD)
    t.fill(22,71,-4,22,76,-3,WOOD)
    t.fill(22,77,-4,22,77,-3,INK)
    # 东柜靠东山，在梯高端下留一格取经道。夹板黄带只作色块。
    t.fill(24,71,-1,24,74,4,INK)
    for v in (0,1,3,4):
        t.fill(24,72,v,24,73,v,"bookshelf")
        t.put(24,74,v,"spruce_planks")
    for v in (0,3):
        t.put(24,73,v,"yellow_terracotta")
    # 楼梯口收边，护栏不跨落脚处。
    for x,v,d in ((-21,-5,1),(22,1,-1)):
        t.fill(x,80,v,x,80,v+4*d,"dark_oak_fence")
        t.fill(x,80,v+4*d,x-2*d,80,v+4*d,"dark_oak_fence")
        t.put(x,80,v,"stripped_dark_oak_log")
        t.put(x,81,v,"dark_oak_slab")
    # 另据《名家眼中的圆明园》186页，上层也有供奉。仅留供台和背板，
    # 不把下层西山经柜复制上楼，不据这条九间后楼说推断尊像细目。
    t.fill(-3,80,-5,3,80,-3,INK)
    t.fill(-3,81,-5,3,85,-5,"red_nether_bricks")
    for i in (-3,3):
        t.fill(i,81,-5,i,85,-5,RED)
        t.put(i,81,-3,"yellow_candle[candles=3,lit=true]")
    t.fill(-3,86,-5,3,86,-5,"dark_oak_log[axis=x]")
    for u in range(-2,3):
        ht=85-(abs(u)==2)
        t.fill(u,81,-4,u,ht-1,-4,"red_nether_bricks" if abs(u)!=2 else INK)
        t.put(u,ht,-4,"chiseled_sandstone")
    t.put(0,86,-4,GOLD)
    t.fill(-1,81,-4,1,81,-3,"chiseled_sandstone")
    t.fill(-1,82,-4,1,82,-3,"cut_sandstone_slab")


def monastery_kings(t):
    # 《昔日的夏宫》187 页只记中弥勒和东西四天王。两两相向，避中路。
    # 复原图所见正面五间，明间上亮下为扇。留旧通道，门扇开向及分格推拟。
    for k in (-1,1):
        t.fill(3*k,71,4,3*k,72,4,"mangrove_planks")
        t.put(3*k,73,4,"stripped_mangrove_log[axis=x]")
        t.fill(3*k,74,4,3*k,76,4,"mangrove_fence")
    t.fill(-3,78,4,3,78,4,"stripped_mangrove_log[axis=x]")
    for k in (-1,1):
        t.put(3*k,77,4,"white_stained_glass_pane")
    # 中座前缘外舒，敞襟露腹，以素顶、垂袖与两侧着甲立像相别。
    t.fill(-3,71,-2,3,71,0,"red_nether_bricks")
    t.fill(-2,72,-2,2,72,0,"chiseled_sandstone")
    t.fill(-2,73,-2,2,73,0,"red_nether_bricks")
    t.fill(-1,74,-2,1,75,-1,"red_nether_bricks")
    t.fill(-1,74,0,1,75,0,GOLD)
    t.put(0,74,1,GOLD)
    t.put(0,75,1,"cut_sandstone_slab")
    t.fill(0,76,-1,0,77,0,GOLD)
    t.fill(0,78,-1,0,78,0,"smooth_sandstone_slab")
    for k in (-1,1):
        t.put(3*k,72,0,"yellow_candle[candles=3,lit=true]")
        t.put(k,73,1,"cut_sandstone_slab")
        t.fill(k*2,74,-1,k*2,74,0,RED)
        t.put(k*2,75,-1,"mangrove_slab")
        t.put(k*2,75,0,"smooth_sandstone_slab")
        t.put(k,76,0,"smooth_sandstone_slab")
        t.put(k,77,-1,"cut_sandstone_slab")
        for v in (-2,2):
            # 盔、肩甲与袍摆按体量概括，颜色与姿态推拟，未硬配持物。
            x,z=t.pt(10*k,v)
            g=Room(t.b,x,z,"e" if k<0 else "w")
            robe="red_nether_bricks" if k*v>0 else GREEN
            g.fill(-1,71,-1,1,71,1,"chiseled_stone_bricks")
            g.fill(-1,73,0,1,73,0,robe)
            g.fill(0,74,-1,0,76,0,"waxed_weathered_cut_copper")
            g.put(0,74,1,GOLD)
            g.put(0,77,0,"cut_sandstone")
            # 吴凤春记天王金盔。只改盔色，不据今像配法器。
            g.put(0,78,0,GOLD)
            g.put(0,79,0,"cut_sandstone_slab")
            for j in (-1,1):
                g.put(j,72,0,INK)
                g.put(j,72,1,"dark_oak_slab")
                g.put(j,74,0,robe)
                g.fill(j,75,0,j,76,0,"waxed_exposed_cut_copper")
                g.put(j,77,0,"cut_sandstone_slab")
                h=75+(j*v>0)
                g.put(j,h-1,1,robe)
                g.put(j,h,1,"smooth_sandstone_slab")
            g.put(0,78,1,"cut_sandstone_slab")


def _jue_terrace(t):
    # 资料570第188页与旧照证前月台。园方祁爽、张凤梧图3-1只作比例参照。
    # 台面三十格轴距，南踏道约七成，侧踏道居台侧中段，不设孤立石栏。
    t.fill(-15,69,11,15,70,20,STONE)
    t.fill(-15,71,11,15,71,20,PALE)
    t.fill(-14,71,12,14,71,19,"polished_andesite")
    for k in (-1,1):
        t.fill(k*15,69,12,k*15,69,20,"polished_andesite")
        t.fill(k*15,70,20,k*10,70,20,"polished_andesite")
        stair="stone_brick_stairs[facing="+("east" if k<0 else "west")+"]"
        for n in range(3):
            u=k*(16+n)
            t.fill(u,69,12,u,71-n,18,STONE)
            t.fill(u,71-n,13,u,71-n,17,stair)
            for v in (12,18):
                t.put(u,71-n,v,PALE)
    # 正面石帮对应当心间柱线，踏级在内外石帮间连续，台面不开栏。
    for n in range(3):
        v=21+n
        t.fill(-10,69,v,10,71-n,v,STONE)
        t.fill(-9,71-n,v,9,71-n,v,"stone_brick_stairs[facing=north]")
        for u in (-10,-4,4,10):
            t.put(u,71-n,v,PALE)


def _jue_front(t):
    # 《看得见的圆明园消亡史》三圣殿旧照。两次间下裙板，上格心，
    # 当心间留七格宽的明口。格数、启扇和木色属推拟，不代刻匾文。
    for k in (-1,1):
        for a in range(5,11):
            u=k*a
            stile=a in (7,8)
            t.put(u,72,7,INK)
            t.fill(u,73,7,u,74,7,"mangrove_planks" if stile else "stripped_mangrove_log")
            t.fill(u,75,7,u,77,7,RED if stile else "mangrove_fence")
            t.put(u,78,7,"mangrove_planks")
            t.put(u,79,7,RED if stile else "mangrove_fence")
        # 开扇贴内侧，离开檐柱列，保留南廊横向净宽。
        for v in (5,6):
            t.fill(k*4,72,v,k*4,74,v,"mangrove_planks")
            t.fill(k*4,75,v,k*4,77,v,"mangrove_fence")
            t.put(k*4,78,v,RED)
    t.fill(-3,78,7,3,78,7,"stripped_mangrove_log[axis=x]")
    t.fill(-3,79,7,3,79,7,"mangrove_fence")


def _jue_north_bays(n):
    # 570/188 三间后抱厦。保持前后廊，北门对亭。4/212 图2-2B-92
    # 是复建照，只参照次间及地分扇、两山下白上红，不套用重檐大殿。
    # 北向局部坐标，v=6 为北檐；原两路绕座穿明间，净宽七格。
    for k in (-1,1):
        # 接缝下面有通用台基生成的背阶，西边一块踏面仍露在廊地。
        n.fill(k*5,69,-6,k*10,70,-4,STONE)
        n.fill(k*9,71,-6,k*10,71,-6,"polished_andesite")
        n.fill(k*9,72,-6,k*10,72,-6,"air")
        # 山墙南接正殿后檐柱，不压后廊。顶随现有梁底收头。
        n.fill(k*11,72,-7,k*11,73,5,STONE)
        n.fill(k*11,74,-7,k*11,78,5,"red_terracotta")
        n.fill(k*11,79,-5,k*11,79,5,GREEN)
        for v in (3,-6):
            n.fill(k*11,72,v,k*11,72,v,"smooth_sandstone")
            n.fill(k*11,73,v,k*11,78,v,RED)
        # 北面次间落地槅扇，明间扇向内拢在柱后。金色仅以腰板点出。
        for u in range(5,11):
            post=u in (6,9)
            n.fill(k*u,72,6,k*u,73,6,"mangrove_planks")
            n.put(k*u,73,6,"red_nether_bricks" if post else "yellow_terracotta")
            n.put(k*u,74,6,INK)
            n.fill(k*u,75,6,k*u,76,6,"mangrove_planks" if post else "mangrove_fence")
            n.put(k*u,77,6,RED)
            n.put(k*u,78,6,"mangrove_planks" if post else "mangrove_fence")
        n.fill(k*4,72,4,k*4,73,5,"mangrove_planks")
        n.fill(k*4,74,4,k*4,76,5,"mangrove_fence")
        n.fill(k*4,77,4,k*4,77,5,INK)
        n.fill(k*4,78,3,k*4,78,5,GREEN)
    n.fill(-3,78,6,3,78,6,INK)
    n.fill(-3,71,-6,3,71,-4,WOOD)
    n.fill(-3,69,-6,3,70,-4,STONE)


def monastery_triad(t,n):
    # 《昔日的夏宫》188 页、《中国皇家园林》211 页。殿中楠木三世佛，
    # 两山十八彩塑。背光、衣纹与座式为示意。背后空两格绕向抱厦。
    for i in (-9,0,9):
        t.fill(i-3,72,-5,i+3,72,-2,"red_nether_bricks")
        t.fill(i-2,73,-5,i+2,73,-2,"chiseled_sandstone")
        t.fill(i-1,74,-4,i+1,74,-2,"red_nether_bricks")
        for k in (-1,1):
            t.put(i+3*k,73,-2,"cut_sandstone_slab")
            t.put(i+2*k,74,-2,"cut_sandstone_slab")
            t.put(i+k,74,-1,"smooth_sandstone_slab")
        # 靠座金边圆光，边缘按距心平方截出。中央一尊双手相接。
        for a in range(-3,4):
            for dy in range(-3,4):
                r=a*a+dy*dy
                if r<=10:
                    t.put(i+a,77+dy,-5,GOLD if r>5 else GREEN)
        t.fill(i-1,75,-4,i+1,77,-3,GOLD)
        t.fill(i-1,75,-2,i+1,75,-2,GOLD)
        t.fill(i,78,-4,i,78,-3,GOLD)
        t.fill(i,79,-4,i,79,-3,"lapis_block")
        t.put(i,80,-3,"cut_sandstone_slab")
        for k in (-1,1):
            t.fill(i+2*k,75,-3,i+2*k,76,-3,"stripped_oak_log")
            t.put(i+2*k,77,-3,"cut_sandstone_slab")
            t.put(i+k,78,-4,"smooth_sandstone_slab")
            y=76+(i*k<0)
            t.fill(i+k,76,-2,i+k,y,-2,"smooth_sandstone")
            t.put(i+k,y+1,-2,"cut_sandstone_slab")
        t.put(i,76,-2,"smooth_sandstone_slab")
        # 吴凤春引金勋《成府村志》稿。三堂红地供桌各列炉、烛、花筒。
        # 连续雕饰缩写作正面一枚花板。原绕座道须从中案两端过。
        for k in (-2,2):
            t.put(i+k,72,0,RED)
            t.put(i+k,73,0,"flower_pot")
            t.put(i+k//2,72,0,"mangrove_slab[type=top]")
            t.put(i+k//2,73,0,"yellow_candle[candles=3,lit=true]")
        t.put(i,72,0,"red_glazed_terracotta[facing=south]")
        t.put(i,73,0,"cauldron")
    # 神台前同一横线上留出两条绕座道。每处四点火合写四十盏海灯，
    # 铜色托座与分组为方块转译，灯具的具体样式未详。
    for k in (-1,1):
        for a in (1,2,7,9,11):
            t.put(k*a,72,-1,"waxed_cut_copper")
            t.put(k*a,73,-1,"yellow_candle[candles=4,lit=true]")
    # 两侧各九位，前后相错使每一彩塑的头肩轮廓可辨，不以服色指认尊名。
    colors=("red_nether_bricks",GREEN,"orange_terracotta",INK,"blue_terracotta")
    for k in (-1,1):
        t.fill(k*20,72,-7,k*23,72,6,INK)
        t.fill(k*23,73,-7,k*23,74,6,"spruce_planks")
        for j,v in enumerate((-6,-5,-3,-2,0,2,3,5,6)):
            a=(22-j%2)*k
            h=73+(j%2==0)
            cloth=colors[(j*k)%len(colors)]
            t.fill(a-k,73,v,a,h,v,"red_nether_bricks")
            t.fill(a,h,v,a,h+1,v,cloth)
            t.put(a-k,h+1,v,"smooth_sandstone_slab")
            t.put(a,h+2,v,"cut_sandstone")
            if j%3==1:
                t.put(a,h+3,v,"cut_sandstone_slab")
        # 东西各列黄罩经桌。旧记长三丈。按两山罗汉座与明间留路，
        # 各取十五格横排，凳面与坐褥合为半格，鼓悬在桌南的红架内。
        t.fill(k*4,72,3,k*18,72,3,"spruce_slab[type=top]")
        t.fill(k*4,73,3,k*18,73,3,"yellow_carpet")
        t.fill(k*5,72,4,k*17,72,4,"mangrove_slab")
        for a in (4,11,18):
            t.put(k*a,72,3,"stripped_spruce_log")
        for a in (12,16):
            t.fill(k*a,72,5,k*a,76,5,RED)
            t.put(k*a,72,6,"mangrove_slab")
        t.fill(k*11,77,5,k*17,77,5,"stripped_mangrove_log[axis=x]")
        t.put(k*14,76,5,"chain")
        for dy in (-1,0,1):
            w=1 if dy==0 else 0
            t.fill(k*14-w,74+dy,5,k*14+w,74+dy,5,"smooth_sandstone")
            t.fill(k*14-w,74+dy,6,k*14+w,74+dy,6,"mangrove_trapdoor[open=true,facing=south]")
        # 同一格宽内用上下两道半格将鼓面四角逐级收圆，五片薄板靠鼓背，避开南窗。
        for a in (13,15):
            for dy,half in ((73,"top"),(75,"bottom")):
                t.put(k*a,dy,5,"smooth_sandstone_slab[type="+half+"]")
        # 屋架下黄幡。以柱缝对齐，四幅端缀小铃，幡数与挂位属解释。
        for u in (k*4,k*11):
            t.fill(u,77,1,u,80,1,"yellow_wool")
            t.put(u,77,1,"yellow_glazed_terracotta[facing=south]")
            t.put(u,76,1,"bell[attachment=ceiling,facing=south]")
    t.fill(-4,80,1,4,80,1,"stripped_dark_oak_log[axis=x]")
    t.fill(-3,79,1,3,79,1,"yellow_wool")
    for u in (-2,0,2):
        t.put(u,79,1,"yellow_glazed_terracotta[facing=south]")
    # 后抱厦三间，北向大士。金勋记悬山洞与二童，岩口尺度和两童分侧推拟。
    n.fill(-2,72,-4,2,72,-1,"chiseled_stone_bricks")
    n.fill(-2,73,-3,2,73,-1,"prismarine_bricks")
    n.fill(-2,73,-4,2,80,-4,"tuff")
    n.fill(-1,74,-4,1,79,-4,GREEN)
    n.fill(-2,80,-3,2,80,-3,"andesite")
    n.fill(-1,80,-2,1,80,-2,"andesite_slab[type=top]")
    for k in (-1,1):
        u=2*k
        n.fill(u,74,-3,u,79,-3,"andesite" if k>0 else "tuff")
        n.fill(u,77,-2,u,79,-2,"cobblestone")
        n.put(k,79,-3,"andesite_stairs[half=top,facing="+("east" if k<0 else "west")+"]")
        n.put(u,73,-1,"chiseled_stone_bricks")
        n.fill(u,74,-1,u,75,-1,"red_nether_bricks" if k<0 else GREEN)
        n.put(u,76,-1,"cut_sandstone")
        n.put(u,77,-1,"polished_blackstone_slab")
    n.fill(-1,74,-3,1,74,-1,WHITE)
    n.fill(-1,75,-3,1,76,-2,WHITE)
    n.fill(0,77,-3,0,78,-2,"smooth_sandstone")
    n.fill(0,79,-3,0,79,-2,"lapis_block")
    n.put(0,80,-2,"smooth_quartz_slab")
    for k in (-1,1):
        n.put(2*k,78,-4,"cobblestone")
        n.put(k,77,-3,"smooth_quartz_slab")
        n.put(k,75,-1,"smooth_quartz_slab")
        n.put(k*2,74,-2,"smooth_quartz_slab")
        n.put(2*k,72,1,INK)
        n.put(2*k,73,1,"yellow_candle[candles=3,lit=true]")
    n.fill(-1,72,1,1,72,1,"dark_oak_slab[type=top]")
    n.put(0,73,1,"flower_pot")


def _jue_octagon(b,x,z):
    # 2-2B-91所见正面格扇、旁面槛窗及横披。修复照只能比形。
    # 正向四面沿原门道留三格。两侧各呈一扇，窄边暂按旁窗收。
    for f in 'swne':
        t=Room(b,x,z,f)
        for side in (-1,1):
            a=2*side
            t.fill(a,70,13,a,71,13,"mangrove_planks")
            t.put(a,72,13,"stripped_mangrove_log")
            t.fill(a,73,13,a,74,13,"mangrove_fence")
            t.fill(3*side,71,13,3*side,76,13,RED)
            t.fill(4*side,73,13,4*side,74,13,"white_stained_glass_pane")
            t.put(4*side,75,13,"mangrove_fence")
            # 八角柱下接柱础，不与窗下槛墙混成一条石带。
            t.fill(5*side,71,13,5*side,76,13,RED)
            t.put(3*side,70,13,PALE)
        t.fill(-3,75,13,3,75,13,"mangrove_planks")
        t.fill(-1,75,13,1,75,13,"mangrove_fence")
        # 四斜面压在原有折线上。浅色窗心、分梃与上亮分开，
        # 只改原有墙格，不将细板横跨斜角缝隙。
        for u in range(5,14):
            for v in range(5,14):
                X,Z=t.pt(u,v)
                if (u,v) in ((5,13),(13,5)) or b.get(X,73,Z) not in ("orange_stained_glass",RED):
                    continue
                rail=abs(u-v) in (0,1,5,6)
                t.fill(u,73,v,u,74,v,RED if rail else "white_stained_glass")
                t.put(u,75,v,"mangrove_planks" if rail else "mangrove_fence")
        # 上檐金柱间加槛枋、棂格，避让低檐后坡。保持通高，不添平座。
        for a in (-4,4):
            t.fill(a,79,9,a,86,9,RED)
        for a in range(-3,4):
            t.put(a,83,9,INK)
            t.fill(a,84,9,a,85,9,"mangrove_planks" if a in (-2,2) else "mangrove_fence")
            t.put(a,86,9,GREEN)
        for a in (5,6,7,8):
            t.put(a,83,13-a,INK)
            t.fill(a,84,13-a,a,85,13-a,RED if a in (5,8) else "white_stained_glass")
            t.put(a,86,13-a,GREEN)
    # 《绮春园概貌》记殿顶有藏文彩画藻井。收分与设色为示意，
    # 没有字样摹本，留素心。只在上檐枋内填空，后置的背光仍优先。
    for u in range(-8,9):
        for v in range(-8,9):
            r=max(abs(u),abs(v),(7*(abs(u)+abs(v))+5)//10)
            for y,rim in enumerate((8,7,6,5,4),88):
                if not (rim-1<=r<=rim or y==92 and r<3):
                    continue
                if b.get(x+u,y,z+v) not in (None,"air"):
                    continue
                if r==rim:
                    shade=INK
                elif y==92:
                    shade="light_blue_terracotta" if r<3 else "yellow_terracotta"
                else:
                    shade=(GREEN,"red_nether_bricks","yellow_terracotta",GREEN)[y-88]
                b.set(x+u,y,z+v,shade)


def monastery_mast(b,side):
    # 187 页所记楼前各一杆。石座、夹木、收细的杆身与杆顶按方块推配，不立旗面。
    a,c=P(893+13*side,1128)
    t=Room(b,a,c+15,"s")
    t.fill(-1,69,-1,1,69,1,"smooth_stone_slab")
    t.fill(0,69,-1,0,69,1,"polished_andesite")
    t.fill(-1,69,0,1,69,0,"polished_andesite")
    t.put(0,70,0,"chiseled_stone_bricks")
    for k in (-1,1):
        t.fill(k,70,0,k,71,0,"stripped_dark_oak_log")
        t.put(k,72,0,"dark_oak_slab")
    t.fill(0,71,0,0,75,0,"stripped_spruce_log")
    t.fill(0,76,0,0,83,0,"spruce_fence")
    t.put(0,84,0,GOLD)


def _jue_outer_rooms128(b):
    """588 页101–102 正觉寺门前两折处各二格。贴近斜墙但不在总墙上凿门。"""
    for a,c,k in ((3234,3437,1),(3421,3414,-1)):
        # 小屋横长，按两间铺排，不用奇数间架的正中穿门。毛石、次间窗扇推拟。
        hall(b,a,69,c,11,7,bays=1,roof="gable",style="service",
             facing="s",base=1,h=6,overhang=1,interior=False)
        for v in (-1,1):
            z=c+v*3
            b.fill(a-5,69,z+v,a+5,69,z+v,"cobblestone")
            b.fill(a-3,69,z+2*v,a+3,69,z+2*v,"air")
            for j in (-5,0,5):
                b.set(a+j,70,z,"polished_andesite")
                b.fill(a+j,71,z,a+j,74,z,"stripped_spruce_log")
            for j in (-1,1):
                g=a+j*k
                h=a+j*k*4
                if v>0 and j==1:
                    b.fill(g,70,z,h,73,z,"air")
                    b.fill(h,70,z,h,73,z,"spruce_planks")
                    b.fill(g,69,z+v,h,69,z+v,STONE)
                    b.fill(g,69,z+2*v,h-k,69,z+2*v,"stone_brick_stairs[facing=north]")
                    b.fill(h,70,z-1,h,72,z-1,"dark_oak_planks")
                else:
                    b.fill(g,70,z,h,70,z,STONE)
                    b.fill(g,71,z,h,73,z,"white_terracotta")
                    if v>0:
                        b.fill(g,71,z,h,71,z,"spruce_planks")
                        b.fill(g,72,z,h,73,z,"dark_oak_fence")
            b.fill(a-4,74,z,a+4,74,z,"dark_oak_log[axis=x]")
        b.fill(a,74,c-2,a,74,c+2,"dark_oak_log[axis=z]")
        b.set(a,73,c,"lantern[hanging=true]")
        b.fill(a-3*k,70,c-2,a-k,70,c-2,"spruce_slab")


def _jue_front_court128(b):
    """山门至天王殿。588 页55两处内檐同类，页56为西配殿实例，配跨与色序推拟。"""
    _jue_outer_rooms128(b)
    # 截取门内前后横枋和两缝进深梁。保留原中轴的暖色、灯座和券外石额。
    # 中央青锦加白杵，旋眼与菱角地分色，次间收白地及香色地盒子。
    x,z=P(893,1136)
    blue="blue_terracotta"
    for v,y,sign in ((3,80,-1),(-5,79,1)):
        for u in range(-13,14):
            k=abs(u)
            if not k:
                continue
            side="east" if u>0 else "west"
            if k<=2 or k in (8,9,10):
                top,face=blue,"blue_glazed_terracotta[facing="+side+"]"
                if k in (1,9):
                    b.set(x+u,y,z+v+sign,"birch_button[face=wall,facing="+("south" if sign>0 else "north")+"]")
            elif k in (3,7,11):
                top,face="yellow_terracotta","orange_glazed_terracotta[facing="+side+"]"
                b.set(x+u,y,z+v+sign,"acacia_button[face=wall,facing="+("south" if sign>0 else "north")+"]")
            elif k in (4,6,12):
                top="red_terracotta"
                face=("white_glazed_terracotta" if (u>0)==(v>0) else "cyan_glazed_terracotta")+"[facing="+side+"]"
            else:
                top,face=blue,GREEN
            b.set(x+u,y,z+v,face)
            b.set(x+u,y+1,z+v,top)
            if v>0 and k in (2,4,8,10,12):
                b.set(x+u,y-1,z+v,"birch_button[face=ceiling,facing="+side+"]")
    for s in (-1,1):
        for v in range(-4,3):
            if v==0:
                continue
            m=abs(v)
            b.set(x+5*s,81,z+v,blue if m==4 else GREEN if m==3 else
                  "blue_glazed_terracotta[facing="+("south" if v>0 else "north")+"]")
            if m==2:
                b.set(x+5*s,80,z+v,"birch_button[face=ceiling,facing=north]")
        # 展品3和故宫Y001楼南小记号，570页187证两旗杆。两杆不常悬幡。
        # 夹木外箍、南面系绳与压脚推拟。链形细件代索，不把材质判为铁。
        a,c=P(893+13*s,1128)
        c+=15
        for j in (-1,1):
            b.set(a+j,71,c,"dark_oak_log[axis=x]")
            b.set(a+j,71,c+1,"polished_blackstone_button[face=wall,facing=south]")
            b.set(a+j,71,c-1,"polished_blackstone_button[face=wall,facing=north]")
            b.set(a+2*j,69,c,"stone_brick_stairs[facing="+("west" if j>0 else "east")+"]")
        b.set(a,70,c+1,"polished_andesite")
        b.set(a,71,c+1,"dark_oak_log[axis=z]")
        b.fill(a,72,c+1,a,82,c+1,"chain[axis=y]")
        b.set(a,83,c,"stripped_spruce_log[axis=z]")
        b.set(a,83,c+1,"dark_oak_log[axis=z]")
        # 掖门明口三格。两端横墙瓦脊原先低一格，进门座处补叠瓦和灰石下碱。
        a,c=P(893+8*s,1120)
        for j in (-1,1):
            b.set(a+6*j,74,c,"deepslate_tiles")
            b.set(a+6*j,75,c,"deepslate_tiles")
            b.set(a+4*j,70,c,STONE)
            b.set(a+3*j,70,c,STONE)
            for t in (-1,1):
                b.fill(a+2*j,71,c+3*t,a+2*j,73,c+3*t,RED)
                b.set(a+6*j,73,c+t,"deepslate_tiles")
                b.set(a+6*j,74,c+t,"deepslate_tile_slab")
                b.fill(a+3*j,69,c+4*t,a+5*j,69,c+4*t,"polished_andesite")
                b.set(a+2*j,70,c+4*t,"stone_brick_stairs[facing="+("north" if t>0 else "south")+"]")
        # 前后廊柱线 X3307、3312、3320、3325。补足两次间踏道，七格中阶不动。
        # 西补内沿、东补外沿。两边原来的三道脚位全留，压边石落在柱线上。
        for n in (0,1):
            c=3328+(10-n)*s
            for a in (3311,3324):
                b.fill(a,69,c,a,69+n,c,STONE)
                b.set(a,69+n,c,"stone_brick_stairs[facing="+("north" if s>0 else "south")+"]")
            b.fill(3325,69,c,3325,69+n,c,PALE)


def _jue_east133(b):
    # 故宫 Y001 与展品3均见东夹院退至楼侧，东列房北、南留空。
    # 八座二十二间沿用旧总数。按西向夹道重新分配，逐间用途、门位属推拟。
    path(b,(911.25,1076),(911.25,1124),w=3)
    for v in (1124,1099,1076):
        path(b,(910,v),(911.25,v),w=3)
    for z,width,kind in ((3152,19,"sleep"),(3179,15,"sleep"),(3196,9,"store"),
                         (3220,19,"sleep"),(3256,19,"sleep"),(3279,15,"sleep"),
                         (3302,19,"recipes"),(3344,19,"sleep")):
        v=288+z/4
        minor(b,913,v,width,9,kind,"w",1 if width==9 else 3)
        path(b,(911.25,v),(911.5,v),w=3)
        # 仅中段这座檐下设一盏游览照明，不定为原有灯位。
        if z==3279:
            b.set(3391,75,z,"lantern[hanging=true]")
        # 由甬路登西阶，收三格明口。东面靠界墙，留高窗，去通用房型的背阶。
        # 前后窗心、抱框、压槛、门扇开启方向均为工艺推拟。
        for s in (-1,1):
            b.set(3392,70,z+2*s,PALE)
            b.fill(3392,71,z+2*s,3392,73,z+2*s,"stripped_spruce_log")
            b.fill(3393,70,z+2*s,3393,73,z+2*s,"spruce_planks")
            if width==9:
                b.set(3392,70,z+3*s,STONE)
                b.set(3392,71,z+3*s,"spruce_planks")
                b.set(3392,72,z+3*s,"white_stained_glass_pane")
                b.set(3392,73,z+3*s,"spruce_fence")
        b.fill(3392,74,z-1,3392,74,z+1,"dark_oak_log[axis=z]")
        for k in range(-3 if width==9 else -2,4 if width==9 else 3):
            b.set(3400,70,z+k,STONE)
            b.set(3400,71,z+k,"spruce_planks")
            b.set(3400,72,z+k,"spruce_planks" if k%3==0 else "white_stained_glass_pane")
            b.set(3400,73,z+k,"spruce_planks")
            b.set(3402,69,z+k,"air")
            b.set(3402,68,z+k,"gravel")
    # 前院横墙在天王殿这一列向东续至院墙。两道内分隔仍取原案。
    for v in (1080,1097.5,1120):
        fence(b,(910,v),(914.75,v),c="red")
        through(b,911.25,v,1)
        x,z=P(911.25,v)
        framed_way(b,x,69,z)
        for s in (-1,1):
            b.set(x+2*s,73,z,"stripped_mangrove_log[axis=x]")
            b.set(x+2*s,74,z,"deepslate_tile_slab")
            b.fill(x-1,68,z+s,x+1,68,z+s,PALE)
    # 隔墙的瓦止在高墙内皮，北折墙下以整瓦压住落差。
    b.set(3384,74,3137,"deepslate_tiles")
    # 三处横门的内侧转角补抱框、墩脚，保留五格门洞及上部枋。
    for z in (3152,3244,3344):
        for s in (-1,1):
            b.set(3385,69,z+3*s,STONE)
            b.fill(3385,70,z+3*s,3385,71,z+3*s,"mangrove_planks")
            b.set(3385,72,z+3*s,"stripped_mangrove_log[axis=x]")
    # 接钟楼北的门槛与两楼内阶，原有南北石路及山门外地面不变。
    for lo,hi,z in ((3376,3382,3151),(3351,3382,3344),(3287,3311,3360),(3321,3345,3360)):
        b.fill(lo,68,z,hi,68,z,"andesite")
        for s in (-1,1):
            b.fill(lo,68,z+s,hi,68,z+s,STONE)


def temple(b):
    # 寺院中轴。南面另辟山门，东墙外有自成纵列的僧房。
    land(b,876,1066,915,1137)
    fence(b,(889.5,1136),(876,1136),(876,1066),(910,1066),
          (910,1072),(915,1072),
          (915,1136),(896.5,1136),c="red",h=7)
    fence(b,(910,1136),(910,1072.25),c="red")
    fence(b,(875.75,1136),(876,1136),c="red",h=7)
    fence(b,(915,1136),(915.75,1136),c="red",h=7)
    # 夹墙接至山墙，不能穿过殿内的天王、佛坛和拜位。
    for v,width in ((1120,4),(1101,6.25)):
        fence(b,(876,v),(893-width,v),c="red")
        fence(b,(893+width,v),(910,v),c="red")
        for i in (-1,1):
            through(b,893+8*i,v,2)
            if v==1120:
                _jue_yemen(b,i)
            else:
                door(b,893+8*i,v,w=11,style="temple")
    # 北墙中央通绮春园，避开最上楼北阶。北院门位置参照四进院落记述。
    through(b,893,1066,2)
    door(b,893,1066,"n",w=13,style="temple")
    # 北门通园。墙脊止在门屋两山，内收门扇及抱框，净道三格。
    x,z=P(893,1066)
    b.fill(x-5,70,z,x+5,74,z,"air")
    b.fill(x-5,75,z-1,x+5,76,z+1,"air")
    for u in (-6,-2,2,6):
        b.fill(x+u,75,z-1,x+u,75,z+1,"stripped_mangrove_log[axis=z]")
    for k in (-1,1):
        b.fill(x+k*2,70,z-2,x+k*2,73,z, "mangrove_planks")
        b.fill(x+k*2,70,z,x+k*5,73,z,RED)
        b.fill(x+k*3,70,z,x+k*4,72,z,"mangrove_planks")
        b.fill(x+k*2,76,z-1,x+k*2,76,z+1,"dark_oak_log[axis=z]")
    b.fill(x-5,74,z,x+5,74,z,INK)
    path(b,(893,1062),(893,1068))
    path(b,(885,1068),(901,1068),w=3)
    for v in (1124,1099,1076):
        through(b,910,v,1,2)
        # 主院与东附院模型原三口。保留五格门净宽和瓦顶下的通道。
        # 槛下不加拦木。门枋、落脚石及三口的具体位置均为推拟。
        x,z=P(910,v)
        for j in (-3,3):
            b.set(x,69,z+j,PALE)
            b.fill(x,70,z+j,x,71,z+j,RED)
        b.fill(x,72,z-3,x,72,z+3,"dark_oak_log[axis=z]")
    path(b,(893,1142),(893,1069),w=9,mat=PALE)
    for i in (-1,1):
        path(b,(893+i*8,1133),(893+i*8,1070),w=5)
        side="e" if i<0 else "w"
        monastery_tower(b,i)
        monastery_mast(b,i)
        monastery_five(b,i,side)
        monastery_wings(b,i,side)
        monastery_corner(b,i)
        for v in (1110,1090,1078):
            path(b,(893,v),(893+i*12,v),w=5)
        garden(b,(893+i*5,1114),(893+i*6,1106),(893+i*7,1095),
               (893+i*7,1081),(893+i*6,1077),t="spruce")
    _jue_east133(b)
    for i in (-1,1):
        _jue_side_entry(b,i)
    monastery_gate(b)
    t=house(b,893,1120,31,15,5,None,style="temple",base=2,h=11,porch=True)
    monastery_kings(t)
    _jue_front_court128(b)
    # 正觉殿（三圣殿）前月台、后抱厦。北向大士之前两侧可通往殊像阁。
    t=house(b,893,1095.5,23,13,3,None,f="n",style="temple",base=3,h=10,openhall=True)
    hallroom=shrine(b,893,1100,49,21,7,None,base=3,roof="hip")
    t.fill(-8,71,-8,8,71,5,WOOD)
    # Z3236 抱厦南檐与 Z3238 正殿北檐均在此范围。按上部木架
    # 既有柱线分段留门，避免在背屏两侧一刀撤掉两排中柱的下段。
    for left,right in ((-8,-5),(-3,3),(5,8)):
        t.fill(left,72,-8,right,77,-5,"air")
    for k in (-1,1):
        t.fill(k*5,72,-4,k*6,77,6,"air")
    _jue_north_bays(t)
    monastery_triad(hallroom,t)
    _jue_front(hallroom)
    _jue_terrace(hallroom)
    tower(b,893,1084,13,8,True)
    x,z=P(893,1084)
    t=house(b,893,1071,51,17,7,None,style="temple",up=True,base=2,porch=True,roof="gable")
    monastery_rear(t)
    _jue_octagon(b,x,z)
    lintel(b,x,76,z+13,"文殊亭")
    manjusri(b)
    # 殿、阁、楼以石台相接，亭前约二十六格。北面台阶错一层。
    for v in (*range(14,38),*range(-42,-13)):
        b.set(x-4,69,z+v,STONE)
        b.set(x+4,69,z+v,STONE)
        b.fill(x-3,69,z+v,x+3,69,z+v,PALE)
    for v,y,face in ((37,70,"south"),(38,71,"south"),(-42,70,"north")):
        b.fill(x-3,y,z+v,x+3,y,z+v,"stone_brick_stairs[facing="+face+"]")
    # 寺前石炉。
    x,z=P(893,1114)
    b.fill(x-2,69,z-2,x+2,69,z+2,"chiseled_stone_bricks")
    b.fill(x-1,70,z-1,x+1,71,z+1,"waxed_oxidized_cut_copper")
    b.set(x,72,z,"cauldron")
    for j in (-2,2):
        b.set(x+j,71,z,"waxed_oxidized_cut_copper_slab")


def _cx_frame(t, grid, lo, hi, e, shape, f="s"):
    # 样101-11的柱网包含六开间与单梢间。只借用木构的瓦作，梁架随实绘柱距。
    from timber import _Frame, _roof
    a,c=grid[0],grid[-1]
    # 奇数柱距时按局部正向多出半格。瓦作使用的坐标与本地开间、北折后开间同心。
    turned=f in ("e","w")
    side=getattr(t,"side",1)
    i=(a+c+(side<0 and not turned))//2
    j=(lo+hi+(f=="e"))//2
    x,z=t.pt(i,j)
    w,d=c-a+1,hi-lo+1
    t.fill(a-1,69,lo-1,c+1,69,hi+1,STONE)
    t.fill(a-1,70,lo-1,c+1,70,hi+1,PALE)
    t.fill(a,70,lo,c,70,hi,WOOD)
    for u in grid:
        t.fill(u,e-1,lo,u,e-1,hi,"dark_oak_log[axis=z]")
        for v in (lo,hi):
            t.put(u,71,v,PALE)
            t.fill(u,72,v,u,e-2,v,RED)
            t.put(u,e-2,v,INK)
    for v in (lo,hi):
        t.fill(a,e-1,v,c,e-1,v,"dark_oak_log[axis=x]")
    frame=_Frame(t.b,x,z,f)
    span,depth=(d,w) if turned else (w,d)
    if turned:
        cols=sorted((v-j)*(-1 if f=="e" else 1) for v in (lo,hi))
    else:
        cols=sorted(side*(u-i) for u in grid)
    _roof(frame,e,span,depth,2,"gable" if shape=="over" else shape,
          "gray","study",cols)
    if shape=="over":
        # 悬山把边瓦、博脊挑出山墙一格，墙身仍落在原柱线上。
        for u in (-((span-1)//2),span//2):
            for v in range(-((depth-1)//2)-2,depth//2+3):
                a0,c0=frame.pt(u,v)
                for y in range(e,e+depth//2+5):
                    m=t.b.get(a0,y,c0)
                    if m and ("deepslate" in m or "blackstone" in m):
                        frame.s(u+(1 if u>0 else -1),y,v,m)


def _cx_lights(t,a,c,j,across=False,head=75):
    # 窗下槛墙，心屉分道。首尾为柱心，绕开门心、转角的明柱。
    def line(s,y,h,b,material):
        if across:
            t.fill(j,y,s,j,h,b,material)
        else:
            t.fill(s,y,j,b,h,j,material)
    line(a+1,71,71,c-1,WOOD)
    line(a+1,72,head-1,c-1,"white_stained_glass")
    line(a+1,head,head,c-1,INK)
    if head>=77:
        line(a+1,head-2,head-2,c-1,"spruce_fence")
    for p in range(a+2,c-1,3):
        line(p,72,head-1,p,"spruce_fence")


def _cx_trim(t,u,j,kind,across=False,h=75,extra=0):
    # 飞罩下不落边柱。圆、八方、如意和石榴罩按内口改变上枋与裙板轮廓。
    def post(i,y,H,m):
        if across:
            t.fill(u,y,j+i,u,H,j+i,m)
        else:
            t.fill(u+i,y,j,u+i,H,j,m)
    for i in range(-3,4+extra):
        r=max(-i,i-extra,0)
        if r==3:
            x,z=t.pt(u,j+i) if across else t.pt(u+i,j)
            if t.b.get(x,73,z)==RED:
                continue  # 罩框抵实柱时不另落木边。
        drop={"飞":int(r==3),"圆":max(0,r-1),"八方":int(r>1),
              "如意":int(r in (1,3)),"石榴":(0,1,1,2)[r]}.get(kind,0)
        post(i,h-drop,h,INK)
        if kind=="飞":
            if r==2:
                post(i,h-1,h-1,"spruce_slab[type=top]")
            continue
        if r==3:
            post(i,71,h-1,"mangrove_planks")
        if r==2:
            if kind in ("八方","圆","石榴"):
                post(i,h-2,h-2,"spruce_slab[type=top]")
            if kind in ("圆","八方","栏杆","石榴"):
                post(i,71,71,"dark_oak_fence")
            if kind=="石榴":
                post(i,72,72,"dark_oak_fence")
            if kind=="碧纱":
                post(i,71,h-1,"lime_stained_glass")
                post(i,71,71,WOOD)
                post(i,74,74,INK)


class _CxSide(Room):
    def __init__(self,b,side):
        super().__init__(b,*P(775,1133.5),"s")
        self.side=side

    def pt(self,u,v):
        return self.x+self.side*u,self.z+v


def _cx_elbow(t):
    # 两向进深同为十三格，檐口另挑两格。沿内天沟与外角脊折转，
    # 两卷交接处撤去相对的山尖，保留两路檩、梁。转角瓦面为推拟。
    from timber import _rise2
    t.fill(44,77,-8,61,83,9,"air")
    for u in range(44,62):
        for v in range(-8,10):
            x,z=u-44,v+8
            # 距两条内檐的较大值，不能越过外檐起坡的高度。
            r=min(max(x,z),17-x,17-z)
            dy=_rise2(r,8,True)
            ridge=x==z and x>=9
            top=77+dy//2
            if top>77:
                t.put(u,top-1,v,"deepslate_tiles" if dy%2==0 else "deepslate_tile_slab[type=top]")
            if ridge:
                t.put(u,top,v,RIM)
                if dy%2:
                    t.put(u,top+1,v,"polished_deepslate_slab")
            else:
                t.put(u,top,v,"deepslate_tiles" if dy%2 else "deepslate_tile_slab")
            if top>=79 and (u in (46,53,59) or v in (-6,0,7) or x==z):
                along="x" if v in (-6,0,7) else "z"
                t.fill(u,77,v,u,top-2,v,f"dark_oak_log[axis={along}]")


def _cx_platform(t,grid):
    # 样093-10、089-9-3转述。十二间折廊，六间正面，沿角及外侧收至北折第二间。
    # 檐外单排方柱，梁内端搭套殿檐柱。两侧北端按图在敞厅旁边再挑约四尺。
    for a,j,c,k in ((21,8,63,11),(60,-22,63,7)):
        t.fill(a,69,j,c,69,k,PALE)
        t.fill(a,70,j,c,70,k,"air")
        t.fill(a,76,j,c,76,k,"dark_oak_slab[type=top]")
    t.fill(21,75,11,63,75,11,INK)
    t.fill(63,75,-22,63,75,11,INK)
    for u,j in [(u,11) for u in grid]+[(63,v) for v in (-19,-12,-6,1,7,11)]:
        t.put(u,70,j,PALE)
        t.fill(u,71,j,u,74,j,RED)
        if u!=63:
            t.fill(u,75,7,u,75,11,"dark_oak_log[axis=z]")
        else:
            t.fill(59,75,j,63,75,j,"dark_oak_log[axis=x]")
    t.fill(59,75,-22,63,75,-22,"dark_oak_log[axis=x]")
    # 台明的差数不足整格。两处门槛折成可步行的一阶。
    t.fill(28,69,12,33,69,12,"stone_brick_stairs[facing=north]")
    t.fill(29 if t.side>0 else 28,70,8,32,70,8,"stone_brick_stairs[facing=north]")
    facing="west" if t.side>0 else "east"
    t.fill(60,70,-22,60,70,-20,f"stone_brick_stairs[facing={facing}]")


def _cx_ceiling(t,a,c,j,k,y):
    # 图108只注地皮至顶格的高。网眼大小、纸色推拟，遇檩枋及坡瓦让出。
    for u in range(a,c+1):
        for v in range(j,k+1):
            x,z=t.pt(u,v)
            if t.b.get(x,y,z) not in (None,"air"):
                continue
            m="birch_planks"
            if u in (a,c) or (u-a)%4==0:
                m="stripped_spruce_log[axis=z]"
            elif v in (j,k) or (v-j)%4==0:
                m="stripped_spruce_log[axis=x]"
            t.put(u,y,v,m)


def _cx_east_turn(t):
    # 样101-11 东套殿向北折，内侧四尺浅廊留在西边，室净分界取 u=49。
    # 北折一间的小床在北缝西端。栏杆罩与床头同向，罩下通第二间东端方门。
    t.fill(49,71,-18,49,75,-7,WOOD)
    t.fill(49,76,-19,49,76,-6,"dark_oak_log[axis=z]")
    t.fill(50,71,-11,52,71,-10,INK)
    t.fill(50,72,-11,51,72,-10,"white_carpet")
    t.fill(52,75,-12,52,75,-6,INK)
    for j in (-10,-7):
        t.fill(52,71,j,52,74,j,RED)
        t.put(52,74,j+(-1 if j==-7 else 1),"spruce_slab[type=top]")
        v=j+(-1 if j==-10 else 1)
        t.put(52,72,v,"dark_oak_fence")
        t.put(52,73,v,"dark_oak_slab")
    # 南缝西侧飞罩，东侧板壁。西五间如意罩下向北通小床前。
    t.fill(52,71,-6,58,75,-6,WOOD)
    t.fill(52,75,-6,58,75,-6,INK)
    t.fill(49,75,-6,51,75,-6,INK)
    for u in (49,51):
        t.put(u,74,-6,"spruce_slab[type=top]")
    # 两室间的实线止于东端方门，靠门有一道南北向的落地罩。
    t.fill(49,71,-12,56,75,-12,WOOD)
    t.fill(49,71,-12,56,71,-12,INK)
    for u in (49,52,57):
        t.fill(u,71,-12,u,75,-12,RED)
    t.fill(49,75,-12,58,75,-12,INK)
    t.fill(57,75,-18,57,75,-13,INK)
    for j in (-18,-13):
        t.fill(57,71,j,57,74,j,"mangrove_planks")
        t.put(57,74,j+(1 if j==-18 else -1),"spruce_slab[type=top]")
    # 西缝供桌背后是实心围屏。两边各向桌前收一格，不在供桌上配设器物。
    for j in (-18,-13):
        t.fill(49,71,j,50,74,j,INK)
        t.fill(50,72,j,50,73,j,"birch_planks")
        t.put(50,75,j,"dark_oak_slab")
    t.fill(49,71,-17,49,75,-14,INK)
    t.fill(49,72,-17,49,74,-14,"mangrove_planks")
    t.fill(49,73,-16,49,74,-15,"birch_planks")
    for u in (50,51):
        for j in (-17,-14):
            t.put(u,71,j,"dark_oak_fence")
    t.fill(50,72,-17,51,72,-14,"dark_oak_slab")


def _cx_wing(t):
    # 道光三十年样101-11，表十四。六间各一丈合38.4格，柱心按整段38格等分后取整。
    # 东套殿按西一至西六，西套殿按东一至东六。两间北折共13格，外口同线。
    # 图108两叶各自校量，套殿前檐较主殿北退约一格。这里另取套殿局部原点。
    t.z+=2
    east=t.side>0
    grid=(21,27,34,40,46,53,59)
    _cx_frame(t,grid,-6,7,77,"juan")
    _cx_frame(t,(46,59),-19,-6,77,"juan","e" if east else "w")
    _cx_elbow(t)
    for u in (46,59):
        t.fill(u,71,-12,u,75,-12,RED)
        if u==59:
            t.fill(u,71,1,u,75,1,RED)
        t.fill(u,76,-19,u,76,7,"dark_oak_log[axis=z]")
        for lo,hi in ((-19,-12),(-12,-6)):
            _cx_lights(t,lo,hi,u,True)
    t.fill(46,76,-12,59,76,-12,"dark_oak_log[axis=x]")
    for a,c in zip(grid,grid[1:]):
        if a!=27:
            _cx_lights(t,a,c,7)
        else:
            for i in (a+1,c-1):
                t.fill(i,71,7,i,75,7,INK)
                t.put(i,73,7,"spruce_fence")
            t.fill(a+2,75,7,c-2,75,7,INK)
        if a<46:
            _cx_lights(t,a,c,-6)
    for lo,hi in ((-6,1),(1,7)):
        _cx_lights(t,lo,hi,59,True)
    t.fill(21,71,-5,21,75,6,"white_terracotta")
    if east:
        # 东套直段注高约九尺三寸。只覆西一至四间的连续中进深，不推至转角。
        _cx_ceiling(t,22,45,-3,4,77)
        # 表十五，前三间飞罩，一、三间各有座床。四间八方罩，五间如意，六间圆光高低床。
        for u in (24,30,37):
            _cx_trim(t,u,4,"飞",extra=int(u==30))
        for u in (24,37):
            t.fill(u-2,71,4,u+2,71,6,INK)
            t.fill(u-2,72,4,u+2,72,5,"yellow_carpet")
            t.fill(u-2,72,6,u+2,72,6,RED)
            for k in (-2,2):
                t.put(u+k,72,5,"dark_oak_slab")
        _cx_trim(t,27,-2,"落地",True)
        t.fill(27,71,2,27,75,6,"birch_planks")
        # 东套西四间。图示分段在前金柱缝，内窗与南檐窗不能合写。
        _cx_lights(t,40,46,4)
        for u in (40,46):
            t.fill(u,71,4,u,75,4,INK)
        _cx_trim(t,43,0,"八方")
        _cx_trim(t,49,4,"飞",extra=1)
        _cx_trim(t,49,-3,"如意",extra=1)
        t.fill(46,71,2,46,75,6,WOOD)
        _cx_trim(t,53,0,"方",True)
        _cx_trim(t,56,1,"圆")
        t.fill(54,71,4,58,71,6,INK)
        t.fill(54,72,4,58,72,5,"red_carpet")
        t.fill(54,72,6,58,72,6,RED)
        t.fill(57,71,-5,58,72,-2,INK)
        t.fill(57,73,-5,58,73,-2,"red_carpet")
        _cx_east_turn(t)
    else:
        # 东二间见带门槛窗，四间飞罩宝座床。两板墙各留双扇口，六间顺山安床。
        for u,k in zip((24,37,43),("落地","如意","飞")):
            _cx_trim(t,u,4,k)
        _cx_trim(t,27,0,"落地",True)
        # 西套殿东二间，图上带门槛窗在前金柱缝。门扇斜出，留靠东通道。
        _cx_lights(t,29,34,4)
        t.fill(30,75,4,33,75,4,INK)
        t.fill(28,75,4,29,75,4,INK)
        t.fill(30,71,5,30,74,5,WOOD)
        t.fill(30,72,5,30,73,5,"spruce_fence")
        t.fill(29,71,6,29,74,6,INK)
        t.fill(29,72,6,29,73,6,"spruce_fence")
        # 外门随内门东移一格，避开斜扇。东边借檐柱为门边。
        t.fill(28,71,7,28,74,7,"air")
        t.fill(32,71,7,32,74,7,WOOD)
        t.fill(32,72,7,33,74,7,"spruce_fence")
        t.couch(30,71,-5,"yellow")
        _cx_trim(t,34,0,"落地",True)
        t.fill(41,71,4,45,71,6,INK)
        t.fill(41,72,4,45,72,5,"orange_carpet")
        t.fill(41,72,6,45,72,6,RED)
        _cx_trim(t,46,0,"碧纱",True)
        for j in (-3,4):
            t.fill(47,71,j,52,75,j,WOOD)
            t.fill(49,71,j,50,74,j,"air")
            for u in (48,51):
                t.fill(u,71,j,u,74,j,INK)
                t.fill(u,72,j,u,73,j,"spruce_fence")
        _cx_trim(t,53,0,"飞",True)
        t.fill(57,71,-2,58,71,2,INK)
        t.fill(57,72,-2,57,72,2,"white_carpet")
        t.fill(58,72,-2,58,72,2,RED)
        _cx_trim(t,54,-6,"飞")
        # 西套北折二间。西面为顺着落地罩的座床，南缝西端隔断，其余两段栏杆罩。
        # 四个方点收在 u=57、55、51、49，中央通路留给垂虹榭。
        t.fill(49,71,-18,49,75,-7,WOOD)
        t.fill(49,76,-19,49,76,-6,"dark_oak_log[axis=z]")
        t.fill(57,71,-12,58,75,-12,WOOD)
        t.fill(49,75,-12,58,75,-12,INK)
        for a,c in ((49,51),(55,57)):
            t.fill(a,71,-12,c,71,-12,INK)
            t.fill(a,72,-12,c,72,-12,"dark_oak_fence")
            for u in (a,c):
                t.fill(u,71,-12,u,74,-12,RED)
            t.put(a+1,73,-12,"dark_oak_slab")
        t.fill(57,71,-18,58,71,-13,INK)
        t.fill(58,72,-18,58,72,-13,RED)
        t.fill(57,72,-17,57,72,-14,"yellow_carpet")
        for j in (-18,-13):
            t.fill(57,72,j,57,75,j,INK)
            t.put(56,74,j,"spruce_slab[type=top]")
            t.put(56,75,j,INK)
        t.fill(57,75,-18,57,75,-13,INK)
        t.fill(58,73,-16,58,73,-15,INK)
    t.fill(21,76,0,46,76,0,"dark_oak_log[axis=x]")
    # 东套第四间罩心留整枋，旧灯移到相邻梁下。
    for u in (24,40 if east else 43):
        t.put(u,75,0,"lantern[hanging=true]")
    # 图108北端一丈六尺宽，向院心收四尺，外檐与套殿山面取齐。
    _cx_frame(t,(49,59),-25,-19,77,"xie")
    for u in (49,59):
        last=-23 if u==59 else -20
        t.fill(u,71,-24,u,71,last,"dark_oak_fence")
        t.fill(u,72,-24,u,72,last,"spruce_slab")
        t.fill(u,75,-26,u,75,-25,"dark_oak_log[axis=z]")
        t.put(u,74,-24,"spruce_slab[type=top]")
    t.fill(52,69,-27,56,69,-27,STONE)
    t.fill(52,70,-27,56,70,-27,"stone_brick_stairs[facing=south]")
    t.fill(52,69,-28,56,69,-28,"stone_brick_stairs[facing=south]")
    t.fill(49,75,-25,59,75,-25,INK)
    lintel(t.b,t.x+t.side*54,75,t.z-25,"綺旭軒" if east else "垂虹榭",north=True)
    _cx_platform(t,grid)


def _cx_inner(t):
    # 前卷内檐题高一丈五尺八寸，脚面七十一，取十格。止于明次间枋内。
    _cx_ceiling(t,-12,12,-5,5,81)
    # 样101-11图108、表十五。前廊深六尺，隔断只在前进深，
    # 三道天然罩在前金柱缝。枝形按方块概括，未据此添花鸟题材。
    for u in (-12,-4,4,12):
        t.fill(u,71,7,u,77,9,WOOD)
        t.fill(u,73,7,u,75,9,"white_stained_glass")
        t.fill(u,73,8,u,75,8,"spruce_fence")
        t.fill(u,77,7,u,77,9,"dark_oak_log[axis=z]")
    for u in (-8,0,8):
        t.fill(u-3,77,6,u+3,77,6,INK)
        for i in (-1,1):
            x=u+3*i
            facing="west" if i<0 else "east"
            t.fill(x,74,6,x,76,6,"dark_oak_fence")
            t.put(x,73,6,f"dark_oak_stairs[half=top,facing={facing}]")
            t.put(x-i,75,6,"dark_oak_fence")
            t.put(x-i,76,6,"spruce_slab")
            t.put(x-2*i,76,6,f"dark_oak_stairs[half=top,facing={facing}]")
            t.put(x-2*i,75,6,"spruce_slab[type=top]")
    # 抱厦与前卷交界明间的四段。两边各收一正一折，扇心及收扇方式推拟。
    for i in (-1,1):
        for x,j in ((2*i,10),(3*i,9)):
            t.fill(x,71,j,x,72,j,"mangrove_planks")
            t.fill(x,73,j,x,75,j,"spruce_fence")
            t.put(x,76,j,INK)
        t.fill(2*i,76,10,3*i,76,10,INK)
        t.put(3*i,74,10,RED)
    t.fill(-1,76,10,1,76,10,"spruce_fence")
    # 前金柱缝西圆东栏，中柱缝西栏东飞。两次间外缝落柱，明间空出。
    _cx_trim(t,-16,6,"圆",h=77)
    for i in (-1,1):
        outer="east" if i>0 else "west"
        t.put(-16+2*i,71,6,f"dark_oak_stairs[facing={outer}]")
        t.put(-16+2*i,75,6,f"dark_oak_stairs[half=top,facing={outer}]")
        t.put(-16+i,76,6,"spruce_slab[type=top]")
    _cx_trim(t,16,6,"栏杆",h=77)
    for i in (-1,1):
        t.put(16+2*i,72,6,"spruce_slab")
        t.put(16+3*i,72,6,INK)
    _cx_trim(t,-16,-1,"栏杆",h=77)
    _cx_trim(t,16,-1,"飞",h=77)
    for i in (-1,1):
        x=12*i
        t.fill(x,71,-1,x,78,-1,RED)
        t.fill(x,78,-1,i*20,78,-1,"dark_oak_log[axis=x]")
        # 后进深，次间外缝槛窗。次间后金柱缝碧纱橱，两卷由此穿行。
        t.fill(x,71,-8,x,72,-2,WOOD)
        t.fill(x,73,-8,x,76,-2,"white_stained_glass")
        for j in (-7,-4):
            t.fill(x,73,j,x,76,j,"spruce_fence")
        t.fill(x,77,-8,x,77,-2,INK)
        for a in (8*i-3,8*i+3):
            t.fill(a,71,-9,a,72,-9,WOOD)
            t.fill(a,73,-9,a,76,-9,"lime_stained_glass")
            t.put(a,75,-9,INK)
        t.fill(8*i-2,76,-9,8*i+2,76,-9,"spruce_fence")
        t.fill(i*8-2,75,-9,i*8+2,75,-9,INK)
    # 西梢间后金柱缝是方窗木板隔断，方窗贴顺山床一侧。
    t.fill(-19,71,-9,-13,77,-9,WOOD)
    t.fill(-18,73,-9,-16,75,-9,"white_stained_glass")
    t.fill(-17,73,-9,-17,75,-9,"spruce_fence")
    t.fill(-18,74,-9,-16,74,-9,"spruce_fence")
    # 顺山床北靠板壁，前沿收在栏杆罩内，东梢的两床分列飞罩两侧。
    t.fill(-19,71,-8,-18,71,-2,INK)
    t.fill(-19,72,-8,-19,72,-2,RED)
    t.fill(-18,72,-8,-18,72,-2,"white_carpet")
    t.couch(16,71,-5,"red")
    t.fill(15,71,2,19,72,4,INK)
    t.fill(15,73,2,19,73,4,"green_carpet")
    t.fill(15,73,4,19,73,4,RED)
    # 后殿明间北缝图上另见短座床。收窄两侧围子，保留通后廊的夹道。
    t.fill(-1,71,-22,1,71,-21,INK)
    t.fill(-1,72,-21,1,72,-21,"yellow_carpet")
    t.fill(-1,72,-22,1,72,-22,RED)
    t.put(0,73,-22,INK)
    for i in (-1,1):
        t.put(i,73,-22,"dark_oak_slab")
    # 西梢间前金柱缝隔扇，保留内口通西抱厦。
    for x in (-19,-18,-14,-13):
        t.fill(x,71,-12,x,72,-12,INK)
        t.fill(x,73,-12,x,76,-12,"spruce_fence" if x in (-18,-14) else WOOD)
    t.fill(-17,76,-12,-15,76,-12,INK)


def _cx_rear_bays(s):
    # 表十五的四道隔断均属前进深。中进深明次相通，碧纱橱设在两次间外侧。
    for u in (4,12):
        s.fill(u,71,-12,u,78,-10,WOOD)
        s.fill(u,71,-12,u,77,-12,RED)
        s.fill(u,73,-11,u,75,-10,"white_stained_glass")
        s.fill(u,77,-12,u,78,-10,"dark_oak_log[axis=z]")
    # 中进深一丈六尺，图上西半八段。中口收两扇，开合与纱色推拟。
    s.fill(12,77,-22,12,78,-13,"dark_oak_log[axis=z]")
    for j in (-22,-21,-20,-16,-15,-14):
        s.fill(12,71,j,12,72,j,INK)
        s.fill(12,73,j,12,76,j,"lime_stained_glass")
        s.put(12,75,j,"spruce_fence" if j in (-21,-15) else WOOD)
    s.fill(12,71,-13,12,76,-13,WOOD)
    for j in (-20,-16):
        s.fill(13,71,j,13,72,j,INK)
        s.fill(13,73,j,13,76,j,"spruce_fence")
        s.put(13,75,j,WOOD)
        s.put(13,77,j,INK)
    s.fill(12,76,-19,12,76,-17,"dark_oak_fence")
    _cx_trim(s,8,-12,"栏杆" if s.side==1 else "石榴",h=77)
    _cx_trim(s,16,-12,"飞" if s.side==1 else "落地",h=77)
    if s.side==1:
        # 图108东叶，前金柱缝飞罩背后的八字围屏顺南缝，两翅斜向北。
        s.fill(13,71,-10,19,75,-10,INK)
        s.fill(14,72,-10,18,74,-10,"mangrove_planks")
        s.fill(15,73,-10,17,74,-10,"birch_planks")
        for u in (13,19):
            s.fill(u,71,-11,u,75,-11,INK)
            s.fill(u,72,-11,u,74,-11,"mangrove_planks")
    else:
        # 石榴罩在平面上朝南出弧。只折写凸出的上楣，留出两卷间穿行的口。
        s.fill(7,77,-11,9,77,-11,INK)
        for u in (7,9):
            s.put(u,76,-11,"spruce_slab[type=top]")
        s.put(8,77,-10,INK)
        s.put(8,76,-10,"dark_oak_fence")


def _cx_core(t):
    # 前卷三十尺折十九格，后卷廿八尺折十八格。后檐廊放开，两山抱厦各出五格。
    grid=(-20,-12,-4,4,12,20)
    _cx_frame(t,grid,-27,-9,80,"over")
    _cx_frame(t,grid,-9,10,80,"gable")
    for side in (-1,1):
        s=_CxSide(t.b,side)
        _cx_frame(s,(20,25),-22,-14,78,"over","e" if side==1 else "w")
        _cx_lights(s,-22,-14,25,True,76)
        for j in (-22,-14):
            _cx_lights(s,20,25,j,False,76)
        for lo,hi in ((-26,-23),(-21,-15),(-13,-10),(-8,9)):
            s.fill(20,71,lo,20,78,hi,"white_terracotta")
        s.fill(20,71,-19,20,75,-17,"air")
        s.fill(20,76,-20,20,76,-16,INK)
        s.fill(20,71,-26,20,77,-24,"air")
        _cx_rear_bays(s)
    for u in grid:
        for j in (-23,6):
            t.fill(u,71,j,u,78,j,RED)
        t.fill(u,78,-27,u,78,10,"dark_oak_log[axis=z]")
    for a,c in zip(grid,grid[1:]):
        for j in (-23,-9,10):
            middle=(a+c)//2
            if (j==-9 and abs(middle)==8) or (j!=-9 and middle==0):
                for i in (-1,1):
                    t.fill(middle+3*i,71,j,middle+3*i,76,j,INK)
                t.fill(a+1,77,j,c-1,78,j,INK)
            else:
                _cx_lights(t,a,c,j,head=78)
    # 北入口沿敞廊进明间，南后两卷在次间相通。
    for side in (-1,1):
        t.fill(4*side,71,-27,19*side,71,-27,"dark_oak_fence")
        _cx_trim(t,8*side,-9,"落地",h=77)
    _cx_trim(t,0,-12,"落地",h=77)
    t.couch(0,71,-13,"yellow")
    t.fill(-2,72,-13,2,72,-13,"yellow_carpet")
    t.fill(-2,72,-11,2,72,-11,RED)
    # 罩下以三面围子和靠背分出座床，坐面前沿不挡两侧过道。
    for side in (-1,1):
        t.fill(2*side,72,-12,2*side,72,-11,INK)
        t.put(2*side,73,-11,"dark_oak_slab")
    t.fill(-1,73,-11,1,73,-11,RED)
    t.fill(-3,69,-29,3,69,-29,STONE)
    t.fill(-3,70,-29,3,70,-29,"stone_brick_stairs[facing=south]")
    t.fill(-3,69,-30,3,69,-30,"stone_brick_stairs[facing=south]")
    # 三间南抱厦，进深二丈，明间登阶。入廊由天然罩下通明间。
    _cx_frame(t,(-12,-4,4,12),10,23,79,"xie")
    t.fill(-3,69,25,3,69,25,STONE)
    t.fill(-3,70,25,3,70,25,"stone_brick_stairs[facing=north]")
    t.fill(-3,69,26,3,69,26,"stone_brick_stairs[facing=north]")
    t.fill(-12,77,23,12,77,23,INK)
    lintel(t.b,t.x,77,t.z+23,"澄心堂")
    for side in (-1,1):
        t.fill(12*side,71,11,12*side,71,22,"dark_oak_fence")
        t.fill(5*side,71,23,11*side,71,23,"dark_oak_fence")
        t.fill(11*side,71,13,11*side,71,20,"spruce_slab")
        t.fill(12*side,71,16,12*side,77,16,RED)
        t.fill(4*side,77,23,4*side,77,24,"dark_oak_log[axis=z]")
        t.fill(12*side,77,23,12*side,77,24,"dark_oak_log[axis=z]")
        t.fill(12*side,77,10,12*side,77,22,"dark_oak_log[axis=z]")
        for i in (3,5,11):
            t.put(i*side,76,23,"spruce_slab[type=top]")
        for j in (11,15,17,22):
            t.put(side*12,76,j,"spruce_slab[type=top]")
        t.put(4*side,76,24,"lantern[hanging=true]")
        for j in (-18,0):
            t.fill(4*side,78,j,12*side,78,j,"dark_oak_log[axis=x]")
            t.put(8*side,77,j,"lantern[hanging=true]")


def _cx_service(b,side):
    # 样099-1北院，西值房、东库房。五间南北列，相向开门。
    east=side>0
    t=house(b,775+side*16,1115,31,13,5,None,f="w" if east else "e",
            h=7,style="service",roof="juan")
    for i in (-9,9):
        t.fill(i,70,-5,i,74,-2,WOOD)
        t.fill(i,70,2,i,74,5,WOOD)
        t.fill(i,74,-1,i,74,1,INK)
    if east:
        for i in (-12,-6,6,12):
            # 离地货架和木箱，中央留出搬运通道。
            for u in (i-2,i+2):
                t.fill(u,70,-5,u,74,-4,INK)
            for y in (70,73):
                t.fill(i-1,y,-5,i+1,y,-4,"spruce_slab[type=top]")
            for u in (i-1,i+1):
                t.fill(u,71,-5,u,72,-4,"barrel[facing=up]")
            t.fill(i-1,70,3,i+1,70,4,WOOD)
            t.fill(i-1,71,3,i+1,71,4,"barrel[facing=up]")
        t.fill(-2,70,-6,2,74,-6,"spruce_planks")
    else:
        for i in (-6,6):
            t.fill(i-2,70,2,i+2,70,2,"dark_oak_slab[type=top]")
            t.put(i-1,71,2,"lantern")
            t.put(i+1,71,2,"brown_carpet")
            t.seat(i,70,1)
            t.fill(i-2,70,-5,i+2,71,-4,INK)
            t.fill(i-1,71,-4,i+1,71,-4,"spruce_trapdoor[half=bottom]")
        t.couch(-12,70,-4,"gray")
        t.fill(11,70,-5,13,70,-4,STONE)
        t.put(12,71,-4,"cauldron")


def _cx_bridge(b):
    # 样099-1的五段，西向东两个斜段北折。样086-4东段微南收，
    # 故仅取折意，保原桩、桥心与两岸。每段折两格，过板留出旧路。
    x,z=P(803,1135)
    # 西岸斜径的圆端原越过岸边三块，停在桥面下。只移除本段铺路外挑。
    for dx,dz in ((-11,0),(-10,0),(-11,1)):
        if b.get(x+dx,68,z+dz) in (STONE,"andesite"):
            b.blocks.pop((x+dx,68,z+dz))
    b.water(x-11,z+4,x+11,z-4)
    # 总装按低桥面自动生岸。按原岸逐排还水，原岸尖仍保留，勿以斜桥挤窄水道。
    for v,a,c in [(-7,7,9),(-6,5,8),(-5,-5,-1),(5,-5,-3),(5,-1,-1),(6,-11,-5),(7,-12,-7)]:
        b.water(x+a,z+v,x+c,z+v)
    # 两折靠外的栏板与踏板已挑到主水面之外。消除桥板 Y69 下的土条。
    # 只还原原水，原有两端桩脚、斜岸及第 856 线的落脚高度均不移动。
    b.water(x-11,z+5,x-7,z+5)
    b.water(x+7,z-5,x+8,z-5)
    # 样099-1，西端北岸贴近引板后退，未见与桥并行伸出的细堤。
    # 压低一格过渡石岸，西桥肩两格仍在原位，完全避开梁与桩。
    b.water(x-11,z-5,x-7,z-5)
    b.land(x-13,z-6,x-13,z-6,66)
    b.land(x-13,z-5,x-12,z-5,67)
    for v,a,c in [(-4,-13,-12),(5,7,7)]:
        b.land(x+a,z+v,x+c,z+v)
    for side in (-1,1):
        end=x+side*16
        b.land(end-1,z-4,end+1,z+4)
    for u in (-16,-14,0,14,16):
        for r in (-3,3):
            b.fill(x+u,61,z+r,x+u,68,z+r,RED if abs(u)==16 else "stripped_spruce_log")
        b.fill(x+u,68,z-3,x+u,68,z+3,"stripped_spruce_log[axis=z]")
    # 折榫处加一格外角，让踏板和栏板逐格咬住。
    def shift(u):
        return (1 if u<0 else -1)*min(2,max(0,(abs(u)-4)//2))
    for u in range(-16,17):
        a=x+u
        c=z+shift(u)
        end=abs(u)==16
        level=68 if end else 69
        b.fill(a,level,c-3,a,level,c+3,WOOD)
        if abs(u)==15:
            b.fill(a,69,c-2,a,69,c+2,"spruce_stairs[facing="+("west]" if u>0 else "east]"))
        if abs(u) in (16,8,4,0):
            b.fill(a,level,c-3,a,level,c+3,"stripped_spruce_log[axis=z]")
        for r in (-1,1):
            edge=c+r*3
            if abs(u) in (16,14,8,4,0):
                b.fill(a,level+1,edge,a,71,edge,RED)
                b.set(a,72,edge,"dark_oak_slab")
            else:
                b.set(a,70,edge,"mangrove_fence")
            if abs(u)>=13:
                b.set(a,71,edge,"dark_oak_slab" if abs(u) in (13,15) else RED)
            if abs(u)<16 and shift(u-r)!=shift(u):
                b.set(a,69,edge+r,WOOD)
                b.set(a,70,edge+r,"mangrove_fence")
    for side in (-1,1):
        end=x+side*16
        c=z-side*2
        for u in range(1,5):
            a=end+side*u
            b.fill(a,68,c-2,a,68,c+2,"andesite")
            for r in (-3,3):
                b.set(a,68,c+r,STONE)
                if u<3:b.set(a,69,c+r,PALE)
                if u==1:b.set(a,70,c+r,"smooth_stone_slab")
        # 两端接到原斜路，保留登记点与现行步线。
        b.fill(end+side*3,68,c,end+side*4,68,z,"andesite")


def _zhanqing(b):
    # 东北小岛三间敞厅，步道沿东梢入，西梢坐望南湖。按敞厅处理而不设隔间。
    t=house(b,835,1061,19,11,3,None,openhall=True,roof="juan")
    for side in (-1,1):
        for j in (-5,5):
            t.fill(4*side,71,j,8*side,71,j,"spruce_slab")
            t.fill(3*side,74,j,9*side,74,j,"dark_oak_log[axis=x]")
            t.put(4*side,73,j,"spruce_slab[type=top]")
            t.put(8*side,73,j,"spruce_slab[type=top]")
        t.fill(9*side,74,-4,9*side,74,4,"dark_oak_log[axis=z]")
    t.fill(-9,71,-4,-9,71,4,"spruce_slab")
    t.fill(-8,70,-4,-8,70,4,"spruce_slab")
    t.fill(-7,70,4,-4,70,4,"spruce_slab")
    t.fill(9,70,-2,9,72,2,"air")
    t.fill(11,69,-2,11,69,2,"stone_brick_stairs[facing=west]")
    # 三间敞厅，南北明间与东梢三面通透。内收小梁接柱，避免横槛截断踏跺。
    for side in (-1,1):
        for col in (-3,3):
            t.fill(col,74,side*4,col,74,side*5,RED)
            t.put(col,73,side*4,"dark_oak_slab[type=top]")
            t.fill(col,75,side*4,col,75,side*5,GREEN)
        t.fill(-2,74,side*5,2,74,side*5,"dark_oak_log[axis=x]")
        t.fill(-2,68,side*8,2,68,side*9,STONE)
        t.fill(-1,68,side*8,1,68,side*9,"andesite")
        for col in (-3,3):
            t.put(col,69,side*7,PALE)
            t.put(col,70,side*7,"smooth_stone_slab")


def framed_way(b,x,y,z):
    # 间宽三格，两侧另立门柱，整枋上承原有柱头。
    for a in (x-2,x+2):
        b.set(a,y,z,PALE)
        b.fill(a,y+1,z,a,y+3,z,RED)
    b.fill(x-2,y+4,z,x+2,y+4,z,"dark_oak_log[axis=x]")


def yunyi_spur165(A,low,ox=0,oz=0):
    """南湖北岸。贴纸与改准底分期不明，保留两卷及原亭，在总坡面上收山脚。"""
    from blockstates import sid
    edits={}
    def put(x,y,z,after,was="air"):
        p=(x,y,z)
        assert p not in edits,p
        edits[p]=(sid(was),sid(after))

    # 展品三、样097-2，方框夹在两座小山间。北脊留凹，接原过岭路的南沿。
    # 顺两层高差做露石及短折，非测得的石阶级数。旧路 x2843.. 仍用原半格。
    vegetated={(2843,2916),(2840,2919)}
    def slope(x,z,base,cap=None):
        put(x,68,z,("dirt" if base=="grass_block" else "tuff"),"grass_block")
        put(x,69,z,base,"grass" if (x,z) in vegetated else "air")
        if cap:put(x,70,z,cap)
    for z,l,r in ((2912,2835,2839),(2913,2836,2842),(2914,2835,2845),
                  (2915,2834,2846),(2916,2836,2845),(2917,2835,2844),
                  (2918,2834,2843),(2919,2838,2841),(2920,2841,2841)):
        for x in range(l,r+1):
            if z in (2914,2915) and 2842<=x<=2844:
                slope(x,z,"andesite","andesite_slab")
            elif (x,z) in ((2845,2914),(2845,2915),(2844,2916)):
                slope(x,z,"tuff","stone_slab")
            elif (z==2915 and x==2841) or (2916<=z<=2918 and 2840<=x<=2842):
                slope(x,z,"andesite" if (x+z)%3 else "stone")
            elif (x,z) in ((2838,2912),(2839,2912),(2840,2913),(2841,2913),
                           (2837,2913),(2838,2913),(2839,2913),(2838,2914)):
                slope(x,z,"tuff","andesite" if z==2912 else "stone_slab")
            else:
                slope(x,z,"grass_block")
    for z,xs in ((2919,(2842,2843,2844)),(2920,(2842,2843,2844,2845)),
                 (2921,(2843,2844))):
        for x in xs:
            put(x,68,z,"andesite","grass_block")
            put(x,69,z,"andesite_slab" if x!=2845 else "stone_slab")
    # 南山贴亭西。打散原南北一线的硬折脚，仍留 x2835、2836 两格绕台。
    for z in range(2936,2947):
        if z in (2939,2940,2944):
            slope(2833,z,"tuff","stone_slab")
        elif z in (2937,2938,2941,2945):
            slope(2833,z,"grass_block")
        else:
            put(2833,68,z,"tuff","grass_block")
            put(2833,69,z,"andesite_slab")
        if z in (2938,2939,2944,2945):
            put(2834,68,z,"stone","grass_block")
            put(2834,69,z,"stone_slab")
    # 北阶西端原压草，东端落地缺一块。保留两组原阶朝向，不移旧线。
    put(2843,68,2928,"stone_bricks","grass_block")
    put(2845,68,2927,"stone_bricks","grass_block")

    # 展品三小方框内有退线。沿用四角柱、十字梁和攒尖轮廓，内枋和坐板为木作推拟。
    def timber(u,y,v,block):
        put(2844+u,y,2936+v,block)
    for s in (-1,1):
        for i in (-3,-2,-1,1,2,3):
            timber(5*s,70,i,"spruce_slab")
            timber(i,75,4*s,"dark_oak_log[axis=x]")
            timber(4*s,75,i,"dark_oak_log[axis=z]")
        for t in (-1,1):
            a,b=4*s,4*t
            timber(a,75,b,"dark_prismarine")
            for u,v in ((6*s,5*t),(5*s,6*t)):
                timber(u,74,v,"dark_oak_planks")
            for u,v in ((5*s,5*t),(5*s,b),(a,5*t)):
                timber(u,75,v,"dark_oak_planks")
            timber(5*s,74,5*t,"dark_prismarine")
            # 内枋接角梁，再抵上层檩木。上枋顺屋坡退入，不以斜角相碰代替承托。
            timber(3*s,76,b,"dark_oak_planks")
            timber(a,76,3*t,"dark_oak_planks")
            timber(3*s,76,3*t,"dark_prismarine")
            timber(2*s,77,3*t,"dark_oak_planks")
            timber(3*s,77,2*t,"dark_oak_planks")
            timber(2*s,77,2*t,"dark_prismarine")
            timber(s,78,2*t,"dark_oak_planks")
            timber(2*s,78,t,"dark_oak_planks")
            timber(s,78,t,"dark_prismarine")
            # 利用原柱头两枚倒置挑木的连续上半面，四翼各用二整二半承住外角。
            timber(7*s,75,7*t,"dark_oak_planks")
            timber(7*s,75,8*t,"dark_oak_slab[type=top]")
            timber(8*s,75,7*t,"dark_oak_slab[type=top]")
            timber(8*s,75,8*t,"dark_oak_planks")
        timber(s,79,0,"dark_oak_log[axis=x]")
        timber(0,79,s,"dark_oak_log[axis=z]")
        for i in (-1,0,1):
            timber(i,77,2*s,"dark_oak_log[axis=x]")
            timber(2*s,77,i,"dark_oak_log[axis=z]")
    timber(0,79,0,"dark_prismarine")
    pending=[]
    for (x,y,z),(prior,value) in edits.items():
        p=(z-oz,y-low,x-ox)
        if A[p]==value:continue
        if A[p]!=prior:raise ValueError(("云漪馆亭坡",x,y,z,int(A[p]),prior))
        pending.append((p,value))
    for p,value in pending:A[p]=value
    return len(pending)


def _yunyi(b):
    # 资料570 p186 北岸五间两卷。两卷共一石台，不从“馆”字推定书库。
    # 山墙色带参同页复原画，进深、槛窗及收扇方式为推拟。
    house(b,788,1011,37,11,5,None,roof="juan")
    house(b,788,1014,37,11,5,None,roof="juan",openhall=True)
    t=Room(b,*P(788,1012.5),"s")
    cols=(-18,-11,-4,4,11,18)
    # 南、北卷柱缝相承。撤内踏步和重栏，中三间通透，保留梢间隔扇。
    t.fill(-17,69,-2,17,69,0,STONE)
    # 交接处两排内柱之间只过短梁，撤掉两单屋叠合产生的第三排外檐柱。
    for i in cols[1:-1]:
        t.fill(i,70,-1,i,74,-1,"air")
        t.fill(i,76,-3,i,76,1,"dark_oak_log[axis=z]")
    for a,c in zip(cols,cols[1:]):
        t.fill(a+1,70,1,c-1,70,1,"air")
        if a>=-11 and c<=11:
            t.fill(a+1,70,-3,c-1,74,-3,"air")
            for u in (a+1,c-1):
                t.put(u,74,-3,"dark_oak_stairs[half=top,facing="+("west" if u==a+1 else "east")+"]")
    for side in (-1,1):
        u=side*18
        # 两卷间空隙封山，山脚一线不断。前卷山墙至内檐止。
        for v in (-2,0,*range(2,10)):
            t.put(u,70,v,STONE)
            t.fill(u,71,v,u,74,v,"white_terracotta")
        t.put(u,75,-2,INK)
        t.put(u,70,10,"air")
        for v in (-7,6):
            t.fill(u,71,v,u,74,v,"dark_oak_log")
        # 临湖前檐留两格深，明间收扇朝南，外柱列与南台阶之间不设门。
        for d in (4,11,18):
            t.put(side*d,70,9,PALE)
            t.fill(side*d,71,9,side*d,74,9,RED)
        t.fill(3*side,70,9,3*side,73,9,"spruce_trapdoor[open=true,facing="+("west" if side>0 else "east")+"]")
        t.fill(3*side,70,8,3*side,73,8,"spruce_trapdoor[open=true,facing="+("west" if side>0 else "east")+"]")
        t.put(3*side,74,9,INK)
        # 梢间合扇，次间推开望湖。次间降低半格露出湖际。
        for start in (5,12):
            for j in range(6):
                p=(start+j)*side
                t.put(p,70,9,STONE)
                t.put(p,71,9,"spruce_slab" if start==5 and 0<j<5 else WOOD)
                t.put(p,74,9,"dark_oak_fence")
                if j in (0,5):
                    t.fill(p,72,9,p,73,9,"mangrove_fence")
                elif start==12:
                    t.fill(p,72,9,p,73,9,"white_stained_glass_pane")
                else:
                    t.put(p,73,9,"spruce_trapdoor[half=top,open=false]")
        # 座凳只取靠山短段，留出次间至前檐视线，不定主人或坐次。
        for v in range(3,8):
            t.put(side*17,70,v,"spruce_stairs[facing="+("east" if side>0 else "west")+"]")
        for u in range(13,17):
            t.put(side*u,70,-9,"spruce_stairs[facing=north]")
    t.fill(-2,74,9,2,74,9,"dark_oak_fence")


def _cx_auxiliary(b,x,z,front="s",bays=3,*,sill=69,through=False):
    # 岸边小屋。用四格作一间，以独立柱缝表现双间，开门不占中柱。
    a=2*bays
    t=Room(b,x,z,front)
    hall(b,x,sill,z,2*a+1,7,bays=bays,h=6,base=1,style="service",
         facing=front,roof="gable",overhang=1,interior=False)
    axis="z" if t.k%2 else "x"
    for j in (-1,1):
        v=3*j
        t.fill(-a,sill+1,v,a,sill+4,v,"air")
        t.fill(-a,sill+5,v,a,sill+5,v,f"dark_oak_log[axis={axis}]")
        t.fill(-a,sill,v+j,a,sill,v+j,PALE)
        t.fill(-a+1,sill,v+2*j,a-1,sill,v+2*j,"air")
        for u in range(-a,a+1,4):
            t.put(u,sill+1,v,PALE)
            t.fill(u,sill+2,v,u,sill+4,v,"stripped_spruce_log")
        for u in range(2-a,a,4):
            if u==(2 if bays==2 else 0) and (j==1 or through):
                t.fill(u-1,sill+4,v,u+1,sill+4,v,INK)
                direction=DIR[(t.k+2 if j==1 else t.k)%4]
                t.fill(u-1,sill,v+2*j,u+1,sill,v+2*j,
                       "stone_brick_stairs[facing="+direction+"]")
            else:
                t.fill(u-1,sill+1,v,u+1,sill+1,v,STONE)
                t.fill(u-1,sill+2,v,u+1,sill+4,v,"white_terracotta")
                if j==1 or abs(u)==4:
                    t.fill(u-1,sill+2,v,u+1,sill+3,v,"white_stained_glass_pane")
                    t.fill(u,sill+2,v,u,sill+3,v,WOOD)
                    t.fill(u-1,sill+4,v,u+1,sill+4,v,INK)
    for u in range(-a,a+1,4):
        t.fill(u,sill+5,-3,u,sill+5,3,
               "dark_oak_log[axis="+("x]" if axis=="z" else "z]"))
    # 柱间用小木作表现，不据此断定用途。
    t.fill(-a+1,sill+1,-2,-a+3,sill+1,-2,"spruce_slab[type=top]")
    t.fill(0,sill+5,-2,0,sill+5,2,INK)
    t.put(0,sill+4,0,"lantern[hanging=true]")


def _cx_west_spur155(b):
    # 展品3西二间北线西伸至山，样099-1红笔也抵山。南侧弧笔作坡，不叠墙。
    wall(b,2766,69,3208,2771,3208,height=3,color="white")
    # 山口先放露石，随后由旧土坡包住石根，三列阶面不变。
    for x,z,y,h in ((2804,3216,70,70),(2804,3217,71,71),(2805,3217,71,71),
                    (2804,3218,71,72),(2805,3218,71,73),(2806,3218,71,71),
                    (2805,3219,71,72),(2806,3219,71,72),(2804,3221,72,72),
                    (2805,3221,72,72),(2804,3222,71,71),(2800,3217,71,71),
                    (2800,3218,71,71)):
        if h>y:
            b.fill(x,y,z,x,h-1,z,"tuff")
        b.set(x,h,z,"andesite" if (x+z)%3 else "stone")


def chengxin_foot155(A,low,ox=0,oz=0):
    """地形落定后接西山短脊，避免把天然土坡计入建筑占地。"""
    from blockstates import sid, NAME
    rows={}
    def put(x,y,z,m):
        rows[x,y,z]=sid(m)
    def column(x,y,z,h,m):
        for level in range(y,h+1):
            put(x,level,z,m)
    # 北端露石收住墙头，坡腹西折入旧山，东留檐下空隙。高度与石纹推拟。
    ribs=((3204,2763,1,1),(3205,2763,2,2),(3206,2762,3,3),(3207,2762,3,4),
          (3208,2762,3,4),(3209,2762,3,4),(3210,2762,4,4),(3211,2761,5,4),
          (3212,2761,5,3),(3213,2761,4,3),(3214,2760,4,3),(3215,2760,4,3),
          (3216,2759,4,3),(3217,2758,4,2),(3218,2758,4,2),(3219,2757,4,2),
          (3220,2757,4,2),(3221,2756,4,2),(3222,2756,4,1),(3223,2756,4,1))
    for z,c,r,h in ribs:
        for x in range(c-r,c+r+1):
            n=abs(x-c)
            top=68+max(1,h-(h*n)//(r+1))
            if z==3211 and x==2762:top=71
            rock=(x>=2764 and z<=3211) or (z<3208 and n>=r-1) or (
                x<=c-2 and 3213<=z<=3216 and (x+z)%4)
            column(x,68,z,top-1,"dirt")
            if rock and top>69:
                put(x,top-1,z,"tuff")
            put(x,top,z,("andesite" if (x+2*z)%5<2 else "tuff") if rock else "grass_block")
    for x,z,h in ((2765,3207,71),(2765,3208,72),(2764,3208,72),(2765,3209,70),
                  (2764,3209,71),(2765,3210,71),(2766,3210,70),(2767,3210,69)):
        column(x,68,z,h-1,"tuff")
        put(x,h,z,"andesite" if (x+z)%3 else "stone")
    # 西房外侧石隙，依次借坡脚、岩肩登顶。仅作散踏，不另辟穿山门。
    for x,h in ((2767,69),(2765,70),(2763,71),(2761,72)):
        put(x-1,h,3211,"tuff" if x!=2763 else "andesite")
        put(x,h,3211,"andesite_slab[type=bottom]")
    # 合并前逐格核底，禁止覆盖后加道路、树干、水体、石脚等。
    edits=[]
    plants={"air","grass","fern","white_tulip","dandelion","blue_orchid",
            "oxeye_daisy","lily_of_the_valley","poppy","red_tulip","azure_bluet"}
    for (x,y,z),v in rows.items():
        p=(z-oz,y-low,x-ox)
        old=int(A[p])
        if old==v:
            continue
        name=NAME[old]
        if not ((y<=69 and name in ("grass_block","dirt")) or (y>68 and name in plants)):
            raise ValueError(("澄心堂西北山脚底色改变",x,y,z,name))
        edits.append((p,v))
    for p,v in edits:
        A[p]=v
    return len(edits)


def _cx_lakeside_rows(b):
    # 588 图版3、样099-1、样086-4。北岸小屋在五间值房和库房之外。
    # 西二东三，各贴山的湖面一侧。用分台和转折墙表现斜列，不在山脊挖通道。
    _cx_auxiliary(b,2776,3211,"s",2,through=True)
    _cx_auxiliary(b,2796,3206,"s",3,through=True)
    wall(b,2781,69,3208,2789,3208,height=3,color="white")
    _cx_west_spur155(b)
    # 西山口旧石在 x2804 以东。沿原坡脊的低鞍搭石，西北两屋可从南院登坡折入。
    for u in range(2787,2811):
        for v in range(3213,3234):
            if 2801<=u<=2803:continue
            high=3.85-hypot((u-2802)*.25,(v-3220)*.49)
            high=max(high,2.8-hypot((u-2796)*.23,(v-3228)*.43))
            h=int(min(high,0.52*(v-3212),0.59*(3234-v))+.15*sin(u+v))
            if h<1:continue
            b.fill(u,68,v,u,67+h,v,"dirt")
            b.set(u,68+h,v,"grass_block")
    for v in range(3213,3234):
        h=min(3,(v-3213)//2,(3233-v)//3)
        b.fill(2801,68,v,2803,68+h,v,"andesite" if v%3 else "tuff")
        if v in (3214,3216,3218,3225,3228,3231):
            b.fill(2801,69+h,v,2803,69+h,v,
                   "stone_brick_stairs[facing="+("south]" if v<3220 else "north]"))
    # 东山的坡脊按房后原起伏收根，台阶仅落在踏步之下。
    def knoll(x,z,rx,rz,h):
        for u in range(x-rx-4,x+rx+5):
            for v in range(z-rz-4,z+rz+5):
                dist=hypot(max(0,abs(u-x)-rx),max(0,abs(v-z)-rz))
                high=h-int(dist*.83+((u+2*v)%5)*.085)
                if high<=68:continue
                b.fill(u,68,v,u,high-1,v,"dirt")
                b.set(u,high,v,"grass_block" if (u+v)%11 else "tuff")
    knoll(2934,3231,7,4,71)
    knoll(2954,3246,4,5,70)
    knoll(2964,3269,4,5,70)
    # 山脊由两屋内侧弯下，东房开向湖畔。第三座取改准底南头一框，不叠加早图单屋。
    _cx_auxiliary(b,2934,3231,"s",sill=72,through=True)
    _cx_auxiliary(b,2954,3246,"e",2,sill=71,through=True)
    _cx_auxiliary(b,2964,3269,"e",2,sill=71,through=True)
    # 逐级对接南坡与北侧山径，不削肩石。
    for x in (2933,2934,2935):
        for z,top in ((3236,72),(3237,71),(3238,70),(3239,69)):
            b.fill(x,68,z,x,top-1,z,STONE)
            b.set(x,top,z,"stone_brick_stairs[facing=north]")
        for z,top in ((3226,72),(3225,71),(3224,70),(3223,69)):
            b.fill(x,68,z,x,top-1,z,STONE)
            b.set(x,top,z,"stone_brick_stairs[facing=south]")
    for x,z in ((2954,3244),(2964,3267)):
        for sgn in (1,-1):
            for k in (5,6,7):
                u=x+k*sgn
                v=72-(k-4)
                b.fill(u,68,z-1,u,v-1,z+1,STONE)
                b.fill(u,v,z-1,u,v,z+1,
                       "stone_brick_stairs[facing="+("west]" if sgn>0 else "east]"))
    # 卷首原有的东山会被小屋投影自动压低。沿图中山腹接回弧脊，峰不过原高75。
    for x in range(2918,2961):
        for z in range(3236,3301):
            high=max(7.55-hypot((x-2943+.34*(z-3275))*.49,(z-3275)*.32),
                     5.48-hypot((x-2943-.22*(z-3256))*.49,(z-3256)*.24),
                     4.68-hypot((x-2934+.34*(z-3288))*.42,(z-3288)*.34))
            # 门外留山肩，东口下阶处随两间房退根。
            h=int(min(high+.22*sin(x*.9+z*.4),.82*(2956-x),.82*(z-3241),.7*(3300-z)))
            if z<=3253:h=min(h,max(0,2945-x))
            if z in (3260,3261):continue
            if h>0:
                b.fill(x,68,z,x,67+h,z,"dirt")
                b.set(x,68+h,z,"grass_block" if (x+z)%16 else "tuff")
    # 两个高差不等的山口。北面沿屋后回转，南面经两石之间的鞍部。
    b.fill(2935,68,3222,2943,68,3222,"andesite")
    b.fill(2943,68,3223,2943,68,3226,"andesite")
    b.fill(2943,68,3226,2945,68,3226,"andesite")
    b.fill(2943,69,3224,2944,70,3226,"air")
    b.fill(2943,67,3222,2943,67,3224,"tuff")
    b.fill(2962,68,3253,2962,68,3259,"andesite")
    b.fill(2962,68,3259,2972,68,3259,"andesite")
    b.fill(2972,68,3259,2972,68,3267,"andesite")
    for u in range(2927,2955):
        high=min(4,(u-2926)//3,(2955-u)//2)
        for v in (3260,3261):
            b.fill(u,68,v,u,high+68,v,"andesite" if (u+v)%3 else "tuff")
            if (u-2926)%3==2 and u<2938:
                b.set(u,high+69,v,"stone_brick_stairs[facing=east]")
            elif (2955-u)%2==1 and u>2947:
                b.set(u,high+69,v,"stone_brick_stairs[facing=west]")
    # 旧图两列屋之间有一处横石，原主径从其间经过，东西分峰留通口。
    for x,z,n in ((2833,3264,3),(2837,3265,5),(2840,3266,2),
                  (2850,3263,3),(2853,3264,5),(2857,3264,2)):
        for a in range(-2,3):
            for c in range(-1,2):
                h=n-abs(a)-abs(c)+(x+a+c)%2
                if h>0:
                    b.fill(x+a,69,z+c,x+a,68+h,z+c,
                           ("tuff","andesite","mossy_cobblestone")[(x+a+3*c)%3])
    # 山口显露的两处天然石，窄长一列不当围墙。
    for x,z,h in ((2949,3255,5),(2952,3257,4),(2955,3258,3),
                  (2945,3285,4),(2949,3284,5),(2952,3283,3)):
        for dx in range(-2,3):
            for dz in range(-1,2):
                high=h+2-abs(dx)-abs(dz)
                b.fill(x+dx,68,z+dz,x+dx,69,z+dz,"dirt")
                b.fill(x+dx,70,z+dz,x+dx,69+high,z+dz,
                       ("tuff","andesite","cobblestone")[(x+dx+dz)%3])


def _cx_bridge_watch(b):
    # 岸坡和林木由全园的占地、低层及台基投影决定。旧屋范围只留原高的草地和原有斜路。
    # 不在这里叠新地基，东岸值房按实际坡脚于合成末段安放。
    # 沿用旧台外散水的净空，免得恢复的植株误入檐下。
    b.fill(3027,69,3353,3037,69,3353,"air")
    b.fill(3023,69,3362,3023,69,3368,"air")
    for z0,z1,x0,x1 in ((3354,3359,3025,3039),(3360,3362,3024,3039),
                        (3363,3363,3024,3033),(3364,3367,3024,3034),
                        (3368,3370,3024,3032),(3371,3371,3031,3032)):
        for z in range(z0,z1+1):
            for x in range(x0,x1+1):
                if b.get(x,68,z) in (None,"air"):
                    b.set(x,68,z,"grass_block")

def _cx_watch_elbow160(b):
    # 样099-1有值房签。按图中五格，横屋三间，西尽端贴出两间向南，内角朝东南敞开。
    # 四格一间，宽深同模数。窗、踏步与脊檩推拟，原签不当匾，也不在空角补第六间。
    def slab(x,z,u,v,s):
        b.fill(x,69,z,u,69,v,s)
    slab(3019,3358,3032,3358,PALE)
    slab(3018,3359,3032,3364,PALE)
    slab(3018,3364,3024,3370,PALE)
    slab(3019,3359,3031,3363,STONE)
    slab(3019,3363,3023,3371,STONE)
    slab(3020,3360,3030,3362,WOOD)
    slab(3020,3363,3022,3370,WOOD)
    # 同一落脚台，南阶、东阶相错。南山外即斜路，台明止在山墙根。
    slab(3024,3364,3026,3367,PALE)
    slab(3024,3368,3026,3368,"stone_brick_stairs[facing=north]")
    slab(3027,3365,3027,3366,"stone_brick_stairs[facing=west]")
    b.fill(3025,68,3369,3026,68,3370,"andesite")
    b.fill(3028,68,3365,3028,68,3369,"andesite")
    # 共用西端山墙，南折处落一通梁而不封死。中间南入，次一间东出。
    def frame(x,z,dx,dz,kind):
        for i in range(5):
            u,v=x+i*dx,z+i*dz
            b.set(u,74,v,"dark_oak_log[axis=x]" if dx else "dark_oak_log[axis=z]")
            if i in (0,4):
                b.set(u,70,v,PALE)
                b.fill(u,71,v,u,73,v,"stripped_spruce_log")
            elif kind=="door":
                b.set(u,69,v,WOOD)
                b.set(u,73,v,INK)
            elif kind!="beam":
                b.fill(u,70,v,u,73,v,"white_terracotta")
                if kind=="window":
                    b.set(u,71,v,INK)
                    b.set(u,72,v,"white_stained_glass_pane")
                    b.set(u,73,v,"white_stained_glass_pane")
    for i,front in enumerate(("beam","door","window")):
        frame(3019+4*i,3359,1,0,"window")
        frame(3019+4*i,3363,1,0,front)
    for v in (3359,3363,3367):
        frame(3019,v,0,1,"gable" if v==3359 else "window")
    frame(3031,3359,0,1,"gable")
    frame(3023,3363,0,1,"door")
    frame(3023,3367,0,1,"window")
    frame(3019,3371,1,0,"gable")
    for x in (3023,3027):
        b.fill(x,74,3360,x,74,3362,"dark_oak_log[axis=z]")
    b.fill(3020,74,3367,3022,74,3367,"dark_oak_log[axis=x]")
    for x,z in ((3027,3361),(3021,3367)):
        b.set(x,73,z,"lantern[hanging=true]")
    # 沿旧稿保留两处靠墙矮木座，勿占门道。
    b.fill(3028,70,3360,3030,70,3360,"spruce_slab[type=top]")
    b.fill(3020,70,3370,3022,70,3370,"spruce_slab[type=top]")
    # 角石止在既有干岸。下脚顺砾滩两端，上脚止于西山，不续成长墙。
    for x,z in ((3018,3357),(3019,3357),(3017,3360),(3017,3361),(3016,3362)):
        b.set(x,66,z,"stone" if (x+z)%2 else "tuff")
    # 台明西北抹角一格，避开柱根。西南、东北两级顺原坡半石收口。
    b.set(3018,66,3358,"andesite")
    b.set(3020,67,3357,"tuff")
    b.set(3021,67,3357,"stone")
    for x,z in ((3019,3357),(3017,3359),(3017,3360),(3017,3361),(3017,3362)):
        b.set(x,67,z,"andesite_slab")
    b.set(3017,68,3365,"stone_slab")
    b.set(3023,68,3357,"stone_slab")
    b.set(3018,67,3358,"air")
    # 两道顶在西梢共脊头，逐行取高侧坡面；谷口无第二层悬檐。
    for x in range(3018,3033):
        for z in range(3358,3373):
            d=abs(z-3361)
            if z>=3361:
                d=min(d,abs(x-3021))
            if d>3:
                continue
            y=78-d
            gable=(x in (3019,3031) and 3359<=z<=3363) or (z==3371 and 3019<=x<=3023)
            if gable:
                b.fill(x,75,z,x,y-1,z,"white_terracotta")
            if d:
                b.set(x,y-1,z,"deepslate_tiles" if gable else "deepslate_tile_slab[type=top]")
                b.set(x,y,z,"deepslate_tiles" if d==2 else "deepslate_tile_slab")
            else:
                b.set(x,77,z,"dark_oak_log[axis=z]" if z>3361 else "dark_oak_log[axis=x]")
                b.set(x,78,z,"deepslate_tiles")
                b.set(x,79,z,RIM if x in (3018,3032) or z==3372 else "deepslate_tile_slab")

def cx_watch160(A,low,ox=0,oz=0):
    # 仅在现成的干岸上接脚，树干、水、原路及登记脚位不动。
    import numpy as np
    from voxel import B
    from blockstates import sid,NAME,PLANT,LEAVES
    from connections import repair
    b=B()
    _cx_watch_elbow160(b)
    a,c=3016,3356
    view=A[c-oz:3375-oz,65-low:82-low,a-ox:3035-ox]
    assert view.shape==(19,17,19)
    buf=view.copy()
    def put(x,y,z,s):
        p=(z-c,y-65,x-a)
        v=int(view[p])
        if v and v!=sid(s) and not (PLANT[v] or LEAVES[v] or
                                     (y<=69 and NAME[v] in ('grass_block','dirt','gravel'))):
            raise ValueError(("澄心堂东木桥外值房",x,y,z,NAME[v]))
        buf[p]=sid(s)
    for (x,y,z),s in b.blocks.items():
        if y==69:
            for j in (68,67):
                v=int(view[z-c,j-65,x-a])
                if v and not PLANT[v]:
                    break
                put(x,j,z,"andesite" if j==67 or (x+z)%3 else STONE)
        put(x,y,z,s)
    # 只退西檐下相碰的叶，低岸线不动树枝。
    if LEAVES[view[3365-c,71-65,3017-a]]:
        put(3017,71,3365,"air")
    for z in range(3364,3371):
        for y in range(70,74):
            if LEAVES[view[z-c,y-65,3018-a]]:
                put(3018,y,z,"air")
    x,y,z=np.asarray(list(b.blocks),dtype="i4").T
    repair(buf,x-a,y-65,z-c)
    n=int(np.count_nonzero(buf!=view))
    view[:]=buf
    return n

def _outer_west_enclave(b):
    # 588卷首图 i781。样100-3六格、样088-1五格；以咸丰图为准。
    # 西栅外三间值房早有实体。补南侧二间与西南独院，主墙不移、不在墙上加门。
    _cx_auxiliary(b,3739,3339,"e",2)
    _cx_auxiliary(b,3701,3349,"s",5)
    # 院墙东西32格，南北18格。东门由样100-3东墙短浓笔推拟，门上仅安小披檐。
    for a,c,u,v in ((3685,3341,3717,3341),(3685,3341,3685,3359),
                    (3685,3359,3717,3359),(3717,3341,3717,3353),
                    (3717,3357,3717,3359)):
        wall(b,a,69,c,u,v,height=4,color="white")
    for v in (3353,3357):
        b.fill(3717,69,v,3717,72,v,"stripped_spruce_log")
    b.fill(3717,72,3353,3717,72,3357,INK)
    b.fill(3717,73,3352,3717,73,3358,RIM)
    for u,side in ((3716,"east"),(3718,"west")):
        b.fill(u,73,3352,u,73,3358,"deepslate_tile_stairs[facing="+side+"]")
    b.fill(3700,68,3355,3719,68,3356,"andesite")
    b.fill(3715,68,3354,3719,68,3356,STONE)
    # 西侧短列两格。两张地盘均未题用途。
    _cx_auxiliary(b,3664,3352,"s",2)
    b.fill(3745,68,3336,3747,68,3338,"andesite")


def _songlu_stone_pair(b):
    # 588图版3松路花龛前两团山石。与森翠亭下石脊、东廊折屋分别，旧径和旧泊位不动。
    for x,z,h in ((2487,3462,3),(2491,3461,5),(2494,3463,2),
                  (2513,3456,4),(2517,3458,6),(2514,3461,3),(2521,3460,2)):
        for u in range(-2,3):
            for v in range(-2,3):
                n=h-abs(u)-abs(v)+((x+2*u+v)%3==0)
                if n<1:continue
                b.fill(x+u,69,z+v,x+u,n+68,z+v,
                       ("andesite","tuff","mossy_cobblestone")[(x+u+v)%3])
        if h>=5:
            b.fill(x,70,z-1,x,71,z+1,"air")
            b.fill(x+1,67+h,z,x+1,69+h,z,"andesite")


def chengxin(b):
    # 样 101-11 号，主殿前后两卷、南抱厦、两翼各六间北折。
    land(b,757,1115,793,1138)
    path(b,(775,1100),(775,1147),w=5)
    path(b,(755,1118),(795,1118))
    t=Room(b,*P(775,1133.5),"s")
    _cx_core(t)
    # 表十五，前殿顺山床、高低床及次梢间罩。
    # 图108前卷北壁的明间座床紧靠槛窗，前方让出整片中进深。
    t.couch(0,71,-8,"yellow")
    for side in (-1,1):
        # 前殿中进深两次间内缝为飞罩。下空，不设落地木壁和书案。
        u=4*side
        t.fill(u,78,-5,u,78,5,"dark_oak_log[axis=z]")
        t.fill(u,77,-5,u,77,5,INK)
        for j in (-1,1):
            t.fill(u,75,5*j,u,76,5*j,INK)
            t.put(u,76,4*j,"dark_oak_fence")
            t.put(u,75,4*j,"dark_oak_slab[type=top]")
            t.put(u,76,3*j,"spruce_slab[type=top]")
        t.fill(12*side,71,-5,12*side,71,-2,"dark_oak_fence")
        t.fill(12*side,71,2,12*side,71,4,"dark_oak_fence")
        t.fill(12*side,77,-5,12*side,77,4,INK)
        t.fill(12*side,75,-2,12*side,77,-2,RED)
        t.fill(12*side,75,2,12*side,77,2,RED)
    _cx_inner(t)
    t.fill(-1,73,-8,1,73,-8,RED)
    for side in (-1,1):
        t.fill(2*side,72,-8,2*side,72,-7,INK)
        t.put(2*side,73,-8,"dark_oak_slab")
    for j in (-1,1):
        _cx_wing(_CxSide(b,j))
        _cx_service(b,j)
        path(b,(775+j*16,1122),(775+j*16,1118),(775+j*16,1115))
        rock(b,775+j*8,1106,8,12)
        tree(b,775+j*12,1103,"oak")
        tree(b,775+j*6,1141)
        tree(b,775+j*9,1123,"oak")
    path(b,(775,1141),(795,1141),(800,1135))
    _cx_bridge(b)
    _cx_lakeside_rows(b)
    _cx_bridge_watch(b)
    dock(b,775,1155)
    rock(b,767,1097,10,13)
    garden(b,(779,1109),(797,1123),(763,1118),(765,1129),(783,1130))
    # 图108西门斜穿圆光罩南的封廊至西套殿东一间。东墙四段靠东套殿北半。
    # 两翼原点较主殿南移两格，以下统一用主殿的纵坐标，绕开两边的实柱。
    for side in (-1,1):
        s=_CxSide(b,side)
        for u in (20,21):
            if side>0:
                a,c=1,3
            else:
                a,c=(8,9) if u==20 else (7,8)
            s.fill(u,71,a,u,74,c,"air")
            for k in (a-1,c+1):
                x,z=s.pt(u,k)
                if b.get(x,73,z)!=RED:
                    s.fill(u,71,k,u,75,k,INK)
            s.fill(u,75,a,u,75,c,INK)
        if side>0:
            for k in (0,4):
                s.fill(21,72,k,21,74,k,"spruce_fence")
                s.fill(22,71,k,22,74,k,WOOD)
                s.fill(22,72,k,22,74,k,"spruce_fence")
            s.fill(21,74,1,21,74,3,"spruce_fence")
    # 南湖北岸与湛清轩。
    land(b,781,1008,795,1017)
    _yunyi(b)
    path(b,(788,1015),(788,1031))
    dock(b,788,1031)
    # 道光二十八年改准底列有西南四方亭。亭与南湖间仍留石岸。
    ting(b,775,1022,13,4)
    # 亭东西有栏，路从北阶下收弯，南阶接湖西旧径。径线为推拟。
    path(b,(778,1021),(781,1020),(788,1018),w=3)
    # 北侧路贴台北边留一折，在斜径入亭前避开东栏和坐板。
    t=Room(b,*P(775,1022),"s")
    t.fill(-1,68,-9,0,68,-9,STONE)
    t.fill(0,68,-8,8,68,-8,STONE)
    t.fill(8,68,-7,9,68,-4,STONE)
    t.fill(10,68,-5,12,68,-4,STONE)
    path(b,(775,1024),(775,1024.5),(776,1024.5),w=3)
    # 湖边草径用间断铺石收至旧路。
    for j in range(6):
        t.fill(5+2*j,68,10,5+2*j,68,11,STONE)
    tree(b,781,1012)
    tree(b,795,1013)
    _zhanqing(b)
    rock(b,825,1065,9,12)
    tree(b,829,1063,"oak")
    path(b,(835,1061),(842,1061),(854,1058))
    bridge(b,856,1058,866,1058,wood=True,rise=1)
    # 只续原有岛径，不把澄心堂的游廊移到湛清轩。填平西桥脚的断铺。
    x,z=P(856,1058)
    b.fill(x-7,68,z-2,x-1,68,z,STONE)
    b.fill(x-7,68,z-1,x-1,68,z,"andesite")
    b.fill(x-3,68,z,x-1,68,z+2,STONE)
    b.fill(x-3,68,z,x-1,68,z+1,"andesite")
    for end,side in ((x,1),(x+40,-1)):
        b.fill(end,68,z-2,end,68,z+2,"stripped_spruce_log[axis=z]")
        b.fill(end+side,69,z-2,end+side,69,z+2,"spruce_stairs[facing="+("east]" if side>0 else "west]"))
    b.fill(x+41,68,z-2,x+44,68,z+2,"andesite")


def _huiji_eaves(t):
    # 贾珺图十五的东殿四边均画退线。南北廊已在，补上两山通行的窄进深。
    # 檐柱仍在原台边，内檐板壁退至 ±9，后门移到柱内，不占转角。
    for s in (-1,1):
        t.fill(s*9,71,-5,s*12,79,4,"air")
        t.fill(s*9,71,-5,s*9,71,4,STONE)
        t.fill(s*9,72,-5,s*9,79,4,"white_terracotta")
        for x in (9,12):
            t.fill(x*s,80,-7,x*s,80,7,"dark_oak_log[axis=z]")
            for v in (-5,4):
                t.put(x*s,71,v,"smooth_sandstone")
                t.fill(x*s,72,v,x*s,78,v,RED)
                t.put(x*s,79,v,GREEN)
        t.fill(9*s,79,-5,12*s,79,-5,GREEN)
        t.fill(9*s,79,4,12*s,79,4,GREEN)
        for v in (-5,4):
            t.fill(9*s,80,v,12*s,80,v,"dark_oak_log[axis=x]")
        # 檐廊路面连续，窗格只留在原有前后内檐。
        t.fill(s*10,70,-6,s*11,70,6,"polished_andesite")
        for v in (-2,1):
            t.fill(9*s,80,v,12*s,80,v,"dark_oak_log[axis=x]")
            t.put(12*s,79,v,GREEN)
            t.put(11*s,79,v,"dark_oak_stairs[facing="+("east" if s>0 else "west")+",half=top]")


def _water_terrace(t):
    # 旧记殿前月台，礼图有正中檐下拜位并明记东阶。深度、侧带推拟。
    t.fill(-11,69,9,11,69,11,STONE)
    t.fill(-11,70,9,11,70,11,"polished_andesite")
    t.fill(-11,70,11,11,70,11,PALE)
    for s in (-1,1):
        t.fill(11*s,70,9,11*s,70,11,PALE)
    for u,d in ((-8,1),(0,3),(8,1)):
        t.fill(u-d,69,12,u+d,69,12,STONE)
        for j in (0,1):
            t.fill(u-d,70-j,12+j,u+d,70-j,12+j,"stone_brick_stairs[facing=north]")
        for a in (u-d-1,u+d+1):
            t.fill(a,69,12,a,70,12,PALE)
            t.put(a,69,13,PALE)
    t.put(11,69,13,"cauldron")


def _water_instruments(t,west):
    # 太常寺乐器条，两处均用庆神欢乐。只表示临祭前的器具，
    # 依群祀右阶下暂放甬路西侧，不占踏跺。席次、搁架均为推拟。
    v=25 if west else 19
    # 木鼓及拍板，覆面、鼓座分层。云锣很小，朱框浅色小面合示十枚。
    t.put(-6,69,v-1,"stripped_mangrove_log")
    t.put(-6,70,v-1,"birch_slab")
    t.put(-6,69,v,INK)
    t.put(-6,70,v,"dark_oak_button[face=floor,facing=east]")
    t.put(-6,69,v+2,"mangrove_fence")
    t.put(-6,70,v+2,"mangrove_planks")
    t.put(-5,70,v+2,"birch_button[face=wall,facing=east]")
    t.put(-6,71,v+2,"red_sandstone_slab")
    # 后排低承，二管、笙束、二笛。器身以不同色的小木件点出。
    t.fill(-8,69,v-1,-8,69,v+3,"dark_oak_log[axis=z]")
    for j in (-1,0):
        t.put(-8,70,v+j,"spruce_button[face=floor,facing=east]")
        t.put(-8,70,v+j+3,"bamboo_button[face=floor,facing=east]")
    t.put(-8,70,v+1,"brown_candle[candles=4]")


def _water_front(t,west):
    # 贾珺图十五，两殿前檐均有三间内槽及两端窄带。按图内各自比例取整，
    # 西内柱距7、6、7，东6、6、6。只重排南面一架，北檐仍依旧通道。
    end=10 if west else 9
    for d in (-1,1):
        # 旧通用明间柱、斗及随柱灯位。室内原纵梁止于前金枋。
        t.fill(5*d,71,7,5*d,78,7,"air")
        t.fill(4*d,78,8,6*d,80,8,"air")
        t.put(5*d,80,9,"air")
        t.fill(5*d,80,5,5*d,81,6,"air")
        for v in (4,7):
            t.put(5*d,80,v,"stripped_mangrove_log[axis=x]")
        for u in (3*d,end*d):
            for v in (4,7):
                t.put(u,71,v,"smooth_sandstone")
                t.fill(u,72,v,u,78,v,RED)
                t.put(u,79,v,GREEN)
            t.fill(u,80,4,u,80,7,"dark_oak_log[axis=z]")
            t.fill(u,81,5,u,81,6,"stripped_mangrove_log[axis=z]")
            t.put(u,80,8,GREEN)
            t.put(u,80,9,"dark_oak_stairs[facing=north,half=top]")
            t.put(u,79,8,"chiseled_sandstone")
            if abs(u)==3:
                t.put(u,78,8,"lantern[hanging=true]")
            for q in (-1,1):
                face="east" if q<0 else "west"
                t.put(u+q,80,8,"dark_prismarine_stairs[facing="+face+",half=top]")
        # 立面不存，窗槛、方棂及门扇回收处按梁间拟。西山墙未退，不虚设廊道。
        for j in range(4,end):
            u=d*j
            t.put(u,71,4,STONE)
            t.put(u,72,4,"mangrove_planks")
            t.fill(u,73,4,u,77,4,"mangrove_planks" if j==6 else "white_stained_glass_pane")
            t.put(u,78,4,"mangrove_fence")
        if west:
            t.fill(11*d,71,4,11*d,78,4,"white_terracotta")
            t.put(11*d,71,4,STONE)
        # 扇叶贴柱收在门外，临案横向净道仍在。
        t.fill(3*d,71,5,3*d,76,5,"mangrove_planks")
        t.fill(3*d,74,5,3*d,75,5,"mangrove_fence")
    level=77 if west else 78
    t.fill(-2,level,4,2,level,4,"dark_oak_log[axis=x]")


def water_rites(t,west):
    # 《清会典图》卷二十。西三龛东一龛，按南面神位的左右分列。
    # 祭期陈设示意。每龛的笾豆、俎、香几压在三进深内，保留横向过道。
    service_x=10 if west else 7
    if not west:
        _huiji_eaves(t)
    _water_front(t,west)
    t.fill(-4,71,-5,4,79,-5,RED)
    for side in (-1,1):
        a=side*service_x
        t.fill(a,71,-5,a+side,75,-5,"air")
        t.fill(a-side,76,-5,a+2*side,76,-5,INK)
        for i in (a-side,a+2*side):
            t.fill(i,71,-5,i,75,-5,RED)
        t.fill(a-side,77,-5,a+2*side,77,-5,GREEN)
    for u in ((-7,0,7) if west else (0,)):
        t.fill(u-2,71,-4,u+2,71,-3,INK)
        t.fill(u-2,72,-4,u+2,76,-4,"red_terracotta")
        for i in (-2,2):
            t.fill(u+i,72,-3,u+i,76,-3,RED)
            t.put(u+i,76,-3,"chiseled_sandstone")
        t.fill(u-2,77,-4,u+2,77,-3,INK)
        t.fill(u-1,72,-3,u+1,72,-3,"dark_oak_planks")
        t.fill(u,73,-3,u,76 if not u else 75,-3,GOLD)
        # 朱衣案上以两器示两列，案前俎与香炉分开。
        t.fill(u-1,71,-2,u+1,71,-2,"red_wool")
        # 每俎中分两区，异色木枨标出界线，案上铜豆、竹笾各示一列。
        t.fill(u-1,71,-1,u+1,71,-1,"dark_oak_slab")
        t.put(u,71,-1,"spruce_slab")
        # 《会典图》卷二十惠济祠图把两瓶画在双烛与炉的外侧，五件平列。
        # 西庙只见分龛记述，未据东祠图挪动西庙瓶几。
        bottle=-1 if west else 0
        for i in (-1,1):
            t.put(u+i,72,-2,"flower_pot" if i>0 else "bamboo_mosaic_slab")
            t.put(u+i*2,71,bottle,INK)
            t.put(u+i*2,72,bottle,GREEN)
            t.put(u+i*2,73,bottle,"yellow_candle[candles=3]")
            # 以金色小束概括瓶几上的贴金木灵芝，另置两盏灯。
            t.put(u+i,71,0,"dark_oak_log")
            t.put(u+i,72,0,"red_candle[lit=true]")
        t.put(u,71,0,INK)
        t.put(u,72,0,"cauldron")
    # 馔桌在东，祝案少西。西院东尊桌置器二，西尊桌一，东院只置东桌。
    # 西殿三龛共一馔桌，纵排三盘。避后门，不占供者在尊桌外的立处。
    if west:
        for v in (-3,-2,-1):
            t.put(service_x,71,v,"red_wool")
            t.put(service_x,72,v,"light_weighted_pressure_plate")
    else:
        # 祝案同香几一排，馔案在东而靠北。尊桌稍前，东留司者位置。
        t.put(4,71,-2,"red_wool")
        t.put(4,72,-2,"light_weighted_pressure_plate")
    # 黄缎罩祝案，白纸祝版平置，以薄片概形，不拟字。
    prayer=1 if west else 0
    t.fill(-4,71,prayer,-3,71,prayer,"yellow_wool")
    t.put(-4,72,prayer,"white_carpet")
    for i in ((-10,10) if west else (6,)):
        t.fill(i,71,0,i,71,2,"red_wool")
        t.put(i,72,1,"flower_pot")
        if i>0 and west:
            t.put(i,72,0,"flower_pot")
        # 竹篚与爵以一组代表，尊数按太常寺陈设条。
        else:
            t.put(i,72,0,"bamboo_mosaic_slab")
        t.put(i,72,2,"waxed_cut_copper_slab")
    # 内额据《圆明园匾额略节》转引，匾序和悬面按各殿梁架推定。
    if west:
        lintel(t.b,t.x,78,t.z-3,"鏡清寰宇")
        lintel(t.b,t.x,78,t.z+4,"永佑安瀾",north=True)
    else:
        for u,text in ((0,"德施功溥"),(7,"恬波昭貺"),(-7,"安流錫祜")):
            lintel(t.b,t.x+u,78,t.z-(4 if u else 3),text)
    # 正中北向拜位。东西另设踏跺，东阶下用空洗，不引流体。
    t.fill(-1,70,5,1,70,6,"red_wool")
    _water_terrace(t)
    _water_instruments(t,west)


def _water_masts(t):
    # 资料6第180页两门各一对。资料570第185页门前四个独立杆脚。
    # 杆身由夹石收细为木杆。图不能定旗色、旗面和杆帽，留素杆。
    for u in (-12,12):
        t.fill(u-1,69,11,u+1,69,13,"smooth_stone_slab")
        t.fill(u-1,69,12,u+1,69,12,"polished_andesite")
        t.fill(u,69,11,u,69,13,PALE)
        for s in (-1,1):
            t.put(u+s,70,12,"chiseled_stone_bricks")
            t.put(u+s,71,12,"polished_andesite")
            t.put(u+s,72,12,"stone_brick_slab")
        t.fill(u,70,12,u,73,12,"stripped_dark_oak_log")
        t.fill(u,74,12,u,78,12,"stripped_spruce_log")
        t.fill(u,79,12,u,86,12,"dark_oak_fence")


def _water_wing_back(t,half,temple):
    # 样式雷考释图十五的配屋沿院界。保留检修余地，背檐不再另出穿门和台阶。
    # 图不示立面，素背墙、墙脚和两端收柱为推定。东祠配殿两梢仍向院内开窗。
    col=RED if temple else "stripped_spruce_log"
    top=74 if temple else 72
    t.fill(-half,70,-4,half,70,-4,STONE)
    t.fill(-half,71,-4,half,top,-4,"red_terracotta" if temple else "white_terracotta")
    inner=half-round(2*half/3.27)
    for a in (-half,-inner,inner,half):
        t.put(a,70,-4,"smooth_sandstone" if temple else "andesite")
        t.fill(a,71,-4,a,top,-4,col)
    if temple:
        t.fill(-1,75,-4,1,75,-4,GREEN)
    span=inner-1
    t.fill(-span,69,-6,span,69,-6,"air")


def river_gate(b,u,v):
    # 样097-2与样086-4南墙门座。赵光华记三楹歇山、石券圆门与次间假窗。
    # 所记东西庙名、正殿间数与地盘考释有异，仅按其山门的具体描写试复。
    through(b,u,v,3)
    t=house(b,u,v,17,9,3,None,style="temple",roof="xie",h=9)
    for rear in (-1,1):
        j=4*rear
        t.fill(-8,70,j,8,71,j,PALE)
        t.fill(-8,72,j,8,76,j,"red_terracotta")
        t.fill(-8,70,3*rear,8,71,3*rear,"polished_andesite")
        t.fill(-8,72,3*rear,8,76,3*rear,"red_terracotta")
        # 三间只通中券，内外两皮厚。次间两侧的窗洞向内退一格，背面封实。
        for s in (-1,1):
            t.fill(s*3,70,j,s*3,73,j,"smooth_sandstone")
            t.put(s*3,74,j,"chiseled_sandstone")
            t.fill(s*3,70,3*rear,s*3,74,3*rear,PALE)
            t.fill(s*8,70,j,s*8,71,j,"polished_andesite")
            t.fill(s*8,72,j,s*8,76,j,RED)
            t.fill(s*4,71,j,s*7,71,j,"polished_andesite")
            t.fill(s*7,72,j,s*7,74,j,"smooth_sandstone")
            t.fill(s*4,72,3*rear,s*6,74,3*rear,"polished_andesite")
            for w in (-1,0,1):
                a=s*(5+w)
                h=75-abs(w)
                t.fill(a,72,j,a,h-1,j,"air")
                # 回忆称次间也是石券。以倒阶收两肩，仍只是假窗，不凿通背石。
                if w:
                    f="east" if s*w>0 else "west"
                    t.put(a,h,j,"sandstone_stairs[facing="+f+",half=top]")
                else:
                    t.put(a,h,j,"chiseled_sandstone")
            t.put(s*5,74,3*rear,"stone_bricks")
            t.fill(s*3,70,2*rear,s*3,74,2*rear,"mangrove_planks")
        for a in range(-2,3):
            h=76-int(abs(a)==2)
            t.fill(a,70,j,a,h-1,3*rear,"air")
            t.put(a,h,j,"chiseled_sandstone" if not a else "smooth_sandstone")
            t.put(a,h,3*rear,PALE)
            if abs(a)==2:
                f="west" if a<0 else "east"
                t.put(a,h-1,j,"sandstone_stairs[facing="+f+",half=top]")
    # 门内两壁仅留石台。口述中神像、配祀和旧名互有出入，不以此添神位。
    for s in (-1,1):
        t.fill(8*s,70,-3,8*s,71,3,"polished_andesite")
        t.fill(8*s,72,-3,8*s,76,3,"red_terracotta")
        t.fill(5*s,70,-1,7*s,70,1,STONE)
        t.fill(5*s,71,-1,7*s,71,1,"smooth_stone_slab")
        t.fill(3*s,77,-4,3*s,77,4,"dark_oak_log[axis=z]")
    _water_masts(t)
    # 门外东置燎炉。石座四角承以金属格栅，不设明火。
    t.fill(12,68,7,14,69,9,STONE)
    t.fill(12,70,7,14,70,9,"polished_andesite")
    for i in (12,14):
        for j in (7,9):
            t.put(i,71,j,"chiseled_stone_bricks")
    for i,j in ((13,7),(13,9),(12,8),(14,8)):
        t.put(i,71,j,"iron_bars")
    t.put(13,71,8,"cauldron")


def _lingxu_descent(b):
    # 图92、93东沿窄线连至南端折屋。推为依坡下行的窄廊，廊心对着东梢。
    # 敞厅东侧另有坐槛，不占用该列。在两段斜坡之间留三格歇脚平台。
    x=2639
    t=Room(b,x,3540,"s")
    t.fill(-1,74,5,1,74,5,"air")
    for j in range(6,36):
        level=74-sum(j>=k for k in (10,11,15,16))
        stair=j in (10,11,15,16)
        if level>70:
            t.fill(-2,69,j,2,level-2,j,"tuff")
        t.fill(-2,level-1,j,2,level-1,j,STONE)
        if stair:
            t.fill(-1,level,j,1,level,j,"stone_brick_stairs[facing=north]")
            t.fill(-1,level+1,j,1,level+4,j,"air")
        else:
            t.fill(-1,level,j,1,level+3,j,"air")
        for side in (-2,2):
            t.put(side,level+4,j,"dark_oak_log[axis=z]")
            if j in (6,9,13,17,23,29,34):
                t.put(side,level,j,PALE)
                t.fill(side,level+1,j,side,level+2,j,RED)
                t.put(side,level+3,j,GREEN)
            elif not (side==-2 and 19<=j<=21):
                t.put(side,level,j,PALE if stair else "mangrove_fence")
        # 斜坡用实瓦咬合，上檐与厅共用出檐空间，不撤原殿檐枋。
        if j in (6,9,13,17,23,29,34):
            t.fill(-2,level+4,j,2,level+4,j,"dark_oak_log[axis=x]")
            if j in (13,23):
                t.put(0,level+3,j,"lantern[hanging=true]")
        for i in range(-3,4):
            height=level+5+int(abs(i)<=1)
            if abs(i)<=1 or stair:
                t.fill(i,level+5,j,i,height,j,"deepslate_tiles")
            if i==0:
                mat=RIM
            elif abs(i)==2 or stair:
                mat="deepslate_tiles"
            else:
                mat="deepslate_tile_slab"
            t.put(i,height,j,mat)
        if stair:
            for i in (-2,2):
                t.put(i,level+3,j,"dark_oak_log[axis=z]")
    # 廊下出西阶与原有山脚路相通，南端不落到地面再上阶。
    t.fill(-3,69,19,-3,69,21,"stone_brick_stairs[facing=east]")
    t.fill(-6,68,19,-4,68,21,"andesite")
    t.fill(-1,69,34,1,69,35,PALE)


def lingxu(b):
    # 样097-2和086-4均画北部长屋、东侧连线与南端折屋。
    # 《昔日的夏宫》185、186，凌虚亭是面湖敞厅，额在外檐。
    x,z=P(722,1173)
    t=Room(b,x,z,"s")
    # 东北土山堆石见样086-4图说。只在原有干地叠坡，两侧留出踏跺。
    for i in range(-14,15):
        for j in range(-14,15):
            if abs(i)<=4 and abs(j)>=6:
                continue
            h=min(4,15-abs(i),15-abs(j),22-abs(i)-abs(j)+(j//3+i//4)%3)
            if h<=0:
                continue
            t.fill(i,69,j,i,68+h,j,"tuff")
            if abs(i)>=11 or abs(j)>=7:
                t.put(i,68+h,j,"moss_block" if (7*i+5*j)%9<5 else "andesite")
    # 坡脚嵌石以近山口，南、北两道五级阶保持通行。
    strata={}
    for i,j,k in ((-13,-3,2),(-12,-2,3),(-13,6,2),(-12,7,3),
                  (-10,10,3),(10,-9,2),(12,-8,3),(13,5,2),(11,8,2)):
        for a,c in ((i-1,j),(i+1,j),(i,j-1),(i,j+1),(i,j)):
            h=70+k-2*(a!=i or c!=j)
            if abs(a)>14 or abs(c)>13 or (abs(a)<=11 and abs(c)<=6):
                continue
            strata[a,c]=max(strata.get((a,c),0),h)
    for (a,c),h in strata.items():
        for y in range(69,h+1):
            if not b.get(x+a,y,z+c):
                t.put(a,y,c,"andesite" if (a+y)%3 else "tuff")
        if not b.get(x+a,h+1,z+c):
            t.put(a,h+1,c,"andesite_slab" if (a+c)%3 else "stone_slab")
    t=house(b,722,1173,21,11,3,None,f="n",roof="xie",base=5,h=9,openhall=True)
    lintel(b,x,80,z-5,"凌虛亭",north=True)
    for s in (-1,1):
        # 敞厅两梢顺坐槛，登阶后可穿堂眺水。
        t.fill(9*s,74,-3,9*s,74,3,
               "spruce_stairs[facing="+("west" if s>0 else "east")+"]")
        t.fill(4*s,80,-5,4*s,80,5,"dark_oak_log[axis=z]")
        t.fill(4*s,79,-4,4*s,79,-3,GREEN)
        t.fill(4*s,79,3,4*s,79,4,GREEN)
        t.put(4*s,79,0,"lantern[hanging=true]")
    # 南折屋不题名，按一穿堂和侧屋转译，东侧细线推为窄廊。
    path(b,(722,1175.75),(722,1177),w=3)
    path(b,(722,1177),(722,1182),w=3)
    path(b,(722,1177),(722.5,1177),w=3)
    path(b,(719.75,1204),(722,1202),(724,1185))
    path(b,(724,1185),(724,1184.5),(723.5,1184.5),w=3)
    house(b,723.5,1183,15,9,3,None,roof="gable")
    house(b,722.25,1185.75,11,9,3,None,f="e",roof="gable")
    path(b,(723.5,1185.75),(724,1185.75),w=3)
    _lingxu_descent(b)


def south_crossings180(A,low,ox=0,oz=0):
    """大虹桥以西。样038-1两窄断对书00005462两色带，仅拟短板跨与南岸界脚。"""
    from blockstates import sid
    cells={}
    def put(x,y,z,v,was="air"):
        assert (x,y,z) not in cells,(x,y,z)
        cells[x,y,z]=sid(was),sid(v)
    cut="polished_andesite"
    slab="andesite_slab"
    ash="stone_bricks"
    # 保持现河。桩到原底，桥下不衬砌。贯木在纵枋之下，扶手在两侧。
    for c,n,s,p,r in ((2160,3818,3838,3824,3832),(2284,3821,3839,3827,3834)):
        for x in range(c-2,c+3):
            edge=abs(x-c)==2
            for z in range(n-1,s+2):
                if z in (n-1,s+1):
                    put(x,67,z,ash)
                    put(x,68,z,cut)
                else:
                    put(x,68,z,"dark_oak_log[axis=z]" if edge else "spruce_planks")
                    if z in (p,r):put(x,67,z,"dark_oak_log[axis=x]")
                    elif edge or x==c:put(x,67,z,"spruce_log[axis=z]")
                if not edge:continue
                if z in (p,r):
                    for y in (64,65,66):put(x,y,z,"dark_oak_log","water" if y<66 else "air")
                if z in (n-1,s+1,p,r):
                    put(x,69,z,"stripped_spruce_log")
                    put(x,70,z,"dark_oak_slab")
                else:
                    put(x,69,z,"spruce_fence[north=true,south=true]")
        for j in (-1,0,1):
            x=c+j
            west=c==2160
            for z in range(3811 if west else 3814,n-1):
                if z>=(3814 if west else 3818):put(x,67,z,ash)
                put(x,68,z,cut if j else "andesite")
            for z in range(s+2,3847 if west else 3848):
                if z<(3843 if west else 3844):put(x,67,z,ash)
                put(x,68,z,cut if j else "andesite","grass" if (x,z)==(2284,3845) else "air")
            if west:
                put(x,68,3810,"andesite")
                for y,z in ((65,3764),(66,3777),(67,3790),(68,3803)):put(x,y,z,slab)
            else:
                if j==1:put(x,68,3813,cut)
                put(x,68,3767,slab,"grass" if j<=0 else "air")
                put(x,68,3801 if j==-1 else 3802,slab)
            put(x,68,3853 if west else 3854,slab)
    # 南岸接旧桥脚，顺原坡留半踏，不加通长铺装。两处院前短记只用齐地石。
    for z in (3860,3861):put(2410,68,z,slab)
    # 样038-1主桥两侧地界与晚图相合。仅做局部矮界基，末端收平，分墙及门楼存疑。
    turf="grass_block"
    plants={"grass":(2053,2072,2099,2113,2116,2119,2170,2172,2215,2317,2318,2354,2497,2504,2508,2512,2523),
            "fern":(2068,2088,2126,2130,2236,2313,2528,2530),"blue_orchid":(2076,2506),
            "lily_of_the_valley":(2080,),"white_tulip":(2106,),"dandelion":(2203,2500)}
    cover={i:k for k,xx in plants.items() for i in xx}
    def foot(x,h,z,plant="air"):
        level=(z==3863 and (abs(x-2160)<=2 or abs(x-2284)<=2 or x>2530)) or z>=3892
        corner=z==3863 and x in (2028,2384,2468)
        put(x,h-1,z,cut if level else "packed_mud",turf)
        if level:
            if plant!="air":put(x,h,z,"air",plant)
        elif corner:
            put(x,h,z,ash,plant)
            put(x,h+1,z,"stone_brick_slab")
        else:put(x,h,z,"mud_brick_slab" if x<2428 else "brick_slab",plant)
    for x in (*range(2028,2385),*range(2468,2537)):
        foot(x,64+sum(x>=k for k in (2084,2100,2117,2140)),3863,cover.get(x,"air"))
    for z in range(3864,3895):
        foot(2028,64+int(z>=3879),z)
        foot(2384,68-int(z>=3873),z,"grass" if z in (3868,3873,3885,3890) else "air")
        foot(2468,68-int(z>=3869),z,"grass" if z==3869 else "air")
    pending=[]
    for (x,y,z),(prior,value) in cells.items():
        p=(z-oz,y-low,x-ox)
        if A[p]==value:continue
        if A[p]!=prior:raise ValueError(("西渠南横沟",x,y,z,int(A[p]),prior))
        pending.append((p,value))
    for p,value in pending:A[p]=value
    return len(pending)


def _west_canal_spur(b):
    # 样086-4、097-2都见独立小方记北侧的坡脚指向西南。取两图重合的南段，
    # 东侧不连院墙，西侧不延至渠中。模型仅作低脊，避开殿后踏跺与渠边行地。
    shoulders=((2400,3633,5,10,1.8),(2403,3638,7,6,2.3),
               (2398,3642,5,8,2.7),(2394,3646,5,6,2.1),
               (2390,3649,5,5,1.7),(2386,3652,3,4,1.2))
    root=68
    for z in range(3623,3657):
        for x in range(2383,2411):
            h=round(max(k*(1-((x-a)/u)**2-((z-c)/v)**2) for a,c,u,v,k in shoulders))
            if h>0:
                b.fill(x,68,z,x,67+h,z,"dirt")
                b.set(x,68+h,z,"moss_block" if (x*3+z)%11==0 else "grass_block")
                if (x,z)==(2396,3642):
                    root=68+h
    # 土脊会抑制自动布树。原试装这株的树形为7号第11式，原位随坡抬根。
    # 只调用现有树形，不改全园植被。此为保留场景树，并非据画本定树种。
    from grove import tree as canopy
    from blockstates import string
    for dx,dy,dz,block in zip(*canopy(7,11)):
        # 西北梢仅收去遮到邻杉留地的叶片。
        if dx+dz < -7:
            continue
        b.set(2396+int(dx),root+int(dy),3642+int(dz),string(int(block)))


def outer_lane177(A,low,ox=0,oz=0):
    """展品三南界。夹垣东西两短排隔墙相错，沿用南夹门，路肩不抬高。"""
    from blockstates import sid
    edits={}
    def put(x,y,z,after,was="air"):
        p=(x,y,z)
        assert p not in edits,p
        edits[p]=(sid(was),sid(after))
    # 只换干地表层。守住门座、房外石路的标高和两侧土冈。
    moss={(2599,3739),(2595,3740),(2622,3714),(2629,3716),(2626,3717),
          (2635,3721),(2634,3720),(2631,3722),(2642,3722),(2638,3742),(2640,3742),
          (2644,3742),(2637,3743),(2643,3743)}
    coarse={(2587,3738),(2590,3739),(2594,3739),(2602,3739),(2596,3740),
            (2627,3714),(2628,3722),(2627,3723),(2637,3721)}
    def bed(x,z,stone="tuff"):
        src="moss_block" if (x,z) in moss else "coarse_dirt" if (x,z) in coarse else "grass_block[snowy=false]"
        put(x,68,z,stone,src)

    # 西排原三格。整条阶基外沿及檐墙下收石，门柱接梁。保留房后巷路。
    for x in range(2587,2606):
        for z in range(3739,3748):
            if x in (2587,2588,2604,2605) or z in (3739,3740,3746,3747):
                bed(x,z)
    for x in (2588,2593,2599,2604):
        for z in (3740,3746):
            put(x,73,z,"stripped_spruce_log","spruce_planks")
    for x in (2593,2599):
        put(x,75,3743,"stripped_spruce_log")
    for x,z in ((2587,3738),(2605,3738),(2586,3747),(2606,3747)):
        bed(x,z,"andesite")
        put(x,69,z,"andesite_slab")
    # 两处门坪端头各断两格，顺原九格路面收口。
    for z in (3721,3722,3742,3743):
        for x in range(2636,2645):
            bed(x,z,"stone_bricks" if x in (2636,2644) else
                "polished_andesite" if (x+z)%3 else "andesite")
    for x in range(2626,2636):
        bed(x,3722,"andesite")
    for x in (2626,2627,2628,2629):
        bed(x,3723,"andesite")
    for x in (2634,2635):
        bed(x,3720,"tuff")
    for x in range(2629,2636):
        bed(x,3721,"stone_bricks" if x in (2629,2635) else "andesite")

    # 内排与外排不共门。三小格东尾浅出一笔，从东间借入。柱网及灰瓦为推拟。
    room={}
    for x in range(2621,2636):
        for z in range(3714,3721 if x<=2633 else 3720):
            bed(x,z)
            room[x,69,z]="andesite" if x in (2621,2635) or z in (3714,3720) else "stone_bricks"
    for x in (2626,2627,2628):
        bed(x,3721,"tuff")
        room[x,69,3721]="stone_brick_stairs[facing=north]"
    col="stripped_spruce_log"
    tie="dark_oak_log[axis=x]"
    beam="dark_oak_log[axis=z]"
    tile="deepslate_tiles"
    half="deepslate_tile_slab"
    for x in range(2622,2633):
        for z in (3715,3720):
            room[x,73,z]=tie
            if x in (2622,2625,2629,2632):
                room[x,70,z]="polished_andesite"
                room[x,71,z]=room[x,72,z]=col
            elif z!=3720 or not 2626<=x<=2628:
                room[x,70,z]="stone_bricks"
                room[x,71,z]="spruce_planks"
                room[x,72,z]="white_stained_glass" if z==3720 or x in (2626,2628) else "spruce_planks"
    for x in (2622,2625,2629,2632):
        for z in range(3716,3720):
            room[x,73,z]=beam
            if x==2622 or x==2632 and z>=3718:
                room[x,70,z]="stone_bricks"
                room[x,71,z]=room[x,72,z]="white_terracotta"
        for z in (3717,3718):
            room[x,74,z]=col
    room[2625,72,3717]="lantern[hanging=true]"
    for z in range(3715,3719):
        for x in (2633,2634):
            if x==2634 or z in (3715,3718):
                room[x,70,z]="stone_bricks"
                room[x,71,z]=room[x,72,z]=col if x==2634 and z in (3715,3718) else "spruce_planks"
                room[x,73,z]=beam if x==2634 else tie
    room[2634,72,3717]="white_stained_glass"
    for x in range(2633,2636):
        for z in range(3714,3720):
            room[x,74,z]=half if z in (3714,3719) else tile
    for x in range(2621,2634):
        for z in range(3714,3722):
            if z in (3714,3721):
                room[x,74,z]=half
            elif z in (3715,3720):
                room[x,74,z]=tile
            else:
                if z in (3716,3719):
                    room[x,74,z]=tile
                    room[x,75,z]=half
                else:
                    room[x,75,z]=tile
                    room[x,76,z]="polished_deepslate_slab"
        if x in (2622,2625,2629,2632):
            for z in (3714,3721):
                room[x,73,z]="dark_oak_slab[type=top]"
    plants={(2627,69,3716):"fern",(2623,69,3717):"grass",(2626,69,3721):"grass"}
    for p,v in room.items():
        put(*p,v,plants.get(p,"air"))
    pending=[]
    for (x,y,z),(prior,value) in edits.items():
        p=(z-oz,y-low,x-ox)
        if A[p]==value:continue
        if A[p]!=prior:raise ValueError(("南夹门内外短排",x,y,z,int(A[p]),prior))
        pending.append((p,value))
    for p,value in pending:A[p]=value
    return len(pending)


def _west_canal_outwork136(b):
    # 展品3、书00005462与两期样图。内渠湾向东探至小殿南，南尖止于墙内。
    # 保留墙内余地，不把外沟短桥移入内渠，不穿墙。
    for z,end in enumerate((2383,2388,2393,2400,2403,2405,2406,2407,
                            2407,2407,2406,2406,2404,2400,2395,2391,2388),3686):
        b.water(2378 if z<3689 else 2380,z,end,z)
    for z,(a,c) in enumerate(((2372,2379),(2372,2378),(2373,2378),
                              (2373,2378),(2374,2378),(2374,2377),(2375,2377)),3710):
        b.water(a,z,c,z)
    # 东岸回折处收几块露石。保留北坡、南阶及旧长冈。
    for x,z in ((2406,3691),(2407,3692),(2408,3694),(2408,3697),
                (2407,3698),(2405,3699),(2401,3700),(2396,3701)):
        b.fill(x,64,z,x,65,z,"tuff")
        b.set(x,66,z,"mossy_cobblestone" if z%3 else "stone")
    # 旧场前路在 X2444 截止，循冈北干地缩为窄径，向北绕水到殿阶。
    for x in range(2416,2444):
        c=3704 if x>=2430 else round(3697+(x-2416)*.5)
        for z in range(c-1,c+2):
            b.set(x,68,z,"andesite" if z==c or (x+2*z)%4==0 else "gravel")
    b.fill(2415,68,3682,2417,68,3698,"gravel")
    b.fill(2416,68,3683,2416,68,3697,"andesite")
    b.fill(2402,68,3682,2415,68,3684,"gravel")
    b.fill(2402,68,3683,2416,68,3683,"andesite")
    b.fill(2399,68,3680,2401,68,3682,"andesite")
    b.set(2401,68,3683,"andesite")  # G1301 原草地脚位不换材

    # 西南角墙内外各一短排，外排略东移。夹墙西外另有三格横屋，不压南夹门。
    # 仅取横格及内外关系。进深、开门、灰瓦、尾间的隔扇和夜灯按小房推拟。
    for x,z in ((2338,3709),(2345,3732),(2596,3743)):
        hall(b,x,69,z,17,7,bays=3,h=6,base=1,style="service",
             roof="gable",overhang=1,interior=False)
        t=Room(b,x,z,"s")
        t.fill(-2,70,-3,2,70,-3,STONE)
        t.fill(-2,71,-3,2,73,-3,"white_terracotta")
        t.fill(-1,72,-3,1,73,-3,"white_stained_glass_pane")
        t.fill(-2,74,-3,2,74,-3,"dark_oak_log[axis=x]")
        for j in (-3,3):
            t.fill(j,70,-2,j,73,-1,"spruce_planks")
            t.fill(j,70,2,j,73,2,"stripped_spruce_log")
            t.fill(j,73,0,j,73,1,"dark_oak_log[axis=z]")
        t.fill(-2,74,0,2,74,0,"dark_oak_log[axis=x]")
        t.put(0,73,0,"lantern[hanging=true]")
        t.fill(-2,69,-5,2,69,-5,"air")
        t.fill(-2,68,5,2,68,6,"andesite")
    b.fill(2338,68,3715,2364,68,3716,"andesite")
    b.fill(2344,68,3739,2346,68,3748,"andesite")
    b.fill(2595,68,3750,2597,68,3757,"andesite")

    # 横石路接南夹门外原铺面西缘。丁口向南对外沟，裁段末端渐收。
    center=2428
    def pave(x,z,edge):
        stone=("andesite",PALE,"polished_andesite","stone","andesite")[(3*x+z+z//3)%5]
        b.set(x,68,z,STONE if edge else stone)
    for x in range(2272,2636):
        c=round(3748+(x-2272)*12/363)
        width=min(3,1+(x-2272)//7)
        for j in range(-width,width+1):
            if x<2288 and (x<2279 or (x+3*j)%5==0):
                b.set(x,68,c+j,"coarse_dirt" if (x+j)%3 else "gravel")
            else:
                pave(x,c+j,abs(j)==width)
    # 接缝占地会令自动道路向内退两格。原样复铺 studyJ 南夹门外这一段，
    # 保留 1364 线原脚下材质。横石路东续仍由 bend144 从 X2645 接出。
    old_pad=("sbpsaapda","dssppddsb","pspbpdpbp","pbdapbpps","ddaspaass",
             "absppbssp","dasdsssad","dasaapsps","bssddpdas","sbbbasbsd",
             "ddapbsapp","bsdpppbbs","ppbdbspss","spbspbapa","dpbssppbs",
             "psbsdpbbp","basdapssa","pdspbspba","aasppasss","apaaspspd",
             "pappsbsas","-abadpdd-","-ppaaasd-","--sasda--","----p----")
    coats=dict(s="stone",b=STONE,p=PALE,a="andesite",d="polished_andesite")
    for z,row in enumerate(old_pad,3744):
        for x,key in enumerate(row,2636):
            if key!="-":
                b.set(x,68,z,coats[key])
    for z in range(3753,3890):
        if 3813<=z<=3851:
            continue
        w=3+max(0,3759-z)//2 if z<3884 else 2
        for j in range(-w,w+1):
            if z>=3880 and (z>3884 or (z+j)%3==0):
                b.set(center+j,68,z,"gravel" if j%2 else "coarse_dirt")
            else:
                pave(center+j,z,abs(j)==w and z>=3756)

    # 外沟两头展宽的短接。原水宽十九格，整跨留空，桥孔、券石和栏为推拟。
    b.water(center-8,3823,center+8,3841)
    for dz in range(-19,20):
        z=3832+dz
        d=abs(dz)
        width=min(6,4+max(0,d-8)//2)
        rise=0 if d>=16 else 1 if d>=14 else 2 if d>=10 else 3 if d>=8 else 4
        y=68+rise//2
        bottom=66 if d>=9 else 67 if d>=7 else 68 if d>=5 else 69
        for j in range(-width,width+1):
            x=center+j
            edge=abs(j)==width
            b.fill(x,bottom,z,x,y,z,STONE)
            b.set(x,y,z,"polished_andesite" if edge or d in (7,10,13) else
                  PALE if (x+3*z)%4 else "andesite")
            if rise%2:
                b.set(x,y+1,z,"smooth_stone_slab")
            if edge and d<=14:
                post=d in (0,6,10,14)
                b.set(x,y+1,z,"chiseled_stone_bricks" if post else "andesite")
                b.set(x,y+2,z,"polished_andesite" if post else "stone_brick_slab")
                if post:
                    b.set(x,y+3,z,"smooth_stone_slab")


def _west_water_court(b):
    _west_canal_spur(b)
    # 样086-4、097-2与图68。夹在西渠与两庙间的两处方记须分开。
    # 样097-2西脊为连续山嘴，样086-4在中偏北处断开。按后者留一横口。
    # 两串短脊只占平地，南端收在原岸前横路以北，未接到墙外水沟。
    for knots in (((2485,3609,1),(2484,3617,3),(2483,3626,3),(2481,3633,0)),
                  ((2484,3641,0),(2485,3648,3),(2483,3657,4),
                   (2485,3664,3),(2483,3672,3),(2482,3678,0))):
        for (a,z0,h0),(c,z1,h1) in steps(knots):
            for v in range(z0,z1):
                f=(v-z0)/(z1-z0)
                center=a+f*(c-a)
                high=h0+f*(h1-h0)
                for u in range(2478,2491):
                    h=round(high-.74*abs(u-center))
                    if h<=0:
                        continue
                    if h>1:
                        b.fill(u,69,v,u,67+h,v,"dirt")
                    b.set(u,68+h,v,"grass_block" if (u+2*v)%7 else "moss_block")
    # 展品3北列可数五格。沿用院的占地和南门推拟，不据签拟室内。
    # 不沿用通用水神塑像，也不把这座无题院子定成另一所水神庙。
    x,z=2452,3662
    wall(b,x-13,69,z-6,x+13,z-6,height=4)
    for d in (-1,1):
        wall(b,x+d*13,69,z-6,x+d*13,z+17,height=4)
        wall(b,x+d*13,69,z+17,x+d*2,z+17,height=4)
    # 北排房进深约占院深三成。背墙不穿，南面正中入。
    t=house(b,677,1203.5,25,7,5,None,style="service",roof="gable",h=7)
    t.fill(-2,70,-3,2,70,-3,STONE)
    t.fill(-2,71,-3,2,74,-3,"white_terracotta")
    # 撤北踏跺，门前仅以甬道接北屋。暂不定有无看守、备牲、厨役等用途。
    t.fill(-3,69,-5,3,69,-5,"air")
    t.fill(-1,68,6,1,68,19,"andesite")
    t.fill(-2,68,17,2,68,17,PALE)
    for i in (-2,2):
        t.put(i,69,17,PALE)
        t.fill(i,70,17,i,72,17,"stripped_spruce_log")
    t.fill(-3,73,17,3,73,17,"dark_oak_log[axis=x]")
    t.fill(-3,74,17,3,74,17,"deepslate_tiles")
    for v in (16,18):
        t.fill(-3,73,v,3,73,v,"deepslate_tile_slab[type=top]")
    # 临水单间小殿按院刊页118、121的周围廊试复。两处图面未题名，
    # 关帝庙的确切落点待考，殿中只留素案，不拟神像或额文。
    x,z=2400,3667
    hall(b,x,69,z,17,15,bays=1,h=8,base=1,style="temple",overhang=2,interior=False)
    t=Room(b,x,z,"s")
    t.fill(-8,70,-7,8,75,7,"air")
    for d in (-1,1):
        t.fill(-8,75,7*d,8,75,7*d,GREEN)
        t.fill(8*d,75,-7,8*d,75,7,GREEN)
        t.fill(8*d,76,-7,8*d,76,7,"dark_oak_log[axis=z]")
        # 槛墙与窗格位于内檐，不封两山。
        t.fill(5*d,70,-4,5*d,70,4,STONE)
        t.fill(5*d,71,-4,5*d,74,4,"white_terracotta")
        t.fill(5*d,72,-2,5*d,73,2,"white_stained_glass_pane")
        t.fill(5*d,71,0,5*d,74,0,"mangrove_planks")
        t.fill(5*d,75,-7,5*d,75,7,"dark_oak_log[axis=z]")
        t.fill(-8,75,4*d,8,75,4*d,"dark_oak_log[axis=x]")
        for v in (-7,-4,0,4,7):
            t.put(8*d,70,v,"smooth_sandstone")
            t.fill(8*d,71,v,8*d,74,v,RED)
        for v in (-7,-4,4,7):
            t.put(5*d,70,v,"smooth_sandstone")
            t.fill(5*d,71,v,5*d,74,v,RED)
        t.fill(d*2,70,4,d*4,74,4,"mangrove_planks")
        t.fill(d*3,72,4,d*4,73,4,"white_stained_glass_pane")
        t.fill(d*2,71,4,d*2,74,4,RED)
        t.put(5*d,74,5,"dark_oak_stairs[facing=north,half=top]")
    t.fill(-4,70,-4,4,70,-4,STONE)
    t.fill(-4,71,-4,4,74,-4,"red_terracotta")
    t.fill(-2,70,-2,2,70,-2,INK)
    t.fill(-1,74,4,1,74,4,GREEN)
    t.fill(-1,68,10,1,68,12,"andesite")


def canal_turn175(A,low,ox=0,oz=0):
    """西渠内排东附间、墙内南尖至殿后周廊。沿原有坡阶补接，形制推拟。"""
    from blockstates import sid
    edits={}
    def put(x,y,z,after,was="air"):
        p=(x,y,z)
        assert p not in edits,p
        edits[p]=(sid(was),sid(after))

    turf="grass_block[snowy=false]"
    def shoulder(x,y,z,was=turf,top='andesite_slab'):
        # y 为原脚高，原石与水下地层不下挖。
        if was in (turf,"coarse_dirt","gravel"):
            put(x,y-1,z,"tuff" if (x+z)%3 else "andesite",was)
        put(x,y,z,top)
    moss="mossy_cobblestone_slab"
    # 展品三西角内排东尽间，北缩南齐。收共用山墙下的旧草层，不占 X2350 山脚。
    # 原 passage179 的前值和东挑都保留，补接里侧的梁和出檐木。
    for z in range(3707,3714):
        for x in (2346,2347):
            put(x,68,z,"stone_bricks" if x==2346 else "andesite",turf)
    for x in (2347,2349):
        for z in (3707,3713):
            put(x,73,z,"dark_oak_slab[type=top]")
    for z in range(3709,3712):
        put(2347,73,z,"dark_oak_log[axis=z]")
    for z in (3706,3707):
        shoulder(2348,69,z,top="polished_andesite_slab")
    shoulder(2349,69,3714,top="polished_andesite_slab")
    for x in (2352,2353,2359):
        shoulder(x,69,3712,top=moss if x==2353 else "andesite_slab")

    # 西南一支止于墙内。只修干岸侧向半步，岭口贴旧坡，避开夹路与原阶。
    shoulder(2374,68,3717,"tuff")
    shoulder(2383,68,3717,top=moss)
    shoulder(2386,68,3712)
    shoulder(2386,67,3706,top=moss)
    shoulder(2393,67,3703)
    shoulder(2404,67,3688,"coarse_dirt",moss)
    for x in (2398,2399):
        shoulder(x,68,3684,"cobblestone",moss if x==2398 else "andesite_slab")
        shoulder(x,67,3686,turf if x==2398 else "tuff")
    shoulder(2401,68,3685,"stone")
    shoulder(2401,67,3687,"gravel",moss)
    for x in (2405,2406):
        shoulder(x,68,3686,"tuff" if x==2405 else "cobblestone")

    # 殿后山嘴三层缓脊。只在原折坡嵌散步石，树下原根与高脊不降。
    for x in (2397,2398):
        shoulder(x,69,3650,top=moss if x==2398 else "andesite_slab")
        shoulder(x,70,3648,top=moss if x==2397 else "andesite_slab")
    shoulder(2397,71,3644,"moss_block",moss)
    shoulder(2399,71,3644)
    # 山嘴下两圈框。内殿后壁不穿；承前后檐柱间小枋，檐角延到原出头。
    for x in (2395,2405):
        for z in (3661,3662,3672,3673):
            put(x,76,z,"dark_oak_log[axis=z]")
        for z in (3661,3673):
            face="north" if z==3661 else "south"
            put(x,74,z,"dark_oak_stairs[facing="+face+",half=top]")
    for x in (2392,2408):
        for z in (3661,3673):
            face="north" if z==3661 else "south"
            put(x,74,z,"dark_oak_stairs[facing="+face+",half=top]")
    # 外圈台明四边和后墙基脚。保留已落柱的各点，前面中开三格仍照旧。
    for x in range(2391,2410):
        for z in (3659,3675):
            put(x,68,z,"stone_bricks" if x in (2391,2409) else "tuff",turf)
    for x in (2391,2409):
        for z in range(3660,3675):
            put(x,68,z,"tuff",turf)
    for x in range(2396,2405):
        put(x,68,3663,"stone_bricks",turf)
    pending=[]
    for (x,y,z),(prior,value) in edits.items():
        p=(z-oz,y-low,x-ox)
        if A[p]==value:continue
        if A[p]!=prior:raise ValueError(("绮春园西渠坡脚",x,y,z,int(A[p]),prior))
        pending.append((p,value))
    for p,value in pending:A[p]=value
    return len(pending)


def west_canal_sill166(A,low,ox=0,oz=0):
    """绮春园西渠旁小殿。总装山面完成后收周廊内枋、阶脚及西北坡肩。"""
    from blockstates import sid
    edits={}
    def put(x,y,z,after,was="air"):
        p=(x,y,z)
        assert p not in edits,p
        edits[p]=(sid(was),sid(after))

    # 展品三的两重框。原两圈柱网和内殿北壁不变，后阶只通周廊。
    # 柱根垫石、阶下衬石、象眼边石依现存体量推拟，旧路脚高不变。
    turf="grass_block[snowy=false]"
    for x in (2392,2395,2405,2408):
        for z in (3660,3663,3671,3674):
            put(x,68,z,"stone_bricks",turf)
    for s in (-1,1):
        z=3667+9*s
        for u in range(-4,5):
            put(2400+u,68,z,"andesite",turf)
            if abs(u)==4:
                put(2400+u,69,z,"polished_andesite_slab")
            elif s<0 or abs(u)>1:
                put(2400+u,68,z+s,"andesite",turf)

        # 比照南侧穿枋，后檐收进两山。内柱上短柱托脊，接山尖板底。
        for i in (6,7):
            put(2400+s*i,76,3663,"stripped_mangrove_log[axis=x]")
            put(2400+s*i,77,3667,"dark_oak_log[axis=x]")
        x=2400+s*5
        for v in (-2,2):
            put(x,78,3667+v,"stripped_mangrove_log")
        for v in range(-2,3):
            put(x,79,3667+v,"dark_oak_log[axis=z]")

    # 山嘴只顺已有的两道等高折边露石，非考定磴道。保留两瓣之间的土面。
    for x,y,z,face in ((2394,69,3652,"mossy_cobblestone"),(2393,69,3652,"andesite"),
                       (2392,69,3653,"cobblestone"),(2393,70,3649,"cobblestone"),
                       (2392,70,3649,"mossy_cobblestone"),(2389,70,3651,"andesite"),
                       (2390,70,3651,"cobblestone"),(2389,69,3654,"andesite"),
                       (2388,69,3654,"mossy_cobblestone")):
        put(x,y-1,z,"tuff",turf)
        put(x,y,z,face+"_slab")
    pending=[]
    for (x,y,z),(prior,value) in edits.items():
        p=(z-oz,y-low,x-ox)
        if A[p]==value:continue
        if A[p]!=prior:raise ValueError(("西渠旁小殿",x,y,z,int(A[p]),prior))
        pending.append((p,value))
    for p,value in pending:A[p]=value
    return len(pending)


def _west_canal_frames144(b):
    """展品3西南角，渠口独座与东院横屋。以重线分内外柱列，不据模糊签定神祇或用途。"""
    # 西座外沿两山只见两端及内圈伸出线。撤山面中央多出的一对柱，保留原内圈。
    # 穿枋与短撑承托前后挑檐，朝南留正中三格，原素案改以木足承面。
    x,z=2400,3667
    t=Room(b,x,z,"s")
    cross="dark_oak_log[axis=x]"
    tie="dark_oak_log[axis=z]"
    for s in (-1,1):
        t.fill(8*s,70,0,8*s,74,0,"air")
        t.fill(8*s,75,-3,8*s,75,3,tie)
        t.fill(-5,76,4*s,5,76,4*s,cross)
        t.fill(5*s,76,-3,5*s,76,3,tie)
        for a in (-1,1):
            t.put(s*8,74,a*3,"dark_oak_stairs[facing="+("south" if a>0 else "north")+",half=top]")
            t.put(s*7,74,a*4,"dark_oak_stairs[facing="+("east" if s>0 else "west")+",half=top]")
            t.put(s*5,74,a*5,"dark_oak_stairs[facing="+("north" if a>0 else "south")+",half=top]")
            t.put(s*5,77,a*4,RED)
            t.put(s*4,74,a*7,"dark_oak_stairs[facing="+("east" if s>0 else "west")+",half=top]")
        t.fill(s*5,77,-3,s*5,77,3,tie)
        t.fill(2*s,71,3,2*s,73,3,"dark_oak_trapdoor[facing="+("east" if s>0 else "west")+",open=true]")
    for a in (-4,4):
        t.fill(-4,77,a,4,77,a,cross)
    # 后槽素案另出窄沿，案后板壁不置匾、像或神牌。
    t.fill(-2,71,-2,2,71,-2,"dark_oak_slab")
    t.fill(-1,70,-2,1,70,-2,"air")
    t.fill(-3,71,-4,-3,74,-4,RED)
    t.fill(3,71,-4,3,74,-4,RED)
    t.fill(-2,74,-4,2,74,-4,cross)
    t.fill(-3,74,4,3,74,4,GREEN)
    # 东院。展品3内幅约 (681..723,2131..2150) 的北屋有五格及前后窄带。
    # 复用原五间与墙址，前后各出两格柱距，前檐留步廊，后窄带作室内通道。
    # 两端山墙与院垣相接，后壁紧邻院墙，不设通向山外的后门。
    cols=(2440,2445,2449,2455,2459,2464)
    wood="stripped_spruce_log"
    for c in (3657,3667):
        b.fill(2440,69,c,2464,69,c,"andesite")
        b.fill(2440,75,c,2464,75,c,cross)
        for u in cols:
            b.set(u,70,c,PALE)
            b.fill(u,71,c,u,74,c,wood)
            for j in (-1,1):
                if 2440<u+j<2464:
                    b.set(u+j,74,c,"dark_oak_stairs[facing="+("west" if j>0 else "east")+",half=top]")
        for u in (2440,2464):
            b.set(u,75,c-1 if c>3662 else c+1,tie)
    for u in (2440,2464):
        for c in (3658,3666):
            b.set(u,70,c,STONE)
            b.fill(u,71,c,u,74,c,"white_terracotta")
        b.set(u,74,3666,tie)
    for lo,hi in steps(cols):
        b.fill(lo+1,70,3657,hi-1,70,3657,STONE)
        b.fill(lo+1,71,3657,hi-1,74,3657,"white_terracotta")
        b.fill(lo+1,74,3659,hi-1,74,3659,cross)
        b.fill(lo+1,71,3659,hi-1,71,3659,WOOD)
        b.fill(lo+1,72,3659,hi-1,73,3659,"white_stained_glass_pane")
    for s in (-1,1):
        # 按中缝分前堂和两梢，后槽两口互通；截断高度和板扇形式为推拟。
        u=2452+5*s
        b.fill(u-1,70,3659,u+1,73,3659,"air")
        a=2452+7*s
        for c in (3660,3664):
            b.set(a,70,c,STONE)
            b.fill(a,71,c,a,73,c,WOOD)
        b.fill(a,74,3660,a,74,3664,tie)
        b.set(a,73,3661,"spruce_stairs[facing=north,half=top]")
        b.set(a,73,3663,"spruce_stairs[facing=south,half=top]")
        b.fill(2452+2*s,70,3665,2452+2*s,73,3665,wood)
        b.fill(2452+2*s,71,3664,2452+2*s,73,3664,"spruce_trapdoor[facing="+("east" if s>0 else "west")+",open=true]")
        b.set(2452+s*10,75,3666,tie)
        b.set(2452+s*10,74,3666,"lantern[hanging=true]")
        b.fill(2452+s*5,75,3662,2452+s*5,76,3662,"chain[axis=y]")
        b.set(2452+s*5,74,3662,"lantern[hanging=true]")
    # 踏面外移一格，随门洞与院中甬道收至三格。
    b.fill(2451,69,3668,2453,69,3668,"stone_brick_stairs[facing=north]")


def west_temple(b):
    # 样086-4、097-2两院北墙齐，东门比西门靠南。
    # 样式雷图解读及《圆明园匾额略节》见故宫博物院院刊2012年第3期，页118。
    for east,u in ((True,710),(False,696)):
        land(b,u-7,1193,u+7,1209)
        south=1209 if east else 1207
        fence(b,(u-2.25,south),(u-7,south),(u-7,1193),
              (u+7,1193),(u+7,south),(u+2.25,south),c="red")
        path(b,(u,1195),(u,1214))
        path(b,(u,1206),(u,1210),w=7)
        river_gate(b,u,south)
        v=1200 if east else 1196
        t=shrine(b,u,v,25,15,3,None)
        lintel(b,t.x,78,t.z+7,"宅神天沼" if east else "朝宗廣運")
        water_rites(t,not east)
        for side in (-1,1):
            if east:
                # 贾珺图十五北山墙齐，西屋略长。三间相向，夹院甬道仍直通两边明间。
                half=8 if side<0 else 7
                wing=house(b,u+4.75*side,1193.75+half/4,2*half+1,9,3,None,
                           style="temple",f="w" if side>0 else "e",roof="gable")
                _water_wing_back(wing,half,True)
                path(b,(u,1195.75),(u+3.25*side,1195.75),w=3)
            else:
                # 图十五左右朵殿后檐与正殿齐，南面缩进。间数取图说三间。
                # 朵殿外柱距取正殿约半，内山仍邻正殿。进深与北线不动。
                wing=house(b,u+4.75*side,1195.25,13,9,3,None,style="service",
                           h=6,roof="gable")
                _water_wing_back(wing,6,False)
            # 礼器准备位置未载，暂在附房靠边设器案，不增配祀神位。
            for k in (-1,1):
                x=((half-2) if east else 4)*k
                wing.fill(x,70,-1,x,70,1,INK)
                if side>0:
                    for j in (-1,1):
                        wing.put(x,71,j,"flower_pot")
                else:
                    wing.put(x,71,0,"yellow_carpet" if k>0 else "red_carpet")
            tree(b,u+side*4,1205 if east else 1202,"spruce")
    path(b,(675,1214),(715,1214))
    _west_water_court(b)
    _west_canal_outwork136(b)
    _west_canal_frames144(b)
    land(b,719,1169,726,1188)
    lingxu(b)
    _south_folded_range(b)
    rock(b,689,1185,8,9)
    _river_enclosure122(b)


def _river_enclosure122(b):
    # 588 页101两院详图，样099-1东缘有夹墙。南门仍按样086-4一前一后。
    # 东墙外单线南达大墙，北端随原斜路南让五格。大墙基座由 enclosure 单独写。
    wall(b,2613,69,3625,2619,3625,color="red")
    wall(b,2619,69,3625,2619,3730,color="red")
    wall(b,2613,69,3676,2618,3676,color="red")
    b.fill(2619,70,3731,2619,72,3731,"red_terracotta")
    b.set(2619,73,3731,"deepslate_tiles")
    b.set(2619,74,3731,"deepslate_tile_slab")
    # 详图西排两端、东配屋北山与外墙相接。台沿保留，墙在台石上收头。
    for x in (2501,2502,2554,2555):
        if not b.get(x,69,3625):
            b.set(x,69,3625,STONE)
        b.fill(x,70,3625,x,72,3625,"red_terracotta")
        b.set(x,73,3625,"deepslate_tiles")
        if x in (2501,2555):
            b.set(x,74,3625,"deepslate_tile_slab")
    for x in (2561,2607):
        b.set(x,69,3621,STONE)
        for z in (3621,3622):
            b.fill(x,70,z,x,72,z,"red_terracotta")
            b.set(x,73,z,"deepslate_tiles")
        b.set(x,74,3621,"deepslate_tile_slab")
    # 两厢山墙外端止于边墙，内端止于正殿后檐角。东短西长，不在北墙再排一进。
    for x1,x2,z in ((2557,2560,3639),(2608,2611,3637)):
        wall(b,x1,69,z,x2,z,color="red")
    for x,z0 in ((2570,3639),(2598,3637)):
        for z in range(z0,3641):
            if not b.get(x,69,z):
                b.set(x,69,z,STONE)
            b.fill(x,70,z,x,72,z,"red_terracotta")
            b.set(x,73,z,"deepslate_tiles")
        b.set(x,74,3640,"deepslate_tile_slab")
    for x in (2571,2597):
        b.fill(x,71,3640,x,72,3641,"red_terracotta")
        b.fill(x,73,3640,x,73,3641,"deepslate_tiles")
        b.fill(x,74,3640,x,74,3641,"deepslate_tile_slab")
    # 门枕、抱框、仰瓦与侧收门扇为推拟。沿墙不另起独立门楼。
    def wicket(x,z,f,outer=False):
        t=Room(b,x,z,f)
        t.fill(-1,68,-1,1,68,1,PALE)
        t.fill(-1,69,-1,1,72,1,"air")
        for j in (-2,2):
            t.put(j,69,0,"chiseled_stone_bricks")
            t.fill(j,70,0,j,72,0,RED)
            if not outer:
                t.put(j,69,1,"smooth_stone_slab")
            t.fill(j,69,-1,j,71,-1,"mangrove_planks")
            t.put(j,72,-1,"dark_prismarine")
        t.fill(-2,72,0,2,72,0,"dark_oak_log[axis="+("z" if f=="w" else "x")+"]")
        for j in range(-3,4):
            for k in (-1,1):
                t.put(j,73,k,"deepslate_tiles" if abs(j)==3 else "deepslate_tile_slab")
            t.put(j,73,0,"deepslate_tiles")
            t.put(j,74,0,RIM if abs(j)==3 else "deepslate_tile_slab")
        if outer:
            t.put(0,72,1,"lantern[hanging=true]")
    # 侧门按图在西垣偏南，院间门再偏南。门前短径向两边甬道收口。
    for x,z in ((2500,3656),(2556,3668)):
        for k in (-1,0,1):
            b.fill(x-5,68,z+k,x+5,68,z+k,"andesite" if not k else "gravel")
        wicket(x,z,"w")
    # 北边短口从简，入后院既有横道。夹墙南端小口与垣门相互错开。
    b.fill(2583,68,3617,2585,68,3627,"andesite")
    wicket(2584,3620,"n")
    b.fill(2614,68,3672,2616,68,3689,"andesite")
    wicket(2615,3676,"s")
    wicket(2619,3689,"w",True)
    # 山路曾横穿祠东墙，改沿墙外走。保留凌虚亭旧线在南端折入的位置与标高。
    b.fill(2622,68,3665,2624,68,3689,"andesite")
    b.fill(2621,68,3688,2622,68,3689,"andesite")
    b.fill(2617,68,3688,2617,68,3692,"andesite")
    b.fill(2604,68,3691,2618,68,3692,"andesite")
    b.fill(2603,68,3692,2605,68,3703,"andesite")
    # 样097-2、086-4及卷首图共见场南长冈。填实低鞍，土脊两肩从旧脊顶起伏收低。
    knots=((2389,3710,1,3),(2395,3711,2,5),(2414,3712,2,5),
           (2433,3711,3,5),(2444,3714,2,4),(2470,3714,2,5),(2498,3715,3,5),(2504,3715,3,5),(2513,3716,3,6),
           (2523,3718,2,5),(2534,3717,3,6),(2542,3716,3,6),
           (2553,3718,2,5),(2565,3718,3,6),(2575,3719,3,5),(2580,3720,2,5),
           (2593,3721,2,4),(2606,3722,1,3))
    for (a,v,m,w),(u,t,n,r) in steps(knots):
        for x in range(a,u):
            k=(x-a)/(u-a)
            z0=v+(t-v)*k+.36*sin(x*.64)
            for z in range(3706 if x<2442 else 3709,3726):
                h=round((m+(n-m)*k)*(1-(abs(z-z0)/(w+(r-w)*k))**1.65))
                if (x,z)==(2567,3714):h=1
                if h>0:
                    b.fill(x,68,z,x,67+h,z,"dirt")
                    b.set(x,68+h,z,"grass_block" if (3*x+z)%9 else "moss_block")
    # 原自动布树受墙和山影响，保留这四株的坐标和树形，不据此推断树种。
    from grove import tree as canopy
    from blockstates import string
    for x,z,kind in ((2395,3711,6),(2607,3718,0),(2622,3647,0),(2567,3714,7)):
        foot=next(y for y in range(72,67,-1) if y==68 or b.get(x,y,z))
        for dx,dy,dz,block in zip(*canopy(kind,12)):
            a,y,c=x+int(dx),foot+int(dy),z+int(dz)
            if not b.get(a,y,c):
                b.set(a,y,c,string(int(block)))
    # 东堤脚附石，截在已知陆界内，贴东崖只换表土，水侧不伸平台或造舟埠。
    for lo,hi in ((3529,3547),(3569,3587)):
        for z in range(lo,hi+1):
            edge=2648
            for y in range(64,69):
                if (z+3*y)%13 in (3,7) and y not in (64,68):
                    continue
                b.set(edge,y,z,("tuff","andesite","stone","mossy_cobblestone")[(z//3+y+z%5)%4])
            if z in (3531,3532,3538,3543,3544,3545,3547,3572,3573,3576,3583):
                b.set(2647,64,z,"tuff")
                b.set(2647,68,z,"andesite")
                b.set(edge,69,z,"andesite_slab" if z%3 else "stone_slab")


def _south_folded_range(b):
    # 588 卷首，样097-2、086-4。由西至东二折一凹，屋南另有墙边短列。
    # 仅取实线轮廓。细双线暂按低檐游廊处理，柱距、门位与洄游做法推拟。
    west=[(2799,3639),(2813,3639),(2813,3649),(2828,3649)]
    east=[(2848,3649),(2855,3649),(2855,3646),(2861,3646),(2861,3654),(2863,3654)]
    pads={}
    def shoulder(x,z,r,s):
        # 按每段台明向外收坡，廊下随折线走，不把两折间填成一座大台。
        for i in range(x-r-6,x+r+7):
            for k in range(z-s-6,z+s+7):
                d=hypot(max(abs(i-x)-r,0),max(abs(k-z)-s,0))
                y=72-int(.9*d+((i*11+k*17)%13)/20)
                if y>=68:
                    pads[i,k]=max(pads.get((i,k),67),y)
    for x,z,r,h in ((2785,3630,8,4),(2796,3636,4,4),(2838,3649,10,5),
                    (2838,3642,4,3),(2870,3654,8,4),(2883,3657,6,4)):
        shoulder(x,z,r,h)
    for run in (west,east):
        for (x,z),(u,v) in steps(run):
            shoulder((x+u)//2,(z+v)//2,(abs(x-u)+1)//2+1,(abs(z-v)+1)//2+1)
    for (x,z),y in pads.items():
        if x>=2880 and z>=3651 and x+z>6551:continue
        if y>68:
            b.fill(x,68,z,x,y-1,z,"dirt")
        b.set(x,y,z,"tuff" if y<72 and (x*19+z*7)%23<3 else "grass_block")
    for run in (west,east):
        for (x,z),(u,v) in steps(run):
            gallery(b,x,73,z,u,v,width=3)
    def room(x,z,w,d,bays,h=6,front="n"):
        hall(b,x,73,z,w,d,bays=bays,h=h,base=1,style="service",roof="gable",
             facing=front,overhang=1,interior=False)
    room(2785,3630,15,7,3)
    room(2796,3636,7,7,1,5)
    room(2838,3649,19,9,3,7)
    room(2838,3642,7,7,1,5)
    room(2870,3654,15,7,3)
    room(2883,3657,11,7,3,5,"s")
    # 各转折收口，只在相接处开扇，廊柱不立在折心上。
    def opening(x,z,dx,dz):
        for j in (-1,0,1):
            u,v=x+dx*j,z+dz*j
            b.set(u,73,v,WOOD)
            b.fill(u,74,v,u,77,v,"air")
            b.set(u,78,v,INK)
        for j in (-2,2):
            u,v=x+dx*j,z+dz*j
            b.set(u,74,v,PALE)
            b.fill(u,75,v,u,78,v,"stripped_spruce_log")
    for x,z in ((2792,3632),(2793,3632),(2799,3638),(2829,3649),(2847,3649),
                (2863,3654),(2877,3655),(2878,3655)):
        opening(x,z,0,1)
    for z in (3644,3645,3646):
        opening(2838,z,1,0)
    for x,z in ((2785,3630),(2796,3636),(2838,3642),(2838,3649),(2870,3654),(2883,3657)):
        r=4 if x==2838 and z==3649 else 3
        for j in (-1,1):
            if x==2838 and (z==3642)==(j==1):continue
            for k in range(1,6):
                y=74-k
                a=z+j*(r+1+k)
                direction="north" if j>0 else "south"
                # 第一层踏步与原生成器的敞口同宽，两旁垂带收至坡脚。
                b.fill(x-2,68,a,x+2,y-1,a,STONE)
                for i in (-2,2):
                    b.set(x+i,y,a,PALE)
                b.fill(x-1,y,a,x+1,y,a,"stone_brick_stairs[facing="+direction+"]")
    # 西段两翼错角通道与东折口。
    for x,z in ((2793,3632),(2794,3632),(2795,3632),(2796,3632),
                (2795,3633),(2796,3633),(2797,3633),(2799,3639),(2800,3639)):
        b.set(x,73,z,WOOD)
        b.fill(x,74,z,x,77,z,"air")
    # 811 居墙内，不以外侧直排小屋再增一处，不凿通园墙。
    hall(b,2887,69,3701,17,7,bays=3,h=5,base=1,style="service",roof="gable",
         facing="n",overhang=1,interior=False)


def _chang_south_return(b):
    # 801 东廊尽端向西短折。门从旧柱两侧进，原廊柱、横廊和宫门原样保留。
    hall(b,2536,69,3459,13,7,bays=3,h=6,base=1,style="service",roof="gable",
         facing="s",overhang=1,interior=False)
    hall(b,2540,69,3451,7,7,bays=1,h=5,base=1,style="service",roof="gable",
         facing="s",overhang=1,interior=False)
    b.fill(2541,69,3445,2542,69,3445,STONE)
    b.fill(2538,69,3446,2542,69,3446,STONE)
    b.fill(2533,69,3454,2543,69,3455,STONE)
    b.fill(2539,69,3447,2541,69,3457,WOOD)
    for z in (3448,3454,3456):
        b.fill(2539,70,z,2541,73,z,"air")
        b.fill(2538,74,z,2542,74,z,INK)
        for x in (2538,2542):
            b.fill(x,70,z,x,73,z,"stripped_spruce_log")


def _songlu_gate(b):
    # 样097-2正堂与三间门图宽约74、39。取正堂柱距34格，门柱距18格。
    # 两翼游廊止于山面。松路花龛是宫门外额。扇、槛、灯位和歇山为推拟。
    from timber import _Frame, _roof
    x,z=P(690,1149)
    grid=(-9,-3,3,9)
    b.fill(x-10,69,z-4,x+10,69,z+4,PALE)
    b.fill(x-9,69,z-3,x+9,69,z+3,STONE)
    b.fill(x-2,69,z-4,x+2,69,z+4,"polished_andesite")
    for s in (-1,1):
        # 前后踏跺沿用明间五格。扇叶贴柱折向檐下，明间后横穿廊道。
        v=z+3*s
        b.fill(x-2,69,z+5*s,x+2,69,z+5*s,
               "stone_brick_stairs[facing="+("north]" if s>0 else "south]"))
        b.fill(x-9,75,v,x+9,75,v,GREEN)
        b.fill(x-10,76,v,x+10,76,v,"dark_oak_log[axis=x]")
        for a in grid:
            b.set(x+a,70,v,PALE)
            b.fill(x+a,71,v,x+a,75,v,RED)
            b.fill(x+a,76,z-4,x+a,76,z+4,"dark_oak_log[axis=z]")
            b.set(x+a,75,v+s,"dark_oak_stairs[half=top,facing="+("north]" if s>0 else "south]"))
        for side in (-1,1):
            a=x+6*side
            # 次间板扇内退一格，横披作透格，明间北沿不立门扇。
            p=v-s
            b.fill(a-2,70,p,a+2,70,p,STONE)
            b.fill(a-2,71,p,a+2,72,p,"mangrove_planks")
            b.fill(a-2,73,p,a+2,74,p,"dark_oak_fence")
            b.fill(a-2,75,p,a+2,75,p,"dark_oak_log[axis=x]")
            for off in (-2,0,2):
                b.fill(a+off,71,p,a+off,74,p,RED)
            b.set(x+4*side,74,v,"lantern[hanging=true]")
        a=x+3*s
        b.fill(a,70,z+1,a,74,z+2,"mangrove_planks")
        b.set(a,72,z+1,"chiseled_sandstone")
        b.fill(x+6*s,75,z-2,x+6*s,75,z+2,"dark_oak_log[axis=z]")
        b.set(x+6*s,74,z,"dark_oak_slab[type=top]")
        # 门山与廊共用贴柱。山面留三格，低枋和廊枋同高。
        a=x+s*9
        b.fill(a,74,z-2,a,74,z+2,"dark_oak_log[axis=z]")
        b.fill(a,75,z-2,a,75,z+2,GREEN)
        for k in (-2,2):
            b.set(a,70,z+k,PALE)
            b.fill(a,71,z+k,a,73,z+k,RED)
    b.fill(x-3,74,z+3,x+3,74,z+3,"dark_oak_log[axis=x]")
    b.fill(x-2,74,z-3,x+2,74,z-3,"dark_oak_log[axis=x]")
    _roof(_Frame(b,x,z,"s"),77,19,7,2,"xie","gray","garden",grid)
    lintel(b,x,75,z+3,"松路花龕")


def _chang_join(b):
    # 正殿台基比两翼高一级。样097-2两边的短廊还继续通向正堂北侧小屋。
    x,z=P(690,1149)
    for s in (-1,1):
        a=x+s*36
        # 北端原为封死的书架、窗和栏杆。保留山柱，西屋从两架间过，
        # 东屋借敞口西柱，从它东边开三格。过口推拟，不据此定小屋用途。
        if s<0:
            c=z-105
            b.fill(a-1,70,c-1,a+1,73,c,"air")
            b.fill(a-2,74,c-1,a+2,74,c,INK)
            framed_way(b,a,70,c)
            b.fill(a-1,69,c-1,a+1,69,c+1,WOOD)
        else:
            c=z-106
            b.fill(a,70,c,a+2,70,c,"air")
            framed_way(b,a+1,70,c)
            b.fill(a,69,c,a+2,69,c+1,WOOD)
        b.fill(a-2,74,z-105,a+2,74,z-105,"dark_oak_log[axis=x]")
        # 三间配殿两山面开过厅，东西两廊同向到后院。
        for k in (-11,11):
            c=z-44+k
            b.fill(a-1,70,c-1,a+1,73,c+1,"air")
            framed_way(b,a,70,c)
            b.fill(a-1,69,c-1,a+1,69,c+1,WOOD)
        a=x+s*17
        c=z-84
        b.fill(a-s,71,c-1,a+s,74,c+1,"air")
        b.fill(a,75,c-2,a,75,c+2,"dark_oak_log[axis=z]")
        b.fill(a-s,70,c-1,a,70,c+1,WOOD)
        b.fill(a+s,69,c-1,a+s,69,c+1,PALE)
        b.fill(a+s,70,c-1,a+s,70,c+1,
               "stone_brick_stairs[facing="+("west]" if s>0 else "east]"))
    # 澄霞宇正面向院。额名见《昔日的夏宫》第184页。
    a,c=P(681,1138)
    b.fill(a+5,75,c-2,a+5,75,c+2,INK)
    b.plaque(a+6,75,c,"澄霞宇",facing="east")


def _chang_east_eave(b):
    # 《昔日的夏宫》184。东殿单卷三间，有游廊。推沿西檐南接宫门。
    # 具体柱距从两端既有门框取齐。留明间西阶，次间槛窗退到内框线上。
    x,z=P(699,1138)
    for c in range(z-10,z+11):
        # 既有柱、窗扇和额枋各外移一格，保留两端过口与上方梁架。
        for side in (-1,1):
            for y in range(70,76):
                b.set(x+side*2,y,c,b.get(x+side,y,c) or "air")
            b.fill(x+side,70,c,x+side,75,c,"air")
        if abs(c-z)==10:
            b.set(x+2,70,c,STONE)
            b.fill(x+2,71,c,x+2,74,c,WOOD)
        if abs(c-z)==4:
            b.fill(x-2,75,c,x+2,75,c,INK)
            b.set(x-1,74,c,"lantern[hanging=true]")
        else:
            b.set(x+2,76,c,"dark_oak_log[axis=z]")


def _chang_seat(t):
    # 大殿座床有明文，靠屏、围子和明间布置属推拟。两翼间过厅横向贯通。
    t.couch(0,71,-4,"yellow")
    t.fill(-2,73,-4,2,73,-4,RED)
    t.fill(-1,74,-4,1,74,-4,INK)
    t.fill(-1,72,-2,1,72,-2,"yellow_carpet")
    t.fill(-3,71,-1,3,71,-1,"red_carpet")
    for i in (-1,1):
        t.fill(2*i,72,-3,2*i,72,-2,INK)
        t.fill(3*i,71,-4,3*i,76,-4,INK)
        t.fill(4*i,71,-3,4*i,72,-3,RED)
        t.put(4*i,73,-3,"lantern")
        t.fill(10*i,71,-3,10*i,75,-2,"spruce_planks")
        t.fill(10*i,71,2,10*i,75,3,"spruce_planks")
        t.fill(10*i,76,-3,10*i,76,3,INK)
        t.fill(10*i,75,-1,10*i,75,1,"spruce_slab[type=top]")
        t.fill(12*i,71,-3,15*i,71,-2,"dark_oak_slab[type=top]")
        t.put(13*i,72,-3,"potted_bamboo")
    t.fill(-3,76,-4,3,76,-4,INK)


def _sencui(b):
    # 图93小方亭在西南石脊之南。向西退开宫门游廊，拾级从东入。
    x,z=P(677,1151.5)
    rng=Random(902)
    for i in range(-12,13):
        for j in range(-11,12):
            if -6<=i<=6 and -6<=j<=6:
                top=5
            else:
                r=hypot(i,j*.96)+rng.uniform(-1.2,1.2)
                top=min(5,max(0,round(12-r)))
            if not top:
                continue
            for v in range(1,top+1):
                b.set(x+i,68+v,z+j,rng.choice(("tuff","andesite","cobblestone","stone")))
    # 两段攒石背倚亭北，边石错缝。东口留步道。
    for a,c,h,r in ((-8,-9,4,3),(-4,-12,7,3),(0,-11,6,3),(4,-10,8,3),
                    (9,-9,6,2),(10,-7,4,2),(-9,3,4,2),(-10,6,2,2)):
        for dy in range(h):
            n=max(0,r-1-dy//3)
            u=x+a+round(sin(dy*1.3))
            if dy:
                b.branch(x+a+round(sin((dy-1)*1.3)),68+dy,z+c,u,69+dy,z+c,"tuff")
            b.fill(u-n,69+dy,z+c-n,u+n,69+dy,z+c+n,
                   rng.choice(("andesite","tuff","mossy_cobblestone","stone")))
    # 图93自方亭西北向东曳出长石脚。东尾贴着门廊外侧转低，
    # 与南廊的台明及亭东阶分离，不横塞登亭小径。
    for i,j,h,r in ((-17,-10,1,2),(-14,-11,3,2),(-11,-10,4,2),(-11,-8,2,1),
                    (12,-6,3,2),(15,-5,4,2),(18,-5,3,2),(21,-4,2,1),(23,-5,1,1)):
        for u in range(-r,r+1):
            for v in range(-r,r+1):
                if u*u+v*v>r*r:
                    continue
                a=x+i+u
                c=z+j+v
                rise=max(1,h-(abs(u)+abs(v))//2-(u*v>0))
                for k in range(1,rise+1):
                    if b.get(a,68+k,c) is None:
                        mat=("andesite","tuff","stone","mossy_cobblestone")[(i+u+v+k//2)%4]
                        b.set(a,68+k,c,mat)
    pavilion(b,x,74,z,11,sides=4,h=7)
    b.fill(x+4,75,z-1,x+5,77,z+1,"air")
    for side in (-1,1):
        b.fill(x-4,75,z+side*5,x+4,75,z+side*5,"dark_oak_fence")
        b.fill(x-3,75,z+side*4,x+3,75,z+side*4,"spruce_slab")
        b.fill(x-1,69,z+side*7,x+1,73,z+side*7,"andesite")
        b.fill(x-1,74,z+side*7,x+1,74,z+side*7,"andesite_slab")
    for i,y in enumerate((74,74,73,72,71,71,70,69),6):
        if y>69:
            b.fill(x+i,69,z-1,x+i,y-1,z+1,"tuff")
        b.fill(x+i,y,z-1,x+i,y,z+1,PALE if i in (6,10) else "stone_brick_stairs[facing=west]")
        b.fill(x+i,y+1,z-1,x+i,76,z+1,"air")
        for d in (-2,2):
            b.fill(x+i,69,z+d,x+i,y,z+d,"andesite")
    path(b,(680.5,1151.5),(683,1152.5),(688,1152),(690,1152),w=3)


def _xiju(b):
    # 样097-2、086-4：西北一亭略大，两座东西向长，只有对角相接。
    # 以交点为原点，内角换柱，以两道穿枋接住两架，不在亭心落柱。
    x,z=P(681.5,1075)
    t=Room(b,x,z,"s")
    def post(a,c):
        t.put(a,70,c,PALE)
        t.fill(a,71,c,a,74,c,RED)
        t.put(a,75,c,GREEN)
    cover={}
    def peak(u,v,w,d):
        # 沿短边数瓦垄，长边按同比收向一个顶心。两亭交檐取较高的瓦面。
        W,D=w+2,d+2
        for i in range(-W,W+1):
            for j in range(-D,D+1):
                a,c=abs(i)*D/W,abs(j)
                k=D-max(a,c)
                hip=abs(i)==round(c*W/D)
                tip=max(0,2.8-abs(a-c))*max(0,1-k/3)
                h=round(.60*k+.90*k*k/D+tip)+int(hip)
                key=(u+i,v+j)
                cover[key]=max(cover.get(key,(-1,False)),(h,hip))
        top=76+(round(1.5*D)+1)//2
        t.fill(u,76,v,u,top-1,v,"dark_oak_log")
        t.put(u,top+1,v,RIM)
        t.put(u,top+2,v,"dark_oak_fence")
    for s,w,d in ((-1,8,5),(1,6,4)):
        u,v=s*w,s*d
        t.fill(u-w-1,69,v-d-1,u+w+1,69,v+d+1,PALE)
        t.fill(u-w,69,v-d,u+w,69,v+d,STONE)
        for i in (0,2*u):
            t.fill(i,75,0,i,75,2*v,"dark_oak_log[axis=z]")
        for j in (0,2*v):
            t.fill(0,75,j,2*u,75,j,"dark_oak_log[axis=x]")
        for a,c in ((2*u,2*v),(2*u,0),(0,2*v)):
            post(a,c)
        # 两条外边留三格出入，栏内坐板。接角两侧借柱间作斜穿口。
        for k in (-1,1):
            t.fill(2*u,70,v+k*2,2*u,70,v+k*(d-1),"dark_oak_fence")
            t.fill(u+k*2,70,2*v,u+k*(w-1),70,2*v,"dark_oak_fence")
            t.fill(u+k*2,70,2*v-s,u+k*(w-2),70,2*v-s,"spruce_slab")
            t.fill(u+k*3,75,0,u+k*3,75,2*v,"dark_oak_log[axis=z]")
            t.put(u+k*3,74,2*v-s,"dark_oak_stairs[half=top,facing="+("north]" if s<0 else "south]"))
        t.fill(2*u+2*s,69,v-1,2*u+2*s,69,v+1,
               "stone_brick_stairs[facing="+("west]" if s>0 else "east]"))
        t.fill(u-1,69,2*v+2*s,u+1,69,2*v+2*s,
               "stone_brick_stairs[facing="+("north]" if s>0 else "south]"))
        t.fill(0,75,v,2*u,75,v,"dark_oak_log[axis=x]")
        t.put(u,74,v,"lantern[hanging=true]")
        peak(u,v,w,d)
    for (a,c),(h,hip) in cover.items():
        H=76+h//2
        t.put(a,H,c,(RIM if hip else "deepslate_tiles") if h%2 or hip else "deepslate_tile_slab")
        if h>=2:
            t.put(a,H-1,c,"deepslate_tiles")
        if hip and h>=4:
            t.put(a,H-2,c,INK)
    t.fill(-2,69,-2,2,69,2,PALE)
    for s in (-1,1):
        post(s*2,-s*2)
        t.fill(s*2,75,-2,s*2,75,2,"dark_oak_log[axis=z]")
        t.fill(-2,75,s*2,2,75,s*2,"dark_oak_log[axis=x]")
    t.fill(-2,75,0,2,75,0,"dark_oak_log[axis=x]")
    t.fill(0,75,-2,0,75,2,"dark_oak_log[axis=z]")
    # 桥口原地，分石径到大亭西、北两面。沿小亭东阶折去敞厅。
    path(b,(676,1070),(676,1073.75),(677,1073.75),w=3)
    path(b,(676,1071.75),(679.5,1071.75),w=3)
    path(b,(683,1077.75),(683,1079),(679,1081),(678,1085),w=3)
    _luman_west164(b)
    path(b,(685,1076),(691,1076),w=3)


def _luman(b):
    # 样097-2西南角作┐形，横三间接南向伸出的二间。两段共台基共一缝。
    from timber import _Frame, _roof
    x,z=P(681.75,1089.25)
    t=Room(b,x,z,"s")
    for a,j,c,k in ((-15,-13,7,1),(-7,0,7,17)):
        t.fill(a,69,j,c,69,k,PALE)
    t.fill(-14,69,-12,6,69,0,WOOD)
    t.fill(-6,69,0,6,69,16,WOOD)
    def column(u,v):
        t.put(u,70,v,PALE)
        t.fill(u,71,v,u,75,v,RED)
        t.put(u,76,v,INK)
    def panel(a,c,v,turn=False,door=False):
        def bar(i,h,H,U,m):
            if turn:
                t.fill(v,h,i,v,H,U,m)
            else:
                t.fill(i,h,v,U,H,v,m)
        for u in (a,c):
            column(*((v,u) if turn else (u,v)))
        bar(a+1,70,70,c-1,WOOD)
        bar(a+1,71,74,c-1,"white_stained_glass")
        for u in range(a+2,c,2):
            bar(u,71,74,u,"spruce_fence")
        bar(a+1,75,76,c-1,INK)
        if door:
            mid=(a+c)//2
            for s in (-2,2):
                bar(mid+s,70,74,mid+s,INK)
            bar(mid-1,70,74,mid+1,"air")
            bar(mid-1,74,74,mid+1,"spruce_slab[type=top]")
    grid=(-14,-7,0,6)
    for a,c in zip(grid,grid[1:]):
        panel(a,c,-12)
        if a<-7:
            panel(a,c,0,door=True)
    for u in (-14,6):
        panel(-12,-6,u,True)
        panel(-6,0,u,True)
    for u in (-6,6):
        panel(0,8,u,True,door=u==6)
        panel(8,16,u,True,door=u==6)
    panel(-6,0,16)
    panel(0,6,16)
    for u in grid:
        t.fill(u,76,-12,u,76,0,"dark_oak_log[axis=z]")
    for j in (0,8,16):
        t.fill(-6,76,j,6,76,j,"dark_oak_log[axis=x]")
    _roof(_Frame(b,x-4,z-6,"s"),77,21,13,2,"juan","gray","study",[-10,-3,4,10])
    _roof(_Frame(b,x,z+8,"e"),77,17,13,2,"juan","gray","study",[-8,0,8])
    # 南支朝东辟两门，北横段朝西南庭开门。内角不封，能直接转过梁下。
    for j in (4,12):
        t.fill(8,69,j-1,8,69,j+1,"stone_brick_stairs[facing=west]")
        t.fill(9,68,j-1,17,68,j+1,"andesite")
        t.fill(-5,70,j-3,-5,70,j+2,"spruce_slab")
    t.fill(-12,69,2,-10,69,2,"stone_brick_stairs[facing=north]")
    t.fill(-12,68,3,-10,68,10,"andesite")
    for u in (-5,5):
        t.fill(u,70,8,u,74,8,INK)
        t.fill(u,71,8,int(u*.5),73,8,"lime_stained_glass")
        t.fill(u,70,8,int(u*.5),70,8,WOOD)
        t.fill(u,74,8,int(u*.5),74,8,INK)
    t.fill(-5,75,8,5,75,8,INK)
    # 以两面见景为主，坐具退到窗边，案面与短屏仅作陈设推拟。
    t.fill(-5,70,13,-3,70,15,INK)
    t.fill(-5,71,13,-5,71,15,RED)
    t.fill(-4,71,13,-3,71,15,"gray_carpet")
    t.fill(-3,70,2,-2,70,6,"dark_oak_slab[type=top]")
    t.put(-2,71,2,"potted_fern")
    t.put(-2,71,5,"white_carpet")
    t.seat(-1,70,4,3)
    t.couch(-10,70,-11,"lime")
    t.fill(-7,70,-11,-7,74,-8,WOOD)
    t.fill(-7,71,-10,-7,73,-8,"lime_stained_glass")
    t.fill(-7,75,-11,-7,75,-1,INK)
    t.fill(-7,70,-2,-7,74,-1,INK)
    t.fill(3,70,-11,4,70,-2,"spruce_slab")
    t.fill(-1,76,-6,3,76,-6,"dark_oak_log[axis=x]")
    t.put(1,75,-6,"lantern[hanging=true]")
    t.fill(-1,76,4,1,76,4,INK)
    t.fill(0,76,0,0,76,4,"dark_oak_log[axis=z]")
    t.put(0,75,4,"lantern[hanging=true]")
    _luman_junction164(t)


def _luman_junction164(t):
    # 故宫藏绮春园总平面（588/101）横三格内有横线，图93又在转角处见交线。
    # 只落轻隔和额枋，未据此封死两进。北段原榻、东窗下坐槛均留。
    t.fill(-13,75,-8,5,75,-8,"dark_oak_log[axis=x]")
    t.fill(0,70,-11,0,70,-8,WOOD)
    t.fill(0,71,-11,0,74,-8,"lime_stained_glass")
    for v in (-11,-8):
        t.fill(0,71,v,0,74,v,INK)
    t.fill(0,75,-11,0,75,-9,"dark_oak_log[axis=z]")
    for u in (-13,-8,-6,-1,1,5):
        t.put(u,74,-8,"dark_oak_slab[type=top]")
    # 共梁下净留七格。隔心、裙板及开合属推拟，梁间不作第六间。
    t.fill(-5,75,0,5,75,0,"dark_oak_log[axis=x]")
    for s in (-1,1):
        t.put(5*s,70,0,WOOD)
        t.fill(5*s,71,0,5*s,73,0,"lime_stained_glass")
        t.put(5*s,74,0,INK)
        t.fill(4*s,70,0,4*s,74,0,INK)
        t.put(3*s,74,0,"dark_oak_slab[type=top]")
    # 两端山面以原柱为边，局部实肩夹槛窗。保留南、西向水的中扇。
    for u in (-14,6):
        for v in (-11,-7,-5,-1):
            t.put(u,70,v,STONE)
            t.fill(u,71,v,u,74,v,"white_terracotta")
    for u in (-5,-1,1,5):
        t.put(u,70,16,STONE)
        t.fill(u,71,16,u,74,16,"white_terracotta")
    # 原三处门阶仍是三格宽，补两边收头与下脚，保持一格台差。
    for u in (-13,-9):
        t.put(u,69,2,"smooth_stone_slab")
        t.put(u,68,2,STONE)
    t.fill(-12,68,2,-10,68,2,STONE)
    for j in (4,12):
        t.fill(8,68,j-2,8,68,j+2,STONE)
        for v in (j-2,j+2):
            t.put(8,69,v,"smooth_stone_slab")


def _luman_west164(b):
    # 双亭来路原有两列压在轩西台基下。路心西让两格，经西山外接现有南阶。
    # 原图只取两屋与西岸间的空地，转折、宽窄和石色属接路推拟。
    b.fill(2456,68,3192,2457,68,3206,STONE)
    b.fill(2453,68,3189,2455,68,3210,STONE)
    b.fill(2455,68,3189,2457,68,3191,STONE)
    b.fill(2455,68,3189,2456,68,3189,"andesite")
    b.fill(2454,68,3190,2455,68,3190,"andesite")
    b.fill(2454,68,3191,2454,68,3209,"andesite")
    b.fill(2455,68,3208,2458,68,3210,STONE)
    b.fill(2455,68,3209,2458,68,3209,"andesite")


def _island_ridges(b):
    # 样097-2的赭色山脚。两弯之间留出到南岛的通路，西段在转角轩之南。
    rng=Random(17091)
    def ridge(points):
        slopes={}
        for p,q in steps(points):
            n=max(abs(p[0]-q[0]),abs(p[1]-q[1]))
            for k in range(n+1):
                a,c,h,r=(round(s+(t-s)*k/n) for s,t in zip(p,q))
                for x in range(a-r,a+r+1):
                    for z in range(c-r,c+r+1):
                        d=hypot(x-a,z-c)
                        if d>=r:
                            continue
                        v=round(h*(1-d*d/(r*r)))
                        if v>0:
                            slopes[x,z]=max(slopes.get((x,z),0),v)
        for (x,z),v in slopes.items():
            if b.get(x,69,z) is not None or b.get(x,68,z) is not None:
                continue
            if v>1:
                b.fill(x,69,z,x,67+v,z,"dirt")
            b.set(x,68+v,z,"grass_block")
            # 按复原图岸边林丛分作矮灌木，成片留草坡。避开两岛甬路。
            thicket=sin(x*.7+z*.23)+sin(z*.85-x*.14)
            if v>=2 and thicket>1.10:
                b.set(x,69+v,z,"azalea_leaves[persistent=true]")
                if thicket>1.67:
                    b.set(x,70+v,z,"oak_leaves[persistent=true]")
            elif rng.randrange(14)==0:
                b.set(x,69+v,z,"fern")
    ridge([(2449,3236,2,4),(2460,3237,3,6),(2471,3235,5,7),(2479,3228,3,5)])
    ridge([(2497,3235,2,4),(2504,3234,3,6),(2518,3235,4,5),(2531,3233,3,5),
           (2541,3227,2,4)])
    # 东廊背后独立取草样。南岛续用旧北坡的246次取样，免使南岛花木随廊位变化。
    south=Random(17091)
    south.setstate(rng.getstate())
    for _ in range(246):
        south.randrange(14)
    ridge([(2539,3147,2,5),(2551,3151,4,6),(2559,3156,5,6),(2560,3163,3,5)])
    rng=south
    ridge([(2491,3312,2,4),(2501,3310,4,6),(2510,3312,3,5),(2519,3310,3,5)])
    ridge([(2557,3366,2,4),(2559,3374,3,5),(2558,3384,2,4)])
    ridge([(2556,3412,2,4),(2557,3421,3,4),(2556,3432,2,5)])


def _north_pair(b):
    # 图93：三间敞厅南檐的线一直向东，然后才折南。内院不加横廊。
    t=house(b,694,1076,25,11,3,None,openhall=True)
    lintel(b,t.x,75,t.z+5,"皎鏡涵空")
    for s in (-1,1):
        t.fill(12*s,71,-4,12*s,71,4,"spruce_slab")
        t.fill(11*s,70,-4,11*s,70,4,"spruce_slab")
        t.fill(5*s,70,-4,10*s,70,-4,"spruce_slab")
        t.fill(6*s,71,-5,11*s,71,-5,"dark_oak_slab")
    # 西口接双亭，东口移近前柱。北面明间不留通往山脚的悬阶。
    t.fill(-12,70,-1,-11,73,1,"air")
    t.fill(-14,69,-1,-14,69,1,"stone_brick_stairs[facing=east]")
    t.fill(11,70,2,12,73,4,"air")
    t.fill(-3,69,-7,3,69,-7,"air")
    t.fill(-3,70,-5,3,70,-5,"mangrove_fence")
    t.fill(-3,70,-4,3,70,-4,"spruce_slab")
    t.fill(-4,71,-5,4,71,-5,"dark_oak_slab")
    # 东路小屋在直段旁，屋南尚有一折。屋用途、分间未详。
    a=house(b,705,1087,17,11,3,None,f="w",roof="juan")
    a.desk(-5,70,-1)
    a.couch(5,70,-4,"gray")
    walk(b,(697.25,1076.75),(702,1076.75),(702,1090.5),(699.5,1090.5),(699.5,1089))
    walk(b,(702,1087),(703.5,1087))
    # 门前低廊与西檐交搭，保留两边完整檩木承灯。
    for z in (3193,3199):
        b.set(2558,75,z,"dark_oak_log[axis=z]")
    # 廊背靠山两间借漏格分隔。按柱间现作，透空图案仅作推拟。
    for x in (2536,2543):
        b.fill(x-2,70,3153,x+2,70,3153,STONE)
        b.fill(x-2,71,3153,x+2,73,3153,"white_terracotta")
        b.fill(x-1,71,3153,x+1,72,3153,"air")
        b.fill(x,71,3153,x,72,3153,"spruce_fence")
        b.fill(x-1,72,3153,x+1,72,3153,"spruce_fence")
        b.fill(x-2,74,3153,x+2,74,3153,INK)
    b.set(2540,70,3153,STONE)
    b.fill(2540,71,3153,2540,73,3153,"white_terracotta")
    b.set(2540,74,3153,INK)
    # 直廊向园开，靠东留坐槛。扫开小室明间和回头的落阶。
    for z in (3164,3170,3176,3182):
        b.fill(2554,70,z-2,2554,70,z+2,"dark_oak_fence")
        b.fill(2553,70,z-2,2553,70,z+2,"spruce_slab")
    b.fill(2541,69,3204,2543,69,3204,"stone_brick_stairs[facing=south]")
    path(b,(695,1078),(691,1082),(686,1085),w=3)
    path(b,(699.5,1088.75),(697.5,1088.75),(697.5,1090.25),(686,1090.25),(686,1091),w=3)


def west_dike_watch167(A,low,ox=0,oz=0):
    """南湖西堤。只收三间房两檐、背坡和堤头，保留含晖东墙水口及既有南岸踏面。"""
    from blockstates import sid
    edits={}
    def put(x,y,z,after,was="air"):
        p=(x,y,z)
        assert p not in edits,p
        edits[p]=(sid(was),sid(after))

    # 样099-1及展品三的双线。内列退窗，下有槛，上沿通枋。
    # 原栅与玻璃不互接，改木边梃。玻璃两端随实木重接，不堵明间。
    turf="grass_block[snowy=false]"
    for x in (2657,2661):
        for start in (3061,3072):
            for i in range(4):
                z=start+i
                prior="north=true" if i in (0,2) else "south=true"
                put(x,75,z,"dark_oak_log[axis=z]")
                for y in (72,73):
                    if i in (0,3):
                        put(x,y,z,"stripped_spruce_log","spruce_fence["+prior+"]")
                    else:
                        put(x,y,z,"white_stained_glass_pane[north=true,south=true]",
                            "white_stained_glass_pane["+prior+"]")
        for z in (3066,3070):
            put(x,73,z,"dark_oak_stairs[facing="+("north" if z==3066 else "south")+",half=top]")
            put(x,74,z,"dark_oak_planks")
        for z in (3067,3068,3069):
            put(x,74,z,"dark_oak_log[axis=z]")
    for z in (3065,3071):
        for x in range(2658,2661):
            put(x,74,z,"stripped_spruce_log[axis=x]")
    # 门脚与北墙收口。十六柱列垫石，东西明间五列阶面原位不动。
    for x in (2656,2657,2661,2662):
        for z in (3060,3065,3071,3076):
            put(x,68,z,"stone_bricks",turf)
    for x in (2658,2659,2660):
        put(x,68,3060,"stone_bricks",turf)
        put(x,68,3076,"stone_bricks",turf)
    for z in range(3065,3072):
        put(2654,68,z,"andesite",turf)
        if z<=3066:put(2664,68,z,"andesite",turf)
        if z in (3065,3071):
            for x in (2654,2664):put(x,69,z,"polished_andesite_slab")
    put(2653,68,3070,"andesite",turf)
    put(2665,68,3066,"andesite",turf)

    # 两屋台角的高脚原来高出夹道整格。补一上、一下，不开穿墙口。
    for x,z in ((2654,3059),(2656,3058)):
        put(x,68,z,"andesite",turf)
        put(x,69,z,"polished_andesite_slab")

    # 室外不延旧界墙。值房西低坎与南侧堤肩只顺既有一级起伏出露半石。
    for x,z,m in ((2644,3069,"andesite"),(2645,3070,"mossy_cobblestone"),
                  (2648,3067,"andesite"),(2648,3068,"cobblestone"),
                  (2658,3080,"mossy_cobblestone"),(2659,3080,"andesite"),
                  (2662,3082,"cobblestone"),(2663,3082,"andesite")):
        put(x,68,z,"tuff",turf)
        put(x,69,z,m+"_slab")
    pending=[]
    for (x,y,z),(prior,value) in edits.items():
        p=(z-oz,y-low,x-ox)
        if A[p]==value:continue
        if A[p]!=prior:raise ValueError(("西堤三间值房",x,y,z,int(A[p]),prior))
        pending.append((p,value))
    for p,value in pending:A[p]=value
    return len(pending)


def dyke_rooms178(A,low,ox=0,oz=0):
    """样099-1西堤。取三间屋北山和南岸之间的短框试作无额边门，保留墙头与水口。"""
    from blockstates import sid
    edits={}
    def put(x,y,z,after,was="air"):
        p=(x,y,z)
        assert p not in edits,p
        edits[p]=(sid(was),sid(after))
    # 南岸短框约一间。旧夹道压短，按两端墙身留边，净口两列，台口内外同高。
    brick="stone_bricks"
    cap="deepslate_tile_slab"
    stone="polished_andesite"
    grass="grass_block[snowy=false]"
    for z in range(3054,3058):
        jamb=z in (3054,3057)
        put(2659,69,z,stone if jamb else "air",brick)
        for y in (70,71):
            put(2659,y,z,"stripped_spruce_log" if jamb else "air","white_terracotta")
        put(2659,72,z,"dark_oak_log[axis=z]","deepslate_tiles")
        put(2659,73,z,"deepslate_tiles",cap)
        put(2659,74,z,cap)
        for x,face in ((2658,"east"),(2660,"west")):
            put(x,72,z,"dark_oak_stairs[facing="+face+",half=top]" if jamb else "spruce_planks",cap)
            put(x,73,z,cap)
            if jamb:
                put(x,69,z,"polished_andesite_slab")
    # 两侧门枕、台沿和山脚。墙脚之下旧砖保持，门内不垫高。
    for z in range(3054,3058):
        for x in (2658,2660):
            put(x,68,z,stone if z in (3054,3057) else "andesite",grass)
    for z in (3055,3056):
        for x in (2657,2661,2662):
            put(x,68,z,"andesite" if x!=2662 else "tuff",grass)
    for x in (2657,2658,2660,2661,2662):
        put(x,68,3059,brick,grass)
    # 横房两山贴台下半踏，西踏向旧路，东踏接边门。北檐保持原步线。
    for x,rows in ((2632,(3056,3057)),(2656,(3055,3056))):
        for z in rows:
            put(x,68,z,"andesite",grass)
            put(x,69,z,"polished_andesite_slab")
    # 横房原五格柱网。窗梃与过梁按值房木作推拟，保留明间两向通行。
    for z in (3053,3057):
        for x in range(2634,2655):
            put(x,74,z,"dark_oak_log[axis=x]","spruce_planks")
        for x in (2636,2640,2648,2652):
            put(x,72,z,"stripped_dark_oak_log","white_stained_glass_pane[east=true,west=true]")
            for u in (x-1,x+1):
                put(u,71,z,"stripped_spruce_log[axis=x]","spruce_planks")
        for x in (2643,2644,2645):
            put(x,73,z,"stripped_spruce_log[axis=x]")
    for x in (2642,2646):
        for z in range(3054,3057):
            put(x,74,z,"dark_oak_log[axis=z]")
    pending=[]
    for (x,y,z),(prior,value) in edits.items():
        p=(z-oz,y-low,x-ox)
        if A[p]==value:continue
        if A[p]!=prior:raise ValueError(("西堤值房边门",x,y,z,int(A[p]),prior))
        pending.append((p,value))
    for p,value in pending:A[p]=value
    return len(pending)


def _south_lake_watch135(b):
    """样099-1、588展品3、故宫书00005462。西堤值房、北接单线和横桥两岸。"""
    # 南墙以南、纵屋西北的五间房。窄檐避开北墙和西边旧土路，南北门、板隔为推拟。
    x,z=2644,3055
    b.fill(x-11,68,z-3,x+11,68,z+3,STONE)
    for v in (z-4,z+4):
        b.fill(x-1,68,v,x+1,68,v,STONE)
    hall(b,x,69,z,21,5,bays=5,h=7,base=1,style="service",roof="gable",
         overhang=1,interior=False)
    t=Room(b,x,z,"s")
    for s in (-1,1):
        # 隔梢间而留通口，梢间退放低凳，无据不挂匾。
        t.fill(6*s,70,-1,6*s,74,-1,WOOD)
        t.fill(6*s,73,0,6*s,74,1,WOOD)
        t.put(6*s,74,0,"dark_oak_log[axis=z]")
        t.fill(7*s,70,-1,9*s,70,-1,"spruce_slab")
        t.fill(3*s,74,0,5*s,74,0,"dark_oak_log[axis=x]")
        t.put(4*s,73,0,"lantern[hanging=true]")
    # 后檐窄带接原路，出前阶迂回接三间房的西踏。铺面止于原斜路之外。
    b.fill(2631,68,3050,2645,68,3050,"andesite")
    b.fill(2631,68,3051,2632,68,3055,"gravel")
    b.fill(2638,68,3060,2653,68,3062,"andesite")
    b.fill(2651,68,3063,2653,68,3069,"andesite")
    # 现水口由总墙承担。只补墙南旱段，三间房北山原台边保留。
    b.fill(2659,68,3052,2659,68,3059,STONE)
    b.fill(2659,69,3052,2659,69,3058,STONE)
    b.fill(2659,70,3052,2659,71,3059,"white_terracotta")
    b.fill(2659,72,3052,2659,72,3059,"deepslate_tiles")
    b.set(2659,73,3052,"deepslate_tiles")
    b.set(2659,74,3052,"deepslate_tile_slab")
    b.fill(2659,73,3053,2659,73,3059,"deepslate_tile_slab")
    for u in (2658,2660):
        b.fill(u,72,3053,u,72,3059,"deepslate_tile_slab")

    # 样099-1及图版3桥身两头外撇。紧贴望柱的低分水石与铺边按现有汊宽收头。
    # 东端北侧绕行山脚，故只在铺面外缘点石。保留原五列踏步和南侧低滩。
    for v in (3077,3083):
        b.fill(2689,68,v,2691,68,v,STONE)
        b.fill(2690,69,v,2691,69,v,"smooth_stone_slab")
        b.set(2689,68,3076 if v==3077 else 3084,"andesite")
    b.fill(2765,68,3083,2767,68,3083,STONE)
    b.fill(2765,69,3083,2766,69,3083,"smooth_stone_slab")
    b.set(2767,68,3084,"andesite")
    b.fill(2767,68,3076,2767,68,3080,"andesite")
    b.set(2767,68,3082,"andesite")
    b.fill(2768,68,3076,2768,68,3078,STONE)
    b.fill(2768,69,3076,2768,69,3077,"smooth_stone_slab")
    # 桥南旧两汊相叠后留下断开的三十二格土尖。仅此五行还水，不改桥台或夹岸。
    for v,left in enumerate((2714,2715,2716,2716,2717),3085):
        b.water(left,v,2721,v)


def _lake_west_returns(b):
    # 样099-1西堤横桥两端有短横线。只示接缝，桥轴、券面及踏步仍属推拟。
    # 保留两端脚石、试装岸界与路一的中道。以倒阶收券腹两边各三处整级，水上只减不添。
    for x,d,facing in ((2692,1,"west"),(2764,-1,"east")):
        for run,y in ((7,66),(11,67),(19,68)):
            u=x+d*run
            b.fill(u,y,3077,u,y,3083,"stone_brick_stairs[facing="+facing+",half=top]")
        # 起坡止处嵌一带，桥板顶高和栏头不变。
        u=x+4*d
        b.fill(u,70,3078,u,70,3082,"andesite")
    # 堤房山后既有甬路止于2678，续两列土路，与南来的斜路斜交。
    for x in range(2679,2692):
        for z in (3078,3079):
            b.set(x,68,z,"andesite" if x>=2689 else ("gravel" if (x+z)%3==0 else "packed_mud"))
    # 南列陷口比路面低一级。两块半砖留浅凹，外缘仍留低滩。
    b.fill(2687,68,3081,2688,68,3082,"andesite_slab")
    b.fill(2689,68,3081,2691,68,3082,"andesite")
    # 东端的北折让出望柱，回接既有山径。不按题签另凿洞门。
    b.set(2765,68,3081,"andesite")
    b.set(2766,68,3081,STONE)
    b.set(2765,68,3082,STONE)
    b.set(2766,68,3082,"gravel")


def _south_lake_dike143(b):
    """西堤南北段。样099-1、086-4与故宫书00005462的堤间短桥，与北端东跨的横桥分列。
    接旧路与凌虚亭北坡，纵桥就绕堤舟线向北借位。仅低堤，旧界墙不复设。
    """
    # 堤心顺两头现有的土嘴收放。按行分带交给岸床生成，不作砌到湖底的通墙。
    axis=((3124,2680,10),(3134,2680,11),(3145,2680,10),(3152,2676,9),(3176,2663,8),(3182,2663,6),
          (3226,2663,5),(3236,2664,7),(3265,2660,9),(3303,2654,9),(3355,2640,8),
          (3385,2627,8),(3414,2622,8),(3435,2619,8),(3460,2616,9))
    for (a,x,r),(c,u,s) in steps(axis):
        for z in range(a,c):
            if 3182<z<3226:
                continue
            t=(z-a)/(c-a)
            m=round(x+(u-x)*t)
            w=round(r+(s-r)*t)
            if 3128<=z<3436:
                left=m-w-round(.85*sin(.177*z)+.49*cos(.31*z))
                right=m+w+round(.82*cos(.139*z)+.45*sin(.42*z))
                if 3226<=z<=3377:
                    left=max(left,2658-round((z-3226)*.255))
                if 3360<=z<3380:
                    left=min(left,2631-round((z-3360)*.3))
                if z in (3182,3226):
                    left,right=m-5,m+5
                for lo,hi,h in ((left,right,66),(left+2,right-2,67),(m-4,m+4,68)):
                    b.land(lo,z,hi,z,h)
                # 只在图上两岸有碎笔处露一两层脚石。凹处留土，不连成直驳。
                for edge,j in ((left,1),(right,-1)):
                    k=(z+13*j)%47
                    if 3138<z<3410 and k in (0,1,2,3,19,20,21,22,23):
                        b.set(edge,66,z,"tuff" if k%3 else "stone")
                        if k in (1,20,21,22):
                            b.set(edge+j,66,z,"andesite")
                            b.set(edge+2*j,67,z,"mossy_cobblestone" if k%2 else "tuff")
            # 原轴 X2680 东肩顺势收向西南，夹住自动土路在水边另生的短岔。
            if 3148<=z<=3167:
                for col in range(max(m+3,2678),min(2684,right)+1):
                    b.set(col,68 if col<=m+4 else 67 if col<=right-2 else 66,z,"tuff" if (col+z)%3 else "andesite")
            # 西堤旧路在水边消失。原路心不变，向南续铺三格，桥堍放宽到五格。
            half=2 if z<3152 or 3176<=z<=3231 else 1
            for v in range(-half,half+1):
                k=(m+v+3*z)%13
                mat="gravel" if k in (2,4,9) else "coarse_dirt" if k in (0,5,10) else "packed_mud"
                b.set(m+v,68,z,mat)

    # 两端展开，低矢单跨，石色、栏、孔和高度均为推拟。中间不下桩，水下不另铺底。
    x=2663
    b.water(x-5,3183,x+5,3225)
    for sign in (-1,1):
        head=3204-sign*22
        facing="south" if sign>0 else "north"
        for n in range(23 if sign==1 else 22):
            z=head+sign*n
            rise=min(4,(n+1)//2)
            y=68+rise
            soffit=(63,64,66,67,68,69,69,70,70,70,71)[min(n,10)]
            for v in range(-3,4):
                a=x+v
                b.fill(a,soffit,z,a,y-1,z,STONE)
                if n in (1,3,5,7) and abs(v)<3:
                    b.set(a,y,z,"stone_brick_stairs[facing="+facing+"]")
                else:
                    b.set(a,y,z,"andesite" if n in (0,8) else PALE)
                if abs(v)==3:
                    if n in (0,4,8,13,18,22):
                        b.set(a,y+1,z,"chiseled_stone_bricks")
                        b.set(a,y+2,z,"smooth_stone_slab")
                    else:
                        b.set(a,y+1,z,"andesite_wall")
        for j in (-1,1):
            for n in range(1,5):
                z=head-n*sign
                a=x+j*(3+n//2)
                b.fill(x-abs(a-x),68,z,x+abs(a-x),68,z,"andesite")
                b.set(a,69,z,"smooth_stone_slab")
    # 北口两弯与东侧航迹留明水。新坡会令这一带湖床变浅，按水面原高明定水源，
    # 只约束随机睡莲，不在湖底铺块，不改行舟折点。
    for a,z in ((2675,3191),(2652,3196),(2652,3202),(2650,3211),(2650,3219),
                (2643,3216),(2643,3223),(2648,3225),(2644,3232),(2690,3263)):
        b.set(a,65,z,"water")


def west_islands(b):
    # 畅和堂岛的北小馆、正堂、西宇和南廊。
    land(b,680,1117,701,1154)
    path(b,(690,1114),(690,1156))
    # 前后两卷共用一座台明，山面简化为灰瓦双坡。
    house(b,690,1124.75,35,11,5,"tea",roof="gable",base=2)
    t=house(b,690,1128,35,13,5,None,porch=True,roof="gable",base=2)
    t.fill(5,71,-9,7,75,-4,"air")
    t.fill(5,70,-9,7,70,-4,WOOD)
    _chang_seat(t)
    lintel(b,t.x,77,t.z+6,"暢和堂")
    _songlu_gate(b)
    house(b,681,1120,23,11,3,"library",f="e")
    house(b,700,1120,21,11,3,"view",f="w",openhall=True)
    # 《昔日的夏宫》184，澄霞宇西向月台。从院里可穿过双卷到台上。
    house(b,678.5,1138,23,11,3,None,f="e",roof="gable")
    t=house(b,681,1138,23,11,3,None,f="e",roof="gable")
    t.fill(-10,69,-7,10,69,-2,WOOD)
    t.fill(-10,70,-7,10,74,-2,"air")
    for i in (-4,4):
        t.fill(i,70,-5,i,75,-5,RED)
        t.put(i,70,-5,PALE)
    t.fill(-10,69,-23,10,69,-16,PALE)
    for side in (-1,1):
        t.fill(side*10,70,-23,side*10,70,-17,"stone_brick_wall")
    t.fill(-3,69,-24,3,69,-24,"stone_brick_stairs[facing=east]")
    # 西间近月台留观景坐处，桌靠西窗。南北间用侧架隔出通道。
    for i in (-1,1):
        t.fill(i*5,70,-11,i*9,70,-10,"spruce_slab")
        t.fill(i*4,70,-3,i*4,74,-2,INK)
        t.fill(i*4,74,-2,i*4,74,2,INK)
        t.fill(i*4,70,2,i*4,73,2,RED)
        t.fill(i*6,70,-3,i*9,70,-2,"dark_oak_slab[type=top]")
        t.put(i*7,71,-3,"white_carpet")
    # 东配殿单卷三间。
    e=house(b,700,1138,23,11,3,None,f="w",roof="gable")
    e.couch(-7,70,-4,"gray")
    e.desk(7,70,-2)
    for i in (-3,3):
        e.fill(i,70,-4,i,74,-4,RED)
    e.fill(-3,74,-4,3,74,-4,INK)
    for s in (-1,1):
        walk(b,(690+s*4,1128),(690+s*9,1128),(690+s*9,1123))
        walk(b,(690+s*9,1128),(690+s*9,1135))
        walk(b,(690+s*9,1141),(690+s*9,1149),(690+s*2.25,1149))
    _chang_join(b)
    _chang_east_eave(b)
    _chang_south_return(b)
    _songlu_stone_pair(b)
    _sencui(b)
    rock(b,686,1136,6,7)
    garden(b,(694,1144),(687,1143),(695,1133),(684,1124))
    dock(b,690,1158)
    # 宫门南岸。只把现有径的中间三格接到木面，止在岸上，不加新埠和深基础。
    x,z=P(690,1158)
    b.fill(x-1,68,z-7,x+1,68,z-1,"andesite")
    # 桥、埠原桩外各隔一格有自动填土窄脊。只还原两侧原水，不削桥头与埠根。
    for a in (x-5,x+5):
        b.water(a,z+3,a,z+9)
    # 转角殿、双连亭、临湖敞厅。
    land(b,677,1074,705,1097)
    # 穿山脚后折向桥头。links 中已有至桥头的斜径，旧直径再南伸会穿入桥腹。
    path(b,(686,1073),(686,1101))
    _luman(b)
    _xiju(b)
    _north_pair(b)
    rock(b,695,1088,8,10)
    garden(b,(688,1082),(699,1092),(677,1100),(692,1103),t="oak")
    bridge(b,690,1103,690,1113,rise=1,wood=True)
    x,z=P(690,1103)
    for a in (x-5,x+5):
        b.water(a,z+5,a,z+10)
        b.water(a,z+23,a,z+31)
    # 图93、图92只够确定两岛细颈。续用原有桥位和木面，不拿西北木桥作此桥的证据。
    for v,side in ((1103,1),(1113,-1)):
        a,c=P(690,v)
        b.fill(a-2,69,c+side,a+2,69,c+side,
               "spruce_stairs[facing="+("south]" if side>0 else "north]"))
    # 北岛山脚间的原径接双亭南阶。南岛横径从北山脚分别接两屋明间。
    path(b,(683,1079),(686,1079),w=3)
    path(b,(682,1120),(698,1120),w=3)
    path(b,(690,1113.25),(690,1114))
    bridge(b,676,1063,676,1070,rise=1,wood=True)
    x,z=P(676,1066.5)
    b.fill(x-2,68,z-15,x+2,68,z-15,PALE)
    for s in (-1,1):
        end=z+14*s
        b.fill(x-2,69,end-s,x+2,69,end-s,
               "spruce_stairs[facing="+("north]" if s==1 else "south]"))
        for j in (-3,3):
            b.fill(x+j,69,end+s,x+j,69,end+2*s,PALE)
            b.set(x+j,70,end+s,"smooth_stone_slab")
            b.fill(x+j,71,end-s,x+j,71,end-3*s,"dark_oak_slab")

    _island_ridges(b)
    # 样099-1横桥东接澄心堂岛，不能直接拿它量洞口。现有桥轴与洞为游线推拟。
    bridge(b,737,1058,755,1058,rise=2)
    # 五格通面全作半阶，保留中道。桥腹的六处折级另按券面倒阶收分。
    for u,d,f in ((737,1,"east"),(755,-1,"west")):
        x,z=P(u,1058)
        for i in (1,2):
            for side in range(-2,3):
                b.set(x+d*(2*i-1),68+i,z+side,"stone_brick_stairs[facing="+f+"]")
    path(b,(755,1058),(755,1051),(761,1046))
    passage(b)
    _lake_west_returns(b)
    # 样099-1见西堤三间，依道光二十八年样086-4略偏桥北。东向、灰瓦及室内为推拟。
    # 样099-1。三间外缘与内线分开，南北山墙间立四道柱。
    # 两侧次间的窗扇各退一格，留出临水窄檐。明间仍抵原踏跺。
    t=minor(b,728.75,1055,17,7,None,"e")
    for side in (-1,1):
        for end in (-1,1):
            a,c=sorted((4*end,7*end))
            t.fill(a,70,3*side,c,73,3*side,"air")
            t.fill(a,70,2*side,c,70,2*side,STONE)
            t.fill(a,71,2*side,c,71,2*side,WOOD)
            t.fill(a,72,2*side,c,73,2*side,"white_stained_glass_pane")
            for u in (4*end,7*end):
                t.fill(u,72,2*side,u,73,2*side,"spruce_fence")
            t.fill(a,74,2*side,c,74,2*side,WOOD)
            for u in (3*end,8*end):
                t.fill(u,70,2*side,u,74,2*side,"stripped_spruce_log")
                t.fill(u,74,2*side,u,74,3*side,INK)
            t.fill(8*end,70,3*side,8*end,73,3*side,"stripped_spruce_log")
        t.fill(-3,75,2*side,3,75,2*side,"dark_oak_log[axis=z]")
    t.fill(4,70,-1,6,70,-1,"dark_oak_slab[type=top]")
    t.put(6,71,-1,"lantern")
    t.seat(5,70,0,0)
    t.fill(-6,70,-1,-4,70,-1,"spruce_slab")
    t.fill(-2,70,-6,2,72,-5,"air")  # 后踏跺外留三格净高。
    # 踏跺前折向南，出屋山后朝桥，接岸口土路。
    t.fill(-1,68,5,1,68,7,"andesite")
    t.fill(-11,68,5,-2,68,6,"andesite")
    t.fill(-11,68,7,-10,68,19,"andesite")
    _south_lake_watch135(b)
    _south_lake_dike143(b)


def hanhui_wings(b):
    # 样097-2、086-4：前墙左右各两横房，和后院纵向配殿分别计。
    # 长度与中轴间距按楼宽折算。两翼横房的高低、用途均属推拟。
    x,z=P(688,966)
    for side in (-1,1):
        def dx(n):
            return x+n*side
        inner=house(b,688+25*side,964.75,27,11,5,None,h=7,roof="gable")
        # 两图东外座略退，短墙接内座山面。外座南归两格，前檐仍北退三格。
        outer=minor(b,688+35.5*side,964.25 if side>0 else 963.75,25,9,None,n=5)
        # 近楼一座出廊，内设候坐处和茶案。外一座靠射场，留值守和存物处。
        # 区别东西用具，均不作确切房名。明间贯通两檐。
        inner.screen(-8*side,70,4)
        inner.desk(-5*side,70,-1)
        inner.fill(4*side,70,-4,11*side,70,-3,WOOD)
        inner.fill(4*side,71,-4,11*side,71,-4,INK)
        inner.fill(5*side,71,-3,10*side,71,-3,
                   "cyan_carpet" if side<0 else "green_carpet")
        for i in (5,10):
            inner.seat(i*side,70,1,0)
        inner.fill(-12*side,70,-4,-10*side,70,-3,INK)
        inner.put(-11*side,71,-3,"flower_pot")
        outer.screen(7*side,70,4)
        outer.fill(9*side,70,-3,11*side,71,-2,"barrel")
        outer.fill(-11*side,70,-3,-6*side,70,-3,WOOD)
        if side<0:
            outer.put(-10*side,71,-3,"lantern")
            outer.put(-8*side,71,-3,"flower_pot")
            outer.couch(7,70,1,"gray")
        else:
            outer.put(-9,71,-3,"potted_bamboo")
            for i in (-10,-6):
                outer.fill(i,71,-3,i,73,-3,"stripped_spruce_log")
            outer.fill(-10,73,-3,-6,73,-3,"spruce_log[axis=x]")
            outer.put(-9,70,1,"fletching_table")
            outer.seat(-7,70,1,3)
        # 近座以西照旧。东侧不从明廊角柱起折墙。
        wall(b,dx(65),69,z,dx(86),z,height=5)
        if side>0:
            _hanhui_east_joint(b,x,z)
        else:
            wall(b,dx(114),69,z,dx(122),z,height=5)
            wall(b,dx(122),69,z,dx(122),z-5,height=5)
            wall(b,dx(122),69,z-5,dx(129),z-5,height=5)
        # 明间前后接侧路。旧底图内穿房的通路从院外绕至门前、楼前石坪。
        path(b,(688+25*side,963),(688+25*side,962),(688+35.5*side,961.5),w=3)
        path(b,(688+35.5*side,962.75 if side>0 else 962.25),(688+35.5*side,961.5),w=3)
        path(b,(688+25*side,966.75),(688+25*side,968),w=3)
        path(b,(688+35.5*side,966 if side>0 else 965.5),(688+35.5*side,967),w=3)
        path(b,(688+35.5*side,967),(688+25*side,968),
             (688+15*side,968.5),(688+7.5*side,972),(688+5*side,974),
             (688,974),w=3)
    path(b,(645,965),(647,967),(652.5,967),w=3)
    path(b,(729,959),(729,967),(723.5,967),w=3)
    path(b,(723.5,961.5),(729,961.5),w=3)
    # 前后五格阶面收到原三格支路，两个丁字口的中线不被边砖截断。
    u,v=P(723.5,964.25)
    for sign in (-1,1):
        for i in (-2,-1,0,1,2):
            b.set(u+i,68,v+sign*7,PALE if abs(i)==2 else "andesite")
        b.fill(u,68,v+sign*8,u,68,v+sign*11,"andesite")


def _hanhui_east_joint(b,x,z):
    # 样097-2及086-4。内座东山窗南实墙至外座前檐西柱，相隔十六格。
    # 墙脊两头收在柱、墙之前。瓦滴下留一带散水，石色与灰缝为推拟。
    a,c,k=x+114,x+129,z-3
    wall(b,a,69,k,c,k,height=5)
    for i in range(a,c+1):
        b.set(i,69,k,"polished_andesite" if i in (a,c) else STONE)
        for j in (k-1,k+1):
            if a<i<c:
                b.set(i,68,j,"andesite" if (i-a)%4 else STONE)
    for i in (a,c):
        b.set(i,70,k,STONE)
        b.set(i,73,k,"polished_deepslate")


def hanhui_terrace(t):
    # 样097-2台出约楼宽五分之一；改准底外框略深。接平前廊，正中三级下射场。
    t.fill(-23,69,10,23,70,20,STONE)
    t.fill(-23,71,10,23,71,20,PALE)
    t.fill(-22,71,11,22,71,19,"polished_andesite")
    for n in range(3):
        t.fill(-11,69,21+n,11,71-n,21+n,STONE)
        t.fill(-10,71-n,21+n,10,71-n,21+n,"stone_brick_stairs[facing=north]")
        for i in (-11,11):
            t.put(i,71-n,21+n,PALE)
    # 据观灯、赐宴与习射的用途推定两侧设席，留出明间及东梢折梯。
    for s in (-1,1):
        t.fill(9*s,72,-3,9*s,72,2,"dark_oak_slab[type=top]")
        for j in (-3,2):
            t.put(9*s,73,j,"flower_pot")
        t.put(9*s,73,-1,"lantern")
        for j in (-3,0,2):
            t.seat(11*s,72,j,3 if s<0 else 1,"dark_oak")
        t.fill(12*s,81,-4,16*s,81,-3,INK)
        t.fill(12*s,82,-4,16*s,82,-4,RED)
        t.fill(13*s,82,-3,15*s,82,-3,"yellow_carpet")


def zhaoliang(b):
    # 样097-2外线约65×32，样086-4约27×14。守原五间柱距，以台明
    # 外缘为量线，长深取34×16。两山各一短凸，南面长凸，无北出。
    t=house(b,611,1026,33,15,5,None,openhall=True,roof="juan")
    t.fill(-3,69,-9,3,69,-9,"air")
    t.fill(-3,70,-7,3,70,-7,"mangrove_fence")
    # 以三面踏跺解释凸口。前口原图约36×8，两山沿口约15。
    t.fill(-9,69,9,9,69,11,PALE)
    t.fill(-8,69,12,8,69,12,"stone_brick_stairs[facing=north]")
    for side in (-1,1):
        t.fill(9*side,69,9,9*side,69,12,STONE)
        u=16*side
        t.fill(u,70,-3,u,70,3,"air")
        t.fill(18*side,69,-4,20*side,69,4,PALE)
        face="west" if side>0 else "east"
        t.fill(21*side,69,-3,21*side,69,3,f"stone_brick_stairs[facing={face}]")
        # 山面开口两边以石础短栏收边。枋、栏及倚坐均属推拟。
        for v in (-4,4):
            t.fill(18*side,69,v,21*side,69,v,STONE)
            t.put(u,70,v,PALE)
            t.fill(u,71,v,u,74,v,"stripped_spruce_log")
            t.put(u,75,v,GREEN)
            t.fill(u,71,v+v//4,u,71,v+v//2,"dark_oak_slab")
        t.fill(5*side,70,7,9*side,70,7,"air")
        t.fill(11*side,71,7,15*side,71,7,"dark_oak_slab")
        t.fill(11*side,70,6,15*side,70,6,"spruce_slab")
        # 不据观荷诗定榻案。北檐两端设低坐板，敞通中部向南看水。
        t.fill(11*side,70,-6,15*side,70,-6,"spruce_slab")
        t.fill(11*side,71,-7,15*side,71,-7,"dark_oak_slab")
        t.fill(2*side,76,-7,2*side,76,-5,INK)
    lintel(b,t.x,75,t.z-5,"招涼榭")
    path(b,(611,1028),(611,1037))
    dock(b,611,1037)
    tree(b,618,1027)
    rock(b,606,1022,5)
    # 样097-2、588文件101均为三处束口，西北、东北、东三个短跨见 hanhui67.landing。
    path(b,(606,1026),(605.5,1026),(605.5,1029),(610,1030),(611,1030),w=3)


def hanhui_court(b):
    # 样097-2、样086-4：后院与前横房分列。以楼宽为准放两侧小凸口、相对五间。
    # 北墙与寄情咸畅亭之间留夹道。改准底轴上的矩形作通口，不给门定名。
    x,z=P(688,966)
    wall(b,x-64,69,z-38,x+64,z-38)
    for sign in (-1,1):
        a=x+sign*64
        wall(b,a,69,z-38,a,z)
        wall(b,a,69,z,x+sign*24,z)
    # 两侧短凸只进院一侧。压墙开扉、柱枋及灰瓦两坡为据轮廓推拟。
    def opening(t,r):
        t.fill(-r,68,-2,r,68,5,"andesite")
        t.fill(-r,68,0,r,68,0,PALE)
        t.fill(1-r,69,-1,r-1,74,1,"air")
        for i in (-r,r):
            t.fill(i,69,0,i,69,3,STONE)
            for v in (0,3):
                t.put(i,69,v,PALE)
                t.fill(i,70,v,i,73,v,RED)
            t.fill(i,74,-1,i,74,4,"dark_oak_log[axis="+("x" if t.k%2 else "z")+"]")
            t.fill(i,75,0,i,75,3,WHITE)
            # 向院内收起的板扇留在柱旁。
            j=i-(1 if i>0 else -1)
            t.fill(j,69,0,j,72,2,"mangrove_planks")
            for v in (0,2):
                t.put(j,71,v,INK)
        for v in (0,3):
            t.fill(-r,73,v,r,73,v,"dark_oak_log[axis="+("z" if t.k%2 else "x")+"]")
            t.fill(1-r,74,v,r-1,74,v,GREEN)
        t.fill(-r,75,-1,r,75,4,WOOD)
        for row in range(4):
            for v in (-2+row,5-row):
                t.fill(-r-1,75+row//2,v,r+1,75+row//2,v,
                       "deepslate_tiles" if row%2 else "deepslate_tile_slab")
        t.fill(-r-1,77,1,r+1,77,2,"polished_deepslate_slab")
        for i in (2-r,r-2):
            t.put(i,74,2,"lantern[hanging=true]")
    opening(Room(b,x,z-38,"s"),6)
    b.fill(x-3,68,z-43,x+3,68,z-12,"andesite")
    # 墙外夹径接横房原路，西边绕开丘脚，东边绕开园路。走向、宽度推拟。
    for pts in (
        [(-66,-24),(-66,-4),(-83,-4),(-83,-16),(-98,-16)],
        [(66,-24),(68,-24),(68,-16),(98,-16)],
    ):
        for (a,c),(u,v) in steps(pts):
            b.fill(x+min(a,u)-1,68,z+min(c,v)-1,x+max(a,u)+1,68,z+max(c,v)+1,"andesite")
    for side in (-1,1):
        facing="e" if side<0 else "w"
        opening(Room(b,x+side*64,z-24,facing),4)
        # 两殿正中前后均出一步，近山墙处绕通。五间之中只明间正对侧口。
        t=minor(b,688+12*side,960,25,11,None,facing,5)
        t.fill(-1,68,-12,1,68,45,"andesite")
        for a in (-1,1):
            t.put(2*a,69,-7,PALE)
            t.put(2*a,69,7,PALE)
            # 屏、坐凳和茶案限于梢次间，陈设补配，不把灾后五间值房指为此殿。
            t.fill(7*a,70,-4,7*a,70,2,INK)
            t.fill(7*a,71,-4,7*a,73,2,"dark_oak_fence")
            t.fill(7*a,74,-4,7*a,74,2,WOOD)
            for j in (-4,2):
                t.fill(7*a,70,j,7*a,74,j,RED)
            t.fill(4*a,70,-4,5*a,70,-3,"spruce_slab")
        t.desk(9*side,70,-2)
        t.fill(-10*side,70,-4,-9*side,70,1,"dark_oak_slab")
        t.seat(9*side,70,1,0,"dark_oak")


def hanhui_track(b):
    # 以楼轴为界，分别用两侧墙端约束样097-2和588文件101的双线。
    # 两头各向山脚张开。横穿西面旧石路处仍取夯土，坡口高度推拟。
    x,z=P(688,983)
    assert (x,z)==(2496,2780)
    for a in range(2284,2640):
        i=a-x
        d=min(a-2284,2639-a)
        r=5+max(0,(15-d)//4)
        for j in range(-r,r+1):
            k,q=divmod(j+4,4)
            edge=abs(j)==r or (7*abs(i)+q+982+k)%9<2
            mat='coarse_dirt' if edge else ('dirt' if abs(i)<=75 else 'packed_mud' if (a*a+j*3)%13==2 else 'dirt')
            b.set(a,68,z+j,mat)
    # 路头与马道用不同铺面。东面绕过山嘴与环翠门引路相接，西头接原石径。
    for a in range(2640,2657):
        for v in range(2778,2781):b.set(a,68,v,'coarse_dirt'if v==2779 else 'packed_mud')
    for i in range(22):
        u,v=2284-i,2780+round(i*.32)
        for j in range(-1,2):b.set(u,68,v+j,'packed_mud' if j else 'coarse_dirt')


def west_tower(b):
    land(b,675,958,704,974)
    path(b,(688,956),(688,988),(682,1000),w=7)
    hanhui_court(b)
    t=house(b,688,966,49,17,7,"banquet",up=True,base=3,porch=True,style="palace")
    hanhui_terrace(t)
    hanhui_wings(b)
    hanhui_track(b)
    for s in (-1,1):
        # 楼前马道南缘。数量和靶距无确数。旧外靶离开马道伸入起伏地。
        for j in (9,16):
            a,c=P(688+s*j,985)
            for d in (-1,1):
                b.fill(a+d,69,c,a+d,70,c,"spruce_log")
            b.fill(a-1,71,c,a+1,73,c,"hay_block")
            b.set(a,72,c-1,"target")
        for j in (8,18,28):
            tree(b,688+j*s,975,"oak")
    path(b,(627.25,986),(652,978),(674,977),(688,979))
    zhaoliang(b)
    # 含晖园城关，拱券式门洞，上建三间城楼。
    land(b,653,1047,664,1053)
    x,z=P(658,1050)
    b.fill(x-18,69,z-8,x+18,79,z+8,STONE)
    for a in range(-4,5):
        b.fill(x+a,69,z-8,x+a,76-abs(a)//2,z+8,"air")
    b.fill(x-19,80,z-9,x+19,80,z+9,PALE)
    for k in (-9,9):
        b.fill(x-18,81,z+k,x+18,81,z+k,"stone_brick_wall")
    hall(b,x,81,z,25,11,bays=3,style="service",roof="xie",base=1)
    lintel(b,x,78,z+8,"護松扉",stone=True)
    lintel(b,x,78,z-8,"排青幌",stone=True,north=True)
    for i in range(12):
        b.fill(x+19+i,69,z-2,x+19+i,80-i,z+2,STONE)
        b.fill(x+19+i,80-i,z-2,x+19+i,80-i,z+2,"stone_brick_stairs[facing=west]")
    path(b,(658,1044),(658,1058),(666,1062),(676,1062))


def cup_stone(b):
    # 样101-8-1，图102。既有亭为曲渠放大，保留檐口与匾位，重排柱距为6、14、6。
    x,z=P(697,948)
    land(b,693.5,944.5,700.5,951.5)
    tower(b,697,948,13)
    b.fill(x-13,70,z-13,x+13,76,z+13,"air")
    b.fill(x-12,77,z-12,x+12,78,z+12,"air")
    for j in (-9,9):
        b.fill(x+j,78,z-13,x+j,78,z+13,"dark_oak_log[axis=z]")
        b.fill(x-13,79,z+j,x+13,79,z+j,"dark_oak_log[axis=x]")
        for k in (-9,9):
            b.set(x+j,77,z+k,"lantern[hanging=true]")
    for d in (-13,13):
        for u in (-13,-7,7,13):
            for i,j in ((u,d),(d,u)):
                b.set(x+i,70,z+j,PALE)
                b.fill(x+i,71,z+j,x+i,75,z+j,RED)
                b.set(x+i,76,z+j,GREEN)
    for i,j in ((0,-13),(-13,0),(13,0)):
        b.set(x+i,76,z+j,"lantern[hanging=true]")
    # 北踏跺与台边。两北内柱下方石向旧渠两角嵌入，两旁回折另用灰石。
    b.fill(x-3,69,z-14,x+3,69,z-14,"stone_brick_stairs[facing=south]")
    for side in (-1,1):
        b.set(x+4*side,69,z-14,PALE)
        b.fill(x+7*side,69,z-13,x+8*side,69,z-11,PALE)
    for i in range(-12,13):
        for j in range(-12,13):
            if abs(i)<=8 and j<=1:
                if abs(i)>=7 and j<=-11:
                    continue
                # 九石直接拼合，不另画一格宽的通缝。中排比两端长。
                central=abs(i)<=2
                middle=-8<=j<=(-3 if central else -4)
                mat=WHITE if central!=middle else "calcite"
            else:
                mat=PALE if abs(i) in (9,12) or j in (2,6,11) else "polished_andesite"
            b.set(x+i,69,z+j,mat)
    # 墨线旧渠止于两侧对开的槽口。朱线扩刻只作后期形态的推拟，端部留唇。
    core=[(0,-3),(2,-3),(2,-5),(1,-5),(1,-7),(3,-7),(3,-6),(4,-6),(4,-2),
          (3,-2),(3,-1),(1,-1),(1,1),(6,1),(6,-7),(5,-7),(5,-9),(1,-9),
          (1,-11),(6,-11),(6,-10),(7,-10),(7,-9),(8,-9),(8,-6)]
    outer=[core[-1],(10,-6),(10,-9),(12,-9),(12,-5),(11,-5),(11,-4),
           (10,-4),(10,3),(5,3),(5,5),(12,5),(12,-2),(13,-2)]
    for sign in (-1,1):
        for line,bed in ((outer,"polished_andesite"),(core,GREEN)):
            for (a,c),(p,q) in steps(line):
                b.fill(x+sign*a,68,z+c,x+sign*p,68,z+q,bed)
                b.fill(x+sign*a,69,z+c,x+sign*p,69,z+q,"water[level=0]")
    # 南檐下朝北宝座床。床背做通栏，座前留出整排干石，可沿渠南边横穿。
    b.fill(x-5,70,z+8,x+5,70,z+12,INK)
    b.fill(x-4,71,z+8,x+4,71,z+11,"yellow_carpet")
    b.fill(x-5,71,z+12,x+5,71,z+12,"mangrove_fence")
    b.fill(x-5,72,z+12,x+5,72,z+12,"dark_oak_slab")
    for i in (-5,5):
        b.fill(x+i,71,z+8,x+i,71,z+11,"dark_oak_fence")
        b.fill(x+i,71,z+12,x+i,72,z+12,RED)
    lintel(b,x,76,z+13,"寄情咸暢")


def passage(b):
    # 93 的洞体属推拟。随湖汊向内卷入，收窄洞腰，两端自然散为浅石坡。
    x,z=P(755,1051)
    for dz in range(-14,15):
        offset=round(2.1*cos(dz*.24)+.7*sin(dz*.44))
        width=3+max(0,(abs(dz)-7)//3)
        for dx in range(-17,18):
            q=dx-offset
            r=(dx/17.5)**2+(dz/15)**2
            if r>=1.12:
                continue
            height=round((1.12-r)**.55*16+1.3*cos(.62*dx+.47*dz)+1.4*sin(.73*dz))
            h=max(0,min(18,height))
            if abs(q)<=width:
                tunnel=max(4,round(8.5-3.5*(q/width)**2))
                b.fill(x+dx,68,z+dz,x+dx,68,z+dz,PALE if abs(q)==width else "andesite")
                b.fill(x+dx,69,z+dz,x+dx,68+tunnel,z+dz,"air")
                if h-tunnel<3 or (q in (1,2) and dz in (-5,-4,-3)):
                    continue
            else:
                tunnel=0
            if h<=tunnel:
                continue
            for k in range(tunnel,h):
                s=("tuff","andesite","stone","tuff","mossy_cobblestone")[(k//3+round(sin(dx*.3)+cos(dz*.36)))%5]
                if k==h-1 and (dx+2*dz)%7<3:
                    s="moss_block"
                b.set(x+dx,69+k,z+dz,s)
    # 岩口前两条半埋的卧石，石缝上下错开，洞腹借天窗取光。
    for dx,dz,h in ((-8,10,4),(5,10,3),(-6,12,2),(8,9,5),(-6,-11,3)):
        for j in range(h):
            b.fill(x+dx-1,69+j,z+dz,x+dx+1,69+j,z+dz,"andesite" if j<h-1 else "tuff")
        b.set(x+dx,69+h,z+dz,"andesite_slab")
    # 水际侧山脚，不遮桥口。
    for u,v,r,h in ((751,1050,4,6),(752,1048,4,7),(758,1055,4,6),(759,1052,3,5)):
        rock(b,u,v,r,h)
    tree(b,751,1047,"oak")
    land(b,752,1048,759,1058)


def cross_pavilion(b):
    # 卷四第 179、181–183 页。方亭四出抱厦，东西接廊，四面开敞。
    # 样101-5西廊五间，接前廊，不接东山窗。亭位受寺轴和旧游线约束，
    # 图示直廊在此折成两间、两间、一间。最后一间入西抱厦。
    for a,c in (((722,938),(723,938)),((723,938),(724,938)),
                ((724,938),(724,937)),((724,937),(724,936)),((724,936),(725.25,936))):
        walk(b,a,c)
    x0,z0=P(722,938)
    b.fill(x0+1,70,z0-1,x0+1,70,z0+1,"stone_brick_stairs[facing=west]")
    b.fill(x0,70,z0-1,x0,70,z0+1,PALE)
    b.fill(x0,73,z0-1,x0,73,z0+1,"air")
    # 转角外侧补齐廊脚、挑瓦、梁头与檐柱。
    for v,k in ((0,1),(-8,-1)):
        m,n=x0+8,z0+v
        # 两座直廊各自的端柱合为一根角柱，内侧仍由原过梁承住。
        for a,c in ((m+2*k,n),(m,n+2*k)):
            b.fill(a,70,c,a,73,c,"air")
        b.fill(m,69,n,m+2*k,69,n+2*k,STONE)
        for i in range(1,4):
            for j in range(1,4):
                h=75+(3-max(i,j))//2
                b.set(m+i*k,h,n+j*k,"deepslate_tile_slab" if (3-max(i,j))%2==0 else "deepslate_tiles")
        b.set(m+2*k,70,n+2*k,PALE)
        b.fill(m+2*k,71,n+2*k,m+2*k,72,n+2*k,RED)
        b.set(m+2*k,73,n+2*k,GREEN)
        b.fill(m,74,n+2*k,m+2*k,74,n+2*k,"dark_oak_log[axis=x]")
        b.fill(m+2*k,74,n,m+2*k,74,n+2*k,"dark_oak_log[axis=z]")
    walk(b,(730.75,936),(735,936))
    x,z=P(728,936)
    tower(b,728,936,7)
    for i,face in enumerate("swne"):
        t=Room(b,x,z,face)
        t.fill(-4,69,8,4,69,10,PALE)
        t.fill(-3,70,7,3,75,7,"air")
        t.fill(-2,69,11,2,69,11,"stone_brick_stairs[facing="+DIR[(i+2)%4]+"]")
        for side in (-4,4):
            t.fill(side,70,10,side,75,10,RED)
            t.put(side,70,10,"chiseled_stone_bricks")
            t.fill(side,76,7,side,76,10,GREEN)
            t.fill(side,77,7,side,77,11,INK)
            t.fill(side,70,8,side,70,9,"mangrove_fence")
        t.fill(-4,76,10,4,76,10,GREEN)
        t.fill(-4,77,10,4,77,10,INK)
        for a in range(-5,6):
            k=5-abs(a)
            h=78+k//2
            # 抱厦小脊收至下层檐口，叠瓦处承以梁枋。
            t.fill(a,h-1,7,a,h-1,12,INK)
            tile=RIM if a==0 else "deepslate_tiles" if k%2 else "deepslate_tile_slab"
            t.fill(a,h,7,a,h,12,tile)
        t.fill(-2,78,10,2,78,10,INK)
        t.put(0,79,10,INK)
    # 西抱厦有廊承接，廊面与亭台同高，不在过门中间另降一级。
    b.fill(x-11,69,z-2,x-11,69,z+2,STONE)
    lintel(b,x,76,z+10,"天臨海鏡")


def summer_front(t):
    """样 101-5 图 101 前殿。收起旧长毯，四向踏步围合明间地平。"""
    t.fill(-4,71,-7,4,71,1,WOOD)
    for a in (-1,1):
        edge="west" if a==1 else "east"
        t.fill(a*5,71,-4,a*5,71,-2,f"dark_oak_stairs[facing={edge}]")
        t.fill(a*4,71,-7,a*4,71,1,INK)
    for v,d in ((-8,"south"),(2,"north")):
        t.fill(-1,71,v,1,71,v,"dark_oak_stairs[facing="+d+"]")
    # 宝座与向南张开的八字围屏。屏后及地平两侧仍可通穿堂。
    t.fill(-2,72,-6,2,76,-6,INK)
    t.fill(-1,73,-6,1,75,-6,"yellow_terracotta")
    t.put(0,74,-6,"chiseled_sandstone")
    for a in (-1,1):
        t.fill(3*a,72,-6,3*a,76,-5,INK)
        t.fill(3*a,73,-5,3*a,75,-5,"red_terracotta")
        t.fill(4*a,72,-5,4*a,75,-4,INK)
        t.fill(4*a,73,-4,4*a,74,-4,"yellow_terracotta")
        t.put(4*a,76,-5,"cut_sandstone_slab")
        t.fill(a,73,-5,a,73,-4,"dark_oak_slab")
    t.fill(-1,72,-5,1,72,-4,INK)
    t.put(0,73,-4,"red_carpet")
    t.put(0,73,-5,"chiseled_sandstone")
    # 两次间后栏杆罩与东次间东缝座床，主动留出两端通道。
    for s in (-1,1):
        for u in (6,10):
            t.fill(s*u,71,-7,s*(u+1),71,-7,INK)
            t.fill(s*u,72,-7,s*(u+1),72,-7,"dark_oak_fence")
        t.fill(s*6,76,-7,s*11,76,-7,INK)
        for u in (7,10):
            t.fill(s*u,71,-7,s*u,76,-7,RED)
    t.fill(10,71,-3,11,71,2,INK)
    t.fill(10,72,-3,10,72,2,"yellow_carpet")
    t.fill(11,72,-3,11,72,2,"mangrove_planks")
    # 东梢间东西背靠坐床与槛窗，朝东的一榻前有几腿罩。
    t.fill(15,71,-4,15,76,3,INK)
    t.fill(15,73,-3,15,75,2,"white_stained_glass")
    for u,col in ((13,"cyan"),(16,"blue")):
        t.fill(u,71,-3,u+1,71,2,WOOD)
        t.fill(u,72,-3,u+1,72,2,col+"_carpet")
    for v in (-4,3):
        t.fill(18,71,v,18,76,v,RED)
    t.fill(18,76,-4,18,76,3,INK)
    # 西梢间朝北座床，尽间高低床。
    t.fill(-19,71,4,-13,71,6,INK)
    t.fill(-19,72,4,-13,72,5,"light_blue_carpet")
    t.fill(-19,72,6,-13,72,6,WOOD)
    t.fill(-25,71,-4,-23,72,-1,WOOD)
    t.fill(-25,73,-4,-23,73,-1,"green_carpet")
    t.fill(-25,71,0,-23,71,4,WOOD)
    t.fill(-25,72,0,-23,72,4,"cyan_carpet")


def summer_rear(t):
    """后殿两卷分界在中柱缝，北面照图为一榻，两侧由罩口通行。"""
    t.fill(-2,71,0,2,76,0,INK)
    t.fill(-1,73,0,1,75,0,"white_stained_glass")
    for s in (-1,1):
        t.fill(6*s,71,0,11*s,76,0,INK)
        t.fill(6*s,73,0,11*s,75,0,"white_stained_glass_pane")
        t.fill(6*s,71,9,11*s,71,11,INK)
        t.fill(6*s,72,9,11*s,72,10,"cyan_carpet")
        t.fill(6*s,72,11,11*s,72,11,"mangrove_planks")
        for k in (6,11):
            t.fill(k*s,71,8,k*s,76,8,RED)
        t.fill(6*s,76,8,11*s,76,8,INK)
        # 北卷两次间与明间分隔。两道落地罩，留正中五格门口。
        for v in range(-8,0):
            t.put(5*s,76,v,INK)
            if v in (-8,-7,-1):
                t.fill(5*s,71,v,5*s,75,v,RED)
            if v in (-6,-2):
                t.put(5*s,75,v,"dark_oak_slab[type=top]")
        # 东梢后碧纱橱，西梢后方门通尽间，留出侧向过道。
        for v in range(-8,-1):
            if v not in (-6,-5,-4):
                t.fill(12*s,71,v,12*s,76,v,INK)
                t.fill(12*s,73,v,12*s,75,v,"lime_stained_glass")
            else:
                t.put(12*s,76,v,INK)
    t.fill(-2,71,1,2,71,3,INK)
    t.fill(-2,72,2,2,72,3,"yellow_carpet")
    t.fill(-2,72,1,2,72,1,"mangrove_planks")
    t.couch(0,71,-8,"red")
    lintel(t.b,t.x,76,t.z,"蘭皋薦爽")
    # 东梢前金柱处圆光罩。西梢中缝瓶形罩由阔肩收窄颈。
    for a,v,radii in ((16,8,(1,2,2,2,1,0)),(-16,0,(1,2,2,1,0,1))):
        for h,r in enumerate(radii):
            for k in range(-3,4):
                t.put(a+k,71+h,v,"air" if abs(k)<=r else INK if abs(k)==r+1 else "birch_planks")
        t.fill(a-3,77,v,a+3,77,v,INK)
    t.couch(16,71,-3,"yellow")
    t.fill(14,71,0,18,71,2,WOOD)
    t.fill(14,72,0,18,72,1,"light_blue_carpet")
    t.fill(14,72,2,18,72,2,RED)
    # 样101-5，东梢后卷向尽间的方门开在后檐与后金之间。屏后是西向长床。
    t.fill(20,71,-11,20,76,-1,INK)
    t.fill(20,71,-10,20,75,-9,"air")
    t.fill(20,71,-7,20,75,-2,"birch_planks")
    t.fill(20,73,-6,20,74,-5,"white_stained_glass")
    t.fill(20,71,-4,20,75,-4,RED)
    t.fill(20,71,8,20,76,11,INK)
    t.fill(20,73,9,20,74,10,"white_stained_glass_pane")
    # 后金八方罩，罩下可东入过厅。八字围屏从隔板向北收至正座两边。
    for h,r in enumerate((1,2,2,2,1,0)):
        for k in range(-2,4):
            if abs(k)>r:
                t.put(23+k,71+h,-8,INK if abs(k)==r+1 else WOOD)
    t.fill(21,76,-8,26,76,-8,INK)
    t.fill(21,71,-3,26,76,-3,INK)
    t.fill(22,73,-3,25,75,-3,"white_stained_glass")
    t.fill(22,71,-4,24,73,-4,RED)
    t.fill(22,72,-4,24,73,-4,"yellow_terracotta")
    for u in (21,25):
        t.fill(u,71,-5,u,73,-5,INK)
        t.put(u,72,-5,"birch_planks")
    t.fill(22,71,-5,24,71,-5,INK)
    t.fill(22,72,-5,24,72,-5,"red_carpet")
    t.fill(25,71,0,26,71,7,WOOD)
    t.fill(25,72,1,26,72,6,"light_blue_carpet")
    for v in (0,7):
        t.fill(25,72,v,26,72,v,INK)
        t.fill(25,73,v,25,76,v,RED)
    t.fill(25,76,0,26,76,7,INK)
    t.fill(21,76,8,26,76,8,INK)
    for u in (21,26):
        t.put(u,75,8,"dark_oak_slab[type=top]")
    # 西尽间高低床折向布置，避免与后卷座床重叠。
    t.fill(-26,71,3,-24,72,9,WOOD)
    t.fill(-26,73,3,-24,73,9,"blue_carpet")
    t.fill(-23,71,7,-21,71,9,INK)
    t.fill(-23,72,7,-21,72,9,"cyan_carpet")
    t.couch(-23,71,-9,"green")


def mirror_hall(t):
    """镜虹馆三间，明间正座，东缝方门、西缝如意花罩。"""
    # 第 181 页后檐装修置于檐柱缝，三间全为支摘窗。
    t.fill(-9,70,-6,9,74,-6,"air")
    for u in range(-9,10):
        if u in (-4,4):
            t.fill(u,70,-8,u,75,-8,RED)
        else:
            t.fill(u,70,-8,u,71,-8,WOOD)
            t.fill(u,72,-8,u,74,-8,"white_stained_glass_pane")
            if u in (-7,0,7):
                t.fill(u,72,-8,u,74,-8,INK)
    # 后檐支摘窗全在檐柱缝，两山收至后檐。前金明间四扇分收在柱内。
    for i in (-1,1):
        t.fill(10*i,70,-7,10*i,75,-7,"white_terracotta")
        for v in (5,6):
            t.fill(3*i,70,v,3*i,74,v,INK)
            t.fill(3*i,72,v,3*i,73,v,"birch_trapdoor[facing="+("east" if i<0 else "west")+",open=true]")
    t.fill(-2,70,-7,2,70,-6,INK)
    t.fill(-1,71,-7,1,73,-7,"yellow_terracotta")
    t.fill(-1,71,-6,1,71,-6,"red_carpet")
    for s in (-1,1):
        t.fill(3*s,70,-7,3*s,75,4,INK)
        t.fill(3*s,71,-6,3*s,74,3,"birch_planks")
        if s==1:
            t.fill(3,72,-6,3,73,-5,"white_stained_glass")
            t.fill(3,70,-1,3,74,1,"air")
        else:
            for h,w in enumerate((1,1,2,1,2)):
                t.fill(-3,70+h,-w,-3,70+h,w,"air")
                for q in (-1,1):
                    t.put(-3,70+h,q*(w+1),INK)
            for v in (-4,3):
                t.fill(-3,72,v,-3,73,v+1,"lime_stained_glass")
        t.fill(5*s,70,2,9*s,70,4,INK)
        t.fill(5*s,71,2,9*s,71,3,"yellow_carpet")
        t.fill(5*s,71,4,9*s,71,4,WOOD)
        if s<0:
            for u in (-5,-9):
                t.fill(u,71,2,u,74,2,RED)
            t.fill(-9,75,2,-5,75,2,INK)
    # 东次间后为开关床罩与方窗，中间落地罩与两侧门洞错位。
    t.fill(5,70,-5,9,74,-5,INK)
    t.fill(5,72,-5,6,73,-5,"white_stained_glass")
    t.fill(7,70,-5,8,73,-5,"air")
    for u in (-2,2):
        t.fill(u,70,-4,u,75,-4,RED)
    t.fill(-2,75,-4,2,75,-4,INK)
    t.fill(-1,74,-4,1,74,-4,"dark_oak_slab[type=top]")


def _mirror_suite(t):
    """清夏斋后殿东接镜虹馆。样101-1与101-5，西四至西一向南错开一进。"""
    # 柱心从后殿东山起量。两头各进深六格，中二间各兼前后。
    for a,c,lo,hi in ((0,16,-6,0),(6,22,0,6)):
        t.fill(a,70,lo,c,70,hi,WOOD)
        t.fill(a,71,lo,c,75,hi,"air")
        for v in (lo,hi):
            t.fill(a,76,v,c,76,v,"dark_oak_log[axis=x]")
        for u in (0,6,11,16,22):
            if not a<=u<=c:
                continue
            for v in (lo,hi):
                t.put(u,71,v,PALE)
                t.fill(u,72,v,u,75,v,RED)
    # 背墙收槛，非单样可读的窗心省作直棂。折入处两段短墙也须闭合。
    for v,a,c in ((-6,0,16),(6,6,22),(0,0,6),(0,16,22)):
        for u in range(a+1,c):
            if u in (6,11,16):
                continue
            t.fill(u,71,v,u,72,v,WOOD)
            t.fill(u,73,v,u,74,v,"white_stained_glass_pane")
            if u in (3,8,14,19):
                t.fill(u,73,v,u,74,v,INK)
            t.put(u,75,v,INK)
    for u,lo in ((6,0),(16,-6)):
        t.fill(u,71,lo+1,u,75,lo+5,WOOD)
        t.fill(u,73,lo+1,u,74,lo+5,"white_stained_glass_pane")
        t.fill(u,73,lo+3,u,74,lo+3,INK)
    # 后殿东山收口。撤掉原先仅与短廊相通的中缝缺口。
    t.fill(0,71,1,0,76,2,"white_terracotta")
    t.fill(0,71,1,0,71,2,STONE)
    # 西四间是过厅。西缝方门，东缝瓶形罩通西三间后进。
    for u in (0,6):
        t.fill(u,71,-5,u,75,-1,"birch_planks")
        t.fill(u,76,-6,u,76,0,INK)
    for v in (-5,-1):
        t.fill(0,71,v,0,75,v,RED)
    t.fill(0,71,-4,0,74,-2,"air")
    t.fill(0,75,-4,0,75,-2,INK)
    for h,r in enumerate((1,2,2,1,0)):
        for k in range(-2,3):
            if abs(k)<=r+1:
                t.put(6,71+h,k-3,"air" if abs(k)<=r else INK)
    # 西三间东缝，后进板墙，前进实门北开、假门与方窗居南。西二间东缝另开方门。
    t.fill(11,71,-5,11,75,-1,WOOD)
    t.fill(11,71,3,11,75,5,INK)
    t.fill(11,71,4,11,74,5,"birch_planks")
    t.fill(11,73,4,11,74,4,"white_stained_glass")
    t.fill(11,75,1,11,75,2,INK)
    t.fill(16,71,4,16,75,5,WOOD)
    t.fill(16,71,4,16,75,4,RED)
    t.fill(16,75,1,16,75,3,INK)
    # 几腿罩和栏杆罩分清两间的前后进。后者两边留横槛。
    for a,c in ((6,11),(11,16)):
        t.fill(a,75,0,c,75,0,INK)
        for u in (a+1,c-1):
            t.put(u,74,0,"dark_oak_slab[type=top]")
            if a==11:
                t.put(u,71,0,WOOD)
                t.put(u,72,0,"dark_oak_slab")
    # 正座与三处宝座床分别靠北、南檐。西一间在床前另设几腿罩。
    t.fill(7,71,-5,10,71,-5,INK)
    t.fill(8,72,-5,9,73,-5,"yellow_terracotta")
    t.fill(8,71,-4,9,71,-4,WOOD)
    t.fill(8,72,-4,9,72,-4,"red_carpet")
    for u in (7,10):
        t.put(u,72,-5,RED)
    for a,c,k,rug in ((7,10,1,"green_carpet"),(12,15,-1,"cyan_carpet"),(17,21,1,"light_blue_carpet")):
        t.fill(a,71,k*4,c,71,k*5,INK)
        t.fill(a,72,k*4,c,72,k*4,rug)
        t.fill(a,72,k*5,c,72,k*5,WOOD)
    for v in (1,4):
        t.fill(17,75,v,21,75,v,INK)
        for u in (17,21):
            t.put(u,74,v,"dark_oak_slab[type=top]")
    for u in (17,21):
        t.fill(u,72,4,u,75,4,RED)
    # 进馆时顺一级高差，槛内与馆同平。馆西缝向北偏开的门与过厅不通视。
    t.fill(23,70,-1,23,70,7,"air")
    t.put(22,70,0,PALE)
    t.fill(22,70,1,22,75,5,INK)
    t.fill(22,70,1,22,73,3,"air")
    t.fill(22,69,1,22,69,3,WOOD)
    t.fill(21,70,1,21,70,3,"stone_brick_stairs[facing=west]")
    for u,v in ((3,-3),(9,2),(13,-2),(19,2)):
        t.fill(u-3,76,v,u+3,76,v,"dark_oak_log[axis=x]")
        t.put(u,75,v,"lantern[hanging=true]")


def _yanying_porch152(b):
    """展品3、样101-7、样101-1。东五间南沿一条浅廊，柱位仍随原五间。"""
    # 收原窗墙到内檐，不把两山凿穿。檐柱内正好留一格通行。
    posts=(2519,2524,2528,2534,2538,2543)
    for x in range(2520,2543):
        if x in posts:
            b.set(x,70,2505,"andesite")
            b.fill(x,71,2505,x,73,2505,"stripped_spruce_log")
        elif not 2529<=x<=2533:
            b.set(x,70,2505,STONE)
            b.set(x,71,2505,WOOD)
            b.set(x,72,2505,WOOD if x in (2521,2540) else "white_stained_glass_pane")
            b.set(x,73,2505,WOOD)
            b.fill(x,70,2507,x,73,2507,"air")
        b.set(x,74,2505,"dark_oak_log[axis=x]")
    # 仅作夜行照明，灯下不占廊心和中门。
    for x in (2521,2541):
        b.set(x,73,2507,"lantern[hanging=true]")
    # 低屋后排原柱被填墙覆盖。恢复三根，与前柱对位，梁跨两檩。
    for x in (2508,2513,2518):
        b.set(x,70,2497,PALE)
        b.fill(x,71,2497,x,73,2497,"stripped_spruce_log")
        b.fill(x,74,2498,x,74,2500,"dark_oak_log[axis=z]")
    b.fill(2508,75,2499,2518,75,2499,"dark_oak_log[axis=x]")
    # 两段半瓦原只碰到下一行的棱。补瓦底，与木梁接实，不加层也不动岸线。
    for x in range(2508,2519):
        for z in (2498,2500):
            b.set(x,75,z,"deepslate_tile_slab[type=top]")
    for x in range(2458,2467):
        for z in (2530,2532):
            b.set(x,74,z,"deepslate_tile_slab[type=top]")
    for x in (2458,2466):
        b.set(x,74,2531,"dark_oak_log[axis=x]")


def _yanying_sides(b):
    # 卷首619与院藏总图北墙下的双列。沿既有山坡东脚收短台基，不碰北面总墙。
    # 西排靠北，东排向南错出，夹在两山间的两小格按低屋顶接合。
    def wing(x,z,w,d,n,f="s",h=6):
        hall(b,x,69,z,w,d,bays=n,style="service",roof="gable",facing=f,
             h=h,overhang=1,base=1,interior=False)
        t=Room(b,x,z,f)
        # 以实后身收住公用房型的后门。屋内不猜用途或添匾。
        a=w//2
        r=d//2
        t.fill(-2,69,-r-2,2,69,-r-2,"air")
        t.fill(-a+1,70,-r,a-1,70,-r,STONE)
        t.fill(-a+1,71,-r,a-1,73,-r,"white_terracotta")
        for j in (-a+1,a-1):
            t.fill(j,71,-r,j,73,-r,"stripped_spruce_log")
        t.put(0,74,0,"lantern[hanging=true]")
        return t

    wing(2495,2498,25,7,5)
    wing(2531,2503,25,9,5,h=7)
    # 接檐共用两端山墙，横枋落中柱，柱前留浅檐。
    for x in range(2508,2519):
        b.fill(x,69,2496,x,69,2502,STONE)
        for z in (2497,2501):
            if x in (2508,2513,2518):
                b.set(x,70,z,PALE)
                b.fill(x,71,z,x,74,z,"stripped_spruce_log")
            b.set(x,74,z,"dark_oak_log[axis=x]")
        b.fill(x,70,2497,x,73,2497,"white_terracotta")
        for z in range(2496,2503):
            i=3-abs(2499-z)
            b.set(x,75+i//2,z,"deepslate_tile_slab" if i%2==0 else "deepslate_tiles")
        b.set(x,77,2499,"polished_deepslate_slab")
    b.fill(2511,69,2503,2515,69,2503,"stone_brick_stairs[facing=north]")

    # 荷池北岸的小方框与北墙门不在一处。只取单间尺度和临池踏口，
    # 两边短枋承檐，南北不砌墙，不把岸边小构件升格成殿或伸进水里。
    b.fill(2459,68,2529,2465,68,2533,STONE)
    for x in (2459,2465):
        for z in (2529,2533):
            b.set(x,69,z,PALE)
            b.fill(x,70,z,x,72,z,"stripped_spruce_log")
        b.fill(x,69,2530,x,69,2532,"spruce_fence")
        b.fill(x,73,2529,x,73,2533,"dark_oak_log[axis=z]")
    for z in (2529,2533):
        b.fill(2459,73,z,2465,73,z,"dark_oak_log[axis=x]")
    for z in range(2528,2535):
        j=3-abs(z-2531)
        b.fill(2458,74+j//2,z,2466,74+j//2,z,"deepslate_tile_slab" if j%2==0 else "deepslate_tiles")
    b.fill(2459,74,2531,2465,74,2531,"dark_oak_log[axis=x]")
    b.fill(2458,76,2531,2466,76,2531,"polished_deepslate_slab")
    b.land(2461,2535,2463,2535,67)
    b.water(2461,2536,2463,2536)
    b.fill(2461,68,2534,2463,68,2534,"stone_brick_stairs[facing=north]")
    b.fill(2461,67,2535,2463,67,2535,"stone_brick_stairs[facing=north]")
    _yanying_porch152(b)
    # 顺两山间的实土折向北房。高一级的露石用短踏步收头，不推平岸边缺口。
    for z in (2527,2528):
        b.set(2470,69,z,"stone_brick_stairs[facing=east]")
        for x in range(2471,2478):
            b.set(x,69,z,"andesite" if (x+z)%3 else "tuff")
        b.set(2478,69,z,"stone_brick_stairs[facing=west]")
    for x in (2482,2483):
        b.fill(x,68,2524,x,68,2527,"andesite")
    b.fill(2484,68,2524,2495,68,2524,"andesite")
    b.fill(2494,68,2520,2495,68,2523,"andesite")

    # 道光二十九年样101-1。西门两翼背向池，东檐开口。旧图西北角三间已涂，
    # 不把卷首北房的东山和门北一列连作转角房。北界留小门，勿叠竹林院门。
    for z in (2531,2589):
        wing(2551,z,17,7,3,"e")
    wall(b,2548,69,2512,2561,2512)
    wall(b,2569,69,2512,2676,2512)
    gate(b,2565,69,2512,w=9,d=5,facing="s",style="garden")
    # 后殿北的甬道仍落原位，转接图示墙口，不再直顶院墙。
    for x in range(2563,2608):
        b.fill(x,68,2519,x,68,2523,"andesite")
    b.fill(2563,68,2516,2567,68,2519,"andesite")
    b.fill(2563,68,2505,2567,68,2508,"andesite")

    # 黑线临池直列：沿原廊内侧收二、三、二间。东边留廊，水口不因加房而变窄。
    # 底座只用旧石廊，西边槛窗，中段通门，东边三段开扇，旧线在 x2552。
    for z in range(2611,2638):
        for x in (2550,2554):
            if z in (2611,2614,2618,2622,2626,2630,2634,2637):
                b.set(x,70,z,PALE)
                b.fill(x,71,z,x,73,z,RED)
            elif x==2550 or z not in (2615,2616,2617,2623,2624,2625,2631,2632,2633):
                b.set(x,70,z,STONE)
                b.set(x,71,z,INK)
                b.set(x,72,z,"white_stained_glass_pane")
                b.set(x,73,z,WOOD)
        if z in (2618,2630):
            b.fill(2550,74,z,2554,74,z,"dark_oak_log[axis=x]")
            b.fill(2550,73,z,2554,73,z,GREEN)
    # 图2-2B-87中段的东西两面皆出阶，齐旧地坪收在两池岸内。
    b.fill(2550,70,2623,2550,73,2625,"air")
    for x,facing in ((2549,"east"),(2555,"west")):
        b.fill(x,69,2623,x,69,2625,"stone_brick_stairs[facing="+facing+"]")
    b.fill(2548,68,2623,2548,68,2625,"andesite")
    b.fill(2556,68,2623,2556,68,2625,"stone_brick_stairs[facing=west]")
    # 踏步下原有土脚。两格外仍守两池原水位，避免自动补岸变宽。
    b.water(2547,2621,2547,2624)
    b.water(2557,2621,2557,2627)
    b.water(2558,2622,2558,2626)
    b.water(2546,2622,2546,2623)
    # 廊北肩原止于空地。墙脚沿坡回到廊角，短折让开西口水面。
    wall(b,2552,69,2598,2552,2605)

    # 贴改图中延英论道南屋明次三格，西边南北列与南墙交接，
    # 东边另有一短列。西南早图横屋、桥廊和南向旧城关均不复作。
    wing(2469,2655,15,7,3,"e")
    wing(2508,2659,11,5,3,"n")
    wall(b,2451,69,2663,2489,2663)
    wall(b,2451,69,2663,2451,2674)
    wall(b,2503,69,2663,2519,2663)
    wall(b,2520,69,2663,2548,2663,height=3)
    wall(b,2549,69,2663,2570,2663)
    # 夹墙北面的小门与含晖楼原后门共轴，收浅帽及掩扇，不立通天门楼。
    wall(b,2489,69,2663,2492,2663)
    wall(b,2500,69,2663,2503,2663)
    for x in (2493,2499):
        b.fill(x,69,2663,x,72,2663,INK)
        b.set(x,69,2663,PALE)
    b.fill(2493,73,2663,2499,73,2663,"dark_oak_log[axis=x]")
    for z in (2662,2663,2664):
        b.fill(2492,74,z,2500,74,z,"deepslate_tiles" if z==2663 else "deepslate_tile_slab")
    b.fill(2492,75,2663,2500,75,2663,"polished_deepslate_slab")
    for x in (2494,2498):
        b.fill(x,69,2663,x,72,2665,"spruce_planks")
    b.fill(2494,68,2651,2498,68,2669,"andesite")
    # 样101-1及院藏图均见窄溪向南绕亭。保留放大的曲渠台明，贴其外缘折向东。
    # 用定水线使桥脚、墙和原有点土不盖溪。东口仍留土颈，不强连前池。
    for a,c,u,v in (
        (2510,2615,2514,2620),(2511,2620,2514,2623),(2512,2623,2514,2633),
        (2513,2633,2515,2646),(2513,2647,2516,2651),(2514,2651,2516,2654),
        (2515,2654,2520,2656),(2519,2655,2525,2657),(2524,2656,2530,2658),
        (2529,2657,2539,2659),(2538,2656,2543,2658),(2542,2655,2550,2657),
        (2550,2653,2554,2656),(2552,2650,2556,2654),(2555,2648,2558,2651),
        (2557,2646,2560,2649)):
        b.water(a,c,u,v)
    # 西北窄口一横，未绘亭盖。桥高、石板、短栏和踏口推拟，不落水柱。
    b.fill(2496,68,2627,2509,68,2629,"andesite")
    for x in (2510,2511,2515,2516):
        b.fill(x,65,2626,x,68,2630,"tuff")
        b.fill(x,68,2626,x,68,2630,PALE)
    b.fill(2512,68,2626,2514,68,2630,"polished_andesite")
    for x in (2511,2515):
        b.fill(x,67,2626,x,67,2630,"stone_bricks")
    for z in (2626,2630):
        b.fill(2511,69,z,2515,69,z,"andesite_wall")
        for x in (2510,2516):
            b.set(x,69,z,"chiseled_stone_bricks")
            b.set(x,70,z,"smooth_stone_slab")
    b.fill(2517,68,2627,2517,68,2629,"andesite")
    b.fill(2518,69,2627,2518,69,2629,"stone_brick_stairs[facing=east]")
    # 亭西、沿池屋南的隔墙转折。图示跨水处只架小梁，留过水洞。
    wall(b,2548,69,2643,2548,2663,height=3)
    b.fill(2548,69,2655,2548,69,2657,STONE)
    for z in (2654,2658):
        b.fill(2548,65,z,2548,68,z,"tuff")
    # 岸角零星石脚，不铺整条方石底。
    for x,z in ((2511,2624),(2512,2634),(2512,2646),(2517,2650),(2514,2655),
                (2522,2658),(2527,2655),(2533,2660),(2540,2655),(2551,2657),(2557,2652)):
        b.fill(x,65,z,x,67,z,"tuff")
        b.set(x,68,z,"mossy_cobblestone" if x%2 else "andesite")
    # 夹道向东行至池南山脚。卷首673对应涂去的三间小殿，不立。另按院藏图补夹墙内横列。
    # 两端不越出本组的山脚。与含晖楼东横房隔出通道。
    wall(b,2560,69,2674,2570,2674)
    wall(b,2570,69,2674,2584,2679)
    wall(b,2584,69,2679,2620,2679)
    wall(b,2570,69,2663,2584,2667)
    # 588第101页横列 X732、738、744、750、756、761、767。六格仅取柱距。
    # 通用房型强制奇数开间，沿用其台明、山面、屋架，另按七根柱线重排前后檐。
    wing(2599,2670,29,7,5)
    cols=(2585,2590,2595,2600,2605,2609,2613)
    for z,k in ((2673,1),(2667,-1)):
        b.fill(2585,73,z+k,2613,74,z+k,"air")
        for x in range(2585,2614):
            b.set(x,73,z,WOOD)
            if x in cols:
                b.set(x,70,z,"andesite")
                b.fill(x,71,z,x,73,z,"stripped_spruce_log")
                b.set(x,73,z+k,"dark_oak_stairs[half=top,facing="+("north" if k==1 else "south")+"]")
                b.set(x,74,z+k,"dark_oak_log[axis=z]")
            elif k<0:
                b.set(x,70,z,STONE)
                b.fill(x,71,z,x,72,z,"white_terracotta")
            elif 2596<=x<=2599:
                b.fill(x,70,z,x,72,z,"air")
            else:
                b.set(x,70,z,STONE)
                b.fill(x,71,z,x,72,z,"white_stained_glass_pane")
    b.fill(2597,69,2675,2599,69,2675,"stone_brick_stairs[facing=north]")
    b.set(2600,69,2675,"air")
    _qingxia_six156(b,cols)
    # 样101-1，北边线起伏并入山脚，南边单线继续。内墙不拐去封堵山路。
    for x,z,h in ((2618,2667,71),(2619,2667,70),(2619,2668,69),(2620,2666,70),(2621,2666,69)):
        b.fill(x,68,z,x,h-1,z,"tuff")
        b.set(x,h,z,"mossy_cobblestone" if h==70 else "andesite")
    wall(b,2620,69,2679,2641,2679)
    wall(b,2641,69,2679,2663,2674)
    wall(b,2663,69,2674,2681,2670)


def xishuang(b):
    # 清夏斋，道光二十九年重修红线。镜虹馆、天临海镜、流杯亭。
    land(b,704,914,727,943)
    path(b,(715,917.75),(715,943.75),w=7)
    # 图 100、101 与表十二。两殿面宽各八丈五尺，前殿一卷、后殿拟作硬山双卷。
    cols=(-27,-20,-12,-5,5,12,20,27)
    walk(b,(715,928.5),(715,933.5),w=9)
    t=house(b,715,936,55,21,7,None,roof="xie",h=9,base=2)
    move_screen(t,cols,-8,-10,77,outer=True)
    # 后檐支摘窗出檐柱缝。两翼山墙接至檐柱，前廊向西通曲廊。
    for side in (-27,27):
        t.fill(side,71,-9,side,76,-8,"white_terracotta")
    summer_front(t)
    # 先作错缝两排屋架，让高殿和馆的山墙收住两头的屋面。
    west=Room(b,*P(721.75,924.75),"s")
    _cx_frame(west,(0,6,11,16),-6,0,77,"gable")
    _cx_frame(west,(6,11,16,22),0,6,77,"gable")
    house(b,715,924,55,13,7,None,roof="gable",h=9,base=2)
    t=house(b,715,927,55,13,7,None,roof="gable",h=9,base=2)
    move_screen(t,cols,3,6,77,outer=True)
    t=Room(b,*P(715,925.5),"s")
    t.fill(-26,70,-5,26,70,3,WOOD)
    t.fill(-26,71,-5,26,75,3,"air")
    for a in cols[1:-1]:
        t.put(a,71,0,PALE)
        t.fill(a,72,0,a,76,0,RED)
    move_screen(t,cols[2:-2],-12,-9,77)
    for a in cols[2:-2]:
        t.fill(a,72,-12,a,76,-12,RED)
        t.put(a,71,-12,PALE)
        if abs(a)==12:
            t.fill(a,71,-11,a,76,-10,"white_terracotta")
    summer_rear(t)
    # 穿堂东西中一间落地开门，南北两间作窗，前后殿通铺。
    t.fill(-4,69,13,4,69,31,STONE)
    t.fill(-4,70,13,4,70,31,WOOD)
    t.fill(-3,71,12,3,75,32,"air")
    for side in (-1,1):
        for v in range(13,32):
            a=4*side
            if 20<=v<=24:
                t.fill(a,71,v,a,74,v,"air")
                t.put(a,70,v,"stone_brick_stairs[facing="+("west" if side>0 else "east")+"]")
                t.put(a+side,69,v,"stone_brick_stairs[facing="+("west" if side>0 else "east")+"]")
            elif v in (13,19,25,31):
                t.fill(a,71,v,a,75,v,RED)
                t.put(a,71,v,PALE)
            else:
                t.fill(a,71,v,a,72,v,INK)
                t.fill(a,73,v,a,74,v,"white_stained_glass_pane")
            t.put(a,75,v,GREEN)
    # 图99前殿前阶与池台衔接。一级下至台面，原两格低洼处接平。
    t.fill(-4,69,55,4,69,57,PALE)
    # 前卷窗外移到檐柱后，两山亦封至檐柱。东尽间只从北卷进套殿。
    for side in (-27,27):
        t.fill(side,71,10,side,71,11,STONE)
        t.fill(side,72,10,side,77,11,"white_terracotta")
    # 北接后殿八方罩，前金设几腿罩。南接前殿后檐明间，轴上不设门扇。
    for h,r in enumerate((2,3,3,3,2,1)):
        for i in range(-4,5):
            if abs(i)>r:
                t.put(i,71+h,12,INK if abs(i)==r+1 else WOOD)
    for side in (-1,1):
        t.fill(4*side,71,8,4*side,76,8,RED)
        t.put(3*side,75,8,"dark_oak_slab[type=top]")
    t.fill(-4,76,8,4,76,8,INK)
    # 两处临院外口只在穿堂中间，翼扇收在立柱侧，前后两间各做支摘窗。
    for a in (-4,4):
        for v in (16,28):
            t.fill(a,73,v,a,74,v,INK)
        for v in (20,24):
            t.fill(a,71,v,a,74,v,RED)
            t.fill(a,72,v,a,73,v,"birch_planks")
    mirror_hall(house(b,729.75,926.25,21,17,3,None,roof="gable",style="study"))
    _mirror_suite(west)
    cross_pavilion(b)
    x,z=P(715,936)
    lintel(b,x,77,z+10,"清夏齋")
    walk(b,(708,938),(706,938),(706,940),(702,940),(702,948),(700.75,948))
    # 两截墙接门座的南北梢间，门内保持同高地坪。
    wall(b,2548,69,2512,2548,2523)
    wall(b,2548,69,2539,2548,2543)
    wall(b,2548,69,2577,2548,2581)
    # 样101-1及卷四页181，西门中高两低皆悬山，只有当心间通园。
    x,z=P(701,928)
    house(b,701,928,13,7,1,None,f="e",h=7,roof="gable")
    for a in (-3,3):
        for i in (-1,1):
            b.fill(x+a,70,z+2*i,x+a,73,z+3*i,RED)
    b.fill(x-3,74,z-2,x-3,74,z+2,INK)
    b.plaque(x-4,74,z,"悅心園",facing="west")
    for side in (-1,1):
        t=z+12*side
        house(b,701,928+side*3,11,7,1,None,f="e",h=6,roof="gable")
        # 撤去墙帽穿入次间的部分。外檐封下槛，内侧从门洞两边入次间。
        b.fill(x-1,70,t-4,x+1,74,t+4,"air")
        for f in (-1,1):
            a=x+f*3
            b.fill(a,70,t-3,a,70,t+3,STONE)
            b.fill(a,71,t-3,a,71,t+3,INK)
            b.fill(a,72,t-3,a,72,t+3,"white_stained_glass_pane")
            for u in (-3,0,3):
                b.fill(a,71,t+u,a,72,t+u,RED)
            b.fill(x+f*5,69,t-3,x+f*5,69,t+3,"air")
            b.fill(x+f*5,68,t-3,x+f*5,68,t+3,PALE)
        b.fill(x-1,70,z+6*side,x+1,72,z+7*side,"air")
        b.fill(x-1,73,z+6*side,x+1,73,z+7*side,"dark_oak_log[axis=x]")
        rock(b,715+8*side,941,5)
    # 西面坡脚接门前。图示前陛按地势分段，东面沿用内院台阶。
    # 岸阶下段低于公共地坪。锁定原站岸肩与第一段的标高，防坡土盖阶。
    b.land(x-12,z-1,x-11,z+1,66)
    b.land(x-10,z-2,x-9,z+2,67)
    b.fill(x-12,66,z-1,x-11,66,z+1,"tuff")
    for a,y in ((-10,67),(-8,68),(-5,69)):
        b.fill(x+a,y,z-1,x+a,y,z+1,"stone_brick_stairs[facing=east]")
        for j in (-2,2):
            b.set(x+a,y,z+j,PALE)
    for a,y in ((-9,67),(-7,68),(-6,68)):
        b.fill(x+a,y,z-2,x+a,y,z+2,STONE)
    # 西门内经院南下接折廊，踏口置两柱之间。
    u,v=P(704.25,940)
    b.fill(u-1,69,v-3,u+1,69,v-3,"stone_brick_stairs[facing=south]")
    # 图2-2B-87，平台中部出水阶。踏面五格，两边各一格石带。
    x,z=P(715,942)
    b.fill(x-25,69,z-8,x+25,69,z+1,PALE)
    b.fill(x-8,69,z+1,x+8,69,z+7,PALE)
    # 土岸止于池北，最低一级贴既有池线。不向池内延长便道。
    b.land(x-5,z+10,x+5,z+11,68)
    for j in range(4):
        b.fill(x-4,64,z+8+j,x+4,68,z+8+j,STONE)
    for a,y in ((8,69),(11,68),(12,67)):
        b.fill(x-2,y,z+a,x+2,y,z+a,"stone_brick_stairs[facing=north]")
    b.fill(x-3,66,z+12,x+3,66,z+12,STONE)
    for i in (-3,3):
        b.set(x+i,69,z+8,PALE)
        b.fill(x+i,69,z+9,x+i,69,z+10,"smooth_stone_slab")
        b.set(x+i,68,z+11,PALE)
        b.set(x+i,67,z+12,PALE)
    b.water(*P(709,945),*P(721,949))
    rock(b,706,925)
    garden(b,(706,931),(721,920),(724,932),(725,944))
    cup_stone(b)
    # 延英论道与西池龙王庙。
    land(b,684,947,700,951)
    land(b,653,926,666,938)
    house(b,688,949,29,11,3,None,roof="gable")
    path(b,(688,949),(688,955))
    shrine(b,657,932,21,13,3,"river","e")
    fence(b,(653,926),(666,926),(666,938),(653,938),(653,926))
    through(b,666,932,1,2)
    door(b,666,932,"e",9,"temple")
    path(b,(657,932),(667,932))
    rock(b,675,937,8,9)
    # 龙王庙东墙内及南岸石脚旁的实土，避开西池的两道水口。
    garden(b,(665.25,929),(677.25,938.75),(686,938),(670,943),t="oak")
    _yanying_sides(b)
    _yanshou(b)
    _qingxia_lanes137(b)

def qingxia_slope176(A,low,ox=0,oz=0):
    """清夏斋池南横房。墙顶交接和南冈散踏依原地势推拟。"""
    from blockstates import sid
    edits={}
    def put(x,y,z,after,was="air"):
        p=(x,y,z)
        assert p not in edits,p
        edits[p]=(sid(was),sid(after))

    turf="grass_block[snowy=false]"
    # 展品三夹道北线。沿原迹收束西端墙脊及东端石脚，中间六格横房不开后门。
    for z in range(2660,2663):
        put(2548,68,z,"tuff",turf)
    for z,a,b in ((2663,2548,2571),(2664,2571,2575),(2665,2575,2578),(2666,2578,2582)):
        for x in range(a,b+1):
            put(x,68,z,"tuff",turf)
    put(2548,72,2663,"deepslate_tiles","deepslate_tile_slab")
    put(2548,73,2663,"deepslate_tile_slab")
    put(2548,71,2664,"deepslate_tiles","deepslate_tile_slab")
    put(2548,72,2664,"deepslate_tile_slab")
    put(2618,72,2667,"andesite_slab")
    # 在山墙与院墙的交处两面压瓦。各自承住，避免和房檐只斜角相触。
    for x in (2584,2614):
        for z in (2666,2668):
            put(x,73,z,"deepslate_tiles","deepslate_tile_slab")
            put(x,74,z,"deepslate_tile_slab")
    for x in range(2586,2613):
        if x in (2590,2595,2600,2605,2609):continue
        for z in (2667,2673):
            put(x,68,z,"tuff","moss_block" if (x,z)==(2603,2673) else turf)
    for x in (2585,2613):
        for z in range(2668,2673):
            put(x,68,z,"tuff","coarse_dirt" if (x,z)==(2613,2671) else turf)
    for x in range(2597,2600):
        for z in (2674,2675):
            put(x,68,z,"andesite",turf)
    # 前池南冈。只在干坡折落处置散踏。西池口、小殿旧框和夹道南线均不穿改。
    for x,y,z in ((2560,68,2656),(2558,67,2656),(2555,67,2658),(2551,68,2660),
                  (2569,68,2651),(2574,67,2648),(2583,67,2651),(2583,68,2654),
                  (2586,69,2656),(2591,70,2660),(2601,69,2662)):
        put(x,y-1,z,"tuff" if x%2 else "andesite","gravel" if (x,z)==(2583,2651) else turf)
        put(x,y,z,"andesite_slab" if z%2==0 else "stone_slab")
    for x in (2587,2588):
        put(x,68,2656,"tuff",turf)
        put(x,69,2656,"andesite" if x==2587 else "tuff")
    put(2588,70,2656,"andesite_slab")
    pending=[]
    for (x,y,z),(prior,value) in edits.items():
        p=(z-oz,y-low,x-ox)
        if A[p]==value:continue
        if A[p]!=prior:raise ValueError(("清夏斋池南横房",x,y,z,int(A[p]),prior))
        pending.append((p,value))
    for p,value in pending:A[p]=value
    return len(pending)


def qingxia_ends172(A,low,ox=0,oz=0):
    """清夏斋池南横房。沿六格旧柱接脊下和檐下，两端踏石皆为推拟。"""
    from blockstates import sid
    edits={}
    def put(x,y,z,after,was="air"):
        p=(x,y,z)
        assert p not in edits,p
        edits[p]=(sid(was),sid(after))

    turf="grass_block[snowy=false]"
    cols=(2585,2590,2595,2600,2605,2609,2613)
    # 展品三夹道六格。只收原有梁上和柱下，不叠样101-1下层的山边三间。
    for x in cols:
        for z in (2667,2673):
            put(x,68,z,"andesite","coarse_dirt" if (x,z)==(2605,2667) else turf)
        if x not in (2585,2613):
            put(x,75,2670,"stripped_spruce_log[axis=y]")
    for a,b in zip(cols,cols[1:]):
        for x in range(a+1,b):
            for z in (2666,2674):
                # 南门上方保留通木及灯前旧净空。
                if z==2674 and a==2595:continue
                put(x,74,z,"dark_oak_slab[type=top]")
    # 先后相接的两小段北墙根。沿旧坡在东折角压住原来仅斜相邻的两石。
    for x in (2582,2583,2584,2614,2615,2616,2617):
        put(x,68,2667,"tuff","moss_block" if x==2617 else turf)
    put(2619,68,2666,"tuff",turf)
    put(2619,69,2666,"andesite")
    put(2619,70,2666,"mossy_cobblestone")
    # 两山台沿原有北侧半石，南侧各取一处。夹道两端就土脊点石，避开正阶全列。
    for x in (2583,2615):
        for z in (2666,2668,2674):
            put(x,68,z,"tuff",turf)
        put(x,69,2674,"polished_andesite_slab")
    for x,z in ((2576,2671),(2580,2671),(2617,2673),(2619,2671)):
        put(x,68,z,"tuff",turf)
        put(x,69,z,"andesite_slab")
    pending=[]
    for (x,y,z),(prior,value) in edits.items():
        p=(z-oz,y-low,x-ox)
        if A[p]==value:continue
        if A[p]!=prior:raise ValueError(("清夏斋池南横房",x,y,z,int(A[p]),prior))
        pending.append((p,value))
    for p,value in pending:A[p]=value
    return len(pending)


def _qingxia_six156(b,cols):
    # 展品三只取七线六格。把遗留的五间内梁移回现有檐柱，托木做法推拟。
    for x in (2596,2602,2608):
        b.fill(x,74,2668,x,74,2672,"air")
        for z in (2667,2673):
            b.set(x,74,z,"dark_oak_log[axis=x]")
    for x in cols[1:-1]:
        b.fill(x,74,2667,x,74,2673,"dark_oak_log[axis=z]")
        b.set(x,73,2668,"spruce_stairs[half=top,facing=north]")
        b.set(x,73,2672,"spruce_stairs[half=top,facing=south]")
    # 东山接墙按西端起高，台沿设散踏。墙身不断，墙的两边分别通行。
    for z in (2666,2668):
        b.fill(2614,71,z,2617,71,z,"air")
    wall(b,2614,69,2667,2617,2667,height=5)
    for x,z in ((2615,2666),(2615,2668),(2583,2666),(2583,2668)):
        b.set(x,69,z,"andesite_slab[type=bottom]")


def qingxia_bank156(A,low,ox=0,oz=0):
    """样101-1前池南土山石带。顺原坡补散石，沿用池岸草脚，不立栈道。"""
    from blockstates import NAME,sid
    edits=[]
    # X、Z、原地表方块标高，以下每列自下而上。两簇山脚间错一步留隙。
    stones=((2602,2659,67,"ta"),(2603,2659,67,"ttm"),(2603,2660,68,"a"),
            (2604,2660,67,"ttas"),(2604,2659,67,"ttm"),(2604,2658,67,"a"),
            (2605,2660,67,"ta"),(2605,2659,67,"m"),
            (2606,2660,67,"th"),(2606,2659,67,"a"),(2606,2658,67,"s"),
            (2605,2658,67,"t"),(2605,2657,67,"s"),(2605,2656,66,"tk"),
            (2607,2659,67,"tm"),(2607,2658,67,"tta"),(2607,2657,66,"tm"),
            (2608,2658,67,"ttm"),(2608,2659,67,"s"),(2609,2658,67,"ta"),
            (2609,2657,66,"ttta"),(2610,2657,66,"tm"),(2609,2656,66,"a"))
    stone=dict(t="tuff",a="andesite",s="stone",m="mossy_cobblestone",
               h="andesite_slab[type=bottom]",k="stone_slab[type=bottom]")
    for x,z,y,layers in stones:
        for i,code in enumerate(layers):
            p=z-oz,y+i-low,x-ox
            old=int(A[p])
            v=sid(stone[code])
            if old==v:
                continue
            if NAME[old]!=("air" if i else "grass_block"):
                raise ValueError(("清夏斋池南坡脚已变",x,y+i,z,NAME[old]))
            edits.append((p,v))
    for p,v in edits:
        A[p]=v
    return len(edits)


def _qingxia_lanes137(b):
    # 样101-1夹道北短列明间前后两短框，东山下细线横截夹道。
    # 588展品三亦见短线。按穿房及一进小门概括，非涂去的城关。
    for z in (2661,2663):
        b.fill(2507,70,z,2509,72,z,"air")
        b.fill(2507,69,z,2509,69,z,"polished_andesite")
        for x in (2506,2510):
            b.fill(x,70,z,x,72,z,"stripped_spruce_log")
        b.fill(2506,73,z,2510,73,z,"dark_oak_log[axis=x]")
    b.fill(2507,69,2664,2509,69,2664,"stone_brick_stairs[facing=north]")
    for x in (2506,2510):
        b.fill(x,70,2662,x,72,2662,WOOD)
        b.set(x,69,2664,PALE)
    for lo,hi in ((2663,2666),(2672,2674)):
        wall(b,2512,69,lo,2512,hi)
    for z in (2666,2672):
        b.set(2512,69,z,PALE)
        b.fill(2512,70,z,2512,72,z,"stripped_spruce_log")
    for z in (2667,2671):
        b.fill(2512,69,z,2513,71,z,WOOD)
        b.fill(2512,72,z,2513,72,z,INK)
    b.fill(2512,73,2666,2512,73,2672,"dark_oak_log[axis=z]")
    b.fill(2512,74,2666,2512,74,2672,"deepslate_tiles")
    for x in (2511,2513):
        b.fill(x,74,2666,x,74,2672,"deepslate_tile_slab")
    b.fill(2512,75,2666,2512,75,2672,"polished_deepslate_slab")

    # 绕小土脊南麓。收在南檐旧路西端，沿用横列六格，后檐不开新门。
    for a,c,u,v in ((2507,2665,2509,2669),(2499,2668,2546,2669),
                    (2545,2670,2546,2672),(2547,2671,2574,2672),
                    (2573,2673,2574,2673),(2575,2673,2581,2674),
                    (2580,2675,2581,2676),(2582,2675,2596,2676)):
        b.fill(a,68,c,u,68,v,"andesite")
    b.fill(2512,68,2668,2512,68,2670,"polished_andesite")
    b.set(2601,69,2675,"air")  # 原奇数柱网偏出门外的一格孤阶
    for x in (2596,2599):
        b.fill(x,70,2672,x,72,2673,WOOD)
        b.set(x,72,2672,INK)
    b.fill(2596,73,2673,2599,73,2673,"dark_oak_log[axis=x]")

    # 方亭东、前池西实土颈。沿高下铺分段踏石，不跨溪、不在池里加柱。
    b.fill(2550,69,2643,2551,69,2643,"stone_brick_stairs[facing=north]")
    b.fill(2550,68,2644,2553,68,2645,"andesite")
    b.fill(2554,68,2644,2554,68,2645,"stone_brick_stairs[facing=west]")
    b.fill(2555,67,2644,2555,67,2645,"andesite")
    b.fill(2556,67,2644,2556,67,2645,"stone_brick_stairs[facing=west]")
    b.land(2555,2644,2556,2645,67)
    # 紧贴旧溪口的肩部也随原坡下降，避免自动补岸在小径旁形成两格的陡台。
    b.land(2554,2643,2556,2643,67)
    b.land(2557,2642,2564,2643,66)
    b.land(2564,2644,2564,2645,66)
    b.land(2554,2646,2555,2646,67)
    b.land(2561,2650,2561,2652,67)
    b.land(2557,2644,2563,2645,66)
    b.land(2562,2646,2563,2649,66)
    b.land(2562,2650,2563,2652,67)
    b.fill(2557,66,2644,2563,66,2645,"andesite")
    b.fill(2562,66,2646,2563,66,2649,"andesite")
    b.fill(2562,67,2649,2563,67,2649,"stone_brick_stairs[facing=south]")
    b.fill(2562,67,2650,2563,67,2652,"andesite")
    b.fill(2562,68,2653,2563,68,2653,"stone_brick_stairs[facing=south]")
    for a,c,u,v in ((2562,2654,2563,2660),(2562,2660,2575,2661),
                    (2574,2662,2575,2662),(2576,2662,2582,2663),
                    (2581,2664,2611,2664),(2582,2663,2611,2663)):
        b.fill(a,68,c,u,68,v,"andesite")
    # 样101-1涂掉小殿之北有石带。循山脚零星点砌，不把图中山线当实墙。
    for x,z,h in ((2566,2656,69),(2567,2656,70),(2567,2655,69),
                  (2568,2656,69),(2568,2657,69),(2576,2658,69),
                  (2577,2658,70),(2578,2658,71),(2578,2659,69),
                  (2579,2658,70),(2579,2657,69),(2580,2658,69),
                  (2598,2660,69),(2599,2659,69),(2599,2660,70),(2600,2660,69)):
        b.fill(x,67,z,x,h-1,z,"tuff")
        b.set(x,h,z,"mossy_cobblestone" if (x+z)%3==0 else "andesite")

    # 留原坡的几处低脊。道路绕山脚走，路上方不拓台。
    b.land(2576,2657,2579,2657,70)
    b.land(2549,2668,2567,2668,69)
    b.land(2550,2669,2567,2669,69)
    b.land(2577,2671,2579,2671,69)
    b.land(2580,2672,2580,2672,69)
    for z,a,c,h in ((2655,2578,2579,70),(2656,2576,2584,70),
                    (2657,2580,2588,70),(2658,2580,2592,70),(2659,2583,2591,70),
                    (2660,2581,2597,69),(2661,2583,2601,69),(2662,2585,2599,69)):
        b.land(a,z,c,z,h)

    # 样101-1，十字亭东侧隔墙自寺西南角下到池边。北岸收放脚。
    # 过水段、南岸接山段暂缺，不续成通桥，也不在旧岸路上立闸。
    wall(b,2676,69,2625,2676,2630)
    for z in range(2627,2631):
        b.fill(2676,65,z,2676,68,z,STONE)
    for k in (-1,1):
        b.fill(2676+k,65,2629,2676+k,68,2630,"tuff")
        b.fill(2676+k,69,2629,2676+k,69,2630,"polished_andesite")
        b.fill(2676+2*k,65,2630,2676+2*k,67,2630,"tuff")
        b.set(2676+2*k,68,2630,"andesite")
    b.land(2674,2628,2674,2629,67)
    b.land(2678,2628,2678,2629,67)
    b.water(2673,2631,2679,2632)


def _yanshou_bridge(b):
    # 样101-7东墙小门、样097-2门外桥口。沿旧桥轴和水脚，券形及栏板仅示意。
    t=Room(b,*P(766,934),"s")
    b.water(t.x-11,t.z-4,t.x+11,t.z+4)
    for u in (-16,16):
        b.land(t.x+u-1,t.z-4,t.x+u+1,t.z+4)
    for u in range(-16,17):
        i=16-abs(u)
        up="east" if u<0 else "west"
        down="west" if u<0 else "east"
        h=68+min(2,i)
        # 把两端压到原有墩脚。收分处半砖递进，跨中不下桩。
        bottom=61 if i<4 else (67 if i<6 else 68 if i<9 else 69)
        t.fill(u,bottom,-3,u,h-1,3,STONE)
        if i in (5,8):
            t.fill(u,bottom,-3,u,bottom,3,"stone_brick_stairs[half=top,facing="+down+"]")
        t.fill(u,h,-3,u,h,3,PALE)
        if i in (1,2):
            t.fill(u,h,-2,u,h,2,"stone_brick_stairs[facing="+up+"]")
        for v in (-3,3):
            if i>=4:
                t.put(u,69,v,"chiseled_stone_bricks" if u==0 else "polished_andesite")
            t.put(u,h,v,"polished_andesite")
            if i in (0,4,10,16):
                t.fill(u,61 if i==0 else h+1,v,u,h+2,v,"chiseled_stone_bricks")
                t.put(u,h+3,v,"smooth_stone_slab")
            else:
                t.put(u,h+1,v,"andesite_wall")


def _yanshou_door(b,x,z,outer):
    # 山口外门与分院小门均取一间。分院口本无明确标记，仅沿用旧稿的通路。
    from timber import _Frame, _roof
    t=Room(b,x,z,"e")
    t.fill(-2,69,-1,2,74,1,"air")
    t.fill(-2,68,-2,2,68,2,PALE)
    for i in (-3,3):
        for j in (-1,1):
            t.put(i,69,j,STONE)
            t.fill(i,70,j,i,74,j,RED if outer else INK)
            t.fill(i,74,-1,i,74,1,"dark_oak_log[axis=x]")
        t.fill(i,69,0,i,73,0,WHITE)
        t.fill(i*2//3,69,0,i*2//3,73,0,"spruce_planks")
    for j in (-1,1):
        t.fill(-3,74,j,3,74,j,"dark_oak_log[axis=z]")
        t.fill(-1,74,j,1,74,j,GREEN if outer else INK)
    t.fill(-2,73,0,2,73,0,INK)
    _roof(_Frame(b,x,z,"e"),75,7,3,2,"gable","gray","service",(-3,3))


def _yanshou_porch(b,x,z,f,depth,n,door):
    # 图99、100。只在朝院侧有平行线的排房收进门窗，进深从原檐柱内量。
    t=Room(b,x,z,f)
    a=3*n
    line=depth-2
    t.fill(1-a,70,line+1,a-1,74,depth,"air")
    for u in range(6-a,a,6):
        for v in (line,depth):
            t.put(u,70,v,STONE)
            t.fill(u,71,v,u,74,v,"stripped_spruce_log")
    t.fill(-a,75,line,a,75,line,"dark_oak_log[axis=x]")
    for k in range(n):
        u=6*k+3-a
        t.fill(u-2,74,line,u+2,74,line,INK)
        if k==door:
            # 保留原阶，门心三格，扇框窗棂为推拟。
            for i in (u-2,u+2):
                t.fill(i,70,line,i,71,line,"spruce_planks")
                t.fill(i,72,line,i,73,line,"dark_oak_fence")
        else:
            t.fill(u-2,70,line,u+2,70,line,STONE)
            t.fill(u-2,71,line,u+2,71,line,WOOD)
            t.fill(u-2,72,line,u+2,73,line,"white_stained_glass_pane")
            t.fill(u,72,line,u,73,line,"spruce_fence")


def _yanshou_east(b):
    # 卷四第175、176页图99。三排小殿各三间，东厢分四格，南格与中排相接。
    # 北、中排南向，南排北向。东路为值守附院之说属研究者推断，不排固定僧舍。
    _siyi_range(b,2752,2535,"s",3,6,(1,),(1,2),"duty")
    _siyi_range(b,2752,2560,"s",3,6,(1,),(1,),"duty")
    _siyi_range(b,2752,2619,"n",3,6,(1,),(2,),"shelf")
    _siyi_range(b,2767,2553,"w",4,6,(1,),(1,2,3),"shelf",3)
    # 图99东院两端三间，朝院内各有一道横线。以八格进深比取二格，留中排原面。
    for z,f in ((2535,"s"),(2619,"n")):
        _yanshou_porch(b,2752,z,f,4,3,1)
    # 灯移至横梁东段，避开正门视线。
    b.set(2752,74,2560,"air")
    b.set(2754,74,2560,"lantern[hanging=true]")
    # 转角处借末格相通。避开厢房第三道隔扇，空出两格门洞。
    b.fill(2761,69,2560,2764,69,2561,WOOD)
    b.fill(2761,70,2560,2764,73,2561,"air")
    b.fill(2761,74,2560,2764,74,2561,"dark_oak_log[axis=x]")
    # 西侧夹门留出前后院通道，东头的短墙抵厢房山墙。
    fence(b,(755.5,929.5),(758,929.5))
    b.fill(2736,69,2560,2743,73,2560,WHITE)
    b.fill(2736,74,2560,2743,74,2560,"deepslate_tile_slab")
    b.fill(2738,69,2560,2740,72,2560,"air")
    framed_way(b,2739,69,2560)
    # 图99中排西侧方格北齐而南收。保留原夹道，以较横房低的短过门表示，顶式推拟。
    from timber import _Frame, _roof
    t=Room(b,2739,2559,"s")
    t.fill(-2,68,-2,2,68,2,PALE)
    for j in (-2,2):
        t.fill(-2,74,j,3,74,j,"dark_oak_log[axis=x]")
        for i in (-2,3):
            t.put(i,69,j,STONE)
            t.fill(i,70,j,i,73,j,"stripped_spruce_log")
    for i in (-2,3):
        t.fill(i,74,-2,i,74,2,"dark_oak_log[axis=z]")
    _roof(_Frame(b,2739,2559,"s"),75,6,5,1,"gable","gray","service",(-2,3))
    for x in (2739,2766):
        # 南边三间房旁的小段贴墙界面，图中小格不据作通园门。
        b.fill(x-2,69,2623,x+2,70,2623,STONE)
        b.fill(x-2,71,2623,x+2,73,2623,WHITE)
        b.fill(x-2,74,2623,x+2,74,2623,"deepslate_tile_slab")
    _yanshou_door(b,2736,2578,False)
    _yanshou_door(b,2776,2584,True)
    path(b,(748,932.5),(752,932.5),(752,941.25),w=3)
    path(b,(752,932.5),(752,929.5),w=3)
    path(b,(752,932.5),(748.75,932.5),(748.75,924.75),(752,924.75),(752,923.25),w=3)
    path(b,(752,924.75),(754.5,924.75),(754.5,925.5),w=3)
    path(b,(752,934),(762,934),w=3)


def _yanshou_wings(b):
    # 图99与图100均将两配殿画在前殿偏南，图100西穿堂与十字亭在一线。
    # 廊东侧敞开。向北五格仅见分界线，取作贴墙廊，不添有额房间。
    from timber import _Frame, _roof
    for x,f in ((2682,"e"),(2730,"w")):
        t=house(b,64+x/4,936,21,13,3,None,f=f,style="temple",roof="gable",h=9)
        # 两次间在明间过道两侧，木透隔不截断檐廊。无据不定像名。
        for i in (-1,1):
            t.fill(4*i,70,-5,4*i,76,-2,INK)
            t.fill(4*i,72,-4,4*i,75,-3,"spruce_fence")
            t.fill(4*i,76,-6,4*i,76,3,"dark_oak_log[axis=x]")
            t.fill(9*i,70,-4,9*i,70,-2,"spruce_slab")
            t.fill(6*i,70,-5,8*i,70,-5,WOOD)
            t.fill(6*i,71,-5,8*i,71,-5,"dark_oak_slab")
        if f=="e":
            # 十字亭东臂的廊面本已至西山，旧墙贯过廊心。保留两端柱，平接穿堂。
            t.fill(-2,69,-9,2,69,4,WOOD)
            t.fill(-2,70,-9,2,74,4,"air")
            # 图100明间东西两道重线都退入檐内。西廊的屋脊止于西檐，不穿入室内。
            t.fill(-3,75,-5,3,76,2,"air")
            for j in (-3,3):
                t.fill(-4,76,j,4,76,j,"dark_oak_log[axis=z]")
                t.fill(-3,75,j,3,75,j,GREEN)
                for k in (-1,1):
                    t.put(4*k,70,j,"smooth_sandstone")
                    t.fill(4*k,71,j,4*k,75,j,RED)
                    t.fill(3*k,70,j,3*k,71,j,INK)
                    t.fill(3*k,72,j,3*k,74,j,"mangrove_fence")
            # 西外檐的次间墙面内移，与明间门扇同线。贴北廊处仍留入堂的路。
            for k in (-1,1):
                lo,hi=sorted((k*5,k*9))
                t.fill(lo,70,-6,hi,75,-6,"air")
                t.fill(lo,70,-5,hi,71,-4,"air")
                t.fill(lo,70,-3,hi,71,-3,INK)
                t.fill(lo,72,-3,hi,74,-3,"white_stained_glass_pane")
                t.fill(lo,75,-3,hi,75,-3,"mangrove_fence")
                t.fill(7*k,72,-3,7*k,75,-3,"mangrove_planks")
                t.fill(lo,76,-3,hi,76,-3,"dark_oak_log[axis=z]")
                t.fill(10*k,71,-3,10*k,76,-3,RED)
                t.put(10*k,70,-3,PALE)
                t.fill(k*9,70,-2,k*9,70,-1,"spruce_slab")
        else:
            # 东配殿背接隔墙，过附院由北山旁的夹门。
            t.fill(-3,69,-8,3,69,-8,"air")
            t.fill(-3,70,-6,3,75,-6,"white_terracotta")
            t.fill(-3,70,-6,3,71,-6,WOOD)
            t.fill(-2,72,-6,2,74,-6,"white_stained_glass")
            for i in (-2,0,2):
                t.fill(i,72,-6,i,74,-6,"dark_oak_fence")
            t.fill(-2,70,-3,2,70,-3,INK)
            t.fill(-2,71,-3,2,71,-3,"spruce_slab")

    # 西耳房台明至廊头间留阶。图100廊宽约为穿堂全深的四分之三。
    t=Room(b,2681,2563,"e")
    grid=(-19,-11,-4,4,11,19)
    t.fill(-19,68,-4,19,68,4,PALE)
    t.fill(-19,68,-2,19,68,2,"andesite")
    for i in grid:
        t.fill(i,74,-4,i,74,4,"dark_oak_log[axis=x]")
        for j in (-4,4):
            t.put(i,69,j,STONE)
            t.fill(i,70,j,i,73,j,RED)
            t.put(i,73,j,GREEN)
    for j in (-4,4):
        t.fill(-19,75,j,19,75,j,"dark_oak_log[axis=z]")
    for i in (-8,8):
        t.put(i,74,4,INK)
        t.put(i,73,4,"lantern[hanging=true]")
    _roof(_Frame(b,t.x,t.z,"e"),76,39,9,1,"gable","gray","temple",grid)
    # 穿堂北山及其内侧踏口。让出西列内柱，不穿过次间窗扇。
    t.fill(-19,69,-1,-19,69,2,PALE)
    t.fill(-18,69,-1,-18,69,2,"stone_brick_stairs[facing=south]")
    t.fill(-19,70,-1,-18,73,2,"air")
    t.fill(-19,74,-1,-19,74,2,INK)
    t.fill(-19,75,-1,-19,75,2,"dark_oak_log[axis=x]")


def _yanshou_rear(b):
    # 图99、100后殿五间，向北接三间抱厦，两肩另见短折线。沿用原有供案。
    # 让出北墙内的一段院地。三间抱厦向北突出，两梢各少出两格，肩部进深从图比。
    t=Room(b,*P(741,921.75),"s")
    for i in (-1,1):
        _cx_frame(t,tuple(sorted((9*i,14*i))),-14,-7,78,"gable")
        t.fill(14*i,71,-13,14*i,76,-8,"white_terracotta")
        t.fill(14*i,73,-12,14*i,75,-10,"white_stained_glass_pane")
        t.fill(10*i,71,-14,13*i,76,-14,INK)
        t.fill(10*i,73,-14,13*i,75,-14,"spruce_fence")
        t.fill(13*i,71,-12,13*i,71,-9,"dark_oak_slab")
    house(b,741,918.75,19,9,3,None,base=2,h=9,style="temple",roof="gable")
    t=shrine(b,741,921.75,29,15,5,None)
    # 北侧不再作独立茶室。台明同高，从供座两旁接后抱厦，通北门。
    t.fill(-8,70,-10,8,70,-7,WOOD)
    t.fill(-2,71,-8,2,76,-7,INK)
    for i in (-1,1):
        t.fill(9*i,71,-12,9*i,75,-11,"air")
        t.fill(9*i,76,-12,9*i,76,-11,"dark_oak_log[axis=z]")
        t.fill(5*i,71,-9,7*i,75,-5,"air")
        t.fill(4*i,76,-9,8*i,76,-7,"dark_oak_log[axis=x]")
        t.fill(3*i,71,-12,3*i,76,-10,INK)
        t.fill(3*i,72,-11,3*i,75,-11,"spruce_fence")
        t.fill(4*i,77,-13,4*i,77,-8,"dark_oak_log[axis=z]")
        t.put(4*i,76,-12,"lantern[hanging=true]")
    # 图99、100北抱厦中段，内线在檐柱后约四分之一进深。两次间槛窗退至两肩前沿。
    t.fill(-9,77,-14,9,77,-14,"dark_oak_log[axis=x]")
    for side in (-1,1):
        a,c=sorted((4*side,8*side))
        t.fill(a,71,-16,c,76,-16,"air")
        t.put(3*side,71,-14,"smooth_sandstone")
        t.fill(3*side,72,-14,3*side,76,-14,"red_terracotta")
        t.fill(a,71,-14,c,71,-14,STONE)
        t.fill(a,72,-14,c,72,-14,INK)
        t.fill(a,73,-14,c,75,-14,"white_stained_glass_pane")
        t.fill(6*side,73,-14,6*side,75,-14,"mangrove_planks")
        t.fill(a,76,-14,c,76,-14,GREEN)
    # 两边各二间。格子取图100的横分，无据不派僧房、神龛。
    for x,opening in ((2687,0),(2729,1)):
        _siyi_range(b,x,2536,"s",2,6,(opening,),(1,),"shelf",5)
        _yanshou_porch(b,x,2536,"s",5,2,opening)
    t.fill(-4,71,-4,4,71,-1,"quartz_bricks")
    t.fill(-3,72,-1,3,72,-1,"cut_sandstone_slab")
    # 图100三间抱厦接后殿五间。保住明间内柱，背光收在柱间，龛侧走道照旧。
    for k in (-1,1):
        t.put(k*3,71,-5,"smooth_sandstone")
        t.fill(k*3,72,-5,k*3,79,-5,"red_terracotta")
        t.fill(k*3,77,-5,k*3,77,-2,"dark_oak_log[axis=z]")
        t.fill(k*3,78,-5,k*3,78,-2,INK)
        t.put(k*3,76,-2,"lantern[hanging=true]")
    t.fill(-3,79,-5,-3,79,-2,INK)
    t.fill(3,79,-5,3,79,-2,INK)
    t.fill(-3,80,-5,3,80,-2,INK)
    for i in range(-2,3):
        for j in range(-2,3):
            if i*i+j*j<=5:
                t.put(i,76+j,-5,GOLD if i*i+j*j>=4 else GREEN)
    t.figure(0,72,-3,"smooth_quartz")
    t.fill(-3,71,1,3,71,1,INK)
    for i in (-3,3):
        t.put(i,72,1,"red_candle[candles=3,lit=true]")
    t.put(0,72,1,"flower_pot")
    a,c=t.x,t.z
    # 后殿是内檐额。由南门外皮移至殿内，枋搭在明间两侧柱列的纵梁上。
    for i in (-3,3):
        t.fill(i,79,-2,i,79,4,"dark_oak_log[axis=z]")
    t.fill(-3,79,1,3,79,1,"dark_oak_log[axis=x]")
    lintel(b,a,79,c+1,"妙觀察智")


def _yanshou_gate(b):
    # 样101-1南墙穿过山门南内柱一线，两端窄，居中近方。明间接月台。
    from timber import _Frame, _roof
    x,z=P(741,944)
    t=Room(b,x,z-4,"s")
    cols=(-7,-4,4,7)
    rows=(-6,-4,4,6)
    t.fill(-8,69,-7,8,69,7,PALE)
    t.fill(-7,69,-6,7,69,6,"polished_andesite")
    t.fill(-3,69,-8,3,69,-8,"stone_brick_stairs[facing=south]")
    # 清去原院墙在门内的瓦帽，留门缝两侧的墙垛。不开第二道通往水边的阶。
    t.fill(-7,70,3,7,75,5,"air")
    for u in cols:
        t.fill(u,77,-6,u,77,6,"dark_oak_log[axis=z]")
        for v in rows:
            t.put(u,70,v,"smooth_sandstone")
            t.fill(u,71,v,u,76,v,RED)
            t.put(u,76,v,GREEN)
            t.put(u,75,v,"chiseled_sandstone")
    for v in rows:
        t.fill(-7,76,v,7,76,v,"dark_oak_log[axis=x]")
        t.fill(-3,76,v,3,76,v,GREEN)
    for k in (-1,1):
        t.fill(7*k,70,-3,7*k,75,3,"white_terracotta")
        t.fill(7*k,70,-3,7*k,71,3,STONE)
        for v in (-4,4):
            t.fill(5*k,70,v,6*k,71,v,STONE)
            t.fill(5*k,72,v,6*k,74,v,"mangrove_planks")
            t.fill(5*k,75,v,6*k,75,v,INK)
        # 两扇向内转，露出内柱与前后两檐间的深度。门扇与灯均为示意。
        t.fill(3*k,70,2,3*k,74,4,"mangrove_planks")
        for h in (70,73):
            t.fill(3*k,h,2,3*k,h,4,"dark_oak_log[axis=z]")
        t.put(3*k,72,2,"chiseled_sandstone")
        t.put(2*k,75,-4,"lantern[hanging=true]")
    t.fill(-3,75,4,3,75,4,INK)
    _roof(_Frame(b,x,z-4,"s"),78,15,13,2,"xie","gray","temple",cols)


def _yanshou_north(b):
    # 图100北墙小门有内外两道轮廓，石额在门北面，后抱厦踏道自成一段。
    from timber import _Frame, _roof
    x,z=P(741,916)
    t=Room(b,x,z,"s")
    t.fill(-3,69,-1,3,74,1,"air")
    t.fill(-3,68,-1,3,68,1,PALE)
    for k in (-1,1):
        t.fill(k*3,69,-1,k*3,73,1,"white_terracotta")
        t.fill(k*3,69,-1,k*3,70,1,STONE)
        t.fill(k*2,69,-1,k*2,72,1,"smooth_sandstone")
        t.fill(k*2,70,0,k*2,72,1,"mangrove_planks")
        t.fill(k*3,74,-1,k*3,74,1,"dark_oak_log[axis=z]")
    for v in (-1,1):
        t.fill(-3,74,v,3,74,v,"dark_oak_log[axis=x]")
    t.fill(-2,73,1,2,73,1,INK)
    lintel(b,x,73,z,"竹林院",stone=True,north=True)
    _roof(_Frame(b,x,z,"s"),75,7,3,1,"gable","gray","service",(-3,3))


def _yanshou_front(b):
    # 吉祥雲海只据作前殿外额。前殿供像数与身份未明，撤去通用的三像，留空案。
    # 图99前后均分出廊步，图100南廊较深。沿用正中通路及檐柱，仅在次间设槛扇。
    t=shrine(b,741,932,21,13,3,None)
    for side in (-1,1):
        for z in (-4,3):
            t.fill(3*side,71,z,3*side,77,z,INK)
            t.fill(3*side,73,z,3*side,76,z,"mangrove_fence")
            t.fill(4*side,78,z,8*side,78,z,"dark_oak_log[axis=x]")
        # 仅示意矮案、素屏，明间及北檐两侧均可走。
        t.fill(5*side,71,-2,9*side,71,-2,INK)
        t.fill(5*side,72,-2,9*side,76,-2,"mangrove_planks")
        t.fill(6*side,73,-2,8*side,75,-2,"spruce_planks")
        t.fill(5*side,77,-2,9*side,77,-2,"dark_oak_log[axis=x]")
        for i in (5,9):
            t.fill(i*side,72,-2,i*side,76,-2,RED)
            t.put(i*side,71,0,INK)
        t.fill(5*side,72,0,9*side,72,0,"dark_oak_slab")
        t.put(4*side,79,0,INK)
        t.put(4*side,78,0,INK)
        t.put(4*side,77,0,"lantern[hanging=true]")
    lintel(b,t.x,78,t.z+6,"吉祥雲海")


def _yanshou_edges124(b):
    # 样101-1北门两肩已无早图通向北墙的细线。只收铺地，不围死后院。
    from timber import _Frame, _roof
    path(b,(741,913.5),(741,915),w=3)
    for x in (2707,2708,2709):
        b.set(x,68,2502,PALE)
    # 图100西廊头让开耳房。廊脚与台明之间一条草缝，踏道在原位。
    b.fill(2678,68,2543,2685,68,2543,PALE)
    b.fill(2683,68,2543,2685,68,2543,STONE)
    for x in (2677,2685):
        # 北山两柱的础石应与堂面齐平，避免埋在地板里。
        b.set(x,69,2582,"polished_andesite")
        b.set(x,70,2582,"smooth_sandstone")

    # 资料588图3，东偏院北排东头向南回折到东厢。样101-7这里尚有间距。
    # 依原有两列的山墙定位，转角浅一间，朝院留敞口，不穿两屋的山墙。
    b.fill(2762,69,2530,2771,69,2540,PALE)
    b.fill(2762,69,2531,2770,69,2539,WOOD)
    b.fill(2762,70,2531,2770,70,2531,STONE)
    b.fill(2770,70,2532,2770,70,2540,STONE)
    b.fill(2762,71,2531,2770,74,2531,"white_terracotta")
    b.fill(2770,71,2532,2770,74,2540,"white_terracotta")
    b.fill(2764,72,2531,2768,73,2531,"white_stained_glass_pane")
    for x in (2765,2767):
        b.fill(x,72,2531,x,73,2531,"spruce_fence")
    for x in (2764,2770):
        for z in (2531,2539):
            b.set(x,70,z,STONE)
            b.fill(x,71,z,x,74,z,"stripped_spruce_log")
        b.fill(x,75,2531,x,75,2541,"dark_oak_log[axis=z]")
    for z in (2531,2539):
        b.fill(2762,75,z,2770,75,z,"dark_oak_log[axis=x]")
    # 接北排山墙、东厢北山。退入一格作槛框，南折前留两格檐下路。
    b.fill(2764,70,2537,2765,71,2537,WOOD)
    b.fill(2764,72,2537,2765,73,2537,"spruce_fence")
    b.fill(2769,70,2537,2770,71,2537,WOOD)
    b.fill(2769,72,2537,2770,73,2537,"spruce_fence")
    b.fill(2764,74,2537,2770,74,2537,INK)
    b.fill(2762,75,2537,2770,75,2537,"dark_oak_log[axis=x]")
    b.fill(2764,70,2540,2770,74,2540,"white_terracotta")
    b.fill(2764,70,2540,2770,70,2540,STONE)
    b.fill(2764,75,2540,2770,75,2540,"dark_oak_log[axis=x]")
    _roof(_Frame(b,2766,2535,"s"),76,9,9,2,"gable","gray","service",(-4,-2,4))
    b.fill(2760,69,2541,2762,69,2541,"stone_brick_stairs[facing=north]")
    b.fill(2760,68,2541,2762,68,2541,STONE)
    b.fill(2760,68,2542,2762,68,2545,"andesite")
    b.fill(2760,68,2546,2761,68,2547,"andesite")

    b.fill(2762,75,2535,2770,75,2535,"dark_oak_log[axis=x]")
    b.set(2767,74,2535,"lantern[hanging=true]")

    # 南排东山短格两图都有，收在原短墙内。西端在晚图看不清，沿用短墙。
    # 进深小于南排，无向溪开门的依据。留东墙边七格空地。
    b.fill(2762,69,2616,2769,69,2623,PALE)
    b.fill(2762,69,2617,2767,69,2622,WOOD)
    b.fill(2762,70,2623,2768,70,2623,STONE)
    b.fill(2762,71,2623,2768,73,2623,"white_terracotta")
    b.fill(2768,70,2617,2768,70,2623,STONE)
    b.fill(2768,71,2617,2768,73,2623,"white_terracotta")
    b.fill(2768,72,2619,2768,73,2621,"spruce_fence")
    for x in (2762,2768):
        for z in (2617,2623):
            b.set(x,70,z,STONE)
            b.fill(x,71,z,x,73,z,"stripped_spruce_log")
        b.fill(x,74,2617,x,74,2623,"dark_oak_log[axis=z]")
    for z in (2617,2623):
        b.fill(2762,74,z,2768,74,z,"dark_oak_log[axis=x]")
    for x in (2763,2767):
        b.fill(x,70,2617,x,71,2617,WOOD)
        b.fill(x,72,2617,x,73,2617,"spruce_fence")
    b.fill(2764,73,2617,2766,73,2617,INK)
    _roof(_Frame(b,2765,2620,"s"),75,7,7,1,"gable","gray","service",(-3,3))
    b.fill(2764,69,2615,2766,69,2615,"stone_brick_stairs[facing=south]")
    b.fill(2764,68,2615,2766,68,2615,STONE)
    path(b,(752,940.75),(755.25,940.75),(755.25,941.5),w=3)
    b.fill(2762,74,2620,2768,74,2620,"dark_oak_log[axis=x]")
    b.set(2765,73,2620,"lantern[hanging=true]")
    # 西端短墙止在离山墙一格处，收口与屋后墙同线。
    b.set(2742,70,2623,STONE)
    b.fill(2742,71,2623,2742,73,2623,WHITE)
    b.set(2742,74,2623,"deepslate_tile_slab")
    # 东桥东台止在2824，原路自2828起。三格只补土面上的缺铺，南缘保留原斜径。
    b.fill(2825,68,2582,2827,68,2582,STONE)
    b.fill(2825,68,2583,2827,68,2583,"andesite")
    b.set(2827,68,2584,"andesite")
    # 三岔口让主路素面通过。
    for z in (2578,2584,2611):
        b.fill(2752,68,z-1,2752,68,z+1,"andesite")
    for z in (2584,2611):
        b.set(2753,68,z,"andesite")


def _yanshou(b):
    land(b,733,916,758,944)
    fence(b,(733,916),(758,916),(758,944),(733,944),(733,938.5))
    fence(b,(733,916),(733,933.5))
    fence(b,(748,916),(748,944))
    path(b,(741,919),(741,944))
    # 过门路在东配殿北山折向，退让前殿及西穿堂阶口。
    path(b,(735.25,936),(741,936),(744,936),(744,932.5),(748,932.5),w=3)
    path(b,(734.5,924),(734.5,933.25),w=3)
    path(b,(734.5,925.5),(746.75,925.5),w=3)
    path(b,(746.75,925.5),(746.75,922.75),w=3)
    through(b,741,944,2)
    _yanshou_rear(b)
    _yanshou_front(b)
    _yanshou_north(b)
    path(b,(741,915),(741,919),w=3)
    _yanshou_wings(b)
    _yanshou_east(b)
    _yanshou_gate(b)
    _yanshou_edges124(b)
    # 月台在山门以南，随墙另留两扇罩门。
    x,z=P(741,944)
    # 沿现有干岸逐层收分，石阶只落在岛尖实土上，不向南面水道砌墩。
    for j,r in ((4,9),(5,9),(6,7),(7,3)):
        b.fill(x-r,67,z+j,x+r,68,z+j,STONE)
        b.fill(x-r,69,z+j,x+r,69,z+j,PALE)
    for i in range(4):
        b.fill(x-2,66,z+8+i,x+2,69-i,z+8+i,STONE)
        b.fill(x-2,69-i,z+8+i,x+2,69-i,z+8+i,"stone_brick_stairs[facing=north]")
    for k in (-1,1):
        through(b,741+4*k,944,2)
        framed_way(b,x+16*k,69,z)
        # 月台侧沿收一级，门外循墙回正中，仅在既有石面内收分，不再逼近水口。
        b.fill(x+9*k,69,z+4,x+9*k,69,z+5,
               "stone_brick_stairs[facing="+("west" if k>0 else "east")+"]")
    _yanshou_bridge(b)
    tree(b,745,940.5,"spruce")
    tree(b,736.5,940.5,"spruce")


def _siyi_range(b,x,z,f,n,step,doors,rooms,kind="duty",depth=4):
    # 依柱线逐间排房，适用于偶数间的通排和带分隔的短排。
    from timber import _Frame, _roof
    t=Room(b,x,z,f)
    a=n*step//2
    assert n*step==2*a
    grid=[-a+k*step for k in range(n+1)]
    t.fill(-a-1,69,-depth-1,a+1,69,depth+1,PALE)
    t.fill(-a,69,-depth,a,69,depth,WOOD)
    for u in grid:
        for j in (-depth,depth):
            t.put(u,70,j,STONE)
            t.fill(u,71,j,u,75,j,"stripped_spruce_log")
        t.fill(u,75,-depth,u,75,depth,
               "dark_oak_log[axis="+("x]" if f in ("e","w") else "z]"))
    for v in (-depth,depth):
        t.fill(-a,75,v,a,75,v,INK)
        for k,(i,j) in enumerate(zip(grid,grid[1:])):
            c=(i+j)//2
            t.fill(i+1,70,v,j-1,70,v,STONE)
            t.fill(i+1,71,v,j-1,74,v,"white_terracotta")
            if v>0 and k in doors:
                t.fill(c-1,70,v,c+1,73,v,"air")
                t.fill(i+1,74,v,j-1,74,v,INK)
                t.fill(c-1,69,v+2,c+1,69,v+2,"stone_brick_stairs[facing="+DIR[(t.k+2)%4]+"]")
            else:
                t.fill(c-1,72,v,c+1,73,v,"white_stained_glass")
                t.fill(c,72,v,c,73,v,"spruce_fence")
                t.fill(c-1,71,v,c+1,71,v,WOOD)
    for u in (-a,a):
        t.fill(u,70,1-depth,u,70,depth-1,STONE)
        t.fill(u,71,1-depth,u,74,depth-1,"white_terracotta")
    for k in rooms:
        u=grid[k]
        t.fill(u,70,1-depth,u,74,depth-1,"birch_planks")
        t.fill(u,70,-1,u,73,1,"air")
        t.fill(u,74,-1,u,74,1,INK)
        if depth==4:
            t.fill(u,71,-3,u,73,-2,"white_stained_glass")
    _roof(_Frame(b,x,z,f),76,2*a+1,2*depth+1,2,"gable","gray","service",grid)
    for k,(i,j) in enumerate(zip(grid,grid[1:])):
        c=(i+j)//2
        # 以墙边短榻、矮案和离地架区分寝居、值守和储物。纵向总留三格。
        if k in doors:
            t.fill(c,75,0,j,75,0,INK)
            t.put(c,74,0,"lantern[hanging=true]")
        elif kind=="shelf":
            t.fill(i+1,70,1-depth,j-1,70,1-depth,INK)
            t.fill(i+1,71,1-depth,i+1,73,1-depth,WOOD)
            t.fill(j-1,71,1-depth,j-1,73,1-depth,WOOD)
            t.fill(i+2,72,1-depth,j-2,72,1-depth,"spruce_slab[type=top]")
            t.put(c,71,1-depth,"barrel[facing=up]")
        elif kind=="rest" or (kind=="duty" and k%2==1):
            t.fill(i+1,70,1-depth,j-1,70,-2,INK)
            t.fill(i+1,71,1-depth,j-1,71,-2,"gray_carpet" if kind=="duty" else "light_blue_carpet")
            t.put(i+1,71,-2,"white_carpet")
            if kind=="rest" and step==7:
                # 后横房床罩及随身木箱为寝院期陈设推拟，避开侧门。
                for a0 in (i+1,j-1):
                    t.fill(a0,71,-3,a0,73,-3,"stripped_spruce_log")
                    t.fill(a0,71,-2,a0,73,-2,"dark_oak_fence")
                    t.fill(a0,74,-3,a0,74,-2,INK)
                t.fill(i+2,74,-3,j-2,74,-2,"birch_slab[type=top]")
                t.fill(i+2,73,-2,j-2,73,-2,"light_blue_stained_glass_pane")
                t.fill(i+2,70,3,i+4,70,3,WOOD)
                t.put(i+3,71,3,"barrel[facing=up]")
        else:
            t.fill(c-1,70,-2,c+1,70,-2,"dark_oak_slab[type=top]")
            t.put(c-1,71,-2,"white_carpet")
            t.put(c+1,71,-2,"lantern")
            if depth>3:
                t.seat(c,70,-3,2)
    return t


def _siyi_wall(b,x,z,X,Z,openings=()):
    # 小门随短墙过，门心和两侧收口按各段院墙方向布置。
    wall(b,x,69,z,X,Z,height=5,color="white")
    for k in openings:
        t=Room(b,k if z==Z else x,z if z==Z else k,"s" if z==Z else "e")
        t.fill(-1,69,0,1,72,0,"air")
        t.fill(-2,73,0,2,73,0,INK)
        t.fill(-1,68,-1,1,68,1,PALE)
        for j in (-2,2):
            t.fill(j,69,0,j,72,0,"stripped_spruce_log")


def _siyi_north_sheds(b):
    # 故宫书00004168，两翼外各四格灰棚，不并入五十八间房。样091-5东为朱笔添盖。
    # 两格一隔，内侧短框作出入口。柱高、板壁及灰瓦缓坡推拟，不作正房。
    bays=(2576,2581,2586,2592,2597)
    for back,side,north in ((2926,1,2572),(3042,-1,2569)):
        front=back+5*side
        tip=front+side
        # 北端折回旧界。贴墙一格借原压顶，两端不另凿门。
        for y,h,mat in ((69,69,STONE),(70,72,"white_terracotta"),(73,73,RIM),
                        (74,74,"deepslate_tile_slab")):
            b.fill(back,y,north,back,h,bays[0]-1,mat)
            b.fill(back,y,north,back+side*(10 if h<73 else 9),h,north,mat)
        b.fill(back,68,bays[0],front,68,bays[-1],"andesite")
        b.fill(back,69,bays[0],back,69,bays[-1],STONE)
        b.fill(back,70,bays[0],back,73,bays[-1],"white_terracotta")
        for z in bays[::2]:
            b.fill(back,69,z,front,69,z,STONE)
            b.fill(back,70,z,front,72,z,"white_terracotta")
        for z in bays:
            b.set(front,69,z,PALE)
            b.fill(front,70,z,front,72,z,"stripped_spruce_log")
            b.fill(back,73,z,tip,73,z,"stripped_spruce_log[axis=x]")
        for x in (back,front):
            b.fill(x,73,bays[0],x,73,bays[-1],"dark_oak_log[axis=z]")
        for lo,hi in steps(bays):
            for z in range(lo+1,hi):
                if z in (2583,2584,2589,2590):
                    b.set(front,68,z,PALE)
                    b.set(front,72,z,INK)
                else:
                    b.set(front,69,z,STONE)
                    b.fill(front,70,z,front,72,z,WOOD)
                    if lo in (2576,2592) and z==lo+2:
                        b.set(front,71,z,"spruce_fence")
        # 低矮单披向夹院落水，山尖封至坡底。
        for d in range(7):
            x=back+side*d
            for z in range(bays[0],bays[-1]+1):
                if d<3:
                    b.set(x,74,z,"white_terracotta" if z in bays[::2] else WOOD)
                b.set(x,75 if d<3 else 74,z,
                      "deepslate_tiles" if d in (0,1,3,4) else "deepslate_tile_slab")
        for lo,hi in steps(bays):
            b.fill(tip,73,lo+1,tip,73,hi-1,"spruce_slab[type=top]")
        shutter="dark_oak_trapdoor[open=true,facing="+("east" if side>0 else "west")+"]"
        for z in (2582,2585,2588,2591):
            b.fill(tip,69,z,tip,71,z,shutter)
    # 西棚止于桥头石路以北。东棚南头绕行，接旧北便门，不沿底图斜径穿屋。
    for a,c,u,v in ((3033,2573,3034,2600),(3035,2599,3044,2600),
                    (3045,2596,3046,2599),(3046,2594,3047,2596)):
        for x in range(a,u+1):
            for z in range(c,v+1):
                b.set(x,68,z,("coarse_dirt","packed_mud","gravel","packed_mud")[(x+3*z+x*z)%4])

def _siyi_bounds(b):
    # 样091-5，主院横宽七丈二尺。两路侧院抵横房山墙，东南跨院另出。
    x,z=P(810,945)
    _siyi_wall(b,x-47,2568,x+47,2568)
    _siyi_wall(b,x-47,2568,x-47,2708,(2600,2668))
    _siyi_wall(b,x+47,2568,x+47,2644)
    _siyi_wall(b,x+47,2644,x+72,2644)
    _siyi_wall(b,x+72,2644,x+72,2708)
    _siyi_wall(b,x+47,2644,x+47,2708,(2664,2690))
    _siyi_wall(b,x-47,2708,x-11,2708)
    _siyi_wall(b,x+11,2708,x+72,2708)
    path(b,(810,931),(810,980),w=5)
    path(b,(795,938),(796,938),(799,940),(816,940),(821,940),w=3)
    path(b,(799,951),(821,951),w=3)
    for side in (-1,1):
        _siyi_wall(b,x+25*side,2588,x+25*side,2623,(2608,))
        path(b,(810+9*side,946),(810+9*side,959),w=3)


def _siyi_wings(b):
    # 两进横房均接山。后排四间，前排三间及靠中路的一间，独立出入。
    x,z=P(810,945)
    for s in (-1,1):
        # 分室不同。配殿旁的横房正门在靠院一端，小间门留在朝中路的一侧。
        rear=_siyi_range(b,x+s*32,2584,"s",4,7,(0,2) if s>0 else (1,3),
                         (1,2) if s>0 else (2,3),"rest")
        front=_siyi_range(b,x+s*32,z-1,"s",4,7,(0,2) if s>0 else (1,3),
                          (1,2) if s>0 else (2,3),"duty" if s>0 else "shelf")
        for t in (rear,front):
            # 内侧一间在短墙内，外三间朝侧院。山墙仅留套间小门。
            u=-7*s
            t.fill(u,70,-1,u,73,1,WOOD)
            t.fill(u,71,-1,u,73,1,"white_stained_glass")
        # 内侧一间可从后院东西两头出入，与前院廊口避让。
        u=x+21*s
        b.fill(u-1,70,z-5,u+1,73,z-5,"air")
        b.fill(u-1,69,z-7,u+1,69,z-7,"stone_brick_stairs[facing=south]")
        # 南门两侧倒座，背面抵墙，北向两门错开器架。
        _siyi_range(b,x+s*26,2704,"n",5,6,(1,3),(2,3),"shelf" if s<0 else "duty")
        _siyi_range(b,x+s*39,2678,"s",2,6,(0,) if s<0 else (1,),(),
                    "shelf" if s>0 else "duty",3)
        _siyi_wall(b,x+s*33,2683,x+s*33,2699,(2691,))
        _siyi_wall(b,x+s*47,2694,x+s*33,2694,(x+s*40,))
        path(b,(810+9.75*s,958),(810+9.75*s,962),w=3)
        tree(b,810+s*4,939)


def _siyi_annex(b):
    # 样091-5东南角。三排房与东外墙之间另有一道纵墙。
    # 依黑线作两道整横墙，门取纵墙五处短框。红添笔不作已成门。
    x,z=P(810,945)
    a=x+57
    e=a+9
    for c,f,use in ((2652,"s","duty"),(2679,"s","rest"),(2704,"n","shelf")):
        _siyi_range(b,a,c,f,3,6,(1,),(1,2),use,3)
    for v in (2671,2695):
        _siyi_wall(b,x+47,v,e,v)
    for i,j in ((2645,2648),(2656,2675),(2683,2700)):
        _siyi_wall(b,e,i,e,j)
    # 两处屋后小隙及三处前院各向夹道开门，台基外沿与山墙接实。
    # 南排房北向。附院用途不明，门扇开启，井与甬路留在宫门外。
    for v in (2646,2663,2673,2689,2697):
        b.fill(e,69,v,e,72,v+1,"air")
        for j in (v-1,v+2):
            b.fill(e,69,j,e,72,j,"stripped_spruce_log")
            b.set(e,69,j,STONE)
        b.fill(e,73,v-1,e,73,v+2,"dark_oak_log[axis=z]")
        b.fill(e-1,68,v,e+1,68,v+1,PALE)
    b.fill(e+2,68,2645,e+4,68,2706,PALE)
    for v in (2664,2690):
        b.fill(x+46,68,v-1,e-2,68,v+1,"andesite")
        b.fill(a-1,68,v-7,a+1,68,v+2,"andesite")
    b.fill(a-1,68,2697,e-2,68,2698,"andesite")


def _siyi_stones(b):
    # 卷四第168页、图97。仅按三处石脚落地，前殿东南一组、垂花门内东西两组。
    x,z=P(810,945)
    for u,j,form in ((13,16,1),(-12,47,2),(13,47,3)):
        rng=Random(501+form)
        for i,k,h in ((0,0,3+form%2),(-2,0,2),(2,-1,2),(0,2,1)):
            a=x+u+i
            c=z+j+k
            b.fill(a-1,69,c-1,a+1,69,c+1,"andesite")
            b.fill(a,69,c,a,68+h,c,rng.choice(("tuff","stone","andesite")))
            if h>1:
                b.set(a+1,68+h,c,"tuff")
                b.set(a-1,70,c,"mossy_cobblestone")


def _siyi_well(b):
    # 井旁注从中线向东三丈，井筒只做封底浅段，合成时用洞穴空气保留空腔。
    a,c=P(810,970)
    x=a+19
    b.fill(x-3,68,c-3,x+3,68,c+3,"polished_andesite")
    for i in range(-2,3):
        for j in range(-2,3):
            r=max(abs(i),abs(j))
            if r==2 and abs(i*j)<4:
                b.set(x+i,68,c+j,PALE)
                b.set(x+i,69,c+j,"stone_brick_slab")
            if r!=1:
                continue
            b.fill(x+i,65,c+j,x+i,68,c+j,STONE)
            b.set(x+i,69,c+j,"chiseled_stone_bricks" if i*j else PALE)
    for d in (-1,1):
        b.fill(x+d,70,c-1,x+d,70,c+1,"smooth_stone_slab")
        b.set(x,70,c+d,"polished_andesite_slab")
    b.set(x,64,c,"polished_deepslate")
    b.set(x,65,c,"blue_stained_glass")
    b.fill(x,66,c,x,67,c,"cave_air")
    b.set(x,68,c,"black_stained_glass")
    b.set(x,69,c,"air")
    b.set(x,70,c,"spruce_trapdoor[half=bottom,open=true,facing=east]")


def _siyi_rear(b):
    # 样091-5 后殿。中进一丈四，前廊四尺。北墙不照搬南门和两级阶。
    t=house(b,810,934,35,13,5,"silk",style="study",roof="gable",base=2)
    t.fill(-4,69,-9,4,70,-8,"air")
    t.fill(-3,71,-6,3,71,-6,STONE)
    t.fill(-3,72,-6,3,76,-6,"white_terracotta")
    # 南面明间内收两扇。分隔落在实柱线，扇心、通口按近似宽度。
    for sign in (-1,1):
        t.fill(sign*3,71,3,sign*3,75,3,WOOD)
        t.fill(sign*3,73,3,sign*3,74,3,"white_stained_glass")
        # 山墙交横房处，撤去抵在邻屋山墙内的透窗。
        t.fill(sign*17,72,-1,sign*17,76,1,"white_terracotta")
        for u in (sign*4,sign*11):
            t.fill(u,71,-5,u,75,2,WOOD)
            t.fill(u,76,-5,u,76,2,"dark_oak_log[axis=z]")
            t.fill(u,72,1,u,74,2,"white_stained_glass_pane")
            t.fill(u,72,-4,u,74,-3,"white_stained_glass_pane")
            t.fill(u,71,-2,u,74,0,"air")
            t.fill(u,75,-2,u,75,0,INK)
        # 两次间后部的横向短线。只示木隔，不另定寝具。
        a,c=5*sign,10*sign
        t.fill(a,71,-4,c,75,-4,WOOD)
        t.fill(a,72,-4,c,74,-4,"white_stained_glass_pane")
        t.fill(a,76,-4,c,76,-4,"dark_oak_log[axis=x]")
        if sign<0:
            t.fill(-8,71,-4,-7,74,-4,"air")
        else:
            # 东次间北侧窄带不确认为小室，以低隔退靠后墙，留出上部采光。
            t.fill(a,73,-4,c,75,-4,"air")
            t.fill(a,71,-5,c,71,-5,WOOD)
            t.fill(a,72,-5,c,72,-4,"spruce_slab[type=bottom]")
    # 西山墙向北折抵院界。东墙北端短框拟作便门，西段仅留墙后隙地。
    _siyi_wall(b,2967,2568,2967,2576)
    b.fill(2967,71,2577,2967,74,2577,"white_terracotta")
    b.fill(3031,69,2572,3031,72,2574,"air")
    for v in (2571,2575):
        b.fill(3031,69,v,3031,72,v,"stripped_spruce_log")
    b.fill(3031,73,2571,3031,73,2575,"dark_oak_log[axis=z]")
    b.fill(3030,68,2572,3032,68,2574,PALE)
    # 两翼外端的分界，西侧有框，东侧细线，仅取轻隔。门偏南，避北侧榻。
    b.fill(2945,70,2581,2945,74,2587,WOOD)
    b.fill(2945,71,2581,2945,73,2583,"white_stained_glass_pane")
    b.fill(2945,70,2584,2945,73,2585,"air")
    b.fill(2945,74,2584,2945,74,2585,INK)
    # 东横房末间只立半边扇，留南部敞口，不把淡线也画成有框门。
    b.fill(3023,70,2581,3023,74,2583,WOOD)
    b.fill(3023,71,2581,3023,73,2582,"white_stained_glass_pane")
    # 前横房外列。东侧末间隔线上有偏南短框，西侧相应位置只有淡线。
    b.fill(3023,70,2624,3023,74,2630,WOOD)
    b.fill(3023,70,2628,3023,73,2629,"air")
    b.fill(3023,74,2628,3023,74,2629,INK)
    b.fill(2945,70,2624,2945,74,2626,WOOD)
    b.fill(2945,71,2625,2945,73,2626,"white_stained_glass_pane")


def _siyi_court(b):
    # 卷四第168页、图97。垂花门两旁各四间，侧廊背墙上的短框与配殿门分列。
    x=2984
    def post(u,v):
        b.set(u,70,v,PALE)
        b.fill(u,71,v,u,72,v,RED)
        b.set(u,73,v,GREEN)
    for s in (-1,1):
        inner,outer=x+s*22,x+s*26
        # 东配殿后红注“添”，西配殿后亦无墨门。偏室仅从正面明间转入。
        back=x+35*s
        b.fill(back,70,2656,back,70,2660,STONE)
        b.fill(back,71,2656,back,75,2660,"white_terracotta")
        b.fill(x+37*s,69,2656,x+37*s,69,2660,"air")
        for z in (2655,2661):
            b.fill(x+28*s,70,z,x+34*s,74,z,WOOD)
            b.fill(x+28*s,75,z,x+34*s,75,z,"dark_oak_log[axis=x]")
            b.fill(x+30*s,70,z,x+31*s,73,z,"air")
            b.fill(x+30*s,74,z,x+31*s,74,z,INK)
        # 两配殿北山墙沿墨线接外围墙，东段红添口不穿。
        _siyi_wall(b,x+36*s,2649,x+47*s,2649)
        # 配殿台阶不再横切廊地，移到向院一边。
        b.fill(x+s*23,69,2656,x+s*23,69,2660,STONE)
        stair="stone_brick_stairs[facing="+("east" if s>0 else "west")+"]"
        b.fill(x+21*s,69,2656,x+21*s,69,2659,stair)
        # 重新排两端的廊架。正对配殿侧的两折由角心起算，旧廊屋面仍用。
        for v in (2642,2648,2672,2678):
            b.fill(inner,70,v,outer,73,v,"air")
            b.fill(inner,74,v,outer,74,v,"dark_oak_log[axis=z]")
            b.fill(inner+s,74,v,outer-s,74,v,"air")
        for a,c in ((2636,2649),(2667,2686)):
            b.fill(outer,69,a,outer,70,c,STONE)
            b.fill(outer,71,a,outer,73,c,"white_terracotta")
            b.fill(outer,74,a,outer,74,c,"dark_oak_log[axis=z]")
        for v in (2639,2643,2646,2649,2671,2675,2679):
            post(inner,v)
            post(outer,v)
            b.fill(inner,74,v,outer,74,v,"dark_oak_log[axis=x]")
            for d,face in ((1,"west"),(3,"east")):
                if s<0:
                    face="west" if face=="east" else "east"
                b.set(inner+s*d,73,v,"dark_oak_stairs[half=top,facing="+face+"]")
        for v in (2643,2646,2671,2679):
            b.set(inner+2*s,73,v,"lantern[hanging=true]")
        # 图示北段短框取槛窗，南段短框取开扇通侧院。未照红笔添开墙门。
        b.fill(outer,71,2640,outer,71,2642,WOOD)
        b.fill(outer,72,2640,outer,73,2642,"white_stained_glass_pane")
        b.fill(outer,72,2641,outer,73,2641,"spruce_fence")
        b.fill(outer,70,2676,outer,72,2678,"air")
        b.fill(outer,73,2676,outer,73,2678,INK)
        b.fill(outer+s,69,2676,outer+s,69,2678,
               "stone_brick_stairs[facing="+("west" if s>0 else "east")+"]")
        b.fill(inner-s,69,2672,inner-s,69,2674,stair)
        # 北折与前横房南门间高差原有两次反踏，改接平的檐下短段。
        b.fill(x+19*s,69,2633,x+24*s,69,2633,PALE)
        b.fill(x+25*s,69,2633,x+27*s,69,2633,"stone_brick_stairs[facing=north]")
        # 门边至廊角四跨为 4、5、4、5 格。内角不立当路柱，转角续搭梁瓦。
        for k in (8,13,19,24):
            u=x+s*k
            b.fill(u,70,2682,u,73,2686,"air")
            b.fill(u,74,2683,u,74,2685,"air")
        b.fill(x+s*7,69,2686,outer,70,2686,STONE)
        b.fill(x+s*7,71,2686,outer,73,2686,"white_terracotta")
        b.fill(x+s*7,74,2686,outer,74,2686,"dark_oak_log[axis=x]")
        b.fill(inner,69,2684,outer,69,2686,STONE)
        b.fill(outer-s,75,2685,outer,75,2686,"deepslate_tiles")
        b.fill(outer-s,75,2687,outer+s,75,2687,"deepslate_tile_slab")
        b.fill(outer+s,75,2685,outer+s,75,2686,"deepslate_tile_slab")
        b.fill(inner,74,2682,inner,74,2684,"dark_oak_log[axis=z]")
        b.fill(inner,74,2684,outer,74,2684,"dark_oak_log[axis=x]")
        for k in (8,12,17,21,26):
            u=x+s*k
            post(u,2686)
            if k==26:
                continue
            post(u,2682)
            b.fill(u,74,2682,u,74,2686,"dark_oak_log[axis=z]")
            b.set(u,73,2683,"dark_oak_stairs[half=top,facing=north]")
            b.set(u,73,2685,"dark_oak_stairs[half=top,facing=south]")
            if k in (12,17):
                b.set(u,73,2684,"lantern[hanging=true]")


def books(b):
    # 样 091-5 号图，门、倒座、垂花门、主院、后院，各路不等宽。
    land(b,795,930,828,965)
    _siyi_bounds(b)
    # 样091-5表十一。前后各阔五丈三尺。前殿中进一丈八尺，后殿另依地盘分间。
    t=house(b,810,945,35,19,5,None,style="study",porch=True)
    for j in (-1,1):
        for k in (-1,1):
            t.fill(j*5,70,k*2,j*5,75,k*5,INK)
            t.fill(j*5,72,k*3,j*5,74,k*4,"lime_stained_glass")
        t.fill(j*5,75,-1,j*5,75,1,GREEN)
        t.fill(j*5,74,-1,j*5,74,1,"birch_fence")
    t.fill(-16,70,-6,-16,74,3,"bookshelf")
    t.fill(-15,70,-6,-12,73,-6,"bookshelf")
    t.desk(-10,70,-2)
    t.put(-14,70,2,"lectern[facing=east]")
    t.couch(12,70,-5,"light_blue")
    t.desk(12,70,3)
    # 依海墁甬路的修理记载处理正殿至垂花门一段，不添无据池石。
    for i in range(12,50):
        t.fill(-2,68,i,2,68,i,"stone_bricks" if i%5==0 else "polished_andesite")
        for j in (-3,3):
            t.put(j,68,i,STONE)
    for s in (-1,1):
        u=810+6*s
        walk(b,(810+4.5*s,947),(u,947),(u,959),(810+2*s,959))
        # 两配殿在廊外，不能将廊柱穿入厅心。院墙在殿侧收头。
        wing=810+s*7.5
        x,z=P(810+s*7,952.5)
        b.fill(x-1,69,z-10,x+1,76,z+10,"air")
        house(b,wing,952.5,19,11,3,"tea" if s>0 else "music",style="study",
              f="w" if s>0 else "e",roof="gable")
    _siyi_wings(b)
    _siyi_rear(b)
    _siyi_annex(b)
    _siyi_stones(b)
    door(b,810,959)
    x,z=P(810,959)
    # 垂花门在宫门内，门额前垂下两根短柱。
    for side in (-4,4):
        b.fill(x+side,74,z+4,x+side,76,z+4,RED)
        b.set(x+side,73,z+4,"chiseled_sandstone")
        b.set(x+side,72,z+4,"cut_sandstone_slab[type=top]")
    b.fill(x-5,76,z+4,x+5,76,z+4,GREEN)
    for side in (-1,1):
        b.set(x+3*side,75,z+4,"warped_slab[type=top]")
        b.set(x+5*side,75,z+4,"warped_slab[type=top]")
        b.set(x+4*side,74,z+4,"yellow_terracotta")
    door(b,810,965,w=19)
    lintel(b,x,75,P(810,965)[1]+3,"四宜書屋")
    _siyi_court(b)
    _siyi_well(b)
    _siyi_north_sheds(b)
    # 宫门外甬路。样091-5两线间约宫门总宽的七分之一，三格路心，
    # 两边各一格铺边。方台自北阶升至亭座，东南仍保留岗形。
    for v in range(2714,2748):
        b.fill(x-1,68,v,x+1,68,v,PALE if (v-2714)%5 else "polished_andesite")
        for i in (-2,2):
            b.set(x+i,68,v,"stone_bricks" if (v-2714)%5 else "andesite")
    # 夕霏榭。表十一柱高一丈五寸，合6.72格。自台面至檐枋下七格。
    # 取进深二丈四尺与地盘六方轮廓，明间小注与匀六边不合，见校记。
    x,z=P(810,980)
    pavilion(b,x,69,z,15,sides=6,base=3,h=9)
    b.fill(x-5,69,z-17,x+5,70,z-8,STONE)
    b.fill(x-5,71,z-17,x+5,71,z-8,PALE)
    for i in range(3):
        b.fill(x-3,69,z-18-i,x+3,71-i,z-18-i,STONE)
        b.fill(x-2,71-i,z-18-i,x+2,71-i,z-18-i,"stone_brick_stairs[facing=south]")
    for a in (-5,5):
        for c in (-17,-13,-9):
            b.set(x+a,72,z+c,"chiseled_stone_bricks")
    garden(b,(800,972),(822,975),(814,978),(799,981),t="oak")
    # 亭南旧观景点站在坡上。沿高差在原土边缘嵌踏石，不削平山脚。
    for i in (19,20):
        b.set(x+4,69,z+i,"andesite_stairs[facing=east]")


def _xiyu_tablet(b):
    # 记述仅言殿旁，东侧为推定。篇名牌不摹作原刻，不以馆藏拓片补字。
    x,z=P(801,894)
    b.fill(x-4,68,z-2,x+4,68,z+2,"andesite")
    b.fill(x-4,69,z-1,x+4,69,z+1,"smooth_stone_slab")
    b.fill(x-3,69,z-1,x+3,69,z+1,"stone_bricks")
    b.fill(x-3,70,z,x+3,72,z,RIM)
    b.fill(x-2,70,z+1,x+2,70,z+1,"polished_andesite_slab")
    b.fill(x-2,73,z,x+2,73,z,"polished_deepslate_slab")
    for s in (-1,1):
        b.set(x+s*3,72,z,"chiseled_deepslate")
        b.set(x+s*3,70,z+1,PALE)
        b.set(x+s*3,70,z-1,PALE)
    b.plaque(x,71,z+1,"喜雨山房記",wood="spruce")


def _zhile(b):
    # 五间穿堂保留门额和南向引路。
    x,z=P(770,897)
    t=house(b,770,897,25,11,5,None,roof="juan")
    for i in (-1,1):
        t.fill(i*7,70,-4,i*7,74,-2,INK)
        t.fill(i*7,70,2,i*7,74,3,INK)
        t.fill(i*7,74,-1,i*7,74,1,"spruce_slab[type=top]")
        t.fill(i*8,70,-4,i*10,70,-3,"dark_oak_slab[type=top]")
        t.put(i*9,71,-4,"white_carpet")
        t.fill(i*8,70,2,i*10,70,2,"spruce_slab")
    # 嘉道修后匾位改假表盘。木壳、浅色盘和固定指针，留足门下净空。
    for i in range(-2,3):
        for h in range(-2,3):
            if abs(h)+abs(i)==4:
                continue
            t.put(i,74+h,6,INK if max(abs(h),abs(i))==2 else WHITE)
    t.fill(-2,76,5,2,76,5,INK)
    for i,h in ((0,0),(0,1),(1,0)):
        t.put(i,74+h,6,"polished_blackstone")
    for i,j in ((-2,0),(2,0),(0,2),(0,-2)):
        t.put(i,74+j,6,"chiseled_sandstone")
    path(b,(770,897),(769,906),(771,915))
    _zhile_yard(b)


def _zhile_yard(b):
    # 故宫绮春园总平面图（588 展品3）假表盘。西依原墙，北顺坡脚，
    # 东北界按现水边退让，东三处以山墙代隔墙。南口止于旧穿堂两山。
    from timber import _Frame, _roof
    def screen(a,c,u,v):
        b.fill(a,69,c,u,69,v,STONE)
        b.fill(a,70,c,u,72,v,"white_terracotta")
        b.fill(a,73,c,u,73,v,"polished_deepslate")
        b.fill(a,74,c,u,74,v,"deepslate_tile_slab")
    screen(2776,2389,2843,2389)
    for x,z,u,v in ((2843,2389,2849,2395),(2849,2395,2854,2400),(2854,2400,2858,2404)):
        screen(x,z,x,v)
        screen(x,v,u,v)
    for a,c in ((2410,2414),(2420,2425)):
        screen(2858,a,2858,c)
    screen(2772,2431,2811,2431)
    screen(2837,2431,2858,2431)
    screen(2805,2410,2805,2414)

    # 北九格中间留敞口，其余八间。加东西各三座三间，共计值房二十六间。
    # 中排浅线五格按连续敞檐，收分与开敞程度推拟。穿堂及表盘仍在南沿。
    _siyi_range(b,2820,2396,"s",9,4,(1,4,7),(2,4,5,7),depth=3)
    b.fill(2819,74,2399,2821,74,2399,"dark_oak_log[axis=x]")
    for x in (2796,2849):
        for z in (2407,2417,2428):
            _siyi_range(b,x,z,"n",3,6,(1,),(1,2),depth=3)
        # 第二排北檐与上排后檐共用台明，不夹一道反向踏步。
        b.fill(x-1,69,2412,x+1,69,2412,PALE)
        # 补侧向踏跺，西侧避开两排山墙间的隔墙。
        a,f=(x+11,"west") if x<2820 else (x-11,"east")
        b.fill(a,69,2416,a,69,2418,f"stone_brick_stairs[facing={f}]")
    # 西中排的夹墙止于山墙。沿外檐绕行，墙前收齐台明。
    b.fill(2806,69,2412,2806,69,2413,PALE)
    grid=[2805,2812,2819,2826,2833,2840]
    b.fill(2806,69,2403,2839,69,2411,PALE)
    b.fill(2806,69,2404,2839,69,2410,WOOD)
    for x in grid[1:-1]:
        for z in (2404,2410):
            b.set(x,70,z,STONE)
            b.fill(x,71,z,x,74,z,"stripped_spruce_log")
        b.fill(x,75,2404,x,75,2410,"dark_oak_log[axis=z]")
    for z in (2404,2410):
        b.fill(2805,75,z,2840,75,z,INK)
    for x in (2809,2822,2836):
        for z,f in ((2402,"south"),(2412,"north")):
            b.fill(x-1,69,z,x+1,69,z,f"stone_brick_stairs[facing={f}]")
        b.fill(x,75,2404,x,75,2410,INK)
        b.set(x,74,2407,"lantern[hanging=true]")
    _roof(_Frame(b,2822,2407,"s"),76,36,7,2,"gable","gray","service",
          [x-2822 for x in grid])
    for a,u in ((2794,2808),(2836,2850)):
        b.fill(a,68,2413,u,68,2413,PALE)
        b.fill(a,68,2422,u,68,2423,PALE)
    # 穿堂后分东、西两道，北列左右间仍可由内门进入。
    b.fill(2794,68,2401,2851,68,2402,PALE)
    b.fill(2808,68,2413,2810,68,2423,PALE)
    b.fill(2835,68,2413,2837,68,2423,PALE)
    b.fill(2808,68,2423,2837,68,2425,PALE)
    b.fill(2821,68,2413,2825,68,2430,"andesite")

    # 避免新墙基自动整平墙外原有山头，山脊在墙北退台。数字为原地形的方块高。
    for z in range(2372,2389):
        for i in range(1,5):
            r=round(17*(1-((z-2381)/11)**2)**.5)-4*(i-1)
            if r>0 and 2371+i<=z<=2389-i:
                b.land(2803-r,z,2803+r,z,68+i)

    # 喜雨山房东侧两处独立短排，一纵一横，分置山坳与南岸。
    # 不与原殿接墙，不立匾，不靠图上淡划搭桥。
    _siyi_range(b,3023,2442,"w",5,4,(1,3),(2,3),depth=3)
    # 屋后保留原山脊，向南沿山嘴转低。按相邻旧坡的等高带逐级收。
    for z in range(2429,2469):
        axis=3036-min(5,max(0,z-2441)//3)
        for i in range(1,9):
            r=round(min(11,z-2428,2469-z)-1.4*(i-1))
            # 檐外降至原土，留出窗下及侧山的净缝。
            a=max(axis-r,3027+i-max(0,z-2454))
            u=axis+r
            if z>2450:
                u=min(u,3053-(z-2450)//2-2*i)
            if r>=0 and a<=u and 2428+i<=z<=2469-i:
                b.land(a,z,u,z,68+i)
    _siyi_range(b,2971,2508,"s",3,4,(1,),(1,2),depth=3)
    _rain_doors154(b)


def _rain_doors154(b):
    # 展品3和故宫书00005462只定五格、三格与山水方向。承旧门位，扇收在柱内。
    for x,z,f,a,doors in ((3023,2442,"w",10,(-4,4)),(2971,2508,"s",6,(0,))):
        t=Room(b,x,z,f)
        for u in range(-a,a+1,4):
            t.put(u,75,4,"dark_oak_log[axis="+("x]" if f=="w" else "z]"))
            t.put(u,74,4,"spruce_stairs[facing="+DIR[(t.k+2)%4]+",half=top]")
        for u in doors:
            # 顺檐枋和两端雀替。门内收扇贴柱留通道，两侧均能过门。
            t.fill(u-1,75,4,u+1,75,4,"stripped_spruce_log[axis="+("z]" if f=="w" else "x]"))
            for side in (-1,1):
                face=DIR[(t.k+side)%4]
                t.put(u+side,74,4,"dark_oak_slab[type=top]")
                for y in range(70,74):
                    t.put(u+side,y,2,("spruce" if y<72 else "oak")+"_trapdoor[facing="+face+",open=true]")


def rain_foot154(A,low,ox=0,oz=0):
    """喜雨山房以东两处山脚。坡面成形后才放露石，免将近岸低石当成房基。"""
    from blockstates import sid
    # 只收既有干坡，不移土脊、填河或拉通山道。石色与半踏是顺原高差的推拟。
    rows=[]
    def stone(x,y,z,base,cap=None,was="grass_block"):
        rows.append(((x,y,z),sid(was),sid(base)))
        if cap:
            rows.append(((x,y+1,z),0,sid(cap)))
    for z in (2446,2447):
        stone(3013,68,z,"andesite","andesite_slab")
        stone(3014,69,z,"andesite" if z==2446 else "tuff")
        stone(3015,68,z,"stone","stone_slab")
    # 南门外原突起向南入山。留北侧绕脚，石肩只在南边逐层转高。
    stone(3013,69,2448,"mossy_cobblestone","cobblestone_slab")
    stone(3014,69,2448,"andesite")
    stone(3015,68,2448,"tuff","andesite_slab")
    stone(3013,69,2449,"andesite","tuff")
    stone(3014,69,2449,"tuff","andesite_slab")
    stone(3015,68,2449,"andesite","mossy_cobblestone")
    stone(3014,69,2450,"mossy_cobblestone","andesite")
    stone(3015,68,2450,"stone","andesite")
    stone(3016,68,2450,"tuff","stone_slab")
    stone(3014,69,2451,"andesite","stone_slab")
    # 横房旧正阶外，先下半层，折东一格再降。止于北岸，不向水面伸展。
    stone(2970,67,2515,"tuff")
    stone(2971,67,2515,"stone","stone_slab")
    stone(2972,67,2515,"andesite","andesite_slab")
    stone(2973,67,2515,"tuff","andesite")
    stone(2974,67,2515,"andesite","mossy_cobblestone_slab")
    stone(2972,67,2516,"andesite")
    stone(2973,67,2516,"mossy_cobblestone")
    stone(2971,66,2517,"tuff")
    stone(2972,66,2517,"andesite","andesite_slab")
    stone(2973,66,2517,"stone","stone_slab")
    stone(2974,66,2517,"tuff","andesite")
    stone(2973,66,2518,"andesite")
    stone(2974,66,2518,"mossy_cobblestone","cobblestone_slab")
    stone(2975,66,2518,"tuff",was="gravel")
    def get(p):
        x,y,z=p
        return int(A[z-oz,y-low,x-ox])
    if all(get(p)==v for p,u,v in rows):
        return 0
    for p,u,v in rows:
        if get(p)!=u:
            raise ValueError(("喜雨山房东坳或横房坡脚底色改变",p,get(p),u))
    for (x,y,z),u,v in rows:
        A[z-oz,y-low,x-ox]=v
    return len(rows)


def _rain_porch(b, x, z, sign):
    # 样097-2山房北凸，样086-4还见楼南凸。两向各自从正身檐柱量出，
    # 不把台明间的接缝做成夹道。南向楼下隔扇、两旁槛墙参复原画，不推断纹样。
    from timber import _Frame, _roof
    v=z+6*sign
    depth=6 if sign>0 else 8
    def band(a,y,i,c,h,j,block):
        b.fill(x+a,y,v+i*sign,x+c,h,v+j*sign,block)
    # 山房两样北凸宽约正身的29/63、11/22。以正身柱距30折中取14，
    # 北面三间取4、6、4。收回两山，正身原柱不移。楼前南抱厦另计。
    edge,mid=(9,4) if sign>0 else (7,3)
    cols=(-edge,-mid,mid,edge)
    band(-10,69,1,10,69,depth+1,PALE)
    band(-edge,69,1,edge,69,depth,STONE)
    band(-3,69,depth+2,3,69,depth+2,"stone_brick_stairs[facing="+("north" if sign>0 else "south")+"]")
    # 正身原明间台阶在套接处，封平。梁头承主身外檐，后廊保留一条横向净道。
    for u in cols:
        band(u,70,depth,u,70,depth,PALE)
        band(u,71,depth,u,75,depth,RED)
        band(u,76,0,u,76,depth,"dark_oak_log[axis=z]")
    for d in (2,depth):
        band(-edge,76,d,edge,76,d,"dark_oak_log[axis=x]")
    for side in (-1,1):
        a=edge*side
        band(a,70,1,a,70,depth-1,STONE)
        band(a,71,1,a,74,depth-1,"white_terracotta")
        band(a,75,1,a,75,depth-1,INK)
        band(a,72,2,a,74,depth-2,"white_stained_glass_pane")
        band(a,71,depth//2,a,75,depth//2,RED)
        # 倚窗收一短座，不设茶具。端间临水窗和中间收扇同槛。
        low,high=(mid+1)*side,(edge-1)*side
        band(high,70,depth//2-1,high,70,depth//2+1,"spruce_slab")
        band(low,70,depth,high,70,depth,PALE)
        band(low,71,depth,high,71,depth,"mangrove_planks")
        band(low,72,depth,high,74,depth,"white_stained_glass_pane")
        mullion=(mid+2)*side
        band(mullion,72,depth,mullion,74,depth,RED)
        if sign>0:
            band(3*side,70,depth,3*side,74,depth,RED)
            band(3*side,71,depth,3*side,74,depth,"mangrove_fence")
        else:
            # 北抱厦明间直接收至柱内，五格过门。两山后端在正身檐枋下封边，
            # 不落新柱截断原来的后廊。台明沿旧外缘，两侧各余三格。
            band(a,71,1,a,75,1,RED)
            # 新檐下让出的两格仍取旧檐滴水线下的草地标高，保持西北坡沿原等高线落水。
            b.land(x+side*9,v-depth-2,x+side*10,v-depth-2,68)
        band(3*side,70,depth-1,3*side,74,depth-1,"spruce_trapdoor[open=true,facing="+("west" if side<0 else "east")+"]")
        band(mid*side,75,3,mid*side,75,3,"lantern[hanging=true]")
    band(1-edge,75,depth,edge-1,75,depth,INK)
    # 楼前卷棚在二层栏外起坡，屋根保留原楼的地栿、栏槛和明柱。
    if sign>0:
        joint=[(u,y,k,b.get(x+u,y,v+k)) for u in range(-11,12)
               for k in (-2,-1,0,1) for y in range(77,82)]
    _roof(_Frame(b,x,v+depth//2*sign,"s"),77,edge*2+1,depth+1,2,"juan","gray","garden",cols)
    if sign>0:
        for u,y,k,material in joint:
            b.set(x+u,y,v+k,material or "air")
        for a,c in steps((-15,-9,-4,4,9,15)):
            # 上层临水五间同一列朱窗，明间转入廊下。
            for j in range(a+1,c):
                if a==-4 and abs(j)<3:
                    continue
                band(j,79,-3,j,80,-3,"mangrove_planks")
                band(j,81,-3,j,83,-3,RED if j==(a+c)//2 or abs(j)==3 else "white_stained_glass_pane")
                band(j,84,-3,j,84,-3,"mangrove_fence")


def rain(b):
    # 喜雨山房、烟雨楼、知乐轩。
    house(b,803,857,31,13,5,"view",up=True)
    _rain_porch(b,*P(803,857),1)
    house(b,795,894,31,13,5,None,porch=True)
    _rain_porch(b,*P(795,894),-1)
    # 殿内仅留两端坐憩处，陈设推定。
    x,z=P(795,894)
    for side in (-1,1):
        b.fill(x+side*13,70,z-2,x+side*13,70,z+1,
               "spruce_stairs[facing="+("east" if side>0 else "west")+"]")
        b.fill(x+side*12,70,z-2,x+side*12,70,z+1,"dark_oak_slab[type=top]")

    _xiyu_tablet(b)
    rock(b,813,890,9,12)
    garden(b,(804,896),(797,856),(810,858),(786,897))
    a,c=P(795,894)
    lintel(b,a,75,c+6,"喜雨山房")
    # 烟雨楼与喜雨山房隔池相望。添建年有嘉庆十四、十五两说，两岸各自收头。
    path(b,(803,860.75),(803,864),(799,867),(794,867),w=3)
    # 东坡踏面沿原等高线落在土坎上口。
    for u,v in ((2972,2303),(2973,2304),(2973,2305)):
        b.set(u,69,v,"andesite_stairs[facing=east]")
    # 记下原有止坡。否则邻接新踏面会把原草坡压至低地。
    b.land(2973,2303,2984,2303,69)
    b.land(2974,2304,2983,2305,69)
    b.land(2957,2303,2971,2303,68)
    # 两处岛坡只在现有干地嵌小踏石。跨水不架桥、不立埠，石级位置供通行推定。
    for y,j,k in ((68,2380,2329),(67,2375,2334)):
        b.fill(2924,y,j,2925,y,j,"andesite_stairs[facing=south]")
        b.fill(2926,y,k,2927,y,k,"andesite_stairs[facing=north]")
    for i,k,j,h in ((2924,2371,2375,2379),(2926,2337,2334,2330)):
        # 地形器会将近建筑的台地自动抬至68，按原干坡的两条等高线收底。
        b.land(i,k,i+1,j+(1 if j<k else -1),66)
        b.land(i,j,i+1,h,67)
    path(b,(795,889.75),(795,886),(798,885),(800,885),w=3)
    path(b,(801,895),(798,896.5),(795,896.5),(792,897),(790,904),(788,910),(788,914),(794,915),w=3)
    _zhile(b)



def seasonal_hall(b,v):
    # 《昔日的夏宫》175 页，七间正殿，南三间、北五间抱厦。
    for d,w,n in ((3,21,3),(-3,31,5)):
        house(b,867,v+d,w,9,n,None,base=2,h=8,roof="juan",openhall=True)
    t=house(b,867,v,43,15,7,None,base=2,h=10,roof="xie",style="study")
    for sign in (-1,1):
        t.fill(-2,71,sign*4,2,75,sign*9,"air")
        t.fill(-2,70,sign*4,2,70,sign*9,WOOD)
    t.couch(14,71,-4,"yellow")
    t.desk(14,71,2)
    t.couch(-12,71,-4,"yellow")
    t.desk(-12,71,2)
    # 春泽斋有宝座和仙楼。楼在东侧为推拟，后檐留梯道。
    t.fill(-3,71,-4,3,71,-1,INK)
    t.fill(-3,72,-4,3,75,-4,"red_terracotta")
    t.fill(-1,73,-4,1,74,-4,GOLD)
    t.fill(-2,72,-3,2,72,-2,"yellow_carpet")
    for i in (-3,3):
        t.fill(i,72,-3,i,72,-1,"dark_oak_fence")
    t.fill(9,75,-4,18,75,2,WOOD)
    for i in (9,18):
        for j in (-4,2):
            t.fill(i,71,j,i,74,j,RED)
    # 台座右侧留起步处，梯头落进东侧楼板。仙楼有录，位置、梯形与栏槛拟配。
    for i in range(5):
        u=5+i
        t.fill(u,71+i,-2,u,73+i,-1,"air")
        t.fill(u,71+i,-2,u,71+i,-1,"spruce_stairs[facing=east]")
        if i:
            t.fill(u,70+i,-2,u,70+i,-1,"dark_oak_stairs[facing=west,half=top]")
    t.fill(9,76,2,18,76,2,"mangrove_fence")
    t.fill(9,76,0,9,76,1,"mangrove_fence")
    t.fill(9,76,-4,18,76,-4,"mangrove_fence")
    t.fill(18,76,-3,18,76,1,"mangrove_fence")
    t.put(16,76,-2,"lectern[facing=west]")
    lintel(b,t.x,77,t.z+16,"春澤齋")


def _winter_stage(t):
    # 室地至顶枋九格，台宽、深各十格，另留西侧二格作备场过道。
    # 见《昔日的夏宫》168页和园方《圆明园戏场探微》3.3。开口方向仍取东。
    t.fill(-20,71,-5,-9,72,4,WOOD)
    t.fill(-18,72,-5,-9,72,4,"birch_planks")
    t.fill(-9,71,-5,-9,71,4,INK)
    t.fill(-9,72,-5,-9,72,4,"stripped_mangrove_log[axis=z]")
    for u in (-18,-9):
        t.fill(u,79,-5,u,79,4,"dark_oak_log[axis=z]")
        t.fill(u,78,-4,u,78,3,GREEN)
    t.fill(-17,79,-5,-10,79,4,"spruce_planks")
    t.fill(-17,79,-4,-10,79,3,"birch_planks")
    # 把落在台心的一盏通用殿灯收掉。额下中央五格高，角部低收一格。
    t.put(-15,78,0,"air")
    t.fill(-9,78,-2,-9,78,1,"red_wool")
    t.fill(-9,79,-2,-9,79,1,INK)
    for v,edge,inner,face in ((-5,-4,-3,"north"),(4,3,2,"south")):
        for u in (-18,-9):
            t.fill(u,73,v,u,77,v,RED)
        t.fill(-18,78,v,-9,78,v,"stripped_mangrove_log[axis=x]")
        # 侧枋下帷边收向后柱。沿台边留窗，不堵前口与两道正阶。
        t.fill(-17,73,v,-16,77,v,"red_wool")
        t.fill(-15,76,v,-14,77,v,"red_wool")
        t.fill(-13,77,v,-10,77,v,"red_wool")
        t.fill(-15,73,v,-10,73,v,"dark_oak_slab")
        t.fill(-17,78,edge,-10,78,edge,"dark_oak_log[axis=x]")
        t.put(-9,78,inner,"chiseled_sandstone")
        t.put(-9,77,inner,"mangrove_stairs[half=top,facing="+face+"]")
        t.put(-9,77,edge,"red_wool")
        t.put(-10,77,edge,"lantern[hanging=true]")
        t.put(-9,71,inner,"chiseled_sandstone")
        for z in (inner,edge):
            t.put(-8,71,z,INK)
            t.put(-8,72,z,"spruce_stairs[facing=west]")
            t.put(-7,71,z,"spruce_stairs[facing=west]")
        # 两道场门沿后柱。门帷卷至门头，帷内作短折挡视线，不定哪边上场。
        t.fill(-18,77,edge,-18,77,inner,"red_wool")
        t.fill(-17,77,edge,-17,77,inner,"mangrove_slab[type=top]")
        t.fill(-20,73,v,-19,77,v,INK)
        t.fill(-20,74,v,-19,76,v,"dark_oak_fence")
        t.fill(-20,78,edge,-19,78,edge,"dark_oak_log[axis=x]")
        t.put(-20,77,edge,"lantern[hanging=true]")
        t.fill(-20,72,inner,-19,72,edge,"dark_oak_planks")
    # 后帷两道口之间作实隔，保留西阶前的横路。无台井、暗门或升降层。
    t.fill(-18,73,-2,-18,77,1,"red_wool")
    for v in (-2,1):
        t.fill(-18,73,v,-18,75,v,INK)
        t.put(-18,76,v,"chiseled_sandstone")
        t.fill(-18,77,v,-18,77,v,RED)
        t.fill(-17,73,v,-17,75,v,"spruce_trapdoor[open=true,facing=east]")
    t.fill(-17,76,-2,-17,76,1,"dark_oak_slab[type=top]")
    t.fill(-18,73,-1,-18,73,0,"mangrove_planks")
    t.fill(-18,75,-1,-18,75,0,"orange_terracotta")
    # 园方据西间装修等图记中层殿西间西部两处炉坑。西檐柱列 u=-21，炉身落在柱内。
    # 旧套殿一侧仍可下坑，沿柱础内侧转向，砖边、错口和台后过道的结合均为推拟。
    t.fill(-22,71,-4,-21,72,4,"bricks")
    t.fill(-22,73,-1,-19,76,1,"air")
    t.fill(-23,71,-1,-23,71,1,STONE)
    t.fill(-23,72,-1,-23,72,1,"spruce_stairs[facing=east]")
    t.fill(-24,71,-1,-24,71,1,"spruce_stairs[facing=east]")
    for v in (-3,3):
        # 炉前降一格，在西檐柱础旁转进一格。保留中阶及台后横道。
        outer,h=(v-1,v+1) if v<0 else (v+1,v-1)
        t.fill(-25,70,outer,-23,70,h,"polished_andesite")
        t.fill(-25,69,v,-22,69,v,"bricks")
        t.put(-25,70,v,"smooth_stone_slab")
        t.fill(-24,70,v,-23,70,v,"air")
        t.put(-22,70,v,"bricks")
        t.put(-22,71,v,"polished_blackstone_bricks")
        t.fill(-22,74,outer,-22,76,v,"spruce_planks")
        t.fill(-22,73,outer,-22,73,v,INK)
        t.fill(-22,73,h,-22,76,h,RED)
        t.fill(-23,73,outer,-23,73,v,"polished_andesite_slab[type=top]")
        t.put(-24,71,h,"brick_slab")
        t.put(-24,71,outer,"brick_slab")
        t.fill(-23,71,outer,-23,72,outer,"bricks")
        t.fill(-23,69,h,-20,69,h,"bricks")
        t.fill(-23,70,h,-21,71,h,"air")
        t.fill(-23,72,h,-21,72,h,"polished_andesite_slab[type=top]")
        t.put(-23,73,h,"polished_andesite")
        t.put(-20,70,h,"furnace[facing=west]")
        t.put(-20,71,h,"bricks")
        t.fill(-20,72,h,-19,72,h,"dark_oak_planks")
        t.fill(-28,77,v,-22,77,v,"dark_oak_log[axis=x]")
        t.put(-25,76,v,"lantern[hanging=true]")
    t.fill(-22,77,-4,-22,77,4,"dark_oak_log[axis=z]")
    t.fill(-22,77,-1,-22,77,1,GREEN)
    # 中阶与两侧下坑分别收口，用木包边标出帷后的两道场门。
    for v in (-2,2):
        t.fill(-23,74,v,-23,76,v,INK)
        t.put(-23,76,v,"chiseled_sandstone")
    t.fill(-23,77,-2,-23,77,2,"dark_oak_log[axis=z]")
    for v in (-4,-3,2,3):
        t.put(-18,72,v,"stripped_dark_oak_log[axis=z]")
        t.put(-19,76,v,"mangrove_slab[type=top]")
    for v in (-2,1):
        t.fill(-19,73,v,-19,75,v,"spruce_trapdoor[open=true,facing="+("north" if v<0 else "south")+"]")
    t.fill(-19,77,-2,-19,77,1,"dark_oak_log[axis=z]")
    # 台阶外凹间与西套殿之间作收扇的横隔。沿西北墙留低案备物。
    for v in (-2,2):
        t.fill(-28,71,v,-28,76,v,INK)
        t.fill(-28,72,v,-28,75,v,"dark_oak_fence")
        t.fill(-29,71,v,-29,75,v,"spruce_trapdoor[open=true,facing=west]")
    t.fill(-28,76,-1,-28,76,1,"spruce_slab[type=top]")
    # 备物案退到尽端窗下，北门内不横案。
    t.fill(-39,71,-6,-36,71,-6,"dark_oak_slab[type=top]")
    t.fill(-38,72,-6,-37,72,-6,"red_carpet")


def _winter_seating(t):
    # 东间铺瓷砖据百景图志转引。图未明座数、座主，取一低榻，座后屏分两路。
    t.fill(5,70,-5,20,70,4,WHITE)
    for v in (-5,4):
        t.fill(5,70,v,20,70,v,"light_blue_terracotta")
    for u in (5,13,20):
        t.fill(u,70,-5,u,70,4,"light_blue_terracotta")
    t.fill(10,71,-2,11,71,2,INK)
    t.fill(10,72,-1,10,72,1,"cyan_carpet")
    t.fill(11,72,-2,11,73,2,"mangrove_planks")
    t.fill(9,71,-2,9,71,2,"spruce_slab")
    for v in (-2,2):
        t.put(10,72,v,"dark_oak_slab")
        t.put(7,71,v,"dark_oak_slab[type=top]")
        t.fill(12,71,v,12,76,v,INK)
        t.put(12,75,v,"chiseled_sandstone")
    t.fill(12,71,-1,12,72,1,"mangrove_planks")
    t.fill(12,73,-1,12,75,1,"spruce_fence")
    t.fill(12,76,-1,12,76,1,"dark_oak_planks")
    # 屏北留三格、屏南留两格，侧廊人在座屏后折入，无需跨榻。
    for v,edge,side in ((-3,-5,-2),(3,4,2)):
        t.fill(12,76,v,12,76,edge,"dark_oak_log[axis=z]")
        t.fill(12,77,edge,12,78,edge,INK)
        t.fill(12,78,edge,15,78,edge,"dark_oak_log[axis=x]")
        t.put(15,77,edge,"lantern[hanging=true]")
        t.fill(12,75,side,13,75,side,"dark_oak_log[axis=x]")
        t.fill(13,71,side,13,74,side,"spruce_trapdoor[open=true,facing=west]")
    # 台口和坐榻隔开一段空地。外廊开扇收于柱边，不在明间安楼座。
    for v in (-6,5):
        for u in (-3,3):
            t.fill(u,71,v,u,76,v,INK)
            t.fill(u,72,v,u,75,v,"mangrove_fence")
        t.fill(-2,77,v,2,77,v,"dark_oak_log[axis=x]")


def _winter_porches(t):
    # 图93的南三、北五抱厦合读《昔日的夏宫》复原画。入口居中开扇，次间设槛窗。
    # 沿中殿两侧檐廊横走，清除两屋相接处旧模板所带的叠阶。
    for sgn,ends in ((1,(4,10)),(-1,(4,9,15))):
        front=17*sgn
        t.fill(-3,70,sgn*9,3,70,sgn*10,WOOD)
        for hand in (-1,1):
            for a,c in steps(ends):
                u=(a+1)*hand;w=(c-1)*hand
                t.fill(u,71,front,w,72,front,RED)
                t.fill(u,73,front,w,75,front,"white_stained_glass_pane")
                t.fill(u,76,front,w,76,front,INK)
                t.fill(((a+c)//2)*hand,73,front,((a+c)//2)*hand,75,front,"dark_oak_fence")
            for j in (9,17):
                u=3*hand;v=j*sgn
                t.fill(u,71,v,u,76,v,INK)
                t.fill(u,72,v,u,75,v,"mangrove_fence")
                t.fill(u,71,v-sgn,u,75,v-sgn,"spruce_trapdoor[open=true,facing="+("west" if hand<0 else "east")+"]")
            u=ends[-1]*hand
            t.fill(u,71,10*sgn,u,72,16*sgn,INK)
            t.fill(u,73,10*sgn,u,75,16*sgn,"white_stained_glass_pane")
            t.fill(u,76,10*sgn,u,76,16*sgn,"dark_oak_log[axis=z]")
            for j in (11,15):
                t.fill(u,73,sgn*j,u,75,sgn*j,"dark_oak_fence")
            for k in ends[1:]:
                # 靠中殿一面仍留横廊，扇面低槛在侧，透窗高三格。
                t.fill((k-1)*hand,72,sgn*9,(k-2)*hand,75,sgn*9,"spruce_fence")
                t.fill((k-1)*hand,76,sgn*9,(k-2)*hand,76,sgn*9,INK)
            t.fill(4*hand,77,13*sgn,4*hand,77,16*sgn,"dark_oak_log[axis=z]")
            t.put(4*hand,76,15*sgn,"lantern[hanging=true]")
        t.fill(-3,76,front,3,76,front,"dark_oak_log[axis=x]")
        t.fill(-3,76,9*sgn,3,76,9*sgn,"dark_oak_log[axis=x]")
    # 北抱厦至水边图示空框。只在既有干岸排石，未作埠头或添廊。
    for z in range(-24,-18):
        for x in range(-8,9):
            if z>=-20 and abs(x)<=4:continue
            material=PALE if abs(x)==8 or z==-24 else ("andesite" if abs(x)<4 else STONE)
            t.put(x,68,z,material)


def _winter_returns(b,t):
    # 图93、图7·43第98处与《昔日的夏宫》177页合读，套殿接南折房。
    # 以中殿为原点。折房房顶做低脊，不据“疑为平台房”复原屋面登临。
    for side in (-1,1):
        a=house(b,867+side*11.5,930.75,21,11,3,None,f="w" if side>0 else "e",
                roof="gable",base=2,h=8)
        for u in (-6,6):
            a.fill(u,71,-4,u,75,-4,INK)
            a.fill(u,72,-4,u,74,-4,"spruce_fence")
        house(b,867+side*7.75,930,19,15,3,None,roof="gable",base=2,h=8)
        # 两座明间套接，另留南侧檐下通道，梢间透隔与坐凳不挡池面。
        t.fill(39*side,70,1,44*side,70,5,WOOD)
        t.fill(39*side,71,1,44*side,75,5,"air")
        t.fill(40*side,76,2,44*side,76,2,"dark_oak_log[axis=x]")
        t.fill(40*side,76,5,44*side,76,5,"dark_oak_log[axis=x]")
        t.fill(28*side,71,-6,28*side,76,-3,INK)
        t.fill(28*side,72,-5,28*side,75,-4,"spruce_fence")
        t.fill(35*side,71,-6,35*side,76,-3,INK)
        t.fill(35*side,72,-5,35*side,75,-4,"spruce_fence")
        # 南北门间可直穿。北枋顺柱跨过明间，不再落案。
        t.fill(29*side,70,-7,33*side,70,-7,"stripped_dark_oak_log[axis=x]")
        t.fill(28*side,76,-7,34*side,76,-7,"dark_oak_log[axis=x]")
        # 折房与套殿的两条行道在此分合。扇靠北侧，南廊只落上枋。
        t.fill(40*side,70,1,40*side,70,5,"stripped_dark_oak_log[axis=z]")
        t.fill(40*side,76,0,40*side,76,6,"dark_oak_log[axis=z]")
        t.fill(43*side,76,0,43*side,76,7,"dark_oak_log[axis=z]")
        t.fill(40*side,71,0,40*side,75,0,INK)
        t.fill(40*side,72,0,40*side,74,0,"spruce_fence")
        for v in (0,6):
            t.fill(40*side,76,v,43*side,76,v,"dark_oak_log[axis=x]")
        # 南端折回对池的一面取低槛。柱列仍在 v=7、13，山墙不向外续廊。
        t.fill(43*side,71,8,43*side,71,12,"mangrove_planks")
        t.fill(43*side,72,8,43*side,74,12,"air")
        t.fill(43*side,75,8,43*side,75,12,"spruce_fence")
        t.fill(43*side,76,7,43*side,76,13,"dark_oak_log[axis=z]")
        for v in (8,12):
            t.fill(43*side,72,v,43*side,74,v,"mangrove_fence")
        t.fill(45*side,70,2,47*side,70,12,WOOD)
        t.fill(45*side,76,7,49*side,76,7,"dark_oak_log[axis=x]")
        t.fill(34*side,71,2,37*side,71,2,"spruce_slab")
        t.fill(29*side,77,-5,34*side,77,-5,"dark_oak_log[axis=x]")
        t.put(31*side,76,-5,"lantern[hanging=true]")
    # 东南二间榭，南北通廊。前面两道踏步不入池，北廊接折房。
    p=Room(b,*P(878.5,934.5),"s")
    _cx_frame(p,(-7,0,7),-4,4,78,"gable")
    for side in (-1,1):
        p.fill(7*side,71,-2,7*side,76,2,INK)
        p.fill(7*side,73,-1,7*side,75,1,"spruce_fence")
        p.fill(6*side,71,-2,6*side,71,2,"dark_oak_slab")
        for v in (-2,2):
            p.fill(5*side,71,v,6*side,76,v,INK)
            p.fill(5*side,72,v,5*side,75,v,"dark_oak_fence")
            p.fill(side,76,v,4*side,76,v,"dark_oak_log[axis=x]")
        p.fill(side,70,-6,2*side,70,-4,WOOD)
        p.fill(side,71,-6,2*side,75,-4,"air")
        p.fill(4*side,71,4,6*side,71,4,"mangrove_fence")
        # 南槛退至前廊内，两个开间各自通廊。折房沿原中柱各留二格。
        p.fill(side,70,-5,2*side,70,-5,"stripped_dark_oak_log[axis=x]")
        p.fill(3*side,71,-5,3*side,76,-5,INK)
        p.fill(3*side,72,-5,3*side,74,-5,"mangrove_fence")
        p.fill(side,76,-5,2*side,76,-5,"dark_oak_log[axis=x]")
        p.fill(2*side,70,2,3*side,70,2,"stripped_dark_oak_log[axis=x]")
        for u in (side,4*side):
            p.put(u,71,2,"mangrove_planks")
            p.fill(u,72,2,u,74,2,"mangrove_fence")
        p.fill(side,75,2,4*side,75,2,"spruce_fence")
        p.fill(3*side,76,2,3*side,76,4,"dark_oak_log[axis=z]")
    p.fill(0,71,2,0,76,2,RED)
    p.fill(0,76,2,0,76,4,"dark_oak_log[axis=z]")
    p.fill(-3,69,6,3,69,6,STONE)
    p.fill(-3,70,6,3,70,6,"stone_brick_stairs[facing=north]")
    p.fill(-3,69,7,3,69,7,"stone_brick_stairs[facing=north]")
    # 东侧小房与印月桥桥头路之间留空，前出小抱厦。未据转引加挂额名。
    house(b,885,929.75,9,5,1,None,base=1,roof="juan",h=7,openhall=True)
    e=house(b,885,928,17,9,3,None,base=1,roof="gable",h=8)
    e.fill(-1,69,4,1,69,8,WOOD)
    e.fill(-1,70,4,1,74,8,"air")
    e.fill(-6,70,-3,-4,70,-3,"spruce_slab")
    # 印月桥南路接折房与东小房的原有踏步，不沿水增筑连廊。
    path(b,(882,930),(882,930.75),(880.75,930.75),w=3)
    path(b,(885,925.5),(885,926.25),w=3)
    path(b,(882,930.75),(885,931.25),w=3)


def _winter_west(b,t):
    # 西端围合依复原图，门位折向既有西路，低房仅据屋影分段。
    for v,c in ((-18,-68),(19,-64)):
        for i,j in ((-83,c-8),(c+8,-52)):
            t.fill(i,69,v,j,69,v,STONE)
            t.fill(i,70,v,j,73,v,WHITE)
            t.fill(i,74,v,j,74,v,"deepslate_tile_slab")
    for u,lo,hi in ((-83,-18,19),(-52,-18,-7),(-52,13,19)):
        t.fill(u,69,lo,u,69,hi,STONE)
        t.fill(u,70,lo,u,73,hi,WHITE)
        t.fill(u,74,lo,u,74,hi,"deepslate_tile_slab")
    t.fill(-83,69,-10,-83,73,-6,"air")
    for v in (-11,-5):
        t.fill(-83,69,v,-83,73,v,RED)
    t.fill(-83,74,-11,-83,74,-5,INK)
    t.fill(-84,75,-12,-82,75,-4,"deepslate_tile_slab")
    t.fill(-83,75,-12,-83,75,-4,"deepslate_tiles")
    t.fill(-83,76,-12,-83,76,-4,"deepslate_tile_slab")
    t.fill(-52,71,1,-51,75,5,"air")
    t.fill(-52,70,1,-51,70,5,PALE)
    t.fill(-53,69,1,-53,69,5,STONE)
    t.fill(-53,70,1,-53,70,5,"stone_brick_stairs[facing=east]")
    t.fill(-54,69,1,-54,69,5,"stone_brick_stairs[facing=east]")
    # 两排低房以背墙为院界，撤去通用木构自带的背阶，改留一扇透窗。
    for u,v,f in ((850,926.75,"s"),(851,933.5,"n")):
        w=house(b,u,v,17,9,3,None,f=f,roof="gable",style="service",h=7)
        w.fill(-2,69,-6,2,69,-6,"air")
        w.fill(-2,70,-4,2,73,-4,WOOD)
        w.fill(-1,72,-4,1,73,-4,"spruce_fence")
    path(b,(845,928),(846.75,928),(847.75,930.75),(853.5,930.75),w=3)
    path(b,(850,928.25),(850,930.75),(851,931.75),w=3)


def _winter_approach(t):
    # 图93，北侧有比五间抱厦窄的空框。只理干岸坡面，沿中口分两步到水边。
    # 东边收口让出水汊，南面不设对称平台。
    for side in (-1,1):
        for d in (25,26):
            t.fill(3*side,93-d,-d,4*side,93-d,-d,STONE)
            t.put(4*side,93-d,-d,PALE)
        # 南北两处疏开门内的台明，收回相接处埋在上层铺面下的旧踏跺。
        t.fill(-3,69,11*side,3,69,11*side,STONE)
        t.fill(-3,70,11*side,3,70,11*side,WOOD)
        t.fill(-3,70,16*side,3,70,16*side,WOOD)
        t.fill(-2,70,17*side,2,70,17*side,"stripped_dark_oak_log[axis=x]")
        t.fill(-3,70,18*side,3,70,18*side,PALE)
        # 内廊靠抱厦两侧留整条东西行道。短枋沿柱而设，接续南檐两端的错缝。
        t.fill(19*side,76,6,23*side,76,6,"dark_oak_log[axis=x]")
        t.fill(19*side,76,5,19*side,76,7,"dark_oak_log[axis=z]")
        t.fill(23*side,76,5,23*side,76,7,"dark_oak_log[axis=z]")
        t.fill(16*side,70,6,26*side,70,6,WOOD)
        t.fill(16*side,70,7,26*side,70,7,WOOD)
        # 两套殿可赏荷。南窗开至站立视线之下，明间留通廊，近折房一间保留套口。
        # 资料570页177复原画只辨深色下段与浅色窗带。开扇数量和低槛高度推拟。
        for lo,hi in ((23,27),(35,38)):
            t.fill(lo*side,71,4,hi*side,71,4,"mangrove_planks")
            t.fill(lo*side,72,4,hi*side,74,4,"air")
            t.fill(lo*side,75,4,hi*side,75,4,"spruce_fence")
            t.fill(lo*side,76,4,hi*side,76,4,"dark_oak_log[axis=x]")
            for i in (lo,hi):
                t.fill(i*side,72,4,i*side,74,4,"mangrove_fence")
        t.fill(25*side,72,4,25*side,75,4,RED)
        t.fill(30*side,70,4,32*side,70,4,"stripped_dark_oak_log[axis=x]")
        for i in (29,33):
            t.fill(i*side,71,4,i*side,75,4,INK)
            t.fill(i*side,72,4,i*side,74,4,"mangrove_fence")
        t.fill(28*side,76,4,34*side,76,4,"dark_oak_log[axis=x]")
        t.fill(28*side,76,4,28*side,76,7,"dark_oak_log[axis=z]")
        t.fill(34*side,76,4,34*side,76,7,"dark_oak_log[axis=z]")
    for d in (25,26):
        t.fill(-2,93-d,-d,2,93-d,-d,"stone_brick_stairs[facing=south]")
    t.b.land(t.x-4,t.z-26,t.x+4,t.z-26,67)
    t.b.land(t.x-2,t.z-27,t.x+2,t.z-27,66)
    t.fill(-2,66,-27,2,66,-27,PALE)
    # 从南抱厦到中殿前横廊，石地变为连续木地。明间两侧不新增柱位。
    t.fill(-2,70,5,2,70,9,WOOD)
    t.fill(-2,70,-9,2,70,-5,WOOD)


def _winter_court(b):
    # 室通进深17.28米，三座相接约35格，南三、北五。中殿南北各留檐廊。
    t=Room(b,*P(867,930),"s")
    _winter_returns(b,t)
    _winter_west(b,t)
    for sign,w,n in ((1,21,3),(-1,31,5)):
        house(b,867,930+sign*3.25,w,9,n,None,base=2,h=8,roof="juan",openhall=True)
    house(b,867,930,43,17,7,None,base=2,h=10,roof="xie",style="study")
    for i in (-1,1):
        t.fill(-2,71,i*4,2,75,i*10,"air")
        t.fill(-2,70,i*4,2,70,i*10,WOOD)
        # 正殿与套殿南廊连通，登台与看戏各有出入。
        t.fill(i*20,70,5,i*23,70,6,WOOD)
        t.fill(i*20,71,5,i*23,75,6,"air")
        t.fill(i*20,76,5,i*23,76,5,"dark_oak_log[axis=x]")
    t.fill(20,70,-1,23,70,1,WOOD)
    t.fill(20,71,-1,23,75,1,"air")
    _winter_stage(t)
    _winter_seating(t)
    _winter_porches(t)
    _winter_approach(t)


def _winter_islet(b):
    # 《名家眼中的圆明园》115页，土山拥轩，山石部分尚存。近岸留草地，北看隔水正殿。
    land(b,862,966,868,970)
    land(b,863.5,961.5,866.75,965.5)
    t=Room(b,*P(865,968),"s")
    for u in range(-16,17):
        for v in range(-12,14):
            if abs(u)<=4 and abs(v)>=6:
                continue
            r=hypot((u+1)/17,v/13)
            h=round((1-r)*7+(.45*sin(u*.72+v*.4)+.4*cos(v*.9)))
            if h<=0:
                continue
            h=min(h,3)
            if h>1:
                t.fill(u,69,v,u,67+h,v,"dirt")
            exposed=(v<0 and abs(u)>6 and sin(u*.8+v*.25)>.3)
            t.put(u,68+h,v,("andesite" if h%2 else "tuff") if exposed else "grass_block")
    a=house(b,865,968,19,11,3,"view",f="n",openhall=True,roof="juan",base=3)
    lintel(b,a.x,77,a.z-5,"臥雲軒",north=True)
    path(b,(865,966.5),(865,965),(864,963.5),w=3)
    _woyun_slopes(b, a.x, a.z)


def _woyun_slopes(b, x, z):
    # 土山横在池南。资料6页115把岛上叠石与南岸山地分开，资料4页170参看山脚走向。
    # 两团石都在干土上。石根只入表土一格，不沿用临水叠石一直下探池底的做法。
    for u,v,r,h in ((869,970,4,6),(862,964,3,5)):
        rock(b,u,v,r,h)
        cx,cz=P(u,v)
        for i in range(cx-r-1,cx+r+2):
            for j in range(cz-r-1,cz+r+2):
                for y in range(61,68):
                    if b.get(i,y,j)=="tuff":
                        b.blocks.pop((i,y,j))

    # 两踏错开，折过原有坡坎。留出临水低岸，不作踏船口。
    # 原滩由西北向东南倾斜，约束两踏下面的原地面与两肩，免低踏埋进土中。
    b.land(x-3,z-40,x-3,z-37,66)
    b.land(x-2,z-39,x-1,z-36,66)
    b.land(x,z-38,x+1,z-36,66)
    b.land(x-4,z-39,x-4,z-37,67)
    b.land(x-3,z-36,x-3,z-34,67)
    b.land(x-2,z-35,x,z-32,67)
    b.land(x+1,z-35,x+2,z-31,67)
    b.land(x+2,z-37,x+2,z-36,67)
    for i in (-2,-1):
        b.set(x+i,67,z-36,"mossy_cobblestone_slab" if i==-2 else "andesite_slab")
    for i in (0,1):
        b.set(x+i,68,z-31,"andesite_slab" if i==0 else "cobblestone_slab")

    # 资料4页170与570页177只取东南山脚的大势。石脚收在原占地内，
    # 将五格平齐的东立面分成两层，顶面标高不变。叠涩与碎石分级均为推拟。
    for j in (7,8,10):
        b.set(x+20,71,z+j,"andesite_stairs[facing=west,half=top]")
    for j in (8,9,11):
        b.set(x+20,69,z+j,"mossy_cobblestone_stairs[facing=west,half=top]")
    for i,j in ((16,14),(17,14),(19,14),(20,13)):
        b.set(x+i,70,z+j,"andesite_stairs[facing=north,half=top]")
    for i,j,stone in ((17,12,"mossy_cobblestone_slab"),(18,12,"andesite_slab"),
                      (19,12,"andesite_slab"),(19,13,"mossy_cobblestone_slab"),
                      (20,12,"moss_block"),(16,6,"andesite_slab")):
        b.set(x+i,71,z+j,stone)


def _chunze_bends(b):
    """卷四图93。临水抱厦殿向池突出，西接廊屋外沿，东在惠圃前向北折。"""
    x,z=P(883,910)
    a,c=P(874,902)
    rear=z-8
    # 廊屋南头保留原路通往水心榭，另由外檐下接中院。
    b.fill(a+5,69,c+11,a+9,69,c+11,STONE)
    # 与廊屋山面原出檐叠压一格，槛墙外的低廊不断瓦。
    b.fill(a+5,74,c+11,a+9,74,c+11,"dark_oak_log[axis=x]")
    b.fill(a+4,75,c+11,a+10,75,c+11,"deepslate_tile_slab")
    b.fill(a+5,75,c+11,a+9,75,c+11,"deepslate_tiles")
    b.fill(a+6,76,c+11,a+8,76,c+11,"deepslate_tile_slab")
    b.set(a+7,76,c+11,"polished_deepslate")
    gallery(b,a+7,69,c+12,a+7,rear)
    # 殿背三间循内柱网分枋，正中留出一开间来接花墙小门。
    axes=(a+7,x-10,x-4,x+4,x+10,x+16)
    for p,q in zip(axes,axes[1:]):
        gallery(b,p,69,rear,q,rear)
    gallery(b,x+16,69,rear,x+16,rear-10)
    gallery(b,x+16,69,rear-10,x+32,rear-10)
    for p,q in ((a+10,x-12),(x+12,x+16)):
        for i in range(p,q+1):
            if b.get(i,70,rear+2) in (None,"air"):
                b.set(i,70,rear+2,"mangrove_fence")
    # 地盘不记铺地做法。只在干院踏草处设平石，过横径不打断路面。
    for j in (*range(z-65,z-56,3),*range(z-49,z-39,3),*range(z-32,z-11,3)):
        i=x+max(0,min(4,(z-39-j)//2))
        i+=int((z-j)%2==0)
        b.fill(i-1,68,j,i,68,j+1,"andesite")
    b.fill(x-2,69,rear-3,x+2,69,rear-3,"stone_brick_stairs[facing=south]")


def _chunze_elbows(b):
    """外角以一根檐柱接两面檐枋。柱位和斜向收瓦按五格廊宽推拟。"""
    x,z=P(883,910)
    for X,Z,dx,dz in ((x-36,z,1,1),(x-29,z-8,-1,1),(x+16,z-8,1,1),
                      (x+16,z-18,-1,-1),(x+28,z-4,-1,-1)):
        for u,v in ((dx,0),(0,dz)):
            # 旧廊端柱移至外角，原柱枋收作折梁。
            b.fill(X+2*u,70,Z+2*v,X+2*u,73,Z+2*v,"air")
            b.set(X+u,73,Z+v,"air")
        for i in range(1,4):
            for j in range(1,4):
                a,c=X+i*dx,Z+j*dz
                if max(i,j)==3:
                    b.set(a,75,c,"deepslate_tile_slab")
                    continue
                b.set(a,69,c,STONE)
                b.set(a,75,c,"deepslate_tiles")
                if j==2:
                    b.set(a,74,c,"dark_oak_log[axis=x]")
                elif i==2:
                    b.set(a,74,c,"dark_oak_log[axis=z]")
                else:
                    b.set(a,76,c,"deepslate_tile_slab")
        a,c=X+2*dx,Z+2*dz
        b.set(a,70,c,PALE)
        b.fill(a,71,c,a,72,c,RED)
        b.set(a,73,c,GREEN)
        b.set(a-dx,73,c,"dark_oak_stairs[half=top,facing="+("east" if dx>0 else "west")+"]")
        b.set(a,73,c-dz,"dark_oak_stairs[half=top,facing="+("south" if dz>0 else "north")+"]")
    # 两段临池低槛至外柱脚止，东侧留桥路。
    for a in (x-35,x-30,x-29,x-28,x+16,x+17):
        b.set(a,70,z+2 if a==x-35 else z-6,"mangrove_fence")


def spring_pool(b):
    # 《昔日的夏宫》175、176，中院花墙外三间临水抱厦殿，内匾蘋香沜。
    # 按复原图临池再出一卷，后檐中门对花墙，廊行殿后。
    t=house(b,883,910,21,11,3,None,style="study",roof="juan")
    lintel(b,t.x,75,t.z-5,"蘋香沜")
    # 三间北檐在廊面平入，踏步移至廊外。两山循图留白墙，侧面不再穿过临池殿。
    t.fill(-3,69,-7,3,69,-7,STONE)
    # 两卷之间的柱旁原有一格直落地面的空口，续以白墙及槛下石。
    for i in (-10,10):
        t.put(i,70,4,STONE)
        t.fill(i,71,4,i,74,4,"white_terracotta")
        t.put(i,75,4,GREEN)
    for i in (-3,3):
        t.fill(i,70,-5,i,71,-5,INK)
        t.fill(i,72,-5,i,73,-5,"birch_fence")
        t.put(i,74,-5,GREEN)
    # 续三间柱网，次间置临窗坐榻。台前直抵池岸，不将图93横线作登舟阶。
    t.fill(-10,68,6,10,68,11,STONE)
    t.fill(-10,67,10,10,67,11,STONE)
    t.fill(-10,69,6,10,69,11,WOOD)
    t.fill(-11,67,10,11,68,12,STONE)
    t.fill(-11,69,12,11,69,12,PALE)
    for i in (-11,11):
        t.fill(i,68,6,i,68,11,STONE)
        t.fill(i,69,6,i,69,11,PALE)
    # 页176临水低槛。地栿收在地坪标高，保留原四柱及槛外台明。
    t.fill(-10,69,11,10,69,11,INK)
    t.fill(-10,70,11,10,70,11,"mangrove_fence")
    t.fill(-10,75,11,10,75,11,GREEN)
    for i in (-10,-4,4,10):
        t.put(i,70,11,PALE)
        t.fill(i,71,11,i,74,11,"stripped_warped_stem")
        t.fill(i,76,6,i,76,11,"spruce_log[axis=z]")
        t.put(i,75,10,"dark_oak_stairs[facing=south,half=top]")
        t.put(i,75,12,"dark_oak_stairs[facing=north,half=top]")
    for j in (8,11):
        t.fill(-11,76,j,11,76,j,"dark_oak_log[axis=x]")
    for i in (-10,10):
        t.fill(i,70,6,i,76,10,"white_terracotta")
        t.fill(i,70,6,i,70,10,STONE)
        t.fill(i,75,6,i,75,10,GREEN)
        t.fill(i,72,7,i,73,9,"birch_fence")
        t.fill(i,77,7,i,77,9,INK)
    # 前后檐间搭接。低卷脊比后卷低两格，保留山面收边。
    for j in range(7,14):
        k=min(j-5,13-j)
        h=76+k//2
        t.fill(-11,h,j,11,h,j,"deepslate_tiles" if k%2 else "deepslate_tile_slab")
        if k>=2:
            for i in range(-11,12):
                if b.get(t.x+i,h-1,t.z+j) in (None,"air"):
                    t.put(i,h-1,j,"deepslate_tiles")
        for i in (-11,11):
            t.put(i,h,j,"polished_deepslate" if k%2 else "polished_deepslate_slab")
    for i in (-7,7):
        t.fill(i-1,70,9,i+1,70,9,"spruce_stairs[facing=north]")
        t.put(i,70,7,"dark_oak_slab[type=top]")
        t.put(i,71,7,"flower_pot")
        t.fill(i-1,70,-4,i+1,70,-3,"spruce_slab")
        t.put(i,70,-4,"dark_oak_slab[type=top]")
        t.put(i,71,-4,"flower_pot")
    # 抱厦与内殿之间撤去次间通用整扇窗，临中柱各收两格口，外段留槛。
    # 两卷相接有图，内檐启闭仅示通行。东山按资料570页176以白墙封护。
    t.fill(10,72,7,10,73,9,"white_terracotta")
    for d in (-1,1):
        t.fill(5*d,69,3,6*d,69,3,"dark_oak_log[axis=x]")
        t.fill(5*d,70,3,6*d,73,3,"air")
        t.fill(5*d,74,3,9*d,74,3,"dark_oak_log[axis=x]")
        t.fill(7*d,70,3,7*d,73,3,INK)
        t.fill(8*d,71,3,9*d,71,3,WOOD)
        t.fill(8*d,72,3,9*d,73,3,"birch_fence")
        t.fill(4*d,75,3,4*d,75,5,"spruce_log[axis=z]")
    # 小门用简明的瓦顶和门簪勾出轮廓，收进既有花墙。
    t=Room(b,*P(884,897),"s")
    t.fill(-3,68,-1,3,68,1,PALE)
    for i in (-3,3):
        t.fill(i,69,0,i,73,0,WHITE)
        t.put(i,69,0,PALE)
        t.fill(i*2//3,69,0,i*2//3,73,0,INK)
    t.fill(-2,73,0,2,73,0,"dark_oak_log[axis=x]")
    for j in (-1,1):
        t.fill(-4,74,j,4,74,j,"deepslate_tile_slab")
        for i in (-1,1):
            t.put(i,73,j,"stripped_dark_oak_log[axis=z]")
    t.fill(-4,74,0,4,74,0,"deepslate_tiles")
    t.fill(-4,75,0,4,75,0,"polished_deepslate_slab")
    for i in (-4,4):
        t.put(i,75,0,RIM)


def _chunze_east(b):
    """畅惠轩门前花墙和惠圃院门，570 页175—176。三院关系参卷四图93。"""
    x,z=P(884,891)
    # 花墙从既有正门两旁返接廊下。漏窗分段，纹样为拟配。
    for side in (-1,1):
        a=x+side*16
        wall(b,a,69,z+7,a,z+23,height=4)
        for j in (10,16,22):
            b.fill(a,70,z+j-1,a,71,z+j+1,"birch_fence")
            b.set(a,70,z+j,"chiseled_sandstone")
    # 茂悦精舍前两翼。西廊原断在横廊外两间，东廊原切入东梢间窗内。
    # 西北折入正殿，廊中按复原图矩形外凸处加阔一段，与花墙外的独立小方亭分开。
    walk(b,(891,891),(893.75,891),(893.75,889),(894.75,889))
    walk(b,(901.25,889),(902,889),(902,892),(901,894))
    walk(b,(891,891),(891,894))
    walk(b,(891,898),(891,908.5),(891,909))
    t=house(b,891,896,15,9,3,None,f="e",roof="gable",h=8)
    for side in (-1,1):
        u=side*7
        t.fill(u,70,-1,u,74,1,"air")
        t.fill(u,75,-2,u,75,2,INK)
        for j in (-2,2):
            t.fill(u,70,j,u,74,j,RED)
        # 廊侧留坐槛。中间既有东西小径不截断。
        t.fill(3*side,70,-3,5*side,70,-3,"spruce_stairs[facing=west]")
    # 茂悦精舍将坐具收在次梢间窗下，给两山之间留出通行净宽。
    m=Room(b,*P(898,889),"s")
    m.desk(-9,70,-1)
    m.fill(7,70,2,11,70,2,"spruce_stairs[facing=south]")
    m.fill(10,70,-2,11,70,-2,"dark_oak_slab[type=top]")
    m.put(11,71,-2,"lantern")
    # 东西廊所接山面开门。惠圃仍然南北穿行，两次间向两廊贯通。
    for u,v,w in ((884,891,16),(898,889,13),(898,909,9)):
        a,c=P(u,v)
        for side in (-1,1):
            i=a+side*w
            b.fill(i,70,c-1,i,74,c+1,"air")
            b.fill(i,75,c-2,i,75,c+2,INK)
            for j in (-2,2):
                b.fill(i,70,c+j,i,74,c+j,RED)
            if v==909:
                b.fill(i-side*2,69,c-1,i+side,69,c+1,WOOD)
                b.fill(i,73,c-1,i,73,c+1,INK)
    # 惠圃南墙曲折收向东廊。院墙不压印月桥踏跺，外缘沿现有干岸留行路。
    x,z=P(898,909)
    for a,c,u,v in ((-24,6,-24,13),(-24,13,-4,13),
                    (3,13,5,13),(5,13,9,11),(9,11,12,8),(12,8,12,2)):
        wall(b,x+a,69,z+c,x+u,z+v,height=4)
    path(b,(898,910.75),(897.75,912.25),w=3)
    for a in (-4,3):
        b.fill(x+a,69,z+13,x+a,73,z+13,"white_terracotta")
        b.set(x+a,69,z+13,PALE)
        j=-3 if a<0 else 2
        b.fill(x+j,69,z+13,x+j,73,z+13,INK)
        for k in (12,14):
            b.set(x+j,73,z+k,"stripped_dark_oak_log[axis=z]")
    # 南门原横木仅抵柱心。两梢各坐在一格白墙上，门内仍净四格。
    b.fill(x-4,74,z+13,x+3,74,z+13,"dark_oak_log[axis=x]")
    b.fill(x-4,75,z+13,x+3,75,z+13,"deepslate_tiles")
    for j in (12,14):
        b.fill(x-4,75,z+j,x+3,75,z+j,"deepslate_tile_slab")
    b.fill(x-4,76,z+13,x+3,76,z+13,"polished_deepslate_slab")
    b.fill(x-2,68,z+13,x+1,68,z+15,PALE)
    b.fill(x-2,68,z+16,x+1,68,z+16,"stone_brick_stairs[facing=north]")
    b.land(x-4,z+17,x+2,z+19,67)
    b.land(x-5,z+20,x+2,z+23,66)
    b.land(x-5,z+24,x,z+24,66)
    b.land(x-5,z+25,x-1,z+25,66)
    b.fill(x-2,67,z+16,x+1,67,z+18,STONE)
    b.fill(x-2,67,z+19,x+1,67,z+19,"stone_brick_stairs[facing=north]")
    b.fill(x-2,66,z+20,x+1,66,z+20,PALE)
    # 墙外平路接印月桥头已有石径，到近岸台阶收住。
    b.fill(x-30,68,z+14,x-3,68,z+14,"andesite")
    b.fill(x-28,68,z+15,x-3,68,z+15,STONE)


def _chunze_loop(b):
    """春泽斋前廊至水心榭。卷四图93取转折，资料570文件页175取面阔与通向。"""
    x,z=P(867,894)
    h=z+6
    k=z+64
    west,east=x-24,x+28
    # 两肩攀至正殿前檐，保留外廊前的七间柱序。东廊中段纳入向外突出的廊屋。
    gallery(b,west,69,h,west,k)
    gallery(b,west-2,69,h,x-22,h)
    # 新转角内侧的抱头梁已接正殿，撤去原来沿断廊向里挑的单个雀替。
    b.set(west+1,73,h,"air")
    gallery(b,x+22,69,h,east,h)
    gallery(b,east,69,h,x+36,h)
    gallery(b,east,69,h,east,z+22)
    gallery(b,east,69,z+42,east,k)
    gallery(b,west-2,69,k,x-11,k)
    gallery(b,x+11,69,k,east,k)
    for d,f in ((-1,"east"),(1,"west")):
        a=x+22*d
        b.fill(a,69,h-1,a,69,h+1,STONE)
        b.fill(a,70,h-1,a,70,h,"stone_brick_stairs[facing="+f+"]")
        # 登阶处净空留至横枋下，柱侧挑木置于踏步外。
        b.set(a,73,h-1,"air")
        # 水心榭两山开敞，回廊横穿。靠池侧设坐槛，两端不挡人。
        a=x+11*d
        b.fill(a,70,k-1,a,70,k+1,"air")
        for i in (-2,2):
            b.set(a,70,k+i,PALE)
            b.fill(a,71,k+i,a,74,k+i,RED)
            b.set(a,75,k+i,GREEN)
        b.fill(a,75,k-1,a,75,k+1,"dark_oak_log[axis=z]")
        b.fill(x+5*d,70,k+5,x+9*d,70,k+5,"spruce_stairs[facing=north]")
        b.fill(x+5*d,70,k-5,x+7*d,70,k-5,"spruce_slab")
        # 南边回廊与小庭隔水相向，柱间用矮栏。遇转角、厅门以及原柱停。
        for u in range(12,24 if d<0 else 28):
            a=x+d*u
            if b.get(a,70,k+2) in (None,"air"):
                b.set(a,70,k+2,"mangrove_fence")
    # 两肩的高差压在檐下，南横径穿廊处各设入廊踏跺。六方亭侧小径在西廊转角北接。
    for a,f in ((west-3,"east"),(west+3,"west")):
        b.fill(a,69,z+26,a,69,z+28,"stone_brick_stairs[facing="+f+"]")
    b.fill(west-1,69,h-3,west+1,69,h-3,"stone_brick_stairs[facing=south]")
    b.fill(west-1,68,z,west+1,68,h-2,"andesite")
    b.fill(west-3,69,k-5,west-3,69,k-3,"stone_brick_stairs[facing=east]")

    # 图93在东廊突出一段，沿用三间的拟定体量。平面上南北行路在西，靠中院的一侧才加宽。
    a=east
    c=z+32
    house(b,874.5,902,21,13,3,None,f="e",roof="juan")
    for d in (-1,1):
        j=c+10*d
        b.fill(a-1,70,j,a+1,74,j,"air")
        b.fill(a-2,75,j,a+2,75,j,INK)
        for i in (-2,2):
            b.set(a+i,70,j,PALE)
            b.fill(a+i,71,j,a+i,74,j,RED)
        b.fill(a-1,69,j,a+1,69,j,WOOD)
        # 靠内窗设槛坐，外廊保留向东眺望中院的檐口，室内不另起名位。
        b.fill(a-3,70,c+d*5,a-3,70,c+d*8,"spruce_stairs[facing=west]")
        b.fill(a+4,70,c+d*5,a+4,70,c+d*7,"spruce_slab")
        b.set(a+3,70,c+d*8,"dark_oak_slab[type=top]")
        b.set(a+3,71,c+d*8,"lantern")
    for i in (-7,11):
        b.fill(a+i-1,68,c-4,a+i+1,68,c+1,"andesite")
    # 横径在茂悦精舍西廊从下一开间过，不抽柱。
    u,v=P(891,901)
    for i,f in ((-3,"east"),(3,"west")):
        b.fill(u+i,69,v+1,u+i,69,v+3,"stone_brick_stairs[facing="+f+"]")
        b.fill(u+i,68,v+1,u+2*i,68,v+3,"andesite")


def _chunze_square(b):
    """图版3花墙东侧小方框。和东院西廊的三间加阔段分立，亭西柱接墙。"""
    x,z=3299,2461
    # 花墙以东一间。亭面与南廊同高，北阶向已有东西横径，檐间留天。
    pavilion(b,x,69,z,7,sides=4,base=1,h=7)
    b.fill(x-2,69,z-2,x+2,69,z+2,WOOD)
    for d in (-1,1):
        u=x+3*d
        b.fill(u,70,z-2,u,70,z+2,"mangrove_fence")
        b.fill(x+2*d,70,z-2,x+2*d,70,z+2,
               "spruce_stairs[facing="+("west" if d<0 else "east")+"]")
        for side in (-1,1):
            v=z+3*side
            b.set(u,70,v,PALE)
            b.set(u,74,v,GREEN)
            b.set(u-d,74,v,"dark_oak_stairs[facing="+("west" if d<0 else "east")+",half=top]")
            b.set(u,74,v-side,"dark_oak_stairs[facing="+("north" if side<0 else "south")+",half=top]")
            b.set(u-d,75,v-side,"dark_oak_log[axis=x]")
        b.set(x+2*d,69,z-5,PALE)
        b.set(x+2*d,68,z-6,"andesite")
    # 出亭后三格石条接蘋香沜背廊的两柱之间，北阶不占横路。
    b.fill(x-1,68,z-6,x+1,68,z-6,PALE)
    b.fill(x-1,69,z+5,x+1,69,z+6,PALE)
    b.fill(x-1,68,z+5,x+1,68,z+6,STONE)
    # 东墙南延，横道口两旁收头。横径位置为既有取舍，图上未题门名。
    a=x-3
    wall(b,a,69,2437,a,2449,height=4)
    wall(b,a,69,2455,a,2457,height=4)
    for v in (2440,2446):
        b.fill(a,70,v-1,a,71,v+1,"birch_fence")
        b.set(a,70,v,"chiseled_sandstone")
    for v in (2449,2455):
        b.fill(a,70,v,a,72,v,WHITE)
        b.set(a,73,v,RIM)
    # 细线在亭西南角继续至横廊。短墙以廊外柱为终点，留出东侧石条。
    b.fill(a,69,2465,a,69,2467,PALE)
    b.fill(a,70,2465,a,71,2467,"white_terracotta")
    b.fill(a,72,2465,a,72,2467,"deepslate_tile_slab")
    b.fill(a+1,69,2467,a+1,71,2467,STONE)
    b.set(a+1,72,2467,"deepslate_tile_slab")


def _chunze_stones(b):
    """故宫绮春园总平面图，西院回廊内四组点石。北两组偏长，南两组低收。"""
    # 四处各取两三块相搭，石脊避开抱厦前阶与现有十字甬路。层数与石孔为推拟。
    for a,c,d,outline in (
        (3196,2440,-1,((-3,2,1),(-3,1,2),(-2,0,3),(0,0,4),(2,-1,2),(3,-2,3))),
        (3229,2443,-1,((-4,-3,2),(-3,-2,3),(-2,-1,4),(0,0,5),(2,1,3),(4,1,1))),
        (3198,2470, 1,((-3,2,1),(-2,1,2),(0,1,3),(2,0,2),(3,-1,1))),
        (3228,2471,-1,((-2,1,2),(0,0,4),(2,0,2),(2,-1,1)))):
        for n,(i,j,h) in enumerate(outline):
            u,v=a+d*i,c+j
            for k in range(h):
                m=("andesite","tuff","stone","andesite","cobblestone")[(n+k//2)%5]
                w=u+d*(k//3)
                b.set(w,69+k,v,m)
                if k==0 or k==h-2:
                    b.fill(w-1,69+k,v,w+1,69+k,v,m)
                if k<h-1 or h==1:
                    b.set(w,69+k,v+(1 if n%2 else -1),m)
                if not k:
                    b.set(w,69,v-1,"mossy_cobblestone" if n%3==1 else "tuff")
                    b.set(w,69,v+1,"andesite")
                if k==h-1 and h>2:
                    b.set(w-d,69+k,v,m)
        if c<2450:
            b.fill(a,70,c-1,a,70,c+1,"air")
            b.fill(a-1,71,c,a+1,71,c,"andesite")
            b.set(a+d,70,c,"tuff")
            b.set(a-d,70,c,"stone")
            b.set(a+2*d,69,c+2,"andesite_slab")
            b.set(a-2*d,69,c-2,"cobblestone_slab")
        else:
            b.set(a+d,69,c+2,"mossy_cobblestone")
            b.set(a-2*d,69,c+2,"andesite_slab")


def _chunze_cross(b):
    """茂悦精舍东廊十字亭。亭心立四柱，南北接廊，东西两抱厦不做成断廊。"""
    x,z=P(901,896)
    b.fill(x-4,69,z-4,x+4,69,z+4,PALE)
    # 复原画可辨攒尖和下垂的侧翼，柱式、两翼坐槛和向院踏步为推拟。
    for face in "swne":
        t=Room(b,x,z,face)
        t.fill(-3,69,4,3,69,8,PALE)
        t.fill(-2,69,4,2,69,8,STONE)
        t.fill(-4,75,4,4,75,4,INK)
        t.fill(-3,75,8,3,75,8,INK)
        for i in (-1,1):
            t.fill(3*i,75,4,3*i,75,7,GREEN)
            for j in (3,4):
                d=8 if j==3 else 4
                t.put(i*j,70,d,PALE)
                t.fill(i*j,71,d,i*j,73,d,RED)
                t.put(i*j,74,d,GREEN)
                t.put(i*j,76,d,"chiseled_sandstone")
            t.put(i*3,74,9,"dark_oak_stairs[facing="+DIR[(t.k+2)%4]+",half=top]")
            t.put(i*3,75,9,INK)
            if face in "ew":
                t.fill(3*i,70,5,3*i,70,7,INK)
                t.fill(3*i,71,5,3*i,71,7,"mangrove_fence")
                t.fill(2*i,70,5,2*i,70,7,"spruce_slab")
            else:
                t.fill(3*i,70,5,3*i,70,7,"mangrove_fence")
    b.fill(x-9,69,z-2,x-9,69,z+2,"stone_brick_stairs[facing=east]")
    b.fill(x+8,70,z-2,x+8,70,z+2,INK)
    b.fill(x+8,71,z-2,x+8,71,z+2,"mangrove_fence")
    # 四梁绕井，灯悬小方心。坡面相交取较高一面，沟底留实瓦，不把亭心压成四段廊顶。
    for d in (-2,2):
        b.fill(x-5,76,z+d,x+5,76,z+d,"dark_oak_log[axis=x]")
        b.fill(x+d,76,z-5,x+d,76,z+5,"dark_oak_log[axis=z]")
    b.fill(x-1,76,z-1,x+1,76,z+1,GREEN)
    b.set(x,76,z,"chiseled_sandstone")
    b.set(x,75,z,"lantern[hanging=true]")
    for u in range(-10,11):
        for v in range(-10,11):
            m,n=sorted((abs(u),abs(v)),reverse=True)
            if n>4 and m>5:
                continue
            # 攒尖顶与四向短卷，各数半砖一皮。内角用谷线消解错层。
            core=13-2*m if m<=5 else -1
            wing=min(4-n,10-m) if n<=4 else -1
            if n<=4 and m<9:
                wing=4-n
            k=max(core,wing)
            ridge=(k==core and n==m) or (k==wing and n==0 and m<=8)
            if m>=9 and n>=3:
                k=max(k,m+n-12)
                ridge=m+n>=13
            y=76+k//2
            lo=76 if m>=5 else 77
            if y>lo:
                b.fill(x+u,lo,z+v,x+u,y-1,z+v,
                       "deepslate_tiles" if m>=5 else "spruce_planks")
            top=(RIM if ridge else "deepslate_tiles") if k%2 else (
                 "polished_deepslate_slab" if ridge else "deepslate_tile_slab")
            b.set(x+u,y,z+v,top)
    b.set(x,83,z,RIM)
    b.set(x,84,z,"dark_oak_fence")


def _chunze_shore(b):
    """资料570页175–176、卷四图93。西榭和中殿各出一段台明，东留桥堍。"""
    x,z=P(867,910)
    # 北岸在两屋两腋退进。图像只够辨接水方向和相对前后，折点及石作分层推拟。
    # 池面北展至两座台脚，印月桥西侧留岸。不将图上的横线解作水阶。
    shore=((-34,-32,13),(-31,-29,11),(-28,-26,9),(-25,-23,7),(-22,-21,6),
           (-20,-19,5),(-18,-13,4),(-12,12,7),(13,30,4),(31,38,5),
           (39,52,6),(53,75,12),(76,78,9),(79,80,10),(81,82,11),(83,84,12))
    for l,r,k in shore:
        b.water(x+l,z+k+1,x+r,z+15)
        b.fill(x+l,65,z+k,x+r,67,z+k,STONE)
        b.fill(x+l,68,z+k,x+r,68,z+k,"polished_andesite")
    # 回砌至台角，临水一侧上层压条与台明齐，水线下仍沿原生池底。
    for (_,r,k),(l,_,n) in steps(shore):
        a=x+(r if k>n else l)
        b.fill(a,65,z+min(k,n),a,67,z+max(k,n),STONE)
        b.fill(a,68,z+min(k,n),a,68,z+max(k,n),"polished_andesite")
    # 西端斜收避开含德园南墙，东端退至桥堍以西。两端石作与原土岸衔接。
    for i,d in ((-35,13),(85,12)):
        b.fill(x+i,65,z+d,x+i,67,z+15,STONE)
        b.fill(x+i,68,z+d,x+i,68,z+13,"polished_andesite")
        b.fill(x+i,67,z+14,x+i,67,z+15,"polished_andesite")
    for l,r,k in ((-12,12,7),(53,75,12)):
        b.fill(x+l+1,66,z+k,x+r-1,66,z+k,"andesite")
    # 图中未见敞厅南面登岸踏跺。撤去通用正阶及阶下硬路，沿三间柱脚收栏。
    b.fill(x-3,69,z+8,x+3,69,z+8,"air")
    b.fill(x-2,68,z+8,x+2,68,z+8,"air")
    b.fill(x-3,70,z+6,x+3,70,z+6,"mangrove_fence")
    b.set(x+28,70,z+2,"mangrove_fence")
    for i in (-11,11):
        b.fill(x+i,69,z-1,x+i,69,z+1,"dark_oak_log[axis=z]")
        for j in (-1,1):
            b.set(x+i,74,z+j,"dark_oak_stairs[half=top,facing="+("north" if j<0 else "south")+"]")
    # 两段加宽的廊屋留南北穿行，檐下横槛与扇面皆为尺度拟合，不另立屋名。
    for a,c,h in ((x+33,z-32,3),(x+92,z-56,2),(x+100,z-56,2)):
        b.fill(a,69,c-h,a,69,c+h,"dark_oak_log[axis=z]")
        b.fill(a,74,c-h,a,74,c+h,"dark_oak_log[axis=z]")
        for j in (-1,1):
            u=c+h*j
            b.fill(a,70,u,a,71,u,INK)
            b.fill(a,72,u,a,73,u,"birch_fence")
            b.set(a,73,u-j,"dark_oak_stairs[half=top,facing="+("north" if j<0 else "south")+"]")


def _chunze_west_isthmus(b):
    # 588展品3。西六方亭东南与楼北之间短山，南麓止在横路之前。
    # 山脚沿西南、东北两向退进，露石高度按画意概括，保留六方亭南阶。
    ridges=((3164,2445,3,3,3),(3169,2442,5,4,5),(3171,2441,3,3,7),
            (3175,2443,4,4,4),(3178,2440,4,3,5),(3180,2438,3,2,3))
    for x in range(3161,3184):
        for z in range(2436,2449):
            m=(x*17+z*7+x*z*3)%23
            v=max(h*(1-((x-u)/p)**2-((z-r)/q)**2)
                  for u,r,p,q,h in ridges)
            h=int(v+.4+(m-11)/21)
            if h<1:
                continue
            for i in range(h):
                tone=(m+3*i+(x//3)*5+z//2)%12
                stone=("andesite" if tone<6 else "stone" if tone<10 else
                       "mossy_cobblestone" if i<2 else "tuff")
                b.set(x,69+i,z,stone)
            if h>=2 and m in (2,4,5,7,10,14,17,22):
                face="north" if z>2442 else "south" if z<2440 else "east" if x<3171 else "west"
                b.set(x,68+h,z,"andesite_stairs[facing="+face+"]")
            elif m in (3,6,11,15,16,19):
                b.set(x,69+h,z,"andesite_slab")
    # 同幅西池两岸线，在小门中线下方相挟南行，入南岸分岔。
    # 570页175复原画作平堤。涵口为保留原池过水的推拟，无闸、无额。
    a=3181
    b.water(a-3,2516,a+3,2522)
    # 留南岸原水线，堤头两肩不随落脚自动填宽。
    b.water(a-4,2537,a+4,2537)
    b.water(a-3,2538,a+6,2538)
    for z in range(2498,2558):
        r=1 if z<2500 or z>=2544 else 2
        if 2538<=z<=2542:
            r=3 if z in (2538,2542) else 4
        for u in range(-r,r+1):
            x=a+u
            # 北岸已有斜列条石与脚砖，从缝后接入，不拆旧砌。
            if z<=2501 and b.get(x,68,z)=="polished_andesite":
                continue
            rim=abs(u)==r and 2500<=z<=2543
            if 2500<=z<=2538 and not 2517<=z<=2521:
                # 堤腹埋土，临池以素石包砌。涵口两端亦收边。底脚随池床。
                edge=rim or z in (2500,2516,2522) or (abs(u)==2 and z==2537)
                b.fill(x,64,z,x,67,z,"stone" if edge else "dirt")
                if edge:
                    b.set(x,66,z,"andesite")
                    b.set(x,67,z,"stone_bricks" if z%5 else "stone")
            elif 2539<=z<=2542:
                b.set(x,67,z,"andesite" if rim or (abs(u)>2 and z==2539) else "dirt")
            cap="polished_andesite" if rim else "andesite"
            if 2517<=z<=2521 and not rim:
                cap="smooth_stone"
            elif not rim and ((z+x*7)%13==3 or (z>2543 and abs(u)==1)):
                cap="gravel" if z>2543 else "stone"
            b.set(x,68,z,cap)


def _hande130(b):
    """595 含德園宮門与 588 图版3。三间南北排，外檐向西。东檐沿用原南北游步。"""
    # 东檐台沿仍在 X3144。正身在游步以西，山面小墙不可顶到游步上。
    gate(b,3140,69,2476,w=15,d=7,facing="w",style="garden")
    for side in (-1,1):
        end=2476+side*7
        # 明间折收，次间下槛上格。西面匾枋保留原额文。
        for x in (3137,3143):
            b.fill(x,70,2476+side*2,x,73,2476+side*2,"mangrove_planks")
            b.fill(x,71,2476+side*2,x,72,2476+side*2,"stripped_mangrove_wood")
            for dz in (4,5,6):
                b.fill(x,71,2476+side*dz,x,73,2476+side*dz,"mangrove_planks")
                if dz!=5:
                    b.fill(x,72,2476+side*dz,x,73,2476+side*dz,"birch_trapdoor[open=true,facing="+("east]" if x==3137 else "west]"))
        b.set(3137,74,2476+side*2,"chiseled_sandstone")
        b.set(3136,74,2476+3*side,INK)
        b.set(3136,73,2476+3*side,"lantern[hanging=true]")
        # 东面收灯到挑檐边，东檐旧路上保持原视线。
        b.set(3144,73,2476+3*side,"air")
        b.set(3145,74,2476+3*side,INK)
        b.set(3145,73,2476+3*side,"lantern[hanging=true]")
        # 东檐沿路遇南北台阶各作一次换步。翼端台明内收，接原路高程。
        for j in (5,6,7,8):
            b.set(3144,69,2476+side*j,"air")
        b.set(3144,69,2476+side*5,"stone_brick_stairs[facing="+("north]" if side>0 else "south]"))
        # 按图接至山麓，南端折西。北侧回头顺山石收口，不动山后总界墙。
        z=2491 if side>0 else 2463
        wall(b,3140,69,end+side,3140,z)
        wall(b,3134,69,z,3140,z)
        b.set(3140,74,end+side,"deepslate_tile_slab")
        b.set(3140,73,end+side,"deepslate_tiles")
        b.set(3140,73,end,"white_terracotta")
        for i,d,h in ((3133,0,5),(3133,-1,3),(3132,0,3),(3133,1,2),(3132,1,2)):
            b.fill(i,69,z+d,i,68+h,z+d,"andesite" if i==3133 else "tuff")
            b.set(i,69+h,z+d,"andesite_slab")
    # 旧路原有七格台心砖铺，两端收石仍保持原状。
    b.fill(3144,69,2473,3144,69,2479,STONE)
    b.fill(3137,74,2475,3137,74,2477,INK)
    b.plaque(3136,74,2476,"含德園",facing="west")
    # 两侧短路只铺地面，明间东西穿行。东檐下原路中线的11个踏位保持旧高程。
    for x in (3135,3145):
        for z in range(2474,2479):
            b.set(x,69,z,"stone_brick_stairs[facing="+("east]" if x==3135 else "west]"))
    for x in (*range(3132,3136),*range(3145,3156)):
        b.fill(x,68,2475,x,68,2477,STONE)
        b.set(x,68,2476,"andesite")
    # 山石前，向北转过照面；时登楼西山沿墙北行至旧横路。
    b.fill(3132,68,2470,3134,68,2475,"andesite")
    b.fill(3127,68,2472,3132,68,2473,"andesite")
    b.fill(3151,68,2457,3153,68,2474,STONE)
    b.fill(3152,68,2457,3152,68,2475,"andesite")
    # 接亭南原径，不动亭前旧线中列。
    b.fill(3152,68,2446,3152,68,2454,"andesite")
    b.fill(3153,68,2446,3154,68,2446,"andesite")
    b.fill(3154,68,2441,3154,68,2445,"andesite")
    # 原坡自南而北为 69、70、69，坡顶保留山脚，只铺窄石径。
    b.fill(3138,68,2496,3142,68,2496,"andesite")
    b.fill(3138,68,2494,3138,68,2495,"andesite")
    b.fill(3131,68,2494,3137,68,2494,"andesite")
    b.set(3131,69,2493,"stone_brick_stairs[facing=north]")
    b.fill(3131,69,2482,3131,69,2492,"andesite")
    b.set(3131,69,2481,"stone_brick_stairs[facing=south]")
    b.fill(3131,68,2480,3133,68,2480,"andesite")
    b.fill(3133,68,2478,3133,68,2479,"andesite")
    b.fill(3145,68,2484,3152,68,2486,STONE)
    b.fill(3151,68,2478,3153,68,2485,STONE)
    b.fill(3152,68,2477,3152,68,2485,"andesite")
    b.fill(3145,68,2485,3151,68,2485,"andesite")
    _hande_eave159(b)


def _hande_eave159(b):
    # 595 书00004168 与 588 展品3：三间的东边另有一窄列。
    # 取作后檐步。落柱依已有开间，保留 X3144 原南北步线和明间东西踏跺。
    for z in (2469,2473,2479,2483):
        b.set(3145,69,z,PALE)
        b.fill(3145,70,z,3145,74,z,RED)
    b.fill(3145,75,2469,3145,75,2483,"dark_oak_log[axis=z]")
    for j in (-1,1):
        # 让柱头，原东檐两灯各外移一格。端枋搭回旧山面。
        z=2476+j*4
        b.set(3145,74,z,INK)
        b.set(3145,73,z,"lantern[hanging=true]")
        b.fill(3144,74,2476+j*7,3145,74,2476+j*7,"stripped_mangrove_log[axis=x]")
        # 两边五格阶下收石，门额、门扇和进门的三格净宽不变。
        b.set(3135,68,2476+j*2,STONE)
    for x in (3137,3143):
        b.fill(x,69,2475,x,69,2477,PALE)


def hande_sills159(A,low,ox=0,oz=0):
    """收门阶三格与既有门脚的临水露土，避免改变房屋占地。待岸线成形、两面券肩合拢后调用。"""
    from blockstates import NAME,sid
    # 595 水门两面随岸错一格。588 展品3 西河入后湖折墙另有窄口。
    # 留原湿断面、原单墙，不合并两口，不在门上题字。
    ends=((3051,2541),(3051,2542),(3052,2543),
          (3091,2541),(3092,2542),(3092,2543),(3126,2392),(3137,2392))
    edits=[]
    def name(x,y,z):
        return NAME[int(A[z-oz,y-low,x-ox])]
    for x,z in ends:
        if name(x,67,z) not in (STONE,"polished_andesite"):
            raise ValueError(("门脚上缘变化",x,z))
        for y in range(64 if x==3126 else 65,66):
            if not any(name(x+a,y,z+c)=="water" for a,c in ((1,0),(0,1),(-1,0),(0,-1))):
                raise ValueError(("原水线变化",x,y,z))
            edits.append((x,y,z,"dirt","andesite"))
    for x,z,soil in ((3052,2543,"dirt"),(3091,2541,"grass_block"),(3092,2543,"dirt")):
        edits.append((x,66,z,soil,STONE))
    # 这三格都在原分区占地外，保留地形和植被计算时的空地。
    for x,z in ((3134,2478),(3146,2474),(3146,2478)):
        edits.append((x,68,z,"grass_block","polished_andesite"))
    if all(name(x,y,z)==v for x,y,z,u,v in edits):
        return 0
    for x,y,z,u,v in edits:
        if name(x,y,z)!=u:
            raise ValueError(("门脚下有其他构件",x,y,z,name(x,y,z),u))
    for x,y,z,u,v in edits:
        A[z-oz,y-low,x-ox]=sid(v)
    return len(edits)


def _shideng_lou(b):
    """570 页175 三间两层，门殿在西。西山面、夹墙与门前路按复原画取意。"""
    x,z=P(856,905)
    # 可见的西山为素墙。东山临折梯，内侧不侵梯步，取同一收法。
    for floor in (70,79):
        for side in (-1,1):
            u=x+side*11
            b.fill(u,floor+1,z-1,u,floor+5,z+1,"white_terracotta")
        # 三间的明间中央通行，二层门旁多收一道槛窗，北面保留原梯前通道。
        c=z+3
        for side in (-1,1):
            u=x+side*3
            b.fill(u,floor,c,u,floor+4,c,RED)
            if floor==79:
                u-=side
                b.set(u,floor,c,INK)
                b.set(u,floor+1,c,WOOD)
                b.fill(u,floor+2,c,u,floor+4,c,"white_stained_glass_pane")
        b.fill(x-3,floor+5,c,x+3,floor+5,c,"dark_oak_fence")
        b.fill(x-3,floor+6,c,x+3,floor+6,c,"dark_oak_log[axis=x]")
    # 在上层揽住梯井的三个自由边。南头末级与二层地坪平接，折返处让头。
    b.set(x+9,78,z-4,"air")
    for i in (8,10):
        b.fill(x+i,79,z-4,x+i,79,z-1,"mangrove_fence")
    for i in (8,9,10):
        b.set(x+i,79,z-5,"mangrove_fence")
    for i in (8,10):
        for v in (-5,-1):
            b.set(x+i,79,z+v,INK)
            b.set(x+i,80,z+v,"dark_oak_slab")
    # 门外原路在草地中间断止，北面转东通时登楼后阶。南墙东端小门另设。
    a,c=P(850,907)
    b.fill(a-1,68,c+13,a+1,68,c+19,STONE)
    b.fill(a,68,c+13,a,68,c+19,"andesite")
    # 页175 池边墙上只见一小门，不能据此定名。墙在廊角返接西柱，
    # 不沿栏槛再拖六格白墙。保留两侧柱下的外檐通道和西入廊的阶。
    u,v=x+13,z+24
    b.fill(u+6,69,v-1,u+11,74,v+1,"air")
    b.fill(u+12,73,v-1,u+12,73,v+1,"air")
    b.set(u+5,69,v-1,STONE)
    b.fill(u+5,70,v-1,u+5,72,v-1,"white_terracotta")
    b.set(u+5,73,v-1,"deepslate_tiles")
    b.set(u+5,74,v-1,"deepslate_tile_slab")
    # 夹墙门槛与岸边平接，券角以倒置半阶收住。无匾，门外不添舟埠。
    b.fill(u-1,69,v,u+1,73,v,"air")
    b.fill(u-1,68,v-7,u+1,68,v+5,"andesite")
    b.fill(u-1,68,v-1,u+1,68,v+1,PALE)
    b.fill(u-2,73,v,u+2,73,v,INK)
    for d in (-1,1):
        b.fill(u+2*d,69,v,u+2*d,72,v,INK)
        b.set(u+2*d,69,v,PALE)
        b.set(u+d,72,v,"dark_oak_stairs[half=top,facing="+("west" if d<0 else "east")+"]")
        b.fill(u-3,74,v+d,u+3,74,v+d,"deepslate_tile_slab")
        for i in (-2,2):
            b.set(u+i,73,v+d,"stripped_dark_oak_log[axis=z]")
    b.fill(u-3,74,v,u+3,74,v,"deepslate_tiles")
    b.fill(u-3,75,v,u+3,75,v,"polished_deepslate_slab")
    # 门西墙头倚石，短墙止于山脚。山石尺度为拟。
    for dx,dz,h in ((-17,-1,1),(-16,-1,2),(-16,0,1),(-15,-2,3),(-15,-1,4),
                    (-15,0,3),(-15,1,2),(-15,2,1),(-14,1,4),(-14,0,6),
                    (-14,-1,2),(-13,-1,4),(-13,0,5),(-13,1,2)):
        b.fill(a+dx,69,c+dz,a+dx,68+h,c+dz,"andesite" if dx==-14 else "tuff")
        b.set(a+dx,69+h,c+dz,"andesite_slab")


def _huipu_bank127(b):
    """惠圃小门外沿曲岸至东折廊。图据570页176、588页101，收边和踏步推拟。"""
    # 依既有门柱和白墙，补门楣下两端托木、瓦脊小收头，不缩门脚，不题水关额。
    for x,face in ((3334,"west"),(3337,"east")):
        b.set(x,73,2497,"dark_oak_stairs[half=top,facing="+face+"]")
        end=x+(-2 if face=="west" else 2)
        b.set(end,76,2497,"polished_deepslate_stairs[facing="+face+"]")
    # 沿原岸顶嵌一条压边石。南临印月桥水口，东临窄汊。内侧草地、岸脚和水面不填。
    for z,a,c in ((2499,3338,3342),(2498,3342,3343),(2497,3343,3347),
                  (2496,3347,3348),(2495,3348,3348),(2494,3348,3349),
                  (2493,3349,3349),(2492,3349,3350),(2488,3350,3351),
                  (2485,3351,3352)):
        b.fill(a,68,z,c,68,z,"andesite")
    for x,a,c in ((3350,2489,2491),(3351,2486,2487),(3352,2473,2484)):
        b.fill(x,68,a,x,68,c,"andesite")
    # 台明接头原来陡高一格。取横廊南檐下已有的空档，不动东桥栏端及廊柱。
    b.fill(3351,68,2471,3352,68,2472,STONE)
    b.fill(3351,69,2471,3352,69,2471,"stone_brick_stairs[facing=north]")


def _huipu_edges(b):
    """东廊十字亭至惠圃。东岸据卷四图93与570页176。桥头不作水闸。"""
    x,z=P(901,896)
    # 只沿亭外补水，不改戏园彼岸或过桥口。直岸在亭脚止，南北渐退。
    for j,k,a in ((-22,-21,25),(-20,-19,24),(-18,-17,22),(-16,-16,21),
                  (-15,-14,19),(-13,-12,17),(-11,-11,16),(-10,-10,15),
                  (-9,-9,14),(-8,-8,13),(-7,-7,12),(-6,-6,11),(-5,-5,10),
                  (-4,4,9),(5,7,10),(8,12,11),(13,17,10),(18,21,9)):
        b.water(x+a,z+j,x+(28 if j<0 else 21),z+k)
    b.fill(x+8,66,z-3,x+8,67,z+3,STONE)
    b.fill(x+8,68,z-3,x+8,68,z+3,"polished_andesite")
    for d in (-3,3):
        b.fill(x+8,66,z+d,x+8,68,z+d,PALE)
        b.fill(x+6,68,z+d,x+7,68,z+d,"polished_andesite")
        b.fill(x+6,66,z+d,x+7,67,z+d,STONE)
    # 回廊外西来旧横路原止于院心。避开两侧柱脚，收窄后接东廊西沿。
    b.fill(x-11,68,z+18,x-4,68,z+22,STONE)
    b.fill(x-11,68,z+19,x-5,68,z+21,"andesite")
    b.fill(x-4,68,z+20,x-2,68,z+22,"andesite")
    b.fill(x-3,69,z+20,x-3,69,z+22,"stone_brick_stairs[facing=east]")
    for d in (19,23):
        b.fill(x-4,68,z+d,x-3,68,z+d,STONE)
        b.set(x-3,69,z+d,PALE)
    # 过亭南折处的西桥。清掉桥西岸头外侧两条一格厚的平土埂，止于西台前。
    u,v=P(903,905)
    for j in (-5,5):
        b.water(u+4,v+j,u+9,v+j)
    # 南墙西端接廊柱，东弯段接穿堂山门旁柱。檐下止于外柱线，不横截廊道。
    x,z=P(898,909)
    wall(b,x-24,69,z+3,x-24,z+5,height=4)
    for u in (-25,-24,11):
        b.fill(x+u,70,z+2,x+u,72,z+2,"white_terracotta")
        b.set(x+u,73,z+2,INK)
    # 西墙外小路从桥栏端柱的陆侧绕行，不能让桥栏中央承担道路接头。
    x,z=P(890,912.5)
    b.fill(x+2,68,z-2,x+6,68,z-1,STONE)
    b.fill(x+1,68,z-1,x+5,68,z-1,"andesite")
    b.fill(x+4,68,z-1,x+5,68,z,"andesite")
    # 两端旧桥台在干岸内。桥身券脚及石栏不变，削掉埋入土内的整块深砖垫层。
    for v in (z,z+45):
        for a in range(x-3,x+4):
            for c in range(v,v+4):
                for y in range(61,66):
                    # 去掉桥台的人工覆写，交给天然地层生成。这里不留地下空气。
                    b.blocks.pop((a,y,c),None)
    # 桥下水带与两侧水面间原有一格厚的平行土埂，接回南北岸自然坡脚。
    b.water(x-5,z+6,x-5,z+14)
    b.water(x-5,z+35,x-5,z+43)
    b.water(x+5,z+6,x+5,z+15)
    b.water(x+5,z+33,x+5,z+41)


def _hande_waterface145(b):
    """故宫书00004168「水門」。沿原过水口双面出券脸，不把出土石额定位在此。"""
    # 夹墙主体由 partition66 在造地之后砌。这里只做两面的石作，
    # 与原墩同轴，避开 z=2542 的通用墙身和 z=2545 起的桥栏。
    # 两座中墩前后各进一格，中券连成面，两侧止于拱肩，外岸斜脚原样保留。
    # 仅点名原水，勿让低处砌体触发自动铺岸。三跨沿用模型，不据图上短划推孔数。
    for z in (2541,2543):
        b.water(3061,z,3082,z)
        for x in range(3061,3083):
            d=min(abs(x-k) for k in (3065,3078))
            if d==0:
                b.set(x,64,z,"andesite")
                b.fill(x,65,z,x,66,z,STONE)
                b.set(x,67,z,"polished_andesite")
                b.set(x,68,z,"chiseled_stone_bricks")
                b.set(x,69,z,STONE)
            elif d<=2:
                y=66+d
                b.set(x,y,z,"stone_brick_slab[type=top]")
                b.fill(x,y+1,z,x,69,z,STONE)
            b.set(x,70,z,"stone_brick_slab[type=top]" if d==3 else STONE if d>=5 else "andesite")
            b.set(x,71,z,"chiseled_stone_bricks" if x in (3071,3072) else "polished_andesite")
            b.set(x,72,z,"stone_brick_slab")


def hande_returns149(A,low,ox=0,oz=0):
    """书00004168 的水门双线直抵两岸。待轴墙与岸线定形后再接石脸。"""
    from blockstates import sid
    # 只认 studyL 原岸脚。两侧水头错位一格，不作对称填水或平坡。
    feet={(3051,66,2541):"grass_block",(3092,66,2541):"grass_block",
          (3051,67,2543):"coarse_dirt",(3092,67,2543):"moss_block",
          (3052,67,2543):"grass_block"}
    rows=[]
    def get(x,y,z):
        return int(A[z-oz,y-low,x-ox])
    def add(x,y,z,material):
        p=(x,y,z)
        rows.append((p,sid(feet.get(p,"air")),sid(material)))
    for z in (2541,2543):
        for end,step in ((3051,1),(3092,-1)):
            for j in range(10):
                x=end+step*j
                wet=(3052<=x<=3090 if z==2541 else 3053<=x<=3091)
                if (get(x,65,z)==sid("water"))!=wet or get(x,71,2542)==0:
                    raise ValueError(("含德园水门岸线或轴墙已变",x,z))
                # 从原岸顶起砌。券脚于水上退两层，留原孔。三跨及石色承 R145，素收不挂额。
                if j==0:
                    for y in range(66 if z==2541 else 67,70):
                        add(x,y,z,"polished_andesite" if y==67 else STONE)
                elif j<=2:
                    add(x,66+j,z,"stone_brick_slab[type=top]" if wet else STONE)
                    for y in range(67+j,70):
                        add(x,y,z,STONE)
                d=min(j,14-j)
                add(x,70,z,"stone_brick_slab[type=top]" if d==3 else STONE if d>=5 else "andesite")
                add(x,71,z,"polished_andesite")
                add(x,72,z,"stone_brick_slab")
    if all(get(*p)==v for p,u,v in rows):
        return 0
    for p,u,v in rows:
        if get(*p)!=u:
            raise ValueError(("含德园水门两端遇新构筑",p,get(*p),u))
    for (x,y,z),u,v in rows:
        A[z-oz,y-low,x-ox]=v
    return len(rows)


def spring(b):
    # 春泽斋与生冬室隔一带水相望。东西附院和南向入口分开。
    land(b,849,890,901,912)
    land(b,845,924,892,936)
    seasonal_hall(b,894)
    # 样 086-4 改建图说列有西部新添六角亭。
    ting(b,853,894,13,6)
    # 六方亭侧面为斜栏。小径绕到南阶外，并在正殿西肩折向回廊。
    a,c=P(853,894)
    b.fill(a+1,68,c+8,a+11,68,c+10,"gravel")
    b.fill(a+9,68,c+2,a+11,68,c+9,"gravel")
    path(b,(855.5,894),(861,894),w=3)
    t=house(b,867,910,23,13,3,None,openhall=True,roof="juan")
    lintel(b,t.x,75,t.z+6,"水心榭")
    # 中院畅惠轩与花墙外三间临池小殿。东院南穿堂取代旧库房。
    house(b,884,891,33,13,5,"silk",style="study",porch=True)
    house(b,898,889,27,11,5,None,roof="gable",porch=True)
    house(b,898,909,19,9,3,None,roof="juan")
    for u,v,off,word in ((884,891,6,"暢惠軒"),(898,889,5,"茂悅精舍"),(898,909,4,"惠圃")):
        a,c=P(u,v)
        lintel(b,a,75,c+off,word)
    # 东院东廊中段十字亭，坐落在东岸向内一侧，再南折到戏园过桥口。
    walk(b,(901,898),(901,905),(903,905))
    walk(b,(901,905),(901,909),(900.5,909))
    _chunze_cross(b)
    walk(b,(890,909),(895.5,909))
    walk(b,(890,909),(890,911.5))
    path(b,(867,894),(867,912))
    path(b,(855,901),(898,901))
    walk(b,(876,895.5),(876,891),(880,891))
    walk(b,(888,891),(891,891))
    _chunze_loop(b)
    _chunze_bends(b)
    # 中院花墙，小门通往南侧临池殿。
    for sign in (-1,1):
        fence(b,(884+sign*.75,897),(884+sign*4,897),h=4)
        a,c=P(884+sign*2.5,897)
        b.fill(a-2,70,c,a+2,71,c,"birch_fence")
    spring_pool(b)
    _chunze_east(b)
    _chunze_elbows(b)
    _chunze_shore(b)
    _chunze_square(b)
    _chunze_stones(b)
    # 《昔日的夏宫圆明园》175。西南三间时登楼，西为三间门殿。
    # 旧音乐房无据，改楼和一段抵达月台的园路，西出小庭不与水道相接。
    house(b,856,905,23,13,3,"view",up=True)
    # 展品3东侧三格西南角接折墙，墙端抵时登楼西南角，门楼间留径。
    wall(b,3157,69,2475,3157,2492)
    wall(b,3157,69,2492,3192,2492)
    _hande130(b)
    path(b,(850,910),(850,905),(850,902),(856,902),(856,909),(861,909),w=3)
    path(b,(853,896),(853,901),(856,902),w=3)
    rock(b,880,899.25,4,6)
    # 中院花墙复向南出，墙上的一株配景树移入小院墙外草地。
    garden(b,(863,899),(870,905),(879,905),(886.25,899.5),(848,897))
    # 四宜书屋至生冬室间溪沟。
    bridge(b,826,925,839,925,wood=True,rise=1,treads=True)
    path(b,(810,930),(820,926),(826,925))
    path(b,(839,925),(845,928))
    _hande_waterface145(b)
    # 样式房图说图 93，桥在水心榭东、惠圃西南，南接生冬室东套殿东北。
    # 不再以两正殿中线作桥轴。岸头路不触及漂浮植物密集的西段。
    bridge(b,890,912.5,890,924.5,rise=2)
    path(b,(890,912.5),(890,910),(894,909),w=3)
    # 书中惠圃廊西南过印月桥。保留券、栏和两岸原标高，栏间五格同起两级。
    u,v=P(890,912.5)
    b.fill(u-1,69,v-3,u+1,69,v-3,"stone_brick_stairs[facing=north]")
    for d,end,face in ((1,v,"south"),(-1,v+48,"north")):
        for h in (1,2):
            j=end+d*h
            b.fill(u-2,68+h,j,u+2,68+h,j,"stone_brick_stairs[facing="+face+"]")
        # 印月桥第二踏已平桥面。两侧压面和栏身同步起高，岸头望柱不移。
        for edge in (u-3,u+3):
            b.set(edge,70,end+2*d,PALE)
            b.set(edge,71,end+2*d,"andesite_wall")
    path(b,(890,924.5),(889.5,925.5),(883,925.5),(882,930),w=3)
    _shideng_lou(b)
    _huipu_edges(b)
    _huipu_bank127(b)
    _winter_court(b)
    _chunze_west_isthmus(b)
    path(b,(867,925),(867,937))
    dock(b,867,937)
    # 南面小岛卧云轩。保留环岛水口，轩前看向生冬室，不接陆桥。
    _winter_islet(b)
    bridge(b,885,940,894,940,rise=1,wood=True,treads=True)
    _pingxiang146(b)
def _pingxiang146(b):
    # 故宫书00004168黄签及书00005462。池榭隔溪望天心水面西径，
    # 东南过溪口与木板桥是两座桥。样097-2取南北皆厅，不把池南直接通河。
    def pave(x,z,u,v,mat="andesite"):
        b.fill(x,68,z,u,68,v,mat)
        b.fill(x,69,z,u,72,v,"air")
    # 避开西丘与贴戏园的分界墙，东西两径沿池的石沿收合。
    pave(3316,2648,3340,2663)
    pave(3316,2736,3340,2750)
    pave(3316,2664,3319,2735,"gravel")
    pave(3336,2664,3342,2735,"gravel")
    pave(3320,2663,3335,2736,PALE)
    b.fill(3321,66,2663,3334,68,2736,STONE)
    b.fill(3322,67,2664,3333,68,2735,"water[level=0]")
    # 条石池长三十六米余。栏高、间距按格取，留出池端倚栏的廊面。
    for x in (3321,3334):
        b.fill(x,68,2663,x,68,2736,PALE)
        b.fill(x,69,2663,x,69,2736,"smooth_quartz_slab")
        for z in (*range(2663,2736,6),2736):
            b.set(x,69,z,WHITE)
    for z in (2663,2736):
        b.fill(3322,68,z,3333,68,z,PALE)
        b.fill(3322,69,z,3333,69,z,"smooth_quartz_slab")
        for x in (3325,3330):
            b.set(x,69,z,WHITE)
    # 两座三间四围廊。南北内槽进深相差一格，不设失考匾额。
    for z,front,d in ((2655,1,12),(2743,-1,11)):
        x=3328
        hall(b,x,69,z,21,d,bays=3,roof="gable",style="garden",
             facing="s" if front>0 else "n",base=1,h=8,overhang=2,interior=False)
        lo,hi=-5,d//2
        b.fill(x-10,70,z+lo,x+10,75,z+hi,"air")
        for a,c in ((-10,10),(-8,8)):
            inset=10+a
            for v in (lo+inset,hi-inset):
                b.fill(x+a,75,z+v,x+c,75,z+v,INK)
                for j in (a,-3,3,c):
                    b.set(x+j,70,z+v,"polished_andesite")
                    b.fill(x+j,71,z+v,x+j,75,z+v,RED)
            for u in (x+a,x+c):
                b.fill(u,75,z+lo+inset,u,75,z+hi-inset,INK)
                b.set(u,70,z,PALE)
                b.fill(u,71,z,u,74,z,RED)
        for j in (-6,6):
            b.set(x+j,74,z+front*3,"lantern[hanging=true]")
        # 临池一侧收在台沿，不以踏跺截石栏。
        b.fill(x-3,69,z+(hi+2)*front,x+3,69,z+(hi+2)*front,"smooth_quartz_slab")
        b.set(x-3,69,z+(hi+2)*front,WHITE)
        b.set(x+3,69,z+(hi+2)*front,WHITE)
        for u,f in ((x-12,"east"),(x+12,"west")):
            b.fill(u,69,z-1,u,69,z+1,"stone_brick_stairs[facing="+f+"]")
    # 南榭临溪面踏跺落在外沿，檐下取平，台阶一侧回到西桥。
    b.fill(3325,69,2750,3331,69,2750,"stone_brick_stairs[facing=north]")
    b.fill(3314,67,2751,3332,67,2751,"tuff")
    b.fill(3314,68,2751,3332,68,2751,"andesite")
    b.fill(3313,68,2745,3315,68,2750,"andesite")
    b.fill(3310,68,2745,3313,68,2745,"andesite")
    # 图版3与故宫图交读。北三南五两列，外墙向东错出。
    # 仅示墙口、墁地与日常用房，门扇、窗格和院内通行口为推拟。
    pave(3343,2676,3374,2736,"coarse_dirt")
    pave(3375,2700,3379,2736,"coarse_dirt")
    pave(3343,2707,3379,2709)
    pave(3346,2676,3348,2707)
    pave(3347,2694,3359,2696)
    pave(3357,2692,3359,2696)
    pave(3357,2708,3359,2725)
    pave(3357,2716,3378,2718)
    pave(3375,2717,3377,2749)
    pave(3341,2741,3377,2745)
    pave(3355,2745,3357,2751)
    for x,z,u,v in ((3343,2676,3374,2676),(3343,2676,3343,2736),
                    (3374,2676,3374,2700),(3343,2700,3379,2700),
                    (3379,2700,3379,2736),(3343,2736,3379,2736)):
        b.fill(x,68,z,u,69,v,STONE)
        b.fill(x,70,z,u,72,v,"white_terracotta")
        b.fill(x,73,z,u,73,v,"deepslate_tile_slab")
    for x,z,along in ((3343,2708,False),(3347,2700,True),(3347,2676,True),(3376,2736,True)):
        a,c=(1,0) if along else (0,1)
        b.fill(x-a,69,z-c,x+a,71,z+c,"air")
        b.fill(x-a,68,z-c,x+a,68,z+c,PALE)
        b.fill(x-a*2,72,z-c*2,x+a*2,72,z+c*2,INK)
        for j in (-2,2):
            b.fill(x+j*a,69,z+j*c,x+j*a,71,z+j*c,INK)
    for z,w,n,f in ((2687,17,3,"s"),(2730,27,5,"n")):
        hall(b,3358,69,z,w,9,bays=n,roof="gable",style="service",
             facing=f,base=1,h=7,overhang=2,interior=False)
        rear=z-4 if f=="s" else z+4
        b.fill(3355,70,rear,3361,74,rear,"white_terracotta")
        b.fill(3355,70,rear,3361,70,rear,STONE)
    # 跨溪的东口在折院之外。小墩止于两岸，留出中流及原埠。
    x=3376
    b.water(x-5,2754,x+5,2773)  # 原二十格水界，避免梁下自动补岸
    for z,k in ((2753,-1),(2774,1)):
        b.fill(x-3,64,z,x+3,69,z,STONE)
        for n in (1,2,3):
            b.fill(x-3,66,z+n*k,x+3,68,z+n*k,"andesite")
        for n in (0,1):
            b.fill(x-3,69,z+n*k,x+3,69,z+n*k,PALE)
            b.fill(x-3,69,z+(n+2)*k,x+3,69,z+(n+2)*k,"air")
        b.fill(x-2,69,z+2*k,x+2,69,z+2*k,
               "stone_brick_stairs[facing="+("south" if k<0 else "north")+"]")
    for u in (x-3,x,x+3):
        b.fill(u,69,2754,u,69,2773,"spruce_log[axis=z]")
    b.fill(x-3,70,2753,x+3,70,2774,WOOD)
    for u in (x-3,x+3):
        b.fill(u,71,2753,u,71,2774,"spruce_fence")
        for z in (2753,2758,2763,2768,2774):
            b.set(u,71,z,"stripped_spruce_log")
            b.set(u,72,z,"spruce_slab")
    for z,f in ((2752,"south"),(2775,"north")):
        b.fill(x-2,70,z,x+2,70,z,"spruce_stairs[facing="+f+"]")
    # 西木板桥西头旧路比北侧草坡陡落两级。只在西枕石外侧收两踏，
    # 避岗顶沿溪走到新桥南脚。图证为两处渡口，短径及砌法为推拟。
    pave(3375,2778,3385,2779,"gravel")
    pave(3384,2780,3385,2831,"gravel")
    b.fill(3383,68,2832,3385,68,2833,"andesite")
    b.fill(3383,69,2832,3385,69,2832,"stone_brick_stairs[facing=south]")
    b.fill(3383,69,2833,3385,69,2833,"andesite")
    b.fill(3383,70,2833,3385,70,2833,"stone_brick_stairs[facing=south]")
    dock(b,903,976)
def _opera_west_landing(b):
    # 资料3文件页162图93绘西桥止在穿堂外。桥位随东院旧路，
    # 以西檐柱外两格作转身处，不把桥座、栏端和河槽继续伸进东院。
    x,z=P(903,905)
    b.water(x+5,z-4,x+16,z+4)
    # 西肩撤去深砖后，仍按旧岸线保留两侧水面。
    for v in (z-5,z+5):
        b.water(x+2,v,x+3,v)
    b.land(x-1,z-4,x+1,z+4)
    for i in range(16):
        u=x+i
        y=69 if i else 68
        # 保留西肩，东端与翻口齐底。两侧岸土接石脚，不向下灌整排深柱。
        foot=66 if i<=4 else 67 if i<=7 else 68
        b.fill(u,foot,z-3,u,y-1,z+3,STONE)
        b.fill(u,y,z-3,u,y,z+3,PALE)
        for v in (z-3,z+3):
            if i in (0,6,12,15):
                b.fill(u,y+1 if i else foot,v,u,y+2,v,"chiseled_stone_bricks")
                b.set(u,y+3,v,"smooth_stone_slab")
            else:
                b.set(u,y+1,v,"andesite_wall")


def opera_west(b,turn_z):
    _opera_west_landing(b)
    x,z=P(908.5,904)
    t=Room(b,x,z,"s")
    house(b,908.5,904,19,9,3,None,f="e",roof="gable")
    # 西桥较穿堂轴偏南，南次间也留一扇开口。室内保留柱线与横梁，
    # 东侧明间出院，东西两边各有一条顺檐通道。
    t.fill(-4,70,4,-4,74,6,"air")
    t.fill(-4,75,4,-4,75,6,INK)
    t.fill(-4,70,7,-4,74,7,RED)
    t.fill(-4,74,4,-4,74,6,"dark_oak_slab[type=top]")
    t.fill(-4,70,8,-4,71,8,INK)
    t.fill(-5,69,2,-5,69,6,PALE)
    # 西桥偏南，西口原临水并排的五格踏步改为沿檐平接。
    # 檐外一格悬挑，翻口朝岸。北折入明间后，东阶接院内横路。
    t.fill(-5,68,-10,-5,68,10,STONE)
    t.fill(-5,66,-3,-5,67,9,STONE)
    t.put(-5,67,10,STONE)
    t.fill(-6,68,-2,-6,68,7,"stone_brick_stairs[facing=east,half=top]")
    t.fill(-6,69,-2,-6,69,7,PALE)
    for j in range(-2,3):
        t.fill(7,68,j,13,68,j,STONE if abs(j)==2 else "andesite")
    t.fill(5,69,-2,5,69,2,PALE)
    t.fill(6,69,-2,6,69,2,"stone_brick_stairs[facing=west]")
    for j in (-3,3):
        t.fill(-4,75,j,4,75,j,"dark_oak_log[axis=x]")
        for i,face in ((-4,"west"),(4,"east")):
            t.put(i,70,j,PALE)
            t.fill(i,71,j,i,74,j,RED)
            t.put(3*i//4,74,j,f"dark_oak_stairs[half=top,facing={face}]")
    for i in (-2,2):
        t.fill(i,76,-9,i,76,9,"dark_oak_log[axis=z]")
    # 南北山面设上下枋。北出看戏殿，南侧由两道口分别通向扮戏房和亭。
    for j,a,c in ((-9,-1,1),(9,-2,0),(9,2,3)):
        t.fill(a,70,j,c,74,j,"air")
        t.fill(a,75,j,c,75,j,INK)
        for i in (a-1,c+1):
            t.fill(i,70,j,i,74,j,RED)
    # 图94西穿堂北山与回廊连续，折角的西侧另隔小间，西边收一短口。
    # 图旁手注未确释，不设房名或供具。依岸线压窄该间，檐端停在岸内。
    t.fill(-2,69,-11,2,69,-10,STONE)
    t.fill(-1,69,-9,1,69,-9,"dark_oak_log[axis=x]")
    for i in (-2,2):
        t.fill(i,74,-12,i,74,-9,"dark_oak_log[axis=z]")
        t.put(i,70,-9,PALE)
    for j in (-11,-10):
        t.fill(-2,75,j,2,75,j,"deepslate_tiles")
        for i in (-1,1):
            t.put(i*3,75,j,"deepslate_tile_slab")
            t.put(i,76,j,"deepslate_tile_slab")
        t.put(0,76,j,RIM)
    # 西侧水口窄，借廊柱作西壁。东隔用贴边木扇，留中路与旧桥过门。
    t.fill(-2,69,-14,-1,69,-10,WOOD)
    t.fill(-2,70,-14,-1,73,-14,"white_terracotta")
    t.fill(-1,70,-13,-1,73,-10,"spruce_trapdoor[open=true,facing=west]")
    t.fill(-2,70,-14,-2,73,-14,RED)
    t.put(-2,70,-14,PALE)
    t.fill(-2,70,-13,-2,73,-13,"white_terracotta")
    t.fill(-2,71,-13,-2,72,-13,"birch_fence")
    t.fill(-2,70,-11,-2,73,-10,"air")
    t.fill(-2,74,-14,-1,74,-10,"dark_oak_log[axis=z]")
    t.fill(-2,73,-11,-2,73,-10,"dark_oak_log[axis=z]")
    t.fill(-2,69,-11,-2,69,-10,"dark_oak_log[axis=z]")
    t.fill(-1,70,-9,-1,74,-9,INK)
    t.fill(-1,72,-9,-1,73,-9,"birch_fence")

    # 东廊折向后台，西廊贴水。图上更西一折落在今水口，止于小亭。
    t.fill(-2,68,10,2,68,28,STONE)
    t.fill(-2,67,25,2,67,28,STONE)
    t.fill(2,69,10,7,69,12,PALE)
    gallery(b,x+6,69,z+11,x+6,turn_z)
    gallery(b,x,69,z+11,x,z+28)
    t.fill(-2,69,10,2,69,10,PALE)
    t.fill(-2,70,12,-2,70,27,"mangrove_fence")
    for j in (11,17,22,28):
        t.put(-2,70,j,PALE)
    t.fill(3,70,10,4,73,11,"air")
    t.fill(4,70,12,4,73,12,RED)
    t.put(4,70,12,PALE)
    t.put(4,74,12,GREEN)
    t.fill(2,74,11,6,74,11,"dark_oak_log[axis=x]")
    t.fill(2,75,10,5,75,12,"deepslate_tile_slab")
    # 样086-4南小屋与图93西廊相校。方亭按《昔日的夏宫》173、174
    # 暂拟为云溪亭，稍移向干岸，檐下不挂未经图档证实的额。
    x,z=P(909.25,912.25)
    t=Room(b,x,z,"s")
    t.fill(-5,67,-5,5,68,5,STONE)
    t.fill(-5,68,-5,-5,68,5,"polished_andesite")
    pavilion(b,x,69,z,9,sides=4,h=8)
    t.fill(-4,69,-6,1,69,-5,PALE)
    t.fill(-4,68,-6,1,68,-6,STONE)
    t.fill(-4,67,-6,1,67,-6,STONE)
    t.fill(-1,67,6,1,68,6,STONE)
    t.fill(-1,67,7,1,67,7,STONE)
    t.fill(-1,68,7,1,68,7,"stone_brick_stairs[facing=north]")
    # 沿水低坐槛、东西两侧均能凭栏，北口接曲廊。
    for i,face in ((-1,"west"),(1,"east")):
        for j in range(-2,3):
            t.put(i*3,70,j,f"spruce_stairs[facing={face}]")
        t.fill(i*2,70,4,i*3,70,4,"mangrove_fence")
        for j,side in ((-1,"north"),(1,"south")):
            t.put(3*i,75,4*j,f"dark_oak_stairs[half=top,facing={face}]")
            t.put(4*i,75,3*j,f"dark_oak_stairs[half=top,facing={side}]")
            t.fill(i*2,76,j,2*i,76,j*2,GREEN)
            t.fill(i,76,2*j,i*2,76,2*j,GREEN)
            t.put(i,76,j,"chiseled_sandstone")
    t.fill(2,70,-4,3,70,-4,"mangrove_fence")
    _yunxi_returns(b)


def yinyue_landings169(A,low,ox=0,oz=0):
    """印月桥。南北两踏随旧券、旧路收边。桥位据图，端柱转折和券肩半石为推拟。"""
    from blockstates import sid
    edits={}
    def put(x,y,z,after,was="air"):
        p=(x,y,z)
        assert p not in edits,p
        edits[p]=(sid(was),sid(after))

    turf="grass_block[snowy=false]"
    rail="andesite_wall[north=low,south=low,up=false]"
    for end,d in ((2498,1),(2546,-1)):
        # 不挪端柱。第一踏上压一块整石，第二踏的半截游离栏头改为连栏。
        short="andesite_wall["+("south" if d>0 else "north")+"=low,up=true]"
        for side in (-1,1):
            x=3304+side*3
            put(x,70,end+d,"smooth_stone",rail)
            put(x,71,end+d,"smooth_stone")
            put(x,71,end+2*d,rail,short)
            # 端柱下石脚随路外撇一级，南头保留直行土径与西折檐步。
            for u in (x,x-side,x+side):
                if d>0 and u>=3306:continue
                put(u,68,end-d,"stone_bricks" if u==x else "andesite",turf)
            if d<0 or side<0:put(x+side,68,end,"andesite",turf)

            # 在原券外沿的升高处收薄半石，芯部保持原厚度，不降低任何一列净空。
            for y,k in ((67,7),(68,11),(68,12)):
                put(x,y,end+d*k,"stone_brick_slab[type=top]","stone_bricks")
            # 券脚侧面与岸坡搭接，石肩外一条半级踏面。水边仍止于原旱格。
            u=x+side
            for y in (65,66,67):
                put(u,y,end+4*d,"andesite" if y==67 else "stone_bricks",turf if y==67 else "dirt")
            put(u,68,end+4*d,"andesite_slab")
            put(u,68,end+3*d,"andesite",turf)
            put(u,67,end+3*d,"tuff","dirt")
        # 岸内原为土芯。两排既有石拱脚各沉到水面那一层，与土基实接。
        for x in range(3301,3308):put(x,65,end+4*d,"stone_bricks","dirt")

    # 惠圃南墙外下一级沿池，绕过岸脊，两侧各用半石过渡，不切低原脊。
    for x in (3330,3332):
        put(x,67,2501,"tuff",turf)
        put(x,68,2501,"andesite_slab")
    pending=[]
    for (x,y,z),(prior,value) in edits.items():
        p=(z-oz,y-low,x-ox)
        if A[p]==value:continue
        if A[p]!=prior:raise ValueError(("印月桥",x,y,z,int(A[p]),prior))
        pending.append((p,value))
    for p,value in pending:A[p]=value
    return len(pending)


def _yunxi_returns(b):
    """588文件101–102绮春园总平面图、卷四图93。保留印月桥及南木桥原身。"""
    # 西汊房后折向印月桥。旧铺面、踏跺与抱厦不动，檐柱只沿两侧落下。
    def cover(x,z,u,v,left,right):
        n=abs(x-u)+abs(z-v)
        dx,dz=(u-x)//n,(v-z)//n
        span=max(1,round(n/5))
        posts={round(n*j/span) for j in range(span+1)}
        for i in range(n+1):
            a,c=x+dx*i,z+dz*i
            for j in range(-3,4):
                h,k=a+dz*j,c+dx*j
                if dx==0 and a==3301 and h>=3303:continue
                if abs(j)==2:
                    if i in posts and (left<=i<=right):
                        b.set(h,69,k,PALE)
                        b.fill(h,70,k,h,72,k,RED)
                    b.set(h,73,k,INK)
                if abs(j)<=2 and i in posts:
                    b.set(h,73,k,INK)
                if j==0:b.set(h,75,k,RIM)
                b.set(h,74,k,"deepslate_tile_slab" if abs(j)==3 else "deepslate_tiles")
    cover(3272,2550,3302,2550,1,28)
    cover(3301,2547,3301,2550,0,2)
    cover(3272,2550,3272,2571,1,20)
    cover(3267,2571,3272,2571,1,4)
    # 中间拐角两侧分别收柱，北面留印月桥下来的三格转身。
    for x,z in ((3270,2548),(3301,2552),(3274,2574)):
        b.set(x,69,z,PALE)
        b.fill(x,70,z,x,72,z,RED)
        b.set(x,73,z,INK)
        b.set(x,74,z,"deepslate_tiles")
    b.fill(3274,73,2572,3274,73,2574,INK)
    b.fill(3272,74,2572,3274,74,2574,"deepslate_tile_slab")
    # 北折角收檐。印月桥南向的旧岸路在檐口以东，净空留足三格。
    b.fill(3270,73,2548,3272,73,2548,INK)
    b.fill(3270,73,2548,3270,73,2550,INK)
    b.fill(3270,74,2548,3272,74,2550,"deepslate_tiles")
    for x,z in ((3272,2560),(3287,2550)):
        b.set(x,72,z,"lantern[hanging=true]")
    for a,c,u,v in ((3271,2549,3275,2551),(3271,2552,3273,2566)):
        for i in range(a,u+1):
            for k in range(c,v+1):
                if b.get(i,68,k) is None:b.set(i,68,k,"andesite")
    # 东汊由原方亭南阶引出，先西进上排，再南、西、南、西、南接下排。
    # 仅转译三格、三格及南短方框；功能与确名待考，不引栖云阁的层数。
    spine=[(3381,2507),(3381,2523),(3369,2523),(3369,2549),
           (3359,2549),(3359,2559),(3349,2559),(3349,2581),(3341,2581)]
    for (x,z),(u,v) in steps(spine):
        a,c=sorted((x,u))
        d,e=sorted((z,v))
        b.fill(a-2,67,d-2,c+2,68,e+2,STONE)
        b.fill(a-2,69,d-2,c+2,69,e+2,PALE)
        gallery(b,x,69,z,u,v,width=5)
    b.fill(3380,69,2505,3382,69,2505,"stone_brick_stairs[facing=south]")
    for x,z in ((3373,2535),(3353,2569)):
        # 贴水西侧有一窄纵格，东侧三格。内排保留中开口与槛窗。
        b.fill(x-4,67,z-9,x+4,68,z+9,STONE)
        hall(b,x,69,z,17,7,bays=3,h=7,base=1,style="garden",roof="gable",
             facing="w",overhang=1,interior=False)
        for u in (x-5,x+5):
            b.fill(u,67,z-1,u,68,z+1,STONE)
        b.fill(x-5,69,z-8,x-3,69,z+8,PALE)
        b.fill(x-5,70,z-8,x-3,73,z+8,"air")
        for v in (z-8,z-3,z+3,z+8):
            b.set(x-5,70,v,PALE)
            b.fill(x-5,71,v,x-5,73,v,RED)
            b.fill(x-2,70,v,x-2,75,v,RED)
            b.fill(x-5,74,v,x-2,74,v,INK)
            if abs(v-z)==8:
                b.fill(x-1,70,v,x+2,74,v,STONE)
        for v in range(z-7,z+8):
            if abs(v-z) in (0,1,3):continue
            b.set(x-2,70,v,WOOD)
            b.fill(x-2,71,v,x-2,73,v,"dark_oak_fence")
            b.set(x-2,74,v,INK)
        b.fill(x-2,74,z-1,x-2,74,z+1,GREEN)
        b.fill(x-5,75,z-8,x-5,75,z+8,INK)
        b.fill(x-6,76,z-8,x-5,76,z+8,"deepslate_tile_slab")
        b.fill(x-5,74,z-8,x-5,74,z+8,INK)
    # 东横屋与下端小方屋均不悬额。下端循原坡脚落至东西路北缘。
    hall(b,3382,68,2551,13,7,bays=3,h=6,base=1,style="service",roof="gable",
         facing="s",overhang=1,interior=False)
    b.fill(3337,67,2577,3345,68,2585,STONE)
    hall(b,3341,69,2581,7,7,bays=1,h=6,base=1,style="garden",roof="juan",
         facing="s",overhang=1,interior=False)
    b.fill(3340,69,2586,3342,69,2586,"stone_brick_stairs[facing=north]")
    # 纵格接入方屋东北角，不把短线再引向山外。
    b.fill(3340,69,2580,3349,69,2582,WOOD)
    b.fill(3340,70,2580,3349,73,2582,"air")
    b.fill(3344,74,2579,3344,74,2583,INK)
    for (x,z),(u,v) in steps(spine):
        a,c=sorted((x,u))
        d,e=sorted((z,v))
        b.fill(a,69,d,c,69,e,PALE)
        b.fill(a,70,d,c,72,e,"air")
    # 亭檐与廊头之间仅补低接檐，保留旧阶和东西穿行动线。
    for i in range(-3,4):
        x=3381+i
        b.fill(x,75,2504,x,75,2506,"deepslate_tile_slab" if abs(i)==3 else "deepslate_tiles")
        if abs(i)<=1:b.fill(x,76,2504,x,76,2506,RIM if i==0 else "deepslate_tile_slab")
        if abs(i)==2:b.fill(x,74,2504,x,74,2506,"dark_oak_log[axis=z]")
    b.fill(3379,74,2504,3383,74,2504,INK)
    # 檐下记路灯属游览处理。南折角不封格扇。
    for x,z in ((3369,2532),(3369,2538),(3349,2566),(3349,2572),(3341,2581)):
        b.set(x,73,z,"lantern[hanging=true]")
    # 588 朱图双折内侧绿晕，院藏图屈曲丘界。只起北部小山嘴，南坡仍入旧丘。
    # 三处偏心坡脚取高，不截两侧通道，不填岸。标高取游戏局部相对值。
    for i in range(3362,3381):
        for k in range(2559,2585):
            f=max(h-hypot((i-x)*a,(k-z)*c)
                  for x,z,h,a,c in ((3372,2567,4.4,.68,.54),
                                    (3370,2574,5.6,.58,.56),
                                    (3367,2579,3.8,.69,.63)))
            height=68+round(f+((i*11+k*17)%7-3)*.075)
            if height<69:continue
            b.fill(i,68,k,i,height-1,k,"dirt")
            b.set(i,height,k,"tuff" if height>70 and (i+k*3)%11<2 else "grass_block")
    # 新屋避树后山腹会变成净坡，沿卷首绿晕分布补两组疏木。树姿与品种为点景。
    for i,h,k,sway in ((3373,72,2567,1),(3367,72,2579,-1)):
        b.fill(i,h+1,k,i,h+5,k,"spruce_log")
        for dx,dz,dy,r in ((2*sway,1,5,2),(-2*sway,-1,6,2),(sway,-2,7,2),(0,0,8,2)):
            b.branch(i,h+dy-4,k,i+dx,h+dy,k+dz,"spruce_log")
            for a in range(-r-1,r+2):
                for c in range(-r,r+1):
                    if a*a+2*c*c>r*r+4:continue
                    for q in range(1,3 if a*a+c*c<4 else 2):
                        x,y,z=i+dx+a,h+dy+q,k+dz+c
                        if b.get(x,y,z) is None:b.set(x,y,z,"spruce_leaves[persistent=true]")
    # 单墙沿山脊之东南下，与既有路相遇处让出原路。长房背靠墙，九格系据
    # 588跨页图分线约读。南端随墙转向，不将浅色笔画解成又一进门楼。
    def fence(pts):
        for (x,z),(u,v) in steps(pts):
            b.fill(x,67,z,u,68,v,STONE)
            b.fill(x,69,z,u,71,v,"white_terracotta")
            b.fill(x,72,z,u,72,v,RIM)
            b.fill(x,73,z,u,73,v,"deepslate_tile_slab")
    fence([(3383,2523),(3386,2523),(3386,2528),(3388,2528),(3388,2534),
           (3390,2534),(3390,2542),(3391,2542),(3391,2559),(3392,2559),(3392,2586)])
    fence([(3392,2601),(3392,2608),(3394,2608),(3394,2615),(3396,2615),(3396,2616)])
    hall(b,3400,68,2638,45,7,bays=9,h=6,base=1,style="service",roof="gable",
         facing="e",overhang=1,interior=False)
    b.fill(3396,67,2616,3396,68,2660,STONE)
    b.fill(3396,69,2616,3396,72,2660,"white_terracotta")
    b.fill(3396,73,2616,3396,73,2660,INK)
    b.fill(3395,68,2636,3395,68,2640,STONE)
    fence([(3396,2661),(3396,2672),(3398,2672),(3398,2679),(3400,2679),(3400,2683)])


def _opera_rooms(t):
    """样088-9-1，卷四图95及表十。坐北朝南，东为正，明间面戏台。"""
    p,f=t.put,t.fill
    paper="white_stained_glass_pane"
    lattice="dark_oak_fence"
    panel="stripped_birch_wood"
    rib="dark_oak_log[axis=x]"
    # 正身柱线不移。拆去前、后内檐间的通用槛窗，按装修图重安。
    for v in (3,-4):
        f(-15,71,v,15,77,v,"air")
    for a in (-10,10):
        f(a,76,0,a,77,0,"air")
    for col in (-16,-10,-4,4,10,16):
        for row in (-6,-4,3,6):
            p(col,71,row,PALE)
            f(col,72,row,col,78,row,RED)
            p(col,77,row,GREEN)
    for v in (-4,3):
        f(-15,78,v,15,78,v,rib)
    # 明间地皮至顶格一丈一尺一寸，约七格。周廊以西三间前廊及明间后廊敞开。
    f(-3,78,-3,3,78,2,"birch_planks")
    for j in (-3,0,2):
        f(-3,78,j,3,78,j,rib)
    f(-3,71,-6,3,77,-6,"air")
    f(-3,77,-6,3,77,-6,rib)
    for i in (-13,-7,0):
        w=3 if i==0 else 2
        f(i-w,71,6,i+w,76,6,"air")
        f(i-w,77,6,i+w,77,6,rib)

    def sash(mid,v,glass=False):
        # 支摘窗下设槛墙。正殿两片小玻璃仅嵌在西次、梢间朝台的窗心。
        for j in range(-2,3):
            a=mid+j
            f(a,71,v,a,72,v,STONE if j else WOOD)
            f(a,73,v,a,75,v,paper if j else WOOD)
            p(a,76,v,rib)
            p(a,77,v,lattice)
            if glass and abs(j)<=1:
                p(a,72,v,paper)
                if j==0:
                    p(a,73,v,"glass_pane")
                    p(a,74,v,lattice)
        p(mid,77,v,WOOD)

    for a in (-13,-7,7,13):
        sash(a,-6)
        sash(a,3 if a<0 else 6,a<0)
    # 西尽间和东尽间封入室内。保留西山后门，南廊东侧尽端立窗。
    for j in range(-3,3):
        f(-16,71,j,-16,72,j,STONE)
        f(-16,73,j,-16,75,j,WOOD if j in (-3,0,2) else paper)
        p(-16,76,j,INK)
        p(-16,77,j,lattice)
    f(-16,71,-5,-16,75,-5,"air")
    f(-16,76,-5,-16,78,-5,INK)
    f(16,71,4,16,72,5,STONE)
    f(16,73,4,16,75,5,paper)
    f(16,76,4,16,78,5,INK)
    f(4,71,4,4,72,5,STONE)
    f(4,73,4,4,75,5,paper)
    f(4,76,4,4,78,5,INK)
    # 明间左右整道隔断。前设天然罩，隔扇靠柱收起，保留正对台口的视线。
    for side in (-1,1):
        u=side*4
        f(u,71,-3,u,77,2,panel)
        f(u,71,-3,u,71,2,INK)
        for j in (-2,2):
            f(u,72,j,u,77,j,INK)
        f(u,76,-3,u,76,2,"dark_oak_log[axis=z]")
        f(side*3,71,3,side*3,76,3,INK)
        f(side*3,73,3,side*3,75,3,lattice)
        f(side*3,74,2,side*3,77,2,INK)
        p(side*2,75,2,"dark_oak_stairs[half=top,facing="+("west" if side<0 else "east")+"]")
        p(side*2,76,2,"chiseled_sandstone")
    f(-2,77,3,2,77,3,lattice)
    f(-3,77,2,3,77,2,GREEN)
    f(-1,76,2,1,76,2,"dark_oak_slab[type=top]")
    # 床后方窗，两端门式相应，西真东假。南口开关罩借两扇折回示意。
    f(-3,76,-4,3,77,-4,rib)
    f(-2,71,-4,2,72,-4,WOOD)
    f(-2,73,-4,2,75,-4,paper)
    for a in (-2,0,2):
        f(a,73,-4,a,75,-4,INK)
    f(3,71,-4,3,75,-4,"dark_oak_planks")
    f(3,72,-4,3,74,-4,"stripped_mangrove_wood")
    # 后廊西端留门，东端作假门，隔开梯下的窄间。
    f(4,71,-5,4,77,-5,INK)
    f(4,72,-5,4,74,-5,RED)
    p(3,73,-5,"polished_blackstone_button[face=wall,facing=west]")
    f(-1,71,-3,1,71,-2,INK)
    f(-1,72,-3,1,72,-3,"mangrove_slab")
    f(-1,72,-2,1,72,-2,"yellow_carpet")
    for a in (-2,2):
        f(a,71,-3,a,76,-3,INK)
        f(a,73,-2,a,75,-2,lattice)
        f(a,71,-2,a,72,-2,WOOD)
        p(a,76,-2,INK)
        p(a,75,-1,"dark_oak_slab[type=top]")
    f(-2,76,-1,2,76,-1,rib)
    f(-2,77,-1,2,77,-1,lattice)
    for a in (-3,3):
        p(a,77,0,INK)
        p(a,76,0,"lantern[hanging=true]")

    # 西次间须从北侧进入。后落地罩和飞罩、次梢间可折的隔扇、西端如意门。
    f(-15,76,-4,-5,77,-4,rib)
    for a in (-9,-5):
        f(a,71,-4,a,75,-4,INK)
        p(a+(-1 if a==-5 else 1),75,-4,lattice)
    for a in (-15,-13,-11):
        p(a,75,-4,"dark_oak_slab[type=top]")
    for a in (-10,10):
        for j in (-2,2):
            f(a,71,j,a,75,j,INK)
            f(a,73,j,a,74,j,lattice)
        f(a,76,-2,a,76,2,"dark_oak_log[axis=z]")
    for j in (-3,2):
        f(-14,71,j,-14,77,j,INK)
        k=j+(1 if j<0 else -1)
        f(-14,71,k,-14,71,k,WOOD)
        f(-14,74,k,-14,75,k,WOOD)
        p(-14,76,k,"chiseled_sandstone")
    f(-14,76,-1,-14,76,0,INK)
    f(-14,77,-2,-14,77,1,lattice)
    # 两窗下长床和后廊飞罩床。床宽、软屉颜色取示意。
    for u,w in ((-9,-5),(-13,-11)):
        f(u,71,1,w,71,2,INK)
        f(u,72,2,w,72,2,"cyan_carpet")
        for a in (u,w):
            p(a,72,1,"spruce_slab")
    f(-13,71,-5,-11,71,-5,INK)
    f(-13,72,-5,-11,72,-5,"green_carpet")
    _opera_east(t)


def _opera_east(t):
    """东次、东梢间封前廊，二层只取两间；北梯从东尽间后门进。"""
    p,f=t.put,t.fill
    rib="dark_oak_log[axis=x]"
    # 按东山南真门、北假门、中表盘次序。过门横廊转入梢间瓶形罩。
    f(15,70,-1,20,70,2,WOOD)
    f(16,71,-3,16,78,2,"stripped_birch_wood")
    f(16,71,-3,16,75,-3,INK)
    f(16,72,-3,16,74,-3,RED)
    f(16,71,1,20,74,2,"air")
    f(16,75,1,16,76,2,INK)
    # 图只标表盘。表壳与固定指针均为小尺度示意。
    f(16,72,-2,16,76,0,INK)
    f(16,73,-2,16,75,0,"smooth_sandstone")
    for j,h in ((-1,74),(-1,75),(0,74)):
        p(16,h,j,"polished_blackstone")
    f(14,71,-3,14,76,4,"birch_planks")
    for h,rad in ((71,1),(72,2),(73,2),(74,1),(75,0)):
        f(14,h,-rad,14,h,rad,"air")
        for side in (-1,1):
            p(14,h,side*(rad+1),INK)
    p(14,76,0,INK)
    # 次间后侧圆光罩，梢间后床与板墙并排。东次间方窗西旁门通梯下，东旁作假门。
    f(5,71,-2,9,75,-2,WOOD)
    for h,rad in ((71,0),(72,1),(73,1),(74,0)):
        f(7-rad,h,-2,7+rad,h,-2,"air")
        for side in (-1,1):
            p(7+side*(rad+1),h,-2,INK)
    p(7,75,-2,INK)
    f(5,71,-4,9,75,-4,INK)
    f(6,72,-4,8,74,-4,"white_stained_glass_pane")
    f(9,72,-4,9,74,-4,RED)
    f(5,71,-4,5,74,-4,"air")
    f(7,72,-4,7,74,-4,WOOD)
    f(11,71,-4,14,75,-4,"stripped_spruce_wood")
    f(11,71,-3,13,71,-3,INK)
    f(11,72,-3,13,72,-3,"blue_carpet")
    f(11,75,-2,13,75,-2,rib)
    # 东次间前廊内外并列高、矮床。东梢间自落地罩侧边通前廊。
    for j in (1,3):
        f(5,75,j,9,75,j,rib)
        for a in (5,9):
            f(a,71,j,a,74,j,INK)
            p(a+(1 if a==5 else -1),74,j,"dark_oak_slab[type=top]")
    f(5,71,2,8,71,2,"spruce_slab")
    f(6,71,4,9,71,5,INK)
    f(6,72,5,9,72,5,"orange_carpet")
    f(11,71,4,13,71,5,WOOD)
    f(11,72,5,13,72,5,"cyan_carpet")
    f(11,75,3,13,75,3,rib)
    for a in (11,13):
        f(a,71,3,a,74,3,INK)
    f(14,75,3,15,75,3,rib)
    f(15,71,-4,15,75,-4,"air")
    f(15,76,-4,15,77,-4,INK)
    # 六步暗梯向西，经梯口左折。仙楼降一格，上留两格行走净空，不开穿明间。
    f(5,76,-4,14,76,3,WOOD)
    for a in (5,14):
        f(a,77,-4,a,77,3,"dark_oak_fence")
    f(5,77,3,14,77,3,"dark_oak_fence")
    f(9,77,-4,13,77,-4,"dark_oak_fence")
    for i in range(6):
        u=13-i
        p(u,71+i,-5,"spruce_stairs[facing=west]")
        if i:
            p(u,70+i,-5,"dark_oak_stairs[facing=east,half=top]")
    f(6,76,-5,7,76,-5,WOOD)
    p(6,77,-5,"dark_oak_fence")
    f(7,77,-4,8,78,-4,"air")
    p(12,77,2,"lantern")
    p(8,75,0,"lantern[hanging=true]")
    p(15,76,-5,"dark_oak_log[axis=z]")
    p(15,75,-5,"lantern[hanging=true]")


def _opera_watch(b):
    """从看戏殿东山入套殿，穿明间东缝南侧门。右转出廊，沿折廊入吟玉轩北山。"""
    gallery(b,3453,69,2445,3469,2445)
    gallery(b,3469,69,2445,3469,2453)
    house(b,925.5,898,15,11,3,None,base=2,h=8,roof="gable")
    house(b,931,904,21,11,3,None,f="w",base=2,porch=True)
    _opera_rooms(Room(b,*P(919,898),"s"))
    beam="dark_oak_log[axis=x]"
    tie="dark_oak_log[axis=z]"
    # 图94套殿。东山真门通正殿，明间南口仍出前廊。去吟玉轩另取东缝南口。
    t=Room(b,3446,2440,"s")
    f,p=t.fill,t.put
    f(-8,71,1,-7,74,2,"air")
    f(-8,70,1,-6,70,2,WOOD)
    f(-7,75,1,-7,75,2,tie)
    f(-6,70,1,1,70,2,WOOD)
    for i in (-2,2):
        f(i,71,-4,i,75,-4,RED)
        f(i,76,-4,i,76,3,tie)
        f(i,71,-3,i,75,-2,"birch_fence")
        f(i,71,3,i,75,3,INK)
    f(-1,71,3,1,75,3,"air")
    f(-1,76,3,1,76,3,beam)
    f(0,70,4,6,70,6,WOOD)
    f(3,71,4,7,74,5,"air")
    f(7,70,4,7,70,5,PALE)
    f(8,70,4,8,70,5,"stone_brick_stairs[facing=west]")
    f(7,75,3,7,75,6,tie)
    f(8,69,4,9,69,5,STONE)
    # 样093-19，东缝南口与明间南檐分开。由东缝入窄间再右转，
    # 正对折廊。北面原套用的穿堂口收为窗，东山与套殿间封成过门。
    f(3,70,1,5,70,3,WOOD)
    f(4,70,3,5,70,3,beam)
    f(4,71,3,5,74,3,"air")
    f(4,75,3,5,75,3,beam)
    f(6,71,3,6,72,3,WOOD)
    f(6,73,3,6,74,3,"white_stained_glass_pane")
    p(6,75,3,INK)
    f(3,75,-3,3,75,3,tie)
    f(3,71,0,3,74,0,INK)
    f(3,71,-2,3,74,-2,INK)
    f(3,72,-2,3,74,-2,"birch_fence")
    f(4,71,0,6,71,0,WOOD)
    f(4,72,0,6,74,0,"birch_fence")
    f(4,75,0,6,75,0,beam)
    f(4,75,-3,6,75,-3,beam)
    # 北檐无门，撤去通用正房带出的正中后踏跺，檐下石边不外挑。
    f(-3,69,-8,3,70,-7,"air")
    for a in range(-2,3):
        p(a,71,-5,STONE)
        p(a,72,-5,WOOD)
        f(a,73,-5,a,75,-5,"white_stained_glass_pane" if a else INK)
    # 衔接带两边收口。过门两端嵌平木槛，不把夹缝敞作另一条南北穿行路。
    for j in (0,3):
        f(-9,71,j,-8,75,j,INK)
        f(-9,72,j,-8,74,j,"white_stained_glass_pane")
    f(-9,76,0,-8,76,3,beam)
    for a in (-10,-7,3):
        f(a,70,1,a,70,2,tie)
        f(a,75,1,a,75,2,tie)
    # 东头狭间借低案收物，西边开口留给正殿与转廊之间的路。
    f(5,71,-3,5,71,-1,"dark_oak_slab[type=top]")
    p(5,72,-3,"lantern")
    f(3,71,-3,3,74,-3,INK)
    f(3,74,-2,3,74,0,tie)
    f(3,71,1,3,74,2,"air")
    f(-5,71,-3,-3,71,-3,WOOD)
    p(-4,72,-3,"barrel")
    # 吟玉轩原北口误通西檐之外。按北山靠东的两扇板门开口直入北室。
    t=Room(b,3468,2464,"s")
    f,p=t.fill,t.put
    f(0,69,-12,2,69,-12,STONE)
    f(1,70,-12,2,70,-12,"stone_brick_stairs[facing=south]")
    f(1,70,-11,2,70,-10,WOOD)
    f(1,71,-11,2,74,-10,"air")
    for i in (0,3):
        f(i,71,-10,i,75,-10,INK)
        p(i,71,-10,PALE)
        f(i,71,-11,i,74,-11,"stripped_mangrove_wood")
        p(i,73,-11,"polished_blackstone_button[face=wall,facing=north]")
    f(0,75,-10,3,75,-10,beam)
    # 北、南两次间内有纵隔，靠窗留一带。次间与明间交界收短，靠东留路。
    for side in (-1,1):
        j=4*side
        f(-3,71,j,0,75,j,"stripped_birch_wood")
        f(-3,71,j,0,71,j,INK)
        f(-3,74,j,0,74,j,"birch_fence")
        f(-3,75,j,3,75,j,beam)
        for i in (-3,0,3):
            f(i,71,j,i,75,j,RED)
        c=7*side
        for a in (5,9):
            f(-1,71,a*side,-1,75,a*side,INK)
        f(-1,75,5*side,-1,75,9*side,tie)
        f(-2,71,c-1,-2,71,c+1,"spruce_slab")
        f(2,71,c,2,71,c+1,"dark_oak_slab[type=top]")
        p(2,72,c,"lantern")
        # 两次间共四块玻璃。窗心临坐处仅开小片，不做整面通透窗。
        # 北间斜望戏台，避西檐柱。两小片靠北并置，南间分置。
        for a in ((c-1,c) if side<0 else (c-1,c+1)):
            p(-3,73,a,"glass_pane")
            p(-3,74,a,"birch_fence")
        f(-4,76,c-2,-4,76,c+2,tie)
        p(-4,75,c,"lantern[hanging=true]")
    # 中室门扇向两端收，贯通原檐下踏跺。夹槛沿东西两侧分设。
    for i in (-2,2):
        f(i,76,-3,i,76,3,tie)
        for j in (-3,3):
            f(i,71,j,i,75,j,INK)
            f(i,72,j,i,74,j,"dark_oak_fence")
    f(-1,71,10,1,75,10,"air")
    f(-1,76,10,1,76,10,beam)
    f(-1,70,11,1,70,11,"stone_brick_stairs[facing=north]")


def _opera_platform(b,x,z):
    """卷四图94。一层，台面向北。匾随台口走，不凿井或地室。"""
    t=Room(b,x,z,"s")
    f,p=t.fill,t.put
    beam="dark_oak_log[axis=x]"
    tie="dark_oak_log[axis=z]"
    # 图94外框完整，内抹四隅。试将方线落实在石座，台板仍四角各退三格。
    # 南角石帮上接后台横廊，不在北面向观众另开踏跺。
    f(-7,69,-7,7,70,7,STONE)
    for j in range(-7,8):
        w=min(7,11-abs(j))
        if w<7:
            for side in (-1,1):
                f(side*w,70,j,side*7,70,j,PALE)
        f(-w,71,j,w,71,j,"stripped_spruce_log[axis=x]")
        for d in (-1,1):
            p(d*w,70,j,PALE)
            p(d*w,71,j,tie if w==7 else INK)
    f(-4,70,-7,4,70,-7,PALE)
    f(-4,71,-7,4,71,-7,beam)
    for side in (-1,1):
        p(7*side,69,-7,"polished_andesite")
    # 图94台旁亦贴四块签，但无相应窗线。页163将四块分给吟玉轩两次间。
    # 留台侧矮槛及上枋，观演处原有的六片小窗不动。
    for side in (-1,1):
        u=side*6
        for j in (-5,4):
            p(u,72,j,PALE)
            f(u,73,j,u,80,j,RED)
            f(u,78,j-1,u,78,j+1,INK)
            f(u-1,79,j,u+1,79,j,GREEN)
        f(u,72,-4,u,72,3,INK)
        f(u,73,-4,u,76,3,"air")
        # 上部收格。角牙贴柱，不在东侧朝吟玉轩的视线中落柱。
        p(u,76,-4,"dark_oak_stairs[half=top,facing=north]")
        p(u,76,3,"dark_oak_stairs[half=top,facing=south]")
        f(u,77,-4,u,77,3,tie)
        f(u,78,-3,u,78,2,"birch_fence")
        f(u,79,-5,u,80,4,GREEN)
        for j in (-4,4):
            f(6*side,80,j,8*side,80,j,beam)
        # 挑口抹角，不落中柱。台前梁下灯让正中题额和东西两翼视线。
        f(4*side,80,-8,4*side,80,-5,tie)
        p(5*side,78,-5,"dark_oak_stairs[facing="+("west"if side>0 else "east")+",half=top]")
        p(4*side,78,-5,"chiseled_sandstone")
        p(4*side,77,-5,"lantern[hanging=true]")
    for j in (-5,4):
        f(-7,80,j,7,80,j,GREEN)
        f(-5,79,j,5,79,j,beam)
    # 台后中设帷，两旁留路。图不标哪边上场，不添门额或机械。
    f(-3,72,4,3,78,4,"red_wool")
    for u in (-3,3):
        f(u,72,4,u,78,4,INK)
        f(u,73,3,u,77,3,"red_terracotta")
    f(-2,77,3,2,77,3,"yellow_terracotta")
    f(-2,73,3,2,73,3,"red_terracotta")
    for u in (-5,5):
        f(u-1,77,4,u+1,77,4,beam)
        f(u-1,78,4,u+1,78,4,"birch_fence")
        f(u,78,5,u,78,9,tie)
    f(-6,77,8,6,77,8,beam)
    # 单檐攒顶取近人复原画的低轮廓。压角和递进抹梁为方块转译。
    for a in range(-9,10):
        for j in range(-9,10):
            k=9-max(abs(a),abs(j))
            y=81+k//2
            hip=abs(a)==abs(j)
            if k and k%2==0:
                p(a,y-1,j,tie if abs(a)>abs(j) else beam)
            if hip and k==0:
                p(a,y,j,RIM)
                p(a,y+1,j,"deepslate_tile_slab")
            else:
                p(a,y,j,(RIM if hip else "deepslate_tiles") if k%2 or hip else "deepslate_tile_slab")
    p(0,86,0,"polished_deepslate_slab")
    lintel(b,x,80,z-5,"慶樂昇平",north=True)


def _opera_preparation(b,x,z):
    # 图94扮戏房面阔五间。北沿有廊，两路在西、东山接入。
    # 台和扮戏房脚面72，东西转廊脚面70，两级短梯补在各侧接头。
    t=Room(b,x,z,"s")
    f,p=t.fill,t.put
    beam="dark_oak_log[axis=x]"
    tie="dark_oak_log[axis=z]"
    f(-16,69,5,16,70,8,STONE)
    # 后两抹角用原台板收边，转廊的板面分别齐接，不吞去两条斜线。
    f(-16,71,8,16,71,8,WOOD)
    for j in (5,6,7):
        for d in (-1,1):
            f((12-j)*d,71,j,16*d,71,j,WOOD)
    for side,facing in ((-1,"east"),(1,"west")):
        # 廊身与台口后部在檐下分流。次间与后台有门，扮戏房南面保留原出入口。
        f(16*side,69,5,12*side,69,7,STONE)
        f(16*side,70,5,12*side,71,7,"air")
        f(11*side,70,5,11*side,70,7,"stone_brick_stairs[facing="+facing+"]")
        f(11*side,71,5,11*side,71,7,"air")
        f(10*side,71,5,10*side,71,7,"stone_brick_stairs[facing="+facing+"]")
        f(16*side,69,8,11*side,71,8,STONE)
        f(16*side,70,4,10*side,70,4,PALE)
        f(16*side,71,4,10*side,71,4,"mangrove_fence")
        f(9*side,69,4,7*side,71,4,INK)
        f(9*side,72,4,7*side,76,4,"stripped_spruce_wood")
        # 廊头第一道枋由两侧柱直承，取消梯上突出的两枚低托。
        f(12*side,73,5,12*side,73,7,"air")
        f(12*side,74,4,9*side,74,4,beam)
        f(9*side,77,4,6*side,77,4,beam)
        for j in (4,8):
            f(12*side,70,j,12*side,73,j,RED)
            p(12*side,70,j,PALE)
            f(9*side,72,j,9*side,76,j,RED)
        for i in range(8,13):
            h=75+max(0,11-i)
            f(i*side,h,4,i*side,h,8,tie)
            for j in range(3,10):
                k=3-abs(6-j)
                p(i*side,h+1+k//2,j,"deepslate_tiles" if k%2 else "deepslate_tile_slab")
                if k==2:
                    p(i*side,h+1,j,tie)
        # 侧间门通东西备场路，帷后可换边。台口和备场之间没有观众席。
        for i in (side*4,side*10,side*16):
            f(i,72,9,i,77,9,RED)
        f(5*side,72,9,9*side,76,9,"air")
        f(5*side,77,9,9*side,77,9,beam)
        f(5*side,72,11,8*side,76,11,"air")
        for i in (4*side,9*side):
            f(i,72,11,i,76,11,INK)
            f(i,76,8,i,76,11,tie)
        f(5*side,76,11,8*side,76,11,beam)
        # 次间入场，梢间备装搁箱。门路避开妆案，格局和物件均为使用推拟。
        u=10*side
        for j in (12,17):
            f(u,72,j,u,77,j,RED)
            f(u,72,j,u,72,j+1,INK)
            f(u,73,j,u,76,j+1,"birch_fence")
        f(u,77,12,u,77,18,tie)
        f(15*side,72,12,15*side,72,17,INK)
        f(15*side,73,12,15*side,73,14,"barrel")
        for i,c in enumerate(("red_wool","cyan_wool","yellow_terracotta")):
            p(15*side,73,15+i,c)
        for j in (12,16):
            p(14*side,72,j,"spruce_slab")
        f(15*side,74,12,15*side,74,17,"dark_oak_slab")
        f(side*9,72,12,side*9,72,13,"dark_oak_slab[type=top]")
        p(side*9,73,12,"lantern")
        p(side*8,72,12,"spruce_slab")
        for i in range(11,15):
            p(i*side,72,17,"dark_oak_slab[type=top]")
            p(i*side,72,18,"spruce_planks")
        f(13*side,73,18,13*side,74,18,"light_gray_stained_glass_pane")
        for i in (12,14):
            f(i*side,73,18,i*side,74,18,INK)
        p(11*side,73,17,"lantern")
        p(13*side,72,16,"spruce_slab")
        for j in (12,18):
            f(4*side,72,j,4*side,77,j,INK)
            f(4*side,73,j,4*side,75,j,"mangrove_fence")
        f(4*side,77,11,4*side,77,19,tie)
        p(6*side,76,9,"lantern[hanging=true]")
    # 明间敞开向台帷。两端帘片留中路，前廊三路可互通。
    for i in (-3,3):
        f(i,75,11,i,76,11,"red_wool")
    f(-3,77,11,3,77,11,beam)
    f(-3,77,9,3,77,9,beam)


def _opera_chamfers164(b,x,z):
    """样093-19。后两抹角各落在扮戏房明间的分缝。廊柱、枋与帷边做法推拟。"""
    t=Room(b,x,z,"s")
    beam="dark_oak_log[axis=x]"
    tie="dark_oak_log[axis=z]"
    # 方座以石收上沿，木台四角按图内斜线转折。南侧齐平接廊，不加临场台阶。
    for side in (-1,1):
        for j in range(4):
            a=(4+j)*side
            for s in (-1,1):
                v=s*(7-j)
                t.put(a,71,v,beam if j<2 else tie)
                # 斜线内侧一格接出板边，在方格内连成折尺，踏面高度不变。
                if j<3:
                    t.put(a,71,v-s,tie if j==2 else beam)
        # 后帷两侧各留原两格场口，短帷折向候场侧。旧横廊可在帷后换边。
        t.fill(side*3,72,5,side*3,76,5,"red_wool")
        t.put(side*3,77,5,INK)
        t.put(side*3,78,5,tie)
        # 移两根明间檐柱至斜端，原柱下净空。两道短进深枋搭到扮戏房正身。
        a=side*4
        t.fill(a,72,9,a,75,9,"air")
        t.put(a,77,9,beam)
        t.fill(a,71,7,a,71,11,tie)
        t.put(a,72,7,PALE)
        t.fill(a,73,7,a,76,7,RED)
        t.fill(a,76,8,a,76,11,tie)
        t.fill(a,78,7,a,78,9,tie)
        t.put(side*5,78,8,INK)
        t.put(side*5,78,9,"spruce_log[axis=x]")
        t.put(side*3,76,7,"dark_oak_stairs[half=top,facing="+("east" if side>0 else "west")+"]")
        t.put(side*5,76,7,"dark_oak_stairs[half=top,facing="+("west" if side>0 else "east")+"]")
        t.fill(6*side,77,7,9*side,77,7,beam)
        t.fill(7*side,77,8,8*side,77,8,beam)
    t.fill(-5,77,7,5,77,7,beam)
    # 明间前枋归线后旧枋下的一对短托移到柱头，避免双排压低。
    t.fill(-3,77,8,3,77,8,"air")
    for side in (-1,1):
        t.put(3*side,78,8,"air")


def opera_stairs173(A,low,ox=0,oz=0):
    """样093-19西穿堂和月台，样088-9-1北殿横梯。过梁和阶脚做法推拟。"""
    from blockstates import sid
    edits={}
    def put(x,y,z,after,was="air"):
        p=(x,y,z)
        assert p not in edits,p
        edits[p]=(sid(was),sid(after))

    bx="dark_oak_log[axis=x]"
    bz="dark_oak_log[axis=z]"
    # 东尽间北下口、梯下东次间与登仙楼转弯分高。上口收两格，不在西穿堂另开梯眼。
    for x in (3405,3406,3410,3434):
        put(x,76,2435,bz)
    for x in range(3425,3430):
        put(x,75,2436,bx,"dark_oak_planks")
    put(3425,74,2436,"spruce_slab[type=top]")
    for x in (3426,3429):
        put(x,79,2436,"stripped_spruce_log[axis=y]")
    for x in range(3426,3430):
        put(x,80,2436,bx)
    for x in (3427,3428):
        put(x,79,2436,"dark_oak_slab[type=top]")

    # 西纵屋东北廊角落在原有台明。保留北小间、两山原开口及北去西院的低廊。
    for yy,t in enumerate(("smooth_stone","stripped_mangrove_log","stripped_mangrove_log","dark_prismarine"),70):
        put(3380,yy,2446,t)
    for x,z in ((3377,2446),(3378,2450),(3379,2450)):
        put(x,74,z,bx)
    for z,xs in ((2455,(3378,3379)),(2473,(3376,3377,3378,3380,3381))):
        for x in xs:
            put(x,74,z,"dark_oak_slab[type=top]")

    # 月台东西各四道，原中三格均能走。两侧垂带下端用半级引至原端石，
    # 北道仍接旧码头石坪。仅换干阶下和下沿，无河床或水位写入。
    turf="grass_block[snowy=false]"
    for sign in (-1,1):
        for z in range(2425,2430):
            for k in range(11,15):
                put(3420+sign*k,68,z,"stone_bricks",turf)
            x=3420+sign*15
            put(x,68,z,"polished_andesite",turf)
            if z in (2425,2429):
                put(x,69,z,"smooth_stone_slab")
        put(3420+sign*4,68,2418,"smooth_stone",turf)
    for x in range(3416,3425):
        put(x,68,2419,"stone_bricks",turf)
    # 另两列短房已有三间、五间，各留山面门口。折廊走低一级，不占夹道。
    for x,z in ((3470,2437),(3480,2444)):
        for j in (-1,0,1):
            put(x,68,z+j,"stone_bricks",turf)
        put(x,73,z,"dark_oak_slab[type=top]")
    for x,z in ((3472,2437),(3477,2444)):
        put(x,73,z,bz)
    pending=[]
    for (x,y,z),(prior,value) in edits.items():
        p=(z-oz,y-low,x-ox)
        if A[p]==value:continue
        if A[p]!=prior:raise ValueError(("展诗应律横梯和月台",x,y,z,int(A[p]),prior))
        pending.append((p,value))
    for p,value in pending:A[p]=value
    return len(pending)


def _opera_landing(t):
    """图94月台与正殿三间相应。北向宽阶临埠，东西各有一道窄阶。"""
    f,p=t.fill,t.put
    # 台面压边与正身后檐台帮咬接。台心的高度、木埠两列桩及北阶轴线不移。
    f(-10,69,-19,10,69,-7,STONE)
    f(-10,70,-19,10,70,-7,PALE)
    f(-9,70,-18,9,70,-8,"polished_andesite")
    f(-3,70,-19,3,70,-7,PALE)
    f(-3,68,-23,3,68,-22,PALE)
    for k in (0,1):
        j=-20-k
        f(-4,69,j,4,70-k,j,STONE)
        f(-3,70-k,j,3,70-k,j,"stone_brick_stairs[facing=south]")
        for side in (-1,1):
            p(side*4,70-k,j,PALE)
    # 两侧踏线各四，以半格落差顺至院地，垂带宽度和石色拟定。
    for side in (-1,1):
        for k in range(4):
            a=side*(11+k)
            y=70-k//2
            f(a,69,-15,a,y,-11,STONE)
            f(a,y,-14,a,y,-12,"stone_brick_slab" if k%2 else STONE)
            for j in (-15,-11):
                p(a,y,j,PALE)
                if k%2==0:
                    p(a,y+1,j,"smooth_stone_slab")


def _opera_side_courts(b):
    # 样093-19、589全图及588展品3。套殿以东另三间，折而接五间。
    # 既有东套殿的东山在3453。两横屋分开落架，不把南侧旧三间算在内。
    house(b,929.5,896,17,11,3,None,style="garden",roof="gable",porch=True,h=7)
    house(b,937,898,25,11,5,None,style="garden",roof="gable",porch=True,h=8)
    minor(b,938,911,17,9,"store")
    # 五间北面中三间凸出。顺廊桥西口的旧标高做披檐，留出阶前横路。
    for x in (3486,3498):
        b.set(x,69,2430,PALE)
        b.fill(x,70,2430,x,73,2430,RED)
        b.fill(x,74,2430,x,74,2434,"dark_oak_log[axis=z]")
    b.fill(3486,74,2430,3498,74,2430,"dark_oak_log[axis=x]")
    b.fill(3486,68,2430,3498,68,2432,STONE)
    for z in (2431,2432):
        b.fill(3487,68,z,3497,68,z,"andesite")
    for j in range(5):
        y=75+j//2
        b.fill(3485,y-1,2429+j,3499,y-1,2429+j,INK)
        b.fill(3485,y,2429+j,3499,y,2429+j,"deepslate_tiles" if j%2 else "deepslate_tile_slab")
    # 两边山面向南檐廊开口，折接的短廊低一阶，正中留南北向夹道。
    gallery(b,3471,68,2437,3474,2437,width=3)
    gallery(b,3474,68,2437,3474,2444,width=3)
    gallery(b,3474,68,2444,3479,2444,width=3)
    for x,z,f in ((3470,2437,1),(3480,2444,-1)):
        b.fill(x,70,z,x,73,z,"air")
        b.set(x,74,z,INK)
        b.set(x,69,z,PALE)
        b.fill(x+f,70,z,x+f,72,z,"air")
        b.set(x+f,69,z,"stone_brick_stairs[facing="+("west" if f==1 else "east")+"]")
    # 图94西北弧墙口、吟玉轩南山小口及南排屋前折墙。门楣、瓦顶为概括。
    def run(*pts):
        for (x,z),(u,v) in steps(pts):
            wall(b,x,69,z,u,v,height=4)
    def wicket(x,z,cross):
        dx,dz=(1,0) if cross else (0,1)
        for j in range(-2,3):
            u,v=x+j*dx,z+j*dz
            b.set(u,68,v,PALE)
            if abs(j)==2:
                b.fill(u,69,v,u,71,v,INK)
                b.set(u,69,v,STONE)
            b.set(u,72,v,"dark_oak_log[axis="+("x" if cross else "z")+"]")
            b.set(u,73,v,"deepslate_tiles")
            for i in (-1,1):
                b.set(u+i*dz,73,v+i*dx,"deepslate_tile_slab")
    run((3404,2432),(3404,2431),(3397,2431),(3396,2432))
    run((3392,2432),(3389,2434),(3387,2439),(3387,2441))
    wicket(3394,2432,True)
    # 廊檐下用附柱接墙端。看戏殿西北隅只在台沿补上端，不压西阶。
    b.fill(3387,70,2442,3387,73,2442,RED)
    b.fill(3404,74,2432,3404,74,2434,"dark_oak_log[axis=z]")
    b.set(3404,73,2432,INK)
    # 弧墙外仍有湖岸。照图沿原旱肩压石，踏口近北门，层数与石材概括。
    for x,z in ((3391,2417),(3391,2418),(3392,2417),(3393,2417),(3395,2417),
                (3396,2417),(3397,2417),(3398,2417),(3399,2416),(3401,2416),
                (3402,2416),(3405,2416),(3390,2421),(3389,2423),(3389,2424),
                (3388,2426),(3387,2429)):
        b.set(x,65,z,"stone" if x%2 else "tuff")
        b.set(x,66,z,("andesite","mossy_cobblestone","tuff")[(x+z)%3])
    # 石脚沿原岸格落位。这里低于庭地，不能使构件投影自动抬高岸肩。
    for j,(x,u) in enumerate(((3399,3408),(3391,3406),(3391,3405),(3391,3404),
                              (3390,3396),(3390,3393),(3390,3393),(3389,3392),
                              (3389,3392),(3389,3392),(3388,3391),(3388,3391),
                              (3388,3391),(3387,3388))):
        b.land(x,2416+j,u,2416+j,66)
    for x,z,u,v,h in ((3409,2416,3415,2416,67),
                      (3413,2414,3413,2414,66),(3406,2415,3413,2415,66),
                      (3414,2415,3415,2415,67),(3410,2417,3414,2417,67),(3406,2418,3408,2418,67),
                      (3407,2417,3409,2417,67),(3405,2419,3405,2420,67),
                      (3397,2420,3404,2420,67),(3394,2421,3401,2422,67),
                      (3393,2423,3402,2423,67),(3393,2424,3399,2424,67),
                      (3393,2425,3396,2425,67),(3392,2426,3393,2428,67),
                      (3389,2429,3393,2429,67),(3387,2430,3392,2430,67)):
        b.land(x,z,u,v,h)
    for z in range(2418,2432):
        y=66 if z<=2420 else 67 if z<2426 else 68
        b.set(3394,y,z,"andesite")
        if z in (2421,2426):
            b.set(3394,y,z,"stone_brick_stairs[facing=south]")
    run((3473,2475),(3473,2477))
    run((3473,2481),(3473,2484),(3486,2484),(3486,2487),(3488,2487))
    run((3486,2484),(3494,2484))
    run((3498,2484),(3504,2484),(3504,2487))
    wicket(3473,2479,False)
    wicket(3496,2484,True)
    # 原斜路止于3476,2480。沿廊头下半阶过小门，向东通南屋前阶。
    b.fill(3471,68,2478,3497,68,2480,STONE)
    b.fill(3472,68,2479,3496,68,2479,"andesite")
    b.fill(3495,68,2481,3497,68,2485,STONE)
    b.fill(3496,68,2480,3496,68,2485,"andesite")
    b.fill(3471,69,2478,3471,69,2479,"stone_brick_stairs[facing=west]")


def _opera_pass126(b):
    """样093-19西穿堂双檐道，样088-9-1北殿两尽间。"""
    # 两道内线归入现有顺檐梁下。西南接桥，东南接扮戏房，两个豁口均留。
    # 图不详装修，沿用祖本三段槛窗，退至内柱之间。南窗让出过廊口。
    for edge,inside,z0,z1 in ((3374,3376,2456,2460),
                              (3382,3380,2456,2460),
                              (3382,3380,2468,2472)):
        b.fill(edge,70,z0,edge,74,z1,"air")
        for z,face in ((z0,"north"),(z1,"south")):
            b.set(edge,74,z,f"dark_oak_stairs[half=top,facing={face}]")
        last=2469 if z0==2468 else z1
        b.fill(inside,70,z0,inside,70,last,STONE)
        b.fill(inside,71,z0,inside,71,last,WOOD)
        b.fill(inside,72,z0,inside,73,last,"white_stained_glass_pane")
        b.fill(inside,74,z0,inside,74,last,"dark_oak_fence")
        if last==z1:
            b.fill(inside,71,z0+2,inside,74,z0+2,"stripped_dark_oak_log")
        b.fill(inside,75,z0,inside,75,last,"dark_oak_log[axis=z]")
    for x,z in ((3376,2461),(3376,2467),(3380,2461),(3380,2467),(3380,2470)):
        b.set(x,70,z,PALE)
        b.fill(x,71,z,x,74,z,RED)
    b.set(3380,75,2470,INK)
    # 阑额下两头各出短牙，明间通透，不添观戏座。
    for x in (3376,3380):
        for z,face in ((2462,"north"),(2466,"south")):
            b.set(x,75,z,f"dark_oak_stairs[half=top,facing={face}]")

    # 西北弧墙已有三格小口，墙里是北折廊。两侧按原地坪各接一级，
    # 不切墙、不动廊板。图未画阶数，按门宽及檐柱间隙推拟。
    for z,face,dz in ((2441,"south",-1),(2447,"north",1)):
        b.fill(3393,68,z,3395,68,z,STONE)
        b.fill(3393,69,z,3395,69,z,f"stone_brick_stairs[facing={face}]")
        b.fill(3393,68,z+dz,3395,68,z+dz,PALE)

    # 表十东尽间前金柱、西尽间后金柱各一飞罩。半格垂牙为示意。
    for x,z in ((3435,2443),(3405,2436)):
        b.set(x,75,z,"dark_oak_log[axis=x]")
        b.set(x,74,z,"dark_oak_slab[type=top]")
        for j,face in ((-1,"south"),(1,"north")):
            b.set(x,75,z+j,f"dark_oak_stairs[half=top,facing={face}]")
    # 后金柱东尽间真口通原梯，东缝后席支摘窗与其南的假门分开。
    b.set(3435,75,2436,"dark_oak_log[axis=x]")
    b.set(3435,74,2436,"spruce_slab[type=top]")
    b.set(3436,71,2435,WOOD)
    b.fill(3436,72,2435,3436,74,2435,"white_stained_glass_pane")
    b.set(3436,75,2435,"dark_oak_fence")
    b.set(3436,76,2435,"dark_oak_log[axis=z]")


def _opera_returns138(b):
    """样093-19 西穿堂北山、样088-9-1 西山后口与东梯。"""
    # 弧线从北殿西角连续收在穿堂北山。岸窄，借廊背两柱间收墙，
    # 过转角再向南折，留夹道给贴廊的小间。止于穿堂，不另立阁。
    for a,c in ((3379,3383),(3385,3386)):
        b.fill(a,70,2442,c,70,2442,STONE)
        b.fill(a,71,2442,c,73,2442,"white_terracotta")
    for a,z,u,v in ((3377,2442,3377,2443),(3376,2443,3376,2443),
                    (3375,2444,3375,2445),(3374,2445,3374,2453)):
        b.fill(a,68,z,u,69,v,STONE)
        b.fill(a,70,z,u,71,v,"white_terracotta")
        b.fill(a,72,z,u,72,v,"deepslate_tiles")
        b.fill(a,73,z,u,73,v,"deepslate_tile_slab")
    b.fill(3374,70,2454,3374,72,2454,"white_terracotta")
    b.set(3374,73,2454,"deepslate_tiles")
    b.set(3374,74,2454,"deepslate_tile_slab")
    b.fill(3374,73,2453,3374,73,2453,"deepslate_tiles")
    b.fill(3376,70,2444,3376,72,2444,RED)
    b.set(3376,70,2444,PALE)
    b.fill(3377,73,2442,3377,73,2443,"deepslate_tiles")
    # 仅锁回原水格，不用自动铺土挤窄西汊。
    b.water(3372,2443,3373,2452)
    b.water(3374,2441,3375,2442)
    b.water(3376,2440,3377,2440)
    # 岩线在墙外。只换岸上露面两层，水线以下不设满砌条基。
    for z in range(2445,2453):
        b.set(3374,66,z,"tuff" if z in (2446,2447,2450) else "stone")
        b.set(3374,67,z,"andesite" if z in (2445,2449,2450) else "tuff")
    # 西侧夹道。短框在小间西墙偏南，踏步数按既有廊高推拟。
    b.fill(3375,68,2446,3375,68,2453,"andesite")
    b.set(3375,69,2446,PALE)
    b.set(3375,69,2447,"stone_brick_stairs[facing=north]")
    b.set(3375,69,2453,"stone_brick_stairs[facing=south]")
    # 沿用小间西侧原窗、原柱和门槛，在檐下收边。
    b.fill(3375,74,2450,3375,74,2454,"dark_oak_log[axis=z]")

    # 图95西尽间后席西缝“门口”。整个台沿留给旧线，门外按两格高差分步。
    for z in (2434,2435,2436):
        b.set(3401,69,z,"stone_brick_stairs[facing=east]")
        b.set(3402,69,z,STONE)
        b.set(3402,70,z,"stone_brick_stairs[facing=east]")
    b.fill(3395,68,2435,3400,68,2436,"andesite")
    b.fill(3394,68,2433,3395,68,2439,"andesite")
    b.set(3404,75,2435,"dark_oak_log[axis=z]")
    b.set(3404,74,2435,"dark_oak_slab[type=top]")
    # 后席“飞罩床”与如意门相邻。补床两端的上罩，不动后沿去明间的真门。
    for x,face in ((3407,"west"),(3409,"east")):
        b.set(x,75,2435,"dark_oak_stairs[half=top,facing="+face+"]")
    b.fill(3407,76,2435,3409,76,2435,"dark_oak_log[axis=x]")
    b.set(3408,75,2435,"dark_oak_slab[type=top]")
    # 梯身、真假门、通高明间均不移。退让次梢间通道，移灯至东北栏上挑枋下。
    b.set(3430,78,2440,"air")
    b.fill(3434,79,2436,3434,79,2437,"dark_oak_log[axis=z]")
    b.set(3434,78,2437,"lantern[hanging=true]")


def _opera_fittings142(b):
    """图95、表十。补看戏殿梢尽分缝、两处嵌扇与东梢后床罩。"""
    # 侧廊入室，梢、尽之间各有一排柱。西面看戏窗仍在前金柱，
    # 东面到前檐，后檐两端皆有窄窗。保留西侧两片小玻璃。
    for x,z in ((3406,2434),(3434,2434),(3406,2443),(3434,2446)):
        b.set(x,71,z,PALE)
        b.fill(x,72,z,x,76,z,RED)
        b.set(x,77,z,GREEN)
        # 新分出的一格尽间窗。横档分上下扇，纸色及档高示意。
        end=x-1 if x<3420 else x+1
        b.set(end,72,z,WOOD)
        b.set(end,74,z,"dark_oak_log[axis=x]")
    # 西侧敞廊与内柱相对，西山后口仍敞。东侧两金柱收在旧板墙和瓶形罩边，
    # 留瓶肩原色，不穿楼板。东尽间后口 X3435 仍通楼梯。
    for z in (2436,2446):
        b.set(3406,71,z,PALE)
        b.fill(3406,72,z,3406,76,z,RED)
        b.set(3406,77,z,GREEN)
    for z in (2436,2443):
        b.set(3434,71,z,PALE)
        b.fill(3434,72 if z==2436 else 74,z,3434,75,z,RED)
    # 两张平面均有短分扇线。两边收扇，中留一格，开合、格心和裙板推拟。
    for x in (3410,3430):
        for z in (2439,2441):
            b.set(x,71,z,INK)
            b.set(x,72,z,"stripped_spruce_wood")
            b.fill(x,73,z,x,74,z,"mangrove_fence")
            b.set(x,75,z,INK)
        b.set(x,75,2440,"dark_oak_slab[type=top]")
    # 东梢间后金柱前为落地罩床。原有后板墙、床和罩枋，补两侧落地边与短牙。
    for x in (3431,3433):
        b.fill(x,71,2438,x,74,2438,"stripped_dark_oak_log")
        b.set(x,73,2438,"dark_oak_fence")
        b.set(x,74,2437,"dark_oak_stairs[half=top,facing=north]")
    b.set(3432,74,2438,"dark_oak_slab[type=top]")


def _opera_landing165(b):
    """样093-19北折廊与穿堂交接，样088-9-1东梯旁柱列。层高和枋头做法推拟。"""
    # 西穿堂两山收在柱顶。低廊单独接北山，不改小间和南面双口。
    b.fill(3376,75,2455,3380,75,2455,"dark_oak_log[axis=x]")
    b.fill(3376,74,2454,3380,74,2454,"dark_oak_log[axis=x]")
    b.fill(3375,75,2473,3381,75,2473,"dark_oak_log[axis=x]")
    # 梯井跨东次、梢间。原楼板与栏杆盖住了前后金柱的上截，接回梁底。
    for x in (3430,3434):
        for z in (2436,2443):
            b.set(x,76,z,RED)
            b.set(x,77,z,GREEN)
    # 明间东隔断到梁止。楼上贴墙处不再重列栏杆，楼梯口西端的栏拐回板壁。
    b.fill(3424,78,2437,3424,78,2442,"dark_oak_log[axis=z]")
    b.fill(3425,77,2437,3425,77,2442,"air")
    b.set(3426,77,2436,"dark_oak_fence")


def _opera_rear_bay171(b):
    """图94穿堂北折小间，图95后廊侧口与横梯。接头和门头高度随原柱拟。"""
    # 窄间西侧的短口与廊间隔扇分开。北壁的上枋转到东西向，
    # 北壁保留实心，西侧留原小窗。保持两格西口、两列穿堂过道和全部贴扇。
    b.set(3377,70,2450,STONE)
    b.set(3377,73,2450,INK)
    b.fill(3376,74,2450,3377,74,2450,"dark_oak_log[axis=x]")
    b.fill(3376,73,2453,3376,73,2454,"dark_oak_slab[type=top]")
    # 纵屋两列内线。以半格枋底续接明间两头的牙子，南端至两道廊口。
    for x in (3376,3380):
        b.fill(x,75,2463,x,75,2465,"dark_oak_slab[type=top]")
    b.fill(3376,75,2468,3376,75,2472,"dark_oak_slab[type=top]")
    b.fill(3380,75,2471,3380,75,2472,"dark_oak_slab[type=top]")
    # 北殿明间后廊两侧。西门口留净空，东假门不通梯下。
    # 柱缝在 X3416、3424。门扇在床两侧另有一对，不移动它们。
    for x in (3416,3424):
        b.set(x,75,2435,"dark_oak_log[axis=z]")
        b.set(x,76,2435,"dark_oak_planks")
        b.set(x,77,2435,"dark_oak_fence")
        b.set(x,78,2435,"dark_oak_log[axis=z]")
    b.set(3416,74,2435,"dark_oak_slab[type=top]")
    # 后席横梯的西端托在回身板下。托枋西收于假门柱，东接第六级底；
    # 末段护栏向西收一格对齐板端。六级实梯、南回栏和梯下通道不动。
    b.fill(3425,76,2435,3427,76,2435,"spruce_log[axis=x]")
    b.fill(3425,75,2435,3427,75,2435,"dark_oak_slab[type=top]")
    b.set(3425,77,2435,"dark_oak_fence")
    b.set(3426,77,2435,"air")


def opera(b):
    # 样 093-19 与 088-9-1。西穿堂，东吟玉轩，南戏台及扮戏房。
    land(b,910,896,939,912)
    land(b,916,893,927,896)
    path(b,(912,904),(931,904),w=5)
    path(b,(919,893),(919,911),w=7)
    house(b,919,898,33,13,5,None,style="garden",base=2,h=10)
    t=Room(b,*P(919,898),"s")
    _opera_landing(t)
    dock(b,919,892,"n")
    _opera_watch(b)
    walk(b,(908.5,901),(908.5,899),(915,899))
    # 西穿堂北折进看戏殿的敞廊，脚面由70接至71，不占西梢间窗线。
    b.fill(3403,70,2444,3403,70,2445,"stone_brick_stairs[facing=east]")
    # 样093-19按纵向列位复原。图95明间净口、图94两翼和台面各自校准，
    # 殿心至台心取34格。台、扮戏房及两侧短阶同移，西边另一支仍通原岸亭。
    hx,hz=P(919,898)
    x,z=hx,hz+34
    turn_z=z+6
    gallery(b,3384,69,turn_z,x-12,turn_z)
    gallery(b,3468,69,2476,3468,turn_z)
    gallery(b,3468,69,turn_z,x+12,turn_z)
    # 南门过廊头短阶，给两边同样的梁下净高。
    b.fill(3467,73,2476,3469,73,2476,"air")
    land(b,914,910,924,914)
    house(b,919,898+(z+14-hz)/4,33,11,5,None,f="n",style="study",base=3,roof="gable")
    _opera_platform(b,x,z)
    _opera_preparation(b,x,z)
    _opera_chamfers164(b,x,z)
    lintel(b,hx,77,hz+6,"展詩應律")
    _opera_side_courts(b)
    opera_west(b,turn_z)
    _opera_pass126(b)
    _opera_returns138(b)
    _opera_fittings142(b)
    _opera_landing165(b)
    _opera_rear_bay171(b)


def _fajie_hall(b,v,back):
    # 资料570文件页173下图、174。两殿皆五间硬山，明间前出阶。
    t=shrine(b,935,v,39,17,5,None,tile="yellow",roof="gable")
    lintel(b,t.x,78,t.z+8,"得大自在" if back else "法光無量")
    for end in (-1,1):
        # 弃通例的两副踏跺。前殿出后檐往次院，后殿北收在槛墙内。
        for k in (-1,1):
            t.fill(k*6,69,end*10,k*11,70,end*11,"air")
        if end<0 and back:
            t.fill(-4,69,-11,4,70,-10,"air")
            t.fill(-4,71,-6,4,71,-6,STONE)
            t.fill(-4,72,-6,4,78,-6,"red_terracotta")
            continue
        # 木裙、纸槅、上横披，明间两侧各收一扇，柱轴不动。
        j=5 if end>0 else -6
        for k in (-1,1):
            for lo,hi in ((6,11),(13,18)):
                a,c=k*lo,k*hi
                t.fill(a,72,j,c,73,j,"red_terracotta")
                t.fill(a,74,j,c,76,j,"white_stained_glass_pane")
                t.fill(a,77,j,c,77,j,"mangrove_planks")
                t.fill(a,78,j,c,78,j,"mangrove_fence")
                t.fill(a+2*k,72,j,a+2*k,76,j,"mangrove_planks")
            t.fill(k*4,71,j,k*4,77,j,RED)
            t.fill(k*3,71,j,k*3,73,j,"mangrove_planks")
            t.fill(k*3,74,j,k*3,76,j,"mangrove_fence")
            t.put(k*3,77,j,RED)
        t.fill(-2,77,j,2,77,j,RED)
        t.fill(-4,78,j,4,78,j,"mangrove_fence")
    # 前后殿均有供佛记述。各沿用原正中一席作示意，不列配祀、背龛或名签。
    t.figure(0,71,-3)
    t.fill(-3,71,0,3,71,0,INK)
    t.put(0,72,0,"flower_pot")
    for k in (-3,3):
        t.put(k,72,0,"red_candle[candles=3,lit=true]")


def _fajie_lodge(b,v,face):
    # 复原画中南房背面三段窗下皆有墙裙，令南北房相对，向天井各出一阶。
    t=house(b,945,v,19,11,3,None,f=face,tile="yellow",roof="gable",base=1)
    t.fill(-2,69,-7,2,69,-7,"air")
    for a,c in ((-8,-4),(-2,2),(4,8)):
        t.fill(a,70,-5,c,70,-5,STONE)
        t.fill(a,71,-5,c,71,-5,"red_terracotta")
        t.fill(a,72,-5,c,73,-5,"white_stained_glass_pane")
        t.fill(a,74,-5,c,74,-5,"mangrove_fence")
        t.fill(a+2,71,-5,a+2,74,-5,"mangrove_planks")
    # 值歇情景推拟，北房案凳，南房长凳，不把库房或寝具当作定制。
    if face=="s":
        t.fill(-7,70,-2,-5,70,-2,"dark_oak_slab[type=top]")
        t.put(-7,71,-2,"lantern")
        t.seat(-6,70,-3,2,"dark_oak")
        t.seat(-6,70,-1,0,"dark_oak")
    else:
        t.fill(-8,70,-3,-8,70,1,"spruce_slab")
    t.fill(5,70,-3,7,70,-3,WOOD)
    t.put(7,71,-3,"lantern")


def _fajie_passage(b):
    # 资料570文件页174，西侧通两殿，东门开在漏窗墙中央。门顶、窗心式样推拟。
    for x in (3508,3536):
        z=2648
        b.fill(x,69,z-2,x,73,z+2,"air")
        for k in (-3,3):
            b.set(x,69,z+k,PALE)
            b.fill(x,70,z+k,x,73,z+k,RED)
        b.fill(x,73,z-3,x,73,z+3,INK)
        b.fill(x,74,z-4,x,74,z+4,"cut_sandstone")
        for k in (-1,1):
            b.fill(x+k,74,z-4,x+k,74,z+4,"cut_sandstone_slab")
            b.fill(x+k,73,z-3,x+k,73,z+3,"cut_sandstone")
        b.fill(x,75,z-4,x,75,z+4,"yellow_terracotta")
        for k in (-4,4):
            b.set(x,76,z+k,"cut_sandstone_slab")
        b.fill(x-1,68,z-2,x+1,68,z+2,PALE)
    # 以四处透景孔取代整片同式木栅。每层宽度由下向上。
    for dz,spans in ((-15,(3,5,3)),(-8,(5,3,5)),(8,(1,5,1)),(15,(5,5,5))):
        z=2648+dz
        for h,span in enumerate(spans,70):
            c=span//2
            b.fill(3536,h,z-c-1,3536,h,z+c+1,"smooth_sandstone")
            b.fill(3536,h,z-c,3536,h,z+c,"birch_fence")
        b.fill(3536,69,z-2,3536,69,z+2,PALE)


def _fajie_enclosure133(b):
    # 展品3与样097-2的圆收南墙，北墙依故宫 Y007 取直。收角分段推拟。
    wall(b,3460,69,2620,3508,2620,tile="yellow",color="red")
    for side in (-1,1):
        a,c=3484+24*side,2620
        for dx,z in ((24,2690),(22,2694),(19,2697),(15,2699),(11,2700),(6,2700)):
            x=3484+dx*side
            wall(b,a,69,c,x,z,tile="yellow",color="red")
            a,c=x,z
    # 南北三间以各自后檐墙为院界，短垣接后角柱，窗下留裙板。
    wall(b,3536,69,2627,3536,2669,tile="yellow")
    for z in (2627,2669):
        wall(b,3509,69,z,3514,z,tile="yellow")
        wall(b,3534,69,z,3536,z,tile="yellow")
    # 主殿台边各余三格，沿侧墙从门里分流，到两进之间返中路。
    # 碎石收边及铺装宽度推拟，避原甬路、门槛、两株松及殿阶。
    for x in (3462,3506):
        b.fill(x,68,2648,x,68,2682,"andesite")
        for k in (-1,1):
            b.fill(x+k,68,2649,x+k,68,2681,"gravel")
    for lo,hi,z in ((3462,3481,2682),(3487,3506,2682),(3462,3481,2648)):
        b.fill(lo,68,z,hi,68,z,"andesite")
        for k in (-1,1):
            b.fill(lo,68,z+k,hi,68,z+k,STONE)
    for x in (3462,3506):
        for z in (2648,2682):
            b.fill(x-1,68,z-1,x+1,68,z+1,PALE)


def dharma(b):
    # 样097-2、086-4与咸丰园图均作一主一偏。东院两房轴距取西院深的约四成。
    land(b,925,942,948,964)
    path(b,(935,939),(935,971))
    _fajie_hall(b,946,True)
    _fajie_hall(b,955,False)
    _fajie_lodge(b,946,"s")
    _fajie_lodge(b,954,"n")
    _fajie_enclosure133(b)
    x,z=P(935,963)
    pavilion(b,x,69,z,13,sides=4,tile="yellow",base=1,h=8)
    # 资料6文件页179半门半亭，四扇绿屏各一红斗方。前殿额另有屏门题字说。
    b.fill(x-4,78,z-4,x+4,85,z+4,"air")
    pavilion(b,x,77,z,9,sides=4,tile="yellow",base=1,h=6)
    # 檐间只借上层攒尖瓦作。下檐上不留第二套石阶、砖地、坐凳及围栏。
    t=Room(b,x,z,"s")
    t.fill(-4,77,-4,4,78,4,"air")
    for side in (-1,1):
        t.fill(-1,77,side*6,1,77,side*6,"cut_sandstone")
        t.fill(-5,77,side*5,5,77,side*5,"cut_sandstone")
        t.fill(side*5,77,-5,side*5,77,5,"cut_sandstone")
        for h,mat in ((77,INK),(78,RED),(79,"red_terracotta"),(80,"red_terracotta"),(81,GREEN)):
            t.fill(-3,h,side*4,3,h,side*4,mat)
            t.fill(side*4,h,-3,side*4,h,3,mat)
        for dz in (-4,4):
            b.fill(x+side*4,70,z+dz,x+side*4,80,z+dz,RED)
            b.set(x+side*4,70,z+dz,PALE)
        for dx in (2,4):
            a=x+side*dx
            b.fill(a,70,z,a+side,75,z,"stripped_warped_stem")
            b.fill(a+side,70,z,a+side,75,z,"warped_planks")
            b.set(a,73,z,"red_concrete")
        b.fill(x+side*6,70,z,x+side*6,75,z,INK)
    b.fill(x-6,76,z,x+6,76,z,INK)
    lintel(b,x,76,z+6,"莊嚴法界")
    path(b,(935.75,950),(948,950),w=3)
    path(b,(945,948),(945,952),w=5)
    # 阶下碎石接石带，南北房相同。
    for dz in (-1,1):
        b.fill(3522,68,2648+6*dz,3526,68,2648+8*dz,"gravel")
    for c in (2643,2653):
        b.fill(3523,68,c,3525,68,c,STONE)
    _fajie_passage(b)

    # 资料570页174东院东门。依岸上现有两级地差接三格短步，止于干地，
    # 不外伸桥台。门内十字口压平，两道边石到口即止。铺面和步距推拟。
    b.fill(3522,68,2647,3526,68,2649,"andesite")
    b.fill(3538,68,2647,3538,68,2649,"andesite")
    # 在原干岸定踏步脚面，避免地表自动加高，最后两格仍由岸土收尾。
    b.land(3540,2645,3542,2650,67)
    b.land(3540,2651,3541,2652,67)
    b.land(3543,2645,3545,2651,66)
    b.land(3542,2651,3544,2652,66)
    b.land(3546,2645,3546,2647,66)
    for j in (2646,2650):
        b.set(3540,67,j,"stone")
        b.set(3541,67,j,"andesite" if j==2646 else "stone")
        b.set(3542,67,j,"stone_slab")
        b.set(3543,66,j,"andesite" if j==2646 else "stone")
    for i,h in ((3539,68),(3542,67)):
        b.fill(i,h,2647,i,h,2649,"stone_stairs[facing=west]")
    for i in (3540,3541):
        b.fill(i,67,2647,i,67,2649,"andesite")
    b.fill(3543,66,2647,3543,66,2649,"gravel")
    garden(b,(930,959),(940,959),(924,953),t="spruce")


def _hanqiu_landing(t,front):
    # 资料3图93、资料570文件页171。两殿外廊，前殿取中五间宽月台。
    if front:
        t.fill(-17,69,8,17,69,21,STONE)
        t.fill(-17,70,8,17,70,21,PALE)
        t.fill(-16,70,9,16,70,20,"polished_andesite")
        t.fill(-4,70,8,4,70,21,PALE)
        t.fill(-5,69,22,5,69,22,STONE)
        t.fill(-4,70,22,4,70,22,"stone_brick_stairs[facing=north]")
        t.fill(-4,69,23,4,69,23,"stone_brick_stairs[facing=north]")
        for d in (-1,1):
            t.put(5*d,70,22,PALE)
            t.put(5*d,69,23,PALE)
            t.fill(d*17,69,8,d*17,69,21,"andesite")
            for j in (8,21):
                t.put(17*d,69,j,"chiseled_stone_bricks")
    # 室内檐下保留梁架及仙楼。侧窗添夹槛，外廊两梢设坐槛，中五间明透。
    for side in (-1,1):
        i=side*20
        for j in (-5,4):
            t.fill(i-2,75,j,i+2,75,j,"birch_fence")
            t.fill(i-2,76,j,i+2,76,j,INK)
        t.fill(side*18,71,7,side*23,71,7,INK)
        t.fill(side*18,72,7,side*23,72,7,"mangrove_fence")
        t.fill(side*19,71,6,side*22,71,6,"spruce_slab")
        for j in (7,-7):
            t.put(4*side,76,j+(1 if j>0 else -1),"lantern[hanging=true]")
            for u in (4,11,17):
                t.fill(side*u,77,j,side*u,77,j+(1 if j>0 else -1),
                       "stripped_dark_oak_log[axis=z]")
    if front:
        lintel(t.b,t.x,77,t.z+7,"涵秋館")


def _hanqiu_attic(t,front):
    # 两殿均有仙楼。前西后东的梯位仅据《百景图志》转述推拟。
    d=-1 if front else 1
    a=17*d
    t.fill(d*13,75,-4,d*22,75,2,WOOD)
    for u in (d*13,d*22):
        for j in (-4,2):
            t.fill(u,71,j,u,74,j,RED)
    for j in (-4,2):
        t.fill(13*d,76,j,22*d,76,j,"mangrove_fence")
        t.fill(13*d,75,j,22*d,75,j,"dark_oak_log[axis=x]")
    t.fill(22*d,76,-3,22*d,76,1,"mangrove_fence")
    t.fill(13*d,76,-1,13*d,76,1,"mangrove_fence")
    t.fill(14*d,74,-4,21*d,74,-4,GREEN)
    t.fill(14*d,74,2,21*d,74,2,INK)
    face,under=("west","east") if front else ("east","west")
    for j in range(5):
        # 后殿梯置东梢北半。原首三级在次间，改取柱缝11至17之内。
        u=(8+j)*d if front else 12+j
        t.fill(u,71+j,-3,u,73+j if front else 77,-2,"air")
        t.fill(u,71+j,-3,u,71+j,-2,"spruce_stairs[facing="+face+"]")
        if j:
            t.fill(u,70+j,-3,u,70+j,-2,"dark_oak_stairs[facing="+under+",half=top]")
    # 原图不足以给房间指定用途。临窗置短榻和矮案，空出两山通道。
    t.fill(a-2,76,1,a+2,76,1,"spruce_slab")
    t.put(a+3*d,76,0,"dark_oak_slab[type=top]")
    t.put(a+3*d,77,0,"lantern")
    t.desk(-a,71,-3)
    t.fill(-a-2,71,2,-a+2,71,2,"spruce_stairs[facing=south]")
    t.fill(a-2,71,1,a+2,71,1,"dark_oak_slab[type=top]")
    t.put(a,72,1,"lantern")


def _hanqiu_passage(b,x,z):
    """双工字两肋。三间通廊正对西桥，北南柱头与两殿檐柱合用。"""
    t=Room(b,x,z,"s")
    t.fill(-4,69,-16,4,69,16,STONE)
    t.fill(-4,70,-16,4,70,16,PALE)
    t.fill(-3,70,-16,3,70,16,WOOD)
    # 廊轴在稍间檐柱中线，纵缝接两殿。横过明间，向外下庭，向内下方池。
    for d,f in ((-1,"east"),(1,"west")):
        i=3*d
        t.fill(d*5,69,-3,d*5,69,3,STONE)
        t.fill(d*5,70,-2,d*5,70,2,"stone_brick_stairs[facing="+f+"]")
        t.fill(d*6,69,-2,d*6,69,2,"stone_brick_stairs[facing="+f+"]")
        for j in (-3,3):
            t.put(5*d,70,j,PALE)
            t.put(6*d,69,j,PALE)
            # 收阶处石帮各出半级，便于从庭内沿廊脚转到看池的位置。
            t.put(6*d,69,j+(1 if j>0 else -1),
                  "stone_brick_stairs[facing=north]" if j>0 else "stone_brick_stairs[facing=south]")
        t.fill(i,76,-16,i,76,16,"dark_oak_log[axis=z]")
        t.fill(i,77,-16,i,77,16,GREEN)
        for j in (-6,6):
            t.put(i,71,j,PALE)
            t.fill(i,72,j,i,75,j,RED)
            t.put(i,76,j,GREEN)
            t.fill(i,75,j-1,i,75,j+1,INK)
            t.fill(-3,77,j,3,77,j,"dark_oak_log[axis=x]")
            t.put(0,76,j,"lantern[hanging=true]")
        for j in (-1,1):
            # 左右次间做半开敞窗廊，可坐而观泉。悬空花格夹实横枋。
            t.fill(i,71,7*j,i,71,16*j,INK)
            t.fill(i,72,7*j,i,72,16*j,"mangrove_fence")
            t.fill(i,75,7*j,i,75,16*j,"birch_fence")
            t.fill(i,73,7*j,i,74,7*j,"birch_fence")
            t.fill(i,73,16*j,i,74,16*j,"birch_fence")
            t.fill(2*d,71,9*j,2*d,71,14*j,"spruce_slab")
    # 卷顶与两殿坡面相接。端部留给原檐枋，避免重叠的柱身。
    for i in range(-5,6):
        h=5-abs(i)
        y=78+h//2
        t.fill(i,78,-16,i,y,16,"deepslate_tiles")
        t.fill(i,y,-16,i,y,16,RIM if not i else "deepslate_tiles" if h%2 else "deepslate_tile_slab")
    for j in (-15,15):
        t.fill(-4,77,j,4,77,j,"dark_oak_log[axis=x]")

    # 后殿南檐的两梢间对两路穿堂。按双工字通连关系试开三格，
    # 前殿一头仍由北廊接明间，不凿穿西仙楼梯脚。
    t.fill(-1,70,-20,1,70,-20,"dark_oak_log[axis=x]")
    t.fill(-1,71,-20,1,74,-20,"air")
    t.fill(-2,75,-20,2,75,-20,INK)
    t.fill(-1,76,-20,1,76,-20,"birch_fence")
    for i in (-2,2):
        t.fill(i,71,-20,i,72,-20,WOOD)
        t.fill(i,73,-20,i,74,-20,"mangrove_fence")
        t.put(i,76,-20,RED)
        t.fill(i,77,-19,i,77,-18,"dark_oak_log[axis=z]")
    # 卷顶两肩从檐枋转入殿坡。两端各走一格，随两殿坡度收口。
    for j in (-17,17):
        t.put(0,80,j,RIM)
        for d in (-1,1):
            t.put(d,80,j,"deepslate_tiles")
            t.put(2*d,80,j,"deepslate_tile_slab")


def _hanqiu_sides(b,x,z):
    # 后殿两山仅出一间。西面短收，东面接折院。未把西桥与西抱厦连成一体。
    for d in (-1,1):
        t=Room(b,x+24*d,z,"e" if d>0 else "w")
        n=4 if d>0 else 6
        t.fill(-4,69,1,4,69,n,STONE)
        t.fill(-4,70,1,4,70,n,WOOD)
        for j in (-4,4):
            t.fill(j,71,1,j,71,n,STONE)
            t.fill(j,72,1,j,73,n,"white_stained_glass_pane")
            t.fill(j,74,1,j,75,n,"birch_fence")
            t.fill(j,76,1,j,77,n,INK)
            t.fill(j,71,n,j,76,n,RED)
        # 两山相通，东次间窗下通往折角，西尽端留明窗及坐具。
        t.fill(-2,71,0,2,75,0,"air")
        t.fill(-3,76,0,3,76,0,INK)
        for i in (-3,3):
            t.fill(i,71,0,i,75,0,RED)
        if d<0:
            t.fill(-3,71,n,3,71,n,INK)
            t.fill(-3,72,n,3,75,n,"white_stained_glass_pane")
            t.fill(-3,74,n,3,74,n,"birch_fence")
            t.fill(0,72,n,0,75,n,RED)
            t.fill(-2,71,n-1,2,71,n-1,"spruce_slab")
        t.fill(-4,76,n,4,76,n,GREEN)
        t.fill(-4,77,n,4,77,n,INK)
        for u in range(-5,6):
            k=5-abs(u)
            h=78+k//2
            t.fill(u,78,0,u,h,n,"deepslate_tiles")
            t.fill(u,h,0,u,h,n+1,"deepslate_tiles" if k%2 else "deepslate_tile_slab")
            if k>=2:
                t.fill(u,78,n+1,u,h-1,n+1,INK)
        t.fill(0,80,0,0,80,n+1,RIM)

    # 东套殿中段两进各二间，南北各收一间。资料570页171记其北接三间南向殿。
    t=Room(b,x+33,z-9,"s")
    t.fill(-5,69,-18,5,69,16,STONE)
    t.fill(-5,70,-18,5,70,16,PALE)
    t.fill(-4,70,-18,4,70,16,WOOD)
    for i in (-5,5):
        for a,c in ((-19,-8),(-8,0),(0,8),(8,16)):
            t.fill(i,71,a,i,71,c,STONE)
            t.fill(i,72,a,i,74,c,"white_stained_glass_pane")
            t.fill(i,75,a,i,75,c,"birch_fence")
            t.fill(i,76,a,i,76,c,GREEN)
            t.fill(i,77,a,i,77,c,"dark_oak_log[axis=z]")
            for j in (a,c):
                t.fill(i,71,j,i,75,j,RED)
        for j in (-8,0,8,16):
            t.fill(-5,77,j,5,77,j,"dark_oak_log[axis=x]")
        # 北、南次间用短槛。十字交会处取中柱，不横封穿堂。
        for j in (-8,8):
            u=3 if i>0 else -3
            t.fill(u,71,j,i,71,j,INK)
            t.fill(u,72,j,i,75,j,"birch_fence")
            t.fill(u,71,j,u,76,j,RED)
    t.fill(-5,71,7,-5,75,11,"air")
    t.fill(-5,76,6,-5,76,12,INK)
    for j in (6,12):
        t.fill(-5,71,j,-5,75,j,RED)
    t.fill(0,71,0,0,76,0,RED)
    t.fill(0,76,-8,0,76,8,"dark_oak_log[axis=z]")
    for j in (-8,8):
        t.fill(0,71,j,0,75,j,RED)
        t.put(0,76,j,GREEN)
    # 十字梁下四格连通。横向两处各留三格净口，纵向两处在窗前互通，
    # 保持后殿山面至北屋的通道。不把田字分间推成四道实墙。
    t.fill(-5,76,0,5,76,0,INK)
    for d in (-1,1):
        t.fill(4*d,71,0,4*d,75,0,RED)
        t.fill(d,75,0,3*d,75,0,"birch_fence")
        t.fill(0,71,5*d,0,75,5*d,RED)
        t.fill(0,71,6*d,0,71,7*d,INK)
        t.fill(0,72,6*d,0,74,7*d,"birch_fence")
        t.fill(0,75,d,0,75,7*d,INK)
        for j in (-8,8):
            t.fill(d,75,j,2*d,75,j,"birch_fence")
        t.fill(-4,71,2*d,-4,71,5*d,"spruce_slab")
        t.fill(4,71,3*d,4,71,5*d,"dark_oak_slab[type=top]")
        t.put(4,72,4*d,"lantern")
    # 南端为侧院留门。北端与三间套殿共檐，廊面齐平。
    t.fill(-5,71,16,5,77,16,"white_terracotta")
    t.fill(-2,71,16,2,75,16,"air")
    t.fill(-4,76,16,4,76,16,INK)
    for j in (-5,-3,3,5):
        t.fill(j,71,16,j,75,16,RED)
    for i in range(-6,7):
        k=6-abs(i)
        h=78+k//2
        t.fill(i,78,-18,i,h,17,"deepslate_tiles")
        t.fill(i,h,-18,i,h,17,RIM if not i else "deepslate_tiles" if k%2 else "deepslate_tile_slab")
    t.fill(-3,69,17,3,69,17,STONE)
    t.fill(-3,70,17,3,70,17,"stone_brick_stairs[facing=north]")
    t.fill(-3,69,18,3,69,18,"stone_brick_stairs[facing=north]")
    t.fill(-1,68,19,1,68,33,"andesite")
    t.fill(-4,70,-19,4,70,-16,WOOD)
    t.fill(-3,71,-19,1,75,-19,"air")
    # 高台留南侧实踏面，接末级与池唇。池体、标高及原登台阶位均不移。
    a,c=P(985,887)
    b.fill(a-3,69,c+9,a+3,76,c+9,STONE)
    b.fill(a-3,77,c+9,a+3,77,c+9,PALE)
    for d in (-1,1):
        for j in range(8):
            b.fill(a+3*d,69,c+10+j,a+3*d,76-j,c+10+j,STONE)
            b.set(a+3*d,76-j,c+10+j,PALE)


def _hanqiu_return(b):
    # 样097-2北折横屋西边的短出。以本屋西山为界，向竹院出一间，
    # 与后殿西抱厦分开。只按转述取间数，开口及各面槛窗为推拟。
    house(b,981,883,17,9,3,None,roof="juan",base=2)
    x,z=P(981,883)
    t=Room(b,x-8,z,"s")
    t.fill(-5,69,-3,0,69,3,STONE)
    t.fill(-5,70,-3,0,70,3,PALE)
    t.fill(-4,70,-2,0,70,2,WOOD)
    t.fill(0,71,-2,0,75,2,"air")
    t.fill(0,76,-3,0,76,3,INK)
    for a in (-5,0):
        for j in (-3,3):
            t.fill(a,71,j,a,76,j,RED)
            t.put(a,71,j,PALE)
        t.fill(a,77,-3,a,77,3,"dark_oak_log[axis=z]")
    for j in (-3,3):
        t.fill(-4,71,j,-1,71,j,INK)
        t.fill(-4,72,j,-1,74,j,"white_stained_glass_pane")
        t.fill(-4,75,j,-1,75,j,"birch_fence")
        t.fill(-4,76,j,-1,76,j,GREEN)
        t.fill(-5,77,j,0,77,j,"dark_oak_log[axis=x]")
    # 朝竹院留通景矮槛，中央不竖柱。角梁下两侧均可见窗外。
    t.fill(-5,71,-2,-5,71,2,INK)
    t.fill(-5,72,-2,-5,72,2,"mangrove_fence")
    t.fill(-5,75,-2,-5,75,2,"birch_fence")
    for j in (-2,2):
        t.fill(-5,73,j,-5,74,j,"birch_fence")
    t.fill(-5,76,-2,-5,76,2,GREEN)
    t.fill(-4,71,-2,-4,71,2,"spruce_slab")
    for j in range(-4,5):
        h=78+(4-abs(j))//2
        t.fill(-6,78,j,-1,h,j,"deepslate_tiles")
        t.fill(-6,h,j,-1,h,j,RIM if j==0 else "deepslate_tile_slab" if j%2==0 else "deepslate_tiles")
    # 留穿过明间的轴道，西次间空出，东次间只留靠窗坐槛。
    t.fill(12,71,-3,15,71,-3,"spruce_slab")
    t.fill(13,77,-4,13,77,4,"dark_oak_log[axis=z]")
    t.put(13,76,0,"lantern[hanging=true]")
    t.put(2,76,0,"lantern[hanging=true]")
    t.fill(2,77,-4,2,77,4,"dark_oak_log[axis=z]")

    # 竹院东墙在抱厦南北角外收头，墙帽不横过窗前。保留竹丛和南面通道。
    fence(b,(977.75,882),(977.75,881.5),(975,881.5),(975,888))
    fence(b,(977.75,884),(977.75,888))
    for j in range(12):
        a,c=P(975.5+j%3*.75,882.25+j//3)
        b.fill(a,69,c,a,74+j%7,c,"bamboo[age=1,stage=1]")
        b.fill(a,75+j%7,c,a,77+j%7,c,"bamboo[age=1,leaves=large,stage=1]")


def _hanqiu_foot(b):
    # 样097-2及两种后出图都可见南梢向西折，东面有一短出。
    # 西南山间房与道光添院的关系未定，不据图题另起第二院或题额。
    minor(b,960,931,23,9,None,"e")
    x,z=P(960,931)
    t=Room(b,x,z,"s")
    post="stripped_spruce_log"
    # 南梢向西多出五格，留出墙脚走道。北山墙对着西侧通道。
    t.fill(-9,69,5,-3,69,11,STONE)
    t.fill(-9,70,5,-9,75,11,"white_terracotta")
    t.fill(-4,70,6,-4,74,10,"air")
    t.fill(-4,75,5,-4,75,11,"dark_oak_log[axis=z]")
    for i in (-9,-4):
        for j in (5,11):
            t.fill(i,70,j,i,75,j,post)
            t.put(i,70,j,PALE)
    for j in (5,11):
        t.fill(-8,70,j,-5,71,j,WOOD)
        t.fill(-8,72,j,-5,73,j,"white_stained_glass_pane" if j==5 else "white_terracotta")
        t.fill(-8,74,j,-5,74,j,"birch_fence" if j==5 else WOOD)
        t.fill(-9,75,j,-4,75,j,"dark_oak_log[axis=x]")
    t.fill(-9,71,6,-9,71,10,INK)
    t.fill(-9,72,6,-9,73,10,"white_stained_glass_pane")
    t.fill(-9,74,6,-9,74,10,"birch_fence")
    t.fill(-8,70,6,-8,70,10,"spruce_slab")
    # 正脊前停，接到长屋西坡，南端压檐不跨院墙。
    for j in range(4,13):
        h=76+(4-abs(j-8))//2
        t.fill(-10,76,j,-3,h,j,"deepslate_tiles")
        t.fill(-10,h,j,-3,h,j,RIM if j==8 else "deepslate_tiles" if j%2 else "deepslate_tile_slab")
        if 5<j<11:
            t.fill(-9,75,j,-9,h-1,j,INK)
    t.fill(-6,75,5,-6,75,11,"dark_oak_log[axis=z]")
    t.put(-6,74,8,"lantern[hanging=true]")
    # 样097-2与卷四图93。东面短凸在北半，南接旧过道。短凸试作槛窗小出，
    # 与门错开，窗下进深一格。檐柱接原横梁，门外沿东墙南北各有两格净路。
    for j in (-6,-2):
        t.fill(4,69,j,5,69,j,PALE)
        t.fill(4,70,j,5,74,j,post)
        t.fill(4,75,j,6,75,j,"dark_oak_log[axis=x]")
        t.put(5,74,j,INK)
    t.fill(4,70,-5,4,74,-3,"air")
    t.fill(4,69,-5,4,69,-3,WOOD)
    t.fill(5,69,-5,5,69,-3,STONE)
    t.fill(5,70,-5,5,71,-3,WOOD)
    t.fill(5,72,-5,5,73,-3,"white_stained_glass_pane")
    t.fill(5,74,-5,5,74,-3,"birch_fence")
    t.fill(5,72,-4,5,74,-4,INK)
    t.fill(5,75,-5,5,75,-3,"dark_oak_log[axis=z]")
    t.put(4,74,-4,"dark_oak_log[axis=x]")
    for j in range(-3,4):
        k=3-abs(j)
        h=76+(k+1)//2
        t.fill(3,76,j-4,7,h,j-4,"deepslate_tiles")
        t.fill(3,h,j-4,7,h,j-4,RIM if not j else "deepslate_tiles" if k%2 else "deepslate_tile_slab")
    t.put(2,78,-4,RIM)
    t.fill(5,69,-1,5,69,1,"stone_brick_stairs[facing=west]")
    t.fill(6,69,-3,6,69,3,"air")
    t.fill(4,69,-1,4,69,1,"dark_oak_log[axis=z]")
    t.fill(4,70,-1,4,73,1,"air")
    t.fill(4,74,-1,4,74,1,INK)
    t.fill(4,70,2,4,74,2,post)
    t.put(4,69,2,PALE)
    t.put(5,69,2,PALE)
    t.fill(4,70,3,4,71,3,WOOD)
    t.fill(4,72,3,4,73,3,"white_stained_glass_pane")
    t.put(4,74,3,"birch_fence")
    t.fill(4,72,6,4,73,9,"white_stained_glass_pane")
    t.fill(4,74,6,4,74,9,"birch_fence")
    t.fill(-2,70,-10,2,70,-10,"spruce_slab")
    # 北门方口不动。资料570复原画墙上有圆口，只取形意于现有南门。
    for i in (-6,-2):
        t.fill(i,69,-17,i,72,-17,post)
        t.put(i,69,-17,PALE)
    t.fill(-6,72,-17,-2,72,-17,"dark_oak_log[axis=x]")
    for d in (-1,1):
        t.fill(-6,72,-17+d,-2,72,-17+d,"deepslate_tile_slab")
    for j in (13,15):
        t.fill(1,72,j,7,72,j,"air")
        t.fill(1,75,j,7,75,j,"deepslate_tile_slab")
    t.fill(1,69,14,7,74,14,"white_terracotta")
    for h,w in ((69,1),(70,2),(71,2),(72,2),(73,1)):
        t.fill(4-w,h,14,4+w,h,14,"air")
        for d in (-1,1):
            t.put(4+d*(w+1),h,14,"polished_andesite")
    t.fill(3,74,14,5,74,14,"polished_andesite")
    t.fill(1,75,14,7,75,14,"deepslate_tiles")
    t.fill(1,76,14,7,76,14,"polished_deepslate_slab")



def _hanqiu_rear_windows(t):
    # 后殿两路穿堂在梢间前收头，留次间向院看石。低槛、隔扇开合及灯位推拟。
    for j in (-5,4):
        for d in (-1,1):
            # 明间两边收扇，净口五格。次间南面低槛，背面用封扇。
            a=d*3
            t.fill(a,71,j,a,72,j,INK)
            t.fill(a,73,j,a,75,j,"mangrove_fence")
            t.fill(d,76,j,a,76,j,"birch_fence")
            if j==4:
                t.fill(d*5,72,j,d*10,72,j,"dark_oak_slab")
                t.fill(d*6,73,j,d*9,74,j,"air")
                for u in (d*5,d*10):
                    t.put(u,72,j,INK)
                    t.fill(u,73,j,u,74,j,"mangrove_fence")
                t.fill(d*5,75,j,d*10,75,j,"birch_fence")
                t.fill(d*5,76,j,d*10,76,j,INK)
                t.fill(d*6,71,j-1,d*9,71,j-1,"spruce_slab")
            else:
                t.fill(d*5,72,j,d*10,72,j,INK)
                t.fill(d*5,75,j,d*10,75,j,"birch_fence")
                t.fill(d*5,76,j,d*10,76,j,"dark_oak_log[axis=x]")
        # 两端窗上分两层，东面隔仙楼另有亮口，避免梁头封到槛上。
        t.fill(14,76,j,16,76,j,"white_stained_glass_pane")
        t.fill(18,76,j,22,76,j,"white_stained_glass_pane")
    # 梯井北临后檐，梯旁接楼栏，底层向东山的口不设门槛。
    t.fill(13,76,-1,16,76,-1,"mangrove_fence")
    t.fill(13,75,-1,16,75,-1,"dark_oak_log[axis=x]")
    t.fill(11,76,-4,11,76,-1,"dark_oak_log[axis=z]")
    t.put(11,77,-4,"dark_oak_log")
    t.put(11,75,-2,"lantern[hanging=true]")


def _hanqiu_north_join(b):
    # 南向三间和东套殿北端共一缝。东西两处外露的窄窗与夹在屋内的格扇分开。
    x,z=P(981,883)
    t=Room(b,x,z,"s")
    for d in (-1,1):
        t.fill(d,75,4,2*d,75,4,"birch_fence")
        t.fill(4*d,71,-4,7*d,71,-4,INK)
        t.fill(4*d,72,-4,7*d,74,-4,"white_stained_glass_pane")
        t.fill(4*d,75,-4,7*d,75,-4,"birch_fence")
        t.fill(5*d,72,-4,5*d,74,-4,WOOD)
        t.fill(4*d,75,4,7*d,75,4,"birch_fence")
    t.put(0,75,4,INK)
    t.fill(-3,76,4,3,76,4,"dark_oak_log[axis=x]")
    # 东套偏东一格，故柱在西四、东六。不能把这两根与本殿柱同时去掉。
    for i in (-4,6):
        t.fill(i,71,4,i,75,4,RED)
    for i in (-7,-6,-5,7):
        t.put(i,71,4,INK)
        t.fill(i,72,4,i,74,4,"white_stained_glass_pane")
    for i in (4,5):
        t.fill(i,71,4,i,72,4,INK)
        t.fill(i,73,4,i,75,4,"mangrove_fence")
    # 北面为院后，端柱间收扇。南明间直入东套，保留五格通口及两条老路。
    for d in (-1,1):
        i=d*2
        t.fill(i,71,-4,i,72,-4,INK)
        t.fill(i,73,-4,i,74,-4,"mangrove_fence")
    t.fill(-2,75,-4,2,75,-4,"birch_fence")
    # 北屋东山临小院，坐槛前透光。
    t.fill(8,71,-2,8,71,2,INK)
    t.fill(8,72,-2,8,74,2,"white_stained_glass_pane")
    t.fill(8,75,-2,8,75,2,"birch_fence")
    t.fill(8,72,0,8,74,0,WOOD)

    # 纵套接北横屋偏东一格。十格长窗分为两组，西面朝小天井，
    # 东面临高池台明，不在台脚开门。分扇和开合推拟。
    for i in (-4,6):
        for j in (5,9,10,14):
            t.fill(i,71,j,i,75,j,INK)
        t.fill(i,75,5,i,75,14,"dark_oak_log[axis=z]")
        for j in (6,11):
            t.fill(i,71,j,i,71,j+2,INK)
            if i<0:
                t.fill(i,72,j,i,72,j+2,"dark_oak_slab")
                t.fill(i,73,j,i,73,j+2,"air")
                t.fill(i,74,j,i,74,j+2,"birch_fence")
            else:
                t.fill(i,72,j,i,72,j+2,WOOD)
                t.fill(i,74,j,i,74,j+2,"birch_fence")
    # 原北屋横脊低一格，纵套尽端用短垂脊搭坡。东抱厦正脊亦搭至纵坡。
    t.fill(1,80,1,1,80,4,RIM)
    t.fill(0,79,4,2,79,4,"deepslate_tiles")
    for d in (-1,1):
        t.fill(1+d,80,3,1+d,80,4,"deepslate_tile_slab")
        t.put(1+2*d,79,4,"deepslate_tiles")
        t.fill(1+3*d,77,3,1+3*d,77,6,"dark_oak_log[axis=z]")
    t.fill(-3,79,31,-3,79,33,"deepslate_tiles")
    t.fill(-2,80,32,-1,80,32,RIM)
    for j in (31,33):
        t.fill(-2,80,j,-1,80,j,"deepslate_tile_slab")


def _hanqiu_outer_court(b,x,z):
    # 卷四图93沿北屋东南角外折，南端收至东套南梢。线条只取院界，
    # 墙高、石脚、南边低矮的围边和登池豁口都是推拟，留出东南望台的斜线。
    a=x+11
    wall(b,x-7,69,z-13,a,z-13,height=4)
    wall(b,a,69,z-13,a,z+19,height=4)
    # 北檐柱与池座之间保留一条可绕行的甬道。东邻山道不动。
    b.fill(x-9,68,z-10,x-9,68,z+18,"andesite")
    b.fill(x-9,68,z-10,x+10,68,z-10,"andesite")
    b.fill(x+10,68,z-10,x+10,68,z+18,"andesite")
    b.fill(x-9,68,z+18,x-4,68,z+18,"andesite")
    b.fill(x+4,68,z+18,x+10,68,z+18,"andesite")
    for p,q in ((x-9,x-3),(x+3,a-1)):
        b.fill(p,69,z+19,q,69,z+19,STONE)
        b.fill(p,70,z+19,q,70,z+19,"smooth_stone_slab")
    for i in (x-3,x+3):
        b.set(i,70,z+19,PALE)
    # 池台西边让开窗根，上部仍有整圈承石。北、东、南三面原下脚不挪。
    for h in (69,72,75):
        r=9-(h-69)//3
        b.fill(x-8,h,z-r,x-8,h,z+r,"andesite")
        for u in (-8,r):
            for v in (-r,r):
                b.fill(x+u,h,z+v,x+u,h+(0 if h==75 else 2),z+v,PALE)
    # 两侧踏步边沿接南界，登台面和水面仍用原标高。
    for d in (-1,1):
        for i in range(9):
            b.set(x+d*3,77-i,z+10+i,"smooth_stone_slab")
        b.fill(x+d*8,77,z-7,x+d*8,77,z+7,"polished_andesite")
        for i in (-8,8):
            b.set(x+d*8,77,z+i,"chiseled_stone_bricks")

    # 卷四图93北折小院东南回身。旧稿南回只有石脚，改为两翼从套殿和
    # 东墙接来，近台阶压低。图无墙高及门顶，留五格敞口，勿遮门或重开套殿东窗。
    lo,hi=x-9,x-5
    b.fill(lo,70,z+19,hi,71,z+19,"white_terracotta")
    b.fill(lo,72,z+19,hi,72,z+19,"deepslate_tiles")
    b.fill(lo,73,z+19,hi,73,z+19,"deepslate_tile_slab")
    for j in (18,20):
        b.fill(lo,72,z+j,hi,72,z+j,"deepslate_tile_slab")
    # 东端折回低石墙，让东南旧观景线越过压顶直见池座。
    b.fill(x+5,70,z+19,x+9,70,z+19,"polished_andesite_slab")
    b.set(x+10,70,z+19,PALE)
    b.set(x+10,71,z+19,"deepslate_tile_slab")
    for d in (-1,1):
        a=x+d*4
        b.set(a,70,z+19,"white_terracotta")
        b.set(a,71,z+19,"deepslate_tiles")
        b.set(a,72,z+19,"deepslate_tile_slab")
        b.set(a-d,71,z+19,"deepslate_tile_slab")
    # 下阶前补齐五格石地，东向步道以短支接既有斜径。
    b.fill(x-2,68,z+19,x+2,68,z+21,"andesite")
    b.fill(x-2,68,z+19,x+2,68,z+19,"polished_andesite")
    b.fill(x+2,68,z+21,x+9,68,z+23,"andesite")
    # 高阶外沿与木门铺口等宽。支路在东侧就近平接山道，不挖改其坡面。
    for i in (-2,2):
        b.fill(x+i,68,z+22,x+i,68,z+40,"stone_bricks")
    b.fill(x+2,68,z+21,x+2,68,z+23,"andesite")
    b.fill(x+10,68,z+22,x+10,68,z+23,"andesite")
    b.set(x+11,68,z+23,"andesite")
    # 三面折墙内不凿水眼。池唇四边齐平，阶心和石脚错缝，池底用整石压缝。
    for i in range(-7,8):
        for j in range(-7,8):
            b.set(x+i,76,z+j,"andesite" if (i+2*(j//3))%5==0 else "stone")
    for d in (-1,1):
        b.fill(x-7,77,z+8*d,x+7,77,z+8*d,"polished_andesite")
        for i in (-4,0,4):
            b.set(x+i,77,z+8*d,PALE)
            b.set(x+8*d,77,z+i,PALE)
        for k in (0,3,6):
            r=9-k//3
            b.fill(x-7,69+k,z+d*r,x+7,69+k,z+d*r,"andesite")
            if d>0:
                b.fill(x+r,69+k,z-r+1,x+r,69+k,z+r-1,"andesite")


def _hanqiu_east_wall(b):
    # 样式房研究卷四图93东侧界线返接前殿。小门按总图墙线中段加厚处拟置。
    x,z=P(982.5,897)
    wall(b,x,69,z-16,x,z-3,height=5)
    wall(b,x,69,z+3,x,z+18,height=5)
    wall(b,x-13,69,z+18,x,z+18,height=5)
    b.fill(x-5,68,z-2,x+10,68,z+2,"andesite")
    b.fill(x-1,68,z-2,x+1,68,z+2,PALE)
    for d in (-1,1):
        j=z+3*d
        b.fill(x,69,j,x,73,j,INK)
        b.set(x,69,j,PALE)
        b.fill(x-1,74,j,x+1,74,j,"dark_oak_log[axis=x]")
        b.fill(x+d,75,z-4,x+d,75,z+4,"deepslate_tile_slab")
        for m in (-2,2):
            b.set(x+d,73,z+m,"stripped_dark_oak_log[axis=x]")
    b.fill(x,73,z-2,x,73,z+2,"dark_oak_log[axis=z]")
    b.fill(x,74,z-4,x,74,z+4,INK)
    b.fill(x,75,z-4,x,75,z+4,"deepslate_tiles")
    b.fill(x,76,z-4,x,76,z+4,"polished_deepslate_slab")
    b.fill(x+9,68,z-21,x+11,68,z,"andesite")


def _hanqiu_basin(b,x,z):
    # 图93院心石组的宽度约为殿面的五分之一。方池仍为封底静水，非河道。
    b.fill(x-9,68,z-9,x+9,68,z+9,"stone")
    for d in (-1,1):
        b.fill(x-9,68,z+10*d,x+9,68,z+13*d,"andesite")
    basin(b,x,69,z,5,5)

    # 天井低池仍为封闭石池，暗色石底随叠石根部压深，保持泉口原位。
    for i in range(-4,5):
        for j in range(-4,5):
            stone="tuff" if i*i+j*j<=9 else "andesite" if (i-j//2)%3 else "stone"
            b.set(x+i,68,z+j,stone)
    for d in (-1,1):
        for i in range(-4,5):
            b.set(x+i,69,z+d*5,"stone")
            b.set(x+d*5,69,z+i,"stone")
        for j in (-1,1):
            b.set(x+5*d,69,z+5*j,"chiseled_stone_bricks")
    # 叠石高低相错。留小孔、叠挑和水脚，以玻璃标泉柱，不拟造地下管道。
    for i,j,h,k,s in ((-2,0,3,2,"tuff"),(-1,1,4,2,"andesite"),(1,-1,3,2,"tuff"),
                       (2,1,2,1,"mossy_cobblestone"),(1,2,2,1,"tuff"),
                       (-2,-2,2,1,"cobblestone"),(0,0,4,1,"tuff")):
        b.fill(x+i,69,z+j,x+i+k-1,68+h,z+j+k-1,s)
    for a,c,h in ((-2,1,72),(-3,0,70),(0,-1,71),(2,0,72),(2,2,71),
                  (1,-2,70),(-1,-1,72),(1,1,73),(-1,0,73)):
        b.set(x+a,h,z+c,"tuff")
    b.fill(x-1,71,z-1,x-1,71,z,"andesite")
    b.fill(x+1,71,z+1,x+1,72,z+1,"tuff")
    b.fill(x+2,69,z+2,x+2,70,z+2,"mossy_cobblestone")
    b.set(x,73,z,"waxed_weathered_cut_copper")
    b.fill(x,74,z,x,76,z,"light_blue_stained_glass_pane")
    for d in (-1,1):
        b.set(x+d,75,z,"light_blue_stained_glass_pane")
        b.set(x,75,z+d,"light_blue_stained_glass_pane")
    for i,j,h in ((-2,-1,70),(0,2,70),(2,-1,72),(-2,3,70),(1,2,71)):
        b.set(x+i,h,z+j,"andesite_slab")
    b.fill(x-2,69,z+3,x-1,69,z+3,"tuff")
    b.set(x-3,70,z+1,"cobblestone_wall")
    b.fill(x-1,72,z+2,x-1,72,z+3,"andesite")
    b.set(x+2,70,z-2,"andesite")


def _hanqiu_west_bridge(b):
    # 五间桥廊仍跨原有六对木桩。横枋在原柱轴上，两山收白，水上不增墩。
    bridge(b,950,897,960,897,w=7,rise=0,wood=True,covered=True,wet=False)
    x,z=P(950,897)
    # 桥面原五间。溪中四道横承嵌入原板厚，中间五格不下垂，留通水净高。
    # 外侧纵梁在两列桩头之间搭接，不补桩、不改岸。
    for d in (-3,3):
        for i in range(8,32,8):
            b.fill(x+i+1,67,z+d,x+i+7,67,z+d,"dark_oak_log[axis=x]")
        b.fill(x+5,67,z+d,x+7,67,z+d,"dark_oak_log[axis=x]")
        b.fill(x+33,67,z+d,x+35,67,z+d,"dark_oak_log[axis=x]")
    for i in range(0,41,8):
        if i in (8,16,24,32):
            b.fill(x+i,68,z-3,x+i,68,z+3,"stripped_spruce_log[axis=z]")
        a=x+i
        b.fill(a,75,z-3,a,75,z+3,"dark_oak_log[axis=z]")
        for d in (-1,1):
            b.fill(a,74,z+3*d,a,74,z+4*d,GREEN)
            b.set(a,74,z+2*d,"dark_oak_stairs[facing="+("north" if d<0 else "south")+",half=top]")
        if i in (8,32):
            b.set(a,74,z,"lantern[hanging=true]")
    for a in (x,x+40):
        for j in range(-3,4):
            b.fill(a,76,z+j,a,76+(3-abs(j))//2,z+j,"white_terracotta")
        b.fill(a,75,z-4,a,75,z+4,INK)
    # 桥头与西穿堂之间是露天的短径，保留老站。
    path(b,(940,897),(950,897))

    # 样097-2和卷四图93，桥口北面近齐、南口向西撇。让桥下两道护岸
    # 沿溪回收，解开桥身投影在南北口形成的横土埂。仍留两岸坡脚和原桩。
    for dz,left,right in ((-7,-18,10),(-6,-18,11),(-5,-18,13),(-4,-17,15),(-3,-17,15),(-2,-16,15),
                          (-1,-16,15),(0,-16,15),(1,-16,15),(2,-16,15),
                          (3,-17,15),(4,-17,15),(5,-18,12),(6,-19,10),
                          (7,-20,8),(8,-22,6),(9,-25,5),(10,-30,5)):
        b.water(x+20+left,z+dz,x+20+right,z+dz)
    for d in (-3,3):
        b.fill(x+3,67,z+d,x+4,67,z+d,"dark_oak_log[axis=x]")
    # 五间与六道柱轴不动。撤去按道路节距插入的短柱，分间中置一望柱。
    for d in (-3,3):
        for i in range(1,40):
            if i%8==0:
                continue
            j=z+d
            b.set(x+i,69,j,"mangrove_fence")
            b.fill(x+i,70,j,x+i,71,j,"air")
            if i%8==4:
                b.set(x+i,69,j,RED)
                b.set(x+i,70,j,"dark_oak_slab")
            if i%8 in (1,7):
                b.set(x+i,73,j,"dark_oak_stairs[half=top,facing="+("west" if i%8==1 else "east")+"]")
        for i in range(0,41,8):
            b.set(x+i,73,z+d,RED)
            b.set(x+i,74,z+d,GREEN)
    # 桥板到路面用一条深色木板、一条青石收口，保留东端观景位的踏面。
    for a,sgn in ((x,-1),(x+40,1)):
        b.fill(a,68,z-2,a,68,z+2,"dark_oak_planks")
        b.fill(a+2*sgn,68,z-2,a+2*sgn,68,z+2,"polished_andesite")
        for d in (-3,3):
            b.set(a+sgn,68,z+d,STONE)
            b.set(a+2*sgn,68,z+d,PALE)
    # 西岸接现有横房北阶，绕台明东角。图能证桥西有路，台阶接法和宽度推拟。
    b.fill(3490,68,z-6,3507,68,z-4,"andesite")
    b.fill(3504,68,z-3,3507,68,z-2,"andesite")
    b.fill(3504,68,z-1,3504,68,z+1,"andesite")
    b.fill(3490,68,z-6,3508,68,z-6,STONE)
    b.fill(3508,68,z-5,3508,68,z-2,STONE)
    b.fill(3503,68,z-3,3503,68,z+2,STONE)
    b.fill(3495,68,z-3,3502,68,z-3,"andesite")


def autumn(b):
    land(b,961,885,987,910)
    path(b,(959,897),(983,897))
    path(b,(973,880),(973,916),w=7)
    for v in (891,903):
        t=house(b,973,v,49,15,7,None,porch=True,roof="xie",h=9,base=2)
        _hanqiu_landing(t,v==903)
        _hanqiu_attic(t,v==903)
        if v==891:
            _hanqiu_rear_windows(t)
    x,z=P(973,897)
    for d in (-1,1):
        _hanqiu_passage(b,x+d*14,z)
    _hanqiu_basin(b,x,z)
    x,z=P(985,887)
    for i in range(8):
        r=9-i//3
        b.fill(x-min(8,r),69+i,z-r,x+r,69+i,z+r,STONE)
    basin(b,x,77,z,8,8)
    for i in range(9):
        b.fill(x-2,69,z+10+i,x+2,77-i,z+10+i,STONE)
        b.fill(x-2,77-i,z+10+i,x+2,77-i,z+10+i,"stone_brick_stairs[facing=north]")
    _hanqiu_return(b)
    _hanqiu_sides(b,*P(973,891))
    _hanqiu_north_join(b)
    _hanqiu_outer_court(b,x,z)
    path(b,(973,908),(979,913),(976,920),(970,930),(970,952),(965,969))
    # 小院墙门沿原方案推拟。仅取原图、分布图共同的曲尺房为建筑依据。
    fence(b,(957,934.5),(957,926.75),(960,926.75),(960,927.25),(962,927.25),
          (962,934.5),(957,934.5),h=4)
    through(b,959,926.75,1)
    through(b,961,934.5,1)
    _hanqiu_foot(b)
    path(b,(960,931),(961.5,931),(961.5,934),(961,934.5),w=3)
    path(b,(961.5,931),(961.5,927.75),(959,927.75),(959,926.75),
         (958,921),(959,916),(965,915),(977,915),w=3)
    rock(b,984,915,9,13)
    rock(b,974,941,11,12)
    # 涵秋馆题咏中有松。近殿入口只留一处秋色，余处仍混植。
    _hanqiu_east_wall(b)
    garden(b,(981,906),(966,913),(976,928),(970,945),(980,899.5),t="maple")
    garden(b,(963,906),(976,912),(969,921),(970,939),(966,957),(967,884),t="spruce")
    _hanqiu_west_bridge(b)


def dew(b):
    # 铜铸仙人、仰承金盘和圆须弥座。东山顺坡用石阶。
    land(b,994,882,1001,889)
    path(b,(986,894),(992,889),(997,889))
    rock(b,994,883,8,10)
    rock(b,1000,881,6,7)
    x,z=P(998,885)
    # 571 文件41分列青山石、砖方台、圆须弥座和铜人连花座。保留盘沿和落脚面。
    # 台身取方十一格，台脚露石沿旧坡错出半层，收口宽度依570文件172旧照概括。
    for a in range(-6,7):
        for c in range(-6,7):
            edge=max(abs(a),abs(c))
            if edge<=5:
                b.fill(x+a,69,z+c,x+a,70,z+c,"andesite" if (a+3*c)%5 else "tuff")
                b.set(x+a,71,z+c,STONE)
                b.set(x+a,72,z+c,PALE if edge==5 else "polished_andesite")
            elif a*a+c*c<=39:
                b.fill(x+a,69,z+c,x+a,70,z+c,"andesite")
                b.set(x+a,71,z+c,"andesite_slab")
    for i in range(4):
        b.fill(x-2,69,z+6+i,x+2,72-i,z+6+i,STONE)
        b.fill(x-2,72-i,z+6+i,x+2,72-i,z+6+i,"stone_brick_stairs[facing=north]")
    for a in (-1,0,1):
        for c in (-1,0,1):
            b.set(x+a,73,z+c,PALE if a*c==0 else "smooth_stone_slab")
            b.set(x+a,74,z+c,"polished_andesite")
            if not a*c:
                b.set(x+a,75,z+c,"chiseled_stone_bricks")
                b.set(x+a,76,z+c,"andesite_wall" if a or c else PALE)
            else:
                b.set(x+a,75,z+c,"smooth_stone_slab")
            b.set(x+a,77,z+c,"chiseled_stone_bricks" if a*c==0 else "smooth_stone_slab[type=top]")
    # 铜像朝东。手臂从两侧向前上举，浅盘板底搁在手上。束发和衣带依题材补意。
    t=Room(b,x,z,"e")
    patina="waxed_weathered_cut_copper"
    bronze="waxed_exposed_copper"
    t.fill(-1,78,-1,1,78,0,patina)
    t.put(0,78,1,"waxed_weathered_cut_copper_slab")
    t.fill(0,79,-1,0,79,0,"waxed_weathered_copper")
    t.put(0,79,0,bronze)
    t.fill(-1,80,0,1,80,0,patina)
    t.put(0,80,-1,patina)
    t.put(0,81,0,"waxed_cut_copper")
    t.put(0,81,-1,patina)
    t.put(0,82,-1,"waxed_weathered_cut_copper_slab")
    t.put(0,82,0,"waxed_weathered_cut_copper_slab")
    for side in (-1,1):
        t.put(side,79,-1,"waxed_weathered_cut_copper_stairs[facing=west]")
        t.put(side,80,1,patina)
        t.put(side,80,2,"waxed_weathered_cut_copper_stairs[facing=west,half=top]")
        t.put(side,81,2,bronze)
        t.put(side,81,3,"waxed_exposed_cut_copper_slab[type=top]")
    for a in range(-2,3):
        for c in range(-2,3):
            r=a*a+c*c
            if r<=5:
                t.put(a,82,3+c,"waxed_cut_copper" if r>2 else "waxed_cut_copper_slab")
    # 四柱沿朝湖的方台前沿排开。三间栏板的分距与出角为推拟。
    t.fill(-3,73,5,3,73,5,"andesite_wall")
    for u in (-4,-1,1,4):
        t.put(u,73,5,"chiseled_stone_bricks")
        t.put(u,74,5,"smooth_stone_slab")
    # 东南坡比台前高一级，坡脚嵌石。保留原草坡标高，往西落阶转北登台。
    b.fill(x+5,69,z+20,x+8,69,z+21,"grass_block")
    b.fill(x+4,69,z+20,x+4,69,z+21,"andesite_stairs[facing=east]")
    # 南阶西侧山石向西退两格，避免压住五列踏步的西缘。
    for u,v,h in ((-8,-4,3),(-7,-6,5),(-5,-7,4),(5,-8,2),(7,-4,4)):
        for k in range(h):
            t.fill(u-1,69+k,v,u+1,69+k,v,"tuff")
            t.fill(u,69+k,v-1,u,69+k,v+1,"andesite")



def lake_bough(b,x,z,side):
    """东南岸临水细枝。柳形与落枝高度取复原画轮廓，非品种考定。"""
    log='oak_log'
    leaf='oak_leaves[persistent=true]'
    b.set(x,68,z,'rooted_dirt')
    b.fill(x,69,z,x,74,z,log)
    b.branch(x,74,z,x+side,76,z+1,log)
    for i,(a,c,k) in enumerate(((2,3,8),(4,1,9),(1,-2,10),(-2,2,9),(-2,-1,8),(0,1,11))):
        X,Y,Z=x+a*side,69+k,z+c
        b.branch(x+side,76,z+1,X,Y,Z,log)
        for u in range(-2,3):
            for v in range(-2,3):
                q=u*u+v*v
                if q>5:continue
                fall=1 if q<4 else (i+u+3*v)%4+1
                top=2 if q==0 else 1 if q<4 else 0
                for j in range(-fall,top+1):
                    if b.get(X+u,Y+j,Z+v) is None:
                        b.set(X+u,Y+j,Z+v,leaf)


def phoenix_courts(b):
    """《昔日的夏宫》图中庭地、月洞两侧和转角白墙的小圆窗，轩南宽台。"""
    # 正殿前院，两边为廊。前后两组踏步间留宽敞庭心。
    for x in range(3867,3918):
        for z in range(2413,2433):
            if z in (2413,2414,2431,2432) and abs(x-3892)<=4:continue
            d=abs(x-3892)
            if d>20 and (z<2417 or z>2428):continue
            m='polished_andesite' if d<4 else STONE if d==4 else 'andesite'
            if d>4 and (z in (2415,2430) or d in (20,25)):m=STONE
            if d>4 and abs(z-2423)<=1:m=PALE
            b.set(x,68,z,m)

    # 东套院小于正院，中心留简单素地，北向穿月洞门去套殿。
    for x in range(3923,3948):
        for z in range(2407,2419):
            rim=x in (3923,3947) or z in (2407,2418)
            b.set(x,68,z,'andesite' if abs(x-3936)<=2 else STONE if rim else 'packed_mud')
    # 东岛值房与寿膳房之间的长方院，两端檐下甬路接东西门阶。
    for x in range(3990,4003):
        for z in range(2407,2426):
            m=STONE if x in (3990,4002) or z in (2407,2425) else 'andesite'
            if abs(z-2416)<=2 or abs(x-3996)<=1:m='polished_andesite'
            b.set(x,68,z,m)

    # 南墙门侧各一处，东墙向北三处。五格外沿、三格内口，窗芯不拟细花样。
    for z in range(2404,2420):
        b.set(3948,69,z,STONE)
        for h in range(70,79):
            if b.get(3948,h,z) is None:b.set(3948,h,z,'white_terracotta')
        if b.get(3948,79,z) is None:b.set(3948,79,z,RIM)
        for x in (3947,3949):
            if b.get(x,79,z) is None:b.set(x,79,z,'deepslate_tile_slab')
    for X,Z,dx,dz in ((3927,2420,1,0),(3944,2420,1,0),
                       (3948,2407,0,1),(3948,2412,0,1),(3948,2417,0,1)):
        for u in range(-2,3):
            for j in range(-2,3):
                r=u*u+j*j
                if r<=5:
                    b.set(X+u*dx,73+j,Z+u*dz,'polished_andesite' if r>2 else 'dark_oak_fence')

    # 轩前宽台顺岸直出，到水口退肩接中阶。不向外延长，东面仍准许草岸上落。
    for z in range(2450,2468):
        w=11
        for a in range(-w,w+1):
            m=STONE if abs(a)==w else PALE if abs(a)<=3 or z in (2450,2458,2461) else 'polished_andesite'
            b.fill(3892+a,66,z,3892+a,67,z,'andesite')
            b.set(3892+a,68,z,m)
    # 画上中庭明敞，树影在岛岸。近石口高低错落，三株均避开月门、桥头和放船点。
    for x,z,s in ((3927,2435,1),(3943,2434,1),(3855,2428,-1)):
        lake_bough(b,x,z,s)


def _phoenix_gallery(b):
    """570/170 绣漪轩东西游廊通殿。接点位置、边框、踏步及案几退让推拟。"""
    for side in (-1,1):
        facing="west" if side>0 else "east"
        for span,z in ((12,2440),(21,2396)):
            x=3892+side*span
            # 两个尽头均由廊心升一级，沿用两端原有的柱脚和横枋。
            a=x+side
            b.fill(a,70,z-1,a,70,z+1,"stone_brick_stairs[facing="+facing+"]")
            b.fill(x,71,z-1,x,73,z+1,"air")
            b.fill(x,70,z-1,x,70,z+1,WOOD)
            b.fill(x,74,z-2,x,74,z+2,"dark_oak_log[axis=z]")
            for k in (-2,2):
                b.fill(x,71,z+k,x,74,z+k,RED)
                b.set(x,70,z+k,PALE)
                b.set(x,74,z+k,GREEN)
            if span==21:
                # 正殿山面，两侧板壁之间向廊开口，门顶留槛上横披。
                b.fill(x,75,z-1,x,76,z+1,"mangrove_planks")
                b.fill(x,75,z-1,x,75,z+1,"mangrove_fence")
                for k in (-2,2):
                    b.fill(x,75,z+k,x,77,z+k,RED)
            else:
                # 敞轩不隔扇，矮槛分段止于边柱。
                for k in (-2,2):
                    b.set(x,75,z+k,RED)
                b.fill(x,75,z-1,x,75,z+1,"spruce_slab[type=top]")


def _phoenix_link(b):
    """样097-2、086-4。两岛间短桥先略折北再偏南，木面、石脚和栏式未详。"""
    # 旧定水口不动。两岸升平处作石引道，不在水下接实心长堤。
    b.water(3956,2408,3972,2432)
    b.land(3947,2420,3949,2428)
    b.land(3979,2412,3981,2420)
    for a,c,z in ((3948,3955,2424),(3973,3979,2426)):
        for x in range(a,c+1):
            for j in range(-2,3):
                b.set(x,68,z+j,PALE if abs(j)==2 or x in (3955,3973) else "andesite")
            if x in (3955,3973):
                b.fill(x,66,z-2,x,67,z+2,STONE)
    # 西侧喇叭口退肩成岸，东岸临水角石落在干岸内。
    b.fill(3951,68,2427,3955,68,2427,STONE)
    # 桥端条石在岸上收头，退岸处顺旧水口向外渐折，保留两排承梁木桩。
    for x,z in ((3961,2404),(3959,2405),(3958,2406),(3957,2407),
                (3954,2428),(3952,2429),(3950,2430)):
        b.water(x,z,3972,z)
    b.water(3973,2430,3973,2430)
    # 轮廓按样097-2短折取整。轴线每移一格，在栏边补一格转角，避免斜缝掉水。
    def axis(x):
        if x<=3956:return 2424
        if x<=3959:return 2423
        if x<=3962:return 2422
        if x<=3966:return 2423+x-3963
        return 2426
    for x in range(3955,3974):
        z=axis(x)
        post=x in (3955,3961,3967,3973)
        for j in range(-2,3):
            if 3955<x<3973:
                b.set(x,68,z+j,"dark_oak_log[axis=x]" if abs(j)==2 and 3962<=x<=3966 else WOOD)
                if abs(j)==2 and not 3962<=x<=3966:b.set(x,67,z+j,"dark_oak_log[axis=x]")
        if post and 3955<x<3973:
            b.fill(x,67,z-2,x,67,z+2,"dark_oak_log[axis=z]")
        for j in (-1,1):
            q=z+j*2
            if post:
                if 3955<x<3973:b.fill(x,61,q,x,66,q,"stripped_spruce_log")
                b.fill(x,68,q,x,70,q,RED)
                b.set(x,71,q,"dark_oak_slab")
            else:
                b.set(x,69,q,"mangrove_fence")
            if j*(axis(x-1)-z)>0 or j*(axis(x+1)-z)>0:
                b.set(x,68,q+j,WOOD)
                b.set(x,69,q+j,"mangrove_fence")


def _phoenix_rest(b):
    """570 第170页只明确有宝座床，位置、围屏与用膳小案均取意。"""
    t=Room(b,3892,2393,"s")
    # 连榻面，三面围子。榻后屏心收高，压在明间柱线以内，西次间通后卷。
    t.fill(-3,71,0,3,71,2,INK)
    t.fill(-2,72,1,2,72,2,"yellow_carpet")
    for u in (-3,-2,-1,0,1,2,3):
        h=73 if abs(u)==3 else 74 if abs(u)>=2 else 75
        t.fill(u,72,0,u,h,0,"red_terracotta")
        t.put(u,h,0,INK)
        if abs(u) in (0,2):t.put(u,h-1,0,"yellow_terracotta")
    t.fill(-1,71,3,1,71,3,"dark_oak_slab")
    for side in (-1,1):
        t.fill(3*side,72,1,3*side,72,2,"mangrove_trapdoor[open=true,facing="+("west]" if side==1 else "east]"))
        t.put(2*side,72,1,"red_carpet")
        t.put(5*side,71,1,INK)
        t.put(5*side,72,1,"lantern")
        t.fill(12*side,71,0,12*side,71,2,WOOD)
        t.fill(12*side,72,0,12*side,75,2,"birch_trapdoor[open=true,facing=east]")
        t.fill(12*side,76,0,12*side,76,2,INK)
        t.fill(12*side,71,2,12*side,76,2,RED)
    # 案退到北壁，东尽间靠南留出通往游廊的三格直道。
    t.fill(15,71,0,18,71,1,"dark_oak_slab[type=top]")
    for u in (15,18):
        for v in (0,1):t.put(u,71,v,"dark_oak_stairs[facing="+("east" if u==15 else "west")+",half=top]")
    t.put(16,72,0,"spruce_trapdoor")
    t.put(17,72,1,"flower_pot")
    t.put(18,72,0,"white_carpet")
    t.seat(14,71,1,1,"dark_oak")
    t.seat(19,71,1,3,"dark_oak")
    t.fill(-18,71,0,-15,71,0,"dark_oak_slab[type=top]")
    t.put(-18,72,0,"lantern")
    t.put(-16,72,0,"flower_pot")


def _phoenix_north129(b):
    """588 图版3右页五格北房，东西山面与两厢外皮齐。589 互证。装修、檐下退让推拟。"""
    t=minor(b,1063,888,27,9,None,n=5)
    # 檐柱在 ±13、±8、±3，后檐封明间，门前分两半级。只用原岛干地。
    t.fill(-2,70,-4,2,70,-4,STONE)
    t.fill(-2,71,-4,2,73,-4,WOOD)
    t.fill(-2,71,-4,2,72,-4,"white_stained_glass_pane")
    t.fill(0,71,-4,0,72,-4,WOOD)
    t.fill(-2,69,-6,2,69,-6,"air")
    for side in (-1,1):
        # 四次梢间保留木心，窗下留一格砖槛。人在屋内可以平视湖面。
        for v in (-4,4):
            for i in (4,5,6,7,9,10,11,12):
                window=WOOD if i in (5,10) else "white_stained_glass_pane"
                t.fill(i*side,71,v,i*side,72,v,window)
        # 梁下落地隔扇留前半通行。明间向南，内檐不堵榻面和东案。
        for a in (3,8):
            u=a*side
            t.fill(u,70,0,u,74,0,"stripped_spruce_log")
            t.put(u,70,0,"andesite")
            t.fill(u,70,-3,u,70,-1,WOOD)
            t.fill(u,71,-3,u,73,-1,"birch_trapdoor[open=true,facing="+("east]" if side<0 else "west]"))
            t.fill(u,74,-3,u,74,-1,INK)
            t.fill(u,75,-3,u,75,3,"dark_oak_log[axis=z]")
        t.fill(side*2,70,4,side*2,73,4,"mangrove_planks")
        t.fill(side*2,71,4,side*2,72,4,"mangrove_fence")
        t.put(side*3,74,5,INK)
        t.put(side*3,73,5,"lantern[hanging=true]")
        # 两翼檐下各接两列踏步，原明间两边无铺装的整格高坎消失。
        t.fill(side*3,69,6,side*5,69,6,"stone_brick_stairs[facing=north]")
    t.fill(-7,70,-3,-4,70,-1,INK)
    t.fill(-7,71,-3,-4,71,-3,RED)
    t.fill(-7,71,-2,-4,71,-1,"gray_carpet")
    t.put(-7,71,-2,"white_carpet")
    t.fill(4,70,-2,7,70,-2,"dark_oak_slab[type=top]")
    for u in (4,7):t.put(u,70,-2,INK)
    t.put(4,71,-2,"flower_pot")
    t.put(7,71,-2,"lantern")
    t.seat(6,70,-1,0)
    t.fill(-2,70,-3,2,70,-3,WOOD)
    t.put(-1,71,-3,"spruce_trapdoor")
    t.put(2,71,-3,"lantern")


def _phoenix_joinery129(b):
    """588/102 的墙线和短桥位置。门扇、桥梁拼接及北岸旧模型木埠下的梁均取意。"""
    for side in (-1,1):
        x=3996+13*side
        # 由北房南檐边柱向南，两格短墙接到厢房北山外柱，退到檐瓦之下。
        b.fill(x,69,2405,x,70,2406,STONE)
        b.fill(x,71,2405,x,73,2406,"white_terracotta")
        b.fill(x,74,2405,x,74,2406,RIM)
        # 南口双扇向门屋内贴帮收起。后屏扇和倒悬花柱仍用原物。
        u=3996+2*side
        b.fill(u,70,2424,u,73,2425,"mangrove_trapdoor[open=true,facing="+("east]" if side<0 else "west]"))
        b.fill(u,74,2424,u,74,2425,"dark_oak_log[axis=z]")
        b.set(u,70,2423,"stripped_mangrove_log")
        # 中跨两道顺梁放在原边板正下。每折横接一格，避开原承桩和横木。
        for x,z in ((3956,2424),(3957,2423),(3959,2423),(3960,2422),
                    (3962,2422),(3963,2423),(3964,2424),(3965,2425),(3966,2426)):
            for q in (z+2*side,z+3*side):
                if b.get(x,69,q)=="mangrove_fence" and not b.get(x,67,q):
                    b.set(x,67,q,"dark_oak_log[axis="+("x]" if abs(q-z)==2 else "z]"))
        # 浩然亭埠下顺梁接两排桩，桩间横梁不入水。
        for z in (2167,2168,2169,2171,2172):
            b.set(3884+3*side,67,z,"spruce_log[axis=z]")
    for z in (2170,2173):
        b.fill(3882,67,z,3886,67,z,"spruce_log[axis=x]")
    _phoenix_bank129(b)


def _phoenix_bank129(b):
    """588 图版3东岸转折处一列斜三格。面湖、门窗与小式灰瓦顶为推拟。"""
    # u 沿脊向东南，v 向西南湖面。错列双皮合缝，不取地势整平，不向湖中出挑。
    for i in range(-9,10):
        for j in range(-9,10):
            u,v=i+j,j-i
            a,d=abs(u),abs(v)
            if a>12 or d>6:continue
            x,z=4049+i,2184+j
            if a<=11 and d<=5:
                b.set(x,69,z,PALE if a==11 or d==5 else STONE)
            if a==11 and d<=3:
                b.set(x,70,z,"andesite_slab")
            if v==6 and a<=2:
                b.set(x,69,z,"stone_brick_slab")
            if a<=10 and d<=4:
                if a>=9 or d>=3:
                    # 明间向湖。山面不穿门，次间隔一格实槛透窗。
                    if v>=3 and a<=2:
                        b.set(x,74,z,INK)
                    else:
                        b.set(x,70,z,"andesite")
                        if a>=9 and d<3:
                            b.fill(x,71,z,x,74,z,"white_terracotta")
                        elif a in (3,4,9,10):
                            b.fill(x,71,z,x,74,z,"stripped_spruce_log")
                        else:
                            b.fill(x,71,z,x,74,z,WOOD)
                            if a!=7:b.fill(x,72,z,x,73,z,"white_stained_glass")
                    if a>=9:b.fill(x,75,z,x,78-d//2,z,"white_terracotta")
                if a in (3,4,9,10) or d>=3:b.set(x,75,z,INK)
                if a==4 and v==0:b.set(x,74,z,"lantern[hanging=true]")
            # 檐口和脊各跨两列，防止斜向只以角接触。
            y=79-d//2
            b.set(x,y,z,RIM if d<=1 or a>=11 else "deepslate_tiles")
            if d in (1,3,5,6):b.set(x,y-1,z,INK if d==6 else "deepslate_bricks")
            if d==0:b.set(x,80,z,"polished_deepslate_slab")
    _haoran_foot151(b)


def _haoran_foot151(b):
    """浩然亭东岸。展品3的三格共脊，梁枋与两道坡石按小式和现有干坡推拟。"""
    # 原双皮柱位收檐。沿进深让两架短梁各落在前后柱头，上承脊下小柱。
    for i in range(-7, 8):
        for j in range(-7, 8):
            a, d = abs(i+j), abs(j-i)
            x, z = 4049+i, 2184+j
            if d == 4 and a <= 8:
                b.set(x, 76, z, WOOD)
            if a in (3, 4) and d <= 3:
                b.set(x, 76, z, INK)
                if d <= 2:
                    b.set(x, 77, z, WOOD)
                if d == 0:
                    b.set(x, 78, z, "stripped_spruce_log")
    # 明间原门阶向湖下行。顺两条不同朝向的草坎转折，保留中间土台与水际。
    for x, z in ((4043, 2188), (4044, 2189), (4045, 2190)):
        b.set(x, 68, z, "andesite_slab")
    for x, z in ((4043, 2193), (4044, 2194), (4044, 2195)):
        b.set(x, 67, z, "andesite_slab")


def _phoenix_duty(b):
    """样097-2北出头。综合资料570/170复原图、全貌图13，东西厢南出山墙，墙间设门。"""
    _phoenix_north129(b)

    # 东西三间厢，中开一门。封掉通用房朝湖的后门和踏步，北端墙身回到正房两山。
    for side in (-1,1):
        x=3996+side*10
        w=minor(b,1063+2.5*side,891.75,17,7,None,f="e" if side<0 else "w")
        w.fill(-2,70,-3,2,70,-3,STONE)
        w.fill(-2,71,-3,2,73,-3,WOOD)
        for i in (-1,1):
            w.fill(i,72,-3,i,73,-3,"white_stained_glass_pane")
        w.fill(-2,69,-5,2,69,-5,"air")
        for i in (-3,3):
            w.fill(i,70,0,i,74,0,INK)
            w.fill(i,74,-2,i,74,2,"stripped_spruce_log")
            w.put(i,73,1,"lantern[hanging=true]")
        for i in (-2,2):
            w.fill(i,70,3,i,73,3,RED)
        w.fill(-1,73,3,1,73,3,"mangrove_fence")
        # 南墙接厢房山面，北端由外皮短墙收口。
        a=3996+side*5
        b.fill(a,69,2424,x,69,2424,STONE)
        b.fill(a,70,2424,x,74,2424,"white_terracotta")
        b.fill(a,75,2424,x,75,2424,RIM)
        b.fill(a,75,2425,x,75,2425,"deepslate_tile_slab")
        b.fill(x,69,2424,x,74,2424,STONE)
        b.set(x,75,2424,"deepslate_tiles")
        if side<0:
            # 西厢北梢灶与水缸，南梢备膳长案。地盘没有灶眼详样。
            w.fill(3,70,-2,7,70,-1,"bricks")
            w.fill(3,71,-2,7,71,-2,"brick_slab")
            for k in (4,6):
                w.put(k,70,-1,"smoker[facing=east]")
                w.put(k,71,-1,"heavy_weighted_pressure_plate")
            w.put(2,70,-2,"water_cauldron[level=3]")
            w.put(1,70,-2,"cauldron")
            w.fill(-7,70,-2,-2,70,-2,"dark_oak_slab[type=top]")
            for u in (-7,-2):w.put(u,70,-2,INK)
            w.put(-6,71,-2,"flower_pot")
            w.put(-4,71,-2,"spruce_trapdoor")
            w.put(-3,71,-2,"light_gray_carpet")
            w.fill(-7,70,0,-7,70,2,"barrel[facing=up]")
            w.put(-7,71,1,"spruce_trapdoor")
        else:
            # 对厢收器，木架分两层，取放面朝内。
            for k in (-6,-1,4,7):
                w.fill(k,70,-2,k,73,-2,"stripped_spruce_log")
            for h in (70,72):
                w.fill(-5,h,-2,-2,h,-2,"spruce_slab[type=top]")
                w.fill(0,h,-2,3,h,-2,"spruce_slab[type=top]")
                for k in (-5,-3,2):
                    w.put(k,h+1,-2,"flower_pot")
            w.fill(5,70,-2,6,71,-2,"barrel[facing=west]")
            w.fill(-7,70,0,-7,70,2,"dark_oak_slab[type=top]")
            w.put(-7,71,1,"spruce_trapdoor")
    # 一间垂花门。承挑枋随柱出檐，前端短柱倒悬，内檐两侧示折扇。
    x,z=3996,2425
    gate(b,x,69,z,w=9,d=5,facing="s",style="garden")
    t=Room(b,x,z,"s")
    for i in (-1,1):
        t.fill(i*3,70,0,i*3,74,0,RED)
        t.put(i*3,70,0,PALE)
        t.fill(i*3,75,-1,i*3,75,4,INK)
        t.fill(i*3,74,4,i*3,75,4,RED)
        t.put(i*3,73,4,"chiseled_sandstone")
        t.put(i*3,72,4,"cut_sandstone_slab[type=top]")
        t.fill(i*2,70,-2,i*3,73,-2,"mangrove_planks")
        t.fill(i*2,71,-2,i*2,72,-2,"mangrove_fence")
        t.fill(i*4,70,-1,i*4,74,-1,RED)
        t.put(i*4,73,3,"air")
        t.put(i*2,73,3,"lantern[hanging=true]")
    t.fill(-3,74,3,3,74,3,GREEN)
    t.fill(-2,75,4,2,75,4,GREEN)
    # 从原曲桥上岛，循西厢外向南，沿门前转入。压在实岸，不改桥面及水口。
    for q in range(2416,2435):
        for a in (3980,3981,3982):
            if a==3980 and q<=2419:continue
            b.set(a,68,q,"andesite" if a==3981 else STONE)
    for a in range(3982,3999):
        for q in (2432,2433,2434):
            b.set(a,68,q,"andesite" if q==2433 else STONE)
    for q in range(2429,2434):
        b.fill(3994,68,q,3998,68,q,"polished_andesite")
    # 南面退去横房，旧地坪尽端仍收成草岸，门外留短短一段余地，不外伸成新埠。
    for u in range(-16,17):
        r=abs(u)
        if 10<=r<=11:continue
        q=2436 if r>=12 else 2437 if r>=3 else 2438
        b.set(x+u,68,q,"grass_block" if r<12 or u%3 else "moss_block")
    # 复原图门侧树影只辨团块。留西侧转角通道，东侧稍密，种类与高度取意。
    for a,c,h in ((3984,2428,2),(3986,2428,3),(3987,2427,1),
                  (4005,2428,2),(4007,2427,4),(4008,2429,3),(4010,2431,2)):
        for dx in range(-1,2):
            for dz in range(-1,2):
                k=h-abs(dx)-abs(dz)
                if k>0:
                    b.fill(a+dx,69,c+dz,a+dx,68+k,c+dz,"azalea_leaves[persistent=true]")


def _haoran_banks(b):
    # 样086-4、097-2。山脚沿西、北岸相向内弯，截面及露石取意，留两山间小径。
    mound={}
    for arc in (((3840,2138,3,5),(3838,2125,6,7),(3846,2115,7,8),
                 (3855,2112,5,5),(3860,2114,2,4)),
                ((3870,2109,2,3),(3874,2110,4,4),(3878,2112,3,4),
                 (3880,2115,2,3)),
                ((3889,2117,1,2),(3892,2122,3,4),(3895,2126,4,4),(3897,2134,2,3))):
        for p,q in steps(arc):
            n=max(abs(q[0]-p[0]),abs(q[1]-p[1]))
            for i in range(n+1):
                a,c,h,r=[s+(t-s)*i/n for s,t in zip(p,q)]
                for x in range(round(a-r),round(a+r)+1):
                    for z in range(round(c-r),round(c+r)+1):
                        d=((x-a)**2+(z-c)**2)/(r*r)
                        if d>=1:continue
                        k=round(h*(1-d)+.57*sin(.53*x+.81*z))
                        if k>mound.get((x,z),0):mound[x,z]=k
    for (x,z),k in mound.items():
        if b.get(x,68,z) or b.get(x,69,z):continue
        if k>1:b.fill(x,69,z,x,67+k,z,"dirt")
        if k>1 and sin(.77*x-.34*z)+cos(.4*z+.23*x)>.99:
            b.set(x,68+k,z,"tuff")
            b.set(x,69+k,z,"andesite_slab")
        else:
            b.set(x,68+k,z,"grass_block")
            if k>1 and (x+7*z)%19==0:b.set(x,69+k,z,"fern")
    # 方亭敞口坐槛，北进南出，循南阶看两岛。阶身只落在既有干岸上。
    for s in (-1,1):
        b.fill(3882,69,2140+s*11,3886,69,2140+s*11,
               "stone_brick_stairs[facing="+("north]" if s>0 else "south]"))
        for a in (-1,1):
            b.fill(3884+4*a,70,2140+s*8,3884+8*a,70,2140+s*8,"spruce_slab")
            b.fill(3884+8*s,70,2140+4*a,3884+8*s,70,2140+7*a,"spruce_slab")
            b.set(3884+3*a,69,2140+s*11,PALE)


def _phoenix_quay(b):
    """三间轩南的宽埠。资料570页170所绘宽台中出水阶，水线与原登舟点相接。"""
    # 上段通宽接轩，下段不另筑方形陆地。两排旧支点保留，石脚只入浅滩。
    b.water(3884,2471,3905,2471)
    b.water(3879,2472,3905,2473)
    b.water(3884,2474,3900,2481)
    for z,a in ((2464,3905),(2465,3903),
                (2466,3902),(2467,3901),(2468,3900)):
        b.water(a,z,3906,2470)
    for z in range(2468,2478):
        h=68-(z>=2473)-(z>=2475)
        edge=z in (2472,2474)
        # 画面下缘中阶约占台宽一半。两肩留平台，不生搬他处栏柱。
        width=11 if z<=2471 else 6
        for i in range(-width,width+1):
            x=3892+i
            # 收口在水面之上。下面不铺砖底，侧帮逐级落至末端。
            if h>66:b.fill(x,66,z,x,h-1,z,'andesite' if abs(i)<width else STONE)
            if abs(i)==width or z==2471 and abs(i)>=6:
                b.set(x,h,z,STONE)
                if z>2471:b.set(x,h+1,z,'smooth_stone_slab')
            elif edge:
                b.set(x,h,z,'stone_brick_stairs[facing=north]')
            else:
                b.set(x,h,z,PALE if abs(i)<=3 or z in (2471,2473,2477) else 'polished_andesite')
        if z in (2471,2474,2477):
            for x in (3887,3897):
                b.fill(x,63,z,x,65,z,'stone')


def _phoenix_gates170(b):
    """两岛南门分作券洞和垂花门。570/170 证门类，588/102 证院界。券脚石、挑枋接法推拟。"""
    for side in (-1,1):
        face="west" if side<0 else "east"
        # 月门两面原有逐格跳角的砖券。上下各半砖转折，留正中五格通到底。
        x=3936+3*side
        for z in (2419,2420,2421):
            for y,half in ((70,"bottom"),(75,"top")):
                b.set(x,y,z,"polished_andesite_stairs[facing="+face+",half="+half+"]")
            for y,half in ((71,"bottom"),(74,"top")):
                b.set(x+side,y,z,"polished_andesite_stairs[facing="+face+",half="+half+"]")
            b.set(x-side,76,z,"polished_andesite_stairs[facing="+face+",half=top]")
        b.set(x+side,69,2420,"polished_andesite")
        for z in (2419,2421):
            b.set(x+2*side,70,z,"polished_andesite_stairs[facing="+("east" if side<0 else "west")+"]")
            b.set(x,77,z,"stone_brick_slab")

        # 张宝成复原画中，月门瓦帽从两窗上方升至洞顶。两肩用半级收分。
        inward="east" if side<0 else "west"
        for dist,h in ((6,77),(4,78)):
            u=3936+dist*side
            b.set(u,h,2420,"polished_deepslate")
            b.set(u,h+1,2420,"deepslate_tile_slab")
            for z in (2419,2421):
                b.set(u,h+1,z,"air")
                b.set(u,h,z,"deepslate_tile_stairs[facing="+inward+"]")
                b.set(u-side,h,z,"deepslate_tile_slab[type=top]")
        u=3936+5*side
        b.fill(u,79,2419,u,79,2421,"air")
        b.set(u,78,2420,"polished_deepslate")
        for z in (2419,2421):
            b.set(u,78,z,"deepslate_tile_slab")

        # 垂花门南面由落地柱挑向倒悬短柱，挑枋回接后额。柱上横穿一枋承屋。
        x=3996+3*side
        b.fill(x,75,2424,x,75,2428,"dark_oak_log[axis=z]")
        b.fill(x,76,2424,x,76,2426,"dark_oak_log[axis=z]")
        b.set(x,74,2426,"dark_oak_stairs[facing=north,half=top]")
        b.set(x-side,74,2429,"dark_oak_stairs[facing="+face+",half=top]")
        # 旧阶宽七格，下两侧原压在草上。仅在原阶投影内接石，不拓岸路。
        b.set(x,68,2429,"andesite")
    b.fill(3994,76,2425,3998,76,2425,"dark_oak_log[axis=x]")
    b.fill(3992,68,2426,4000,68,2428,"stone_bricks")


def _phoenix_side_connections(b):
    """两卷套殿、月门墙与东廊接头。图示套院与东岛分开，踏步、檐口收分属推拟。"""
    white='white_terracotta'
    # 两卷相接，补两山空隙，门旁设窄扇，南北明间仍相通。
    for x in (3926,3946):
        b.set(x,70,2393,STONE)
        b.fill(x,71,2393,x,75,2393,white)
    for x in (3933,3939):
        b.set(x,70,2402,WOOD)
        b.fill(x,71,2402,x,74,2402,'mangrove_fence')
        b.set(x,75,2402,INK)
    b.fill(3934,75,2402,3938,75,2402,'dark_oak_log[axis=x]')
    # 殿西接东廊柱，东侧由前檐转接白墙。白墙与腰门之间不额外开缝。
    for x in range(3923,3926):
        b.set(x,69,2402,STONE)
        b.fill(x,70,2402,x,74,2402,white)
        b.set(x,75,2402,RIM)
        b.set(x,75,2403,'deepslate_tile_slab')
    b.set(3947,70,2404,STONE)
    b.fill(3947,71,2404,3947,76,2404,white)
    b.set(3947,77,2404,RIM)
    b.fill(3923,69,2420,3923,69,2421,STONE)
    b.fill(3923,70,2421,3923,74,2421,white)
    b.set(3923,75,2421,RIM)
    # 压低门券两肩和侧墙。漏窗上保留白边，短翼贴廊处再低一级。
    for x in range(3923,3949):
        d=abs(x-3936)
        if d<=5:continue
        b.set(x,69,2420,STONE)
        top=78 if d==6 else 77 if x!=3923 else 76
        b.fill(x,top+1,2420,x,79,2420,'air')
        b.set(x,top,2420,RIM)
        for z in (2419,2421):
            b.set(x,79,z,'air')
            if x!=3923 or z!=2421:b.set(x,top,z,'deepslate_tile_slab')
    for z in range(2404,2420):
        b.fill(3948,78,z,3948,79,z,'air')
        b.set(3948,77,z,RIM)
        for x in (3947,3949):
            b.set(x,79,z,'air')
            if x!=3947 or z!=2404:b.set(x,77,z,'deepslate_tile_slab')
    # 南横路走廊柱空档，不穿月门墙。北口保留旧阶，续铺到套院中路。
    for x,face in ((3917,'east'),(3923,'west')):
        b.fill(x,69,2423,x,69,2425,'stone_brick_stairs[facing='+face+']')
        for z in (2422,2426):b.set(x,69,z,'smooth_stone_slab')
    for z in range(2411,2414):
        b.fill(3904,68,z,3916,68,z,'andesite')
        b.fill(3924,68,z,3933,68,z,'andesite')
    b.fill(3904,68,2414,3909,68,2415,'andesite')
    for z in range(2423,2426):
        b.fill(3897,68,z,3917,68,z,PALE)
        b.fill(3923,68,z,3933,68,z,'andesite')
        b.fill(3934,68,z,3938,68,z,'polished_andesite')
        b.fill(3939,68,z,3947,68,z,'andesite')
    b.set(3944,68,2424,STONE)
    b.fill(3949,68,2427,3950,68,2427,STONE)
    b.fill(3945,68,2426,3947,68,2426,'andesite')
    # 东岸转南，经两厢之外入垂花门。三格路幅在两次转角不收窄。
    b.fill(3979,68,2425,3982,68,2427,'andesite')
    b.fill(3980,68,2428,3982,68,2434,'andesite')
    b.fill(3983,68,2432,3994,68,2434,'andesite')
    for z in (2426,2433):b.fill(3980,68,z,3982,68,z,'polished_andesite')


def phoenix(b):
    # 西岛主殿、侧院、东岛值房，两岛之间短曲桥。
    land(b,1027,884,1051,898)
    land(b,1031.5,882,1042.5,884)
    land(b,1059,887,1067,897)
    # 西岛主殿七间两卷，南出抱厦。西、东两条廊留下开敞中庭。
    house(b,1037,883.5,43,11,7,"silk",roof="gable",h=9,base=2)
    t=house(b,1037,887,43,13,7,None,roof="gable",porch=True,h=10,base=2)
    t.fill(-7,71,-10,-5,75,-4,"air")
    t.fill(-7,70,-10,-5,70,-4,WOOD)
    _phoenix_rest(b)
    t=house(b,1037,889.75,21,9,3,None,openhall=True,base=2)
    lintel(b,t.x,77,t.z+4,"鳳麟洲")
    t=house(b,1037,898,25,13,3,None,roof="juan",openhall=True,base=2)
    # 只在两梢的槛边设小案，不挡廊口到明间的横路。
    t.desk(-9,71,-4)
    t.seat(-9,71,-3,0)
    t.put(-9,72,-4,"flower_pot")
    t.fill(8,71,-5,10,71,-5,WOOD)
    t.put(9,72,-5,"potted_flowering_azalea_bush")
    t.seat(9,71,4,2,"bamboo")
    lintel(b,t.x,77,t.z+6,"繡漪軒")
    path(b,(1037,888),(1037,906))
    for s in (-1,1):
        walk(b,(1037+s*5.5,887),(1037+s*7,887),(1037+s*7,898),(1037+s*3.25,898))
    # 西岛东套殿面南三开间两卷，与主殿东廊共享小院西界。
    house(b,1048,885.25,21,11,3,None,roof="gable",h=9)
    house(b,1048,887.75,21,11,3,None,roof="gable",h=9)
    t=Room(b,*P(1048,886.5),"s")
    t.fill(-9,69,-3,9,69,3,WOOD)
    t.fill(-9,70,-3,9,74,3,"air")
    for i in (-4,4):
        t.fill(i,70,0,i,75,0,RED)
        t.put(i,70,0,PALE)
    t.arrange("sleep",10,8,70)
    path(b,(1048,889),(1048,894.5))
    path(b,(1044,894.5),(1051,894.5),(1051,894))
    # 院南月亮门，白墙深色瓦帽，南出后向东过岛间曲桥。
    t=Room(b,*P(1048,893),"s")
    for i in range(-13,13):
        for h in range(10):
            d=i*i+(h-3.5)**2
            t.put(i,69+h,0,"air" if d<18 else "polished_andesite" if d<27 else "white_terracotta")
        t.put(i,79,0,RIM)
        for j in (-1,1):
            t.put(i,79,j,"deepslate_tile_slab")
    t.fill(-4,68,-1,4,68,1,PALE)
    # 月门的内外砖券同心，坡脚转入素墙，北望仍见套殿明间。窗数、灰线和压顶推拟。
    for i in range(-5,6):
        for h in range(10):
            r=i*i+(h-3.5)**2
            if 18<=r<28:
                for j in (-1,1):
                    t.put(i,69+h,j,"polished_andesite" if abs(i)>=3 else "stone_bricks")
    for side in (-1,1):
        t.fill(5*side,69,0,11*side,69,0,STONE)
        for j in (-1,1):
            t.fill(3*side,69,j,5*side,69,j,PALE)
    # 东廊向两院各落一级。复原图可证廊，侧口选在月门以北两柱之间。
    for side in (-1,1):
        x=3920+3*side
        b.fill(x,69,2411,x,69,2413,"stone_brick_stairs[facing="+("east]" if side<0 else "west]"))
        for z in (2410,2414):
            b.set(x,69,z,PALE)
    for z in range(2411,2414):
        b.fill(3910,68,z,3916,68,z,"andesite")
        b.fill(3924,68,z,3933,68,z,"andesite")
    rock(b,1047,900,6,7)
    rock(b,1031,900,5,6)
    garden(b,(1027,889),(1031,903),t="oak")
    # 绣漪轩南见临水宽台，中央正对明间。台材、桩法、阶宽依方块推定。
    _phoenix_quay(b)
    _phoenix_duty(b)
    _phoenix_gallery(b)
    _phoenix_link(b)
    phoenix_courts(b)
    _phoenix_side_connections(b)
    _phoenix_gates170(b)
    tower(b,1035,823,9)
    a,c=P(1035,823)
    lintel(b,a,76,c+9,"浩然亭")
    dock(b,1035,829)
    path(b,(1035,819),(1030,814),(1026,815))
    rock(b,1026,820,7,9)
    tree(b,1030,826,"oak")
    _haoran_banks(b)
    _phoenix_joinery129(b)
    # 木埠纵深以外，地坪外扩在湖上孤悬一行土。只延水口一格，仍沿原埠宽。
    b.water(3880,2175,3888,2175)
    # 北岸方亭的南阶与原埠之间过一段浅洼。石板补齐断步，仅铺干地，不作第二处御埠。
    for z in range(2159,2163):
        b.fill(3883,68,z,3885,68,z,"andesite" if z in (2160,2161) else PALE)


def _north_pier(b,u,v):
    """后湖三处既有小埠。只留埠根落土，前端两排木桩之间以梁承面板。"""
    t=Room(b,*P(u,v),"s")
    # 东段南阶伸至埠面上方，桩头自最外阶下起，不穿入台明。
    root=2 if u==973 else 0
    t.fill(-3,68,root+1,3,68,9,WOOD)
    if u!=973:
        t.fill(-3,68,0,3,68,0,WOOD)
    for j in (root,6,9):
        t.fill(-2,67,j,2,67,j,"dark_oak_log[axis=x]")
        for i in (-3,3):
            t.fill(i,61,j,i,68 if root==j else 69,j,"spruce_log")
            if j==9:
                t.put(i,70,j,"lantern")
    for i in (-3,0,3):
        for a,c in ((root+1,5),(7,8)):
            t.fill(i,67,a,i,67,c,"spruce_log[axis=z]")
    # 外接明水。板面在自动接岸时会带出一排孤土，水线须越过桩头两格。
    b.water(*t.pt(-5,5 if u==973 else 3),*t.pt(5,11))
    if u==973:
        b.water(*t.pt(-4,3),*t.pt(4,4))


def _north_inlet(b,t):
    """后湖中段。样097-2与图68可见北汊和汊南横屋，151图西颈接陆。
    图68北口的短线不足以确定又有桥。水从东入，主路循汊北，西折绕山脚。
    """
    # 顺总图每柱一条南北水带。保留西端狭颈，东口弯入原湖。
    # 首末坐标均为相对楼中心的方块距离，岸肩折点略圆整。
    lips=((-53,-17,-16),(-49,-22,-15),(-39,-27,-19),(-22,-30,-21),
          (-9,-30,-22),(5,-29,-21),(14,-27,-18),(20,-23,-15),
          (24,-20,-8),(27,-17,-2),(31,-13,0),(35,-8,0),(37,-5,-2))
    for (i,h,k),(j,H,K) in steps(lips):
        for u in range(i,j):
            q=(u-i)/(j-i)
            b.water(*t.pt(u,round(h+(H-h)*q)),*t.pt(u,round(k+(K-k)*q)))
    # 西侧留陆颈，入口绕过楼后收小的土山。汊北主路从山坡与岸边之间通过。
    path(b,(909,817),(909,821),(909.75,824.5),(913,825),(918.5,825),
         (920,824.5),(925,824.5),w=3)
    rock(b,919.5,823.25,3,4)
    # 从西沿到楼后转角。台脚与水间留土岸，不在水面上摊铺整片木台。
    for u in range(-36,-18):
        edge=-7+int((u+36)*.09)
        t.fill(u,65,edge,u,67,edge,"tuff")
        t.put(u,68,edge,"andesite" if u%3 else "mossy_cobblestone")
    # 南阶与埠头原有一格落差，沿明间另作窄甬道。用窄边石区分台前与埠面。
    for u in range(-2,3):
        t.fill(u,68,10,u,68,19,PALE if abs(u)==2 else "andesite")
    # 东口留出水面。把原岸树移近东山墙，避开汊口。
    tree(b,930.5,829,"spruce")


def north_arms168(A,low,ox=0,oz=0):
    """后湖北岸。展品三的汊内曲丘、东厅五格双线。沿旧台缘收口，层数和踏石为推拟。"""
    from blockstates import sid
    edits={}
    def put(x,y,z,after,was="air"):
        p=(x,y,z)
        assert p not in edits,p
        edits[p]=(sid(was),sid(after))

    # 汊南土山转向横屋背后，沿旧岗向东收低，不外推水线或截断西颈。
    turf="grass_block[snowy=false]"
    for z,a,b in ((2138,3436,3442),(2139,3437,3445),(2140,3437,3447),
                  (2141,3439,3446),(2142,3443,3445)):
        for x in range(a,b+1):
            ground=(z==2138 and x<=3436 or z==2139 and x<=3437
                    or z==2140 and x<=3441 or z==2141 and x<=3439 or z==2142)
            h=71 if ((z==2139 and 3437<=x<=3442) or (z==2140 and 3439<=x<=3441)) else 70
            if z==2138 and x>=3441 or z==2139 and x>=3444 or x==3447 or z==2141 and x==3446:h=69
            top=(turf,"moss_block","tuff",turf,"andesite","moss_block","mossy_cobblestone")[(x+3*z)%7]
            if z==2141 and x in (3439,3440,3445):top="andesite"
            if z==2140 and x in (3437,3442):top="moss_block"
            for y in range(68,h):
                was="air"
                if y==68:
                    if ground:was=turf
                    elif z==2139 and x in (3439,3441):was="grass"
                    elif (x,z)==(3445,2141):was="fern"
                mat=top if y==h-1 else ("dirt" if top==turf and y==h-2 else "tuff")
                if mat!=was:put(x,y,z,mat,was)
    # 过脊处两片半石依坡错开，留出南侧原平径。
    for x,z,mat in ((3437,2141,"andesite"),(3438,2141,"mossy_cobblestone"),
                    (3440,2142,"andesite"),(3441,2142,"cobblestone"),
                    (3443,2143,"cobblestone"),(3444,2143,"mossy_cobblestone"),
                    (3445,2143,"andesite")):
        put(x,68,z,"tuff",turf)
        put(x,69,z,mat+"_slab")
    for x,z in ((3437,2140),(3442,2140),(3443,2139)):
        put(x,70,z,"mossy_cobblestone_slab")
    # 西颈原石路外只收两处自然落坎，低滩仍为土岸。
    for x in (3388,3410):
        put(x,67,2144,"tuff",turf)
        put(x,68,2144,"andesite_slab")
    # 五格内檐。北侧旧梁下漏段接通，左右两梢间收短枋，明间对景不落隔扇。
    posts=(3622,3627,3633,3639,3645,3650)
    for a,b in zip(posts,posts[1:]):
        for x in range(a+2,b-1):
            put(x,75,2121,"blue_terracotta" if a==3633 else "cyan_terracotta")
    for x in posts:
        for z in (2119,2121,2127,2129):
            if z==2129 and x in (3639,3650):continue
            put(x,68,z,"stone_bricks",turf)
        for z in (2120,2128):
            if x not in (3622,3650):put(x,75,z,"dark_oak_log[axis=z]")
            put(x,74,z,"dark_oak_slab[type=top]")
    for a,b in ((3622,3627),(3645,3650)):
        for z in (2121,2127):
            for x in range(a+1,b):
                if x in (a+1,b-1):
                    put(x,74,z,"dark_oak_stairs[half=top,facing="+("west" if x==a+1 else "east")+"]")
                else:
                    put(x,74,z,"spruce_slab[type=top]")
    # 南台石脚保留旧桩梁。分两次升半格，中间有一级回身处。两山坐槛不断开。
    for x,material in ((3620,turf),(3652,turf)):
        for z in (2127,2128,2129,2130):
            put(x,68,z,"andesite",material)
            if z>=2129:put(x,69,z,"polished_andesite_slab")
    for x,material in ((3619,turf),(3653,"coarse_dirt")):
        for z in (2127,2128):
            if x==3619 or z==2127:put(x,67,z,"tuff",material)
            put(x,68,z,"andesite_slab")
    put(3653,67,2121,"tuff",turf)
    put(3653,68,2121,"andesite_slab")
    for x in range(3622,3652):
        if 3632<=x<=3639 or x in (3630,3642,3648):continue
        was="gravel" if x==3646 else "moss_block" if x in (3640,3645,3651) else turf
        put(x,68,2130,"tuff" if x%3 else "andesite",was)
    pending=[]
    for (x,y,z),(prior,value) in edits.items():
        p=(z-oz,y-low,x-ox)
        if A[p]==value:continue
        if A[p]!=prior:raise ValueError(("北岸汊南与东厅",x,y,z,int(A[p]),prior))
        pending.append((p,value))
    for p,value in pending:A[p]=value
    return len(pending)


def _north_loggia(t):
    """展品3汊南三格。两层和东梯沿旧模型，槛窗、灯枋与扇面启闭均为拟配。"""
    # 主柱在 ±6、±16，两面同缝，窗边框不代柱。上层南口仍接原登楼线。
    for side in (-1,1):
        for i in (7,8,9):
            u=side*i
            t.put(u,70,4,INK)
            t.put(u,71,4,"dark_oak_slab")
            t.fill(u,72,4,u,74,4,"air")
            t.put(u,75,4,"dark_oak_fence")
            t.fill(u,79,4,u,83,4,"air")
            t.put(u,84,4,"dark_oak_fence")
            # 背汊只在低槛上方透空，不由北面下水。
            t.put(u,79,-7,INK)
            t.fill(u,80,-7,u,83,-7,"air")
            t.put(u,84,-7,"dark_oak_fence")
        jamb=10*side
        t.fill(jamb,71,4,jamb,75,4,"dark_oak_log")
        for v in (-7,4):
            t.fill(jamb,80,v,jamb,84,v,"dark_oak_log")
        for u in (6*side,jamb):
            face="west" if u in (-10,6) else "east"
            t.fill(u,79,5,u,83,5,"spruce_trapdoor[open=true,facing="+face+"]")
        # 廊灯居三格开口中线。短梁两头入内外檐，灯下净高五格。
        u=side*8
        t.fill(u,86,5,u,86,6,"dark_oak_log[axis=z]")
        t.put(u,85,6,INK)
        t.put(u,84,6,"lantern[hanging=true]")
    # 次间内沿设坐凳，不以通用乐器推定此处曾演乐。
    for u in (-13,-12,-11):
        t.seat(u,70,-3,2,"spruce")
    for u in (10,11,12):
        t.seat(u,79,1,2,"spruce")


def bend_foot174(A,low,ox=0,oz=0):
    """展品三，两屋折墙与框南低石。阶面、压顶及石脚形态推拟。"""
    from blockstates import sid
    edits={}
    def put(x,y,z,after,was="air"):
        p=(x,y,z)
        assert p not in edits,p
        edits[p]=(sid(was),sid(after))

    turf="grass_block[snowy=false]"
    # 大屋东南与小屋西南之间原墙一线两折。就台明高差收两面墙脚，不另开门。
    bends=((3376,2118),(3376,2111))
    ends=((3353,2118),(3387,2111))
    spine=([(x,2118) for x in range(3352,3377)]+
           [(3376,z) for z in range(2112,2118)]+
           [(x,2111) for x in range(3376,3389)])
    for x,z in spine:
        put(x,68,z,"andesite" if (x,z) in ends+bends else "tuff",turf)
    for x,z in ends+bends:
        put(x,70,z,"smooth_stone","white_terracotta")
    for x,z in ((3377,2119),(3375,2110)):
        put(x,72,z,"deepslate_tile_slab")
    for (x,z),step in zip(ends,(1,-1)):
        for k in (-1,1):
            put(x,68,z+k,"tuff",turf)
            put(x+step,68,z+k,"andesite",turf)
            put(x+step,69,z+k,"polished_andesite_slab")

    # 小框以南墨笔只据方向与外伸范围。借原岸两肩石脉散收，保留五列旧阶及原水线。
    for side in (-1,1):
        a,b,c,d,e,f=(3307+side*j for j in (3,4,5,6,7,9))
        put(a,67,2171,"tuff","dirt")
        put(a,68,2171,"andesite",turf)
        put(b,68,2172,"tuff",turf)
        put(c,68,2169,"mossy_cobblestone","mossy_cobblestone_slab")
        put(c,68,2170,"tuff",turf)
        put(c,68,2171,"andesite" if side<0 else "tuff",turf)
        put(c,67,2172,"tuff",turf)
        put(c,68,2172,"mossy_cobblestone_slab")
        put(d,67,2171,"tuff",turf)
        put(d,68,2171,"andesite_slab")
        put(e,67,2170,"andesite",turf)
        put(e,68,2170,"andesite_slab" if side>0 else "mossy_cobblestone_slab")
        put(f,67,2171,"mossy_cobblestone_slab")
    # 低处只在干岸退半级。两端错开苔石，不铺水底。
    put(3302,67,2173,"tuff",turf)
    put(3302,66,2174,"andesite",turf)
    put(3302,67,2174,"andesite_slab")
    put(3304,67,2174,"andesite_slab","tuff")
    put(3305,66,2174,"andesite",turf)
    put(3310,66,2174,"tuff","dirt")
    put(3310,67,2174,"andesite_slab","stone")
    put(3301,67,2173,"andesite_slab",turf)
    put(3313,67,2173,"mossy_cobblestone_slab","andesite")
    put(3316,66,2171,"andesite",turf)
    pending=[]
    for (x,y,z),(prior,value) in edits.items():
        p=(z-oz,y-low,x-ox)
        if A[p]==value:continue
        if A[p]!=prior:raise ValueError(("北岸折墙与小台",x,y,z,int(A[p]),prior))
        pending.append((p,value))
    for p,value in pending:A[p]=value
    return len(pending)


def _north_shore_rooms134(b):
    """图录588展品3。松风萝月以东两座横屋用一折墙相接，北面不围死。"""
    # 两个三开间轮廓。大屋前后檐有窄带，小屋进深较浅。屋面、采光和踏道推拟。
    house(b,899,815.75,25,15,3,None,roof="juan",porch=True)
    house(b,913,814.75,17,9,3,None,roof="gable",style="service",h=7)
    # 泥墙南段接大屋东南角，东段抵小屋西南角。瓦口收在两房檐下。
    for a,c,u,v in ((3353,2118,3376,2118),(3376,2118,3376,2111),
                    (3376,2111,3387,2111)):
        wall(b,a,69,c,u,v,height=4)
    # 两明间南阶各接旧甬道，墙外可走，墙内从西房后檐绕到小屋背后。
    for x,s,t in ((3340,2121,2124),(3396,2114,2116)):
        b.fill(x-1,68,s,x+1,68,t,"andesite")
    # 沿南墙留窄散水，与旧路相接处不覆盖原铺石。
    for x in range(3342,3372):
        for z in (2120,2121):
            if b.get(x,68,z) is None and (z==2121 or x>3344):
                b.set(x,68,z,STONE if z==2120 else "andesite")
    b.fill(3339,68,2100,3378,68,2101,"andesite")
    b.fill(3377,68,2099,3397,68,2100,"andesite")
    # 临水小框与石脚取地盘的西南位置。只做低台，南沿在原水线以内收口。
    t=Room(b,3307,2166,"s")
    t.fill(-4,66,-4,4,67,4,"tuff")
    t.fill(-4,68,-4,4,68,4,PALE)
    t.fill(-3,68,-3,3,68,3,"andesite")
    for side in (-1,1):
        t.fill(4*side,69,-3,4*side,69,3,"stone_brick_slab")
        for row in (-4,4):
            t.put(4*side,69,row,STONE)
        for dx,dist in ((3,6),(4,5),(5,3)):
            t.fill(dx*side,65,dist,dx*side,67 if dx!=4 else 68,dist,"tuff")
            t.put(dx*side,68 if dx!=4 else 69,dist,"mossy_cobblestone_slab")
    # 末阶以原岸草皮高程落脚，防自动整地抬起两侧台阶之间的泥面。
    b.land(3305,2172,3309,2174,66)
    for j,h in ((5,68),(6,67)):
        t.fill(-2,65,j,2,h-1,j,"andesite")
        t.fill(-2,h,j,2,h,j,"stone_brick_stairs[facing=north]")
    # 顺已有缓脊铺三格，南北以两道半级衔接，保留东西坡脚。
    t.fill(-1,68,-33,1,68,-5,"andesite")
    t.fill(-1,69,-30,1,69,-11,"andesite")
    for j,face in ((-31,"south"),(-10,"north")):
        t.fill(-1,69,j,1,69,j,"andesite_stairs[facing="+face+"]")

    # 汊南小丘向东北内收，接旧石而不堵汊。背后留出横屋北阶与旧路。
    for x,z,rise in ((3426,2140,3),(3427,2139,3),(3428,2139,2),(3429,2139,1),
                     (3430,2138,2),(3431,2138,2),(3432,2138,2),(3433,2138,1),
                     (3434,2138,1),(3435,2138,1),(3436,2139,1)):
        for dz in range(rise):
            h=68+rise-dz
            if b.get(x,69,z+dz) is not None:
                continue
            b.fill(x,66,z+dz,x,h-1,z+dz,"tuff")
            b.set(x,h,z+dz,("moss_block","mossy_cobblestone","andesite")[(x+dz)%3])

    # 东厅原有五间，保留开敞面和埠。按地盘南北内线补次梁和内柱，明间不落柱。
    for z in (2121,2127):
        b.fill(3622,76,z,3650,76,z,"dark_oak_log[axis=x]")
        for x in (3622,3627,3633,3639,3645,3650):
            b.set(x,70,z,PALE)
            b.fill(x,71,z,x,74,z,RED)
            b.set(x,75,z,GREEN)
        for x in (3623,3626,3628,3632,3640,3644,3646,3649):
            b.set(x,75,z,"cyan_terracotta")


def east_edges171(A,low,ox=0,oz=0):
    """北岸东厅。展品三横屋两端折线。檐下承托和低岸半石系推拟，未据以定层数。"""
    from blockstates import sid
    edits={}
    def put(x,y,z,after,was="air"):
        p=(x,y,z)
        assert p not in edits,p
        edits[p]=(sid(was),sid(after))

    # 顺五分格接两山。端木从原柱顶外挑一格，连接南北两排檐下旧挑头。
    for x,side in ((3621,"east"),(3651,"west")):
        for z in range(2118,2131):
            put(x,76,z,"dark_oak_log[axis=z]")
        for z in (2119,2121,2127,2129):
            put(x,75,z,"dark_oak_stairs[half=top,facing="+side+"]")
        for z in (2120,2121,2127,2128):
            put(x,77,z,"cyan_terracotta")
        for z in range(2122,2127):
            put(x,78,z,"dark_oak_log[axis=z]")
        put(x,79,2124,"dark_oak_log[axis=x]")
        for z,face in ((2117,"south"),(2131,"north")):
            put(x,76,z,"dark_oak_stairs[half=top,facing="+face+"]")
    for z in (2118,2130):
        for a,b in ((3622,3627),(3627,3633),(3633,3639),(3639,3645),(3645,3650)):
            for x in range(a+2,b-1):
                put(x,76,z,"dark_oak_slab[type=top]")

    # 两汊留水。低岸各转一级上台，东端沿原坡回折，西端接山脚。
    turf="grass_block[snowy=false]"
    for u,v in ((3630,3631),(3642,3641),(3651,3650)):
        put(u,67,2132,"tuff","coarse_dirt" if u==3651 else turf)
        put(u,68,2132,"andesite_slab")
        put(u,68,2131,"andesite",turf)
        if v!=3650:put(v,68,2131,"tuff",turf)
        put(v,69,2131,"polished_andesite_slab")
    put(3618,67,2126,"tuff",turf)
    put(3618,68,2126,"andesite_slab")
    # 正阶仍宽五格，两旁端木上各加半级，顺原梁落到埠板。
    for x in (3633,3639):put(x,69,2131,"spruce_slab")
    pending=[]
    for (x,y,z),(prior,value) in edits.items():
        p=(z-oz,y-low,x-ox)
        if A[p]==value:continue
        if A[p]!=prior:raise ValueError(("北岸东厅",x,y,z,int(A[p]),prior))
        pending.append((p,value))
    for p,value in pending:A[p]=value
    return len(pending)


def north_gap179(A,low,ox=0,oz=0):
    """北岸东口。展品三纵屋三格和北颈，短跨构造为兼顾现存水带的推拟。不接南桥。"""
    from blockstates import sid
    cells={}
    def put(x,y,z,v,was="air"):
        assert (x,y,z) not in cells,(x,y,z)
        cells[x,y,z]=sid(was),sid(v)
    half="andesite_slab"
    cut="polished_andesite"
    ash="stone_bricks"
    lime="white_terracotta"
    oak="dark_oak_log[axis=z]"
    tie="dark_oak_log[axis=x]"
    post="stripped_spruce_log"
    # 原坡顶与水边各一踏。两端收止原岸，旧路外不平山，不填水角。
    put(3702,69,2121,half)
    put(3731,69,2155,half)
    for x in range(3728,3733):
        side=x in (3728,3732)
        if x not in (3730,3731):put(x,68,2158,ash)
        put(x,69,2158,cut if side else half)
        for z in (2159,2160,2179,2180):
            if x==3732 and z in (2160,2179):put(x,67,z,"andesite")
            if not (z==2179 and x==3728 or z==2180 and x<=3730):put(x,68,z,ash)
            put(x,69,z,cut)
        if x>=3730:put(x,69,2181,"andesite")
        for z in range(2161,2179):
            put(x,69,z,oak if side else "spruce_planks")
            if z==2169:put(x,68,z,tie)
            elif side or x==3730:put(x,68,z,oak)
        if not side:continue
        # 两桩止于原床，桩间保留前后水层，横梁高于常水两层。
        for y in range(64,68):
            put(x,y,2169,"dark_oak_log","water" if y<=65 else "air")
        for z in range(2159,2181):
            if z in (2159,2164,2169,2175,2180):
                put(x,70,z,post)
                put(x,71,z,"dark_oak_slab")
            else:put(x,70,z,"spruce_fence[north=true,south=true]")
    # 南坡，六级散踏，剪低枝两叶留过头净空。
    for y,z in enumerate((2183,2185,2187,2189,2192,2197),70):
        put(3730,y,z,half)
    for z in (2184,2185):
        put(3730,73,z,"air","oak_leaves[distance=1,persistent=true,waterlogged=false]")
    # 原幅 U2134..2152 V308..337。沿西内线留廊，三格共一脊。顺冻结山坡落脚。
    for x,north in enumerate((0,0,0,0,1,3,5,6,7,7,8,9,10),3767):
        south=(0,0,0,0,0,0,0,1,2,4,5,6,7)[x-3767]
        for z in range(2208,2229):
            if z<2208+north or z>=2229-south:put(x,75,z,ash)
            if x>=3777 and z<2210+(x>=3778):put(x,74,z,"andesite")
            put(x,76,z,cut if x in (3767,3779) or z in (2208,2228) else
                "andesite" if x<=3771 or x==3778 or z in (2209,2227) else "spruce_planks")
    for z in range(2217,2220):put(3766,76,z,"polished_andesite_slab")
    # 檐口向北续短线至山脚。高度和墙帽只作素短垣意，不推为另一门房。
    for z in range(2200,2208):
        if 2201<=z<=2203:put(3768,75,z,"andesite")
        put(3768,76,z,ash)
        put(3768,77,z,lime)
        put(3768,78,z,lime)
        put(3768,79,z,"deepslate_tile_slab")
    for y in range(77,80):put(3768,y,2208,ash if y==77 else lime if y==78 else "deepslate_tile_slab")
    axes=(2209,2215,2221,2227)
    for z in range(2209,2228):
        for x in (3768,3771,3778):
            put(x,81,z,oak)
            if z in axes:
                for y in range(77,81):put(x,y,z,post)
            elif x==3768:
                if z in (2210,2214,2222,2226):
                    put(x,80,z,"spruce_stairs[facing="+("north" if z in (2210,2222) else "south")+",half=top]")
            elif x==3771 and 2217<=z<=2219:
                put(x,80,z,"stripped_dark_oak_log[axis=z]")
            elif z in (2212,2224) or x==3778 and z==2218:
                for y in range(77,81):put(x,y,z,post)
            elif x==3771 and z in (2216,2220):
                for y in range(77,81):put(x,y,z,"dark_oak_planks")
            else:
                put(x,77,z,"spruce_planks")
                for y in (78,79):put(x,y,z,"white_stained_glass_pane[north=true,south=true]")
                put(x,80,z,"stripped_spruce_log[axis=z]")
        if z in axes:
            for x in range(3769,3778):
                if x!=3771:put(x,81,z,tie)
                if z in (2209,2227) and x>=3772:
                    for y in range(77,81):put(x,y,z,ash if y==77 else lime)
        if z in (2215,2221):
            put(3770,80,z,"lantern[hanging=true]")
            put(3775,80,z,"lantern[hanging=true]")
        if z in (2211,2212,2213,2223,2224,2225):
            put(3777,77,z,"dark_oak_stairs[facing=east]")
    # 四架横梁通至西廊，山面逐层收分。每层屋皮在升折处加内瓦，脊线不悬空。
    for z in range(2208,2229):
        for x in range(3767,3780):
            r=abs(x-3773)
            top=82+(6-r)//2
            if z in axes or z in (2208,2228):
                for y in range(82,top):put(x,y,z,tie if z in (2215,2221) else lime if z in (2209,2227) else "deepslate_tiles")
            elif not r%2 and r<6:put(x,top-1,z,oak)
            put(x,top,z,"deepslate_tiles")
            if r%2:put(x,top+1,z,"deepslate_tile_slab")
            if not r:put(x,86,z,"deepslate_brick_slab")
    pending=[]
    for (x,y,z),(prior,value) in cells.items():
        p=(z-oz,y-low,x-ox)
        if A[p]==value:continue
        if A[p]!=prior:raise ValueError(("北岸东口",x,y,z,int(A[p]),prior))
        pending.append((p,value))
    for p,value in pending:A[p]=value
    return len(pending)


def _north_hall_returns166(b):
    """展品3东段五格。檐内双线到两端，梁枋与南踏步承托按旧结构拟配。"""
    # 两山四柱间收枋，前后檐各留一格通行。两盏吊灯的挂点改用同向通梁。
    for x in (3622,3650):
        for z in (2120,2128):
            b.set(x,75,z,"dark_oak_log[axis=z]")
        b.fill(x,75,2122,x,75,2126,"dark_oak_log[axis=z]")
    for x in (3627,3645):
        b.set(x,76,2124,"dark_oak_log[axis=z]")
    for x in (3634,3638):
        b.set(x,75,2121,"cyan_terracotta")
    # 旧南阶在木埠上方，两侧桩头仍立。收掉石面和埠根横木间夹入的草泥。
    b.fill(3634,68,2130,3638,68,2130,PALE)


def northbank(b):
    house(b,867,826,35,13,5,"view",openhall=True,roof="juan")
    land(b,920,824,930,829)
    # 588 展品3汊南按三格分间，原外包与东侧登楼线不动。
    t=house(b,925,827,33,15,3,None,up=True)
    _north_loggia(t)
    house(b,973,819,29,11,5,"tea",openhall=True,roof="juan")
    minor(b,954,815,25,9,"guards",n=5)
    path(b,(835,815),(858,818),(866,819),(884,821),(907,819),(909,818),
         (918,817.5),(926,817.5),(934,818),(937,818),(947,812),(968,813),(977,815),(989,813),(1004,813))
    for u,v in ((867,826),(925,827),(973,819)):
        if u!=925:
            path(b,(u,v),(u,v-6))
        _north_pier(b,u,{867:831,925:832,973:820}[u])
        if u!=925:
            rock(b,u-9,v-4,6,8)
            tree(b,u+7,v-1,"spruce")
    _north_inlet(b,t)
    _north_shore_rooms134(b)
    _north_hall_returns166(b)
    # 北岸西端敞厅明间，留三格踏道衔接原埠。
    path(b,(867,828.25),(867,830.75),w=3)
    # 会心处与北夹岸值房。
    house(b,839,859,25,11,5,"view",f="e",openhall=True)
    minor(b,832,808,25,9,"guards",n=5)
    minor(b,833,836,31,11,"store",n=5)
    # 道光二十八年后湖改准底。会心处所在夹岸折上北路，
    # 南北两段沿狭地脊通过，东侧在离岸数格处转折，不截断西湖汊。
    path(b,(832,811),(828,816),(828,829),(833,836),(833,843),
         (837,849),(837,855),(839,859),w=3)
    path(b,(833,838),(842,838),(853,832),(859,830),(865,829),w=3)
    tree(b,835,852,"oak")
    # 会心处背山面水。保留原来的山坡高位，先下一级再登台。
    x,z=P(839,859)
    b.land(x-18,z-1,x-16,z+1,69)
    b.fill(x-15,69,z-1,x-15,69,z+1,"stone_brick_stairs[facing=west]")
    b.fill(x-15,68,z-1,x-8,68,z+1,"andesite")


def _tianxin_arch(b):
    """天心水面岛东南单券，570 页169、4 图2-2B-86。券宽与踏步为依河拟配。"""
    # 两期底图以夹溪区分岛东岸和敷春堂西山。自抱厦南下，折东越溪，
    # 西山脚转入原路。石桥与更北的涵秋馆南桥分属两个水口。
    path(b,(935,997.5),(940,997.5),(943,997),
         (946,998),(949,1002.5),(951,1002.5))
    path(b,(960,1002.5),(963,1002.5),(965,1001),(967,1000))
    x,z=P(955.5,1002.5)
    # 临水翼墙由券脚折向溪岸，满砌到水底；明券中间不落墩。
    b.water(x-7,z-4,x+7,z+4)
    for s in (-1,1):
        for r in (-1,1):
            for j in range(5):
                a=x+s*(8+j)
                c=z+r*(5+j)
                b.water(x,c,a-s,c)
                b.fill(a,61,c,x+s*13,67,c,STONE)
                b.fill(a,68,c,a+s,68,c,"polished_andesite")
                if j<4:
                    b.fill(a+s*2,68,c,x+s*13,68,c,"andesite")
                if j<3:
                    b.fill(a,69,c,a+s,69,c,PALE if j<2 else "smooth_stone_slab")
    # 单孔十五格。两面浅石券圈顺内弧收至拱顶，不把跨河爬升做成满坡土堤。
    for i in range(-18,19):
        a=x+i
        k=abs(i)
        up="east" if i<0 else "west"
        out="west" if i<0 else "east"
        # 图2-2B-86的内券近半圆。按既有十五格水口收券腹，两肩用半级咬合。
        # 保留中部五列、券脚水下岸石与踏跺面。首降半级用平板，不反齿。
        spring=(73,73,73,73,73,72,71,69)[k] if k<8 else (61 if k<=12 else 68)
        level=68+min(7,(18-k)//2)
        riser=4<=k<=16 and k%2==0
        if spring<level:
            b.fill(a,spring,z-4,a,level-1,z+4,STONE)
        if k<8:
            b.fill(a,spring,z-4,a,spring,z+4,"andesite")
            if k==3:
                b.fill(a,spring-1,z-4,a,spring-1,z+4,"andesite_slab[type=top]")
            elif 4<=k<=7:
                b.fill(a,spring-1,z-4,a,spring-1,z+4,
                       f"andesite_stairs[facing={out},half=top]")
        for j in range(-4,5):
            c=z+j
            if abs(j)<4:
                if riser:
                    kind="stone_brick" if abs(j)==3 else "polished_andesite"
                    b.set(a,level,c,f"{kind}_stairs[facing={up}]")
                else:
                    b.set(a,level,c,STONE if abs(j)==3 else "polished_andesite")
                continue
            if k<=8:
                lo=66 if k==8 else spring
                b.fill(a,lo,c,a,min(level-1,lo+(2 if k>=7 else 1 if k>=5 else 0)),c,PALE)
                if k==3:
                    b.set(a,spring-1,c,"polished_diorite_slab[type=top]")
                elif 4<=k<=7:
                    b.set(a,spring-1,c,f"polished_diorite_stairs[facing={out},half=top]")
            # 望柱与短栏为通行拟补，不据遗址今貌断定旧栏做法。
            b.set(a,level,c,"polished_andesite")
            if k in (0,6,12,17):
                b.set(a,level+1,c,"chiseled_stone_bricks")
                b.set(a,level+2,c,"smooth_stone_slab")
            elif k<17:
                b.set(a,level+1,c,"andesite_wall")
    # 图2-2B-86所见券脚以上收边和低平石岸。用连贯的灰石带收住原有翼墙，
    # 不另占一格水口。照片不足以逐块判别旧石和近代缝补。
    for s in (-1,1):
        for r in (-1,1):
            for j in range(5):
                a=x+s*(8+j)
                c=z+r*(5+j)
                b.fill(a,66,c,a+s,66,c,"andesite")
                b.set(a,67,c,"polished_andesite")
            b.fill(x+s*9,66,z+r*4,x+s*12,66,z+r*4,"andesite")
            b.fill(x+s*9,67,z+r*4,x+s*12,67,z+r*4,"polished_andesite")
    # 西北低岸原有两道整格陡坎。保留草岸各层，分置两块低石供近看桥券。
    # 只是游戏落脚处，不能据此认定原建登船台或石阶。
    b.land(x-10,z-19,x-8,z-14,66)
    b.land(x-14,z-19,x-11,z-16,67)
    b.land(x-15,z-15,x-11,z-14,67)
    b.set(x-9,66,z-19,"coarse_dirt")
    b.set(x-10,67,z-15,"andesite_slab")
    b.set(x-16,68,z-15,"andesite_slab")


def _tianxin_west_plank132(b):
    """故宫书00004168：木板橋点线经天心水面殿南，另由东南石橋出。"""
    # 以西汊的两段相向岸线定桥口。样097-2、086-4只取横口方向。
    # 水宽按原河床20格，保留原汊，不因梁、栏与桥台的投影向外自动补岸。
    z = 2835
    b.water(3391, z-5, 3410, z+5)

    # 纵梁在横枕上，桩顶两枕间留十格明水。宽度、桩距、木色、栏式均推拟。
    for x in (3395, 3406):
        for side in (-2, 2):
            b.fill(x, 63, z+side, x, 67, z+side, "stripped_spruce_log")
        b.fill(x, 68, z-3, x, 68, z+3, "stripped_dark_oak_log[axis=z]")
        for s in (-1, 1):
            b.set(x, 67, z+s, "dark_oak_stairs[half=top,facing="+("north" if s<0 else "south")+"]")
    for v in (-2, 0, 2):
        b.fill(3387, 69, z+v, 3414, 69, z+v, "dark_oak_log[axis=x]")
    for x in range(3387, 3415):
        if x in (3388, 3395, 3406, 3413):
            b.fill(x, 70, z-2, x, 70, z+2, "stripped_spruce_log[axis=z]")
        else:
            b.fill(x, 70, z-2, x, 70, z+2, WOOD)
        for v in (-2, 2):
            if x in (3387, 3395, 3406, 3414):
                b.set(x, 71, z+v, "stripped_dark_oak_log")
                b.set(x, 72, z+v, "spruce_slab")
            else:
                b.set(x, 71, z+v, "spruce_fence")

    # 石枕只坐原陆地。翼石两侧收分，木板一直挑过低滩，不拿砖柱封汊。
    for x, s in ((3390, -1), (3411, 1)):
        for j in range(5):
            a = x + j*s
            for v in range(-2, 3):
                if j == 0 and abs(v) == 2:
                    continue
                b.fill(a, 66, z+v, a, 67, z+v, "tuff" if abs(v)==2 else STONE)
                b.set(a, 68, z+v, "andesite" if j<3 else "polished_andesite")
                if j == 4:
                    b.fill(a, 69, z+v, a, 70, z+v, "polished_andesite")
            if j in (1, 3):
                for v in (-3, 3):
                    b.set(a, 66, z+v, "mossy_cobblestone")
                    b.set(a, 67, z+v, "andesite_slab" if j==1 else "andesite")

    # 衔接桥西南北旧路和岛内西折径，保留两段土冈的高低。每列三格，
    # y 记该列铺面或踏步所在层，半级用实际朝向的踏步。
    def tread(x, mid, y, face=None):
        for v in (-1, 0, 1):
            a = mid+v
            if (x, y, a) in b.blocks:
                continue  # 旧曲径的铺心与收边都留在原位
            b.fill(x, y+1, a, x, y+3, a, "air")
            if 3322<=x<=3353:
                b.set(x, 67, a, "dirt")
            if y>68:
                b.fill(x, 68, a, x, y-1, a, "dirt")
            if face:
                b.set(x, y, a, "andesite_stairs[facing="+face+"]")
            elif not v or y>68:
                b.set(x, y, a, "andesite" if (x+v)%7 else "polished_andesite")
            else:
                b.set(x, y, a, "coarse_dirt" if (x+v)%4 else "gravel")
    # 上坡列与下坡列成对列出。桥两边各向山口缓起，不把山脊切平。
    for x in range(3300, 3386):
        mid = 2833 + (x>=3318) + (x>=3345) + (x>=3356) - (x>=3377)
        y = 68 + (x>=3350) + (x>=3358) + (x>=3363) - (x>3379)
        face = "east" if x in (3350,3358,3363) else "west" if x==3379 else None
        tread(x, mid, y, face)
    for x in range(3416, 3441):
        y = 70 + (x>=3421) - (x>3426) - (x>3429) - (x>3433)
        face = "west" if x in (3426,3429,3433) else "east" if x==3421 else None
        tread(x, z+(x>=3434), y, face)

    # 旧石组压住南侧铺路两格，顺原有五格石脊东西落阶，石身及临水面均不削。
    for a, s, face in ((3462,1,"east"), (3470,-1,"west")):
        for v in (2838,2839):
            if (a, 68, v) not in b.blocks:
                b.set(a, 68, v, STONE)
            b.set(a, 69, v, "andesite_stairs[facing="+face+"]")
            b.set(a+s, 69, v, "andesite")
            b.set(a+s, 70, v, "andesite_stairs[facing="+face+"]")
    b.fill(3458, 68, 2838, 3460, 68, 2838, "andesite")
    b.set(3461, 68, 2839, "andesite")
    # 只保护石组南趾原有的五格浅水，免得两列踏步触发岸线外推。
    b.water(3459, 2840, 3460, 2840)
    b.water(3461, 2841, 3463, 2841)


def _tianxin_banks(b):
    # 样097-2、样086-4均见南面一湾水夹在两道细颈之间，北隔水望庄严法界。
    # 沿用北岸山门前原路，收短原通堤，两端向水收分。
    x,z=P(935,964)
    for j in range(29):
        w=round(29*(1-(j/30)**2)**.5)
        b.land(x-w,z+j,x+w,z+j)
    x,z=P(935,989)
    for j in range(23):
        w=round(21*(1-(j/23)**2)**.5)
        b.land(x-w,z-j,x+w,z-j)
    land(b,930,989,940,990)
    path(b,(935,984.5),(935,991))
    tree(b,932,967,"oak")
    tree(b,938,985.5,"oak")
    # 岛南两角接小径，西折入林，东经山脚通桥。内湾不填，给玩鹤亭留出水面。
    path(b,(935,997.5),(932,997.5),(928,997),(926,996.5),
         (924,997),(922,999),(921,1002),w=3)
    _tianxin_arch(b)
    _tianxin_west_plank132(b)


def links(b):
    _tianxin_banks(b)
    # 涵秋馆南端与寝宫西北山口，桥位和券数按两岸距离推定。
    bridge(b,965,971,965,987,w=9,rise=5,treads=True)
    path(b,(965,969),(965,971),w=7)
    path(b,(965,987),(970,990),(980,990),(987,985),(1001,982),(1013,982),(1017,985))
    # 曲水旁的园路，仅连接已判明的同岸建筑。
    path(b,(965,988),(967,1000),(973,1012),(981,1032),(992,1048),(1006,1065),(1013,1064))
    path(b,(992,1048),(996,1039),(1001,1038))
    path(b,(1020,1054),(1031,1054),(1034,1050),(1040,1048))
    path(b,(894,940),(902,947),(905,955),(900.75,956),(900.75,957))
    path(b,(875,936),(883,936),(885,940))
    path(b,(841,927),(847,935),(854,936))
    path(b,(771,934),(784,935),(786,938))
    bridge(b,786,938,795,938,rise=1,wood=True,treads=True)
    path(b,(810,981),(805,991),(795,998),(788,1007))
    path(b,(790,1017),(806,1016),(826,1008))
    path(b,(755,1056),(761,1046),(770,1033),(780,1024),(784,1018))
    path(b,(807,1135),(825,1130),(840,1120),(851,1102),(860,1074),(866,1063))
    path(b,(866,1058),(874,1061),(884,1062),(893,1062),(902,1062))
    # 588卷首及图版3两池间桥，样086-4、151与图2-2B-1对正寺北院门。
    # 原X3356在轴线以东四十格，桥端及北山引道随桥西收，原桥身、踏步尺寸不变。
    bridge(b,893,1045,893,1057,rise=2,treads=True)
    path(b,(893,1057),(893,1062))
    path(b,(893,1045),(893,1034),(891,1012),(888,995),(891,984))
    bridge(b,891,975,891,984,rise=2,treads=True)
    path(b,(891,975),(893,970))
    path(b,(690,1103),(686,1101),(686,1098))
    path(b,(933,908),(935,905),(940,903),(947,897))
    # 登舟踏跺和小石岸。御舟靠岸点不立实体船。
    path(b,(994,1092),(1001,1085),(1009,1085))
    dock(b,994,1092,"w")
    path(b,(1004,813),(1011,814))
    dock(b,1011,814,"e")


def build(b):
    for fn in (entrance,palace,jianbi,temple,chengxin,west_temple,west_tower,
               west_islands,xishuang,books,rain,spring,opera,dharma,autumn,phoenix,
               dew,northbank,links):
        fn(b)
    # 按总图 84–105 顺序登记，所有修路和架桥完成后定位。
    eye(b,"绮春园大宫门",1025,1120)
    eye(b,"敷春堂",1020,1034)
    eye(b,"鉴碧亭",956,1065,70)
    eye(b,"正觉寺",893,1127)
    eye(b,"澄心堂",775,1141.5)
    eye(b,"河神庙",696,1202)
    eye(b,"畅和堂",690,1133)
    eye(b,"绿满轩",685,1091)
    eye(b,"招凉榭",611,1030.75)
    eye(b,"绮春园·别有洞天",755,1056)
    eye(b,"云漪馆",788,1018.75)
    eye(b,"含晖楼",688,975)
    eye(b,"延寿寺",741,937.75)
    eye(b,"四宜书屋",810,952)
    eye(b,"生冬室",867,937.5)
    eye(b,"春泽斋",867,901)
    eye(b,"展诗应律",919,901)
    eye(b,"庄严法界",935,951.75)
    eye(b,"涵秋馆",973,909)
    eye(b,"凤麟洲",1037,894)
    eye(b,"承露台",998,890)
    eye(b,"松风萝月",867,826,70)
