/* Research only. Finite input, valid addresses and fixed bounds during traversal. */
static unsigned seed=37;
static unsigned rnd(void){
    seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;return seed;
}
static float val(void){return (int)rnd()*0.0000000123f;}
static void update(unsigned d,unsigned b,unsigned m){
    float tmp[4];
    for(int i=0;i<3;i++){
        unsigned row=m+12*i;
        double v=(double)MF32(row)*MF32(b)+(double)MF32(row+4)*MF32(b+4);
        float dot=(float)(v+(double)MF32(row+8)*MF32(b+8));
        float scaled=(float)((double)dot*MF32(m+48));
        tmp[i]=(float)((double)MF32(m+36+4*i)+scaled);
    }
    tmp[3]=(float)((double)MF32(b+12)*MF32(m+48));
    for(int i=0;i<4;i++)MF32(d+4*i)=tmp[i];
}
static void planes(unsigned culler,unsigned obj){
    unsigned b=TL32(obj+32);
    if(!b || MF32(b+12)==0)return;
    unsigned saved=TL32(culler+140),active=saved;
    for(unsigned i=0;i<6;i++){
        if(!(active&(1u<<i)))continue;
        unsigned p=culler+44+16*i;
        double v=(double)MF32(p)*MF32(b)+(double)MF32(p+4)*MF32(b+4);
        float dot=(float)(v+(double)MF32(p+8)*MF32(b+8));
        float d=(float)((double)dot-MF32(p+12));
        if(d<=-MF32(b+12))return;
        if(d>=MF32(b+12))active&=~(1u<<i);
    }
    TS32(culler+140,active);
    visits++;seen=TL32(culler+140);TS32(culler+140,0);
    TS32(culler+140,saved);
}
static CPU state;
__declspec(dllexport) int trial(int culling){
    const unsigned sp=0x11000,b=0x13000,m=0x15000,c=0x17000,obj=0x18000;
    M32(obj)=0x19000;
    for(int n=1;n<=100000;n++){
        CPU *cpu=&state;cpu->top=n&7;cpu->r[4]=sp;
        for(int j=0;j<3;j++)MF32(b+4*j)=val();
        MF32(b+12)=n%23==0?0:__builtin_fabsf(val());
        if(culling==2){
            unsigned d=n%3==0?b:n%3==1?m:0x1a000;
            float expected[3];
            for(int j=0;j<3;j++){
                MF32(m+4*j)=val();
                expected[j]=(float)((double)MF32(b+4*j)+MF32(m+4*j));
            }
            cpu->r[1]=b;M32(sp+4)=d;M32(sp+8)=m;
            f_439E90(cpu);
            if(cpu->r[0]!=d || cpu->r[4]!=sp+12)return n;
            for(int j=0;j<3;j++)if(M32(d+4*j)!=((unsigned*)expected)[j])return n;
        }else if(!culling){
            for(int j=0;j<13;j++)MF32(m+4*j)=val();
            unsigned d=n%2?b:0x1a000;
            M32(sp+4)=b;M32(sp+8)=m;cpu->r[1]=d;
            update(0x1b000,b,m);
            f_A7FDD0(cpu);
            for(int j=0;j<4;j++)if(M32(d+4*j)!=M32(0x1b000+4*j))return n;
        }else{
            unsigned mask=n&63;
            M32(c+140)=mask;M32(obj+32)=n%41==0?0:b;
            for(int j=0;j<24;j++)MF32(c+44+4*j)=val();
            if(n%5==0){
                MF32(c+44)=1;MF32(c+48)=MF32(c+52)=MF32(c+56)=0;
                M32(c+140)=mask=1;
                unsigned radius=M32(b+12);
                if(radius)radius=radius+(n/10)%3-1;
                M32(b)=radius|((n&1)<<31);
            }
            cpu->r[1]=c;M32(sp+4)=obj;
            visits=seen=0;f_A694E0(cpu);
            unsigned ref=visits,refmask=seen;
            if(M32(c+140)!=mask)return n;
            visits=seen=0;planes(c,obj);
            if(visits!=ref || seen!=refmask || M32(c+140)!=mask)return n;
        }
    }
    return 0;
}
