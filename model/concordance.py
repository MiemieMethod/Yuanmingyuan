"""Crosswalk from the forty historical views to the 105-place topographic index."""
from pathlib import Path
import re,csv,json
from tour import GROUPS
ROOT=Path(__file__).resolve().parent
ATLAS=ROOT/'atlas'
NUMBERS=[3,5,11,10,12,13,14,15,19,16,17,4,20,22,18,21,34,35,33,24,
         23,31,32,37,40,41,39,47,45,50,49,57,55,54,51,56,42,25,27,8]
# Hand-checked right-hand captions on odd pages 7–85 of file 59.
GOUACHE=[14,1,3,2,37,15,34,28,12,39,8,19,38,29,24,33,11,26,17,16,
         7,6,32,30,9,10,36,23,13,31,25,27,18,4,35,5,21,22,20,40]
COMMENTS={
    1:'题图用早期格局，咸丰时配殿与室内另据后期图档。',
    3:'九洲清晏西路按道光以后慎德堂校正。刻本书签作九州清晏。',
    5:'诗册的电子书签在此处有误字，索引统一依绢本景名。',
    8:'早期跨水构筑不能直接沿用于咸丰年间。',
    12:'圆明园内的长春仙馆，另园长春园有独立的宫门与景区。',
    13:'水粉题作萬芳安和。桥数与室内格局按后期证据取舍。',
    15:'绘画所见活动仅辅助判断校场的空地与视线。',
    28:'水粉题作四宜書室。属北部大船坞西北的安澜园。对应总图第47号片区，细看点为「安澜园·四宜书屋」，与绮春园第97号同名书屋分列。',
    31:'水粉第65页题签倒置。东侧石桥及台亭与双峰插云相接。',
    32:'指福海三岛，外岛与陆岸不另架桥。',
    33:'所标点在接秀山房与观澜堂一带。',
    34:'福海东南一景。绮春园另有别有洞天，见第93号。',
    36:'水粉原题西湖晚景。右岸屋舍、远楼与湖中苇丛的次序与绢本相合，作为图像比对，不据此改名。',
    39:'诗刻本书签作麯院風荷。'
}
def toc(start):
    files=list(ATLAS.glob(start+'*.toc.txt'))
    assert len(files)==1,files
    return Path(files[0]).read_text('utf8').splitlines()
def table():
    with (ATLAS/'资料目录.csv').open(encoding='utf-8-sig')as f:d=list(csv.DictReader(f))
    index=[v for _,s in GROUPS for v in s.split()]
    silk={int(e[:4]):e[4:].strip()for e in toc('圆明园四十景图咏') if re.match(r'^\d{4}   \S{4}$',e)and int(e[:4])>=4}
    litho={e.strip().split()[-1]:int(e[:4]) for e in toc('0御制圆明园图咏') if re.match(r'^\d{4}     \S{4}$',e)}
    poetry=[int(e[:4])for e in toc('御制圆明园诗')if re.match(r'^\d{4} \S{4}  \S+',e)]
    assert len(d)==1441 and len(silk)==len(litho)==len(poetry)==40,(len(d),len(silk),len(litho),len(poetry))
    assert sorted(GOUACHE)==list(range(1,41)) and len(set(NUMBERS))==40
    assert sum(int(d[i]['页数'])for i in range(564,568))==int(d[568]['页数'])
    out=[]
    for n,t in enumerate(NUMBERS,1):
        sj=3*n+1; title=silk[sj]; order=GOUACHE.index(n)+1
        img=n+15
        assert title in d[img]['档案'],(title,d[img])
        assert title in index[t-1]or n==28,(n,title,t,index[t-1])
        p=poetry[n-1]
        group=564+(n-1)//10
        page=p-sum(int(d[k]['页数'])for k in range(564,group))
        assert 0<page<=int(d[group]['页数'])
        out.append(dict(view=n,title=title,no=t,location=index[t-1],photo=img,silk=sj,gouache=5+order*2,
            order=order,litho=litho[title],poem=p,volume=group,leaf=page,remark=COMMENTS.get(n,'')))
    return out
def crosslinks(item):
    return [
        [item['photo'],0,'绢本原幅 · 第'+str(item['view'])+'景'],
        [58,item['silk'],'绢本合册 · 画与题诗'],
        [59,item['gouache'],'水粉画谱 · 第'+str(item['order'])+'幅'+('（西湖晚景，按构图参照）'if item['view']==36 else '')],
        [568,item['poem'],'御制诗影印 · 卷'+str(item['volume']-563)],
        [207,item['litho'],'光绪石印图咏 · 该景起页']]
def write(dst):
    rows=table()
    dst=Path(dst);dst.mkdir(parents=True,exist_ok=True)
    with (dst/'四十景异本对照.csv').open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f)
        w.writerow('绢本景号 景名 平面图景号 游戏游览点 高清原图资料号 绢本合订页 水粉画谱页 水粉幅次 光绪图咏起页 御制诗合册起页 御制诗分册资料号 诗分册起页 版本与定位说明'.split())
        for row in rows:w.writerow(row.values())
    return rows
if __name__=='__main__':print('核对景次',len(write(ATLAS)))
