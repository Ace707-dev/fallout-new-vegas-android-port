/* Called after the original prologue and before the virtual OnVisible call.
 * No writes to guest memory until the whole simple loop has succeeded. */
static unsigned v_stats[5],v_disabled;
static _Thread_local unsigned v_sequence;
static _Thread_local CPU v_reference;
static _Thread_local unsigned v_mask;
static int v_span(unsigned a,unsigned len,unsigned sp){
    return a>=65536 && !(a&3) && a<=UINT32_MAX-len &&
           (a+len<=sp-96 || a>=sp+28);
}
int nv_v_loop(CPU *c){
    unsigned sp=c->r[4],base=c->r[5],mask=c->r[1];
    if(__atomic_load_n(&v_disabled,__ATOMIC_ACQUIRE) ||
       __atomic_load_n(&u_disabled,__ATOMIC_ACQUIRE) ||
       sp<65632 || sp>UINT32_MAX-28 || (sp&3) || !v_span(base,144,sp) ||
       c->df || c->top>7 || v_checking)goto fallback;
    unsigned obj=M32(sp+24);
    if(!v_span(obj,36,sp) || (obj<base+144 && obj+36>base))goto fallback;
    unsigned counts[3]={0},i,b=0,side=0,bit=1,edx=c->r[2],saved=mask;
    float dist=0;double radius=0;
    for(i=0;i<6;i++,bit<<=1){
        if(!(mask&bit))continue;
        unsigned current=TL32(obj+32);
        if((b && b!=current) || !v_span(current,16,sp) ||
           (current<base+144 && current+16>base))goto fallback;
        b=current;
        if(!u_classify(c,b,base+44+16*i,&dist,&radius) || radius<=0)goto fallback;
        side=dist<=-radius?2:dist>=radius;
        counts[side]++;
        edx=b;
        if(side==2)break;
        if(side==1){edx=~bit;mask&=edx;}
    }
    if(TL32(base+140)!=saved || (b && TL32(obj+32)!=b))goto fallback;
    unsigned seq=v_sequence++,sample=seq<32 || !(seq&1023);
    CPU *out=c;
    if(sample){out=&v_reference;memcpy(out,c,sizeof *out);}
    if(b){
        out->r[1]=b;
        u_finish(out,dist,radius);
        out->r[4]=sp;
        out->r[2]=edx;
    }
    out->r[3]=base+44+16*i;
    out->r[6]=bit;
    out->r[7]=i;
    if(sample){
        v_mask=mask;v_checking=1;
        return 0;
    }
    if(mask!=saved)TS32(base+140,mask);
    for(unsigned k=0;k<3;k++)if(counts[k])
        __atomic_fetch_add(&u_cases[k],counts[k],__ATOMIC_RELAXED);
    u_inc(v_stats);
    __atomic_fetch_add(v_stats+1,counts[0]+counts[1]+counts[2],__ATOMIC_RELAXED);
    return 1;
fallback:
    u_inc(v_stats+3);
    return 0;
}
void nv_v_verify(CPU *c){
    if(!v_checking)return;
    v_checking=0;u_inc(v_stats+2);
    if(TL32(c->r[5]+140)!=v_mask || memcmp(c,&v_reference,sizeof *c)){
        u_inc(v_stats+4);
        __atomic_store_n(&v_disabled,1,__ATOMIC_RELEASE);
    }
}
void nv_v_take(unsigned *v){
    for(unsigned i=0;i<5;i++)v[i]=__atomic_exchange_n(v_stats+i,0,__ATOMIC_RELAXED);
    v[5]=__atomic_load_n(&v_disabled,__ATOMIC_ACQUIRE);
}
