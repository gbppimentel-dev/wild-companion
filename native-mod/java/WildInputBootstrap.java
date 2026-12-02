// Fixed-purpose passive-input bootstrap, using the user's existing AYN firmware service.
import android.os.IBinder;
import android.os.Parcel;
public final class WildInputBootstrap {
 public static void main(String[] args)throws Exception {
  if(args.length!=0)throw new IllegalArgumentException();
  IBinder binder=(IBinder)Class.forName("android.os.ServiceManager").getMethod("getService",String.class).invoke(null,"PServerBinder");
  if(binder==null)return;
  Parcel data=Parcel.obtain(),reply=Parcel.obtain();
  try{data.writeStringArray(new String[]{"/data/user/0/dev.igawa6.edenduo/files/wild-companion/input-reader >/data/user/0/dev.igawa6.edenduo/files/wild-companion/input.log 2>&1 &","0"});binder.transact(0,data,reply,0);}finally{data.recycle();reply.recycle();}
 }
}
