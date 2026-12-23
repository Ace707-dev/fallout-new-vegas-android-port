"""Apply after partition-ab.py. Diagnostic only. Does not change draw arguments."""
from pathlib import Path
root=Path(__file__).resolve().parents[2]
p=root/'Skyrim_Android/runtime/d3d9_bridge_gen.cpp'
s=p.read_bytes().decode()
def insert(key,code):
    global s
    if s.count(key)!=1 or code in s:
        raise ValueError(key)
    s=s.replace(key,code+key)
insert('static void strip_present() {',r'''
// Both monitored loops reset startIndex at the beginning of each buffer.
// A continuation must stay within the same path and match the preceding range.
// This estimates opportunities only. Buffer lifetime and state are not verified.
struct StripRuns {
    unsigned calls, groups, multi, joins, longest, unmatched;
};
struct BatchProbe {
    StripRuns paths[2];
    unsigned device, base, vertices, next, length;
    bool skin;
    void observe(bool part, unsigned dev, unsigned offset, unsigned verts,
                 unsigned count, unsigned topology, unsigned start) {
        if (topology!=5 || !count || start>0xfffffffdU || count>0xfffffffdU-start) {
            length=0;
            return;
        }
        StripRuns &r=paths[part];
        ++r.calls;
        if (!start) {
            ++r.groups;
            length=1;
            device=dev; base=offset; vertices=verts; skin=part;
        } else if (length && part==skin && dev==device && offset==base &&
                   verts==vertices && start==next) {
            if (++length==2) ++r.multi;
            ++r.joins;
        } else {
            ++r.unmatched;
            length=0;
        }
        next=start+count+2;
        if (length>r.longest) r.longest=length;
    }
};
static thread_local BatchProbe batchProbe;
''')
insert('    char value[PROP_VALUE_MAX]={};',r'''    for (unsigned i=0;i<2;i++) {
        const StripRuns &r=batchProbe.paths[i];
        __android_log_print(ANDROID_LOG_INFO,"FNVBatch",
            "mode=%c frames=120 pc=%s indexed=%u calls=%u groups=%u multi=%u joins=%u longest=%u unmatched=%u",
            "ABC"[strip.mode],i?"E6D376":"E749E8",strip.indexed,r.calls,r.groups,
            r.multi,r.joins,r.longest,r.unmatched);
    }
    batchProbe={};
''')
insert('    ++strip.eligible;', '    batchProbe.observe(partition,device,base,vertices,count,topology,start);\n')
p.write_bytes(s.encode())
