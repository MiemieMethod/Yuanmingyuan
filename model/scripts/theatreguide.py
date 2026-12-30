"""拼合离线剖切和戏台手册。所有 3D 格网取自最终游戏压缩包，云椅使用本包函数的初值与运动时序。"""
from cloudchair import *
import shutil,base64
def rd(p):return json.loads(p.read_text('utf8'))
def file_sha(p):return sha(p.read_bytes())
def build():
    check()
    target=tmp/('guide'+n)
    out=target/'三园戏台'
    out.mkdir(exist_ok=True)
    for k in ['景','据']:(out/k).mkdir(exist_ok=True)
    def pull(name):return rd(work/(name+'.json'))
    room=pull('rooms')
    plate=pull('paper')
    views=pull('views')
    book=pull('stops-zip')
    motion=pull('motion-zip')
    assert book==pull('stops')and motion==pull('motion')
    assert len(plate)==23 and len(room)==10 and len(views)==36 and len(book['stops'])==28
    checks={}
    for k,q in room.items():
        p=work/(k+'.bin')
        assert q['digest']==file_sha(p) and p.stat().st_size==q['n']*24
        q['data']=base64.b64encode(p.read_bytes()).decode('ascii')
    keys={v['key']for v in views}
    from PIL import Image
    for view in views:
        for kind in view['variants']:
            p=work/'scene'/(view['key']+'-'+kind+'.webp')
            with Image.open(p)as im:assert im.size==(view['width'],view['height'])
            shutil.copyfile(p,out/'景'/p.name)
            checks['景/'+p.name]=file_sha(p)
    assert len(checks)==85
    for v in plate:
        assert v['pair']in keys and v['room']in room
        p=work/'paper'/v['file']
        assert v['sha256']==file_sha(p)
        shutil.copyfile(p,out/'据'/p.name)
        checks['据/'+p.name]=file_sha(p)
    walks=rd(audit/'walk-all.json')
    ways={}
    for k,short in book['walks']:
        row=walks[k-1].copy();a,b=row.pop('paths')
        assert a==b[::-1] and row['steps']+1==len(a)
        ways[k]=dict(row,pts=a,short=short)
    for i,p in enumerate(book['stops'],1):
        assert p['feet']==ways[p['route']]['pts'][p['step']]
        assert views[i-1]['key']=='s'+str(i) and p['eye']==views[i-1]['eye']
    chair=pull('chair')
    del chair['geometry']
    payload=dict(book=book,rooms=room,plans=pull('flooring'),papers=plate,views=views,motion=motion,chair=chair,ways=ways,checks=checks)
    (out/'底本.js').write_text('const playhouseData='+dump(payload)+';\n','utf8')
    for f,t in [('theatre-gl.js','立体.js'),('theatre.js','导览.js')]:shutil.copyfile(ROOT/'web'/f,out/t)
    shutil.copyfile(ROOT/'web/theatre.html',target/'三园戏台.html')
    p=target/'三园漫游.html'
    page=p.read_text('utf8')
    if '三园戏台.html'not in page:
        link='<a class="on-foot" href="五竹亭.html">五竹亭</a>'
        assert page.count(link)==1
        p.write_text(page.replace(link,link+' <a class="on-foot" href="三园戏台.html">三园戏台</a>'),'utf8')
    p=target/'atlas.js'
    js=p.read_text('utf8')
    if 'function playhouseLink(n)'not in js:
        patch="""function playhouseLink(n){
 const k=[26,66,100,11].indexOf(+n);
 if(k<0)return '';
 return '<a class="wall-open" style="text-decoration:none;color:inherit" href="三园戏台.html#stage/'+['shaft','court','opera','front'][k]+'"><span>'+['清音阁','乐奏均天','庆乐升平','慎德堂'][k]+'</span><b>'+['看台下地井与空椅试演','从石隧道看两层台口','从西穿堂分路进入台前台后','前卷演戏与观戏床'][k]+'</b><span>剖看 ↗</span></a>'
}
"""
        key='function wuzhuLink(n){'
        assert js.count(key)==1
        js=js.replace(key,patch+key)
        for arg in ['q.parent','p.no']:
            old='$'+'{wuzhuLink('+arg+')}'
            assert js.count(old)==1
            js=js.replace(old,'$'+'{playhouseLink('+arg+')}\n '+old)
        p.write_text(js,'utf8')
    assert js.count('$'+'{playhouseLink(')==2
    print('PASS Theatre guide',len(room),len(plate),len(ways),len(views),len(checks),len(book['stops']),file_sha(out/'底本.js'))
if __name__=='__main__':build()
