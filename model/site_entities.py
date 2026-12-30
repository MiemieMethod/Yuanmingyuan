"""Attach uncompressed Java coordinate-local block entities to Archivox page cells."""
from pathlib import Path
import gzip, sys, json, hashlib, base64, struct
import numpy as np
from blockstates import sid, BE_MASK, BE
from compose import CACHE,check
from anvil import entity,field
from siteio import jsonout
def decode(folder,k,expected):
    raw=(folder/(k+'.gmv.gz')).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==expected['digest']
    b=gzip.decompress(raw)
    assert b[:4]==b'GMV1'
    p=4
    def read():
        nonlocal p
        v=struct.unpack_from('<H',b,p)[0]
        p+=2
        return v
    def table():
        nonlocal p
        values=[]
        for _ in range(read()):
            n=read()
            values.append(b[p:p+n].decode())
            p+=n
        return values
    palette=table()
    parts=table()
    n=struct.unpack_from('<I',b,p)[0]
    rows=np.frombuffer(b,offset=p+4,dtype='<u2').reshape(n,6)
    pos=np.array([sid(v)for v in palette],'u2')
    matches=rows[BE_MASK[pos][rows[:,4]]]
    return pos,matches
def make(cache,folder):
    plan=json.loads((folder/'site.json').read_text('utf8'))
    expected=json.loads((folder/'units.json').read_text('utf8'))
    labels={(x,y,z):t for x,y,z,t in json.loads((cache/'plaques.json').read_text('utf8'))}
    found=set()
    result={}
    totals={}
    for u in plan['units']:
        check()
        k=u['id']
        pos,rows=decode(folder,k,expected[k])
        ox,oy,oz=u['origin']
        items=[]
        for x,y,z,w,mat,part in rows.tolist():
            i=int(pos[mat])
            type=BE[i]
            for a in range(x,x+w):
                world=a+ox,y+oy,z+oz
                names={}
                if world in labels:
                    assert type in ('sign','hanging_sign')
                    found.add(world)
                    # Canonical titles stay in reading order in the index. Native
                    # horizontal sign text is placed visually left to right.
                    lines=[v for v in labels[world] if v]
                    if world in ((3071,73,2543),(3377,78,2478)):
                        assert lines==[('清澄秋爽'if world[0]==3071 else '棲雲閣'),'擬置']
                    else:assert len(lines)==1
                    names[a,y,z]=[v[::-1] for v in labels[world]]
                raw=field('',10)+entity(a,y,z,i,names)
                items.append([a,y,z,base64.b64encode(raw).decode('ascii')])
                totals[type]=totals.get(type,0)+1
        if items:result[k]=items
    assert found==set(labels),list(set(labels)-found)[:6]
    jsonout(folder/'entities.json',result)
    print('NBT',sum(totals.values()),'单位数',len(result),'题额',len(found),totals)
if __name__=='__main__':make(CACHE/'grid',Path(sys.argv[1]))
