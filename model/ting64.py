"""清夏斋前池西南口。水沿寄情咸畅亭南折而入前池，过路方式推拟。
图 2-2B-87 与样 101-1 都能看到水口，未读出跨梁尺寸。只在已可通行的石径下留三格。
"""
from blockstates import NAME,string,sid
def changes():
    edits=[]
    def place(x,y,z,was,now):edits.append([x,y,z,was,now])
    banks={2641:(2560,2562),2642:(2559,2561),2643:(2558,2561),2644:(2558,2560),2645:(2558,2560)}
    for z,(lo,hi) in banks.items():
        for x in range(lo,hi+1):
            mat=['clay','gravel','stone','sand','gravel','clay','stone'][(3*x+z)%7]
            place(x,64,z,'dirt',mat)
            place(x,65,z,'dirt','water')
            if z in (2644,2645):place(x,66,z,'andesite','andesite_slab[type=top]')
            elif z==2641:
                place(x,66,z,'dirt','air')
                place(x,67,z,'grass_block','air')
            else:place(x,66,z,'tuff' if x==2559 and z==2642 else'grass_block','air')
    # 两端路脚承上层石板，露头只贴原岸。水下沿用原池一格深的石泥底。
    for x,z,layer,now in [(2557,2644,65,'andesite'),(2557,2645,65,'stone'),(2561,2644,65,'stone'),(2561,2645,65,'andesite'),
            (2558,2642,66,'tuff'),(2562,2643,66,'andesite'),(2557,2643,66,'mossy_cobblestone')]:
        place(x,layer,z,'dirt' if layer==65 else 'grass_block',now)
    assert len(edits)==58 and len({tuple(k[:3])for k in edits})==58
    return edits
def apply(A,low,ox=0,oz=0):
    edits=changes()
    for x,y,z,old,new in edits:
        now=int(A[z-oz,y-low,x-ox])
        assert sid(old)==now,(x,y,z,old,string(now))
        assert not A[z-oz,68-low,x-ox],(x,z)
        assert sid(new)!=now
    for x,y,z,old,new in edits:A[z-oz,y-low,x-ox]=sid(new)
    return len(edits)
