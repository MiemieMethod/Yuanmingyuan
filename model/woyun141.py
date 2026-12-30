"""G952 卧云轩西接山嘴。展品3、样086-4及故宫Y007据岸形，低堤及堤下过水做法推拟。"""

def apply(A,low,ox=0,oz=0,sid=None,book=None):
    if sid is None:
        from blockstates import sid
    air,water,stone,rough,dress,step,soil,trail,brick,tuff=map(sid,(
        'air','water','stone','andesite','polished_andesite','andesite_slab',
        'dirt','coarse_dirt','stone_bricks','tuff'))
    def get(x,y,z):
        return int(A[z-oz,y-low,x-ox])
    todo=[]
    for z in range(2711,2716):
        edge=abs(z-2713)==2
        for x in range(3155,3184):
            wet=3156<=x<3180
            # 只在两岸相对的原浅滩上起堤。新岸或已有跨水物均先停下复查。
            if wet:
                bed=65
                while bed>=62 and get(x,bed,z)==water:
                    bed-=1
                if not 62<=bed<=64 or 3165<=x<=3169 and bed!=62:
                    raise ValueError(('卧云轩西汊水底变化',x,z,bed))
            else:
                bed=67 if x==3183 else 66
                if get(x,65,z)!=soil:
                    raise ValueError(('卧云轩西汊岸脚变化',x,z))
            if (any(get(x,y,z) in (air,water) for y in (bed-1,bed))
                or any(get(x,y,z)!=air for y in range(max(66,bed+1),72))):
                raise ValueError(('卧云轩西堤占位或岸石变化',x,z))
            # 七列过水。两边各挑出一层承石，中间五列净空两整格。
            start=68 if 3165<=x<=3169 else 67 if x in (3164,3170) else bed+1
            top=67 if x<=3156 else 68
            for y in range(start,top+1):
                if y==top:
                    if x in (3155,3157) and not edge:
                        v=step
                    elif x<=3158 or x>=3182:
                        v=rough if edge else dress
                    elif 3163<=x<=3171:
                        v=brick if edge else rough
                    elif edge:
                        v=rough if x%3 else stone
                    else:
                        v=trail if (x+2*z)%7 else rough
                elif 3163<=x<=3171:
                    v=brick if y==67 else stone
                elif edge or x in (3156,3179):
                    v=tuff if (x+y+z)%4==0 else stone
                else:
                    v=soil
                todo.append((x,y,z,v))
    for x,y,z,v in todo:
        A[z-oz,y-low,x-ox]=v
        if book is not None:book.append([x,y,z,int(v)])
    return len(todo)
