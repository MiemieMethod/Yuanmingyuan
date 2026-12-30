import java.awt.*;
import java.awt.geom.*;
import java.awt.image.BufferedImage;
import java.nio.file.*;
import java.io.*;
import java.util.Random;
import javax.imageio.ImageIO;

/** Projected house faces for Lake East. Draw in the player's map palette, with the top edge just under the built cornice. */
public class Hillside {
    static final Random seed=new Random(1702);
    static final Color[] p=new Color[248];
    static Graphics2D g;
    static int width,height;
    static final StringBuilder openings=new StringBuilder();
    static double jitter(double k){return (seed.nextDouble()-.5)*k;}
    static Path2D path(double...v){
        Path2D.Double a=new Path2D.Double();
        a.moveTo(v[0],v[1]);for(int i=2;i<v.length;i+=2)a.lineTo(v[i],v[i+1]);return a;
    }
    static void poly(int c,double...v){
        Path2D q=path(v);q.closePath();g.setColor(p[c]);g.fill(q);
    }
    static void line(int c,double w,double...v){
        g.setColor(p[c]);g.setStroke(new BasicStroke((float)w,BasicStroke.CAP_ROUND,BasicStroke.JOIN_ROUND));g.draw(path(v));
    }
    static void burin(int c,double w,double x,double y,double X,double Y,double amt){
        int n=2+(int)(Math.hypot(X-x,Y-y)/38);
        double[] pts=new double[2*(n+1)];
        for(int i=0;i<=n;i++){
            double t=i/(double)n,z=(i==0||i==n)?0:amt;
            pts[2*i]=x+t*(X-x)+jitter(z);
            pts[2*i+1]=y+t*(Y-y)+jitter(z);
        }
        line(c,w,pts);
    }
    static int pick(int...v){return v[seed.nextInt(v.length)];}
    static void soil(int baseline,int level){
        int n=width/8+3;
        double last=baseline;
        for(int k=0;k<28;k++){
            double[] pts=new double[(n+2)*2];double y=last;
            double d=.22+.06*k;
            for(int i=0;i<n;i++){
                double h=i/(double)n;
                y=last+Math.sin(h*7+k*.13)*8+Math.cos(h*16+k*.42)*4+d*4*Math.sin(h*23+k)+jitter(3);
                pts[i*2]=i*8-2;pts[i*2+1]=y;
            }
            pts[n*2]=width+24;pts[n*2+1]=height+24;
            pts[n*2+2]=-24;pts[n*2+3]=height+24;
            if(k%3==0)poly(k<4?8:k<8?11:k<17?pick(11,11,59,11,144):pick(11,46,59),pts);
            if(k%3==0)line(k>0?147:40,2.6,pts);
            for(int j=0;j<width/9;j++){
                int i=seed.nextInt(n-7),x=i*8;
                double v=pts[i*2+1];
                burin(k<6?pick(40,147,144,11):pick(147,243,46,8,11),1.1+jitter(.7),x,v+3,x+14+jitter(20),v+7+jitter(5),1.4);
            }
            last+=Math.max(7,(height-baseline)/20.);
            if(y>height+12)break;
        }
        for(int i=0;i<level;i++){
            int x=seed.nextInt(width+50)-25,y=baseline+15+seed.nextInt(Math.max(10,height-baseline-10));
            int w=5+seed.nextInt(9);
            for(int j=0;j<10;j++){
                double a=j*(Math.PI/10),r=w*(1+jitter(.65));
                double X=x+r*1.5*Math.cos(a),Y=y-.9*r*Math.sin(a);
                line(pick(40,11,147,243),2.0,x,y,(X+x)/2,Y,X,Y+jitter(4));
                line(pick(8,11,144),1.2,x,y,X,Y-1);
            }
        }
    }
    // Segment coordinates are horizontal on the front, with different drop and spacing on the return wall.
    record Plane(double x,double y,double X,double Y,double a,double b){
        double u(double s){return x+s*(X-x);}
        double v(double s,double t){return y+s*(Y-y)+t*(a+s*(b-a));}
        double[] q(double s,double t,double S,double T){return new double[]{u(s),v(s,t),u(S),v(S,t),u(S),v(S,T),u(s),v(s,T)};}
        void panel(int color,double s,double t,double S,double T){poly(color,q(s,t,S,T));}
        void ln(int color,double w,double s,double t,double S,double T){burin(color,w,u(s),v(s,t),u(S),v(S,T),w*.75);}
        void border(int color,double w,double s,double t,double S,double T){
            ln(color,w,s,t,S,t);ln(color,w,S,t,S,T);ln(color,w,S,T,s,T);ln(color,w,s,T,s,t);
        }
    }
    static void light(Plane a,double mid,double w,double y,double h,boolean side,boolean door,int i){
        double l=mid-w/2,r=mid+w/2,k=y+h;
        double s=w*.07,t=.055*h;
        double pen=Math.max(1.7,Math.min(4,h*a.a/32.));
        // Recesses and narrow shutters. The small centre gap reads as a single door at a distance.
        a.panel(144,l-s*.5,y-t*.7,r+s*.5,k+t*.7);
        a.panel(40,l,y,r,k);
        a.panel(side?147:243,l+s*1.2,y+t*1.45,r-s*.35,k-t*.2);
        a.panel(side?241:57,l+s*.95,y+t*1.65,mid-w*.083,k-t);
        a.panel(174,l+s*.22,y,mid+.9*s,y+t*1.9);
        a.panel(107,l,y,l+s,y+h*.96);
        a.panel(176,mid-w*.09,y+.12*h,mid+w*.015,k);
        a.ln(144,pen*.68,mid+.6*s,y+.13*h,mid+.6*s,k-.01*h);
        a.ln(146,pen*.77,l+1.29*s,y+.16*h,l+1.29*s,k-.47*t);
        a.ln(8,pen*.65,r-.5*s,y+.12*h,r-.5*s,k-.18*t);
        for(int j=0;j<10;j++){
            double dx=(r-mid)*j/10.;
            a.ln(j%3==0?174:40,pen*.42,mid+s*.5+dx,y+t*.6,mid+dx-s*.14,k-t*1.3);
        }
        for(int j=0;j<6;j++){
            double z=y+h*(.12+j*.015);
            a.ln(174,pen*.38,l+.4*s,z,mid+2*s,z+.011);
        }
        a.border(174,pen,l,y,r,k);
        a.ln(107,pen*.85,l-s*.36,y-t*.34,r+s*.4,y-t*.34);
        a.ln(40,pen*1.4,l-s*.58,k+t*.3,r+s*.41,k+t*.3);
        a.ln(146,pen*.6,l-.4*s,k-.13*t,r+.5*s,k-.13*t);
        // A narrow bevel or cast line reads better below the eaves than a uniform dark rectangle.
        a.ln(107,pen*.59,l-s*.27,y-t*.15,l-s*.27,k+t*.39);
        a.ln(146,pen*.73,l-s*.75,y-.22*t,l-s*.75,k);
        a.ln(144,pen*.8,l-.17*s,k+.8*t,r+.54*s,k+.8*t);
        a.ln(40,pen*.61,r+.43*s,y-.04*t,r+.43*s,k+.41*t);
        if(door){
            a.panel(107,l+.36*s,y+.62*h,r-.24*s,k-.01*h);
            for(int j=0;j<2;j++){
                double x=l+w*j*.5;
                a.panel(40,x+s*.74,k-.33*h,x+w*.43,k-.04*h);
                a.border(240,pen*.77,x+s*1.18,k-.285*h,x+w*.393,k-.095*h);
            }
            a.ln(9,pen*.74,l+s*1.15,k-.34*h,r-s*.72,k-.34*h);
            for(int q=0;q<3;q++){
                double L=l-s*(1+q*1.7),R=r+s*(1+q*1.7),Y=k+.011+q*.018;
                a.panel(144,L,Y,R,Y+.016);
                a.ln(243,pen,L,Y+.016,R,Y+.016);
                a.ln(146,pen*.77,L,Y,R,Y);
            }
        }
    }
    static void wall(Plane a,int n,int floors,boolean side,int scene){
        int face=side?146:241;
        a.panel(face,0,0,1,1);
        double s=(a.X-a.x);
        double heavy=s>650?6:s>230?3.75:2.6;
        int lines=(int)(a.a/(side?6.4:5.0));
        if(!side){
            for(int k=0;k<lines;k++){
                double t=(k+.5)/lines;
                int shade=t<.075?pick(107,243,40):pick(240,243,243,147,144);
                double cut=.002+Math.abs(jitter(.13));
                a.ln(shade,t<.075?2.7:1.22+jitter(.55),cut,t,1-.004,t+.002);
                if(k%4==1)a.ln(146,1.05,cut+.04,t+.0027,.83+jitter(.19),t+.003);
            }
        } else {
            for(int i=1;i<(int)s/8;i++){
                double u=i*8./s;
                a.ln(pick(9,241,144,241),1.1,u,.003,Math.max(0,u-.013),.95+jitter(.08));
            }
        }
        a.panel(side?240:243,0,.012,1,.073);
        a.panel(40,0,0,1,.022);
        a.ln(174,heavy,0,.02,1,.02);
        a.ln(147,heavy*.85,0,.046,1,.046);
        a.ln(146,heavy*.62,0,.053,1,.053);
        for(int i=0;i<Math.floor(s/10);i++){
            double u=i*10/s;
            a.ln(pick(40,147,107),1.7,u,.021,u+.006,.069);
        }
        for(int i=0;i<floors;i++)for(int k=0;k<n;k++){
            double bias=side?.019:.012,mid=(k+.5)/n;
            if(side)mid+=.067*mid*(1-mid);
            boolean door=!side&&i==floors-1&&k==n/2&&scene<2;
            double left=mid+jitter(.009),ww=(side?.52:.588)/n+jitter(.006);
            double y=.143+i*(.794/floors)+jitter(.009),h=.493/floors;
            if(door)h=.965-y;
            openings.append(scene+" "+(side?1:0)+" "+(floors-i)+" "+(k+1)+" "+(door?1:0)+" "+a.u(left)+" "+a.v(left,y+h*.5)+"\n");
            light(a,left,ww,y,h,side,door,i*n+k);
        }
        a.ln(107,heavy,0,0,0,.99);
        a.ln(40,heavy*.78,1,0,1,.99);
        a.ln(107,heavy*.85,0,.988,1,.992);
    }
    static BufferedImage draw(int part) {
        width=new int[]{1408,512,896}[part];height=new int[]{1024,640,512}[part];
        BufferedImage result=new BufferedImage(width,height,BufferedImage.TYPE_INT_RGB);
        g=result.createGraphics();
        g.setRenderingHint(RenderingHints.KEY_ANTIALIASING,RenderingHints.VALUE_ANTIALIAS_ON);
        g.setColor(p[9]);g.fillRect(0,0,width,height);
        int floors=part==0?3:2,columns=part==1?3:5;
        int mid=new int[]{1046,332,736}[part];
        int high=new int[]{748,448,459}[part];
        int turn=new int[]{81,50,20}[part];
        Plane front=new Plane(1,-6,mid,2,high,high+22);
        Plane returnWall=new Plane(mid,2,width-1,2+turn,high+22,high+41-turn);
        wall(front,columns,floors,false,part);wall(returnWall,part==0?3:part==1?3:1,floors,true,part);
        g.setColor(p[146]);g.fill(path(mid,-3,width+1,-3,width+1,turn+2,mid,2));
        for(int k=mid+5;k<width-2;k+=6){
            burin(241,1.2,k,0,k+1,(k-mid)*(double)turn/(width-mid),1);
        }
        line(174,4,mid,2,width,turn+3);
        line(107,3.4,mid,3,mid+1,high+22);
        soil(high+14,part==0?142:part==1?64:16);
        g.dispose();return result;
    }
    // Select from actual 1.20.1 map pigments. A fixed four-by-four screen mixes warm light on the wall.
    static byte[] ink(BufferedImage image) {
        int[] colors={173,174,107,40,106,176,177,147,243,240,144,241,242,146,8,9,10,11,24,59,46,14,57};
        int[] order={0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5};
        int W=image.getWidth(),H=image.getHeight();
        byte[] out=new byte[W*H];
        for(int y=0;y<H;y++) for(int x=0;x<W;x++){
            int rgb=image.getRGB(x,y),R=(rgb>>16)&255,G=(rgb>>8)&255,B=rgb&255;
            double s=(order[(y&3)*4+(x&3)]-7.5)/8.;
            if(G>110&&R>G+13&&R<240) {
                double f=Math.max(0.,Math.min(1.,(G-105)/45.));
                R+=13*f;G+=22*f;B+=8*f;
            }
            double closest=1e12;
            int v=0;
            for(int j:colors){
                int r=R-p[j].getRed(),g0=G-p[j].getGreen(),b=B-p[j].getBlue();
                double l=.299*r+.587*g0+.114*b;
                double d=(l+s*(G>140?19:5))*(l+s*(G>140?19:5))+.22*(r-g0)*(r-g0)+.17*(g0-b)*(g0-b);
                if(d<closest){v=j;closest=d;}
            }
            out[y*W+x]=(byte)v;
            image.setRGB(x,y,p[v].getRGB());
        }
        return out;
    }
    public static void main(String[]args)throws Exception{
        int i=0;
        for(String line:Files.readAllLines(Path.of(args[0]))){
            String[] t=line.trim().split(",");
            if(Integer.parseInt(t[0])!=i)throw new IllegalStateException();
            p[i++]=new Color(Integer.parseInt(t[1]),Integer.parseInt(t[2]),Integer.parseInt(t[3]));
        }
        Path dir=Path.of(args[1]);Files.createDirectories(dir);
        for(int j=0;j<3;j++){
            if(Files.exists(Path.of("PAUSE")))throw new InterruptedException();
            BufferedImage art=draw(j);
            Files.write(dir.resolve("plate"+j+".bin"),ink(art));
            Path target=dir.resolve("plate"+j+".png");
            ImageIO.write(art,"PNG",target.toFile());
            System.out.println(target+" "+art.getWidth()+" "+art.getHeight());
        }
        Files.writeString(dir.resolve("openings.txt"),openings);
    }
}
