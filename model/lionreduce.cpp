// 保守剔除。只接受能由本组其他存留块的开内部完全覆盖的盒。
// 在被测盒的正交轴上递分，任一叶子均要由某个单一见证盒覆盖。
#include <vector>
#include <algorithm>
#include <numeric>
#include <cmath>
struct V {
  double x,y,z;
  V operator+(V b)const{return{x+b.x,y+b.y,z+b.z};}
  V operator-(V b)const{return{x-b.x,y-b.y,z-b.z};}
  V operator*(double t)const{return{x*t,y*t,z*t};}
  double dot(V b)const{return x*b.x+y*b.y+z*b.z;}
  bool le(V b)const{return x<=b.x&&y<=b.y&&z<=b.z;}
  V ab()const{return{std::abs(x),std::abs(y),std::abs(z)};}
  V shrink()const{return *this-V{.000032,.000032,.000032};}
};
struct Box {
  V c,h,u,v,w;
  double size()const{return h.x*h.y*h.z;}
  V project(V d)const{return{u.dot(d),v.dot(d),w.dot(d)};}
  V extent()const{return u.ab()*h.x+v.ab()*h.y+w.ab()*h.z;}
};
struct Space {
  V p,x,y,z,h;
  Space(const Box&a,const Box&b):p(b.project(a.c-b.c)),x(b.project(a.u)),y(b.project(a.v)),z(b.project(a.w)),h(b.h.shrink()){}
  V dist(V c)const{return (p+x*c.x+y*c.y+z*c.z).ab();}
  V support(V e)const{return x.ab()*e.x+y.ab()*e.y+z.ab()*e.z;}
  bool inside(V c)const{return dist(c).le(h);}
};
bool covers(const std::vector<Space>&s,V c,V h,int budget){
  bool center=false;
  for(const auto&t:s) {
    V d=t.dist(c);
    if(d.le(t.h)){
      center=true;
      if((d+t.support(h)).le(t.h))return true;
    }
  }
  if(!center||budget==0)return false;
  V off={0,0,0};
  if(h.x>=h.y&&h.x>=h.z)off.x=h.x*=.5;
  else if(h.y>=h.z)off.y=h.y*=.5;
  else off.z=h.z*=.5;
  return covers(s,c-off,h,budget-1)&&covers(s,c+off,h,budget-1);
}
extern "C" __declspec(dllexport) int cover47(const Box*B,const int*group,int n,int maxDepth,int*mask){
  static_assert(sizeof(Box)==15*sizeof(double),"box format");
  std::vector<V> ext(n);std::vector<int> order(n);
  for(int j=0;j<n;++j){ext[j]=B[j].extent();order[j]=j;mask[j]=0;}
  std::stable_sort(order.begin(),order.end(),[&](int i,int j){return B[i].size()<B[j].size();});
  int count=0;
  for(auto i:order){
    const Box&a=B[i];
    std::vector<Space>S;
    for(int j=n-1;j>=0;--j)if(i!=j&&!mask[j]&&group[i]==group[j]&&(B[j].c-a.c).ab().le(ext[j]+ext[i]))S.emplace_back(a,B[j]);
    if(S.empty())continue;
    bool ok=true;
    for(int k=0;k<8&&ok;++k){
      V p={k&1?a.h.x:-a.h.x,k&2?a.h.y:-a.h.y,k&4?a.h.z:-a.h.z};
      ok=std::any_of(S.begin(),S.end(),[&](auto&t){return t.inside(p);});
    }
    if(ok&&covers(S,{0,0,0},a.h,maxDepth))mask[i]=++count;
  }
  return count;
}
