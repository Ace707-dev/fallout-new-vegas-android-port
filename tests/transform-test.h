static uint64_t timer(void){
    struct timespec ts;
    clock_gettime(CLOCK_THREAD_CPUTIME_ID,&ts);
    return ts.tv_sec*1000000000ull+ts.tv_nsec;
}
static unsigned seed=17;
static unsigned rnd(void){seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;return seed;}
int main(void){
    MEM=mmap(NULL,1ull<<32,PROT_READ|PROT_WRITE,MAP_ANONYMOUS|MAP_PRIVATE|MAP_NORESERVE,-1,0);
    assert(MEM!=MAP_FAILED && !mprotect(MEM,65536,PROT_NONE));
    unsigned sp=0x110000,x=sp+128,y=x+128,z=y+128;
    CPU init={0};
    for(int n=0;n<100000;n++){
        unsigned d=n%5==1?x:n%5==2?y:n%5==3?x+4:z;
        for(int j=0;j<8;j++){init.r[j]=rnd();init.st[j]=rnd();}
        init.top=n%8;init.r[4]=sp;init.r[1]=x;
        M32(sp+4)=d;M32(sp+8)=n%5==4?x:y;
        for(int i=0;i<13;i++){
            MF32(x+4*i)=(int)rnd()*0.00000123f;
            MF32(y+4*i)=(int)rnd()*0.00000213f;
            if(n%7==1){M32(x+4*i)=rnd()&0xbfffffff;M32(y+4*i)=rnd()&0xbfffffff;}
            if(n%13==1)M32(y+4*i)=i%2?0x80000000:0;
        }
        CPU a=init,b=init;
        float inputs[64],result[13];
        memcpy(inputs,MEM+x,sizeof inputs);
        nv_t_original(&a);memcpy(result,MEM+d,52);
        memcpy(MEM+x,inputs,sizeof inputs);
        f_62C250(&b);
        if(memcmp(result,MEM+d,52)||memcmp(&a,&b,sizeof a)||nv_t_bad){
            printf("DIFF %d bad %u\n",n,nv_t_bad);
            for(int k=0;k<13;k++)printf("%d %a %a\n",k,result[k],MF32(d+k*4));
            for(int k=0;k<8;k++)printf("%d %x/%x %a/%a\n",k,a.r[k],b.r[k],a.st[k],b.st[k]);
            return 1;
        }
    }
    float out[13];unsigned dst;double stale;
    init.df=1;assert(!nv_t_compute(&init,out,&dst,&stale));init.df=0;
    M32(sp+4)=sp-16;assert(!nv_t_compute(&init,out,&dst,&stale));
    M32(sp+4)=z;M32(sp+8)=y;M32(x)=0x7fc00000;
    assert(!nv_t_compute(&init,out,&dst,&stale));MF32(x)=1;
    printf("PASS 100000 parity, native=%u checks=%u fallback=%u\n",nv_t_counts[0],nv_t_counts[1],nv_t_counts[2]);
    for(int j=0;j<8;j++){
        nv_t_enabled=(j^(j>>1))&1;
        CPU c=init;uint64_t start=timer();
        for(int i=0;i<150000;i++){c.r[1]=x;c.r[4]=sp;f_62C250(&c);}
        printf("%s %.2f ns/call\n",nv_t_enabled?"T":"S",(timer()-start)/150000.);
    }
    assert(!nv_t_bad);
}
