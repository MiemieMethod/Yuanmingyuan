"""夹道俯视图，面南。投影中心为御道中线，水平画幅 133 格。"""
from baroquebase import *
from view import render
from PIL import Image
import os
def main():
    check()
    x,y,z=4204.5,164,697.5
    os.environ['YMY_ENTITIES']='1'
    os.environ['YMY_SCREEN_STUDY']=''
    file=work/'footing.webp'
    render(file,[x,y,z],[x,71,z+.000001],2280,1290,ss=2,radius=146,threads=8,ortho=133,
        sun=(.5,.92,-.4),night=.035,fog=.000009,folder=CACHE/'lettergrid')
    with Image.open(file) as im:assert im.size==(2280,1290);im.load()
    save(work/'plan.json',dict(origin=[x,z],width=133,sha=hashlib.sha256(file.read_bytes()).hexdigest()))
    print('PASS map',file.stat().st_size)
if __name__=='__main__':main()
