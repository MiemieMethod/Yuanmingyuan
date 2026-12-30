package checkymy;
import java.nio.file.*;
import java.io.*;
import java.lang.reflect.*;
import java.util.*;
import java.util.stream.*;
import com.mojang.serialization.*;
import com.mojang.brigadier.CommandDispatcher;

/**
 * Integration test with the unmodified Mojang Java 1.20.1 dedicated server libraries.
 * Only public methods. Names are derived from the published server_mappings for that release.
 * No MinecraftServer, terms file, level session, network listener, commands or ticks are run.
 * Vanilla RegionFile may pad its file on close, so all region readers use temporary copies.
 */
public final class VerifyVanilla {
    static final File PAUSE=new File("../../PAUSE");
    static final PrintStream say=System.out;
    static Class<?> t(String k) throws Exception {return Class.forName(k);}
    static Object field(String k,String name) throws Exception {return t(k).getField(name).get(null);}
    static Object get(Object obj,String key) throws Exception {return obj.getClass().getField(key).get(obj);}
    static Method method(String k,String name,Class<?>... args)throws Exception{return t(k).getMethod(name,args);}
    static Object make(String cls,Class<?>[] types,Object... args)throws Exception{return t(cls).getConstructor(types).newInstance(args);}
    static void must(boolean ok,String msg){if(!ok)throw new IllegalStateException(msg);}
    static void check(){must(!PAUSE.exists(),"Paused");}
    static Method getInt,getByte,getStr,getChild,getList,readNbt,readFile,blockAt,loadEntity;
    static Object child(Object tag,String name)throws Exception{return getChild.invoke(tag,name);}
    static int num(Object tag,String name)throws Exception{return (int)getInt.invoke(tag,name);}
    static String str(Object tag,String name)throws Exception{return (String)getStr.invoke(tag,name);}
    static List<?> children(Object tag,String name)throws Exception{return (List<?>)getList.invoke(tag,name,10);}
    static Object read(Path p)throws Exception{
        if(p.getFileSystem().equals(FileSystems.getDefault()))return readFile.invoke(null,p.toFile());
        Path local=Files.createTempFile(Path.of("."),"ymylevel-",".dat");
        try{
            Files.copy(p,local,StandardCopyOption.REPLACE_EXISTING);
            return readFile.invoke(null,local.toFile());
        }finally{Files.deleteIfExists(local);}
    }
    static Object registries,ops,blockCodec;
    static int chunks,sections,entities,signs,regions,programs,instructions,charts;
    static boolean axisExcerpt;
    static void boot()throws Exception{
        check();
        method("aa","a").invoke(null); // SharedConstants.tryDetectVersion
        method("acs","a").invoke(null); // Bootstrap.bootStrap
        Object version=method("aa","b").invoke(null);
        String v=(String)method("ad","c").invoke(version);
        must("1.20.1".equals(v),"Game version "+v);
        say.println("Runtime "+v);
        readFile=method("rb","a",File.class);
        readNbt=method("rb","a",DataInput.class);
        getChild=method("qr","p",String.class);
        getList=method("qr","c",String.class,int.class);
        getStr=method("qr","l",String.class);
        getInt=method("qr","h",String.class);
        getByte=method("qr","f",String.class);
        blockAt=method("deq","a",int.class,int.class,int.class);
        loadEntity=method("czn","a",t("gu"),t("dcb"),t("qr"));
        StringBuilder swatches=new StringBuilder();
        Method packed=method("dxi","b",int.class);
        for(int n=0;n<248;n++){
            int rgb=(int)packed.invoke(null,n);
            swatches.append(n+","+ (rgb&255)+","+ (rgb>>8&255)+","+ (rgb>>16&255)+"\n");
        }
        Files.writeString(Path.of("palette.csv"),swatches);
        registries=method("me","a").invoke(null); // VanillaRegistries.createLookup
        ops=method("aco","a",DynamicOps.class,t("hg$b")).invoke(null,field("rc","a"),registries);
        Object air=method("cpn","n").invoke(field("cpo","a"));
        blockCodec=method("deq","a",t("hj"),Codec.class,t("deq$d"),Object.class)
            .invoke(null,field("cpn","o"),field("dcb","b"),field("deq$d","d"),air);
    }
    @SuppressWarnings({"unchecked","rawtypes"})
    static Object decode(Object codec,Object tag,String detail)throws Exception{
        var result=((Codec)codec).parse((DynamicOps)ops,tag);
        if(!result.result().isPresent())throw new IllegalStateException(detail+" "+result.error());
        return result.result().get();
    }
    static void world(Path root)throws Exception{
        Object data=child(read(root.resolve("level.dat")),"Data");
        must(num(data,"DataVersion")==3465,"DataVersion");
        decode(field("dig","a"),child(data,"WorldGenSettings"),"WorldGenSettings");
        say.println("Level "+str(data,"LevelName")+" / WorldGenSettings loaded");
    }
    // The standalone registry lookup has no server resource-pack reload.
    // Bind the flat block-tag definitions shipped with this world's local packs.
    static void blockTags(Path root)throws Exception{
        Object blocks=field("jb","f");
        Map<Object,List<Object>> map=new HashMap<>();
        try(var paths=Files.walk(root.resolve("datapacks"))){
            for(Path p:paths.filter(f->f.toString().replace('\\','/').contains("/tags/blocks/")&&f.toString().endsWith(".json")).toList()){
                Path rel=root.resolve("datapacks").relativize(p);
                must(rel.getNameCount()>=6&&rel.getName(1).toString().equals("data")&&rel.getName(3).toString().equals("tags")&&rel.getName(4).toString().equals("blocks"),"Unknown tag path "+rel);
                var data=com.google.gson.JsonParser.parseString(Files.readString(p)).getAsJsonObject();
                String name=rel.subpath(5,rel.getNameCount()).toString().replace('\\','/').replace(".json","");
                Object loc=make("acq",new Class[]{String.class,String.class},rel.getName(2).toString(),name);
                Object key=method("anl","a",t("acp"),t("acq")).invoke(null,field("jc","e"),loc);
                var values=new ArrayList<Object>();
                for(var ent:data.getAsJsonArray("values")){
                    String id=ent.getAsString();
                    Object blockId=method("acq","a",String.class).invoke(null,id);
                    must(blockId!=null&&(boolean)method("hr","c",t("acq")).invoke(blocks,blockId),"Missing block "+id);
                    Object block=method("hr","a",t("acq")).invoke(blocks,blockId);
                    values.add(method("hr","d",Object.class).invoke(blocks,block));
                }
                must(map.put(key,values)==null&&!values.isEmpty(),"Duplicate or empty tag "+loc);
            }
        }
        if(!map.isEmpty()){
            method("hr","a",Map.class).invoke(blocks,map);
            for(var row:map.entrySet()){
                Object found=((Optional<?>)method("hr","b",t("anl")).invoke(blocks,row.getKey())).orElseThrow();
                must((int)method("hi","b").invoke(found)==row.getValue().size(),"Block tag entry count");
            }
            say.println("Pack block tags "+map.size());
        }
    }
    static void commands(Path root)throws Exception{
        check();
        blockTags(root);
        Object context=method("dm","a",t("hg$b"),t("caw")).invoke(null,registries,field("cay","f"));
        Object cmds=make("dt",new Class[]{t("dt$a"),t("dm")},field("dt$a","c"),context);
        Object dispatch=method("dt","a").invoke(cmds);
        Object source=make("ds",new Class[]{t("dr"),t("eei"),t("eeh"),t("aif"),int.class,String.class,t("sw"),t("net.minecraft.server.MinecraftServer"),t("bfj")},field("dr","a"),field("eei","b"),field("eeh","a"),null,2,"Check",method("sw","b",String.class).invoke(null,"Check"),null,null);
        Method from=method("dn","a",t("acq"),CommandDispatcher.class,t("ds"),List.class);
        Path folder=root.resolve("datapacks");
        axisExcerpt=Files.isDirectory(folder.resolve("ymy_axis/data/ymyaxis/functions"));
        try(var paths=Files.walk(folder)){
            for(Path p:paths.filter(f->f.toString().endsWith(".mcfunction")).sorted().toList()){
                Path relative=folder.relativize(p);
                must(relative.getNameCount()>=5 && relative.getName(1).toString().equals("data") && relative.getName(3).toString().equals("functions"), "Unknown pack path "+relative);
                String name=relative.subpath(4,relative.getNameCount()).toString().replace('\\','/').replace(".mcfunction","");
                Object loc=make("acq",new Class[]{String.class,String.class},relative.getName(2).toString(),name);
                try{
                    Object fn=from.invoke(null,loc,dispatch,source,Files.readAllLines(p));
                    instructions+=Array.getLength(method("dn","b").invoke(fn));
                    programs++;
                }catch(Exception ex){throw new IllegalStateException("Invalid function "+name,ex);}
            }
        }
        int expectedAxis=Files.exists(folder.resolve("ymy_axis/data/ymyaxis/functions/p15.mcfunction"))?16:14;
        must(axisExcerpt?programs==expectedAxis:programs>105,"Not all functions found");
        if(axisExcerpt)for(int i=1;i<expectedAxis;i++){
            must(Files.exists(folder.resolve(String.format(Locale.ROOT,"ymy_axis/data/ymyaxis/functions/p%02d.mcfunction",i))),"Missing viewpoint "+i);
        }
        say.println("CommandFunction "+programs+" files / "+instructions+" instructions");
    }
    static void maps(Path root)throws Exception{
        check();
        if(!Files.isDirectory(root.resolve("data")))return;
        try(var paths=Files.list(root.resolve("data"))){
            for(Path p:paths.filter(f->f.getFileName().toString().matches("map_[0-9]+\\.dat")).toList()){
                Object tag=child(read(p),"data");
                Object map=method("dyo","b",t("qr")).invoke(null,tag);
                must((int)get(map,"c")==num(tag,"xCenter") && (int)get(map,"d")==num(tag,"zCenter"),"Map center");
                must((boolean)get(map,"h") && ((byte)get(map,"f"))==num(tag,"scale"),"Map scale/lock");
                byte[] pixels=(byte[])get(map,"g");
                must(pixels.length==16384&&Arrays.equals(pixels,(byte[])method("qr","m",String.class).invoke(tag,"colors")),"Map pixels");
                charts++;
            }
        }
        if(charts>0)must(num(child(read(root.resolve("data/idcounts.dat")),"data"),"map")==charts-1,"Map id counter");
        say.println("MapItemSavedData "+charts);
    }
    static final Map<Object,Object> simple=new HashMap<>();
    static Object sect(Object section)throws Exception{
        Object data=child(section,"block_states");
        boolean cache=children(data,"palette").size()==1;
        if(cache&&simple.containsKey(data))return simple.get(data);
        Object palette=decode(blockCodec,data,"PalettedContainer");
        if(cache)simple.put(data,palette);
        return palette;
    }
    static void blockEntity(Object b,Object[] sections)throws Exception{
        int x=num(b,"x"),y=num(b,"y"),z=num(b,"z");
        Object state=blockAt.invoke(sections[(y>>4)+4],x&15,y&15,z&15);
        Object pos=make("gu",new Class[]{int.class,int.class,int.class},x,y,z);
        Object e=loadEntity.invoke(null,pos,state,b);
        must(e!=null,"Entity missing "+str(b,"id"));
        Object type=method("czn","u").invoke(e);
        must((boolean)method("czp","a",t("dcb")).invoke(type,state),"Unsupported entity "+pos);
        if(t("dav").isInstance(e)){
            Object front=method("dav","g").invoke(e);
            StringBuilder msg=new StringBuilder();
            for(int i=0;i<4;i++){
                Object text=method("daw","a",int.class,boolean.class).invoke(front,i,false);
                msg.append(method("sw","getString").invoke(text));
            }
            if(axisExcerpt)must(msg.isEmpty(),"Unexpected text on excerpt sign "+pos);
            else must(msg.length()>0&&(boolean)method("dav","w").invoke(e),"Blank sign "+pos);
            signs++;
        }
        entities++;
    }
    static void region(Path file,boolean partial)throws Exception{
        check();
        Path temp=Files.createTempDirectory(Path.of("."),"region-copy");
        Path target=temp.resolve(file.getFileName().toString());
        Files.copy(file,target);
        String[] col=file.getFileName().toString().split("\\.");
        int ox=Integer.parseInt(col[1])*32,oz=Integer.parseInt(col[2])*32;
        try(AutoCloseable region=(AutoCloseable)make("dfd",new Class[]{Path.class,Path.class,boolean.class},target,temp,false)){
            Method has=method("dfd","e",t("clt")),open=method("dfd","a",t("clt"));
            for(int k=0;k<1024;k++){
                if(k%128==0)check();
                int x=ox+k%32,z=oz+k/32;
                Object pos=make("clt",new Class[]{int.class,int.class},x,z);
                if(!(boolean)has.invoke(region,pos))continue;
                try(DataInputStream stream=(DataInputStream)open.invoke(region,pos)){
                    must(stream!=null,"Missing sector "+pos);
                    Object tag=readNbt.invoke(null,stream);
                    must(num(tag,"DataVersion")==3465 && num(tag,"xPos")==x && num(tag,"zPos")==z && str(tag,"Status").equals("minecraft:full"),"Chunk header "+pos);
                    var list=children(tag,"sections");
                    must(list.size()==24,"Chunk height "+pos);
                    Object[] states=new Object[24];
                    for(Object section:list){
                        int y=num(section,"Y");
                        must(y>=-4&&y<20&&states[y+4]==null,"Bad section "+pos);
                        states[y+4]=sect(section);sections++;
                    }
                    for(Object e:children(tag,"block_entities"))blockEntity(e,states);
                    chunks++;
                    if(partial)break;
                }
            }
            regions++;
            if(regions%12==0)say.println("RegionFile "+regions+" / "+chunks+" chunks");
        }finally{Files.deleteIfExists(target);Files.deleteIfExists(temp);}
    }
    public static void main(String[] args)throws Exception {
        try{
            boot();
            Path input=Path.of(args[0]);
            boolean archive=args[0].toLowerCase(Locale.ROOT).endsWith(".zip");
            FileSystem fs=archive?FileSystems.newFileSystem(input,Map.of()):null;
            Path root=archive?fs.getPath("/",args[2]):input;
            world(root);commands(root);maps(root);
            if(!args[1].equals("commands")){
                try(var files=Files.list(root.resolve("region"))){
                    for(var p:files.filter(v->v.toString().endsWith(".mca")).sorted().toList())
                        region(p,args[1].equals("sample"));
                }
            }
            say.println("PASS version=1.20.1 regions="+regions+" chunks="+chunks+" sections="+sections+" blockEntities="+entities+" signs="+signs+" functions="+programs+" instructions="+instructions+" maps="+charts);
            if(fs!=null)fs.close();
        }catch(Throwable e){e.printStackTrace(say);System.exit(1);}
        System.exit(0);
    }
}
