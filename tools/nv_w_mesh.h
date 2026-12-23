// Inside DrawIndexedPrimitive under the D3D9 device lock.
// Rebind an independent immutable slice for one draw only. Never edit guest data.
DxvkBufferSlice w_new,w_old;
if((__atomic_load_n(&nv_w_dx_flags,__ATOMIC_RELAXED)&32) &&
   PrimitiveType==D3DPT_TRIANGLELIST && PrimitiveCount>=64 && PrimitiveCount<=65536 &&
   StartIndex==0 && m_state.indices!=nullptr &&
   !m_state.renderStates[D3DRS_ALPHABLENDENABLE] &&
   !m_state.renderStates[D3DRS_ALPHATESTENABLE] &&
   !m_state.renderStates[D3DRS_STENCILENABLE] &&
   m_state.renderStates[D3DRS_ZENABLE]==D3DZB_TRUE &&
   m_state.renderStates[D3DRS_ZWRITEENABLE] &&
   m_state.renderStates[D3DRS_ZFUNC]==D3DCMP_LESS){
    auto* ib=GetCommonBuffer(m_state.indices);
    const auto* desc=ib->Desc();
    if(desc->Format==D3D9Format::INDEX16 && desc->Pool==D3DPOOL_MANAGED &&
       !(desc->Usage&D3DUSAGE_DYNAMIC) && !ib->GetLockCount() &&
       desc->Size==PrimitiveCount*6 && ib->GetMappedSlice().mapPtr){
        if(!ib->w_attempted){
            ib->w_attempted=true;
            try {
                const auto* data=static_cast<const uint16_t*>(ib->GetMappedSlice().mapPtr);
                const unsigned count=PrimitiveCount*3;
                unsigned maxIndex=0;
                for(unsigned i=0;i<count;i++)maxIndex=std::max(maxIndex,unsigned(data[i]));
                if(maxIndex<MinVertexIndex+uint64_t(NumVertices)){
                    DxvkBufferCreateInfo info={};
                    info.size=desc->Size;info.usage=VK_BUFFER_USAGE_INDEX_BUFFER_BIT;
                    info.access=VK_ACCESS_INDEX_READ_BIT;info.stages=VK_PIPELINE_STAGE_VERTEX_INPUT_BIT;
                    DxvkBufferSlice tmp(m_dxvkDevice->createBuffer(info,
                        VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT|VK_MEMORY_PROPERTY_HOST_COHERENT_BIT));
                    if(tmp.mapPtr(0)){
                        meshopt_optimizeVertexCache(static_cast<uint16_t*>(tmp.mapPtr(0)),data,count,maxIndex+1);
                        ib->w_optimized=tmp;
                        nv_w_dx_add(2,1);
                    }
                }
            }catch(...){nv_w_dx_add(4,1);}
        }
        if(ib->w_optimized.defined()){
            w_new=ib->w_optimized;
            w_old=ib->GetBufferSlice<D3D9_COMMON_BUFFER_TYPE_REAL>();
            nv_w_dx_add(3,PrimitiveCount);
        }
    }
}
