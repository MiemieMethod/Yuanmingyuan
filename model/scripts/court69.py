"""三园新游。保留旧版的三路过水、分景谱与试游链接，加入本轮步线和新地物。"""
import sys,os,re,math,json,hashlib
from pathlib import Path
here=Path(__file__).resolve()
base=next(p for p in here.parents if (p/'walkroute.py').exists()and(p/'scripts/through66.py').exists())
sys.path[:0]=[str(base),str(base/'scripts')]
import court68 as old
from waymarks import txt,say,js,guard
import waymarks as g
from walkroute import read,ROOT,WORLD,AUDIT
from sail65 import call
P=ROOT/'tmp/pine79/check'
groups={'palace':'宫门前后','lake':'九洲清晏','west':'西路山房','north':'北路山水','fuhai':'福海沿岸','changchun':'长春园','qichun':'绮春园','europe':'西洋楼','timber':'登楼入室','hydro':'沟渠与闸','passage':'通行与墙','bank':'跨区连走'}
feature=[(2348,'绿油门与铁门'),(2334,'绕鉴碧亭岛'),(2342,'穿观水法洋门'),(2375,'双塔弧墙与鹿池'),(2429,'正觉寺三圣殿'),(2433,'线法山与六角亭')]
waters=[(2311,'近春园两桥'),(2323,'御河三平桥'),(2331,'万花阵南两桥'),(2337,'往濂溪乐处'),(2364,'浩然亭两小桥'),(2421,'文源阁东伏沟')]
reinstated=[11,12,13,39,64,81,175,231,522,523,552,563,577,635,738,964,974,1020,1031,1032]
def book(rows,keys,geo):
    guard()
    result={};by={k:[]for k in groups};back={};index={};fresh={}
    def add(key,cmd):
        assert key not in result and re.fullmatch('[a-z0-9_/]+',key)
        assert len(cmd)<=10
        result[key]='\n'.join(cmd)+'\n'
    def btn(name,path='court69',color='aqua',hint=None):return txt(' '+name+' ',color,'ymy:'+path,hint)
    def head():return say(btn('三园新游','court69','gold'),btn('复墙三路','through'),btn('乘舟','sail'),txt(' 收起路标 ','gray','stop'),btn('总目','menu'))
    def line(j,title=None):
        v=rows[j-1];a,b=v['ids'];m,z=v['ends']
        assert v['no']==j and not any(v['jumps'])
        return say(txt(f'{j} ','gray'),txt(title or v['name'],'white',f'ymy:geo/r{a:04d}',v['note']),txt(' 去 ','gold',f'go/{2*j-1}',m+' → '+z+'。'+v['tips'][0]),txt(' 回 ','aqua',f'go/{2*j}',z+' → '+m+'。'+v['tips'][1]),txt(str(v['steps'])+'步','green',f'ymy:geo/r{b:04d}',z))
    def spot(j):
        item=geo[j-1]
        assert j==item['id']and item.get('place')
        return say(txt(str(j)+' ','gray'),btn(item['name'],f'geo/g{j:04d}','yellow','到访。'+item['note']),btn('读图证',f'geo/r{j:04d}','aqua',item['note']))
    def page(label,i):return label+('/'+str(i)if i else '')
    def nav(title,tag,i,num):
        a=[btn('选段','court69','gold')]
        if i:a.append(btn('上一页',page(tag,i-1)))
        a.append(txt(f' {title}  {i+1}/{num} ','white'))
        if i+1<num:a.append(btn('下一页',page(tag,i+1)))
        return say(*a)
    for tag,i in keys.items():
        cat=re.sub('^\\d+','',tag)
        if cat in ('zqichun','ztimber'):cat=cat[1:]
        if cat not in groups:cat='bank'
        by[cat].append(i)
    assert sorted(sum(by.values(),[]))==list(range(2302,2434))
    home=[say(txt(' 三园新游  ','gold'),txt('132 条步线与新址。点地名读出处。','white')),
       say(btn('先看六处','court69/gates','yellow'),btn('桥与沟渠','court69/water'),btn('到访新址','court69/sites','yellow'),btn('复核推拟','court69/review'))]
    tags=[]
    for tag,ids in by.items():
        name=groups[tag];prefix='court69/'+tag
        tags.append(btn(name+' '+str(len(ids)),prefix,'aqua'if len(tags)%2 else 'gold',rows[ids[0]-1]['name']))
        for j in range(0,len(ids),5):
            pick=ids[j:j+5];key=page(prefix,j//5)
            for i in pick:index[i]=key
            add(key,[nav(name,prefix,j//5,math.ceil(len(ids)/5))]+[line(i)for i in pick]+[head()])
    for j in range(0,len(tags),3):home.append(say(*tags[j:j+3]))
    home.append(say(btn('明春门三路','through','yellow'),btn('园墙内外','court68'),btn('前版步线','encounters'),btn('总目','menu')))
    add('court69',home)
    add('court69/gates',[say(txt(' 先看六处  ','gold'),txt('去、回从两端分别出发。'))]+[line(n,w) for n,w in feature]+[say(btn('铁门','geo/g0577'),btn('鉴碧亭','geo/g0861'),btn('观水法','geo/g0799')),head()])
    add('court69/water',[say(txt(' 循岸看水  ','gold'),txt('点去、回起步。乘舟另选水路。'))]+[line(n,w)for n,w in waters]+[head()])
    for i in range(0,20,5):
        tag='court69/review';key=page(tag,i//5)
        picks=reinstated[i:i+5]
        assert all(geo[j-1]['status']in ('概括','已建')for j in picks)
        add(key,[nav('复核推拟',tag,i//5,4),say(txt('原来留白的二十处已补。具体位置、形制与年代请读图证。','gray'))]+[spot(j)for j in picks]+[head()])
    for i in range(0,len(geo)-2244,6):
        tag='court69/sites';key=page(tag,i//6)
        pick=range(2245+i,min(len(geo)+1,2251+i))
        for j in pick:fresh[j]=key
        add(key,[nav('新址',tag,i//6,math.ceil((len(geo)-2244)/6))]+[spot(j)for j in pick]+[head()])
    links=[];targets=[]
    for k,s in result.items():
        for ln in s.splitlines():
            assert ln.startswith('tellraw @s ')and len(ln.encode())<32767
            for obj in json.loads(ln[11:])[1:]:
                if 'clickEvent' not in obj:continue
                link=obj['clickEvent']['value'];assert link.startswith('/function ')
                target=link[10:];targets.append(target)
                if target.startswith('ymy:court69') :assert target[4:] in result,target
                if target.startswith('ywalk:go/') and k in index.values():links.append(int(target.rsplit('/',1)[-1]))
    assert sorted(links)==list(range(4603,4867)) and len(fresh)==len(geo)-2244
    meta=dict(groups=by,index=index,places=fresh,feature=feature,shore=waters,functions=len(result),links=len(targets),directions=len(links),sha=hashlib.sha256(js(sorted(result.items())).encode()).hexdigest())
    return result,meta
def assemble(folder):
    data,prior,scripts,callbacks,menu=old.assemble(old.P)
    assert len(prior)==2301
    paths=read(P/'all-2433.json')
    assert [i+1 for i,(v,w) in enumerate(zip(paths,prior))if v['paths']!=w['paths']]==[2125,2231]
    assert len(paths)==2433 and all(not any(q['jumps'])for q in paths)
    geo=read(P/'ground/register.json')
    if folder!=P:assert read(folder/'walk-all.json')==paths and read(folder/'register.json')==geo
    data['court68-key']=data.pop('route-key')
    data['route-key']=read(P/'route-key.json')
    revised,meta=old.book(paths,data['court68-key'],geo)
    assert set(revised)<=set(scripts)
    scripts.update(revised)
    data['court68']=meta
    fresh,info=book(paths,data['route-key'],geo)
    assert set(fresh).isdisjoint(scripts)
    scripts.update(fresh);data['court69']=info
    assert len(callbacks)==48
    menu=[say(txt('  三园新游  ','gold','ymy:court69'),txt(' 六处选读 ','aqua','ymy:court69/gates'),txt(' 复核推拟 ','yellow','ymy:court69/review'),txt(' 新增地物 ','aqua','ymy:court69/sites'))]+menu
    return data,paths,scripts,callbacks,menu
def main():
    guard()
    trial=sys.argv[1]in ('test','bench')
    folder=P if trial else AUDIT
    if not trial:assert folder.name=='audit79'and WORLD.parent.name=='edition79'
    records,paths,scripts,callbacks,links=assemble(folder)
    if not trial:
        for k,v in records.items():assert json.loads(js(v))==read(P/(k+'.json')),k
        home=WORLD/'datapacks/three_gardens/data/ymy/functions'
        menu=home/'menu.mcfunction'
        assert menu.is_file()and (home/f'geo/r{len(read(P/"ground/register.json")):04d}.mcfunction').is_file()
        for j,(k,s)in enumerate(scripts.items()):
            if j%100==0:guard()
            f=home/(k+'.mcfunction')
            assert f.resolve().is_relative_to(home)
            f.parent.mkdir(parents=True,exist_ok=True)
            f.write_text(s,encoding='utf8',newline='\n')
        existing=[ln for ln in menu.read_text('utf8').splitlines()if not any('/function ymy:'+n in ln for n in ('circuit','lanes','crossing','peach','visits','edges','sail','ashore','through','encounters','watergate','first67','court68','court69'))]
        menu.write_text('\n'.join(existing+links)+'\n',encoding='utf8',newline='\n')
        g.pulses.extend(callbacks)
        # 路标收束时提示对应实测站位。启动只发送导航文字。
        ids={str(n*2):k for k,n in records['sail']['landings'].items()}
        ids['54']='barge'
        raw=g.put
        def add(key,commands):
            if key.startswith('finish/')and key.split('/')[1] in ids:
                commands=commands+[call('shore/'+ids[key.split('/')[1]])]
            raw(key,commands)
        g.put=add
        g.install(paths)
        g.put=raw
    for k,s in records.items():
        if 'bench'in sys.argv and k in ('short','long'):continue
        if trial and k=='route-key':assert json.loads(js(s))==read(P/(k+'.json')),k
        else:(folder/(k+'.json')).write_text(js(s),'utf8')
    print('PASS',len(scripts),len(callbacks),len(links),records['court69']['functions'],records['court69']['directions'],records['court69']['sha'])
if __name__=='__main__':main()
