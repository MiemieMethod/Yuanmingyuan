"""两岸通行。保留旧版的三路过水、分景谱与试游链接，加入本轮步线和新地物。"""
import sys,os,re,math,json,hashlib
from pathlib import Path
here=Path(__file__).resolve()
base=next(p for p in here.parents if (p/'walkroute.py').exists()and(p/'scripts/through66.py').exists())
sys.path[:0]=[str(base),str(base/'scripts')]
import through66 as old
from waymarks import txt,say,js,guard
import waymarks as g
from walkroute import read,ROOT,WORLD,AUDIT
from sail65 import call
P=ROOT/'tmp/cape77/check'
groups={'palace':'宫门前后','lake':'九洲清晏','west':'西路山房','north':'北路山水','fuhai':'福海沿岸','changchun':'长春园','qichun':'绮春园','europe':'西洋楼','timber':'登楼入室','hydro':'沟渠与闸','passage':'通行与墙','bank':'夹道与两岸'}
feature=[(1963,'明春门过五孔闸'),(1997,'绿油门到万花阵北垣'),(2033,'蕊珠宫穿墙过短跨'),(2008,'含晖园两闸四门'),(2021,'方外观两汊'),(1975,'松风萝月穿横屋')]
waters=[(2009,'大虹桥外夹路'),(2056,'安澜园后湾折桥'),(2068,'课农轩临溪踏口'),(2089,'高水闸西北折岗'),(2090,'西南门外东沟'),(2091,'含韵斋过桥望洲')]
def book(rows,keys,geo):
    guard()
    result={};by={k:[]for k in groups};back={};index={};fresh={}
    def add(key,cmd):
        assert key not in result and re.fullmatch('[a-z0-9_/]+',key)
        assert len(cmd)<=10
        result[key]='\n'.join(cmd)+'\n'
    def btn(name,path='watergate',color='aqua',hint=None):return txt(' '+name+' ',color,'ymy:'+path,hint)
    def head():return say(btn('两岸通行','watergate','gold'),btn('复墙三路','through'),btn('乘舟','sail'),txt(' 收起路标 ','gray','stop'),btn('总目','menu'))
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
        a=[btn('选段','watergate','gold')]
        if i:a.append(btn('上一页',page(tag,i-1)))
        a.append(txt(f' {title}  {i+1}/{num} ','white'))
        if i+1<num:a.append(btn('下一页',page(tag,i+1)))
        return say(*a)
    for tag,i in keys.items():
        cat=re.sub('^\\d+','',tag)
        if cat in ('southline','fangbank','tianyuan','anlan','kenong','xifeng'):cat='bank'
        by[cat].append(i)
    assert sorted(sum(by.values(),[]))==list(range(1965,2092))
    home=[say(txt(' 两岸通行  ','gold'),txt('127 段新路和 39 处新地物。点地名读依据。','white')),
       say(btn('过闸穿墙','watergate/gates','yellow'),btn('循岸行舟','watergate/water'),btn('到访新址','watergate/sites','yellow'))]
    tags=[]
    for tag,ids in by.items():
        name=groups[tag];prefix='watergate/'+tag
        tags.append(btn(name+' '+str(len(ids)),prefix,'aqua'if len(tags)%2 else 'gold',rows[ids[0]-1]['name']))
        for j in range(0,len(ids),5):
            pick=ids[j:j+5];key=page(prefix,j//5)
            for i in pick:index[i]=key
            add(key,[nav(name,prefix,j//5,math.ceil(len(ids)/5))]+[line(i)for i in pick]+[head()])
    for j in range(0,len(tags),3):home.append(say(*tags[j:j+3]))
    home.append(say(btn('明春门三路','through','yellow'),btn('试游一旧序','first67'),btn('前版步线','encounters'),btn('总目','menu')))
    add('watergate',home)
    add('watergate/gates',[say(txt(' 过闸穿墙  ','gold'),txt('去、回从两端分别出发。'))]+[line(n,w) for n,w in feature]+[say(btn('五孔闸','geo/g1954'),btn('蕊珠宫东横墙','geo/g2020'),btn('一空闸','geo/g0468')),head()])
    add('watergate/water',[say(txt(' 循岸看水  ','gold'),txt('点去、回起步。乘舟另选水路。'))]+[line(n,w)for n,w in waters]+[head()])
    for i in range(0,39,6):
        tag='watergate/sites';key=page(tag,i//6)
        pick=range(2010+i,min(2049,2016+i))
        for j in pick:fresh[j]=key
        add(key,[nav('新址',tag,i//6,7)]+[spot(j)for j in pick]+[head()])
    # 首卷的五页、九处地物和链接可从总目寻回。
    for i in range(5):
        first=1965+i*5
        add(page('first67',i),[nav('试游一原序','first67',i,5)]+[line(j)for j in range(first,min(1987,first+5))]+[say(btn('九处新址','first67/sites'),btn('全卷','watergate'))])
    add('first67/sites',[spot(j)for j in range(2010,2019)]+[say(btn('试游一','first67'),btn('全卷','watergate'))])
    links=[];targets=[]
    for k,s in result.items():
        for ln in s.splitlines():
            assert ln.startswith('tellraw @s ')and len(ln.encode())<32767
            for obj in json.loads(ln[11:])[1:]:
                if 'clickEvent' not in obj:continue
                link=obj['clickEvent']['value'];assert link.startswith('/function ')
                target=link[10:];targets.append(target)
                if target.startswith('ymy:watergate') or target.startswith('ymy:first67'):assert target[4:] in result,target
                if target.startswith('ywalk:go/') and k in index.values():links.append(int(target.rsplit('/',1)[-1]))
    assert sorted(links)==list(range(3929,4183)) and len(fresh)==39
    meta=dict(groups=by,index=index,places=fresh,feature=feature,shore=waters,functions=len(result),links=len(targets),directions=len(links),sha=hashlib.sha256(js(sorted(result.items())).encode()).hexdigest())
    return result,meta
def assemble(folder):
    data,prior,scripts,callbacks,menu=old.assemble(old.P)
    assert len(prior)==1964
    for k,v in data.items():assert json.loads(js(v))==read(old.P/(k+'.json')),k
    paths=read(P/'all-2091.json')
    assert paths[:1964]==prior and len(paths)==2091
    geo=read(P/'ground/register.json')
    if folder!=P:assert read(folder/'walk-all.json')==paths and read(folder/'register.json')==geo
    data['encounters-key']=data.pop('route-key')
    data['route-key']=read(P/'route-key.json')
    for k in ['short','long']:
        item=read(P/(k+'.json'))
        assert item['hash']==data[k]['hash'] and item['points']==json.loads(js(data[k]['points']))
        data[k]=item
    fresh,info=book(paths,data['route-key'],geo)
    assert set(fresh).isdisjoint(scripts)
    scripts.update(fresh);data['watergate']=info
    assert len(callbacks)==48
    menu=menu+[say(txt('  两岸通行  ','gold','ymy:watergate'),txt(' 过闸穿墙 ','aqua','ymy:watergate/gates'),txt(' 127 段新路 ','yellow','ymy:watergate'),txt(' 39 处新址 ','aqua','ymy:watergate/sites'))]
    return data,paths,scripts,callbacks,menu
def main():
    guard()
    trial=sys.argv[1]in ('test','bench')
    folder=P if trial else AUDIT
    if not trial:assert folder.name=='audit77'and WORLD.parent.name=='edition77'
    records,paths,scripts,callbacks,links=assemble(folder)
    if not trial:
        for k,v in records.items():assert json.loads(js(v))==read(P/(k+'.json')),k
        home=WORLD/'datapacks/three_gardens/data/ymy/functions'
        menu=home/'menu.mcfunction'
        assert menu.is_file()and (home/'geo/r2048.mcfunction').is_file()
        for j,(k,s)in enumerate(scripts.items()):
            if j%100==0:guard()
            f=home/(k+'.mcfunction')
            assert f.resolve().is_relative_to(home)
            f.parent.mkdir(parents=True,exist_ok=True)
            f.write_text(s,encoding='utf8',newline='\n')
        existing=[ln for ln in menu.read_text('utf8').splitlines()if not any('/function ymy:'+n in ln for n in ('circuit','lanes','crossing','peach','visits','edges','sail','ashore','through','encounters','watergate','first67'))]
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
        if trial and k in ('route-key','short','long'):assert json.loads(js(s))==read(P/(k+'.json')),k
        else:(folder/(k+'.json')).write_text(js(s),'utf8')
    print('PASS',len(scripts),len(callbacks),len(links),records['watergate'])
if __name__=='__main__':main()
