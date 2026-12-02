// SPDX-License-Identifier: GPL-3.0-or-later
#include "../native/wild_module.cpp"
#include <cassert>
#include <fstream>
int main(){
 const auto* a=eden_dsmod_get_module(EDEN_DSMOD_MODULE_ABI_VERSION,EDEN_DSMOD_MODULE_ABI_HASH);
 const auto* b=wild_original_get_module(EDEN_DSMOD_MODULE_ABI_VERSION,EDEN_DSMOD_MODULE_ABI_HASH);
 assert(a&&b&&a->title_id==b->title_id&&a->capabilities==b->capabilities);
 assert(a->tick==wild::tick_ui&&a->supports_build==b->supports_build);
 // HUD restoration is a mailbox policy change, never a fake aux-present state.
 // Shown ticks preserve pending original work; real hidden ticks still cancel it.
 struct HudFixture {uint32_t stamp=71;bool visible=true;unsigned writes=0;} hf;
 State state{};state.bridge.ext.userdata=&hf;
 state.bridge.ext.load_u32=[](void* p,uint32_t at,uint32_t* out)->EdenDsmodBool{if(at!=2048)return false;*out=static_cast<HudFixture*>(p)->stamp;return true;};
 state.bridge.ext.store_u32=[](void* p,uint32_t at,uint32_t value)->EdenDsmodBool{auto& f=*static_cast<HudFixture*>(p);if(at==2048){assert(value==0);f.stamp=value;++f.writes;}return true;};
 EdenDsmodHostApi hudhost{};hudhost.userdata=&hf;hudhost.get_i64=[](void* p,const char* key,int64_t fallback)->int64_t{return !std::strcmp(key,"__aux_present")?static_cast<HudFixture*>(p)->visible:fallback;};
 state.recent_deferred=state.quest_deferred=true;a->tick(&state,&hudhost);
 assert(hf.stamp==0&&hf.writes==1&&state.recent_deferred&&state.quest_deferred);
 a->tick(&state,&hudhost);assert(hf.writes==1);
 hf.visible=false;a->tick(&state,&hudhost);assert(!state.recent_deferred&&!state.quest_deferred);
 // North-up cone agrees whether the game's own minimap rotates or is fixed.
 botw::MapView rotating{true,90,true,0},fixed{true,0,true,-90};
 auto north_cone=[](const botw::MapView& v){return botw::turn_degrees(botw::view_cone(v)-botw::view_rotation(v));};
 assert(north_cone(rotating)==90&&north_cone(fixed)==90);
 assert(north_cone(botw::MapView{true,-45,true,0})==315);
 assert(a->supports_build("8E9978D50BDD20B4C8395A106C27FFDE00000000000000000000000000000000"));
 assert(!a->supports_build("0000000000000000000000000000000000000000000000000000000000000000"));
 assert(!eden_dsmod_get_module(0,0));
 const auto* ext=eden_dsmod_get_extensions(EDEN_DSMOD_EXT_VERSION,EDEN_DSMOD_EXT_HASH);
 assert(ext&&ext->on_action==wild::action_ui&&ext->configure==configure&&ext->load_image==wild::image_ui);
 assert(wild_original_get_extensions(EDEN_DSMOD_EXT_VERSION,EDEN_DSMOD_EXT_HASH)->on_action==on_action);
 assert(!wild::action_ui(nullptr,"wild_rune",8));
 // Home's map page alias is confined to original map operations, and never
 // changes the real aux-present gate, inventory/quest identity or normal Home.
 struct PageFixture {const char* page="ready";bool shown=true;} pf;
 EdenDsmodHostApi mh{};mh.userdata=&pf;
 mh.get_text=[](void* p,const char* key)->const char*{return !std::strcmp(key,"__page")?static_cast<PageFixture*>(p)->page:"unchanged";};
 mh.get_i64=[](void* p,const char* key,int64_t fallback)->int64_t{return !std::strcmp(key,"__aux_present")?static_cast<PageFixture*>(p)->shown:fallback;};
 State merged{};merged.bridge.host=mh;
 assert(merged.bridge.scope()&&!merged.bridge.map_scope());
 {wild::MapPageScope scope(merged.bridge.host,true);
  assert(merged.bridge.map_scope()&&merged.bridge.warp_scope()&&!merged.bridge.inventory_scope()&&!merged.bridge.scope());
  assert(!std::strcmp(merged.bridge.host.get_text(&pf,"other"),"unchanged"));
  pf.shown=false;assert(!merged.bridge.map_scope()&&!merged.bridge.warp_scope());pf.shown=true;
 }
 assert(merged.bridge.scope()&&!merged.bridge.map_scope());
 pf.page="inventory";{wild::MapPageScope scope(merged.bridge.host,true);assert(merged.bridge.inventory_scope()&&!merged.bridge.map_scope());}
 pf.page=nullptr;{wild::MapPageScope scope(merged.bridge.host,true);assert(!merged.bridge.map_scope()&&!merged.bridge.warp_scope());}
 assert(wild::map_operation("map_tap")&&wild::map_operation("warp_open_map")&&!wild::map_operation("inventory_eat")&&!wild::map_operation("wild_rune"));
 assert(!wild::map_pending(merged));merged.bridge.pending_map=true;assert(wild::map_pending(merged));merged.bridge.pending_map=false;merged.map_tap_deferred=true;assert(wild::map_pending(merged));
 // Ordinary Ready publication must not disarm a pin/stamp between its selection
 // and the later tap. A new epoch or non-World context must never resurrect it.
 merged.bridge.epoch=7;merged.context=botw::UiContext::World;merged.map_ui.popup=2;merged.map_palette=6;merged.map_selected=9;
 {wild::HomeMapMemory memory(merged);merged.map_ui.close();merged.map_palette=merged.map_selected=-1;memory.restore(merged);assert(merged.map_ui.popup==2&&merged.map_palette==6&&merged.map_selected==9);}
 {wild::HomeMapMemory memory(merged);merged.bridge.epoch=8;merged.map_palette=-1;memory.restore(merged);assert(merged.map_palette==-1);}
 {wild::HomeMapMemory memory(merged);merged.context=botw::UiContext::Unknown;merged.map_ui.close();memory.restore(merged);assert(merged.map_ui.popup==0);}
 // Delayed depletion is display-only; a fresh session resets the trail.
 wild::v2::Trail trail;auto t=wild::Clock::now();trail.update(400,t);trail.update(200,t+std::chrono::milliseconds(16));assert(trail.current==200&&trail.trail==400);trail.update(200,t+std::chrono::milliseconds(216));assert(trail.trail==400);trail.update(200,t+std::chrono::milliseconds(432));assert(trail.trail<400&&trail.trail>=200);trail.update(100,t+std::chrono::seconds(2));assert(trail.trail==100);
 wild::v2::Trail continuous;for(int ms=0;ms<=960;ms+=16)continuous.update(400.f-ms*.3f,t+std::chrono::milliseconds(ms));assert(continuous.trail<300&&continuous.trail>continuous.current); // red follows sustained drain, rather than staying full until release.
 // A module image callback receives the complete module: prefix.
 EdenDsmodHostApi host{};host.read_romfs=[](void*,const char* path,uint64_t offset,void* out,size_t size)->size_t{
  if(std::strcmp(path,"file:wild/typeface.raw"))return 0;std::ifstream f("native-mod/build/package/dualscreen/wild/typeface.raw",std::ios::binary|std::ios::ate);if(!f)return 0;size_t n=size_t(f.tellg());if(!out)return n;if(offset>n)return 0;f.seekg(offset);size=std::min(size,n-size_t(offset));f.read(static_cast<char*>(out),size);return size_t(f.gcount());
 };
 bool rendered=false;assert(wild::image_ui(nullptr,&host,"module:wildtext/fps/60 FPS",&rendered,[](void* p,uint32_t w,uint32_t h,const uint8_t* pixels,size_t size){assert(w==116&&h==40&&size==w*h*4);bool ink=false;for(size_t i=3;i<size;i+=4)ink|=pixels[i]!=0;*static_cast<bool*>(p)=ink;}));assert(rendered);
 // Interpolation stays between observations, wraps headings, never predicts,
 // and resets immediately across a teleport/session boundary.
 wild::v2::MapMotion motion;motion.observe({true,0,0,true,350},t);motion.observe({true,10,0,true,10},t+std::chrono::milliseconds(32));auto mid=motion.sample(t+std::chrono::milliseconds(48));assert(mid.x>4.9&&mid.x<5.1&&std::abs(mid.heading-360)<.1);assert(motion.sample(t+std::chrono::milliseconds(96)).x==10);motion.observe({true,500,0,true,20},t+std::chrono::milliseconds(64));assert(motion.sample(t+std::chrono::milliseconds(64)).x==500);motion.clear();assert(!motion.sample(t).valid);
 auto edge=wild::v2::square_mark({true,0,0,false,0},10000,10000);assert(edge.x==619&&edge.y==937&&edge.ring>=0&&edge.ring<=1000);
 // Raw display precision can resolve movement that the old 3.75-unit display grid lost.
 assert(botw::quantize_display(100.f)==botw::quantize_display(100.3f));
 assert((botw::MapPosition{true,100.f,0,false,0}.x!=botw::MapPosition{true,100.3f,0,false,0}.x));
 std::puts("PASS: original action/configuration/asset callbacks and hidden cleanup retained; native HUD never suppressed; north-up cone conversion and exact build gates verified.");
}
