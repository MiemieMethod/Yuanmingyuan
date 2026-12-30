"""按存档中实际挂框的面向确定读序，再与碑拓排样逐像素比。"""
from lanplate import check,work,sha,save,palette,Image,np,json
from volume import Volume,folder
import io,sys,gzip,zipfile,zlib,nbtlib
def main(src=None,tag=None):
    check()
    report=json.loads((work/'stela.json').read_text('utf8'))
    begin=report['first']
    assert report['count']==24 and report['last']==begin+23
    v=Volume(1722,70,1291,1727,76,1296,src,tag)
    z=zipfile.ZipFile(src)if src else None
    raw=lambda p:z.read(tag+'/'+p)if z else(folder/p).read_bytes()
    slots={};unique=set()
    dat=raw('entities/r.3.2.mca')
    for j in range(1024):
        p=int.from_bytes(dat[j*4:j*4+3],'big')*4096
        if not p:continue
        cx=96+j%32;cz=64+j//32
        assert dat[p+4]==2
        end=p+int.from_bytes(dat[p:p+4],'big')+4
        doc=nbtlib.File.parse(io.BytesIO(zlib.decompress(dat[p+5:end])))
        assert tuple(doc['Position'])==(cx,cz)
        for e in doc['Entities']:
            if str(e['id'])!='minecraft:item_frame' or str(e['Item']['id'])!='minecraft:filled_map':continue
            n=int(e['Item']['tag']['map'])
            if not begin<=n<=begin+23:continue
            assert e['Fixed'] and e['Invisible'] and e['Invulnerable'] and not e['ItemRotation']
            x,y,b=(int(e['Tile'+a])for a in 'XYZ')
            assert cx==x//16 and cz==b//16
            f=int(e['Facing']);assert f in (2,3)
            i=3-f
            assert b==1294-2*i and 1723<=x<=1725 and 71<=y<=74
            assert v.block(x,y,b)=='air' and v.block(x,y,1293)==('smooth_stone'if y!=71 else'polished_diorite')
            k=(i,74-y,x-1723 if i==0 else 1725-x)
            assert k not in slots
            unique.add(tuple(map(int,e['UUID'])))
            slots[k]=n
    assert len(unique)==len(slots)==24
    order=[v for k,v in sorted(slots.items())]
    assert order==list(range(begin,begin+24))
    tiles=[]
    for n in order:
        data=nbtlib.File.parse(io.BytesIO(gzip.decompress(raw(f'data/map_{n}.dat'))))['data']
        assert data['locked'] and not data['trackingPosition'] and int(data['scale'])==0
        tiles.append(np.asarray(data['colors']).view('u1').reshape(128,128))
    if z:z.close()
    tiles=np.array(tiles)
    assert sha(tiles.tobytes())==report['sha']
    palettes=palette()
    faces=tiles.reshape(2,4,3,128,128).transpose(0,1,3,2,4).reshape(2,512,384)
    checks={}
    for side,g in zip(('south','north'),faces):
        rgb=palettes[g]
        f=work/(side+'-map.png')
        q=report['faces'][side]
        assert np.array_equal(rgb,np.asarray(Image.open(f))) and sha(rgb.tobytes())==q['colors'] and sha(g.tobytes())==q['codes']
        if src:Image.fromarray(rgb).save(work/(side+'-read.png'))
        checks[side]=dict(rgb=sha(rgb.tobytes()),bytes=g.size,levels=len(np.unique(g)))
    obj=dict(faces=checks,sequence=order,maps=sha(tiles.tobytes()),grid=v.report())
    if src:assert json.loads(json.dumps(obj,allow_nan=False))==json.loads((work/'maps.json').read_text('utf8'))
    save(work/('mapszip.json'if src else'maps.json'),obj)
    print('PASS Screen maps','zip'if src else'world',len(slots),begin,tiles.size,obj['maps'])
if __name__=='__main__':main(*sys.argv[1:])
