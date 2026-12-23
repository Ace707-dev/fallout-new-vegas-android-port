// No Vulkan device required. Exercise the actual key and equality implementation.
#include <vulkan/vulkan.h>
#include <cstring>
#include <vector>
#include <array>
#include <algorithm>
#include <cassert>
#include <cstdio>
#include "meshoptimizer.h"
struct Layout {
    struct Binding {VkDescriptorType type;} bindings[3];
    unsigned bindingCount()const{return 3;}
    Binding binding(unsigned i)const{return bindings[i];}
    VkDescriptorSetLayout descriptorSetLayout()const{return (VkDescriptorSetLayout)1;}
};
union Data {
    VkDescriptorBufferInfo buffer;
    VkDescriptorImageInfo image;
    VkBufferView texelBuffer;
};
struct Tester {
#include "nv_w_sets.h"
};
unsigned stats[2];
void Tester::w_note(unsigned n){stats[n]++;}
int main(){
    Tester cache;
    Layout layout{{{VK_DESCRIPTOR_TYPE_UNIFORM_BUFFER_DYNAMIC},
                   {VK_DESCRIPTOR_TYPE_COMBINED_IMAGE_SAMPLER},
                   {VK_DESCRIPTOR_TYPE_UNIFORM_TEXEL_BUFFER}}};
    Data d[3]={};
    d[0].buffer={(VkBuffer)1,0,64};
    d[1].image={(VkSampler)1,(VkImageView)1,VK_IMAGE_LAYOUT_GENERAL};
    d[2].texelBuffer=(VkBufferView)1;
    uintptr_t seq=0;
    auto get=[&](){return cache.w_select(&layout,d,[&](){return (VkDescriptorSet)++seq;});};
    cache.w_recording=1;
    auto first=get();assert(first==get());
    d[0].buffer.range=128;assert(first!=get());
    d[1].image.imageLayout=VK_IMAGE_LAYOUT_SHADER_READ_ONLY_OPTIMAL;get();
    d[2].texelBuffer=(VkBufferView)2;auto before=get();
    ++cache.w_recording;assert(before!=get());
    assert(seq==5 && stats[0]==1 && stats[1]==5);
    for(auto& e:cache.w_sets)if(e.set)e.words[0]^=1;
    get();assert(seq==6); // collision with a different stored payload
    using Triangle=std::array<uint16_t,3>;
    std::vector<uint16_t> src,dst;
    for(unsigned i=0;i<128;i++)for(unsigned j=0;j<3;j++)src.push_back((i*37)%128+j);
    dst.resize(src.size());
    meshopt_optimizeVertexCache(dst.data(),src.data(),src.size(),130);
    auto triangles=[](const std::vector<uint16_t>& v){
        std::vector<Triangle> list;
        for(size_t i=0;i<v.size();i+=3)list.push_back({v[i],v[i+1],v[i+2]});
        std::sort(list.begin(),list.end());return list;
    };
    assert(src!=dst && triangles(src)==triangles(dst));
    puts("PASS descriptor reuse, key changes, recording reset, collision, mesh triangles and winding");
}
