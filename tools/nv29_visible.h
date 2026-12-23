    /* Keep the original gate, save area, and exit. Child dispatch can mutate
       the list. Reload it after each call, and never visit a child twice. */
    if(t.active && esi==0 && ebx && nv29_span(edi,0xa8,esp)){
        unsigned visits=0,draws=0;
        while(esi<ebx){
            unsigned list=TL32(edi+0xa0);
            if(ebx>65535 || !nv29_span(list,ebx*4,esp))break;
            unsigned child=TL32(list+4*esi);
            if(t.check){
                nv29_add(&t,3,1);
                if(TL32(edi+0xa0)!=list || TL32(list+4*esi)!=child){
                    nv29_fail(&t);break;
                }
            }
            eax=list;ecx=child;visits++;
            if(child){
                draws++;
                esp-=4;M32(esp)=ebp;esp-=4;M32(esp)=0xA5DC23u;
                SPILL(); f_A59E00(c); RELOAD();
            }
            ++esi;
        }
        nv29_add(&t,5,visits);nv29_add(&t,6,draws);
        if(esi>=ebx){t.used=1;goto L_A5DC28;}
        nv29_add(&t,9,1);
    }
