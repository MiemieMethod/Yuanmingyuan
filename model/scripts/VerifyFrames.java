package checkymy;
import java.io.*;
import java.util.*;
import java.nio.file.*;
import java.lang.reflect.*;
import java.security.MessageDigest;
import static checkymy.VerifyVanilla.*;

/** Exercise the unmodified public ItemFrame read/write methods in isolation.
 * The common Entity position and UUID fields are supplied from their tag. This
 * does not start a server or construct a level, simulate entity ticks or open a client. */
public final class VerifyFrames {
    static final Set<UUID> seen=new HashSet<>();
    static final Set<Integer> mapIds=new TreeSet<>();
    static final byte[] mural=new byte[2304*768];
    static int count;
    static int chunksRead;
    static void same(double x,double y){must(Math.abs(x-y)<1.e-7,"Coordinate "+x+" expected "+y);}
    static Object tagData(Object data,String key,int code)throws Exception{
        return getList.invoke(data,key,code);
    }
    static boolean flag(Object o,String s)throws Exception{
        return (boolean)method("qr","q",String.class).invoke(o,s);
    }
    static void inspect(Path dir,int cx,int cz,Object data)throws Exception{
        must(str(data,"id").equals("minecraft:item_frame"),"Type");
        int x=num(data,"TileX"),y=num(data,"TileY"),z=num(data,"TileZ");
        must(x==1266 && 72<=y && y<=77 && 2411<=z && z<=2428 && x/16==cx && z/16==cz,"Tile");
        int i=77-y,j=2428-z,n=138+i*18+j;
        Object f=make("bva",new Class[]{t("bfn"),t("cmm")},field("bfn","af"),null);
        Object pos=tagData(data,"Pos",6);
        var real=method("qx","h",int.class);
        var angle=method("qx","i",int.class);
        Object rot=tagData(data,"Rotation",5);
        same((float)angle.invoke(rot,0),270);
        same((float)angle.invoke(rot,1),0);
        double a=(double)real.invoke(pos,0),b=(double)real.invoke(pos,1),c=(double)real.invoke(pos,2);
        same(a,x+.03125);same(b,y+.5);same(c,z+.5);
        method("bfj","p",double.class,double.class,double.class).invoke(f,a,b,c);
        must(flag(data,"Silent")&&flag(data,"Invulnerable"),"Flags");
        method("bfj","d",boolean.class).invoke(f,flag(data,"Silent"));
        UUID uuid=(UUID)method("qr","a",String.class).invoke(data,"UUID");
        method("bfj","a_",UUID.class).invoke(f,uuid);
        method("bva","a",t("qr")).invoke(f,data);
        must(seen.add(uuid)&&uuid.equals(method("bfj","ct").invoke(f)),"UUID");
        must((boolean)method("bva","cb").invoke(f) && (boolean)method("bva","t").invoke(f),"Invisible, fixed");
        same((double)method("bfj","dn").invoke(f),a);
        same((double)method("bfj","dp").invoke(f),b);
        same((double)method("bfj","dt").invoke(f),c);
        same((float)method("bfj","dy").invoke(f),270);
        must(method("bva","cB").invoke(f)==field("ha","f"),"East");
        must(((int)method("bva","D").invoke(f))==0,"Rotation");
        OptionalInt onWall=(OptionalInt)method("bva","A").invoke(f);
        must(onWall.isPresent()&&onWall.getAsInt()==n&&mapIds.add(n),"Map "+n);
        Object saved=make("qr",new Class[]{});
        method("bva","b",t("qr")).invoke(f,saved);
        for(String key:List.of("TileX","TileY","TileZ","Facing","ItemRotation","Fixed","Invisible"))
            must(num(saved,key)==num(data,key),"Saved "+key);
        must(num(child(child(saved,"Item"),"tag"),"map")==n,"Round trip map");
        Object map=method("dyo","b",t("qr")).invoke(null,child(read(dir.resolve("data/map_"+n+".dat")),"data"));
        must((boolean)get(map,"h"),"Map lock");
        byte[] colors=(byte[])get(map,"g");
        for(int r=0;r<128;r++)System.arraycopy(colors,128*r,mural,2304*(i*128+r)+128*j,128);
        count++;
    }
    static void run(Path root,String expected)throws Exception{
        Path input=root.resolve("entities/r.2.4.mca");
        Path temp=Files.createTempDirectory(Path.of("."),"walls-");
        Path copy=temp.resolve("r.2.4.mca");
        Files.copy(input,copy);
        try(AutoCloseable region=(AutoCloseable)make("dfd",new Class[]{Path.class,Path.class,boolean.class},copy,temp,false)){
            var has=method("dfd","e",t("clt"));var open=method("dfd","a",t("clt"));
            for(int k=0;k<1024;k++){
                if(k%16==0)check();
                int cx=k%32+64,cz=k/32+128;
                Object pos=make("clt",new Class[]{int.class,int.class},cx,cz);
                if(!(boolean)has.invoke(region,pos))continue;
                try(DataInputStream stream=(DataInputStream)open.invoke(region,pos)){
                    must(stream!=null,"Missing sector");
                    Object tag=readNbt.invoke(null,stream);
                    must(num(tag,"DataVersion")==3465,"Version");
                    int[] position=(int[])method("qr","n",String.class).invoke(tag,"Position");
                    must(Arrays.equals(position,new int[]{cx,cz}),"Position");
                    var entities=children(tag,"Entities");
                    for(Object data:entities){check();inspect(root,cx,cz,data);}
                    say.println("Entity chunk "+cx+","+cz+" frames="+entities.size());
                    chunksRead++;
                }
            }
        }finally{Files.deleteIfExists(copy);Files.deleteIfExists(temp);}
        must(count==108 && chunksRead==2 && mapIds.size()==108 && seen.size()==108,"Items");
        String digest=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(mural));
        must(digest.equals(expected),"Pixels "+digest);
        say.println("PASS ItemFrame Java=1.20.1 chunks="+chunksRead+" uniqueUUID="+seen.size()+" frames="+count+" validMaps="+mapIds.size()+" direction=east image=2304x768 rawColorsSha256="+digest);
    }
    public static void main(String[] args){
        try{
            boot();
            Path source=Path.of(args[0]);
            if(args.length==3)try(FileSystem fs=FileSystems.newFileSystem(source,Map.of())){
                run(fs.getPath("/",args[2]),args[1]);
            }else run(source,args[1]);
            System.exit(0);
        }catch(Throwable ex){ex.printStackTrace(say);System.exit(1);}
    }
}
