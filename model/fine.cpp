// Oriented boxes from the block displays. Coordinates are local to the exported section.
// This file is included in view.cpp after the declarations of Cell and Hit.
static thread_local const double* fineRows=nullptr;
static thread_local int fineCount=0;
extern "C" __declspec(dllexport) void details(const double* input,int count){
    fineRows=input;fineCount=count;
}
struct Oriented {
    V center,half,axis[3],radius;
    int material;
};
struct Branch {
    V lo,hi;
    int left=-1,right=-1,first=0,end=0;
};
struct DisplaySet {
    std::vector<Oriented> boxes;
    std::vector<Branch> nodes;
    int divide(int begin,int end){
        int index=(int)nodes.size();
        nodes.emplace_back();
        Branch node;
        node.first=begin;node.end=end;
        node.lo={1e12,1e12,1e12};node.hi=node.lo*(-1.);
        for(int i=begin;i<end;i++){
            auto& v=boxes[i];
            for(int k=0;k<3;k++){
                node.lo[k]=min(node.lo[k],v.center[k]-v.radius[k]);
                node.hi[k]=max(node.hi[k],v.center[k]+v.radius[k]);
            }
        }
        if(end-begin>5){
            V delta=node.hi-node.lo;
            int k=delta.x>=delta.y?0:1;
            if(delta.z>delta[k])k=2;
            int mid=(end+begin)/2;
            std::nth_element(boxes.begin()+begin,boxes.begin()+mid,boxes.begin()+end,[k](const Oriented&a,const Oriented&b){return a.center[k]<b.center[k];});
            node.left=divide(begin,mid);node.right=divide(mid,end);
        }
        nodes[index]=node;
        return index;
    }
    void load(std::vector<Cell>& table){
        if(!fineRows || !fineCount)return;
        boxes.reserve(fineCount);nodes.reserve(2*fineCount);
        for(int i=0;i<fineCount;i++){
            auto p=fineRows+18*i;
            Oriented b;
            b.center={p[0],p[1],p[2]};b.half={p[3],p[4],p[5]};
            b.radius={};
            for(int k=0;k<3;k++){
                V u={p[6+3*k],p[7+3*k],p[8+3*k]};b.axis[k]=u;
                for(int j=0;j<3;j++)b.radius[j]+=abs(u[j])*b.half[k];
            }
            b.material=(int)table.size();
            Cell c;c.tint={p[15],p[16],p[17]};
            table.push_back(c);
            boxes.push_back(b);
        }
        divide(0,(int)boxes.size());
        fineRows=nullptr;fineCount=0;
    }
    static inline double reciprocal(double a){return abs(a)>1e-12?1./a:1e15;}
    static inline bool intersects(const Branch& n,V o,V inv,double best){
        V a=(n.lo-o)*inv,b=(n.hi-o)*inv;
        double t=max(.0001,max(min(a.x,b.x),max(min(a.y,b.y),min(a.z,b.z))));
        double f=min(best,min(max(a.x,b.x),min(max(a.y,b.y),max(a.z,b.z))));
        return t<f;
    }
    bool find(V o,V d,Hit& h,double best,bool any)const{
        if(nodes.empty())return false;
        V inv={reciprocal(d.x),reciprocal(d.y),reciprocal(d.z)};
        if(!intersects(nodes.front(),o,inv,best))return false;
        bool found=false;int stack[64];stack[0]=0;
        int sp=1;
        while(sp){
            auto& node=nodes[stack[--sp]];
            if(node.left!=-1){
                if(intersects(nodes[node.left],o,inv,best))stack[sp++]=node.left;
                if(intersects(nodes[node.right],o,inv,best))stack[sp++]=node.right;
                continue;
            }
            for(int i=node.first;i<node.end;++i){
                const Oriented& b=boxes[i];
                V rel=b.center-o;
                double t=-1.e20,f=best,sign=1.;
                int face=-1;
                for(int j=0;j<3;j++){
                    double delta=rel.dot(b.axis[j]),q=reciprocal(d.dot(b.axis[j]));
                    double near=(delta-b.half[j])*q,far=(delta+b.half[j])*q;
                    if(near>far)std::swap(near,far);
                    if(near>t){t=near;face=j;sign=(q>0?-1.:1.);}
                    f=min(f,far);
                    if(t>=f||f<=.0001)break;
                }
                // 探测光线可能由斜缝内部发出，起点已落在另一块内时遮蔽同样成立。
                if(any && face>=0 && t<.0001 && f>.0001)return true;
                if(face>=0 && t>=.0001 && t<f-1.e-9){
                    // 共面时固定由原序较早的一件着色，避免包围盒树重排改变颜色。
                    if(found && (t>h.distance+1.e-9 || (std::abs(t-h.distance)<=1.e-9 && b.material>=h.state)))continue;
                    V p=o+d*t;
                    h={b.material,(int)floor(p.x),(int)floor(p.y),(int)floor(p.z),p,b.axis[face]*sign,t};
                    if(any)return true;
                    found=true;best=t+2.1e-9;
                }
            }
        }
        return found;
    }
};
