from zodiacart import *
import os,view
def draw(pic,key,aim,angle,wh=(682,554),ss=1,radius=50,night=0,folder='lettergrid',sub='sample',light=(-.84,.89,-.26)):
    check()
    file=directory/sub/(str(pic)+'.webp')
    view.render(file,key,aim,w=wh[0],h=wh[1],ss=ss,threads=10,folder=CACHE/folder,sun=light,fov=angle,radius=radius,night=night)
    print(pic,file.stat().st_size,flush=True)
def sit(k):
    p=v(origins[k]);f=rot(y=-(123 if k%2==0 else 57))@oz
    return p+[0,2.367,0]+f*4.87,p+[0,1.417,0]
def eyes(k,angle):
    spec=json.loads((directory/'features.json').read_text('utf8'))['figures'][k]
    R=rot(y=-spec['azimuth'])
    p=v(spec['base'])+oy*(spec['height']*.555)+R@oz*(spec['depth']*.116)
    eye=p+(R@rot(0,angle))@oz*(1.42+max(.0,spec['height']-.52)*1.47+.31*(k==1)+.14*(k==0))+oy*.173
    return eye,p
def main(cmds):
    if 'figures'in cmds:
        for k in range(12):draw('a%d'%k,*sit(k),54)
    if 'faces'in cmds:
        for k in range(12):draw('h%d'%k,*eyes(k,(1 if k%2 else -1)*29),41)
    if 'sets'in cmds:
        for s in (-1,1):draw('set%d'%s,[3863.18,76.86,648.5+8*s],[3882.5,72.4,648.5+16.8*s],71,(1312,629),1,118)
        draw('front',[3844,74.7,648.5],[3899.5,81.1,648.5],84,(1640,897),1,198)
if __name__=='__main__':main(sys.argv[1:])
