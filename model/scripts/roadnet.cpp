#include <cstdint>
#include <vector>
#include <tuple>
#include <queue>
#include <algorithm>
#include <cmath>
#include <numeric>
#include <cassert>
using namespace std;
using U=uint32_t;
using H=uint16_t;
using B=uint8_t;
#define XP extern "C" __declspec(dllexport)
struct World {
    U w,d;const U *index; const H *grid;
    inline int delta(int k)const{return k%2?(k==1?(int)w:-(int)w):(k?-1:1);}
    inline U neighbor(U loc,U i,int k)const{
        U nib=(grid[3*i+2]>>(4*k))&15;
        if(!nib)return UINT32_MAX;
        return index[loc+delta(k)]+nib-1;
    }
    inline U y(U i)const{return grid[3*i];}
};
inline U lead(U* p,U i){while(i!=p[i]){p[i]=p[p[i]];i=p[i];}return i;}
XP int sets(U w,U d,const U* index,const H* grid,const B* cost,U* p,U* count){
    World v{w,d,index,grid};
    U M=index[w*d];
    iota(p,p+M,0);
    fill(count,count+M,1u);
    int edges=0;
    for(U loc=0;loc<w*d;loc++)for(U i=index[loc];i<index[loc+1];i++){
        if(cost[i]==255)continue;
        U a=lead(p,i);
        for(int k=0;k<2;k++){
            U b=v.neighbor(loc,i,k);
            if(b==UINT32_MAX)continue;
            if(b>=M||v.neighbor(loc+v.delta(k),b,k+2)!=i)return -2;
            if(cost[b]==255)continue;
            edges++;
            b=lead(p,b);if(a==b)continue;
            if(count[b]>count[a])swap(a,b);
            p[b]=a;count[a]+=count[b];count[b]=0;
        }
    }
    for(U i=0;i<M;i++)p[i]=lead(p,i);
    return edges;
}

XP int adjacent(U w,U d,const U* index,const H* grid,const B* cost,const U* sets,U* out,U limit){
    World v{w,d,index,grid};
    U n=0;
    for(U loc=0;loc<w*d;loc++)for(U i=index[loc];i<index[loc+1];i++){
        if(cost[i]==255)continue;
        for(int k=0;k<2;k++){
            if(k?(loc>=w*(d-1)):(loc%w==w-1))continue;
            U q=loc+v.delta(k);
            for(U b=index[q];b<index[q+1];b++)if(sets[i]!=sets[b]&&cost[b]!=255){
                int t=(int)v.y(b)-(int)v.y(i);
                if(abs(t)<20||abs(t)>32)continue;
                if(n<limit){out[2*n]=(t>0?i:b);out[2*n+1]=(t>0?b:i);}
                ++n;
            }
        }
    }
    return n;
}
