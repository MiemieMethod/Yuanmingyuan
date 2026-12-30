// Spherical, perspective and orthographic inspection of the actual exported blocks. No texture assets.
#include <cmath>
#include <cstdint>
#include <algorithm>
#include <vector>
#include <unordered_map>
#include <atomic>
#include <thread>
using std::min; using std::max; using std::abs;
struct V{
    double x,y,z;
    double& operator[](int i){return i==0?x:(i==1?y:z);}
    double operator[](int i) const{return i==0?x:(i==1?y:z);}
    V operator+(V b)const{return{x+b.x,y+b.y,z+b.z};}
    V operator-(V b)const{return{x-b.x,y-b.y,z-b.z};}
    V operator*(double k)const{return{x*k,y*k,z*k};}
    V operator*(V b)const{return{x*b.x,y*b.y,z*b.z};}
    double dot(V b)const{return x*b.x+y*b.y+z*b.z;}
    V cross(V b)const{return{y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
    V unit()const{return *this*(1.0/std::sqrt(dot(*this)+1e-21));}
};
static double sat(double a){return std::max(0.,std::min(1.,a));}
static double fract(double a){return a-std::floor(a);}
static uint32_t mix(uint32_t x){x^=x>>16;x*=0x7feb352d;x^=x>>15;x*=0x846ca68b;return x^(x>>16);}
static double rand3(int x,int y,int z){return mix(x*145401u^y*4511277u^z*345637u)*(1./4294967296.0);}
struct Cell{
    V tint;
    int flags=0;
    std::vector<std::pair<V,V>> boxes;
};
struct Hit{int state,x,y,z;V p,n;double distance;};
#include "fine.cpp"
struct Scene{
    DisplaySet fine;
    int nx,ny,nz,sx,sz,base_y;
    const uint8_t* mural=nullptr;
    const uint16_t* grid;
    std::vector<Cell> table;
    V sun,sky={171,212,231};
    double fog,night;
    std::unordered_map<size_t,const uint8_t*> tablets;
    // A colour tile is attached only to the named face of the backing block.
    std::unordered_map<size_t,const uint8_t*> frontals;
    std::vector<uint8_t> lights;
    size_t index(int x,int y,int z)const{return (size_t(z)*ny+y)*nx+x;}
    double illumination(int x,int y,int z)const{
        if(x<0||y<0||z<0||x>=nx||y>=ny||z>=nz||lights.empty())return 0.;
        return lights[index(x,y,z)]/15.;
    }
    void radiance(){
        if(size_t(nx)*ny*nz>=4294967295ull)return;
        std::vector<uint32_t> q;
        const size_t dim=size_t(nx)*ny*nz;
        lights.resize(dim);
        for(uint32_t i=0;i<dim;i++)if(grid[i]){
            if(auto l=table[grid[i]].flags>>12){lights[i]=uint8_t(l);q.push_back(i);}
        }
        for(size_t j=0;j<q.size();j++){
            uint32_t p=q[j];int l=lights[p]-1;if(l<=0)continue;
            int x=p%nx,y=(p/nx)%ny,z=p/(nx*ny);
            auto push=[&](int k){
                int id=grid[k],flags=id?table[id].flags:0;
                if(id&&!(flags&(1|2|4|256|512)))return;
                int b=l-!!(flags&4);
                if(lights[k]>=b)return;
                lights[k]=b;q.push_back(k);
            };
            if(x)push(p-1);if(x+1<nx)push(p+1);
            if(y)push(p-nx);if(y+1<ny)push(p+nx);
            if(z)push(p-(nx*ny));if(z+1<nz)push(p+(nx*ny));
        }
    }
    uint16_t block(int x,int y,int z)const{
        return uint32_t(x)<uint32_t(nx)&&uint32_t(y)<uint32_t(ny)&&uint32_t(z)<uint32_t(nz)?grid[(size_t(z)*ny+y)*nx+x]:0;
    }
    bool trace(V origin,V ray,Hit& h,double maxT,bool shadows,bool refl=false)const{
        if(!fine.nodes.empty()){
            Hit front;
            if(fine.find(origin,ray,front,maxT,false)){
                Hit sample;
                if(gridTrace(origin,ray,sample,front.distance,shadows,refl)&&sample.distance<front.distance)h=sample;
                else h=front;
                return true;
            }
        }
        return gridTrace(origin,ray,h,maxT,shadows,refl);
    }
    bool gridTrace(V origin,V ray,Hit& h,double maxT,bool shadows,bool refl)const{
        double t=.0001,f=maxT;
        V inv;
        int dim[]={nx,ny,nz};int axis=1;
        for(int i=0;i<3;i++){
            if(abs(ray[i])<1e-10)ray[i]=1e-10;
            inv[i]=1/ray[i];
            double a=-origin[i]*inv[i],b=(dim[i]-origin[i])*inv[i];
            if(a>b)std::swap(a,b);
            if(a>t){t=a;axis=i;}
            f=min(f,b);
        }
        if(t>=f)return false;
        V p=origin+ray*(t+.00001);
        int c[3]={(int)floor(p.x),(int)floor(p.y),(int)floor(p.z)};
        int step[3];V edge,delta;
        for(int i=0;i<3;i++){
            step[i]=ray[i]>0?1:-1;
            edge[i]=(c[i]+(step[i]>0)-origin[i])*inv[i];
            delta[i]=abs(inv[i]);
        }
        while(t<f){
            int x=c[0],y=c[1],z=c[2];
            int id=block(x,y,z);
            if(id){
                auto &cell=table[id];
                int flags=cell.flags;
                double best=1e9;
                int face=axis;
                if(!((flags&1)&&(shadows||refl))&&!((flags&2)&&shadows)){
                    if(cell.boxes.empty()){best=t;}
                    else{
                        V rel=origin-V{double(x),double(y),double(z)};
                        for(auto &box:cell.boxes){
                            V a=(box.first-rel)*inv,b=(box.second-rel)*inv;
                            double close=max(t,max(min(a.x,b.x),max(min(a.y,b.y),min(a.z,b.z))));
                            double far=min(max(a.x,b.x),min(max(a.y,b.y),max(a.z,b.z)));
                            if(close<far-1e-8&&close<best){
                                best=close;
                                face=abs(min(a.y,b.y)-close)<1e-7?1:(abs(min(a.x,b.x)-close)<1e-7?0:2);
                            }
                        }
                    }
                    if(best<1e8){
                        V q=origin+ray*best;
                        if((flags&4)&&(rand3(int(q.x*6),int(q.y*6),int(q.z*6))<(shadows?.46:.145))){}
                        else {
                            V normal={0,0,0};normal[face]=-step[face];
                            h={id,x,y,z,q,normal,best};
                            return true;
                        }
                    }
                }
            }
            axis=(edge.x<edge.z)?(edge.x<edge.y?0:1):(edge.z<edge.y?2:1);
            t=edge[axis];edge[axis]+=delta[axis];c[axis]+=step[axis];
        }
        return false;
    }
    V skyAt(V dir)const{
        double t=std::pow(sat(dir.y),.58),c=std::pow(sat(dir.dot(sun)),8);
        V noon=V{231,233,222}*(1-t)+V{107,172,217}*t+V{35,30,19}*c;
        V dusk=V{123,134,157}*(1-t)+V{16,36,70}*t+V{160,91,45}*c;
        return noon*(1-night)+dusk*night;
    }
    V color(V o,V dir,double r1,double r2,int level=0)const{
        Hit h;
        if(!trace(o,dir,h,19000,false,level==1))return skyAt(dir);
        if(mural && dir.x<-.0000001 && o.x+sx>1266.03125){
            double dist=(1266.03125-o.x-sx)/dir.x;
            if(dist<h.distance && dist>0){
                V hit=o+dir*dist;
                double u=2429-hit.z-sz,v=78-hit.y-base_y;
                if(u>=0&&u<18&&v>=0&&v<6){
                    int i=int(u*128),j=int(v*128);
                    auto px=mural+3*(j*2304+i);
                    V pigment={double(px[0]),double(px[1]),double(px[2])};
                    double l=illumination(1266-sx,int(hit.y),int(hit.z));
                    double glow=l*l*(.42+.69*night);
                    V ambient=V{.584,.624,.678}*(.825*(1-night))+V{.16,.211,.30}*(.825*night);
                    V ink=pigment*(ambient+V{1.,.665,.308}*glow)+V{15,7,1}*glow;
                    double mist=sat(1-exp(-dist*fog*(level?.55:1)));
                    return ink*(1-mist)+(V{210,224,222}*(1-night)+V{73,91,117}*night)*mist;
                }
            }
        }
        V n=h.n,p=h.p;
        auto &mat=table[h.state];
        V c=mat.tint;
        double a=rand3(h.x+sx,h.y,h.z+sz);
        double u=n.x?p.z:p.x,v=n.y?p.z:p.y;
        double slope=rand3(int(floor(u*9)),int(floor(v*9)),h.state);
        c=c*(.943+.084*a+.039*slope);
        if(mat.flags&4){
            double patch=std::sin(.019*(p.x+sx)+.047*(p.z+sz));
            c=c*V{1+.057*patch,1+.019*patch,1-.059*patch}*(.865+.27*slope);
        }
        if(mat.flags&8){
            if(fract(v*2)<.046||fract(u+.5*(int(floor(v*2))&1))<.024)c=c*.86;
        }
        if(mat.flags&16){
            if(fract(u*3)<.10)c=c*.80;
            else if(fract(v*2)<.08)c=c*1.078;
        }
        if((mat.flags&2048)&&n.y==0){
            // Bindings on a two-tier shelf. Palette chosen per volume, with exposed wood rails.
            int slot=int(fract(u)*7),row=int(fract(v)*2);
            double t=fract(v*2),s=fract(u*7),seed=rand3(h.x+sx+h.z+sz,slot,h.y*3+row);
            if(t>.09&&t<.81+.125*seed){
                static const V colors[]={{91,66,50},{166,60,39},{43,76,75},{138,103,49},
                    {60,68,95},{112,44,36},{184,157,104},{62,100,86}};
                c=colors[int(seed*8)%8]*(s<.07||s>.92?.45:.94+.11*slope);
                if(t>.54&&t<.66&&s>.24&&s<.73)c=V{216,180,108};
            }else c=c*(t<.09||t>.92?1.:.33);
        }
        if(mat.flags&32 && !n.y && fract(p.y)<.76)c=V{123,98,69}*(.93+.14*slope);
        if(mat.flags&64){
            if(fract(u)<.036||fract(v)<.036)c=c*.77;
            else c=c*(.90+.13*slope);
        }
        bool highlight=false;
        if((mat.flags&256)&&!n.y){
            auto it=tablets.find(index(h.x,h.y,h.z));
            if(it!=tablets.end()){
                int orient=int(n.z-n.x);
                double ss=orient>0?fract(u):1-fract(u);
                double tt=sat((.78-fract(p.y))/.56);
                unsigned tx=min(255,int(ss*256)),ty=min(127,int(tt*128));
                double ink=it->second[tx+256*ty]/255.;
                c=c*.6+V{16,10,5};
                if(ink>.12){
                    highlight=true;c=c*(1-ink)+V{255,214,98}*ink;
                }
            }
        }
        if(mat.flags&2){
            double bar=min(min(fract(u),1-fract(u)),min(fract(v),1-fract(v)));
            if(mat.flags&1024){
                V rim=bar<.036?V{187,227,232}:c;
                c=rim*.78+V{47,61,64};
            }else c=bar<.038?V{119,101,80}:c*(.8+.08*slope);
        }
        if(!frontals.empty() && n.y==0){
            int f=n.z>0?3:(n.z<0?2:(n.x>0?5:4));
            auto it=frontals.find(6*index(h.x,h.y,h.z)+f);
            if(it!=frontals.end()){
                double at=n.z-n.x>0?fract(u):1-fract(u);
                int xx=min(127,int(128*at)),yy=min(127,int(128*(1-fract(p.y))));
                auto ink=it->second+3*(xx+128*yy);
                c=V{double(ink[0]),double(ink[1]),double(ink[2])};
            }
        }
        double lambert=sat(sun.dot(n));
        Hit other;
        double shade=0;
        V origin=p+n*.003;
        if(lambert>0){
            V s=(sun+V{(r1-.5)*.044,(r2-.5)*.04,(r1-r2)*.023}).unit();
            shade=trace(origin,s,other,78,true)?0.:lambert;
        }
        V ambient=(V{.584,.624,.678}*(1-night)+V{.16,.211,.30}*night)*(.825+.17*n.y);
        double ao=0;
        if(level==0){
            V r=V{cos(6.283*r1)*sqrt(1-r2*r2),r2,sin(6.283*r1)*sqrt(1-r2*r2)};
            if(n.x)std::swap(r.x,r.y);
            else if(n.z)std::swap(r.z,r.y);
            if(r.dot(n)<0)r=r*(-1);
            if(trace(origin,(r+n*.27).unit(),other,4.5,true))ao=.22*(1-other.distance/4.5);
        }
        if(level==0){
            int ox=h.x+int(n.x),oy=h.y+int(n.y),oz=h.z+int(n.z);
            auto dark=[&](int x,int y,int z){auto s=block(x,y,z);return s && !(table[s].flags&3);};
            double margin=.0;
            if(!n.x)margin+=(dark(ox-1,oy,oz)?1-fract(p.x):0)+(dark(ox+1,oy,oz)?fract(p.x):0);
            if(!n.y)margin+=(dark(ox,oy-1,oz)?1-fract(p.y):0)+(dark(ox,oy+1,oz)?fract(p.y):0);
            if(!n.z)margin+=(dark(ox,oy,oz-1)?1-fract(p.z):0)+(dark(ox,oy,oz+1)?fract(p.z):0);
            ao+=min(.38,.15*margin);
        }
        double l=max(illumination(h.x+int(n.x),h.y+int(n.y),h.z+int(n.z)),illumination(h.x,h.y,h.z));
        double firelight=l*l*(.42+night*.69);
        V indirect=V{1.,.665,.308}*firelight;
        V shaded=c*(ambient*(1-ao)+V{.582,.535,.453}*(shade*(1-night*.91))+indirect);
        shaded=shaded+V{15,7,1}*firelight;
        if((mat.flags&128)!=0)shaded=c*(1.18+.18*night);
#ifdef BRONZE_STUDY
        // 门前专项图。暗部取白石反射，向阳铸面给窄高光。游戏内仍使用原版方块材质。
        if(h.state>=int(table.size()-fine.boxes.size())){
            V p0=p+n*.00054;
            V skyDir=(n+V{.09,1.,.14}).unit(),lightDir=(n+V{-.41,.14,.7}).unit();
            double skyOpen=trace(p0,skyDir,other,3,true)?0.:1.;
            double reflected=trace(p0,lightDir,other,2.2,true)?0.:1.;
            double phong=shade>0.?pow(sat(n.dot((sun-dir).unit())),38):0.;
            double rim=pow(sat(1.-n.dot(dir*(-1))),3);
            double lift=(1.-.81*night);
            V diffuse=(V{.62,.63,.7}*(1-ao)+V{.29,.34,.409}*skyOpen+V{.2,.18,.158}*reflected
                +V{.721,.651,.526}*shade)*lift;
            shaded=c*(diffuse+indirect)+V{75,62,44}*(phong*lift)+V{28,24,22}*(rim*skyOpen*lift);
        }
#endif
#ifdef MARBLE_STUDY
        // 白石雕刻取天空光，亮部软压缩。仅用于离线观察，方块颜色、材质与模型数据保持不变。
        if(h.state>=int(table.size()-fine.boxes.size())){
            V p0=p+n*.00061;
            V sky=(n+V{.11,1.,-.13}).unit(), ground=(n+V{-.22,-.72,.46}).unit();
            double a0=trace(p0,sky,other,3.1,true)?.15:1.,a1=trace(p0,ground,other,1.97,true)?.085:1.;
            double rim=pow(sat(1.-n.dot(dir*(-1))),3);
            double lit=(1.-night*.77);
            double blue=sat((c.z-c.x-9.)*.026);
            V fill=V{.402,.443,.492}*(.99-ao)+V{.151,.166,.187}*a0+V{.092,.083,.066}*a1;
            V key=V{.56,.501,.43}*shade;
            shaded=c*((fill+key)*lit+indirect+V{.045,.125,.19}*(blue*lit))+V{22,23,24}*(rim*a0*lit);
            for(int cc=0;cc<3;cc++)if(shaded[cc]>201.0)shaded[cc]=201.+42.*(1-exp(-(shaded[cc]-201.)/42.));
        }
#endif
        if(highlight)shaded=c*1.11;
        if((mat.flags&2)&&level==0){
            V next=p+dir*.52;
            if(mat.boxes.empty()){
                double dist=10;
                for(int k=0;k<3;k++)if(abs(dir[k])>1e-6){
                    double t=((k==0?h.x:k==1?h.y:h.z)+(dir[k]>0?1.:0.)-p[k])/dir[k];
                    if(t>=0)dist=min(dist,t);
                }
                next=p+dir*(dist+.006);
            }
            double bar=min(min(fract(u),1-fract(u)),min(fract(v),1-fract(v)));
            double opacity=(mat.flags&1024)?(.31+bar*.08):(bar<.04?.83:.19);
            shaded=shaded*opacity+color(next,dir,r2,r1,2)*(1-opacity);
        }
        if((mat.flags&1)&&n.y>0&&level==0){
            double fs=std::pow(sat(1-abs(dir.y)),3.);
            double s=.18+.52*fs;
            V wr=(V{dir.x+.012*sin(p.z*1.71+p.x*.48)+.008*(a-.5),
                -dir.y+.009*sin(p.x*.5+p.z*1.3),dir.z+.02*(slope-.5)}).unit();
            V reflected=color(origin,wr,r2,r1,1);
            double shallow=0;
            for(int i=1;i<6;i++){int t=block(h.x,h.y-i,h.z);if(t&&!(table[t].flags&1)){shallow=(6-i)*.15;break;}}
            shaded=(shaded+V{12,26,11}*shallow)*(1-s)+reflected*s;
        }
        double mist=sat(1-exp(-h.distance*fog*(level?.55:1)));
        return shaded*(1-mist)+(V{210,224,222}*(1-night)+V{73,91,117}*night)*mist;
    }
};
extern "C" __declspec(dllexport) void active(const uint16_t* grid,uint64_t n,uint8_t* bits){
    for(uint64_t i=0;i<n;i++)bits[grid[i]]=1;
}
extern "C" __declspec(dllexport) void drawInscribed(const uint16_t* grid,int nx,int ny,int nz,int sx,int sz,
 const float* palette,int states,const float* boxes,int count,const double* camera,
 uint8_t* rgb,int w,int h,int subs,int threads,const int32_t* places,const uint8_t* text,int nsigns,const uint8_t* mural,int base_y,const int32_t* mounts,const uint8_t* panels,int nboards){
    Scene s;s.nx=nx;s.ny=ny;s.nz=nz;s.sx=sx;s.sz=sz;s.grid=grid;s.mural=mural;s.base_y=base_y;
    s.table.resize(states);
    for(int i=0;i<states;i++){const float* p=palette+4*i;s.table[i].tint={p[0],p[1],p[2]};s.table[i].flags=(int)p[3];}
    for(int i=0;i<count;i++){const float* p=boxes+7*i;s.table[int(p[0])].boxes.push_back({{p[1],p[2],p[3]},{p[4],p[5],p[6]}});}
    V o={camera[0],camera[1],camera[2]},target={camera[3],camera[4],camera[5]};
    V front=(target-o).unit(),right=front.cross({0.,1.,0.}).unit(),up=right.cross(front).unit();
    s.sun=V{camera[8],camera[9],camera[10]}.unit();s.fog=camera[11];s.night=camera[12];
    for(int k=0;k<nsigns;k++){
        const auto p=places+3*k;
        s.tablets[s.index(p[0],p[1],p[2])]=text+32768*k;
    }
    for(int i=0;i<nboards;i++){
        const auto p=mounts+5*i;
        s.frontals[6*s.index(p[0],p[1],p[2])+p[3]]=panels+128*128*3*p[4];
    }
    s.fine.load(s.table);
    s.radiance();
    bool ortho=camera[6]>0;
    double step=ortho?camera[6]/w:tan(camera[7]*.00872664625997165)*2/w;
    std::atomic<int> cursor{0};
    auto shoot=[&]() {
    while(true){
    const int first=cursor.fetch_add(3,std::memory_order_relaxed);
    if(first>=h)break;
    for(int j=first;j<min(first+3,h);j++)for(int i=0;i<w;i++){
        V col={};
        for(int v=0;v<subs;v++)for(int u=0;u<subs;u++){
            double rx=rand3(i,j,u+17*v),ry=rand3(i*2,j+19,21+u*5+v);
            V q=right*((i+(u+.24+.52*rx)/subs-w*.5)*step)+up*((h*.5-j-(v+.24+.52*ry)/subs)*step);
            V clr;
            if(camera[6]<0){
                // Plate carree around the look vector. A horizontal view towards +Z has Java yaw 0.
                const double a=(i+(u+.24+.52*rx)/subs-w*.5)*(6.283185307179586/w);
                const double b=(h*.5-j-(v+.24+.52*ry)/subs)*(3.141592653589793/h);
                const V dir=(front*cos(a)+right*sin(a))*cos(b)+up*sin(b);
                clr=s.color(o,dir,rx,ry);
            }else clr=ortho?s.color(o+q,front,rx,ry):s.color(o,(front+q).unit(),rx,ry);
            col=col+clr*clr;
        }
        for(int k=0;k<3;k++)rgb[(j*w+i)*3+k]=uint8_t(min(255.,std::sqrt(col[k])/subs*1.035+.9));
    }
    }
    };
    std::vector<std::thread> pool;
    for(int k=1;k<threads;++k)pool.emplace_back(shoot);
    shoot();
    for(auto& worker:pool)worker.join();
}
