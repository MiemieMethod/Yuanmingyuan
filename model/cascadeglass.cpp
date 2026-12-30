// 大水法图十五正射对读。复用全园的有向包围盒装配，输出对照画幅与每像素可见零件号。
#include "view.cpp"
extern "C" __declspec(dllexport) void project52(const double* rows,int count,int w,int h,const double* lens,unsigned char* rgba,int* index,int samples,int lobes){
    details(rows,count);
    DisplaySet model;std::vector<Cell> table;model.load(table);
    double az=lens[0],tilt=lens[1],roll=lens[2],eye=lens[3],f=lens[4],ox=lens[5],oy=lens[6];
    V focus={lens[7],lens[8],lens[9]};
    V up={0,1,0},hor={sin(az),0,cos(az)},direct={cos(az),0,-sin(az)};
    V forward=direct*cos(tilt)-up*sin(tilt),towards=direct*sin(tilt)+up*cos(tilt);
    V o=focus-forward*eye;
    V light=(hor*(-.61)+towards*.887-forward*.69).unit();
    V bounce=(hor*.77+towards*.4+forward*.59).unit();
    std::atomic<int> queue{0};
    auto process=[&](){
      for(int y;(y=queue.fetch_add(1))<h;){
        for(int x=0;x<w;x++){
          V total={};int hit=0;int at=y*w+x;
          index[at]=-1;
          for(int j=0;j<samples;j++){
            double u=(x+(j==0?.5:rand3(x,y,67+j*13))-ox)/f;
            double v=(y+(j==0?.5:rand3(x,y,31+j*37))-oy)/f;
            V start=o+hor*(u*cos(roll)+v*sin(roll))+towards*(u*sin(roll)-v*cos(roll));
            V dir=forward;
            Hit q;
            if(!model.find(start,dir,q,1000,false))continue;
            if(hit==0)index[at]=q.state;
            V n=q.n;V tint=table[q.state].tint;
            V P=q.p+n*.00052;
            V tangent=std::abs(n.y)<.995?n.cross(up).unit():n.cross(V{1,0,0}).unit();
            V bitan=n.cross(tangent);
            double ao=0;
            uint32_t seed=mix(x*173u+97123u*y+73591u*j);
            for(int t=0;t<lobes;t++){
                double a=6.283185307*(fract(seed*.0000000002328306436538696+t*.61803398875)),rr=(t+.43)/(double)lobes;
                V d=n*std::sqrt(1.-rr)+(tangent*cos(a)+bitan*sin(a))*std::sqrt(rr);
                Hit s;
                if(model.find(P,d,s,.39,true))ao+=1.;
            }
            ao=1-.51*ao/std::max(lobes,1);
            Hit s;
            double sun=max(0.,n.dot(light));
            bool dark=sun<=0. ||model.find(P,light,s,8,true);
            if(dark)sun=0.;
            double rim=max(0.,n.dot(bounce));
            if(rim>0. &&model.find(P,bounce,s,3,true))rim=0.;
            V half=(light-dir).unit();
            double spec=dark?0:pow(max(n.dot(half),0.),34.);
            double sky=std::sqrt(max(.0,n.y*.45+.55));
            V c=tint*(V{.635,.635,.643}+V{.304,.357,.44}*sky)*ao;
            c=c+tint*V{.85,.744,.566}*sun+V{53,45,34}*spec+V{38,42,48}*rim;
            c=c+V{13,10,7}*(pow(1.-abs(n.dot(dir)),4.)*ao);
            total=total+c;hit++;
          }
          if(hit){
             for(int k=0;k<3;k++)rgba[4*at+k]=(unsigned char)(255.*sat(total[k]/(255*hit)));
             rgba[4*at+3]=(unsigned char)(255.*hit/samples+.5);
          }
        }
      }
    };
    std::vector<std::thread> pool;
    for(int t=0;t<10;t++)pool.emplace_back(process);
    for(auto& t:pool)t.join();
}
