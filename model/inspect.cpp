// Six-connected physical support survey and multi-height pedestrian component survey.
// No game content or server code. Coordinates in the full assembled field, z -> y -> x.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <vector>
#include <omp.h>
#include <unordered_map>
using namespace std;
using mask=__uint128_t;
using id=uint32_t;
inline unsigned low(mask v){
    return uint64_t(v)?__builtin_ctzll(uint64_t(v)):64+__builtin_ctzll(uint64_t(v>>64));
}
inline mask b(int k){return mask(1)<<k;}
struct Field {
    int w, h, d, base;
    const uint16_t *a;
    const uint8_t *traits;
    inline uint16_t read(int col,int y)const {
        return a[((size_t)(col/w)*h+(y-base))*w+col%w];
    }
    template<class F> inline void neighbors(id col,F f)const{
        if(col>=w)f(col-w);
        if(col<id(w*(d-1)))f(col+w);
        const id x=col%w;
        if(x)f(col-1);
        if(x+1<w)f(col+1);
    }
};
extern "C" __declspec(dllexport)
int clusters(const uint16_t*a,int w,int h,int d,int base,const uint8_t *flags,id *out,int maxout,id *details,int maxdetails,int threads){
    const Field field={w,h,d,base,a,flags};
    const int bottom=55;
    const id size=w*d;
    if(uint64_t(size)*128>=0xffffffffull)return -1;
    vector<mask> todo(size);
    vector<uint8_t> ht(size);
    omp_set_num_threads(threads);
    int overflow=0;
    #pragma omp parallel for schedule(static) reduction(+:overflow)
    for(int z=0;z<d;z++){
        mask *row=todo.data()+z*w;
        for(int k=0;k<base+h-bottom;k++){
            auto q=a+((size_t)z*h+bottom-base+k)*w;
            if(k>=128){
                for(int x=0;x<w;x++)overflow+=!!(flags[q[x]]&1);
                continue;
            }
            mask bit=b(k);
            for(int x=0;x<w;x++)if(flags[q[x]]&1)row[x]|=bit;
        }
        for(int x=0;x<w;x++){
            mask v=row[x];
            ht[z*w+x]=v==~mask(0)?128:low(~v);
            row[x]=v&(v+1);
        }
    }
    if(overflow)return -2;
    vector<id> q;
    id n=0,offset=0;
    for(id c=0;c<size;c++)while(todo[c]){
        q.clear();bool fixed=false;
        int j=low(todo[c]);
        todo[c]^=b(j);
        q.push_back(c*128+j);
        for(int i=0;i<q.size();i++){
            const id cell=q[i]>>7, k=q[i]&127;
            auto add=[&](id t,id y){
                if(y<ht[t]){fixed=true;return;}
                mask bit=b(y);
                if(todo[t]&bit){todo[t]^=bit;q.push_back(t*128+y);}
            };
            field.neighbors(cell,[&](id t){add(t,k);});
            if(k>0)add(cell,k-1);
            if(k<127)add(cell,k+1);
        }
        if(!fixed){
            int x0=w,y0=bottom+128,z0=d,x1=-1,y1=-1,z1=-1;
            for(auto elt:q){
                int p=elt>>7, x=p%w,y=(elt&127)+bottom,z=p/w;
                x0=min(x,x0); y0=min(y,y0); z0=min(z,z0);
                x1=max(x,x1); y1=max(y,y1); z1=max(z,z1);
                if(offset<maxdetails)details[offset]=elt;
                offset++;
            }
            if(n<maxout){
                id *r=out+n*10;
                r[0]=q.size();r[1]=x0;r[2]=y0;r[3]=z0;r[4]=x1;r[5]=y1;r[6]=z1;
                r[7]=offset-q.size();r[8]=field.read(c,j+bottom);r[9]=c*128+j;
            }
            n++;
        }
    }
    return n;
}
// flags: 1 object, 2 foot support, 4 unoccupied, 8 climbable, 16 lower half-block.
// Each visited column records the component of its lowest usable floor.
// A single component may have multiple interconnected floors, stairs, tunnels and bridges.
extern "C" __declspec(dllexport)
int paths(const uint16_t*a,int w,int h,int d,int base,const uint8_t *flags,
          const id *xyz,int goals,id *result,id *map,uint8_t *height,id *counts,int maxcount,int threads){
    const Field field={w,h,d,base,a,flags};
    const int bottom=62;
    const id size=w*d;
    if(uint64_t(size)*128>=0xffffffffull)return -1;
    vector<mask> todo(size),extra(size),climb(size),lowhalf(size);
    vector<uint8_t> has(size);
    unordered_multimap<id,int> index;
    for(int i=0;i<goals;i++){
        int x=xyz[i*3],y=int(xyz[i*3+1])-bottom,z=xyz[i*3+2];
        if(y<0||y>127||x<0||x>=w||z<0||z>=d)return -3;
        index.emplace((z*w+x)*128+y,i);
        has[z*w+x]=1;
    }
    omp_set_num_threads(threads);
    #pragma omp parallel for schedule(static)
    for(int z=0;z<d;z++){
        auto tw=todo.data()+z*w, te=extra.data()+z*w, tc=climb.data()+z*w, tl=lowhalf.data()+z*w;
        for(int k=0;k<min(128,base+h-bottom-2);k++){
            auto q=a+((size_t)z*h+bottom-base+k)*w;
            mask bit=b(k);
            for(int x=0;x<w;x++){
                auto prev=flags[q[x-w]], here=flags[q[x]];
                if(!((prev&2)||((prev|here)&8)))continue;
                if((here&flags[q[x+w]]&4)==0)continue;
                // A raised trapdoor occupies just 3/16 at one edge. The body at center clears it.
                if((here|flags[q[x+w]]|flags[q[x+2*w]])&224)has[z*w+x]|=2;
                tw[x]|=bit;
                if(flags[q[x+2*w]]&4)te[x]|=bit;
                if((here|prev)&8)tc[x]|=bit;
                if(prev&16)tl[x]|=bit;
            }
        }
        for(int x=0;x<w;x++)if(tw[x])height[z*w+x]=bottom+low(tw[x]);
    }
    vector<id> q;
    id n=0;
    auto fill=[&](id col,int step){
        auto first=b(step);
        if(!(todo[col]&first))return;
        ++n;q.clear();todo[col]^=first;q.push_back(col*128+step);
        for(int i=0;i<q.size();i++){
            const id pos=q[i], cell=pos>>7, k=pos&127;
            const mask bit=b(k);
            if(has[cell]&1){
                auto r=index.equal_range(pos);
                for(auto it=r.first;it!=r.second;it++)result[it->second]=n;
            }
            if(height[cell]==bottom+k)map[cell]=n;
            auto add=[&](id t,mask m){
                m&=todo[t];
                todo[t]^=m;
                while(m){q.push_back(t*128+low(m));m&=m-1;}
            };
            field.neighbors(cell,[&](id t){
                mask choices=bit;
                if(extra[cell]&bit){
                    mask up=bit<<1;
                    if(lowhalf[cell]&bit)up&=lowhalf[t];
                    choices|=up;
                }
                if(lowhalf[t]&(bit>>1)){
                    if(lowhalf[cell]&bit)choices|=(bit>>1)&extra[t];
                }else choices|=(bit>>1)&extra[t];
                if((has[cell]|has[t])&2){
                    // Keep crossing symmetric even on a one-block step. Check the swept height
                    // on both sides of the shared face. Codes 1,2,3,4 denote -x,+x,-z,+z.
                    const int delta=int(t)-int(cell);
                    const int edge=delta==-1?1:delta==1?2:delta==-w?3:4;
                    const int opposite=((edge-1)^1)+1;
                    choices&=todo[t];
                    mask remaining=choices;
                    while(remaining){
                        const int other=low(remaining);
                        remaining&=remaining-1;
                        for(int y=bottom+min(int(k),other);y<=bottom+max(int(k),other)+1;y++){
                            if((flags[field.read(cell,y)]>>5)==edge||(flags[field.read(t,y)]>>5)==opposite){
                                choices&=~b(other);break;
                            }
                        }
                    }
                }
                add(t,choices);
            });
            if(climb[cell]&bit)add(cell,((bit<<1)|(bit>>1))&climb[cell]);
        }
        if(n<maxcount)counts[n]=q.size();
    };
    for(int i=0;i<goals;i++)if(!result[i])
        fill(xyz[i*3+2]*w+xyz[i*3],xyz[i*3+1]-bottom);
    for(id col=0;col<size;col++)while(todo[col])fill(col,low(todo[col]));
    return n;
}
