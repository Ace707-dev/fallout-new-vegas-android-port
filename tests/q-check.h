#include <stdlib.h>
#include <assert.h>
#include <stdio.h>
#define NV_Q_TEXTURE
#define NV_Q_LIGHT
#include "nv_q.h"
uint8_t *MEM;
int nv_q_enabled=1;
_Thread_local unsigned nv_q_stats[7];
int main(void) {
    MEM=calloc(1,0x1400000); assert(MEM);
    unsigned sp=0x80000,base=0x50000,obj=0x60000;
    M32(obj+16)=base;
    for(unsigned n=0;n<50000;n++) {
        CPU a={0},b;
        for (int k=0;k<8;k++) a.r[k]=rand();
        a.r[4]=sp; a.r[1]=obj; b=a;
        unsigned i=rand()%6,j=rand()%6,idx=rand()%5;
        M16(0x126f92e)=i; M16(0x126f930)=j;
        M32(sp+4)=idx;
        M32(0x126f0b0+idx*8)=rand();
        M32(0x126f0b4+idx*8)=rand();
        unsigned char initial[192],expected[192];
        for(int k=0;k<192;k++) initial[k]=rand();
        if(n%3) initial[0xb0+i]=initial[0xb0+j]=0;
        memcpy(MEM+base,initial,192);
        q_original_texture(&a);
        memcpy(expected,MEM+base,192);
        memcpy(MEM+base,initial,192);
        f_E7DE90(&b);
        assert(!memcmp(a.r,b.r,sizeof a.r) && !memcmp(expected,MEM+base,192));
        unsigned offset=n%2?11:19, k=offset+n%8,dst=0x11fa0c0+16*k;
        M32(sp)=k;
        for(int z=1;z<=4;z++) M32(sp+4*z)=rand()^((unsigned)rand()<<16);
        a.r[4]=sp-4;
        f_4E20C0(&a);
        memcpy(expected,MEM+dst,16);
        memset(MEM+dst,0,16);
        unsigned u=0,v=0,w=0;
        int q=q_light(sp,offset,&u,&v,&w);
        if(q==2){
            b.r[4]=sp-4;
            f_4E20C0(&b);
            u=b.r[0];v=b.r[1];w=b.r[2];
            q_light_check(sp,u,v,w);
        } else assert(q==1);
        assert(a.r[0]==u && a.r[1]==v && a.r[2]==w && a.r[4]==sp);
        assert(!memcmp(expected,MEM+dst,16));
    }
    assert(!nv_q_stats[4] && nv_q_stats[0] && nv_q_stats[1] && nv_q_stats[5]);
    printf("PASS Q texture=%u light=%u checks=%u/%u fallback=%u\n",nv_q_stats[0],nv_q_stats[1],nv_q_stats[2],nv_q_stats[3],nv_q_stats[5]);
    q_verify(0,0); q_verify(1,0); assert(nv_q_stats[4]==3);
    free(MEM);
}
