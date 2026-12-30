"""读取交付压缩包中实际的展示实体和 24 帧 mcfunction。导览使用与存档相同的变换。"""
from feathersave import *
import re
from pathlib import Path
def decode(line):
    m=re.fullmatch(r'data merge entity ([a-f0-9-]{36}) \{start_interpolation:0,interpolation_duration:3,transformation:\{translation:\[([^\]]+)\],left_rotation:\[([^\]]+)\],scale:\[([^\]]+)\],right_rotation:\[0f,0f,0f,1f\]\}\}',line)
    assert m,line
    return uuid.UUID(m[1]),*[np.array([float(x.removesuffix('f'))for x in m[i].split(',')],dtype='f')for i in (2,3,4)]
def compile(src,prefix):
    check()
    g=json.loads(model.read_text('utf8'))
    assert g==build()
    d=fanDir
    info=json.loads((d/'zip.json').read_text('utf8'))
    assert info==json.loads((d/'world.json').read_text('utf8'))
    game=json.loads((d/'playzip.json').read_text('utf8'))
    assert game==json.loads((d/'program.json').read_text('utf8'))
    root=prefix+'/datapacks/three_gardens/data/yfan/functions/'
    frames=[];vertices=0;loss=0;cellsOut=[]
    with zipfile.ZipFile(src)as z:
        raw=z.read(prefix+'/entities/r.2.1.mca')
        from marsh import check_lotus_pass
        raw=check_lotus_pass(raw)
        assert proof(raw,g)==info['detail']
        _,entities=read(raw,1)
        for i,(k,m,p,s,q)in enumerate(g['geometry']):
            e=entities[ident(i)];tr=e['transformation']
            assert str(e['block_state']['Name'])=='minecraft:'+materials[m][0]and list(e['Pos'])==anchor
            cellsOut.append([k,m,*tidy(tr['translation']),*tidy(tr['scale']),*tidy(tr['left_rotation']),g['links'][i]])
        for f in range(turn):
            check()
            expected=state(g,360*f/turn)
            seq=z.read(root+'pose/%02d.mcfunction'%f).decode('utf8').splitlines()
            assert len(seq)==234
            targets={uid:(v,q,s)for uid,v,q,s in map(decode,seq)}
            parts=[]
            for i,(k,m,p,s,q) in enumerate(expected):
                if not g['links'][i]:continue
                v,t,h=targets.pop(ident(i))
                assert np.allclose(h,cellsOut[i][5:8],rtol=0,atol=1.e-7)
                assert abs(np.linalg.norm(t)-1)<1.e-6
                pts=ship.corner(v,h,t)
                err=float(np.max(np.abs(pts-ship.corner(p,s,q))))
                assert err<2e-6
                loss=max(err,loss);vertices+=8
                parts.extend(tidy(np.r_[v,t]))
            assert len(parts)==7*234 and not targets
            frames.append(parts)
    doc=dict(bounds=info['bounds'],groups=groups,palette=materials,origin=anchor,rows=cellsOut,frames=frames,program=game,
             fit=json.loads((d/'fit.json').read_text('utf8')),corners=vertices,err=loss,sha=hashlib.sha256(raw).hexdigest())
    assert len(frames)==24 and len(cellsOut)==314 and vertices==44928
    save(d/'shape.json',doc)
    print('PASS fan mesh',len(cellsOut),len(frames),vertices,loss,doc['sha'])
if __name__=='__main__':compile(*sys.argv[1:])
