// Per-context storage. A set is valid only in its original recording.
struct WSet {
    uint64_t recording = 0;
    VkDescriptorSetLayout layout = VK_NULL_HANDLE;
    VkDescriptorSet set = VK_NULL_HANDLE;
    std::vector<uint64_t> words;
};
std::vector<WSet> w_sets;
uint64_t w_recording = 0;

template<typename Layout,typename Descriptors,typename Allocate>
VkDescriptorSet w_select(const Layout* layout,const Descriptors& descriptors,Allocate allocate){
    constexpr unsigned limit=64;
    const auto n=layout->bindingCount();
    const auto handle=layout->descriptorSetLayout();
    if(!n || n>limit || !w_recording)return allocate();
    uint64_t words[limit*4];
    uint64_t hash=(uintptr_t)handle;
    for(unsigned i=0;i<n;i++){
        const auto type=layout->binding(i).type;
        const auto& d=descriptors[i];
        auto* p=words+4*i;
        p[0]=type;p[1]=p[2]=p[3]=0;
        switch(type){
            case VK_DESCRIPTOR_TYPE_SAMPLER:
                p[1]=(uintptr_t)d.image.sampler;break;
            case VK_DESCRIPTOR_TYPE_COMBINED_IMAGE_SAMPLER:
                p[1]=(uintptr_t)d.image.sampler;
                [[fallthrough]];
            case VK_DESCRIPTOR_TYPE_SAMPLED_IMAGE:
            case VK_DESCRIPTOR_TYPE_STORAGE_IMAGE:
                p[2]=(uintptr_t)d.image.imageView;p[3]=d.image.imageLayout;break;
            case VK_DESCRIPTOR_TYPE_STORAGE_TEXEL_BUFFER:
            case VK_DESCRIPTOR_TYPE_UNIFORM_TEXEL_BUFFER:
                p[1]=(uintptr_t)d.texelBuffer;break;
            case VK_DESCRIPTOR_TYPE_UNIFORM_BUFFER_DYNAMIC:
            case VK_DESCRIPTOR_TYPE_STORAGE_BUFFER:
            case VK_DESCRIPTOR_TYPE_UNIFORM_BUFFER:
                p[1]=(uintptr_t)d.buffer.buffer;p[2]=d.buffer.offset;p[3]=d.buffer.range;break;
            default:return allocate();
        }
        for(unsigned j=0;j<4;j++) hash=(hash^p[j])*0x9e3779b185ebca87ULL;
    }
    if(w_sets.empty())w_sets.resize(4096);
    auto& e=w_sets[(hash^(hash>>32))&4095];
    if(e.recording==w_recording && e.layout==handle && e.set &&
       e.words.size()==4*n && !std::memcmp(e.words.data(),words,n*4*sizeof(uint64_t))){
        w_note(0);
        return e.set;
    }
    w_note(1);
    auto set=allocate();
    e.words.assign(words,words+n*4);
    e.layout=handle;e.recording=w_recording;e.set=set;
    return set;
}
static void w_note(unsigned);
