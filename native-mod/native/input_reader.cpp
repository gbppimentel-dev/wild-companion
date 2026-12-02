// SPDX-License-Identifier: GPL-3.0-or-later
// Passive EVIOCGKEY/EVIOCGABS observer. O_RDONLY only. No EVIOCGRAB, event reads,
// writes, injection, game memory, ROMs, network, or gameplay configuration.
#include <linux/input.h>
#include <sys/ioctl.h>
#include <sys/file.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <fcntl.h>
#include <unistd.h>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <ctime>
#include <cmath>
#include <string>
#include <thread>
#include <atomic>
#include <deque>
#include <sstream>
#include <algorithm>
constexpr const char* Dir="/data/user/0/dev.igawa6.edenduo/files/wild-companion/";
struct Frame {uint32_t sequence,magic;uint64_t at_ns,buttons;float axes[4];uint32_t available,reserved;uint64_t padding[2];};
static_assert(sizeof(Frame)==64);
std::atomic<bool> running{true};
std::atomic<uint32_t> output_rate{};
std::atomic<uint64_t> output_at{};
uint64_t now_ns(){timespec t{};clock_gettime(CLOCK_MONOTONIC,&t);return uint64_t(t.tv_sec)*1000000000ull+t.tv_nsec;}
std::string command_output(const std::string& command){std::string result;if(FILE* pipe=popen(command.c_str(),"r")){char line[2048];while(fgets(line,sizeof line,pipe)&&result.size()<131072)result+=line;pclose(pipe);}return result;}
std::string shell_quote(const std::string& value){std::string q="'";for(char c:value)q+=c=='\''?"'\\''":std::string(1,c);return q+"'";}
void output_worker(){
 std::string layer;std::deque<uint64_t> history;uint64_t last{};
 while(running){
  if(layer.empty()){
   std::istringstream list(command_output("/system/bin/timeout 1 /system/bin/dumpsys SurfaceFlinger --list"));std::string name;
   while(std::getline(list,name))if(name.find("SurfaceView[dev.igawa6.edenduo/")==0&&name.find("(BLAST)")!=std::string::npos){layer=name;break;}
  }
  const uint64_t now=now_ns();
  if(!layer.empty()){
   std::istringstream lines(command_output("/system/bin/timeout 1 /system/bin/dumpsys SurfaceFlinger --latency "+shell_quote(layer)));std::string line;std::getline(lines,line);
   while(std::getline(lines,line)){std::istringstream row(line);uint64_t a{},b{},c{};if(row>>a>>b>>c&&b>last&&b<=now&&now-b<2000000000ull){history.push_back(b);last=b;}}
   while(!history.empty()&&now-history.front()>1500000000ull)history.pop_front();
   if(history.size()>=6&&now>=history.back()&&now-history.back()<700000000ull&&history.back()>history.front()){
    double fps=double(history.size()-1)*1e9/double(history.back()-history.front());
    if(fps>0&&fps<=240){output_rate=uint32_t(std::lround(fps*100));output_at=now;}
   }else{output_rate=0;if(history.empty())layer.clear();}
  }
  for(int i=0;i<5&&running;++i)usleep(100000);
 }
}
int main(){
 int lock=open((std::string(Dir)+"input.lock").c_str(),O_CREAT|O_RDWR|O_CLOEXEC|O_NOFOLLOW,0600);if(lock<0||flock(lock,LOCK_EX|LOCK_NB))return 0;
 int input=-1;for(int i=0;i<32;++i){auto path="/dev/input/event"+std::to_string(i);int fd=open(path.c_str(),O_RDONLY|O_NONBLOCK|O_CLOEXEC);if(fd<0)continue;char name[128]{};if(ioctl(fd,EVIOCGNAME(sizeof name),name)>=0&&(strstr(name,"Odin Controller")||strstr(name,"AYN Controller"))){input=fd;break;}close(fd);}
 if(input<0)return 1;
 struct stat owner{};if(stat(Dir,&owner))return 1;
 int fd=open((std::string(Dir)+"input.bin").c_str(),O_CREAT|O_RDWR|O_CLOEXEC|O_NOFOLLOW,0600);if(fd<0||ftruncate(fd,sizeof(Frame)))return 1;fchown(fd,owner.st_uid,owner.st_gid);fchmod(fd,0600);
 auto* frame=static_cast<Frame*>(mmap(nullptr,sizeof(Frame),PROT_READ|PROT_WRITE,MAP_SHARED,fd,0));if(frame==MAP_FAILED)return 1;
 std::thread telemetry(output_worker);
 const int codes[]={BTN_SOUTH,BTN_EAST,BTN_NORTH,BTN_WEST,BTN_TL,BTN_TR,BTN_TL2,BTN_TR2,BTN_SELECT,BTN_START,BTN_THUMBL,BTN_THUMBR,BTN_DPAD_UP,BTN_DPAD_DOWN,BTN_DPAD_LEFT,BTN_DPAD_RIGHT};
 const int axes[]={ABS_X,ABS_Y,ABS_Z,ABS_RZ};uint32_t seq=0;
 for(;;){
  struct stat watch{};if(stat((std::string(Dir)+"input.watch").c_str(),&watch)||time(nullptr)-watch.st_mtime>5)break;
  unsigned long keys[(KEY_MAX+sizeof(long)*8)/(sizeof(long)*8)]{};bool good=ioctl(input,EVIOCGKEY(sizeof keys),keys)>=0;Frame next{};next.magic=0x57494c44;next.available=good;
  for(unsigned i=0;i<16;++i)if((keys[codes[i]/(8*sizeof(long))]>>(codes[i]%(8*sizeof(long))))&1)next.buttons|=uint64_t(1)<<i;
  for(unsigned i=0;i<4;++i){input_absinfo a{};if(ioctl(input,EVIOCGABS(axes[i]),&a)>=0&&a.maximum>a.minimum){next.axes[i]=2.f*(a.value-a.minimum)/float(a.maximum-a.minimum)-1.f;if(std::abs(next.axes[i])<0.08f)next.axes[i]=0;}}
  input_absinfo a{};if(ioctl(input,EVIOCGABS(ABS_HAT0X),&a)>=0){if(a.value<0)next.buttons|=1ull<<14;if(a.value>0)next.buttons|=1ull<<15;}
  if(ioctl(input,EVIOCGABS(ABS_HAT0Y),&a)>=0){if(a.value<0)next.buttons|=1ull<<12;if(a.value>0)next.buttons|=1ull<<13;}
  if(ioctl(input,EVIOCGABS(ABS_BRAKE),&a)>=0&&a.value>2000)next.buttons|=1ull<<6;
  if(ioctl(input,EVIOCGABS(ABS_GAS),&a)>=0&&a.value>2000)next.buttons|=1ull<<7;
  if(std::hypot(next.axes[0],next.axes[1])>.15f)next.buttons|=1ull<<16;
  if(std::hypot(next.axes[2],next.axes[3])>.15f)next.buttons|=1ull<<17;
  timespec ts{};clock_gettime(CLOCK_MONOTONIC,&ts);next.at_ns=uint64_t(ts.tv_sec)*1000000000ull+ts.tv_nsec;
  next.reserved=output_rate.load();next.padding[0]=output_at.load();
  __atomic_store_n(&frame->sequence,++seq,__ATOMIC_RELEASE);next.sequence=seq;std::memcpy(reinterpret_cast<char*>(frame)+4,reinterpret_cast<char*>(&next)+4,sizeof(Frame)-4);__atomic_store_n(&frame->sequence,++seq,__ATOMIC_RELEASE);
  usleep(8000);
 }
 running=false;telemetry.join();__atomic_store_n(&frame->available,0u,__ATOMIC_RELEASE);munmap(frame,sizeof(Frame));close(fd);close(input);return 0;
}
