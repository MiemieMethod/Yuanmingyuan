package checkymy;
import java.io.*;
import java.util.*;
import java.util.zip.*;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import org.joml.Matrix4f;
import org.joml.Vector3f;
import static checkymy.VerifyVanilla.*;

/** Decode all 24 moving poses with the original 1.20.1 transformation codec.
 * No server, world session, commands or scheduled ticks are started here. */
public final class VerifyFeather {
    static ZipFile zip;
    static Path root;
    static String prefix;
    static List<String> readLines(String sub)throws Exception{
        String name="datapacks/three_gardens/data/yfan/functions/"+sub+".mcfunction";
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
        must(instructions.size()==234,"Motion length");
        Set<UUID> targets=new HashSet<>();
        for(int i=0;i<instructions.size();i++){
            String[] parts=instructions.get(i).split(" ",5),row=expected.get(234*frame+i).split(" ");
            must(parts.length==5&&parts[0].equals("data")&&parts[1].equals("merge")&&parts[2].equals("entity"),"Command");
            UUID id=UUID.fromString(parts[3]);
            must(row.length==26&&row[0].equals(""+frame)&&row[1].equals(parts[3])&&targets.add(id),"Motion id");
            Object patch=method("rl","a",String.class).invoke(null,parts[4]);
            Object tag=state.get(id);
            if(tag==null){tag=make("qr",new Class[]{});state.put(id,tag);}
            method("qr","a",t("qr")).invoke(tag,patch);
            must(((int)getInt.invoke(tag,"interpolation_duration"))==(rest?0:3)&&(int)getInt.invoke(tag,"start_interpolation")==0,"Frame timing");
            Object transform=decode(field("j","b"),child(tag,"transformation"),"Fan motion");
            Matrix4f m=(Matrix4f)method("j","c").invoke(transform);
            must(m.isFinite()&&m.determinant3x3()>0,"Degenerate fan piece");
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
            must(rows.size()==234*24,"Expected vertices");
            test(readLines("reset"),rows,0,true);
            for(int k=0;k<96;k++){
                int f=(k+1)%24;
                String pose=String.format(Locale.ROOT,"pose/%02d",f);
                List<String> lines=readLines(String.format(Locale.ROOT,"tick/%02d",k));
                must(lines.size()==3&&lines.get(0).endsWith("run function yfan:"+pose)&&lines.get(0).contains("@a[distance=..28]"),"Turn frame");
                String next=k==95?"end":String.format(Locale.ROOT,"tick/%02d",k+1);
                must(lines.get(1).endsWith("schedule function yfan:"+next+" 3t replace"),"Turn schedule");
                must(lines.get(2).endsWith("unless entity @a[distance=..28] run function yfan:reset"),"Turn cancel");
                if(k<24)test(readLines(pose),rows,f,false);
            }
            must(readLines("clear").size()==97&&readLines("end").get(0).endsWith("run function yfan:reset"),"Turn stop");
            must(checks==46800,"Corner count");
            say.println("PASS Feather motion entities="+state.size()+" poses=24 turns=4 corners="+checks+" worst="+worst);
            if(zip!=null)zip.close();
        }catch(Throwable err){err.printStackTrace(say);System.exit(1);}
    }
}
