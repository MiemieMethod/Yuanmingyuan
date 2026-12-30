package checkymy;
import java.io.*;
import java.lang.reflect.*;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import static checkymy.VerifyVanilla.*;

/**
 * Query Java Edition 1.20.1 BlockState.getCollisionShape at the origin.
 * No world or game session is created. The static empty view resolves the
 * ordinary hard shapes used in the reconstructed walkways. Never infer a
 * traversable route through vines, scaffolds, fluids or a dynamic block.
 */
public final class ShapeExport {
    public static void main(String[] args)throws Exception{
        try{
            check();
            Path dir=Path.of(args[0]);
            Files.createDirectories(dir);
            Placement.init(dir);
            List<String> model=Files.readAllLines(Path.of("model.tsv"));
            Method shape=method("dca$a","k",t("cls"),t("gu"));
            Method boxes=method("efb","d");
            Object origin=make("gu",new Class<?>[]{int.class,int.class,int.class},0,0,0);
            Object view=field("cmb","a");
            Field[] coords=new Field[6];
            for(int j=0;j<6;j++)coords[j]=t("eed").getField("abcdef".substring(j,j+1));
            int count=0,nonsolid=0,max=0;
            try(BufferedWriter file=Files.newBufferedWriter(dir.resolve("collision.tsv"),StandardCharsets.UTF_8)){
                for(int i=0;i<model.size();i++){
                    if(i%1000==0)check();
                    List<?> blocks=(List<?>)boxes.invoke(shape.invoke(Placement.state[i],view,origin));
                    max=Math.max(max,blocks.size());count+=blocks.size();if(blocks.isEmpty())nonsolid++;
                    file.write(Integer.toString(i));file.write("\t");file.write(model.get(i));
                    for(Object b:blocks){
                        for(Field f:coords){
                            file.write("\t");file.write(Double.toString(f.getDouble(b)));
                        }
                    }
                    file.newLine();
                }
            }
            say.println("PASS states="+model.size()+" boxes="+count+" empty="+nonsolid+" maxBoxes="+max);
            System.exit(0);
        }catch(Throwable ex){
            ex.printStackTrace(say);
            System.exit(1);
        }
    }
}
