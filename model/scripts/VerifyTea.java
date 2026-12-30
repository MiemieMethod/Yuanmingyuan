package checkymy;
import static checkymy.VerifyVanilla.*;
import java.nio.file.*;
import java.util.*;
import org.joml.Matrix4f;
import org.joml.Vector3f;
import java.io.*;

/** Java 1.20.1. Parse literal SNBT and actual block states and Display transformations.
 * Reads in memory using server codecs. No ticks, entity insertion or command dispatch.
 */
public class VerifyTea {
    static final String target=" 4204.5 74 744.23 ";
    static final String mark="summon minecraft:block_display"+target;
    static final Set<String> names=new TreeSet<>();
    static final String tag="ymy_zelan_tea_01a2a8aa";
    static int run(Path root,String type,List<String> expected)throws Exception{
        int count=0,clear=0;
        List<String> data=Files.readAllLines(root.resolve("datapacks/three_gardens/data/ymytea/functions/"+type+".mcfunction"));
        for(String line:data){
            check();
            if(line.contains(" run kill ")){
                must(count==0&&line.equals("execute if entity @s[type=minecraft:player,x=4204.5,y=74,z=744.23,distance=..5] run kill @e[type=minecraft:block_display,tag="+tag+",x=4204.5,y=74,z=744.23,distance=..0.035]"),"Cleanup");
                clear++;
                continue;
            }
            if(!line.contains(" run summon "))continue;
            must(line.contains(mark)&&clear==1,"Position or empty cycle");
            String[] record=expected.get(count++).split(" ");
            Object parsed=method("rl","a",String.class).invoke(null,line.substring(line.indexOf(mark)+mark.length()));
            Object tags=getList.invoke(parsed,"Tags",8);
            must(tags.toString().equals("[\""+tag+"\",\"ymytea_"+record[0]+"\"]"),"Tags");
            Object material=child(parsed,"block_state");
            Object lookup=method("hr","p").invoke(field("jb","f"));
            Object state=method("rd","a",t("hf"),t("qr")).invoke(null,lookup,material);
            Object actual=method("rd","a",t("dcb")).invoke(null,state);
            String name=str(actual,"Name");
            must(name.equals(record[1])&&!name.contains(":air"),"State "+name);
            names.add(name);
            Object d=decode(field("j","b"),child(parsed,"transformation"),"Transformation");
            Matrix4f mat=(Matrix4f)method("j","c").invoke(d);
            must(mat.determinant3x3()>0&&mat.isFinite(),"Scale");
            for(int i=0;i<8;i++){
                Vector3f pos=mat.transformPosition(new Vector3f(i&1,(i>>1)&1,(i>>2)&1));
                for(int j=0;j<3;j++){
                    double want=Double.parseDouble(record[2+i*3+j]);
                    must(Math.abs(pos.get(j)-want)<.000012,"Corner "+count+" / "+i+" / "+j);
                }
            }
        }
        must(clear==1&&count==expected.size(),"Object count");
        return count;
    }
    public static void main(String[] args){
        try{
            boot();
            Path source=Path.of(args[0]);
            FileSystem fs=args.length==3?FileSystems.newFileSystem(source,Map.of()):null;
            Path root=fs==null?source:fs.getPath("/",args[2]);
            Path samples=Path.of(args[1]);
            int a=run(root,"set",Files.readAllLines(samples.resolve("set.txt")));
            int b=run(root,"small",Files.readAllLines(samples.resolve("small.txt")));
            int c=run(root,"clear",List.of());
            if(fs!=null)fs.close();
            say.println("PASS Tea "+(fs==null?"world":"zip")+" full="+a+" small="+b+" empty="+c+" corners="+(8*(a+b))+" states="+names.size());
            System.exit(0);
        }catch(Throwable e){e.printStackTrace(say);System.exit(1);}
    }
}
