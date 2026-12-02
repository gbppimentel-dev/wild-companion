// SPDX-License-Identifier: GPL-3.0-or-later
// Home now contains the original full-map UI. Keep original action/helper code
// immutable: only its presentation page identity is adapted for map operations.
#pragma once
#include <optional>
#include <dlfcn.h>
namespace wild {
using TextGetter=decltype(EdenDsmodHostApi{}.get_text);
inline thread_local TextGetter underlying_page_text{};
inline const char* home_map_text(void* data,const char* key){
 const char* value=underlying_page_text?underlying_page_text(data,key):nullptr;
 return key&&!std::strcmp(key,"__page")&&value&&!std::strcmp(value,"ready")?"map":value;
}
struct MapPageScope {
 EdenDsmodHostApi& api;TextGetter saved,previous;
 MapPageScope(EdenDsmodHostApi& h,bool enabled):api(h),saved(h.get_text),previous(underlying_page_text){
  if(enabled&&saved!=home_map_text){underlying_page_text=saved;api.get_text=home_map_text;}
 }
 ~MapPageScope(){api.get_text=saved;underlying_page_text=previous;}
};
inline bool is_home(const EdenDsmodHostApi& h){const char* p=h.get_text?h.get_text(h.userdata,"__page"):nullptr;return p&&!std::strcmp(p,"ready");}
inline bool map_operation(const char* name){return name&&(!std::strncmp(name,"map_",4)||!std::strncmp(name,"warp_",5));}
inline bool map_pending(const State& s){return s.bridge.pending_map||s.bridge.pending_warp||s.map_tap_deferred||s.map_marker_deferred||s.map_delete_deferred;}
struct HomeMapMemory {
 botw::MapUi ui;int palette,selected;uint32_t epoch;
 explicit HomeMapMemory(const State& s):ui(s.map_ui),palette(s.map_palette),selected(s.map_selected),epoch(s.bridge.epoch){}
 void restore(State& s){if(s.bridge.epoch==epoch&&s.context==botw::UiContext::World){s.map_ui=std::move(ui);s.map_palette=palette;s.map_selected=selected;}}
};
// Read the same measured presented-frame counter as Peanuts' own overlay. This
// counts generated images; do not multiply game FPS or label SF latches as LSFG.
inline int presented_fps(bool& generated){
 using Read=int(*)(float*,int);
 static Read read=[]()->Read{
#ifdef __ANDROID__
  if(void* symbol=dlsym(RTLD_DEFAULT,"nxhost_fps"))return reinterpret_cast<Read>(symbol);
  for(const char* lib:{"libnxhost.so","libnxhost_01007EF00011E000.so"})
   if(void* handle=dlopen(lib,RTLD_NOW|RTLD_NOLOAD)){
    if(void* symbol=dlsym(handle,"nxhost_fps"))return reinterpret_cast<Read>(symbol);
    dlclose(handle);
   }
#endif
  return nullptr;
 }();
 float rates[5]{};generated=false;
 if(!read||!read(rates,5)||!std::isfinite(rates[1])||rates[1]<=0||rates[1]>240)return -1;
 generated=rates[3]==1||rates[3]==2;return int(std::lround(rates[1]));
}
inline void publish_home_map(State& s,const EdenDsmodHostApi& h,const botw::MapPosition& display){
 if(!is_home(h))return;
 const auto now=std::chrono::steady_clock::now();
 const bool active=s.cards.active==0&&s.touch_kind==botw::QuickKind::None&&!s.held_picker_open;
 const bool allowed=active&&s.states.valid&&!s.state_latch.dim&&s.states.menu_screen.empty()&&s.context==botw::UiContext::World&&s.map.valid&&s.map.main_field&&s.bridge.healthy;
 const auto position=display.valid?display:s.position;
 s.map_ui.publish(h,active,allowed,s.bridge.epoch,position,s.landmarks,s.saved_icons,800.f,1200.f,&s.specials);
 if(!allowed)return;
 // Resolve through the unchanged TravelUi/warp guards on the actual inspected
 // record; never substitute the smoothed display position for an action input.
 s.travel.resolve(h,"map",s.map_ui,s.trackers,s.landmarks,s.states.shrine,s.states.shrine_number,now);
 s.travel.publish(h,true,false,false,s.bridge.healthy&&s.bridge.warp_supported,now);
 const auto view=botw::map_view_rect(h,"FullHyrule");botw::MapViewCull cull{};
 if(view.valid){const float dx=float(view.w/view.ppw*.75),dy=float(view.h/view.ppw*.75);
  cull.minx=float(view.cx)-dx;cull.maxx=float(view.cx)+dx;cull.miny=float(view.cy)-dy;cull.maxy=float(view.cy)+dy;cull.valid=true;}
 const auto* bounds=cull.valid?&cull:nullptr;
 std::array<char,80> tile{};
 for(unsigned i=0;i<120;++i)h.publish_text(h.userdata,botw::Key("botw.map.tile.",3u)(".",i,""),botw::map_tile_name(s.map,i,3u,tile));
 botw::publish_map_stamps(h,s.saved_icons,true,bounds);
 botw::publish_map_places(h,s.places,true,nullptr,bounds);
 botw::publish_map_moving(h,s.moving,true,nullptr);
 botw::publish_map_koroks(h,s.koroks,s.map_ui.korok_filter(),true,nullptr,bounds);
 botw::publish_map_special(h,s.specials,true);
 botw::publish_map_labels(h,s.labels,true,bounds);
 botw::publish_map_page_overlay(h,"botw.map.overlay",botw::map_page_overlay(h,"FullHyrule",position,s.quest_markers));
 bool scope=false;{MapPageScope map(s.bridge.host,true);scope=s.bridge.map_scope()&&s.bridge.map_supported;}
 h.publish_i64(h.userdata,"botw.map.edit.available",scope&&!s.bridge.pending);
 h.publish_i64(h.userdata,"botw.map.edit.selected",scope&&s.map_selected>=0&&!s.bridge.pending);
 h.publish_i64(h.userdata,"botw.map.edit.tool",s.map_palette);
 std::string hint="Pinch to zoom · Drag to pan";
 if(s.map_selected>=0)hint=std::string("Selected ")+map_marker_name(s.map_selected_marker.kind);
 else if(s.map_palette>=0&&s.map_palette<14)hint=std::string("Tap map to place ")+map_tools[s.map_palette];
 h.publish_text(h.userdata,"botw.map.edit.hint",hint.c_str());
 for(int i=0;i<14;++i)h.publish_i64(h.userdata,botw::Key("botw.map.edit.armed.",unsigned(i)).c_str(),scope&&s.map_palette==i);
 for(unsigned i=0;i<200;++i){const auto& icon=s.saved_icons.icons[i];
  if(!s.saved_icons.valid||!((icon.kind>=27&&icon.kind<=35)||(icon.kind>=37&&icon.kind<=41))||(bounds&&!botw::WithinMapView(icon.xyz[0],icon.xyz[2],*bounds)))continue;
  botw::Key key("botw.map.edit.record.",i);h.publish_i64(h.userdata,key(".kind"),icon.kind);
  if(h.publish_f64){h.publish_f64(h.userdata,key(".x"),icon.xyz[0]);h.publish_f64(h.userdata,key(".y"),-icon.xyz[2]);}
 }
}
} // namespace wild
