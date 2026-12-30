"""分段位置改变时的配准。只比较原地平面，不从线宽倒算高度。"""
from pathlib import Path
from itertools import combinations
from statistics import mean,median
from math import sqrt
import csv,json,sys,hashlib
root=Path(__file__).resolve().parent
def errors(sheet,k,selected):
    sign=k*2-1
    t=sheet['line'][k]
    def column(i):
        return [4.75+i,5.25+i]if i in selected else[5+i]
    x=sum([column(i)for i in range(15)],[])
    assert len(x)==len(t)-1
    q=[(a+b)/2 for a,b in zip(t,t[1:])]
    return [sign*j-((p-sheet['mid'])/sheet['scale']) for j,p in zip(x,q)]
def evaluate(sheets,k,sel):
    e=[errors(sheet,k,sel)for sheet in sheets]
    out=[]
    for a in [*e,e[0]+e[1]]:
        out.append([sqrt(mean(j*j for j in a)),median(map(abs,a)),max(map(abs,a))])
    return out
def grade(selected):
    """半级为一单位，台心与岸路分别为 74 与 69。折面须为整顶楼梯，高端必须在整数格。"""
    if 14 in selected:return None,'末格需整面接岸路'
    if 0 in selected:return None,'首格需整面接台心'
    # 状态是到此格低边时的累计落差。仅同一高度的候选才比较偏离原坡的代价。
    live={0:(0,())}
    for i in range(15):
        out={};step=int(i in selected)
        for low,(score,starts)in live.items():
            for d in (low,low+1):
                if (i==0 and d)or (step and d%2)or d+step>10:continue
                val=score+(d-(2*i+2)//3)**2,starts+(d,)
                if d+step not in out or val<out[d+step]:out[d+step]=val
        live=out
    if 10 not in live:return None,'不能以半级顺接'
    return live[10][1],'可接平'
def report(sheets,folder):
    data=[];stats=[];titles=['方向','折级所在格（由台心向外，从一计）','第48版','第49版','接平条件','由内至外各格高边脚面']
    titles+=[q+x+'（格）'for q in ('第75页','第76页','合计')for x in ('横差均方根','横差绝对值中位数','横差绝对值最大值')]
    for k,old in enumerate(((3,9),(6,))):
        variants=list(combinations(range(15),2-k))
        E={a:evaluate(sheets,k,a)for a in variants}
        grades={a:grade(a)for a in variants}
        allowed=[a for a in variants if grades[a][0]]
        plain=min(variants,key=lambda a:E[a][2][0])
        select=[min(allowed,key=lambda a:E[a][j][0])for j in range(3)]
        chosen=select[-1]
        s=chosen
        assert s==((6,13),(13,))[k]
        assert grades[s][0]==tuple(8 if i==13 else (2*i+2)//3 for i in range(15))
        print('choice',k,select,'former',old,[[round(u,4)for u in q]for q in E[old]],'current',[[round(u,4)for u in q]for q in E[s]])
        for a in variants:
            data.append(['西东'[k],' '.join(str(i+1)for i in a),'是'if a==old else'','是'if a==chosen else'',grades[a][1],' '.join(f'{74-d/2:g}'for d in (grades[a][0]or ())),*[round(y,6)for x in E[a]for y in x]])
        stats.append(dict(source_pages=[75,76],best=chosen,former=old,each=select,original=E[old],new=E[chosen],total=len(variants),valid=len(allowed),unconstrained=plain,unrestrained=E[plain],levels=grades[chosen][0]))
    assert len(data)==120
    f=folder/'北阶分格比较.csv'
    with f.open('w',encoding='utf-8-sig',newline='')as out:csv.writer(out).writerows([titles]+data)
    return dict(records=stats,sha=hashlib.sha256(f.read_bytes()).hexdigest())
