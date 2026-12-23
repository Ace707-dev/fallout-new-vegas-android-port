# Diagnóstico de cierres

## log.previous.txt

CRASH: signal 6 code -1 at address 0x288d00002e2b (thread 11852)

- `FNVCache: session=1797904978 mode=W window=135 frames=300 fps=29.95 cpu_ms_frame=47.024 p95_ms=36.92 max_ms=89.90 mismatch=0 failures=0`
- `bad call: target=00000000 esp=103ff708 ecx=006d0084 edx=8b000000`
- `FATAL: no recompiled code at 00000000 (return address 00575da1)`

### Pila del juego

- 05 · `f_575D70` · TESObjectREFR::GetWorldSpace (tesobjectrefr.cpp, línea 3694)
- 06 · `f_6DCD70` · PathingLocation::PathingLocation (tesobjectrefr.cpp, línea 7891)
- 07 · `f_9125B0` · LowProcess::ProcessPatrolTravelingToNextRef (lowprocess.cpp, línea 1454)
- 08 · `f_9121E0` · LowProcess::ProcessPatrol (lowprocess.cpp, línea 2163)
- 09 · `f_90AD40` · LowProcess::Update (lowprocess.cpp, línea 295)
- 10 · `f_886360` · Actor::Process (actor.cpp, línea 131142)
- 11 · `f_96B050` · ProcessLists::UpdateLowList (processlists.cpp, línea 1240)
- 12 · `f_96D810` · ProcessLists::UpdateProcessLists (processlists.cpp, línea 8381)
- 13 · `f_86F890` · Main::OnIdle_UpdateProcessLists (main.cpp, línea 833)
- 14 · `f_8705D0` · fnv_008705d0::TESMain_PostSwapProcess (main.cpp, línea 895)
- 15 · `f_86E650` · Main::OnIdle (main.cpp, línea 8151)
- 16 · `f_86A850` · main (main.cpp, línea 5745)
- 17 · `f_ECC4DB` · f_ECC4DB

## log.txt

CRASH: signal 11 code 2 at address 0x71ed3ea131 (thread 16241)

Dirección invitada `0x00000131`

- `FNVCache: session=1797906775 mode=W window=5 frames=300 fps=28.67 cpu_ms_frame=50.649 p95_ms=41.79 max_ms=316.05 mismatch=0 failures=0`

### Pila del juego

- 03 · `f_68EFB0` · NavMesh::GetNavMeshInfo_0068efb0 (navmesh.cpp, línea 170)
- 04 · `f_6D5490` · Pathing::ComputeApproximatePathingDistance (pathfind.cpp, línea 2722)
- 05 · `f_99D480` · CombatState::FindBestAdvanceLocation (blk_00980000_od.cpp, línea 8729)
- 06 · `f_6D2C80` · Pathing::BuildCoveredMovePath (blk_006c0000_od.cpp, línea 4996)
- 07 · `f_6D0900` · Pathing::BuildPath (pathfind.cpp, línea 232)
- 08 · `f_6E9FC0` · PathingTaskData::Process (pathmanager.cpp, línea 102)
- 09 · `f_B02460` · JobThread::BSWin32TaskletManager_ProcessQueue (bsconsolefilecache_ob1_variant.cpp, línea 260)
- 10 · `f_B023F0` · BSWin32TaskletManager_ThreadProc (bsconsolefilecache.cpp, línea 108)
