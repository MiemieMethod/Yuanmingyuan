// Java 1.20.1: compile a bidirectional walking graph from the exact Mojang collision table.
// Poses refer to the player's feet at block centres. No jumps, swimming, doors changed,
// free-flying or minecarts. Independent Python verification in walkroute.py.
#include <cstdint>
#include <cmath>
#include <algorithm>
#include <cstring>
#include <vector>
#include <utility>
#include <limits>
#include <cassert>
#include <array>
using namespace std;
using I=uint32_t;
using H=uint16_t;
#define XP extern "C" __declspec(dllexport)
constexpr double eps=1e-7,ht=1.800001,rad=.300001,rise=.60000001;
constexpr int L=60,B=59;
struct Box {double a,b,l,h; H t;};
struct Span{double l,h;H t;};
struct Floor {double y,cap;H mat;};
struct Range {H n; Floor p[15];};
struct Model{
    vector<Span> centre;
    vector<Box> sweeps[2];
    bool cut=false, full=false, wet=false, piston=false;
};
static Model shapes[65536];
XP void init(int n, int* offset,double* boxes, const uint8_t* codes){
    for(int t=0;t<n;t++){
        auto &m=shapes[t];m=Model{};
        m.full=codes[t]&1;m.wet=codes[t]&2;m.piston=codes[t]&4;
        if(m.piston)continue;
        for(int i=offset[t];i<offset[t+1];i++){
            auto *p=boxes+6*i;
            if(p[0]>.5+rad||p[3]<.5-rad||p[2]>.5+rad||p[5]<.5-rad)m.cut=true;
            else m.centre.push_back({p[1],p[4],(H)t});
            if(p[0]>eps||p[2]>eps||p[3]<1-eps||p[5]<1-eps)m.cut=true;
            for(int axis=0;axis<2;axis++){
                int u=axis?2:0,v=2-u;
                if(p[v]<.5+rad&&p[v+3]>.5-rad)
                    m.sweeps[axis].push_back({p[u]-.5-rad,p[u+3]-.5+rad,p[1],p[4],(H)t});
            }
        }
    }
}
static int poses(vector<Span>& faces,Range& R){
    R.n=0;
    sort(faces.begin(),faces.end(),[](auto& a,auto& b){return a.l<b.l||(a.l==b.l&&a.h<b.h);});
    double y=-999;H mat=0;
    auto append=[&](double high){
        if(y<60-eps||abs((y-floor(y))-.99)<eps)return 0;
        if(R.n==15)return -1;
        R.p[R.n++]={y,high,mat};return 0;
    };
    for(auto &f:faces){
        if(f.l-y>=ht && append(f.l))return -1;
        if(f.h>y){y=f.h;mat=f.t;}
    }
    return append(9999.);
}
static inline bool covered(const H* u,int j){return shapes[u[j]].wet&&j+1<B&&shapes[u[j+1]].full;}
static inline bool fits(Floor a,Floor b){
    double peak=max(a.y,b.y)+ht;
    return abs(b.y-a.y)<=rise&&peak<=min(a.cap,b.cap)+eps;
}
int through(Floor start,const vector<Range>& Q,bool rev){
    int loc=-1,n=Q.size();
    for(int r=1;r<n;r++){
        const auto& layer=Q[rev?n-r-1:r];
        double best=rise+eps;int k=-1;
        for(int i=0;i<layer.n;i++){
            double e=abs(layer.p[i].y-start.y);
            if(e<best){k=i;best=e;}
        }
        if(k<0||!fits(start,layer.p[k]))return -1;
        start=layer.p[k];loc=k;
    }
    return loc;
}
// State numbers and adjacency are packed separately. Direction order east, south, west, north.
// Each nibble stores the one-based pose number at the adjacent column. Zero means blocked.
XP int scan(int width,int height,const H *cube,uint8_t* count,H* out,I limit){
    int W=width+2,D=height+2,N=W*D;
    vector<Range> data(N);vector<uint8_t> cut(N);
    vector<Span> spans;vector<I> index(N,UINT32_MAX);
    I used=0;vector<Box> all;vector<double> times;vector<Range> q;
    for(int s=0;s<N;s++){
        int x=s%W,z=s/W;
        if((!x||x==W-1)&&(!z||z==D-1))continue;
        const H* u=cube+s*B;
        spans.clear();bool partial=false;
        for(int j=0;j<B;j++)if(u[j]){
            auto& M=shapes[u[j]];if(M.piston)return -10;
            partial|=M.cut;
            bool cover=covered(u,j);
            for(auto a:M.centre)spans.push_back({L+j+a.l,L+j+(cover?min(1.,a.h):a.h),u[j]});
        }
        Range& R=data[s];if(poses(spans,R))return -2;
        cut[s]=partial;
        if(!x||!z||x==W-1||z==D-1)continue;
        count[(z-1)*width+x-1]=R.n;
        if(used+R.n>=limit)return -3;
        index[s]=used;
        for(int j=0;j<R.n;j++){
            auto y=R.p[j].y;
            if(abs(y*32-round(y*32))>eps)return -4;
            out[3*used]=(H)round(y*32);
            out[3*used+1]=R.p[j].mat;out[3*used+2]=0;++used;
        }
    }
    auto edge=[&](int a,int b,int axis)->int{
        auto &A=data[a], &C=data[b];
        if(!A.n||!C.n)return 0;
        auto put=[&](int i,int j){
            if(index[a]!=UINT32_MAX)out[(index[a]+i)*3+2]|=(j+1)<<(4*axis);
            if(index[b]!=UINT32_MAX)out[(index[b]+j)*3+2]|=(i+1)<<(8+4*axis);
        };
        if(!cut[a]&&!cut[b]){
            for(int i=0;i<A.n;++i)
                for(int j=0;j<C.n;++j)
                    if(fits(A.p[i],C.p[j]))put(i,j);
            return 0;
        }
        all.clear();times.clear();times.push_back(0);times.push_back(1);
        for(int k=0;k<=1;k++){
            auto u=cube+(k?b:a)*B;
            for(int j=0;j<B;j++)if(u[j]){
                bool cover=covered(u,j);
                for(auto v:shapes[u[j]].sweeps[axis]){
                    v.a+=k;v.b+=k;
                    if(v.a>=1-eps||v.b<=eps)continue;
                    if(v.a>0)times.push_back(v.a);
                    if(v.b<1)times.push_back(v.b);
                    v.l+=L+j;
                    v.h=L+j+(cover?min(1.,v.h):v.h);
                    all.push_back(v);
                }
            }
        }
        sort(times.begin(),times.end());
        q.clear();q.push_back(A);
        for(I l=1;l<times.size();++l){
            if(times[l]-times[l-1]<=3*eps)continue;
            double u=(times[l]+times[l-1])*.5;
            spans.clear();for(auto &v:all)if(v.a+eps<u&&u<v.b-eps)spans.push_back({v.l,v.h,v.t});
            q.emplace_back();
            if(poses(spans,q.back()))return -5;
        }
        q.push_back(C);
        for(int i=0;i<A.n;i++){
            int j=through(A.p[i],q,false);
            if(j>=0&&through(C.p[j],q,true)==i)put(i,j);
        }
        return 0;
    };
    for(int z=1;z<D-1;z++) for(int x=0;x<W-1;x++){
        auto s=z*W+x;if(edge(s,s+1,0))return -6;
    }
    for(int z=0;z<D-1;z++) for(int x=1;x<W-1;x++){
        auto s=z*W+x;if(edge(s,s+W,1))return -7;
    }
    return used;
}
