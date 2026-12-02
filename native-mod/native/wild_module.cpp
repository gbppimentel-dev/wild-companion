// SPDX-License-Identifier: GPL-3.0-or-later
// Presentation-only adapter. The pinned original translation unit, action handlers,
// readers and guest load plans are included verbatim, never edited by this fork.
#define eden_dsmod_get_module wild_original_get_module
#define eden_dsmod_get_extensions wild_original_get_extensions
#include "../../upstream-companions/native/modules/01007EF00011E000.cpp"
#undef eden_dsmod_get_module
#undef eden_dsmod_get_extensions
#include <unordered_map>
#include <unistd.h>
#include <fcntl.h>
#include <sys/stat.h>
#include <spawn.h>
#include <limits>
#include <sys/wait.h>
#include <signal.h>
#include "display_v2.h"
#include "home_map.h"

extern char** environ;
namespace wild {
using Clock=std::chrono::steady_clock;
constexpr const char* Directory="/data/user/0/dev.igawa6.edenduo/files/wild-companion";
constexpr uint32_t InputMagic=0x57494c44;
// Fixed 64-byte seqlock frame; no controller events are grabbed or injected.
struct InputFrame {uint32_t sequence,magic;uint64_t at_ns,buttons;float axes[4];uint32_t available,reserved;uint64_t padding[2];};
static_assert(sizeof(InputFrame)==64);
struct Presentation {
  EdenDsmodHostApi host_copy{}; // PublishReplay retains its source API between samples.
  Clock::time_point last{},next_position{},position_at{},next_watch{},next_save{},next_bootstrap{},next_status{};
  botw::MapPosition display{};v2::MapMotion motion{};
  double played{};
  int input{-1};
  pid_t bootstrap_pid{};
  bool was_playing{};
  double original_us{},presentation_us{};
  uint64_t samples{},position_reads{};
  v2::Vitals vitals{};v2::Trail stamina_trail{};
  Clock::time_point vitals_at{},next_hud{};
  botw::WorldRunes runes{};int shrine_total{};
  int output_fps{-1},present_fps{-1};bool frame_generated{};uint32_t food_stage{},food_result{},food_hook_word{};
};
std::unordered_map<void*,Presentation> sessions;
void install_support(const EdenDsmodHostApi* h) {
#ifdef __ANDROID__
  if(!h->read_romfs)return;
  for(const char* name:{"input.jar","input-reader"}){
    const std::string source=std::string("file:wild/")+name,dest=std::string(Directory)+"/"+name,next=dest+".next";
    const size_t size=h->read_romfs(h->userdata,source.c_str(),0,nullptr,0);
    if(!size||size>(4u<<20))continue;
    std::vector<uint8_t> data(size);if(h->read_romfs(h->userdata,source.c_str(),0,data.data(),size)!=size)continue;
    if(FILE* f=std::fopen(next.c_str(),"wb")){const bool ok=std::fwrite(data.data(),1,size,f)==size;std::fclose(f);if(ok){chmod(next.c_str(),0700);std::rename(next.c_str(),dest.c_str());}else std::remove(next.c_str());}
  }
#else
  (void)h;
#endif
}
pid_t bootstrap() {
#ifdef __ANDROID__
  pid_t child{};char shell[]="/system/bin/sh",dash[]="-c";
  char command[]="CLASSPATH=/data/user/0/dev.igawa6.edenduo/files/wild-companion/input.jar /system/bin/app_process /system/bin WildInputBootstrap >/dev/null 2>&1";
  char* args[]={shell,dash,command,nullptr};
  if(posix_spawn(&child,shell,nullptr,nullptr,args,environ)==0)return child;
#endif
  return 0;
}
void save(const Presentation& p) {
  const std::string next=std::string(Directory)+"/playtime.next",dest=std::string(Directory)+"/playtime.seconds";
  if(FILE* f=std::fopen(next.c_str(),"w")){std::fprintf(f,"%.3f\n",p.played);std::fclose(f);std::rename(next.c_str(),dest.c_str());}
}
void* create_ui(const EdenDsmodHostApi* h,const char* config) {
  void* instance=create(h,config);if(!instance)return nullptr;
  auto& p=sessions[instance];p.last=Clock::now();
  mkdir(Directory,0700);
  install_support(h);
  if(FILE* f=std::fopen((std::string(Directory)+"/playtime.seconds").c_str(),"r")){double v{};if(std::fscanf(f,"%lf",&v)==1&&std::isfinite(v)&&v>=0&&v<1e9)p.played=v;std::fclose(f);}
  // One finite bootstrap, off the emulator thread. It starts only the fixed passive
  // input reader through the same stock AYN firmware service used by the other companions.
  if(FILE* f=std::fopen((std::string(Directory)+"/input.watch").c_str(),"w")){std::fputs("wild-ui-v1\n",f);std::fclose(f);}
  p.bootstrap_pid=bootstrap();p.next_bootstrap=Clock::now()+std::chrono::seconds(10);
  return instance;
}
void destroy_ui(void* instance) {
  if(auto it=sessions.find(instance);it!=sessions.end()){
    save(it->second);if(it->second.input>=0)close(it->second.input);
    // No detached module thread can outlive dlclose. Reap only our bootstrap child.
    if(it->second.bootstrap_pid>0){int status{};const pid_t child=it->second.bootstrap_pid;
      if(waitpid(child,&status,WNOHANG)==0){kill(child,SIGKILL);waitpid(child,&status,0);}}
    sessions.erase(it);
  }
  destroy(instance);
}
void publish_ui(void* instance,const EdenDsmodHostApi* h) {
  auto it=sessions.find(instance);if(it==sessions.end())return;
  auto& p=it->second;auto& s=*static_cast<State*>(instance);const auto now=Clock::now();
  const bool shown=!h->get_i64||h->get_i64(h->userdata,"__aux_present",1)!=0;
  const bool playing=shown&&botw::inventory_context(s.context);
  const double dt=std::chrono::duration<double>(now-p.last).count();
  if(p.was_playing&&playing&&dt>0&&dt<0.5)p.played+=dt;
  p.was_playing=playing;p.last=now;
  // Update the presentation position independently; never mutate State::position or
  // anything used by an action, travel, secondary gear, hold or game-thread helper.
  const bool map_live=s.context==botw::UiContext::World&&s.map.valid&&s.map.main_field&&s.position.valid;
  if(!map_live){p.display={};p.motion.clear();p.next_position={};p.position_at={};}
  else if(now>=p.next_position){
    const auto next=botw::map_position(*h);++p.position_reads;
    if(next.valid){p.motion.observe(next,now);p.position_at=now;}
    p.next_position=now+std::chrono::milliseconds(12);
  }
  if(map_live)p.display=p.motion.sample(now);
  // A torn display-only read may retain its last observation for <=50ms, only
  // while the original world/map gates still pass. No extrapolation or action state.
  if(map_live&&p.display.valid&&now-p.position_at<=std::chrono::milliseconds(50)){
    h->publish_f64(h->userdata,"botw.map.x",p.display.x);
    h->publish_f64(h->userdata,"botw.map.y",p.display.y);
    if(p.display.heading_valid)h->publish_f64(h->userdata,"botw.map.heading",p.display.heading);
    botw::publish_map_view(*h,s.view,true,p.display);
    botw::publish_ready_marks(*h,s.pins,s.quest_markers,p.display,true,0.,now);
    botw::publish_map_page_overlay(*h,"botw.map.overlay",botw::map_page_overlay(*h,"FullHyrule",p.display,s.quest_markers));
  }
  // The original cone is local to the upper-screen minimap's rotating frame.
  // Convert to a world/north-up angle for our fixed map, without changing the
  // game option or the original map-view output used by other native pages.
  const bool cone_ok=map_live&&s.view.valid&&s.view.cone_valid;
  h->publish_i64(h->userdata,"wild.map.cone.valid",cone_ok);
  botw::publish_degrees(*h,"wild.map.cone",cone_ok?botw::turn_degrees(botw::view_cone(s.view)-botw::view_rotation(s.view)):0.);
  for(unsigned i=0;i<5;++i)for(unsigned kind=0;kind<2;++kind){
   const bool visible=map_live&&p.display.valid&&(kind?s.quest_markers.valid&&i<s.quest_markers.count:s.pins.valid&&s.pins.active[i]);
   auto mark=visible?v2::square_mark(p.display,kind?s.quest_markers.positions[i][0]:s.pins.positions[i][0],kind?s.quest_markers.positions[i][2]:s.pins.positions[i][2]):v2::SquareMark{};
   const auto key=std::string("wild.map.")+(kind?"quest.":"pin.")+std::to_string(i);
   h->publish_i64(h->userdata,(key+".visible").c_str(),visible);h->publish_i64(h->userdata,(key+".x").c_str(),mark.x);h->publish_i64(h->userdata,(key+".y").c_str(),mark.y);h->publish_i64(h->userdata,(key+".ring_scale").c_str(),mark.ring);
  }
  // Output snapshots are rebuilt each sample, so text must be republished too.
  std::time_t t=std::time(nullptr);std::tm local{};localtime_r(&t,&local);char clock[32];std::strftime(clock,sizeof clock,"%H:%M:%S",&local);h->publish_text(h->userdata,"wild.clock",clock);
  char hours[32];std::snprintf(hours,sizeof hours,"%.1f h",p.played/3600.);h->publish_text(h->userdata,"wild.played",hours);
  const double fps=h->get_f64?h->get_f64(h->userdata,"@perf.fps",-1):-1;
  h->publish_i64(h->userdata,"wild.fps.valid",std::isfinite(fps)&&fps>=0);
  if(std::isfinite(fps)&&fps>=0)h->publish_i64(h->userdata,"wild.fps",int64_t(std::lround(fps)));
  if(now>=p.next_watch){
    if(FILE* f=std::fopen((std::string(Directory)+"/input.watch").c_str(),"w")){std::fputs("wild-ui-v1\n",f);std::fclose(f);}
    p.next_watch=now+std::chrono::seconds(1);
  }
  if(now>=p.next_save){save(p);p.next_save=now+std::chrono::seconds(30);}
  if(p.input<0)p.input=open((std::string(Directory)+"/input.bin").c_str(),O_RDONLY|O_CLOEXEC|O_NOFOLLOW);
  InputFrame input{},again{};bool valid=false;
  if(p.input>=0&&pread(p.input,&input,sizeof input,0)==sizeof input&&pread(p.input,&again,sizeof again,0)==sizeof again){
    timespec ts{};clock_gettime(CLOCK_MONOTONIC,&ts);const uint64_t ns=uint64_t(ts.tv_sec)*1000000000ull+ts.tv_nsec;
    valid=input.magic==InputMagic&&input.sequence==again.sequence&&!(input.sequence&1)&&input.available==1&&ns>=input.at_ns&&ns-input.at_ns<500000000ull;
  }
  h->publish_i64(h->userdata,"wild.input.available",valid);
  timespec output_clock{};clock_gettime(CLOCK_MONOTONIC,&output_clock);const uint64_t output_now=uint64_t(output_clock.tv_sec)*1000000000ull+output_clock.tv_nsec;
  p.output_fps=valid&&input.reserved>0&&input.padding[0]<=output_now&&output_now-input.padding[0]<1800000000ull?int(std::lround(input.reserved/100.)):-1;
  h->publish_i64(h->userdata,"wild.output.fps",p.output_fps);
  p.present_fps=presented_fps(p.frame_generated);
  h->publish_i64(h->userdata,"wild.present.fps",p.present_fps>=0?p.present_fps:p.output_fps);
  h->publish_text(h->userdata,"wild.fps.caption",p.frame_generated?"FG FPS":"FPS");
  v2::text(*h,"wild.ui.fps",p.output_fps>=0?std::to_string(p.output_fps)+" FPS":"-- FPS","fps");
  std::strftime(clock,sizeof clock,"%I:%M %p",&local);v2::text(*h,"wild.ui.clock",clock,"clock");
  char elapsed[40];std::snprintf(elapsed,sizeof elapsed,"%dh %02dm",int(p.played/3600),int(p.played/60)%60);v2::text(*h,"wild.ui.hours",elapsed,"hours");
  if(s.context==botw::UiContext::World){auto next=v2::vitals(*h);if(next.valid){p.vitals=next;p.vitals_at=now;p.stamina_trail.update(next.stamina/next.maximum*400.f,now);}}
  else if(!botw::inventory_context(s.context)){p.vitals={};p.stamina_trail.initialized=false;}
  const bool hp_valid=p.vitals.valid&&(s.context==botw::UiContext::Menu||now-p.vitals_at<std::chrono::milliseconds(250));
  h->publish_i64(h->userdata,"wild.health.valid",hp_valid);
  h->publish_i64(h->userdata,"wild.stamina.active",hp_valid&&p.vitals.stamina<p.vitals.maximum-.5f);
  const int life=hp_valid?p.vitals.health.life:0,base=hp_valid?p.vitals.health.base_max:0;
  const int heart_count=base/4+(std::max(0,life-base)+3)/4;
  const int currency_y=286+std::max(1,(heart_count+5)/6)*24+6;
  h->publish_i64(h->userdata,"wild.hud.currency_y",currency_y);
  h->publish_i64(h->userdata,"wild.hud.stamina_y",currency_y+40);
  h->publish_i64(h->userdata,"wild.hud.stamina_label_y",currency_y+154);
  const int64_t arrow_count=h->get_i64?h->get_i64(h->userdata,"botw.ready.arrow.count",-1):-1;
  const std::string quantity=arrow_count>=0?std::string("× ")+std::to_string(arrow_count):"—";
  h->publish_text(h->userdata,"wild.arrow.quantity",quantity.c_str());
  for(unsigned i=0;i<60;++i){const std::string key="wild.heart."+std::to_string(i);const int limit=base/4+(std::max(0,life-base)+3)/4;h->publish_i64(h->userdata,(key+".shown").c_str(),hp_valid&&int(i)<limit);h->publish_i64(h->userdata,(key+".fill").c_str(),std::clamp(life-int(i)*4,0,4));h->publish_i64(h->userdata,(key+".gold").c_str(),hp_valid&&int(i)>=base/4);}
  for(unsigned i=0;i<3;++i){const std::string key="wild.stamina."+std::to_string(i);const float units=p.vitals.maximum/400.f;
   h->publish_i64(h->userdata,(key+".shown").c_str(),hp_valid&&p.vitals.maximum>1000.f*i);
   h->publish_i64(h->userdata,(key+".green").c_str(),int(std::lround(std::clamp((p.stamina_trail.current*units-1000.f*i)/1000.f,0.f,1.f)*200)));
   h->publish_i64(h->userdata,(key+".red").c_str(),int(std::lround(std::clamp((p.stamina_trail.trail*units-1000.f*i)/1000.f,0.f,1.f)*200)));
  }
  h->publish_i64(h->userdata,"wild.home.show",s.cards.active==0&&s.touch_kind==botw::QuickKind::None&&!s.held_picker_open);
  publish_home_map(s,*h,p.display);
  h->publish_i64(h->userdata,"wild.pause",s.context==botw::UiContext::Menu||(s.states.valid&&!s.states.menu_screen.empty()&&!s.held_picker_open));
  if(now>=p.next_hud){p.runes=botw::world_runes(*h);auto dlc=botw::tracker_dlc_sample(*h);p.shrine_total=dlc.valid?(dlc.version>=0x300?136:120):0;p.next_hud=now+std::chrono::milliseconds(100);}
  // The native host snapshot is rebuilt, so cached metadata is re-published from
  // the last output table by the original host only for declared values. Refresh
  // small read-only rune/effect fields each sample to avoid transient blank rows.
  const auto shrine_count=h->get_i64?h->get_i64(h->userdata,"botw.ready.shrine_count",-1):-1;
  const std::string progress=(shrine_count>=0?std::to_string(shrine_count):"--")+" / "+(p.shrine_total?std::to_string(p.shrine_total):"--");h->publish_text(h->userdata,"wild.shrines.text",progress.c_str());
  const auto& runes=p.runes;
  for(unsigned i=0;i<8;++i){bool owned=false;if(runes.valid)for(int j=0;j<runes.list.count;++j)owned|=runes.list.ids[size_t(j)]==int(i);const auto key="wild.rune."+std::to_string(i);h->publish_i64(h->userdata,(key+".owned").c_str(),owned);h->publish_i64(h->userdata,(key+".current").c_str(),owned&&runes.current==int(i));h->publish_text(h->userdata,(key+".icon").c_str(),botw::rune_actor(int(i),runes.list.bombs_plus,runes.list.stasis_plus));}
  const char* rune_names[]={"Remote Bomb", "Remote Bomb", "Magnesis", "Stasis", "Cryonis", "Camera", "Master Cycle Zero", "amiibo"};
  std::string rune_name=runes.valid&&runes.current>=0&&runes.current<8?rune_names[runes.current]:"Runes";
  if(runes.valid&&((runes.current<=1&&runes.list.bombs_plus)||(runes.current==3&&runes.list.stasis_plus)))rune_name+=" +";
  h->publish_text(h->userdata,"wild.rune.name",rune_name.c_str());
  for(unsigned i=0;i<7;++i){const auto key="wild.effect."+std::to_string(i);const bool active=s.effects.valid&&i<s.effects.count;h->publish_i64(h->userdata,(key+".shown").c_str(),active);h->publish_i64(h->userdata,(key+".kind").c_str(),active?int(s.effects.rows[i].kind):-1);if(active){const auto& e=s.effects.rows[i];const char* names[]={"Speed up","Attack up","Heat resist","Status effect","Defense up","Shock resist","Cold resist","Flame guard"};char timer[16];botw::format_effect_time(e.seconds,timer);h->publish_text(h->userdata,(key+".time").c_str(),timer);v2::text(*h,key+".text",std::string(names[std::clamp(int(e.kind),0,7)])+" "+std::to_string(e.level)+"  "+timer,"effect");}}
  for(unsigned i=0;i<4;++i){const auto original="botw.ready.champion_slot."+std::to_string(i);const auto owned="botw.ready.champion."+std::to_string(i)+".owned";const auto key="wild.champion."+std::to_string(i)+".state";const char* display=h->get_text?h->get_text(h->userdata,(original+".display").c_str()):nullptr;const auto is_owned=h->get_i64?h->get_i64(h->userdata,owned.c_str(),-1):-1;h->publish_text(h->userdata,key.c_str(),is_owned==0?"Locked":display?display:"--");}
  h->publish_i64(h->userdata,"wild.effects.none",s.effects.valid&&s.effects.count==0);
  for(unsigned i=0;i<2;++i){const botw::Quest* found=nullptr;for(const auto& q:s.quests.entries)if(q.category==(i?2:0)&&q.state==1&&(!found||q.active))found=&q;const auto key="wild.quest."+std::to_string(i)+".name";h->publish_i64(h->userdata,key.c_str(),found?botw::actor_key(found->name):-1);}
  const botw::Quest* main_quest=nullptr;const botw::Quest* tracked_quest=nullptr;
  for(const auto& q:s.quests.entries)if(q.state==1){
    if(q.category==0&&(!main_quest||q.active))main_quest=&q;
    if(q.active)tracked_quest=&q;
  }
  for(unsigned i=0;i<2;++i){const auto* q=i?tracked_quest:main_quest;const std::string key=i?"wild.quest.active":"wild.quest.main";
    h->publish_i64(h->userdata,(key+".valid").c_str(),q!=nullptr);
    h->publish_i64(h->userdata,(key+".name").c_str(),q?botw::actor_key(q->name):-1);
  }
  h->publish_i64(h->userdata,"wild.spinner",std::chrono::duration_cast<std::chrono::milliseconds>(now.time_since_epoch()).count()/5%360);
  s.bridge.load(416,p.food_stage);s.bridge.load(420,p.food_result);
  if(h->build_id[0]==0x8E&&h->build_id[1]==0x99)botw::read(*h,h->main_base+0xF4109C,p.food_hook_word);
  if(p.bootstrap_pid>0){int status{};if(waitpid(p.bootstrap_pid,&status,WNOHANG)!=0)p.bootstrap_pid=0;}
  if(!valid&&shown&&now>=p.next_bootstrap&&p.bootstrap_pid==0){p.bootstrap_pid=bootstrap();p.next_bootstrap=now+std::chrono::seconds(10);}
  h->publish_i64(h->userdata,"wild.input.lx",1100+int(valid?input.axes[0]*12:0));h->publish_i64(h->userdata,"wild.input.ly",1034+int(valid?input.axes[1]*12:0));
  h->publish_i64(h->userdata,"wild.input.rx",1165+int(valid?input.axes[2]*12:0));h->publish_i64(h->userdata,"wild.input.ry",1034+int(valid?input.axes[3]*12:0));
  const char* names[]={"A","B","X","Y","L","R","ZL","ZR","Minus","Plus","L3","R3","Up","Down","Left","Right","LS","RS"};
  for(unsigned i=0;i<18;++i)h->publish_i64(h->userdata,(std::string("wild.input.")+names[i]).c_str(),valid&&((input.buttons>>i)&1));
  if(now>=p.next_status){
    const auto map_view=botw::map_view_rect(*h,"FullHyrule");
    const int placed=int(std::count_if(s.saved_icons.icons.begin(),s.saved_icons.icons.end(),[](const auto& icon){return icon.kind>=0;}));
    const char* page=h->get_text?h->get_text(h->userdata,"__page"):nullptr;
    const std::string next=std::string(Directory)+"/status.next",dest=std::string(Directory)+"/status.json";
    if(FILE* f=std::fopen(next.c_str(),"w")){
      std::fprintf(f,"{\"uiVersion\":\"0.4.0-ui.1\",\"page\":\"%s\",\"context\":\"%s\",\"gameFps\":%.2f,\"presentedFps\":%d,\"outputFps\":%d,\"trackedSeconds\":%.2f,\"input\":%s,\"buttons\":%llu,\"actionSupport\":%s,\"samples\":%llu,\"positionReads\":%llu,\"x\":%.6f,\"y\":%.6f,\"originalUs\":%.1f,\"presentationUs\":%.1f,\"mapPopup\":%d,\"mapSelected\":%d,\"mapEditSelected\":%d,\"mapTool\":%d,\"mapCx\":%.3f,\"mapCy\":%.3f,\"mapScale\":%.6f,\"mapSavedCount\":%d,\"health\":%d,\"baseHealth\":%d,\"foodStage\":%u,\"foodResult\":%u,\"foodHook\":%u,\"eatStatus\":\"%s\"}\n",page?page:"",botw::context_text(s.context),std::isfinite(fps)?fps:-1,p.present_fps,p.output_fps,p.played,valid?"true":"false",static_cast<unsigned long long>(valid?input.buttons:0),s.bridge.healthy?"true":"false",static_cast<unsigned long long>(p.samples),static_cast<unsigned long long>(p.position_reads),p.display.x,p.display.y,p.original_us,p.presentation_us,s.map_ui.popup,s.map_ui.selected,s.map_selected,s.map_palette,map_view.cx,map_view.cy,map_view.ppw,placed,life,base,p.food_stage,p.food_result,p.food_hook_word,s.bridge.status?s.bridge.status:"");
      std::fclose(f);std::rename(next.c_str(),dest.c_str());
    }
    p.next_status=now+std::chrono::seconds(1);
  }
}
// User-requested companion policy: never opt into native HUD suppression.
// All remaining original hidden-tick cleanup is retained exactly; game actions
// still see the real aux-present state through their unchanged host/bridge.
void tick_ui(void* instance,const EdenDsmodHostApi* h){
  auto& s=*static_cast<State*>(instance);
  s.bridge.sync_native_hud(false);
  if(!h->get_i64 || h->get_i64(h->userdata,"__aux_present",0)==0){
    s.quick={};s.recent_deferred=false;s.quest_deferred=false;s.bridge.cancel();
  }
}
void sample_ui(void* instance,const EdenDsmodHostApi* h){
  auto session=sessions.find(instance);if(session==sessions.end()){sample(instance,h);return;}
  auto& state=*static_cast<State*>(instance);const bool home=is_home(*h),map_work=home&&map_pending(state);
  // The original Ready publication closes its old separate map UI. Preserve
  // that presentation state only in the merged Home surface and same epoch.
  std::optional<HomeMapMemory> map_ui;
  if(home&&!map_work)map_ui.emplace(state);
  auto& scoped=session->second.host_copy;scoped=*h;
  const auto before=Clock::now();{MapPageScope scope(scoped,map_work);sample(instance,&scoped);}
  state.bridge.host=*h;
  if(map_ui)map_ui->restore(state);
  const auto after=Clock::now();
  try{auto it=sessions.find(instance);if(it!=sessions.end()){it->second.original_us=std::chrono::duration<double,std::micro>(after-before).count();++it->second.samples;}
    publish_ui(instance,h);if(it!=sessions.end())it->second.presentation_us=std::chrono::duration<double,std::micro>(Clock::now()-after).count();
  }catch(...){/* UI must not unwind into Eden. */}
}
const EdenDsmodModuleApi ui_api=[] {auto a=api;a.name="Wild Companion — original BOTW features, presentation fork";a.create=create_ui;a.destroy=destroy_ui;a.sample=sample_ui;a.tick=tick_ui;return a;}();
EdenDsmodBool action_ui(void* instance,const char* name,int64_t argument){
 if(name&&std::strcmp(name,"wild_home")==0){on_action(instance,"card_close_any",0);on_action(instance,"quick_close",0);return true;}
 if(name&&std::strcmp(name,"wild_rune")==0){
  if(!instance||argument<0||argument>7)return false;auto& state=*static_cast<State*>(instance);
  auto observed=botw::world_runes(state.bridge.host);return state.bridge.request_world_rune(int(argument),observed);
 }
 if(instance&&map_operation(name)){
  auto& state=*static_cast<State*>(instance);MapPageScope scope(state.bridge.host,is_home(state.bridge.host));
  return on_action(instance,name,argument);
 }
 return on_action(instance,name,argument);
}
EdenDsmodBool image_ui(void* instance,const EdenDsmodHostApi* h,const char* key,void* receiver,EdenDsmodImageSink sink){
 if(key&&std::strncmp(key,"module:wildtext/",16)==0){try{return v2::text_image(h,key,receiver,sink);}catch(...){return false;}}
 return load_image(instance,h,key,receiver,sink);
}
const EdenDsmodModuleExtensions ui_extensions=[] {auto e=extensions;e.on_action=action_ui;e.load_image=image_ui;return e;}();
}
extern "C" __attribute__((visibility("default"))) const EdenDsmodModuleApi* eden_dsmod_get_module(uint32_t v,uint64_t hash){return v==EDEN_DSMOD_MODULE_ABI_VERSION&&hash==EDEN_DSMOD_MODULE_ABI_HASH?&wild::ui_api:nullptr;}
extern "C" __attribute__((visibility("default"))) const EdenDsmodModuleExtensions* eden_dsmod_get_extensions(uint32_t v,uint64_t hash){return v==EDEN_DSMOD_EXT_VERSION&&hash==EDEN_DSMOD_EXT_HASH?&wild::ui_extensions:nullptr;}
