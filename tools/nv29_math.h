/* Preserve x87 rounding boundaries, stale slots and the guest CRT sqrt path. */
static int nv29_merge(CPU*c,Nv29*t,void (*original)(CPU*)){
#pragma clang fp contract(off)
    if(!nv29_safe(c))return 0;
    unsigned sp=c->r[4],dst=c->r[1],b=M32(sp+4);
    if(!nv29_span(dst,16,sp)||!nv29_span(b,16,sp)||
        (dst!=b && dst<b+16 && b<dst+16))return 0;
    float x[4],y[4],d[3],v[4];
    memcpy(x,MEM+dst,16);memcpy(y,MEM+b,16);
    if(!nv29_finite3(x)||!nv29_finite3(y)||!isfinite(x[3])||!isfinite(y[3])||x[3]<0||y[3]<0)return 0;
    for(int i=0;i<3;i++)d[i]=(float)((double)x[i]-y[i]);
    double yy=(double)d[1]*d[1];
    float len2=(float)(((double)d[0]*d[0]+yy)+(double)d[2]*d[2]);
    float dr=(float)((double)y[3]-x[3]),dr2=(float)((double)dr*dr);
    if(!isfinite(len2)||!isfinite(dr2))return 0;
    const int contains=len2<=dr2;
    const unsigned base=sp-40;
    float eps=MF32(0x11AB3C0u);
    if(!isfinite(eps)||eps<0||MF64(0x1011588u)!=0.5)return 0;
    memcpy(v,x,16);
    if(!t->check){
        M32(sp-36)=c->r[6];M32(base)=c->r[7];memcpy(MEM+base+16,d,12);
        MF32(base+12)=len2;MF32(base+8)=dr;MF32(sp+4)=dr2;
        ST(4)=d[0];ST(5)=yy;
        fpush(c,(double)dr2);fpush(c,(double)len2);fcompare(c,ST(0),ST(1));
        c->r[0]=(c->r[0]&0xffff0000u)|fstatus(c);ST(1)=ST(0);fpop(c);
    }
    if(contains){
        if(dr>=0)memcpy(v,y,16);
        if(!t->check){
            fpop(c);
            if(dr>=0){
                memcpy(c->r,v,12);ST(7)=y[3];
            }
        }
    }else{
        float dist;
        if(t->check)dist=(float)sqrt((double)len2);
        else{
            c->r[6]=dst;c->r[7]=b;c->r[4]=base-4;
            M32(base-4)=dr>=0?0xA7F494u:0xA7F53Cu;
            f_EC6040(c);
            dist=(float)ST(0);ST(0)=dist;MF32(sp+4)=dist;
            fpush(c,eps);fcompare(c,ST(0),ST(1));fpop(c);
            c->r[0]=(c->r[0]&0xffff0000u)|fstatus(c);
        }
        if(dist>eps){
            float scale=(float)(((double)dist-dr)/(2.0*(double)dist));
            float change[3];
            for(int i=0;i<3;i++){
                change[i]=(float)((double)d[i]*scale);
                v[i]=(float)((double)y[i]+change[i]);
            }
            if(!t->check){
                MF32(sp+4)=scale;memcpy(MEM+base+28,change,12);
                memcpy(MEM+base+16,v,12);memcpy(c->r,v,12);
                ST(5)=scale;ST(6)=(double)d[1]*scale;ST(7)=(double)y[2]+change[2];
            }
        }
        double radius=((double)dist+y[3]+x[3])*0.5;
        v[3]=(float)radius;
        if(!t->check){ST(0)=radius;fpop(c);}
    }
    if(t->check){
        original(c);nv29_add(t,3,1);
        if(memcmp(MEM+dst,v,16))nv29_fail(t);
    }else{
        if(!contains||dr>=0)memcpy(MEM+dst,v,16);
        c->r[6]=M32(sp-36);c->r[7]=M32(base);c->r[4]=sp+8;t->used=1;
    }
    return 1;
}
static inline unsigned nv29_find(const uint16_t *values,unsigned n){
    unsigned i=0;
    for(;n-i>=8;i+=8){
        uint16x8_t q=vld1q_u16(values+i);
        if(vmaxvq_u16(q)==0xffff){
            uint16_t lanes[8];vst1q_u16(lanes,q);
            for(unsigned j=0;j<8;j++)if(lanes[j]==0xffff)return i+j;
        }
    }
    for(;i<n;i++)if(values[i]==0xffff)return i;
    return UINT32_MAX;
}
static int nv29_pool(CPU*c,Nv29*t,void(*original)(CPU*)){
    if(!nv29_safe(c))return 0;
    unsigned sp=c->r[4],obj=c->r[1];
    // Only Allocate's locked call. The native search never moves the lock boundary.
    if(M32(sp)!=0xAA6ACEu||!nv29_span(obj,80,sp))return 0;
    unsigned n=TL32(obj+76),p=TL32(obj+72);
    if(n>0x100000u || (n&&!nv29_span(p,n*2,sp)))return 0;
    unsigned result=nv29_find((const uint16_t*)(MEM+p),n);
    if(TL32(obj+76)!=n||TL32(obj+72)!=p ||
        (result!=UINT32_MAX && TL16(p+2*result)!=0xffff))return 0;
    unsigned index=result==UINT32_MAX?n:result;
    nv29_add(t,5,result==UINT32_MAX?n:index+1);
    nv29_add(t,6,index/8+(index/8<n/8));
    if(t->check){
        original(c);nv29_add(t,3,1);
        if(c->r[0]!=result||c->r[1]!=(result==UINT32_MAX?obj:p)||c->r[2]!=index||c->r[4]!=sp+4)nv29_fail(t);
        return 1;
    }
    M32(sp-4)=c->r[5];M32(sp-8)=index;M32(sp-12)=obj;
    c->r[0]=result;c->r[1]=result==UINT32_MAX?obj:p;c->r[2]=index;c->r[4]=sp+4;
    t->used=1;return 1;
}
