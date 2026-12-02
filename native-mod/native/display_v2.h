// SPDX-License-Identifier: GPL-3.0-or-later
// Read-only HUD data and bitmap typography, separate from the original game handlers.
#pragma once
#include <mutex>
#include <vector>
#include <deque>
#include <string>
#include <algorithm>
#include <cstring>
#include <cmath>
namespace wild::v2 {
struct Glyph {uint32_t cp,x,y,w,h,advance;};
struct Font {uint32_t width{},height{},line{};std::vector<Glyph> glyphs;std::vector<uint8_t> pixels;};
inline std::mutex font_mutex;
inline Font font;
inline bool load_font(const EdenDsmodHostApi* h){
 if(!font.pixels.empty())return true;
 if(!h->read_romfs)return false;
 const char* key="file:wild/typeface.raw";size_t n=h->read_romfs(h->userdata,key,0,nullptr,0);
 if(n<20||n>(8u<<20))return false;
 std::vector<uint8_t> b(n);if(h->read_romfs(h->userdata,key,0,b.data(),n)!=n)return false;
 uint32_t header[5]{};std::memcpy(header,b.data(),20);
 if(header[0]!=0x32544657||header[1]>2048||header[2]>2048||header[3]>256||header[4]>128)return false;
 size_t skip=20+header[3]*sizeof(Glyph),bytes=size_t(header[1])*header[2]*4;
 if(skip+bytes!=n)return false;
 Font next;next.width=header[1];next.height=header[2];next.line=header[4];next.glyphs.resize(header[3]);std::memcpy(next.glyphs.data(),b.data()+20,next.glyphs.size()*sizeof(Glyph));next.pixels.assign(b.begin()+skip,b.end());
 for(const auto& g:next.glyphs)if(g.x+g.w>next.width||g.y+g.h>next.height||g.advance>128)return false;
 font=std::move(next);return true;
}
inline EdenDsmodBool text_image(const EdenDsmodHostApi* h,const char* key,void* receiver,EdenDsmodImageSink sink){
 constexpr const char* prefix="module:wildtext/";if(!key||std::strncmp(key,prefix,16)!=0||!sink)return false;
 std::string value=key+16;auto split=value.find('/');if(split==std::string::npos)return false;
 std::string style=value.substr(0,split),text=value.substr(split+1);if(text.size()>180)return false;
 unsigned width=200,height=40;float scale=.68f;
 if(style=="fps"){width=116;height=40;scale=.84f;}
 else if(style=="clock"){width=126;height=40;scale=.80f;}
 else if(style=="hours"){width=126;height=40;scale=.65f;}
 else if(style=="small"){width=150;height=26;scale=.53f;}
 else if(style=="effect"){width=210;height=28;scale=.55f;}
 else if(style=="wide"){width=460;height=36;scale=.72f;}
 std::lock_guard<std::mutex> lock(font_mutex);if(!load_font(h))return false;
 std::vector<uint8_t> rgba(width*height*4,0);int pen=0;int ybase=std::max(0,(int(height)-int(font.line*scale))/2);
 for(unsigned char c:text){const Glyph* g=nullptr;for(const auto& candidate:font.glyphs)if(candidate.cp==c){g=&candidate;break;}if(!g)continue;
  const int gw=int(std::round(g->w*scale)),gh=int(std::round(g->h*scale));
  for(int y=0;y<gh&&ybase+y<int(height);++y)for(int x=0;x<gw&&pen+x<int(width);++x){const unsigned sx=std::min(g->w-1,unsigned(x/scale)),sy=std::min(g->h-1,unsigned(y/scale));const size_t from=((g->y+sy)*font.width+g->x+sx)*4,to=((ybase+y)*width+pen+x)*4;rgba[to]=rgba[to+1]=rgba[to+2]=255;rgba[to+3]=std::max(rgba[to+3],font.pixels[from+3]);}
  pen+=int(std::round(g->advance*scale));if(pen>=int(width))break;
 }
 sink(receiver,width,height,rgba.data(),rgba.size());return true;
}
inline void text(const EdenDsmodHostApi& h,const std::string& bind,const std::string& value,const char* style="small"){
 const std::string src=std::string("module:wildtext/")+style+"/"+value;h.publish_text(h.userdata,bind.c_str(),src.c_str());
}
struct Vitals {bool valid{};botw::PlayerHealth health{};float stamina{},maximum{};uint64_t player{};};
inline Vitals vitals(const EdenDsmodHostApi& h){
 if(!botw::ready_supported(h))return {};
 botw::UiSample ui{},after{};if(!botw::ui_sample(h,ui)||!botw::hud_context(ui))return {};
 uint64_t info{},vt{},player{},vt2{};float current{},maximum{},actor_max{};
 if(!botw::read(h,h.main_base+botw::inventory_offsets(h)->player_info_root,info)||info<0x10000||info%8||
    !botw::read(h,info,vt)||vt!=h.main_base+botw::inventory_offsets(h)->player_info_vtable||
    !botw::read(h,info+0x60,player)||player<0x10000||player%8||!botw::read(h,player,vt2)||vt2!=h.main_base+botw::inventory_offsets(h)->player_vtable)return {};
 auto hp=botw::player_health(h,info,player);if(!hp.valid)return {};
 if(!botw::read(h,info+0xA4,current)||!botw::read(h,info+0xA8,maximum)||!botw::read(h,player+0x186C,actor_max)||
    !std::isfinite(current)||!std::isfinite(maximum)||maximum<1000||maximum>3000||maximum!=actor_max||current<0||current>maximum||
    !botw::ui_sample(h,after)||after!=ui)return {};
 return {true,hp,current,maximum,player};
}
// One source interval of display interpolation. No extrapolation and no values
// from this timeline are passed to a game action. Teleports/session exits reset it.
struct SquareMark {int x{},y{},ring{};};
inline SquareMark square_mark(const botw::MapPosition& p,float x,float z){
 double dx=(x-p.x)*650./900.,dy=(z+p.y)*650./900.;const double edge=270.;
 const double divisor=std::max({1.,std::abs(dx)/edge,std::abs(dy)/edge});dx/=divisor;dy/=divisor;
 const double budget=std::max(0.,325.-std::max(std::abs(dx),std::abs(dy)));
 return {int(std::lround(349+dx)),int(std::lround(667+dy)),int(std::min(1000.,budget/(86*.65)*1000))};
}
struct MapMotion {
 struct Point {std::chrono::steady_clock::time_point at;botw::MapPosition value;};
 std::deque<Point> points;float interval=16.7f;
 void clear(){points.clear();interval=16.7f;}
 void observe(const botw::MapPosition& value,std::chrono::steady_clock::time_point now){
  if(!value.valid)return;
  if(!points.empty()){
   auto& old=points.back();float distance=std::hypot(value.x-old.value.x,value.y-old.value.y);
   if(distance>80||now-old.at>std::chrono::milliseconds(100)){clear();}
   else if(distance<.00001f&&value.heading_valid==old.value.heading_valid&&(!value.heading_valid||value.heading==old.value.heading))return;
   else{float gap=std::chrono::duration<float,std::milli>(now-old.at).count();if(gap>=8&&gap<=50)interval=std::clamp(gap,12.f,34.f);}
  }
  points.push_back({now,value});while(points.size()>6)points.pop_front();
 }
 botw::MapPosition sample(std::chrono::steady_clock::time_point now)const{
  if(points.empty())return {};
  const auto target=now-std::chrono::microseconds(int(interval*1000));
  if(target<=points.front().at)return points.front().value;
  for(size_t i=1;i<points.size();++i)if(target<=points[i].at){
   const auto& a=points[i-1];const auto& b=points[i];float t=std::clamp(std::chrono::duration<float>(target-a.at).count()/std::chrono::duration<float>(b.at-a.at).count(),0.f,1.f);auto result=b.value;
   result.x=a.value.x+(b.value.x-a.value.x)*t;result.y=a.value.y+(b.value.y-a.value.y)*t;
   if(a.value.heading_valid&&b.value.heading_valid)result.heading=a.value.heading+std::remainder(b.value.heading-a.value.heading,360.f)*t;
   return result;
  }
  return points.back().value;
 }
};
struct Trail {
 float current=400,trail=400;bool initialized{};
 std::chrono::steady_clock::time_point last{};
 struct Point{std::chrono::steady_clock::time_point at;float value;};std::deque<Point> history;
 void update(float value,std::chrono::steady_clock::time_point now){
  value=std::clamp(value,0.f,400.f);
  if(!initialized||now-last>std::chrono::milliseconds(250)){history.clear();current=trail=value;initialized=true;}
  current=value;history.push_back({now,value});const auto target=now-std::chrono::milliseconds(400);
  while(history.size()>2&&history[1].at<=target)history.pop_front();
  float delayed=history.front().value;
  if(history.size()>1&&target>history.front().at){const auto& a=history[0];const auto& b=history[1];float span=std::chrono::duration<float>(b.at-a.at).count();float t=span>0?std::clamp(std::chrono::duration<float>(target-a.at).count()/span,0.f,1.f):1.f;delayed=a.value+(b.value-a.value)*t;}
  trail=std::max(current,delayed);last=now;
 }
};
}
