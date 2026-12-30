"""Eight short tours. Check commands directly in the Java export and in the user's final ZIP."""
import csv,json,sys,io,zipfile,hashlib,html
from pathlib import Path
base=Path(__file__).resolve().parents[1]
n=sys.argv[1]
tmp=base/'tmp'
out=tmp/('edition'+n)
guide=tmp/('guide'+n)
read=lambda p:json.loads(Path(p).read_text('utf-8-sig'))
def stop():
    if (base/'PAUSE').exists():raise InterruptedError()
def verify(routes):
    zipped=len(sys.argv)>2
    if zipped:
        z=zipfile.ZipFile(base/'output'/sys.argv[2]/'圆明三园·Java 1.20.1.zip')
        get=lambda filename:z.read(sys.argv[3]+'/'+filename)
    else:get=lambda filename:(out/'圆明三园·复原游览'/filename).read_bytes()
    command=lambda name:get('datapacks/three_gardens/data/ymy/functions/'+name+'.mcfunction').decode('utf8').splitlines()
    atlas={t['id']:t for t in read(tmp/('audit'+n)/'register.json')}
    assert len(routes)==8
    total=0
    found=set()
    assert '/function ymy:walk"'in '\n'.join(command('menu'))
    for r in routes:
        stop()
        assert r['title']in '\n'.join(command('walk'))and len(r['steps'])==3
        for it in r['steps']:
            num=it['id']
            obj=atlas[num]
            assert it['place']==obj['place'] and it['name']==obj['name']and num not in found
            found.add(num)
            assert '/function ymy:'+it['key']+'"'in '\n'.join(command(r['key']))
            cmd=command(it['key'])
            assert cmd[:2]==command(f'geo/g{num:04}')[:2]
            for tag in ['source','look','limit']:assert it[tag]in '\n'.join(cmd)
            total+=1
    assert total==24
    print('PASS Walks',('zip'if zipped else 'world'),'routes=8 stops=24 coords=24 sources=24')
def install(routes):
    stop()
    tab=io.StringIO()
    writer=csv.writer(tab,lineterminator='\n')
    writer.writerow(['线号','线路','顺序','地物','名称','X','Y','Z','偏航','俯仰','指令','看点','依据','推定'])
    sides={}
    for r in routes:
        for it in r['steps']:
            i=it['id']
            assert (guide/f"地物/{i:04}.webp").is_file()
            writer.writerow([r['no'],r['title'],it['o'],f'G{i:04}',it['name'],*it['place'],'/function ymy:'+it['key'],it['look'],it['source'],it['limit']])
            sides[i]=[r['no'],r['title'],it['key']]
    (guide/'三园八线.csv').write_text(tab.getvalue(),'utf-8-sig')
    template=(base/'web'/'walk.html').read_text('utf8')
    assert template.count('__WALKS__')==1
    pages=template.replace('__WALKS__',json.dumps(routes,ensure_ascii=False).replace('</','<\\/'))
    (guide/'三园八线.html').write_text(pages,'utf8')
    (out/'check-walk.js').write_text(pages.split('<script>')[1].split('</script>')[0],'utf8')
    script=guide/'atlas.js'
    body=script.read_text('utf8')
    if 'const Tours23='not in body:
        anchor='${position}${explanation}'
        assert body.count(anchor)==1
        inject='''${Tours23[q.id]?\x60<div class="actionline"><a style="color:var(--pine);text-decoration:underline;font-weight:600" href="三园八线.html#${Tours23[q.id][0]}">${safe(Tours23[q.id][1])} ↗</a>${cmd('/function ymy:'+Tours23[q.id][2],'复制连看指令')}</div>\x60:''}'''
        body=body.replace(anchor,anchor+inject)
        at='const D=window.GARDEN'
        assert body.count(at)==1
        script.write_text(body.replace(at,'const Tours23='+json.dumps(sides,ensure_ascii=False)+';\n'+at),'utf8')
    print('guide',len(sides),'shots')
if __name__=='__main__':
    rows=read(out/'walks.json')
    verify(rows)
    if len(sys.argv)==2:install(rows)
