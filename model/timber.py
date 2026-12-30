"""Shared Qing timber buildings. All sizes in blocks, y is the foundation bottom."""
from functools import lru_cache
from math import cos, sin, pi, hypot, ceil

_DIR = ("south", "west", "north", "east")
_V = ((0,1), (-1,0), (0,-1), (1,0))
_TILES = {
    "gray": ("deepslate_tiles", "deepslate_tile", "polished_deepslate"),
    "black": ("polished_blackstone_bricks", "polished_blackstone_brick", "polished_blackstone"),
    "green": ("dark_prismarine", "dark_prismarine", "prismarine_bricks"),
    "yellow": ("cut_sandstone", "cut_sandstone", "yellow_terracotta"),
    "blue": ("warped_planks", "warped", "blue_terracotta"),
}
_C = {
    # column, beam, painted work, floor, stone, upstairs wood
    "palace": ("red_terracotta","stripped_mangrove_log","cyan_terracotta","polished_andesite","smooth_quartz","spruce_planks"),
    "temple": ("red_terracotta","stripped_mangrove_log","dark_prismarine","polished_andesite","smooth_sandstone","dark_oak_planks"),
    "garden": ("stripped_mangrove_log","dark_oak_log","cyan_terracotta","stone_bricks","smooth_stone","spruce_planks"),
    "study": ("stripped_warped_stem","spruce_log","dark_prismarine","spruce_planks","smooth_stone","spruce_planks"),
    "service": ("stripped_spruce_log","dark_oak_log","spruce_planks","stone_bricks","andesite","spruce_planks"),
}
def _bounds(w):
    return -((w-1)//2), w//2

def _grid(a,b,n):
    n = max(1,min(n,(b-a)//3))
    if n%2==0:
        n -= 1
    # A slightly wider central bay, symmetric even when the span is indivisible.
    half = n//2
    left = [round((b-a)*i/(n+0.27)) for i in range(half+1)]
    return [a+i for i in left]+[b-i for i in reversed(left)]

def heights(y, base=2, h=None, levels=1, style="garden"):
    """Return (tuple of feet elevations, top roof tile datum). Pavilions use style='pavilion', base=1."""
    H = max(5, h if h is not None else dict(palace=10,temple=10,garden=8,study=7,service=6,pavilion=7).get(style,8))
    floors = tuple(y+max(0,base)+i*H for i in range(max(1,levels)))
    return floors, floors[-1]+H-1

class _Frame:
    """Local right and forward point east and south at the default rotation."""
    def __init__(self,b,x,z,facing):
        k = "swne".index(facing[0].lower())
        self.dirs = _DIR[k:]+_DIR[:k]
        self.a,self.c = _V[(k-1)%4]
        self.x,self.z,self.b = x,z,b

    def pt(self,u,v):
        return self.x+self.a*u-self.c*v, self.z+self.c*u+self.a*v

    def s(self,u,y,v,state):
        self.b.set(self.x+self.a*u-self.c*v,y,self.z+self.c*u+self.a*v,state)

    def f(self,u,y,v,r,t,q,state):
        x,z = self.pt(u,v)
        X,Z = self.pt(r,q)
        self.b.fill(x,y,z,X,t,Z,state)

    def stairs(self,wood,i,top=False):
        return f"{wood}_stairs[facing={self.dirs[i]},half={'top' if top else 'bottom'}]"

    def beam(self,wood,along=0):
        axis = "xz"[abs(self.c)^along]
        return f"{wood}[axis={axis}]"

    def protect(self,u,v,lo,hi):
        """Keep later shared galleries/walls out of this passage on this B only."""
        routes = getattr(self.b,"_timber_routes",None)
        if routes is None:
            self.b._timber_routes = routes = {}
        routes.setdefault(self.pt(u,v),[]).append((lo,hi))

def _busy(routes,x,z,lo,hi):
    spans = routes.get((x,z))
    return spans and any(a<=hi and b>=lo for a,b in spans)

_LAMP = "lantern[hanging=true]"

def _hang(b,x,y,z):
    """Use a fresh lamp seat only. A crossing may already carry another light."""
    old = b.get(x,y,z)
    if old not in (None,"air",_LAMP) or b.get(x,y-1,z)==_LAMP:
        return
    support = b.get(x,y+1,z)
    if support and support.split("[",1)[0].endswith(("_log","_planks","_sandstone","_terracotta","_prismarine")):
        b.set(x,y,z,_LAMP)

def _underbeam(t,u,y,v,mat):
    """Retain a gallery's solid suspension point where the eave meets it."""
    x,z=t.pt(u,v)
    if t.b.get(x,y-1,z)==_LAMP:
        return
    t.b.set(x,y,z,mat)


def _rise2(j,R,rolled):
    # Twice the height: flatter at the eave and steeper higher up.
    if rolled:
        return round(.67*j+.45*j*j/R-.65*max(0,j-R+2))
    return round(.64*j+.63*j*j/R)

@lru_cache(96)
def _shell(w,d,o,roof,tile):
    """Return local tiles and gable infill. Heights are measured in half blocks."""
    a,b = _bounds(w)
    l,r = _bounds(d)
    # A rounded ridge and a half-hip are independent, as in 四十景·山高水长.
    hip = roof=="hip"
    xie = roof in ("xie","juan_xie")
    rolled = roof in ("juan","juan_xie")
    ox = o if hip or xie else (min(1,o) if rolled else 0)
    W,R = (w-1)//2+ox,(d-1)//2+o
    if hip:
        R = min(R,W)
    end = min(R-1,W-1,o+max(1,d//9)) if xie else (R if hip else 0)
    block,slab,ridge = _TILES.get(tile,_TILES["gray"])
    half,cap = slab+"_slab",slab+"_slab[type=top]"
    tiles,walls,finials,bedding = [],[],[],[]
    h2 = [_rise2(j,R,rolled) for j in range(R+1)]
    wing = min(o+1,5,W,R)
    for u in range(a-ox,b+ox+1):
        dx = min(u-a+ox,b+ox-u)
        for v in range(l-o,r+o+1):
            dz = min(v-l+o,r+o-v)
            j = min(dz,dx) if hip or dx<end else dz
            k = h2[j]
            if (hip or xie) and dx+dz<2*wing:
                k += round(min(R*.46,4)*(1-(dx+dz)/(2*wing))**2)
            # Four diagonal ridges, gable verges and the horizontal ridge.
            corner = (hip or xie) and dx==dz and dx<=end
            verge = not hip and dx==end and dz>=end
            spine = not rolled and j==R
            is_ridge = corner or verge or spine
            if is_ridge:
                k += 1 if not spine else 2
            mat = ridge if is_ridge else block
            tiles.append((u,k//2,v,mat if k%2 else half,
                          (block if not k%2 or is_ridge else cap) if k>=2 else None))
            if spine and k>=4:
                bedding.append((u,k//2-2,v))
            if not hip and dx==(end if xie else ox) and l<=v<=r:
                low = h2[end-1]//2 if xie and end else 0
                if k//2-1>low:
                    walls.append((u,v,low,k//2-2))
            if spine and dx==end and v==0 and not (hip and w<=d):
                finials.append((u,k//2,v,3 if u<0 else 1))
    return tiles,walls,finials,bedding

def _roof(t,E,w,d,o,roof,tile,style,cols):
    tiles,walls,finials,bedding = _shell(w,d,o,roof,tile)
    xie = roof in ("xie","juan_xie")
    wood,beam,paint,*_ = _C[style]
    a,b = _bounds(w)
    l,r = _bounds(d)
    ribs = set(cols)
    trim = {"yellow":"sandstone","green":"dark_prismarine","blue":"warped",
            "gray":"polished_deepslate","black":"polished_blackstone"}[tile]
    hipped = xie or roof=="hip"
    returned = hipped and o>=2 and w>=9 and d>=7 and style!="service"
    radius = (min(w,d)-1)//2+o
    rake = min(radius-1,o+max(1,d//9)) if xie else radius
    ridge = _TILES[tile][2]
    for u,k,v,mat,below in tiles:
        dx,dz = min(u-a,b-u)+o,min(v-l,r-v)+o
        if returned and dx==dz==0 and k and mat==ridge:
            # The highest edge of the short eave return faces outwards.
            mat = (_TILES[tile][1]+"_slab") if k>=2 else t.stairs(trim,1 if u<a else 3)
        if returned and below and mat.endswith("_slab") and (
                (xie and dx==rake and dz>=rake) or
                (dx==dz and dx<=rake) or
                (roof!="juan_xie" and v==0 and dx>=rake)):
            # Expose the ridge colour beneath a half-height cap.
            below = ridge
        if returned and 0<dx==dz<=o and below:
            below = t.beam(beam,1)
        t.s(u,E+k,v,mat)
        if below:
            t.s(u,E+k-1,v,below)
        if u in ribs and l<=v<=r and k>=2:
            t.s(u,E+k-2,v,t.beam(beam,1))
        if k and (v in (l-o,r+o) or (xie or roof=="hip") and u in (a-o,b+o)):
            # Trim the solid fascia at the turning eave. The upper half
            # remains full and the lower bearing points towards the post.
            support = ridge
            if returned and min(dx,dz)==0 and max(dx,dz)<=1:
                direction = (3 if u<a else 1) if dz==0 else (0 if v<l else 2)
                support = t.stairs(trim,direction,True) if dx==dz else t.stairs("dark_oak",direction,True)
            t.s(u,E+k-1,v,support)
    for u,v,lo,hi in walls:
        if hi>lo:
            t.f(u,E+lo,v,u,E+hi-1,v,"white_terracotta" if style!="service" else "stone_bricks")
        t.s(u,E+hi,v,wood if style in ("palace","temple") else paint)
        if hi>=lo+2:
            t.s(u,E+lo,v,t.beam(beam,1))
            if v==0:
                t.s(u,E+lo+1,v,"chiseled_sandstone")
    for u,k,v in bedding:
        t.s(u,E+k,v,_TILES[tile][0])
    # Small curled ridge ends. Avoid a forest of finials on modest garden roofs.
    if len(finials)==2 and style!="service" and w>=9:
        for u,k,v,side in finials:
            t.s(u,E+k,v,_TILES[tile][2])
            if style in ("palace","temple") and w>=23 and roof!="gable":
                # Outer bearing and an inward curl. The top slab has a full seat.
                t.s(u,E+k+1,v,t.stairs(trim,(side+2)%4,True))
                t.s(u,E+k+2,v,trim+"_slab")
            else:
                t.s(u,E+k+1,v,t.stairs(trim,side))
    # Principal rafters sit on the transverse beams. A ridge purlin ties the frames.
    R=(min(w,d) if roof=="hip" else d)
    rad=(R-1)//2+o
    top = _rise2(rad,rad,roof in ("juan","juan_xie"))//2
    if top>=3:
        inset = max(0,(d-1)//2) if roof=="hip" else (max(1,d//9) if xie else 0)
        if a+inset<=b-inset:
            t.f(a+inset,E+top-2,0,b-inset,E+top-2,0,t.beam(beam))
            for u in cols[1:-1]:
                if a+inset<u<b-inset:
                    t.f(u,E,0,u,E+top-3,0,wood)



def _steps(t,a,b,l,r,F,base,span,side_bays=()):
    for v,sign,i in ((l,-1,0),(r,1,2)):
        for c,width in ((0,span),*side_bays):
            for n in range(base):
                z = v+sign*(2+n)
                if n<base-1:
                    t.f(c-width,F-base,z,c+width,F-2-n,z,"stone_bricks")
                t.f(c-width,F-1-n,z,c+width,F-1-n,z,t.stairs("stone_brick",i))
                if base>1 and a<=c-width-1 and c+width+1<=b:
                    for j in (c-width-1,c+width+1):
                        t.f(j,F-base,z,j,F-1-n,z,"smooth_stone")

def _rise(t,a,b,l,r,f,H):
    """A straight or return stair inside the walls. Keep the centre aisle open."""
    def landing(u,v,feet):
        # A wall cap drawn before the stair can occupy the approach at head level.
        x,z=t.pt(u,v)
        walls=getattr(t.b,"_timber_walls",{})
        cap=walls.get((x,z))
        if cap and cap[0]+1>=feet and cap[1]<=feet+2:
            height,start,body,block,slab=cap
            for j in range(max(start+1,feet),min(height+1,feet+2)+1):
                state=body if j<height else (block if j==height else slab)
                if t.b.get(x,j,z)==state:
                    t.s(u,j,v,"air")
            # Only the projecting lip of the same wall, never a room fitting.
            for dx,dz in _V:
                if feet<=height<=feet+2 and (x+dx,z+dz) not in walls and t.b.get(x+dx,height,z+dz)==slab:
                    t.b.set(x+dx,height,z+dz,"air")
        t.protect(u,v,feet-1,feet+2)

    def step(u,v,i,direction):
        # During the half-step the body still overlaps the previous tread.
        # Open the extra row in the upper deck, stopping short of its fittings.
        top=min(f+i+3,f+H+1)
        t.f(u,f+i+1,v,u,top,v,"air")
        t.s(u,f+i,v,t.stairs("spruce",direction))
        t.protect(u,v,f+i-1,top)
        if i>0:
            t.s(u,f+i-1,v,t.stairs("dark_oak",(direction+2)%4,True))
        if i==0 or i==H-1:
            du,dv=_V[direction]
            if i==0: landing(u-du,v-dv,f)
            else: landing(u+du,v+dv,f+H)

    def turn(u,v):
        t.s(u,f+low-1,v,"spruce_planks")
        t.f(u,f+low,v,u,f+low+2,v,"air")
        t.protect(u,v,f+low-1,f+low+2)

    if r-l>=H+3 and b>=3:
        # Stair towards the front with a full landing at both ends.
        width = 2 if b>=5 else 1
        for j in range(width):
            for i in range(H):
                step(b-1-j,l+2+i,i,0)
        return

    low = H//2
    high = H-low
    if r-l>=high+3 and b>=4:
        # Two flights share a landing at the rear.
        for i in range(low):
            step(b-1,l+1+low-i,i,2)
        turn(b-1,l+1)
        turn(b-2,l+1)
        for i in range(high):
            step(b-2,l+2+i,low+i,0)
        return

    if b>=high+3 and l<=-3:
        # Shallow room, turn the staircase to run across the back.
        for i in range(low):
            step(b-1-low+i,l+1,i,3)
        turn(b-1,l+1)
        turn(b-1,l+2)
        for i in range(high):
            step(b-2-i,l+2,low+i,1)
        return

    # A tiny loft is reached by a fixed ladder rather than an unusably steep flight.
    t.f(b,f,l+1,b,f+H,l+1,"dark_oak_planks")
    t.f(b-1,f,l+1,b-1,f+H,l+1,f"ladder[facing={t.dirs[1]}]")
    t.s(b-1,f+H+1,l+1,"air")
    t.protect(b-1,l+1,f-1,f+H+1)
    t.protect(b,l+1,f,f+H)

def _room(t,a,b,l,r,f,e,style,m,multi):
    if b-a<8 or r-l<6:
        return
    # Furnish the left bay first; the stair and its approach occupy the opposite side.
    u = a+2
    if style=="study":
        t.f(a+1,f,l+1,a+1,min(e-2,f+2),0,"bookshelf")
        t.s(u,f,1,f"lectern[facing={t.dirs[0]}]")
        if a<=-7:
            t.f(u+1,f,0,u+3,f,0,"dark_oak_slab[type=top]")
            t.s(u+1,f+1,0,"flower_pot")
            t.s(u+2,f,-1,t.stairs("spruce",2))
    elif style=="service":
        t.f(a+1,f,l+1,a+1,f,0,"barrel")
        t.s(a+1,f,1,"crafting_table")
        t.s(u,f,l+1,"composter")
        if a<=-6:
            t.s(u,f,1,f"furnace[facing={t.dirs[3]}]")
    elif style in ("palace","temple") and a<=-6 and l<=-4:
        # Preserve the centre line through both doors by using two side bays.
        for sign in ((-1,) if multi else (-1,1)):
            c = sign*max(3,(-a)//2)
            t.f(c-1,f,l+1,c+1,f,l+3,"dark_oak_planks")
            t.f(c-1,f+1,l+1,c+1,min(f+3,e-2),l+1,"red_terracotta")
            t.s(c,f+2,l+1,"chiseled_sandstone")
            if style=="palace":
                t.s(c,f+1,l+2,t.stairs("dark_oak",2))
                for j in (-1,1):
                    t.s(c+j,f+1,l+2,"dark_oak_slab")
                    t.s(c+j,f+1,l+3,"red_carpet")
            else:
                t.s(c,f+1,l+2,"gold_block")
                t.s(c,f+1,l+3,"decorated_pot")
                for j in (-1,1):
                    t.s(c+j,f+1,l+3,"lantern")
        if r>=4 and not m:
            for j in (-1,1):
                t.f(j,f,0,j,f,r-2,"red_carpet")
    else:
        t.s(u,f,0,"dark_oak_fence")
        t.s(u,f+1,0,"spruce_slab")
        for j in (-1,1):
            t.s(u,f,j,t.stairs("spruce",0 if j==1 else 2))
        if not multi and b>=6:
            t.f(b-2,f,-1,b-2,f,1,"dark_oak_slab[type=top]")
            t.s(b-2,f+1,0,"potted_azalea_bush")


def _post(t,u,v,f,e,wood,stone,paint):
    t.f(u,f+1,v,u,e-3,v,wood)
    t.s(u,f,v,stone)
    t.s(u,e-2,v,paint)

def _facade(t,cols,line,f,e,door,style,gate):
    """Painted sash transoms, masonry sills, glazed lights and folded leaves."""
    wood,beam,paint,_,stone,upper = _C[style]
    frame = "mangrove_planks" if style in ("temple","palace") or gate else upper
    jambs = "mangrove_fence" if style in ("palace","temple") else "dark_oak_fence"
    a,b = cols[0],cols[-1]
    t.f(a,e-1,line,b,e-1,line,t.beam(beam))
    t.f(a,e-2,line,b,e-2,line,paint)
    for u in cols:
        _post(t,u,line,f,e,wood,stone,paint)
    for i,(L,R) in enumerate(zip(cols,cols[1:])):
        opening = L<=0<=R or gate and len(cols)>=6 and i in (len(cols)//2-2,len(cols)//2)
        for u in range(L+1,R):
            if opening and (gate or abs(u)<=door):
                t.f(u,f,line,u,e-3,line,"air")
                continue
            if opening:
                t.f(u,f,line,u,e-3,line,frame)
                if e-f>=6:
                    t.s(u,f+2,line,jambs)
                continue
            narrow = R-L<=4
            mullion = not narrow and (u-L)*2 in (R-L-1,R-L)
            t.s(u,f,line,"stone_bricks" if style!="palace" else frame)
            if mullion:
                t.f(u,f+1,line,u,e-3,line,frame)
            else:
                bottom = f+1
                if e-f>=6:
                    t.s(u,f+1,line,frame)
                    bottom+=1
                t.f(u,bottom,line,u,e-3,line,"white_stained_glass_pane")
                if e-3>bottom:
                    t.s(u,e-3,line,jambs if style!="service" else frame)
    if door>=0 and e-f>=5 and style!="service":
        t.f(-min(1,door),e-2,line,min(1,door),e-2,line,"blue_terracotta")

def _brackets(t,cols,v,sign,f,e,style,o):
    """Corbels along the facade, projecting blocks and transverse arms at each post."""
    wood,beam,paint,*_ = _C[style]
    if o<=0:
        return
    j=v+sign
    rich = style in ("temple","palace")
    for u in cols:
        t.s(u,e-1,j,paint)
        if e-f>=5:
            _underbeam(t,u,e-2,j,t.stairs("dark_oak",2 if sign==1 else 0,True))
        for side in (-1,1):
            if cols[0]<=u+side<=cols[-1]:
                _underbeam(t,u+side,e-1,j,t.stairs("dark_prismarine" if rich else "dark_oak",
                                                  1 if side>0 else 3,True))
        if rich and o>=2 and e-f>=6:
            _underbeam(t,u,e-1,v+2*sign,t.stairs("dark_oak",2 if sign==1 else 0,True))
            t.s(u,e-2,j,"chiseled_sandstone")
    if o>=2:
        face = v+sign*(o-1)
        t.f(cols[0],e,face,cols[-1],e,face,t.beam(beam))
    if e-f>=6 and style!="service":
        inner=cols[1:-1]
        for u in ((inner[0],inner[-1]) if inner else (cols[0],cols[-1])):
            t.s(u,e-2,j,"chiseled_sandstone" if rich else "dark_oak_planks")
            x,z = t.pt(u,j)
            _hang(t.b,x,e-3,z)

def hall(b,x,y,z,w,d,bays=5,levels=1,roof='xie',tile='gray',style='garden',facing='s',base=2,h=None,overhang=3,interior=True):
    """First floor at y+base. See heights(). Use roof='juan_xie' for 卷棚歇山."""
    _hall(_Frame(b,x,z,facing),y,w,d,bays,levels,roof,tile,style,base,h,overhang,interior,False)

def _hall(t,y,w,d,bays,levels,roof,tile,style,base,h,o,interior,gate):
    w,d,base,o = max(5,w),max(5,d),max(0,base),max(0,o)
    a,b = _bounds(w)
    l,r = _bounds(d)
    style = style if style in _C else "garden"
    tile = tile if tile in _TILES else "gray"
    wood,beam,paint,flooring,stone,upper = _C[style]
    floors,E = heights(y,base,h,levels,style)
    F,H = floors[0],E-floors[-1]+1
    cols = _grid(a,b,bays)
    ends = _grid(l,r,max(1,(d-1)//5))
    door = min(3,max(0,min(abs(q) for q in cols)-1))
    span = min(3,max(1,door))
    por = min(3,(d-7)//2) if d>=11 and w>=11 and style!="service" and not gate else 0
    back = 2 if d>=17 and style in ("palace","garden","study") and not gate else 0
    # Solid base with a stone facing, ledge and threshold.
    if base>1:
        t.f(a-1,y,l-1,b+1,F-2,r+1,"stone_bricks")
        if style in ("temple","palace"):
            for v in (l-1,r+1):
                t.f(a-1,F-2,v,b+1,F-2,v,stone)
    t.f(a-1,F-1,l-1,b+1,F-1,r+1,stone)
    t.f(a,F-1,l,b,F-1,r,flooring)
    side_bays = []
    if len(cols)>=6 and (gate or style in ("palace","temple") and base>=2 and w>=23):
        m = len(cols)//2
        for L,R in ((cols[m-2],cols[m-1]),(cols[m],cols[m+1])):
            c=(L+R)//2
            if abs(c)>=span+3:
                side_bays.append((c,1))
    _steps(t,a,b,l,r,F,base,span,side_bays)
    for m,f in enumerate(floors):
        e = f+H-1
        if m:
            t.f(a-1,f-1,l-1,b+1,f-1,r+1,upper)
            # A narrow upper-storey balustrade and a stone drip course.
            for v in (l-1,r+1):
                t.f(a-1,f-1,v,b+1,f-1,v,stone)
                t.f(a-1,f,v,b+1,f,v,"mangrove_fence")
            for u in (a-1,b+1):
                t.f(u,f-1,l,u,f-1,r,stone)
                t.f(u,f,l,u,f,r,"mangrove_fence")
        for u in (a,b):
            # Brick dado and light rendered gable. Side porch ends remain open.
            t.f(u,f,l+back,u,f,r-por,"stone_bricks")
            t.f(u,f+1,l+back,u,e-2,r-por,"white_terracotta")
            for v in ends:
                if l+back<=v<=r-por:
                    _post(t,u,v,f,e,wood,stone,paint)
            if style in ("garden","study") and d>=11:
                t.f(u,f+1,-1,u,e-3,1,"white_stained_glass_pane")
                # A pane has no edge joint with a fence. Seat both lights on a timber stile.
                t.f(u,f+1,0,u,e-3,0,"dark_oak_log")
        for v,line,sign in ((l,l+back,-1),(r,r-por,1)):
            _facade(t,cols,line,f,e,door,style,gate)
            if v!=line:
                t.f(a,e-1,v,b,e-1,v,t.beam(beam))
                t.f(a,e-2,v,b,e-2,v,paint)
                for u in cols:
                    _post(t,u,v,f,e,wood,stone,paint)
                # The upper parapet already runs along the outer drip course.
                # A second row here would replace post shoes and close the porch.
            _brackets(t,cols,v,sign,f,e,style,o)
        for u in cols:
            t.f(u,e-1,l,u,e-1,r,t.beam(beam,1))
        if not m:
            # This explicit clearance also cuts a pre-existing garden wall.
            t.f(-door,f,l-1,door,f+2,r+1,"air")
            for u in range(-min(door,1),min(door,1)+1):
                for v in range(l-1,r+2):
                    t.protect(u,v,f-1,f+2)
            if gate:
                # Wide gate halls also have a pair of open side passages.
                for L,R in zip(cols,cols[1:]):
                    if L<=0<=R or len(cols)>=6 and L!=a and R!=b:
                        t.f(L+1,f,l-1,R-1,f+2,r+1,"air")
                        for u in range(L+1,R):
                            if abs(u)>min(door,1):
                                for v in range(l-1,r+2):
                                    t.protect(u,v,f-1,f+2)
        if interior and not gate:
            _room(t,a,b,l+back,r-por,f,e,style,m,len(floors)>1)
            if H>=6:
                for u in cols[1:-1]:
                    if abs(u)<=-a-3 and (u<0 or len(floors)==1):
                        x,z=t.pt(u,0)
                        _hang(t.b,x,e-2,z)
    for f in floors[:-1]:
        _rise(t,a,b,l+back,r-por,f,H)
    _roof(t,E,w,d,o,roof,tile,style,cols)
    if gate:
        # Keep track of the actual beam at each end, including cross-grain joints.
        lintels = getattr(t.b,"_timber_lintels",None)
        if lintels is None:
            t.b._timber_lintels = lintels = {}
        for u in range(a,b+1):
            for v in (l,r):
                x,z = t.pt(u,v)
                lintels[x,E-1,z] = t.b.get(x,E-1,z)

def gate(b,x,y,z,w=13,d=7,facing='s',tile='gray',style='palace'):
    """An open gate hall flanked by screened side bays."""
    _hall(_Frame(b,x,z,facing),y,w,d,5 if w>=17 else 3,1,"xie",tile,style,1,7,2,False,True)


@lru_cache(48)
def _polygon(N,radius):
    A = pi/N
    normals = [(sin(2*i*A),cos(2*i*A)) for i in range(N)]
    C = radius/cos(A)
    corners = [(round(C*sin((2*i+1)*A)),round(C*cos((2*i+1)*A))) for i in range(N)]
    R = radius+2
    bound = ceil(R/cos(A))
    tiles,deck = [],[]
    for u in range(-bound,bound+1):
        for v in range(-bound,bound+1):
            offsets = sorted((i*u+j*v for i,j in normals),reverse=True)
            dist = offsets[0]
            if dist>R+.35:
                continue
            if dist<=radius+1.35:
                deck.append((u,v,dist>radius+.28))
            # Distance to nearest polygonal hip in the horizontal plane.
            seam = (dist-offsets[1])/(2*sin(A))
            runoff = max(0,R-dist)
            k = round(.60*runoff+.90*runoff*runoff/R + max(0,2.8-seam)*max(0,1-runoff/3))
            tiles.append((u,v,k+(seam<.42),seam<.42))
    return corners,deck,tiles

def pavilion(b,x,y,z,size,sides=4,levels=1,tile='gray',base=1,h=None):
    """Open pavilion with a pyramidal roof, with a return stair where space permits."""
    t = _Frame(b,x,z,'s')
    N = sides if sides in (4,6,8) else 4
    radius = max(2,size//2)
    floors,E = heights(y,base,h,levels,"pavilion")
    F,H = floors[0],E-floors[-1]+1
    corners,deck,tiles = _polygon(N,radius)
    block,slab,ridge = _TILES.get(tile,_TILES["gray"])
    half=slab+"_slab"
    wood="stripped_mangrove_log" if tile!="gray" or N==4 else "stripped_warped_stem"
    for u,v,edge in deck:
        if base>1:
            t.f(u,y,v,u,F-2,v,"stone_bricks")
        t.s(u,F-1,v,"smooth_stone" if edge else "stone_bricks")
        for f in floors[1:]:
            t.s(u,f-1,v,"smooth_stone" if edge else "spruce_planks")
    _steps(t,-radius,radius,-radius,radius,F,max(0,base),min(1,max(0,abs(corners[0][0])-1)))
    join = getattr(b,"branch",b.line)
    for m,f in enumerate(floors):
        e = f+H-1
        for i,(u,v) in enumerate(corners):
            p,q = corners[i-1]
            # branch() advances X first. Turn the diagonal joint outwards to
            # keep the inner landing clear, even in a small octagonal pavilion.
            if abs(p)<abs(u):
                p,q,u,v=u,v,p,q
            join(x+u,e-1,z+v,x+p,e-1,z+q,"dark_oak_planks")
            if m or v!=q:
                join(x+u,f,z+v,x+p,f,z+q,"dark_oak_fence")
        for i,(u,v) in enumerate(corners):
            p,q = corners[i-1]
            if not m and v!=q and max(abs(u-p),abs(v-q))>=4 and len(floors)==1:
                # A low seat inside the railing, keeping the entrances clear.
                U,V=round((u+p)*.5),round((v+q)*.5)
                if abs(U)>=2:
                    U-=1 if U>0 else -1
                    if b.get(x+U,f,z+V)=="dark_oak_fence":
                        V-=1 if V>0 else -1
                    if b.get(x+U,f,z+V) in (None,"air"):
                        t.s(U,f,V,"spruce_slab")
        for u,v in corners:
            _post(t,u,v,f,e,wood,"smooth_stone","dark_prismarine")
            for i,(du,dv) in enumerate(_V):
                if u*du+v*dv>0:
                    t.s(u+du,e-1,v+dv,t.stairs("dark_oak",(i+2)%4,True))
        if not m:
            t.f(0,f,-radius,0,f+1,radius,"air")
        t.f(-radius,e-1,0,radius,e-1,0,"dark_oak_log[axis=x]")
        t.f(0,e-1,-radius,0,e-1,radius,"dark_oak_log[axis=z]")
        if radius>=4:
            for i in (-1,1):
                t.f(-1,e-1,i,1,e-1,i,"dark_prismarine")
                t.s(i,e-1,0,"dark_prismarine")
            t.s(0,e-1,0,"chiseled_sandstone")
        _hang(b,x,e-2,z)
    room = radius if N==4 else max(2,round(radius*.70))
    for f in floors[:-1]:
        _rise(t,-room,room,-room,room,f,H)
    for u,v,k,seam in tiles:
        t.s(u,E+k//2,v,(ridge if seam else block) if k%2 else half)
        if k>=2:
            t.s(u,E+k//2-1,v,block)
        if seam and k>=4:
            t.s(u,E+k//2-2,v,"dark_oak_planks")
        if not u and not v:
            G=E+k//2
    t.s(0,G,0,ridge)
    t.s(0,G+1,0,"gold_block" if tile in ("green","yellow","blue") else "polished_deepslate")
    t.s(0,G+2,0,"dark_oak_fence")


def _path(x,z,X,Z):
    dx,dz = X-x,Z-z
    n = max(abs(dx),abs(dz))
    for i in range(n+1):
        yield x+round(i*dx/(n or 1)),z+round(i*dz/(n or 1))

def gallery(b,x1,y,z1,x2,z2,width=5,tile='gray'):
    """Covered through gallery. Walk at y+1, lowest tile at y+6."""
    if (x1,z1)>(x2,z2):
        x1,z1,x2,z2=x2,z2,x1,z1
    n = max(abs(x2-x1),abs(z2-z1))
    length=hypot(x2-x1,z2-z1)
    # Project the true width onto the minor axis. Keep diagonal walks continuous.
    w=max(3,width)
    extra=round((w-1)*(length/max(1,n)-1)/2) if n else 0
    if w==3 and x2!=x1 and z2!=z1:
        extra=max(extra,1)
    a,c = _bounds(w+extra*2)
    dx,dz = (0,1) if abs(x2-x1)>abs(z2-z1) else (1,0)
    spans = max(1,round(length/6))
    posts = {round(i*n/spans) for i in range(spans+1)}
    block,slab,ridge = _TILES.get(tile,_TILES["gray"])
    half=slab+"_slab"
    beam="dark_oak_log[axis="+("z" if dz else "x")+"]"
    rail="dark_oak_log[axis="+("x" if dz else "z")+"]"
    cross=[]
    routes=getattr(b,"_timber_routes",{})
    axes=getattr(b,"_timber_gallery",None)
    if axes is None:
        b._timber_gallery=axes=set()
        b._timber_posts=set()
    existing=b._timber_posts
    lintels=getattr(b,"_timber_lintels",{})
    # At a turn the two slopes meet at their upper envelope. Remember only
    # full surface blocks laid by this builder, excluding lower roof linings.
    courses=getattr(b,"_timber_gallery_courses",None)
    if courses is None:
        b._timber_gallery_courses=courses={}
    def intact(X,h,Z):
        original=lintels.get((X,h,Z))
        return original is not None and b.get(X,h,Z)==original
    for j in range(a-1,c+2):
        k = min(j-a+1,c+1-j)
        cross.append((j*dx,j*dz,y+6+k//2,ridge if j==0 else (block if k%2 else half)))
    for i,(x,z) in enumerate(_path(x1,z1,x2,z2)):
        axes.add((x,y,z))
        # At a T-junction only withdraw our *unchanged* post, retaining the lintel.
        if (x,y,z) in existing:
            if tuple(b.get(x,y+j,z) for j in range(1,5))==(
                "smooth_stone","stripped_mangrove_log","stripped_mangrove_log","dark_prismarine"):
                b.fill(x,y+1,z,x,y+4,z,"air")
            existing.discard((x,y,z))
        for j in range(a,c+1):
            X,Z=x+j*dx,z+j*dz
            if not _busy(routes,X,Z,y,y):
                b.set(X,y,Z,"stone_bricks")
            if i in posts and not _busy(routes,X,Z,y+5,y+5) and b.get(X,y+5,Z)!=_LAMP:
                b.set(X,y+5,Z,beam)
        if i in posts and i not in (0,n) and width>=5 and not _busy(routes,x,z,y+4,y+4):
            _hang(b,x,y+4,z)
        for j in (a,c):
            X,Z=x+j*dx,z+j*dz
            if not _busy(routes,X,Z,y+5,y+5) and b.get(X,y+5,Z)!=_LAMP:
                b.set(X,y+5,Z,rail)
            if i in posts and (X,y,Z) not in axes and not _busy(routes,X,Z,y,y+5):
                b.set(X,y+1,Z,"smooth_stone")
                b.fill(X,y+2,Z,X,y+3,Z,"stripped_mangrove_log")
                b.set(X,y+4,Z,"dark_prismarine")
                existing.add((X,y,Z))
                if width>=5:
                    d=1 if j>0 else -1
                    side=_DIR[_V.index((d*dx,d*dz))]
                    U,V=X-d*dx,Z-d*dz
                    if not _busy(routes,U,V,y+4,y+4) and b.get(U,y+4,V) in (None,"air"):
                        b.set(U,y+4,V,f"dark_oak_stairs[facing={side},half=top]")
        for du,dv,h,mat in cross:
            if _busy(routes,x+du,z+dv,h-1,h):
                continue
            # A cross-gallery may pass through a gate. Keep its eave beam
            # without suppressing the tiles in the course immediately above it.
            if not lintels or not intact(x+du,h,z+dv):
                pt=x+du,h,z+dv
                old=courses.get(pt) if mat==half else None
                if not (old and old[0]==y and old[1] in (block,ridge) and b.get(*pt)==old[1]):
                    b.set(*pt,mat)
                    if mat!=half:
                        courses[pt]=(y,mat)
                    else:
                        courses.pop(pt,None)
            if h>y+6 and (not lintels or not intact(x+du,h-1,z+dv)):
                b.set(x+du,h-1,z+dv,block)

def wall(b,x1,y,z1,x2,z2,height=5,color='white',tile='gray'):
    """Rendered wall with a masonry plinth and coping. Close diagonal joints."""
    if (x1,z1)>(x2,z2):
        x1,z1,x2,z2=x2,z2,x1,z1
    block,slab,ridge = _TILES.get(tile,_TILES["gray"])
    body = {"white":"white_terracotta","red":"red_terracotta","gray":"stone_bricks",
            "yellow":"yellow_terracotta"}.get(color,"white_terracotta")
    dx,dz = (0,1) if abs(x2-x1)>abs(z2-z1) else (1,0)
    p,q=x1,z1
    e=y+max(2,height)-1
    coping=slab+"_slab"
    routes=getattr(b,"_timber_routes",{})
    walls=getattr(b,"_timber_walls",None)
    if walls is None:
        b._timber_walls=walls={}
    spec=(e,y,body,block,coping)
    for x,z in _path(x1,z1,x2,z2):
        pts = ((p,z),(x,z)) if p!=x and q!=z else ((x,z),)
        for X,Z in pts:
            if _busy(routes,X,Z,y,e+1):
                continue
            walls[X,Z]=spec
            b.set(X,y,Z,"stone_bricks")
            if e>y+1:
                b.fill(X,y+1,Z,X,e-1,Z,body)
            for i in (-1,1):
                U,V=X+i*dx,Z+i*dz
                if not _busy(routes,U,V,y,e) and (U,V) not in walls:
                    b.set(U,e,V,coping)
        p,q=x,z
    # Lay the ridge after the overhangs to avoid half-block holes at turns.
    p,q=x1,z1
    for x,z in _path(x1,z1,x2,z2):
        if p!=x and q!=z and not _busy(routes,p,z,y,e+1):
            b.set(p,e,z,block)
            b.set(p,e+1,z,coping)
        if not _busy(routes,x,z,y,e+1):
            b.set(x,e,z,block)
            b.set(x,e+1,z,coping)
        p,q=x,z
