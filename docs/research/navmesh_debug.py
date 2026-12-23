"""Read the guest navmesh candidate array at three ARM64 hardware breakpoints."""

import lldb


pending = {}
insertions = {}
counts = [0, 0, 0]
offsets = {0x34C3384: 0, 0x34C342C: 1, 0x34C3614: 2}


def observe(frame, location, _):
    target = frame.GetThread().GetProcess().GetTarget()
    process = target.GetProcess()
    stage = stages[frame.GetPC()]
    error = lldb.SBError()

    def read(address, size=4):
        value = process.ReadUnsignedFromMemory(address, size, error)
        if error.Fail():
            raise RuntimeError(f"{address:#x}: {error}")
        return value

    def reg(name):
        return frame.FindRegister(name).GetValueAsUnsigned()

    try:
        cpu = reg("x19")
        guest = read(reg("x20"), 8)
        eax = read(cpu)
        ebp = read(cpu + 20)
        context = (frame.GetThread().GetThreadID(), ebp)
        counts[stage] += 1
        if stage == 0:
            pending[context] = eax
            if eax and (eax < 0x20000000 or eax >= 0xE0000000 or eax & 3):
                print(f"SOURCE invalid={eax:08x} context={context}", flush=True)
        else:
            array = read(guest + ebp - 0x18)
            if stage == 1:
                slot = array + eax * 8
                value = read(guest + slot)
                source = pending.get(context)
                if eax == 0:
                    insertions[context] = {}
                insertions.setdefault(context, {})[eax] = (source, value, slot)
                if source != value:
                    print(f"INSERT source={source!r} value={value:08x} slot={slot:08x}", flush=True)
            else:
                slot = eax
                value = read(guest + slot)
                item = insertions.get(context, {}).get((slot - array) // 8)
                if item is None or value != item[1] or (value and (value < 0x20000000 or value >= 0xE0000000 or value & 3)):
                    print(f"CONSUME value={value:08x} slot={slot:08x} prior={item!r}", flush=True)
        if counts[stage] == 1 or counts[stage] % 256 == 0:
            print(f"COUNTS {counts}", flush=True)
    except RuntimeError as exc:
        print(f"READ ERROR stage={stage} {exc}", flush=True)
        return True
    return False


def arm(debugger, base):
    global stages
    stages = {base + offset: stage for offset, stage in offsets.items()}
    for address in stages:
        result = lldb.SBCommandReturnObject()
        debugger.GetCommandInterpreter().HandleCommand(
            f"breakpoint set --hardware --address {address:#x}", result
        )
        if not result.Succeeded():
            raise RuntimeError(result.GetError())
        target = debugger.GetSelectedTarget()
        target.GetBreakpointAtIndex(target.GetNumBreakpoints() - 1).SetScriptCallbackFunction(
            "navmesh_debug.observe"
        )
        print(result.GetOutput(), flush=True)
