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
public final class VerifyInscriptions {
    static final Set<UUID> seen=new HashSet<>();
    static final Set<UUID> petalsRead=new HashSet<>(),fishRead=new HashSet<>();
    static final Map<UUID,String[]> petals=new HashMap<>(),fish=new HashMap<>();
    static void verifyShoal(int cx,int cz,Object data)throws Exception{
        UUID id=(UUID)method("qr","a",String.class).invoke(data,"UUID");
        String[] rec=fish.get(id);
        must(rec!=null&&fishRead.add(id)&&tagData(data,"Tags",8).toString().contains("ymy_pool1860"),"Unknown pool fish");
        int packed=num(data,"Variant");
        must(packed==Integer.parseInt(rec[1])&&flag(data,"PersistenceRequired")&&flag(data,"FromBucket")&&flag(data,"Invulnerable")&&!flag(data,"NoAI"),"Fish variant and mobility");
        Object pos=tagData(data,"Pos",6),angles=tagData(data,"Rotation",5);
        for(int k=0;k<3;k++){
            double p=(double)method("qx","h",int.class).invoke(pos,k);
            same(p,Double.parseDouble(rec[2+k]));
            if(k==1)must(p>=63.5&&p<=65.0,"Pool level");
            else must((((int)p)>>4)==(k==0?cx:cz),"Fish chunk");
        }
        same((float)method("qx","i",int.class).invoke(angles,0),Double.parseDouble(rec[5]));
        Object[] parts=new Object[3];
        for(int k=0;k<3;k++){
            Method dec=t("bsl").getDeclaredMethod(new String[]{"u","s","t"}[k],int.class);
            dec.setAccessible(true);parts[k]=dec.invoke(null,packed);
        }
        must(((Enum<?>)parts[0]).ordinal()==Integer.parseInt(rec[6])*6+Integer.parseInt(rec[7]),"Fish pattern");
        for(int k=1;k<3;k++)must(((Enum<?>)parts[k]).ordinal()==Integer.parseInt(rec[7+k]),"Fish color");
        Method enc=t("bsl").getDeclaredMethod("a",t("bsl$b"),t("cen"),t("cen"));enc.setAccessible(true);
        must((int)enc.invoke(null,parts)==packed,"Fish variant roundtrip");
    }
    static final Set<Integer> mapIds=new TreeSet<>();
    static final byte[] mural=new byte[2304*768];
    static final Map<Integer,int[]> tokens=new TreeMap<>();
    static final Set<Integer> panels=new TreeSet<>();
    static final int[] directions=new int[6];
    static byte[] letters;
    static int count;
    static int pieces;
    static final int[] guardians=new int[4];
    static final int[] shrines=new int[12];
    static int scrollCount=0,swaps=0,flowerCount=0;
    static int scrollFirst=Integer.MAX_VALUE;
    static int firstGuard=Integer.MAX_VALUE;
    static int firstShrine=Integer.MAX_VALUE;
    static final int[] huizhi=new int[32];
    static int firstBooks=Integer.MAX_VALUE, firstHillside=Integer.MAX_VALUE;
    static int[] hillside=new int[3];
    static int firstStela=Integer.MAX_VALUE;
    static int[] stela=new int[2];
    static int regionsRead;
    static int chunksRead;
    static void same(double x,double y){must(Math.abs(x-y)<1.e-7,"Coordinate "+x+" expected "+y);}
    static Object tagData(Object data,String key,int code)throws Exception{
        return getList.invoke(data,key,code);
    }
    static boolean flag(Object o,String s)throws Exception{
        return (boolean)method("qr","q",String.class).invoke(o,s);
    }
    static final Map<UUID,String[]> boat=new HashMap<>();
    static final Set<UUID> shipRead=new HashSet<>();
    static final Map<UUID,String[]> iron=new HashMap<>();
    static final Set<UUID> ironRead=new HashSet<>();
    static final Map<UUID,String[]> moons=new HashMap<>();
    static final Set<UUID> moonRead=new HashSet<>();
    static final Map<UUID,String[]> columns=new HashMap<>();
    static final Map<UUID,String[]> lions=new HashMap<>();
    static final Set<UUID> lionRead=new HashSet<>();
    static final Set<UUID> jetRead=new HashSet<>();
    static final Map<UUID,String[]> jets=new HashMap<>();
    static final Set<UUID> spireRead=new HashSet<>();
    static final Map<UUID,String[]> spires=new HashMap<>();
    static final Set<UUID> cascadeRead=new HashSet<>();
    static final Map<UUID,String[]> cascades=new HashMap<>();
    static final Set<UUID> throneRead=new HashSet<>();
    static final Map<UUID,String[]> thrones=new HashMap<>();
    static final Set<UUID> urnRead=new HashSet<>();
    static final Map<UUID,String[]> urns=new HashMap<>();
    static final Set<UUID> obeliskRead=new HashSet<>();
    static final Map<UUID,String[]> obelisks=new HashMap<>();
    static final Set<UUID> baroqueRead=new HashSet<>();
    static final Map<UUID,String[]> baroques=new HashMap<>();
    static final Set<UUID> huntRead=new HashSet<>();
    static final Map<UUID,String[]> hunts=new HashMap<>();
    static final Map<UUID,String[]> wen=new HashMap<>();
    static final Set<UUID> wenRead=new HashSet<>();
    static final Map<UUID,String[]> feather=new HashMap<>();
    static final Set<UUID> featherRead=new HashSet<>();
    static final Map<UUID,String[]> zodiac=new HashMap<>();
    static final Set<UUID> zodiacRead=new HashSet<>();
    static final Map<UUID,String[]> bamboo=new HashMap<>();
    static final Set<UUID> bambooRead=new HashSet<>();
    static final Set<UUID> columnRead=new HashSet<>();
    static final Map<UUID,String[]> rotunda=new HashMap<>();
    static final Set<UUID> rotRead=new HashSet<>();
    static int flowerFirst=Integer.MAX_VALUE,flowerTiles=0;
    static byte[] detailMap;
    static String paperDigest;
    static void verifyDisplay(int cx,int cz,Object data)throws Exception{
        UUID id=(UUID)method("qr","a",String.class).invoke(data,"UUID");
        boolean gate=iron.containsKey(id),moon=moons.containsKey(id),maze=rotunda.containsKey(id),column=columns.containsKey(id),screen=bamboo.containsKey(id),bronze=zodiac.containsKey(id),fan=feather.containsKey(id),stack=wen.containsKey(id),lion=lions.containsKey(id),jet=jets.containsKey(id),hunt=hunts.containsKey(id),spire=spires.containsKey(id),cascade=cascades.containsKey(id),throne=thrones.containsKey(id),urn=urns.containsKey(id),obelisk=obelisks.containsKey(id),baroque=baroques.containsKey(id),petal=petals.containsKey(id);
        if(gate)must(cx==224&&cz==40&&!boat.containsKey(id)&&ironRead.add(id),"Unexpected gate piece "+id);
        else if(moon)must(moonRead.add(id)&&!boat.containsKey(id),"Unexpected stone piece "+id);
        else if(jet)must(jetRead.add(id)&&!boat.containsKey(id)&&tagData(data,"Tags",8).toString().contains("ymy_xie49"),"Unexpected basin component "+id);
        else if(spire)must(spireRead.add(id)&&!boat.containsKey(id)&&tagData(data,"Tags",8).toString().contains("ymy_spires51"),"Unexpected fountain tower component "+id);
        else if(cascade)must(cascadeRead.add(id)&&!boat.containsKey(id)&&tagData(data,"Tags",8).toString().contains("ymy_cascade52"),"Unexpected cascade component "+id);
        else if(urn)must(urnRead.add(id)&&!boat.containsKey(id)&&tagData(data,"Tags",8).toString().contains("ymy_urn55"),"Unexpected urn component "+id);
        else if(obelisk)must(obeliskRead.add(id)&&!boat.containsKey(id)&&tagData(data,"Tags",8).toString().contains("ymy_obelisk56"),"Unexpected obelisk component "+id);
        else if(baroque)must(baroqueRead.add(id)&&!boat.containsKey(id)&&tagData(data,"Tags",8).toString().contains("ymy_baroque57"),"Unexpected baroque component "+id);
        else if(throne)must(throneRead.add(id)&&!boat.containsKey(id)&&tagData(data,"Tags",8).toString().contains("ymy_screen53"),"Unexpected throne component "+id);
        else if(hunt)must(huntRead.add(id)&&!boat.containsKey(id)&&tagData(data,"Tags",8).toString().contains("ymy_hunt50"),"Unexpected stag component "+id);
        else if(lion)must(lionRead.add(id)&&!boat.containsKey(id)&&tagData(data,"Tags",8).toString().contains("ymy_lion47"),"Unexpected lion "+id);
        else if(stack)must(wenRead.add(id)&&!boat.containsKey(id)&&tagData(data,"Tags",8).toString().contains("ymy_wen46"),"Unexpected shelf "+id);
        else if(fan)must(featherRead.add(id)&&cx==94&&cz==60&&!boat.containsKey(id)&&tagData(data,"Tags",8).toString().contains("ymy_feather45"),"Unexpected fan "+id);
        else if(bronze)must(zodiacRead.add(id)&&!boat.containsKey(id)&&tagData(data,"Tags",8).toString().contains("ymy_zodiac43"),"Unexpected zodiac part "+id);
        else if(screen)must(bambooRead.add(id)&&!boat.containsKey(id)&&tagData(data,"Tags",8).toString().contains("ymy_wuzhu41"),"Unexpected bamboo "+id);
        else if(column)must(columnRead.add(id)&&!boat.containsKey(id)&&tagData(data,"Tags",8).toString().contains("ymy_anyou40"),"Unexpected pillar "+id);
        else if(maze)must(cx==218&&cz==30&&!boat.containsKey(id)&&rotRead.add(id),"Unexpected rotunda piece "+id);
        else if(petal)must(petalsRead.add(id)&&!boat.containsKey(id)&&tagData(data,"Tags",8).toString().contains("ymy_pool1860"),"Unexpected petal "+id);
        else must(cx==171&&cz==86&&boat.containsKey(id)&&shipRead.add(id),"Unexpected display "+id);
        must(flag(data,"Invulnerable")&&flag(data,"NoGravity")&&str(data,"billboard").equals("fixed"),"Ship settings");
        String[] record=(gate?iron:moon?moons:maze?rotunda:column?columns:screen?bamboo:bronze?zodiac:fan?feather:stack?wen:lion?lions:jet?jets:hunt?hunts:spire?spires:cascade?cascades:throne?thrones:urn?urns:obelisk?obelisks:baroque?baroques:petal?petals:boat).get(id);
        must(str(child(data,"block_state"),"Name").equals(record[1]),"Ship material");
        Object pos=tagData(data,"Pos",6);
        var real=method("qx","h",int.class);
        double[] loc={2744.,66.,1381.5};
        if(gate||moon||maze||column||screen||bronze||fan||stack||lion||jet||hunt||spire||cascade||throne||urn||obelisk||baroque||petal)for(int k=0;k<3;k++)loc[k]=Double.parseDouble(record[2+k]);
        Object orient=tagData(data,"Rotation",5);
        var angle=method("qx","i",int.class);
        float yaw=(float)angle.invoke(orient,0);
        same(yaw,gate?Double.parseDouble(record[5]):0.);
        same((float)angle.invoke(orient,1),0.);
        if(moon)must(loc[1]==66.&&yaw==0.&&((loc[0]==2904.5&&loc[2]==505.5)||(loc[0]==2916.5&&(loc[2]==498.5||loc[2]==514.5)))&&((int)loc[0]>>4)==cx&&((int)loc[2]>>4)==cz,"Stone origin");
        if(jet)must(yaw==0.&&((int)loc[0]>>4)==cx&&((int)loc[2]>>4)==cz
            &&((loc[0]==3501.5&&loc[2]==771.5&&(loc[1]==69.||loc[1]==68.5))||(loc[0]==3500.5&&loc[2]==648.5&&loc[1]==69.)),"Xieqiqu origin");
        if(spire)must(yaw==0.&&((int)loc[0]>>4)==cx&&((int)loc[2]>>4)==cz&&(loc[0]==4143.5||loc[0]==4265.5)&&loc[2]==644.5&&loc[1]==69.,"Fountain tower origin");
        if(cascade)must(yaw==0.&&((int)loc[0]>>4)==cx&&((int)loc[2]>>4)==cz&&(loc[0]==4191.5||loc[0]==4204.5||loc[0]==4217.5)&&(loc[2]==605.5||loc[2]==611.5)&&(loc[1]==69.||loc[1]==68.5),"Cascade origin");
        if(urn)must(yaw==0.&&((int)loc[0]>>4)==cx&&((int)loc[2]>>4)==cz&&loc[1]==68.9&&(loc[0]==4221.5||loc[0]==4187.5)&&loc[2]==683.5,"Urn origin");
        if(obelisk)must(yaw==0.&&((int)loc[0]>>4)==cx&&((int)loc[2]>>4)==cz&&loc[1]==68.9&&(loc[0]==4229.5||loc[0]==4179.5)&&loc[2]==694.5,"Obelisk origin");
        if(petal)must(yaw==0.&&loc[1]==66.&&((int)loc[0]>>4)==cx&&((int)loc[2]>>4)==cz,"Lotus origin");
        if(baroque)must(yaw==0.&&((int)loc[0]>>4)==cx&&((int)loc[2]>>4)==cz&&((loc[1]==73.9&&(loc[0]==4245.5||loc[0]==4163.5)&&loc[2]==684.5)||(loc[1]==70.9&&(loc[0]==4253.5||loc[0]==4155.5)&&loc[2]==708.5)),"Baroque origin");
        if(throne)must(yaw==0.&&((int)loc[0]>>4)==cx&&((int)loc[2]>>4)==cz&&loc[1]==70.8&&((loc[0]==4220.5&&Math.abs(loc[2]-692.42)<.0000001)||(loc[0]==4212.5&&Math.abs(loc[2]-695.3)<.0000001)||(loc[0]==4204.5&&Math.abs(loc[2]-696.26)<.0000001)||(loc[0]==4196.5&&Math.abs(loc[2]-695.3)<.0000001)||(loc[0]==4188.5&&Math.abs(loc[2]-692.42)<.0000001)||(loc[0]==4215.5&&Math.abs(loc[2]-690.5)<.0000001)||(loc[0]==4193.5&&Math.abs(loc[2]-690.5)<.0000001)||(loc[0]==4210.5&&Math.abs(loc[2]-688.5)<.0000001)||(loc[0]==4198.5&&Math.abs(loc[2]-688.5)<.0000001)||(loc[0]==4204.5&&Math.abs(loc[2]-686.5)<.0000001)||(loc[0]==4204.5&&Math.abs(loc[2]-690.5)<.0000001)||(loc[0]==4204.5&&Math.abs(loc[2]-687.5)<.0000001)),"Screen origin");
        if(hunt)must(yaw==0.&&((int)loc[0]>>4)==cx&&((int)loc[2]>>4)==cz&&loc[0]>=4169.&&loc[0]<=4240.&&loc[2]>=610.&&loc[2]<=636.&&(loc[1]==68.9||loc[1]==69.||loc[1]==70.),"Dashuifa origin");
        if(lion)must(loc[1]==71.&&loc[2]==2689.5&&yaw==0.&&(loc[0]==1280.5||loc[0]==1312.5)&&((int)loc[0]>>4)==cx&&cz==168,"Lion origin");
        if(stack)must(yaw==0.&&loc[0]>=1458.&&loc[0]<=1497.&&loc[2]>=736.&&loc[2]<=772.&&(loc[1]==71.||loc[1]==72.||loc[1]==79.||loc[1]==80.||loc[1]==86.||loc[1]==87.)&&((int)loc[0]>>4)==cx&&((int)loc[2]>>4)==cz,"Wen origin");
        if(fan)must(loc[0]==1509.5&&loc[1]==70.&&loc[2]==964.5&&yaw==0.,"Fan origin");
        if(bronze)must(loc[1]==72.&&yaw==0.&&loc[0]>=3874.5&&loc[0]<=3889.5&&((3889.5-loc[0])%3.)==0.&&Math.abs(loc[2]-648.5)==3896.5-loc[0]&&((int)loc[0]>>4)==cx&&((int)loc[2]>>4)==cz,"Zodiac origin");
        if(screen)must(loc[1]==69.&&yaw==0.&&Math.abs(loc[0]-3740.5)<=44.&&loc[2]>=674&&loc[2]<=696&&((int)loc[0]>>4)==cx&&((int)loc[2]>>4)==cz,"Bamboo origin");
        if(column)must(loc[1]==69.&&yaw==0.&&(loc[0]==303.||loc[0]==378.)&&(loc[2]==887.||loc[2]==958.)&&((int)loc[0]>>4)==cx&&((int)loc[2]>>4)==cz,"Pillar origin");
        if(maze)must(loc[0]==3500.5&&loc[1]==73.&&loc[2]==485.5&&yaw==0.,"Pavilion origin");
        if(gate)must(loc[0]==3590.68&&loc[1]==69.&&(loc[2]==646.06&&yaw==90.||loc[2]==650.94&&yaw==-90.||loc[2]==648.5&&yaw==0.),"Gate pivot");
        for(int k=0;k<3;k++)same((double)real.invoke(pos,k),loc[k]);
        var lookup=method("hr","p").invoke(field("jb","f"));
        Object state=method("rd","a",t("hf"),t("qr")).invoke(null,lookup,child(data,"block_state"));
        Object actual=method("rd","a",t("dcb")).invoke(null,state);
        must(str(actual,"Name").equals(record[1]),"Invalid ship block");
        Object transform=decode(field("j","b"),child(data,"transformation"),"Display transformation");
        org.joml.Matrix4f mat=(org.joml.Matrix4f)method("j","c").invoke(transform);
        must(mat.determinant3x3()>0&&mat.isFinite(),"Ship scale");
        for(int i=0;i<8;i++){
            var v=mat.transformPosition(new org.joml.Vector3f(i&1,(i>>1)&1,(i>>2)&1));
            for(int j=0;j<3;j++){
                double want=Double.parseDouble(record[((gate||moon||maze||column||screen||bronze||fan||stack||lion||jet||hunt||spire||cascade||throne||urn||obelisk||baroque||petal)?6:2)+i*3+j]);
                must(Math.abs(v.get(j)-want)<.000012,"Corner "+id+" / "+i+" / "+j);
            }
        }
        // 与物品展示框一致，读写单体存档标签，不把实体加入世界或调度实体更新。
        Object block=make("bfi$b",new Class[]{t("bfn"),t("cmm")},field("bfn","j"),null);
        method("bfj","p",double.class,double.class,double.class).invoke(block,loc[0],loc[1],loc[2]);
        method("bfj","a_",UUID.class).invoke(block,id);
        // 独立回读不构建 Level。BlockDisplay 读方块需要 Level.lookup，故用原版注册表上面已解出的状态。
        // 原版 Display 基类读取通用字段，BlockDisplay 读取设好的方块并执行写出。
        var parent=t("bfi");
        var sub=t("bfi$b");
        var loader=java.lang.invoke.MethodHandles.privateLookupIn(sub,java.lang.invoke.MethodHandles.lookup())
            .findSpecial(parent,"a",java.lang.invoke.MethodType.methodType(void.class,t("qr")),sub);
        try{loader.invoke(block,data);}catch(Throwable e){throw new IllegalStateException("Display input",e);}
        var stateSetter=sub.getDeclaredMethod("c",t("dcb"));
        stateSetter.setAccessible(true);stateSetter.invoke(block,state);
        var save=sub.getDeclaredMethod("b",t("qr"));
        save.setAccessible(true);
        Object copy=make("qr",new Class[]{});
        save.invoke(block,copy);
        must(str(child(copy,"block_state"),"Name").equals(record[1]),"Ship roundtrip");
        Object after=decode(field("j","b"),child(copy,"transformation"),"Display resaved");
        org.joml.Matrix4f other=(org.joml.Matrix4f)method("j","c").invoke(after);
        must(other.equals(mat,.000012f)&&id.equals(method("bfj","ct").invoke(block)),"Ship transform changed");
    }
    static void inspect(Path dir,int cx,int cz,Object data)throws Exception{
        if(str(data,"id").equals("minecraft:tropical_fish")){verifyShoal(cx,cz,data);return;}
        if(str(data,"id").equals("minecraft:block_display")){verifyDisplay(cx,cz,data);return;}
        must(str(data,"id").equals("minecraft:item_frame"),"Type");
        int x=num(data,"TileX"),y=num(data,"TileY"),z=num(data,"TileZ");
        int n=num(child(child(data,"Item"),"tag"),"map");
        int i=77-y,j=2428-z,face=num(data,"Facing"),yaw,dx,dz;
        if(n<246) {
            must(x==1266&&i>=0&&i<6&&j>=0&&j<18&&face==5&&n==138+i*18+j,"Wall");
        } else {
            int[] r=tokens.get(n);
            must(r!=null&&r[1]==x&&r[2]==y&&r[3]==z&&r[4]==face,"Wrong tablet "+n);
            if(r[5]>0)panels.add(r[5]);
            else if(r[5]==-1)must(x>=1331 && x<=1337 && y>=82 && y<=86 && z==1481 && face==3,"Tower dial "+n);
            else if(r[5]<=-20&&r[5]>=-51){
                int rack=-20-r[5], bay=rack%8;
                int foot=rack%16<8?70:78, side=rack<16?-1:1;
                int row=foot+4-y, col;
                if(bay<6){
                    col=z-(1532+side*(5+4*bay))+1;
                    must(x==4315&&face==4,"Long shelf "+rack);
                }else{
                    col=1-side*(x-(4300-(bay-6)*4));
                    must(z==(side<0?1501:1563)&&face==(side<0?3:2),"Return shelf "+rack);
                }
                must(0<=row&&row<5&&0<=col&&col<3,"Shelf bounds "+n);
                must(n==firstBooks+15*rack+row*3+col,"Shelf texture order "+n);
                huizhi[rack]++;
            }
            else if(r[5]<=-52&&r[5]>=-54){
                int part=-52-r[5];
                int col=z-new int[]{623,634,638}[part],row=new int[]{81,78,76}[part]-y;
                int wid=new int[]{11,4,7}[part],hgt=new int[]{8,5,4}[part];
                must(x==5074&&face==4&&0<=row&&row<hgt&&0<=col&&col<wid,"Lake street face "+n);
                must(n==firstHillside+new int[]{0,88,108}[part]+row*wid+col,"Perspective panel order "+n);
                hillside[part]++;
            }
            else if(r[5]==-19){
                int col=z-858,row=91-y;
                must(x==4221&&face==4&&col>=0&&col<3&&row>=0&&row<2,"East wall image face "+n);
                must(n==firstShrine+276+row*3+col,"East wall image order "+n);
                flowerCount++;
            }
            else if(r[5]==-18){
                int col=745-z,row=79-y;
                must(x==4182&&face==5&&col>=0&&col<9&&row>=0&&row<5,"Reading rack "+n);
                must(n==scrollFirst+row*9+col,"Plate tile sequence "+n);
                String which=String.format(Locale.ROOT,"ymy_zl%02d",row*9+col);
                must(tagData(data,"Tags",8).toString().equals("[\"ymy_tablet\",\""+which+"\"]"),"Page tag "+tagData(data,"Tags",8));
                scrollCount++;
            }
            else if(r[5]==-55){
                must(x>=3498&&x<=3502&&z==486&&y>=70&&y<=72&&face==3&&n==flowerFirst+5*(72-y)+x-3498,"Rotunda panel "+n);
                must(tagData(data,"Tags",8).toString().contains("ymy_maze39"),"Missing rotunda label");
            }
            else if(r[5]==-56||r[5]==-57){
                int side=-56-r[5], row=74-y,col=(side==0?x-1723:1725-x);
                must(z==1294-2*side&&face==3-side&&0<=row&&row<4&&0<=col&&col<3,"Lanting screen "+n);
                must(n==firstStela+12*side+3*row+col,"Lanting texture order "+n);
                stela[side]++;
            }
            else if(r[5]<=-6){
                int panel=-6-r[5];
                must(panel>=0&&panel<12,"Invalid niche index");
                int side=panel%4,tier=panel/4;
                int width=new int[]{7,3,3}[tier],height=new int[]{6,5,4}[tier];
                int offset=new int[]{0,168,228}[tier],yTop=new int[]{80,93,104}[tier];
                int axisX=new int[]{0,-1,0,1}[side],axisZ=new int[]{1,0,-1,0}[side];
                int across=(x-3796)*axisZ-(z-769)*axisX,up=yTop-y;
                int depth=(x-3796)*axisX+(z-769)*axisZ;
                must(face==new int[]{3,4,2,5}[side]&&Math.abs(across)<=width/2&&up>=0&&up<height&&depth==5-tier,"Casing "+n);
                must(n==firstShrine+offset+side*width*height+up*width+across+width/2,"Niche image orientation "+n);
                shrines[panel]++;
            }
            else {
                int fig=-2-r[5];
                must(0<=fig && fig<4,"Unknown decorative panel");
                int px=(fig%2==0)?4020:4016;
                int expectedFace=(fig%2==0)?4:5;
                int pz=(fig==0||fig==3)?784:788;
                must(px==x && face==expectedFace && y>=69 && y<=72 && Math.abs(z-pz)<=1,"Tanfei picture "+n);
                int col=face==4 ? 1+z-pz : 1-z+pz;
                int tile=3*(72-y)+col;
                int expected=firstGuard+12*fig+tile;
                must(n==expected,"Guard image orientation "+n+" expected "+expected);
                guardians[fig]++;
            }
            directions[face]++;
        }
        must(x/16==cx && z/16==cz && 2<=face && face<=5,"Tile");
        yaw=new int[]{0,0,180,0,90,270}[face];
        dx=new int[]{0,0,0,0,-1,1}[face];
        dz=new int[]{0,0,-1,1,0,0}[face];
        Object f=make("bva",new Class[]{t("bfn"),t("cmm")},field("bfn","af"),null);
        Object pos=tagData(data,"Pos",6);
        var real=method("qx","h",int.class);
        var angle=method("qx","i",int.class);
        Object rot=tagData(data,"Rotation",5);
        same((float)angle.invoke(rot,0),yaw);
        same((float)angle.invoke(rot,1),0);
        double a=(double)real.invoke(pos,0),b=(double)real.invoke(pos,1),c=(double)real.invoke(pos,2);
        same(a,x+.5-.46875*dx);same(b,y+.5);same(c,z+.5-.46875*dz);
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
        same((float)method("bfj","dy").invoke(f),yaw);
        must(method("bva","cB").invoke(f)==field("ha",String.valueOf("abcdef".charAt(face))),"Facing "+face);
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
        must(colors.length==16384,"Map length");
        if(n>=246&&tokens.get(n)[5]==-18){
            // Exercise each NBT stack and the actual item-frame slot. Suppress level notifications in this isolated verifier.
            Object slot=method("bva","a_",int.class).invoke(f,0);
            must(method("bgs","a").invoke(slot)==method("bva","z").invoke(f),"Item frame slot 0");
            Object item=child(data,"Item"),tag=child(item,"tag");
            for(int leaf=1;leaf<=20;leaf++){
                int page=(leaf==20)?n:(scrollFirst+45+80+(leaf-1)*45+n-scrollFirst);
                method("qr","a",String.class,int.class).invoke(tag,"map",page);
                Object stack=method("cfz","a",t("qr")).invoke(null,item);
                method("bva","a",t("cfz"),boolean.class).invoke(f,stack,false);
                Object now=method("bgs","a").invoke(slot);
                must(num(method("cfz","v").invoke(now),"map")==page,"Swapped slot "+page);
                must(((OptionalInt)method("bva","A").invoke(f)).orElse(-1)==page,"Swapped map "+page);
                must(((int)method("bva","D").invoke(f))==0,"Unexpected rotation");
                Object fileData=method("dyo","b",t("qr")).invoke(null,child(read(dir.resolve("data/map_"+page+".dat")),"data"));
                must((boolean)get(fileData,"h")&&((byte[])get(fileData,"g")).length==16384,"Bad map page "+page);
                swaps++;
            }
        }
        if(n<246){
            for(int r=0;r<128;r++)System.arraycopy(colors,128*r,mural,2304*(i*128+r)+128*j,128);
            count++;
        }else if(n>=flowerFirst){
            System.arraycopy(colors,0,detailMap,(n-flowerFirst)*16384,16384);
            flowerTiles++;
        }else{
            System.arraycopy(colors,0,letters,(n-246)*16384,16384);
            pieces++;
        }
    }
    static void regionPass(Path root,Path input,int rx,int rz)throws Exception{
        regionsRead++;
        Path temp=Files.createTempDirectory(Path.of("."),"walls-");
        Path copy=temp.resolve("r."+rx+"."+rz+".mca");
        Files.copy(input,copy);
        try(AutoCloseable region=(AutoCloseable)make("dfd",new Class[]{Path.class,Path.class,boolean.class},copy,temp,false)){
            var has=method("dfd","e",t("clt"));var open=method("dfd","a",t("clt"));
            for(int k=0;k<1024;k++){
                if(k%16==0)check();
                int cx=k%32+32*rx,cz=k/32+32*rz;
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

                    chunksRead++;
                }
            }
        }finally{Files.deleteIfExists(copy);Files.deleteIfExists(temp);}
    }
    static void run(Path root,String expected,String tabletDigest)throws Exception{
        try(var f=Files.list(root.resolve("entities"))){
            for(Path entity:f.sorted().toList()){
                String[] parts=entity.getFileName().toString().split("\\.");
                must(parts.length==4&&parts[0].equals("r")&&parts[3].equals("mca"),"Region name");
                regionPass(root,entity,Integer.parseInt(parts[1]),Integer.parseInt(parts[2]));
            }
        }
        must(count==108&&chunksRead>=2&&pieces+flowerTiles==tokens.size()&&mapIds.size()==108+pieces+flowerTiles&&seen.size()==108+pieces+flowerTiles,"Item count");
        must(shipRead.equals(boat.keySet())&&Collections.disjoint(shipRead,seen),"Ship count");
        must(ironRead.equals(iron.keySet())&&Collections.disjoint(ironRead,seen)&&Collections.disjoint(ironRead,shipRead),"Iron count");
        must(moonRead.equals(moons.keySet())&&Collections.disjoint(moonRead,seen)&&Collections.disjoint(ironRead,moonRead)&&Collections.disjoint(moonRead,shipRead),"Stone count");
        must(rotRead.equals(rotunda.keySet())&&Collections.disjoint(rotRead,seen)&&Collections.disjoint(rotRead,moonRead)&&Collections.disjoint(rotRead,shipRead)&&Collections.disjoint(rotRead,ironRead),"Rotunda count");
        if(!rotunda.isEmpty()){
            String wall=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(detailMap));
            must(flowerTiles==15&&wall.equals(paperDigest),"Stone panel bytes");
            say.println("PASS Rotunda displays="+rotRead.size()+" corners="+(rotRead.size()*8)+" maps=15 paper="+wall);
        }
        must(columnRead.equals(columns.keySet())&&Collections.disjoint(columnRead,seen)&&Collections.disjoint(columnRead,moonRead)&&Collections.disjoint(columnRead,shipRead)&&Collections.disjoint(columnRead,ironRead)&&Collections.disjoint(columnRead,rotRead),"Column count");
        must(bambooRead.equals(bamboo.keySet())&&Collections.disjoint(bambooRead,seen)&&Collections.disjoint(bambooRead,moonRead)&&Collections.disjoint(bambooRead,shipRead)&&Collections.disjoint(bambooRead,ironRead)&&Collections.disjoint(bambooRead,rotRead)&&Collections.disjoint(bambooRead,columnRead),"Bamboo count");
        must(zodiacRead.equals(zodiac.keySet())&&Collections.disjoint(zodiacRead,seen)&&Collections.disjoint(zodiacRead,moonRead)&&Collections.disjoint(zodiacRead,shipRead)&&Collections.disjoint(zodiacRead,ironRead)&&Collections.disjoint(zodiacRead,rotRead)&&Collections.disjoint(zodiacRead,columnRead)&&Collections.disjoint(zodiacRead,bambooRead),"Zodiac count");
        must(lionRead.equals(lions.keySet())&&Collections.disjoint(lionRead,seen)&&Collections.disjoint(lionRead,wenRead)&&Collections.disjoint(lionRead,ironRead)&&Collections.disjoint(lionRead,moonRead)&&Collections.disjoint(lionRead,shipRead)&&Collections.disjoint(lionRead,rotRead)&&Collections.disjoint(lionRead,columnRead)&&Collections.disjoint(lionRead,bambooRead)&&Collections.disjoint(lionRead,zodiacRead)&&Collections.disjoint(lionRead,featherRead),"Missing lion part");
        must(jetRead.equals(jets.keySet())&&Collections.disjoint(jetRead,seen),"Missing fountain");
        for(Set<UUID> set:List.of(lionRead,moonRead,ironRead,wenRead,shipRead,rotRead,columnRead,bambooRead,zodiacRead,featherRead))must(Collections.disjoint(jetRead,set),"Fountain display conflict");
        if(!jets.isEmpty())say.println("PASS Xieqiqu displays="+jetRead.size()+" corners="+(jetRead.size()*8));
        must(spireRead.equals(spires.keySet())&&Collections.disjoint(spireRead,seen),"Missing fountain tower pieces");
        for(Set<UUID> set:List.of(lionRead,moonRead,ironRead,wenRead,shipRead,rotRead,columnRead,bambooRead,zodiacRead,featherRead,jetRead,huntRead))must(Collections.disjoint(spireRead,set),"Tower UUID reuse");
        if(!spires.isEmpty())say.println("PASS Spires displays="+spireRead.size()+" corners="+(spireRead.size()*8));
        must(cascadeRead.equals(cascades.keySet())&&Collections.disjoint(cascadeRead,seen),"Missing cascade pieces");
        for(Set<UUID> set:List.of(lionRead,moonRead,ironRead,wenRead,shipRead,rotRead,columnRead,bambooRead,zodiacRead,featherRead,jetRead,huntRead,spireRead))must(Collections.disjoint(cascadeRead,set),"Cascade UUID reuse");
        if(!cascades.isEmpty())say.println("PASS Cascade displays="+cascadeRead.size()+" corners="+(cascadeRead.size()*8));
        must(urnRead.equals(urns.keySet())&&Collections.disjoint(urnRead,seen),"Missing urn pieces");
        for(Set<UUID> set:List.of(lionRead,moonRead,ironRead,wenRead,shipRead,rotRead,columnRead,bambooRead,zodiacRead,featherRead,jetRead,huntRead,spireRead,cascadeRead,throneRead))must(Collections.disjoint(urnRead,set),"Urn UUID reuse");
        if(!urns.isEmpty())say.println("PASS Urn displays="+urnRead.size()+" corners="+(urnRead.size()*8));
        must(obeliskRead.equals(obelisks.keySet())&&Collections.disjoint(obeliskRead,seen),"Missing obelisk pieces");
        for(Set<UUID> set:List.of(lionRead,moonRead,ironRead,wenRead,shipRead,rotRead,columnRead,bambooRead,zodiacRead,featherRead,jetRead,huntRead,spireRead,cascadeRead,throneRead,urnRead))must(Collections.disjoint(obeliskRead,set),"Obelisk UUID reuse");
        if(!obelisks.isEmpty())say.println("PASS Obelisk displays="+obeliskRead.size()+" corners="+(obeliskRead.size()*8));
        must(petalsRead.equals(petals.keySet())&&fishRead.equals(fish.keySet())&&Collections.disjoint(petalsRead,fishRead),"Pool count");
        for(Set<UUID> set:List.of(seen,baroqueRead,lionRead,moonRead,ironRead,wenRead,shipRead,rotRead,columnRead,bambooRead,zodiacRead,featherRead,jetRead,huntRead,spireRead,cascadeRead,throneRead,urnRead,obeliskRead))must(Collections.disjoint(set,petalsRead)&&Collections.disjoint(set,fishRead),"Pool UUID");
        if(!petals.isEmpty())say.println("PASS Pond petals="+petalsRead.size()+" corners="+petalsRead.size()*8+" fish="+fishRead.size()+" variants="+fish.values().stream().map(v->v[1]).distinct().count());
        must(baroqueRead.equals(baroques.keySet())&&Collections.disjoint(baroqueRead,seen),"Missing baroque pieces");
        for(Set<UUID> set:List.of(lionRead,moonRead,ironRead,wenRead,shipRead,rotRead,columnRead,bambooRead,zodiacRead,featherRead,jetRead,huntRead,spireRead,cascadeRead,throneRead,urnRead,obeliskRead))must(Collections.disjoint(baroqueRead,set),"Baroque UUID reuse");
        if(!baroques.isEmpty())say.println("PASS Baroque displays="+baroqueRead.size()+" corners="+(baroqueRead.size()*8));
        must(throneRead.equals(thrones.keySet())&&Collections.disjoint(throneRead,seen),"Missing throne pieces");
        for(Set<UUID> set:List.of(lionRead,moonRead,ironRead,wenRead,shipRead,rotRead,columnRead,bambooRead,zodiacRead,featherRead,jetRead,huntRead,spireRead,cascadeRead))must(Collections.disjoint(throneRead,set),"Screen UUID reuse");
        if(!thrones.isEmpty())say.println("PASS Screen displays="+throneRead.size()+" corners="+(throneRead.size()*8));
        must(huntRead.equals(hunts.keySet())&&Collections.disjoint(huntRead,seen),"Missing hunting group");
        for(Set<UUID> set:List.of(lionRead,moonRead,ironRead,wenRead,shipRead,rotRead,columnRead,bambooRead,zodiacRead,featherRead,jetRead))must(Collections.disjoint(huntRead,set),"Dashuifa display conflict");
        if(!hunts.isEmpty())say.println("PASS Dashuifa displays="+huntRead.size()+" corners="+(huntRead.size()*8));
        if(!lions.isEmpty())say.println("PASS Gate lions displays="+lionRead.size()+" corners="+(lionRead.size()*8));
        must(wenRead.equals(wen.keySet())&&Collections.disjoint(wenRead,seen)&&Collections.disjoint(wenRead,featherRead)&&Collections.disjoint(wenRead,zodiacRead)&&Collections.disjoint(wenRead,ironRead)&&Collections.disjoint(wenRead,moonRead)&&Collections.disjoint(wenRead,rotRead)&&Collections.disjoint(wenRead,bambooRead)&&Collections.disjoint(wenRead,columnRead)&&Collections.disjoint(wenRead,shipRead),"Missing shelf part");
        if(!wen.isEmpty())say.println("PASS Wenyuan displays="+wenRead.size()+" corners="+(wenRead.size()*8));
        must(featherRead.equals(feather.keySet())&&Collections.disjoint(featherRead,seen)&&Collections.disjoint(featherRead,zodiacRead)&&Collections.disjoint(featherRead,ironRead),"Missing fan part");
        if(!feather.isEmpty())say.println("PASS Feather displays="+featherRead.size()+" corners="+(featherRead.size()*8));
        if(!zodiac.isEmpty())say.println("PASS Zodiac displays="+zodiacRead.size()+" corners="+(zodiacRead.size()*8)+" figures=12");
        if(!bamboo.isEmpty())say.println("PASS Bamboo displays="+bambooRead.size()+" corners="+(bambooRead.size()*8));
        if(!columns.isEmpty())say.println("PASS Anyou columns displays="+columns.size()+" corners="+(columns.size()*8)+" sites=4");
        if(!moons.isEmpty())say.println("PASS Stone towers displays="+moons.size()+" corners="+(moons.size()*8)+" sites=3");
        if(!iron.isEmpty())say.println("PASS Iron doors displays="+iron.size()+" corners="+(iron.size()*8)+" hinges=2");
        if(!boat.isEmpty())say.println("PASS Canopy displays="+boat.size()+" corners="+(boat.size()*8)+" anchor=2744,66,1381.5");
        if(Arrays.stream(guardians).sum()>0){
            for(int g:guardians)must(g==12,"Guardian tiles");
            say.println("PASS Tanfei "+Arrays.toString(guardians));
        }
        if(firstShrine<Integer.MAX_VALUE){
            must(firstShrine==firstGuard+48,"Combined map sequence");
            for(int i=0;i<12;i++)must(shrines[i]==new int[]{42,15,12}[i/4],"Incomplete tower niche");
            say.println("PASS Fahui "+Arrays.toString(shrines));
        }
        if(scrollFirst<Integer.MAX_VALUE){
            must(flowerCount==0||flowerCount==6,"Incomplete painting");
            if(flowerCount==6)say.println("PASS Cuijiao east=6 rows=2 columns=3 facing=west");
            int bookTiles=0;
            if(firstBooks<Integer.MAX_VALUE){
                must(firstBooks==firstShrine+276+flowerCount,"Library page order");
                for(int p:huizhi){must(p==15,"Shelf panels");bookTiles+=p;}
                say.println("PASS Bookcase 32 racks 480 tiles 360 west 60 north 60 south");
            }
            int pictureTiles=Arrays.stream(hillside).sum();
            if(firstHillside<Integer.MAX_VALUE){
                must(firstHillside==firstBooks+480&&Arrays.equals(hillside,new int[]{88,20,28}),"Incomplete perspective");
                say.println("PASS Hillside 3 pictures 136 tiles facing=west 88 20 28");
            }else must(pictureTiles==0,"Orphan partial image");
            int screenCount=stela[0]+stela[1];
            if(firstStela<Integer.MAX_VALUE){
                must(firstStela==firstHillside+136&&stela[0]==12&&stela[1]==12,"Incomplete Lanting screen");
                System.out.println("PASS Lanting screen 12 12 "+firstStela);
            }else must(screenCount==0,"Orphaned reverse of Lanting");
            must(scrollFirst==firstShrine+276+flowerCount+bookTiles+pictureTiles+screenCount&&scrollCount==45&&swaps==900,"Plate pages");
            say.println("PASS Scroll rack="+scrollCount+" leaves=20 slotReads="+swaps);
        }
        for(int f=2;f<6;f++)must(directions[f]>0,"Missing facing "+f);
        String glyphs=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(letters));
        must(glyphs.equals(tabletDigest),"Lost pixels "+glyphs);
        say.println("PASS Inscription Java=1.20.1 regions="+regionsRead+" chunks="+chunksRead+" uniqueUUID="+seen.size()+" plaques="+panels.size()+" tiles="+pieces+" bearings="+Arrays.toString(directions)+" rawColorsSha256="+glyphs);
        String digest=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(mural));
        must(digest.equals(expected),"Pixels "+digest);
        say.println("PASS ItemFrame Java=1.20.1 chunks=2 uniqueUUID=108 frames="+count+" validMaps="+count+" direction=east image=2304x768 rawColorsSha256="+digest);
    }
    public static void main(String[] args){
        try{
            boot();
            Path source=Path.of(args[0]);
            Path detail=Path.of(args[3]).resolveSibling("boat-lattice.tsv");
            if(Files.exists(detail)){
                for(String row:Files.readAllLines(detail)){
                    String[] parts=row.trim().split(" ");
                    must(parts.length==26&&boat.put(UUID.fromString(parts[0]),parts)==null,"Bad proof");
                }
                must(boat.size()>=250,"Incomplete detail");
            }
            Path gate=Path.of(args[3]).resolveSibling("gate-lattice.tsv");
            if(Files.exists(gate)){
                for(String row:Files.readAllLines(gate)){
                    String[] parts=row.trim().split(" ");
                    must(parts.length==30&&iron.put(UUID.fromString(parts[0]),parts)==null,"Bad iron proof");
                }
                must(iron.size()==934,"Incomplete gate");
            }
            Path foils=Path.of(args[3]).resolveSibling("feather-lattice.tsv");
            if(Files.exists(foils)){
                for(String row:Files.readAllLines(foils)){
                    String[] parts=row.trim().split(" ");
                    must(parts.length==30&&feather.put(UUID.fromString(parts[0]),parts)==null,"Bad fan record");
                }
                must(feather.size()==314,"Incomplete fan");
            }
            Path basin=Path.of(args[3]).resolveSibling("fountain-lattice.tsv");
            if(Files.exists(basin)){
                for(String row:Files.readAllLines(basin)){
                    String[] parts=row.trim().split(" ");
                    must(parts.length==30&&jets.put(UUID.fromString(parts[0]),parts)==null,"Bad basin entry");
                }
                must(jets.size()==9213,"Incomplete basins");
            }
            Path sp=Path.of(args[3]).resolveSibling("spires-lattice.tsv");
            if(Files.exists(sp)){
                for(String row:Files.readAllLines(sp)){
                    String[] parts=row.trim().split(" ");
                    must(parts.length==30&&spires.put(UUID.fromString(parts[0]),parts)==null,"Bad spire entry");
                }
                must(spires.size()==8242,"Incomplete fountain towers");
            }
            Path ca=Path.of(args[3]).resolveSibling("cascade-lattice.tsv");
            if(Files.exists(ca)){
                for(String row:Files.readAllLines(ca)){
                    String[] parts=row.trim().split(" ");
                    must(parts.length==30&&cascades.put(UUID.fromString(parts[0]),parts)==null,"Bad cascade entry");
                }
                must(cascades.size()==7954,"Incomplete cascades");
            }
            Path urnFile=Path.of(args[3]).resolveSibling("urn-lattice.tsv");
            if(Files.exists(urnFile)){
                for(String row:Files.readAllLines(urnFile)){
                    String[] parts=row.trim().split(" ");
                    must(parts.length==30&&urns.put(UUID.fromString(parts[0]),parts)==null,"Bad urn entry");
                }
                must(urns.size()==9778,"Incomplete urns");
            }
            Path obeliskFile=Path.of(args[3]).resolveSibling("obelisk-lattice.tsv");
            if(Files.exists(obeliskFile)){
                for(String row:Files.readAllLines(obeliskFile)){
                    String[] parts=row.trim().split(" ");
                    must(parts.length==30&&obelisks.put(UUID.fromString(parts[0]),parts)==null,"Bad obelisk entry");
                }
                must(obelisks.size()==9422,"Incomplete obelisks");
            }
            Path flowersFile=Path.of(args[3]).resolveSibling("petals-lattice.tsv");
            Path fishFile=Path.of(args[3]).resolveSibling("schools-lattice.tsv");
            if(Files.exists(flowersFile)||Files.exists(fishFile)){
                for(String row:Files.readAllLines(flowersFile)){
                    String[] parts=row.trim().split(" ");
                    must(parts.length==30&&petals.put(UUID.fromString(parts[0]),parts)==null,"Bad petal entry");
                }
                for(String row:Files.readAllLines(fishFile)){
                    String[] parts=row.trim().split(" ");
                    must(parts.length==10&&fish.put(UUID.fromString(parts[0]),parts)==null,"Bad pond entry");
                }
                must(petals.size()==1680&&fish.size()==32,"Incomplete pond");
            }
            Path baroqueFile=Path.of(args[3]).resolveSibling("baroque-lattice.tsv");
            if(Files.exists(baroqueFile)){
                for(String row:Files.readAllLines(baroqueFile)){
                    String[] parts=row.trim().split(" ");
                    must(parts.length==30&&baroques.put(UUID.fromString(parts[0]),parts)==null,"Bad baroque entry");
                }
                must(baroques.size()==9862,"Incomplete baroques");
            }
            Path throneFile=Path.of(args[3]).resolveSibling("screen-lattice.tsv");
            if(Files.exists(throneFile)){
                for(String row:Files.readAllLines(throneFile)){
                    String[] parts=row.trim().split(" ");
                    must(parts.length==30&&thrones.put(UUID.fromString(parts[0]),parts)==null,"Bad throne entry");
                }
                must(thrones.size()==13353,"Incomplete thrones");
            }
            Path hunt=Path.of(args[3]).resolveSibling("hunt-lattice.tsv");
            if(Files.exists(hunt)){
                for(String row:Files.readAllLines(hunt)){
                    String[] parts=row.trim().split(" ");
                    must(parts.length==30&&hunts.put(UUID.fromString(parts[0]),parts)==null,"Bad hunt entry");
                }
                must(hunts.size()==8298,"Incomplete hunts");
            }
            Path pair=Path.of(args[3]).resolveSibling("lion-lattice.tsv");
            if(Files.exists(pair)){
                for(String row:Files.readAllLines(pair)){
                    String[] parts=row.trim().split(" ");
                    must(parts.length==30&&lions.put(UUID.fromString(parts[0]),parts)==null,"Bad lion record");
                }
                must(lions.size()==7355,"Incomplete gate lions");
            }
            Path stacks=Path.of(args[3]).resolveSibling("wen-lattice.tsv");
            if(Files.exists(stacks)){
                for(String row:Files.readAllLines(stacks)){
                    String[] parts=row.trim().split(" ");
                    must(parts.length==30&&wen.put(UUID.fromString(parts[0]),parts)==null,"Bad shelf record");
                }
                must(wen.size()==9441,"Incomplete shelf");
            }
            Path bronzes=Path.of(args[3]).resolveSibling("zodiac-lattice.tsv");
            if(Files.exists(bronzes)){
                for(String row:Files.readAllLines(bronzes)){
                    String[] parts=row.trim().split(" ");
                    must(parts.length==30&&zodiac.put(UUID.fromString(parts[0]),parts)==null,"Bad zodiac record");
                }
                must(zodiac.size()==5467,"Incomplete zodiac pieces");
            }
            Path screens=Path.of(args[3]).resolveSibling("bamboo-lattice.tsv");
            if(Files.exists(screens)){
                for(String row:Files.readAllLines(screens)){
                    String[] parts=row.trim().split(" ");
                    must(parts.length==30&&bamboo.put(UUID.fromString(parts[0]),parts)==null,"Bad fretwork row");
                }
                must(bamboo.size()>1500,"Incomplete bamboo");
            }
            Path columnFile=Path.of(args[3]).resolveSibling("pillar-lattice.tsv");
            if(Files.exists(columnFile)){
                for(String row:Files.readAllLines(columnFile)){
                    String[] parts=row.trim().split(" ");
                    must(parts.length==30&&columns.put(UUID.fromString(parts[0]),parts)==null,"Bad pillar proof");
                }
                must(columns.size()==4540,"Incomplete pillars");
            }
            Path moonFile=Path.of(args[3]).resolveSibling("moon-lattice.tsv");
            if(Files.exists(moonFile)){
                for(String row:Files.readAllLines(moonFile)){
                    String[] parts=row.trim().split(" ");
                    must(parts.length==30&&moons.put(UUID.fromString(parts[0]),parts)==null,"Bad stone proof");
                }
                must(moons.size()==1062,"Incomplete towers");
            }
            int next=246;
            for(String line:Files.readAllLines(Path.of(args[3]))){
                int[] values=Arrays.stream(line.split(" ")).mapToInt(Integer::parseInt).toArray();
                must(values.length==6 && values[0]==next++ && tokens.put(values[0],values)==null,"Duplicate map");
            }
            Path roofFile=Path.of(args[3]).resolveSibling("rotunda-lattice.tsv");
            if(Files.exists(roofFile)){
                for(String row:Files.readAllLines(roofFile)){
                    String[] parts=row.trim().split(" ");
                    must(parts.length==30&&rotunda.put(UUID.fromString(parts[0]),parts)==null,"Bad rotunda proof");
                }
                must(rotunda.size()==1086,"Incomplete pavilion");
                String[] art=Files.readString(roofFile.resolveSibling("flower-proof.tsv")).trim().split(" ");
                flowerFirst=Integer.parseInt(art[0]);
                paperDigest=art[2];
                must(flowerFirst==next+80+855+3&&Integer.parseInt(art[1])==15,"Panel indices");
                detailMap=new byte[15*16384];
                for(int j=0;j<15;j++){
                    int n=flowerFirst+j;
                    must(tokens.put(n,new int[]{n,3498+j%5,72-j/5,486,3,-55})==null,"Panel slot");
                }
            }
            for(int[] v:tokens.values()){
                if(v[5]==-2)firstGuard=Math.min(firstGuard,v[0]);
                if(v[5]==-18)scrollFirst=Math.min(scrollFirst,v[0]);
                if(v[5]==-20)firstBooks=Math.min(firstBooks,v[0]);
                if(v[5]==-56)firstStela=Math.min(firstStela,v[0]);
                if(v[5]==-52)firstHillside=Math.min(firstHillside,v[0]);
                if(v[5]==-6)firstShrine=Math.min(firstShrine,v[0]);
            }
            letters=new byte[(next-246)*16384];
            if(args.length==5)try(FileSystem fs=FileSystems.newFileSystem(source,Map.of())){
                run(fs.getPath("/",args[4]),args[1],args[2]);
            }else run(source,args[1],args[2]);
            System.exit(0);
        }catch(Throwable ex){ex.printStackTrace(say);System.exit(1);}
    }
}
