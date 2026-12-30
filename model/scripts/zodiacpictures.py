"""逐座存档近景、墨本水色、两岸上下的总图与原方块稿对照。"""
from zodiacviews import *
def render():
    for k in range(12):
        draw('a%d'%k,*sit(k),54,(990,810),2,96)
        draw('h%d'%k,*eyes(k,(1 if k%2 else -1)*29),41,(960,780),2,61)
        os.environ['YMY_ZODIAC']='0'
        p=v(origins[k])
        f=rot(y=-[123,57][k%2])@oz
        draw('b%d'%k,p+oy*3.22+f*8.65,p+oy*2.39,60,(840,754),2,82,folder='grid')
        os.environ['YMY_ZODIAC']='1'
    pairs=[('front',[3844,74.7,648.5],[3899.5,81.1,648.5],84),
       ('high',[3834,125,648.5],[3893.5,75.1,648.5],65),
       ('fish',[3865.5,79.1,646.5],[3895.4,79.,648.5],67),
       ('cascade',[3871.5,72.8,613.5],[3896,76,625.5],72),
       ('panel',[3869.5,70.8,639.5],[3882,70.38,634.5],73),
       ('seat',[3854.5,71.62,665.5],[3887.5,75.2,644.8],72),
       ('set1',[3863.18,76.86,656.5],[3882.5,72.4,665.3],71),
       ('set-1',[3863.18,76.86,640.5],[3882.5,72.4,631.7],71)]
    for key,p,q,angle in pairs:
        for ext,night,grid in [('',0.,0),('-dusk',.78,0),('-base',0.,1)]:
            os.environ['YMY_ZODIAC']='0'if grid else'1'
            draw(key+ext,p,q,angle,(1768,971),2,181,night,'grid' if grid else 'lettergrid')
    keep(directory/'views.json',pairs)
    print('PASS western basin',len(pairs),36)
if __name__=='__main__':render()
