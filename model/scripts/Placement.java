package checkymy;
import java.nio.file.*;
import java.nio.*;
import java.io.*;
import java.lang.reflect.*;
import java.util.*;
import java.util.zip.*;
import java.util.concurrent.*;
import static checkymy.VerifyVanilla.*;

/**
 * Virtual read-only neighbourhood for Java 1.20.1 BlockState.canSurvive.
 * Service queries are limited to static states and fluids. Light checks use day brightness.
 * All block-state registry numbers must independently match the authoring catalogue.
 */
public final class Placement implements InvocationHandler {
    static final int NT=512*144*512;
    static final char[][] regions=new char[88][];
    static final Object[] state=new Object[65536],fluid=new Object[65536];
    static final boolean[] enabled=new boolean[65536],empty=new boolean[65536];
    static final TreeMap<String,Integer> bad=new TreeMap<>(),unsupported=new TreeMap<>();
    static Method gx,gy,gz,survive;
    static int daylight=0;
    static int code(Object pos)throws Exception{
        int x=(int)gx.invoke(pos),y=(int)gy.invoke(pos)-48,z=(int)gz.invoke(pos);
        if(x<0||z<0||x>=5632||z>=4096||y<0||y>=144)return 0;
        return regions[(z>>9)*11+(x>>9)][((z&511)*144+y)*512+(x&511)];
    }
    @Override public Object invoke(Object proxy,Method m,Object[] args)throws Throwable{
        String name=m.getName();
        if(args!=null&&args.length>0&&t("gu").isInstance(args[0])){
            switch(name){
                case "a_":return state[code(args[0])];
                case "b_":return fluid[code(args[0])];
                case "t":if(m.getReturnType()==boolean.class)return empty[code(args[0])];break;
                case "b":case "c":case "z":if(m.getReturnType()==int.class){daylight++;return 15;}break;
            }
        }
        if("C_".equals(name))return -64;
        if("D_".equals(name))return 384;
        if("r_".equals(name))return false;
        if(m.isDefault())return InvocationHandler.invokeDefault(proxy,m,args);
        throw new UnsupportedOperationException(m.toString());
    }
    static void readGrid(Path grid,int k)throws Exception{
        check();
        Path p=grid.resolve((k%11)+"-"+(k/11)+".deflate");
        char[] a=regions[k]=new char[NT];
        try(DataInputStream st=new DataInputStream(new InflaterInputStream(Files.newInputStream(p),new Inflater(),131072))){
            byte[] bytes=new byte[1048576];
            CharBuffer view=ByteBuffer.wrap(bytes).order(ByteOrder.LITTLE_ENDIAN).asCharBuffer();
            for(int n=0;n<NT;n+=bytes.length/2){
                st.readFully(bytes);
                view.get(0,a,n,bytes.length/2);
            }
            must(st.read()<0,"Trailing grid bytes");
        }
    }
    static void bindVanillaTags()throws Exception{
        Object access=method("hs","a",t("hr")).invoke(null,field("jb","ap"));
        Object manager=make("ann",new Class[]{t("hs")},access);
        Object builder=make("ajp",new Class[0]);
        method("ajp","a").invoke(builder);
        method("ajp","a",String[].class).invoke(builder,(Object)new String[]{"minecraft"});
        Object pack=method("ajp","c").invoke(builder);
        Object profile=field("bak","a");
        Object barrier=Proxy.newProxyInstance(t("akr$a").getClassLoader(),new Class[]{t("akr$a")},(o,m,p)->CompletableFuture.completedFuture(p[0]));
        Executor sync=Runnable::run;
        int count=0;
        try(AutoCloseable resources=(AutoCloseable)make("akq",new Class[]{t("ajm"),List.class},field("ajm","b"),List.of(pack))){
            var reload=method("ann","a",t("akr$a"),t("akx"),t("ban"),t("ban"),Executor.class,Executor.class);
            ((CompletableFuture<?>)reload.invoke(manager,barrier,resources,profile,profile,sync,sync)).join();
            for(Object row:(List<?>)method("ann","a").invoke(manager)){
                Object key=method("ann$a","a").invoke(row);
                Map<?,?> values=(Map<?,?>)method("ann$a","b").invoke(row);
                Object reg=method("hs","d",t("acp")).invoke(access,key);
                if(reg!=field("jb","f")&&reg!=field("jb","d"))continue;
                Map<Object,List<?>> tags=new HashMap<>();
                for(var e:values.entrySet()){
                    Object tk=method("anl","a",t("acp"),t("acq")).invoke(null,key,e.getKey());
                    tags.put(tk,List.copyOf((Collection<?>)e.getValue()));
                }
                count+=tags.size();
                method("hr","a",Map.class).invoke(reg,tags);
            }
        }
        must(count>=100,"Tag data not loaded");
        say.println("Bound vanilla tags "+count);
    }
    static void init(Path out)throws Exception{
        method("aa","a").invoke(null);
        method("acs","a").invoke(null);
        bindVanillaTags();
        gx=method("hz","u");gy=method("hz","v");gz=method("hz","w");
        Object ids=field("cpn","o");
        int n=(int)method("hk","b").invoke(ids);
        Method byId=method("hk","a",int.class),getFluid=method("dca$a","u"), air=method("dca$a","i"),owner=method("dca$a","b");
        survive=method("dca$a","a",t("cmp"),t("gu"));
        try(PrintWriter file=new PrintWriter(out.resolve("registry.tsv").toFile(),"UTF-8")){
            for(int i=0;i<n;i++){
                Object s=state[i]=byId.invoke(ids,i);
                fluid[i]=getFluid.invoke(s);
                empty[i]=(boolean)air.invoke(s);
                Class<?> cls=owner.invoke(s).getClass();
                Method test=cls.getMethod("a",t("dcb"),t("cmp"),t("gu"));
                enabled[i]=test.getDeclaringClass()!=t("dca");
                file.println(i+"\t"+s+"\t"+enabled[i]);
            }
        }
        List<String> model=Files.readAllLines(Path.of("model.tsv"));
        must(model.size()==n,"Registry size");
        Map<String,Integer> names=new HashMap<>();
        for(int i=0;i<n;i++)names.put(normalize(state[i].toString()),i);
        var original=state.clone();var liquids=fluid.clone();var flags=enabled.clone();var gaps=empty.clone();
        Set<Integer> covered=new HashSet<>();
        int remap=0;
        for(int i=0;i<n;i++){
            int src=names.get(normalize(model.get(i)));
            if(src!=i)remap++;
            covered.add(src);
            state[i]=original[src];fluid[i]=liquids[src];enabled[i]=flags[src];empty[i]=gaps[src];
        }
        must(covered.size()==n,"Unmatched block states");
        say.println("Vanilla registry "+n+" ids remapped by full state "+remap);
    }
    static String normalize(String line){
        line=line.replace("Block{minecraft:","").replace("}","");
        if(!line.contains("["))return line;
        int pos=line.indexOf('[');
        String[] props=line.substring(pos+1,line.length()-1).split(",");
        Arrays.sort(props);
        return line.substring(0,pos)+"["+String.join(",",props)+"]";
    }
    public static void main(String[] args)throws Exception{
        try{
            Path grid=Path.of(args[0]),output=Path.of(args[1]);
            Files.createDirectories(output);
            init(output);
            if(args.length<3){
                var jobs=new ArrayList<Future<?>>();
                ExecutorService ex=Executors.newFixedThreadPool(6);
                for(int k=0;k<88;k++){
                    final int num=k;
                    jobs.add(ex.submit(()->{readGrid(grid,num);return true;}));
                }
                ex.shutdown();for(var j:jobs)j.get();
                Object world=Proxy.newProxyInstance(t("cmp").getClassLoader(),new Class[]{t("cmp")},new Placement());
                Constructor<?> pos=t("gu").getConstructor(int.class,int.class,int.class);
                int tested=0,failed=0;
                try(PrintWriter issues=new PrintWriter(output.resolve("unstable.csv").toFile(),"UTF-8")){
                    issues.println("x,y,z,state");
                    for(int k=0;k<88;k++){
                        check();
                        int ox=(k%11)*512,oz=(k/11)*512;
                        char[] section=regions[k];
                        for(int index=0;index<NT;index++){
                            int id=section[index];
                            if(!enabled[id])continue;
                            int x=ox+(index&511),y=48+((index>>9)%144),z=oz+(index>>9)/144;
                            try{
                                boolean yes=(boolean)survive.invoke(state[id],world,pos.newInstance(x,y,z));
                                tested++;
                                if(!yes){
                                    String block=state[id].toString().split("\\}")[0].replace("Block{minecraft:","");
                                    bad.merge(block,1,Integer::sum);
                                    issues.println(x+","+y+","+z+","+id);
                                    failed++;
                                }
                            }catch(InvocationTargetException err){
                                Throwable cause=err.getCause();
                                String msg=state[id].toString()+" "+cause;
                                unsupported.merge(msg,1,Integer::sum);
                            }
                        }
                    }
                }
                say.println("tested="+tested+" failed="+failed+" brightnessChecks="+daylight);
                say.println("issues "+bad);
                say.println("unsupported "+unsupported);
            }
            System.exit(0);
        }catch(Throwable err){err.printStackTrace(say);System.exit(1);}
    }
}
