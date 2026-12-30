package checkymy;
import java.io.*;
import java.util.*;
import java.util.zip.*;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import org.joml.Matrix4f;
import org.joml.Vector3f;
import static checkymy.VerifyVanilla.*;

/** Decode all 103 drawer pairs with the original 1.20.1 transformation codec.
 * No server, world session, commands or scheduled ticks are started here. */
public final class VerifyWen {
    static ZipFile zip;
    static Path root;
    static String prefix;
    static List<String> readLines(String sub)throws Exception{
        String name="datapacks/three_gardens/data/ywen/functions/"+sub+".mcfunction";
        if(zip==null)return Files.readAllLines(root.resolve(name));
        try(InputStream stream=zip.getInputStream(zip.getEntry(prefix+"/"+name))){
            return new String(stream.readAllBytes(),StandardCharsets.UTF_8).lines().toList();
        }
    }
    static final Map<UUID,Object> state=new HashMap<>();
    static double worst=0;
    static int checks=0;
    static void test(List<String> instructions,List<String> expected,int frame,boolean rest)throws Exception{
        check();
        must(instructions.size()==26,"Motion length");
        Set<UUID> targets=new HashSet<>();
        for(int i=0;i<instructions.size();i++){
            String[] parts=instructions.get(i).split(" ",5),row=expected.get(26*frame+i).split(" ");
            must(parts.length==5&&parts[0].equals("data")&&parts[1].equals("merge")&&parts[2].equals("entity"),"Command");
            UUID id=UUID.fromString(parts[3]);
            must(row.length==26&&row[0].equals(""+frame)&&row[1].equals(parts[3])&&targets.add(id),"Motion id");
            Object patch=method("rl","a",String.class).invoke(null,parts[4]);
            Object tag=state.get(id);
            if(tag==null){tag=make("qr",new Class[]{});state.put(id,tag);}
            method("qr","a",t("qr")).invoke(tag,patch);
            must(((int)getInt.invoke(tag,"interpolation_duration"))==10&&(int)getInt.invoke(tag,"start_interpolation")==0,"Frame timing");
            Object transform=decode(field("j","b"),child(tag,"transformation"),"Drawer motion");
            Matrix4f m=(Matrix4f)method("j","c").invoke(transform);
            must(m.isFinite()&&m.determinant3x3()>0,"Degenerate drawer piece");
            for(int j=0;j<8;j++){
                Vector3f v=m.transformPosition(new Vector3f(j&1,(j>>1)&1,(j>>2)&1));
                for(int axis=0;axis<3;axis++){
                    double diff=Math.abs(v.get(axis)-Double.parseDouble(row[2+3*j+axis]));
                    must(diff<0.000012,"Moving corner "+frame+" "+id+" "+j+" "+axis);
                    worst=Math.max(worst,diff);
                }
                checks++;
            }
        }
        must(targets.equals(state.keySet()),"Inconsistent UUID sets");
    }
    public static void main(String[] args)throws Exception{
        try{
            boot();
            root=Path.of(args[0]);
            if(args.length>2){zip=new ZipFile(root.toFile());prefix=args[2];}
            List<String> rows=Files.readAllLines(Path.of(args[1]));
            must(rows.size()==26*206,"Expected vertices");
            Set<UUID> all=new HashSet<>();
            for(int k=0;k<103;k++){
                state.clear();
                String slot=String.format(Locale.ROOT,"%03d",k+1);
                List<String> start=readLines("open/"+slot),auto=readLines("auto/"+slot),stop=readLines("close/"+slot);
                must(start.size()==2&&start.get(0).equals("function ywen:extend/"+slot)&&start.get(1).equals("schedule function ywen:auto/"+slot+" 72t replace"),"Open drawer "+slot);
                must(auto.size()==1&&auto.get(0).contains("tag=ymy_wen46_case"+(k+1)+",distance=..0.15")&&auto.get(0).endsWith("run function ywen:retract/"+slot),"Auto close "+slot);
                must(stop.size()==2&&stop.get(0).equals("schedule clear ywen:auto/"+slot)&&stop.get(1).equals("function ywen:retract/"+slot),"Stop drawer "+slot);
                test(readLines("extend/"+slot),rows,k*2,false);
                test(readLines("retract/"+slot),rows,k*2+1,true);
                for(UUID id:state.keySet())must(all.add(id),"Cross drawer UUID "+id);
            }
            must(checks==42848&&all.size()==2678,"Corner count");
            say.println("PASS Wenyuan motion entities="+all.size()+" drawers=103 poses=206 corners="+checks+" worst="+worst);
            if(zip!=null)zip.close();
        }catch(Throwable err){err.printStackTrace(say);System.exit(1);}
    }
}
