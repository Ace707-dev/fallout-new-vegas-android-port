static float value(void){return ((int)(rand()%200000)-100000)*0.125f;}
int main(void) {
    MEM=mmap(NULL,1ull<<32,PROT_READ|PROT_WRITE,MAP_ANONYMOUS|MAP_PRIVATE|MAP_NORESERVE,-1,0);
    assert(MEM!=MAP_FAILED && !mprotect(MEM,65536,PROT_NONE));
    unsigned table[]={0x109ce4c,0x109d7b4,0x109dd0c,0x10a01cc,0x10a12cc};
    unsigned sp=0x103ff87c,owner=0x60104000,light=0x62000300,b=0x103ff8b0,scene=0x63000000;
    M32(sp)=0xb5dcec;M32(sp+4)=b; M32(owner+0xf8)=light;M32(0x11f91c8)=scene;
    unsigned inside=0;
    for(unsigned n=0;n<100000;n++) {
        CPU a={0},c;
        for(int k=0;k<8;k++)a.r[k]=rand();
        a.r[1]=owner;a.r[4]=sp;a.top=n%8;
        a.fpu_cw=n%3?0x27f:0x37f;
        M32(0x126fd90)=n%2;
        M32(sp+8)=n%4?light:0;
        MF32(sp+12)=n%2?1.0f:0.5f;
        unsigned vt=table[n%5];M32(light)=vt;M32(vt+8)=light_getter(vt);
        for(unsigned i=0;i<12;i+=4){
            MF32(light+0x8c+i)=value(); MF32(b+i)=value();
            MF32(scene+0x1e4+i)=value();
        }
        MF32(b+12)=fabsf(value());
        MF32(light+0xe0)=fabsf(value())*2;
        if(n%11==0){
            for(int k=0;k<12;k+=4) MF32(light+0x8c+k)=MF32(b+k)=MF32(scene+0x1e4+k)=0;
            MF32(b+12)=1;MF32(sp+12)=1;MF32(light+0x8c)=5;
            MF32(light+0xe0)=4;
        }
        c=a; unsigned arg=M32(sp+8); original_radius(&a); M32(sp+8)=arg; f_B9DAE0(&c);
        if(memcmp(a.r,c.r,sizeof a.r)||a.top!=c.top||a.fpu_cw!=c.fpu_cw||fstatus(&a)!=fstatus(&c)){
            fprintf(stderr,"DIFF n=%u orig=%x %x %x %x status=%x new=%x %x %x %x status=%x\n",n,a.r[0],a.r[1],a.r[2],a.r[4],fstatus(&a),c.r[0],c.r[1],c.r[2],c.r[4],fstatus(&c));return 1;
        }
        inside+=c.r[0]&1;
    }
    assert(!light_counts[L_SKIP]);
    M32(sp+8)=owner;
    nv_light_enqueue(L_ADD,0xb5ca1d,scene,sp+8);
    nv_light_event(L_PULL_ADD,0xb5fdab,scene,owner);
    nv_light_event(L_OBJECT,0xb5dac0,scene,b);
    for(unsigned k=0;k<10;k++) {
        CPU c={0};c.r[1]=owner;c.r[4]=sp;
        M32(sp+4)=b; M32(sp+8)=light;M32(owner+0xf8)=light;
        M32(light)=table[2]; M32(table[2]+8)=0xa7d790;M32(0x11f91c8)=scene;
        switch(k){
        case 0:M32(sp+8)=0x64642e6d;break;
        case 1:M32(sp+8)=0;M32(owner+0xf8)=0x64642e6d;break;
        case 2:M32(light)=0xeabf6bb7;break;
        case 3:M32(table[2]+8)=0;break;
        case 4:M32(sp+4)=0;break;
        case 5:M32(sp+8)=0;M32(owner+0xf8)=0;break;
        case 6:M32(sp+8)=0xfffffffc;break;
        case 7:M32(0x11f91c8)=0;break;
        case 8:M32(sp+8)=0;c.r[1]=0;break;
        case 9:MF32(light+0xe0)=NAN;break;
        }
        f_B9DAE0(&c);
        assert(!c.r[0] && c.r[4]==sp+16);
    }
    assert(!nv_light_wrapper(0xb5dcbe,3));
    assert(light_counts[L_SKIP]==11);
    char report[1024]="test\n";
    nv_light_report(report,sizeof report);
    printf("PASS 100000 parity inside=%u invalid=11 %s",inside,report);
    assert(!light_counts[L_SKIP]);
}
