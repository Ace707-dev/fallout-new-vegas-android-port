#include <pthread.h>
#include <unistd.h>
// Per-address history of observed texture transitions. Epoch starts on insertion.
static void nv_trace_node(const char *op,unsigned owner,unsigned node,unsigned input,unsigned actual,int add){
    struct event { unsigned seq,epoch,owner,node,input,actual,tid; const char *op; };
    static struct event ring[2048];
    static unsigned seq,dumps;
    static pthread_mutex_t lock=PTHREAD_MUTEX_INITIALIZER;
    pthread_mutex_lock(&lock);
    unsigned pos=(node>>2)%512*4;
    unsigned slot=pos;
    for(unsigned j=pos;j<pos+4;j++) if(ring[j].seq<ring[slot].seq) slot=j;
    unsigned epoch=0,last=0;
    for(unsigned j=pos;j<pos+4;j++) if(ring[j].node==node && ring[j].seq>last){
        epoch=ring[j].epoch; last=ring[j].seq;
    }
    ++seq;
    if(add) epoch=seq;
    ring[slot]=(struct event){seq,epoch,owner,node,input,actual,(unsigned)gettid(),op};
    if((actual<65536u || input!=actual) && dumps<8){
        ++dumps;
        for(unsigned j=pos;j<pos+4;j++){
            struct event e=ring[j];
            if(e.seq && e.node==node)
                LOG("nv-node seq=%u epoch=%u op=%s tid=%u owner=%08x node=%08x input=%08x actual=%08x",
                    e.seq,e.epoch,e.op,e.tid,e.owner,e.node,e.input,e.actual);
        }
    }
    pthread_mutex_unlock(&lock);
}
