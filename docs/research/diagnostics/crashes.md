# Cierres de New Vegas · Steam 1.4.0.525

54 informes distintos · 4 copias idénticas excluidas · 43 con nombre para el primer marco del juego.

Agrupación por la primera función recompilada de la pila o, si falta, por módulo. El historial mezcla versiones y pruebas. Los recuentos no estiman la frecuencia actual. Los enlaces apuntan al marcador de función en el C++ reconstruido. Los desplazamientos ARM64 no se suman a direcciones x86. Solo se usa el nombre PDB cuando el proyecto marca confianza alta. Los demás son símbolos tentativos del manifiesto.

| Grupo | Función de referencia | Informes |
|---|---|---:|
| libGLES_mali.so | Sin correspondencia | 7 |
| f_94AE40 | `PlayerCharacter::UpdateCamera` (`../../fnv_decomp/src/fallout/ai/playercharacter.cpp#L18834`) | 4 |
| f_40F6E0 | `NiRefObject::IncRefCount` (`../../fnv_decomp/src/staging/blk_00400000_od.cpp#L312`) | 2 |
| f_AEC530 | `BSWin32GameSound_Prepare` (`../../fnv_decomp/src/staging/blk_00ae0000_od.cpp#L1913`) (tentativo) | 2 |
| f_6286D0 | `GetPackageObjectType` (`../../fnv_decomp/src/fallout/ai/lowprocess.cpp#L209`) (tentativo) | 2 |
| f_68F320 | `NavMeshInfo_GetDisabled` (`../../fnv_decomp/src/fallout_shared/pathfinding/navmesh.cpp#L229`) (tentativo) | 2 |
| f_559450 | `Modelloader_GetReferencedThis` (`../../fnv_decomp/src/fallout_shared/modelloader.cpp#L3420`) (tentativo) | 2 |
| f_830B30 | `FalloutAudioMedia::ThreadProc` (`../../fnv_decomp/src/staging/blk_00820000_od.cpp#L3129`) | 2 |
| f_401970 | `NiRefObject::DecRefCount` (`../../fnv_decomp/src/fallout_shared/bgsdehydration.cpp#L286`) | 2 |
| f_453700 | `GetProjectileTransformFlag` (`../../fnv_decomp/src/fallout/ai/combat/projectile.cpp#L193`) (tentativo) | 2 |
| f_B98C80 | `ComputeAlphaDepth` (`../../fnv_decomp/src/bsshader/bsbatchrenderer.cpp#L1314`) (tentativo) | 2 |
| f_B6D5E0 | `BSTextureManager_BorrowRenderedTexture_0` (`../../fnv_decomp/src/bsshader/bstexturemanager_o2_variant.cpp#L1078`) (tentativo) | 1 |
| f_C79A50 | `bhkRagdollController::SetSGPoseLocalSpace` (`../../fnv_decomp/src/staging/blk_00c60000_o2.cpp#L26466`) | 1 |
| f_A6DF40 | `NiQuaternion::FromRotation` (`../../fnv_decomp/src/gamebryo2.2/corelibs/nimain/niquaternion.cpp#L91`) | 1 |
| f_B6DD00 | `BSTextureManager::Update` (`../../fnv_decomp/src/bsshader/bstexturemanager_o2_variant.cpp#L138`) | 1 |
| f_AEB270 | `BSWin32GameSound_Open` (`../../fnv_decomp/src/staging/blk_00ae0000_od.cpp#L5427`) (tentativo) | 1 |
| f_AF2DB0 | `UpdateSteamRunningFlag` (`../../fnv_decomp/src/staging/blk_00ae0000_od.cpp#L3526`) (tentativo) | 1 |
| f_A24830 | `DIEnumDevicesCallback` (`../../fnv_decomp/src/fallout/misc/main.cpp#L13529`) (tentativo) | 1 |
| f_8367D50 | d3dx9 (tabla del port) | 1 |
| f_BCA980 | `SetupMaterial` (`../../fnv_decomp/src/bsshader/tileshader.cpp#L1046`) (tentativo) | 1 |
| f_C3C930 | `QueuedFile::CheckFinished` (`../../fnv_decomp/src/bsmain/queuedfiles.cpp#L396`) | 1 |
| f_713E20 | `InterfaceManager::UpdateTileModels` (`../../fnv_decomp/src/fallout/interface/interfacemanager.cpp#L12970`) | 1 |
| f_A59C60 | `NiAVObject_Update` (`../../fnv_decomp/src/staging/blk_00a40000_o2.cpp#L1616`) (tentativo) | 1 |
| f_A22660 | `Controls::Controls` (`../../fnv_decomp/src/staging/blk_00a20000_od_ob1_variant.cpp#L6134`) | 1 |
| f_7B5390 | `PopFrontScript` (`../../fnv_decomp/src/fallout_shared/facegen/bsfacegenanimationdata.cpp#L448`) (tentativo) | 1 |
| f_BE08C0 | `DispatchSubTarget` (`../../fnv_decomp/src/staging/blk_00be0000_o2.cpp#L112`) (tentativo) | 1 |
| f_B63E90 | `ReleasePoolNodes` (`../../fnv_decomp/src/unmapped/bstpersistentlist.cpp#L29`) (tentativo) | 1 |
| f_4019A0 | `WaitForSingleObjectEx` (`../../fnv_decomp/src/fallout_shared/bgsdehydration.cpp#L320`) | 1 |
| f_AEAFB0 | `??1FUN_00aeafb0@@UAE@XZ` (`../../fnv_decomp/src/staging/blk_00ae0000_od_ob1_variant.cpp#L4007`) (tentativo) | 1 |
| f_E94EE0 | `NiUnsharedGeometryGroup::ReleaseChip` (`../../fnv_decomp/src/gamebryo2.2/corelibs/niconsolerenderer/niunsharedgeometrygroup.cpp#L70`) | 1 |
| f_82271D9 | d3dx9 (tabla del port) | 1 |
| f_9F31C0 | `PatrolActorPackageData::ResumeRepeatablePatrol` (`../../fnv_decomp/src/fallout/ai/patrolpackage.cpp#L486`) | 1 |
| f_A01160 | `Tile_ValueSortFunc` (`../../fnv_decomp/src/bsmenu/tile.cpp#L1596`) (tentativo) | 1 |
| f_86A850 | `main` (`../../fnv_decomp/src/fallout/misc/main.cpp#L5745`) | 1 |
| unknown | Sin correspondencia | 1 |
| libc.so | Sin correspondencia | 1 |

## f_40F6E0 · game.log (`../apk-build/crash-23437/game.log#L3505`)

CRASH: signal 11 code 2 at address 0x74acefe230 (thread 23467)

PC nativo `libmain.so+0x74522b0` · Dirección de acceso en el juego `0x230`

- #05 `f_40F6E0+0x104` `NiRefObject::IncRefCount` (`../../fnv_decomp/src/staging/blk_00400000_od.cpp#L312`)
- #06 `f_6E5CC0+0x100` `??4?$NiPointer@VWaitableObject@@@@QAEAAV0@ABV0@@Z` (`../../fnv_decomp/src/gamebryo2.2/corelibs/nimain/nismartpointer_h_unit.cpp`) (tentativo)
- #07 `f_ADAD80+0x1a0` `BSAudioManager::FreeMessage` (`../../fnv_decomp/src/bsaudio/bsaudiomanager_ob1_variant.cpp#L5558`)
- #08 `f_ADDC70+0x3e8` `BSAudioManager::ProcessMessages` (`../../fnv_decomp/src/bsaudio/bsaudiomanager.cpp#L1495`)
- #09 `f_ADDC00+0x1c0` `BSAudioManager::Process` (`../../fnv_decomp/src/bsaudio/bsaudiomanager.cpp#L1698`)
- #10 `f_ADA1D0+0x548` `BSAudioManager::Update` (`../../fnv_decomp/src/bsaudio/bsaudiomanager.cpp#L620`)
- #11 `f_AD7740+0x1a0` `BSAudio::Update` (`../../fnv_decomp/src/bsaudio/bsaudio.cpp#L217`)
- #12 `f_86F640+0xc4` `TESMain_OnIdle_UpdateAudio` (`../../fnv_decomp/src/fallout/misc/main.cpp#L755`) (tentativo)
- #13 `f_8705D0+0x7c` `TESMain_PostSwapProcess` (`../../fnv_decomp/src/fallout/misc/main.cpp#L895`) (tentativo)
- #14 `f_86E650+0x2d44` `Main::OnIdle` (`../../fnv_decomp/src/fallout/misc/main.cpp#L8151`)
- #15 `f_86A850+0x4624` `main` (`../../fnv_decomp/src/fallout/misc/main.cpp#L5745`)
- #16 `f_ECC4DB+0x818` Sin correspondencia

## f_B6D5E0 · game.log (`../apk-build/crash-24603/game.log#L10798`)

CRASH: signal 11 code 2 at address 0x74ad9e2001 (thread 24632)

PC nativo `libmain.so+0x4f627dc` · Dirección de acceso en el juego `0x1`

- #03 `f_B6D5E0+0x6fc` `BSTextureManager_BorrowRenderedTexture_0` (`../../fnv_decomp/src/bsshader/bstexturemanager_o2_variant.cpp#L1078`) (tentativo) **(PC del fallo)**
- #04 `f_B6E110+0xcb8` `BSTextureManager_BorrowRenderedTexture` (`../../fnv_decomp/src/staging/blk_00b60000_o2.cpp#L9247`) (tentativo)
- #05 `f_872F50+0x3a4` `Main::DrawWorld_InitRenderTexture` (`../../fnv_decomp/src/fallout/misc/main.cpp#L9427`)
- #06 `f_870BD0+0x404` `TESMain_DrawWorldStandard` (`../../fnv_decomp/src/fallout/misc/main.cpp#L12878`) (tentativo)
- #07 `f_8706B0+0x418` `Main::DrawWorld` (`../../fnv_decomp/src/fallout/misc/main.cpp#L1007`)
- #08 `f_86FF70+0x13cc` `Main::Swap` (`../../fnv_decomp/src/fallout/misc/main.cpp#L12567`)
- #09 `f_86E650+0x2cf8` `Main::OnIdle` (`../../fnv_decomp/src/fallout/misc/main.cpp#L8151`)
- #10 `f_86A850+0x4624` `main` (`../../fnv_decomp/src/fallout/misc/main.cpp#L5745`)
- #11 `f_ECC4DB+0x818` Sin correspondencia

## f_C79A50 · game.log (`../apk-build/fnv-session.8IAqNM/game.log#L2422`)

CRASH: signal 11 code 2 at address 0x74aecd4058 (thread 27636)

PC nativo `libmain.so+0x57561f0` · Dirección de acceso en el juego `0x58`

- #03 `f_C79A50+0x990` `bhkRagdollController::SetSGPoseLocalSpace` (`../../fnv_decomp/src/staging/blk_00c60000_o2.cpp#L26466`) **(PC del fallo)**
- #04 `f_C7D630+0x9f4` `bhkRagdollController::DoRagdollAnim` (`../../fnv_decomp/src/fallout/ai/actor_o2_variant.cpp#L515`)
- #05 `f_888970+0x88` `UpdateRagdollController` (`../../fnv_decomp/src/fallout/ai/actor.cpp#L41445`) (tentativo)
- #06 `f_96CB50+0x5a8` `ProcessLists::RunActorRagdollAnimationUpdates` (`../../fnv_decomp/src/fallout/ai/processlists.cpp#L2483`)
- #07 `f_8C7F50+0x5f4` `AILinearTaskThreadManager::AIThread2TaskFunc` (`../../fnv_decomp/src/fallout/ai/ailineartaskthreadmanager.cpp#L732`)
- #08 `f_8C7190+0xc0` `ExecuteTask` (`../../fnv_decomp/src/bsshader/mtrenderingsystem.cpp#L9`) (tentativo)
- #09 `f_8C7720+0x1dc` `BSLinearTaskThread::ThreadProc` (`../../fnv_decomp/src/bscore/bslineartaskthread_h_unit.cpp#L4`)
- #10 `f_AA64D0+0x8c` `RunThreadProc` (`../../fnv_decomp/src/bscore/console/bsthread_console.cpp#L69`) (tentativo)

## f_A6DF40 · game.log (`../apk-build/fnv-session.SR0ta0/game.log#L736`)

CRASH: signal 11 code 2 at address 0x74afcd5034 (thread 26770)

PC nativo `libmain.so+0x4ac8db4` · Dirección de acceso en el juego `0x34`

- #03 `f_A6DF40+0x54` `NiQuaternion::FromRotation` (`../../fnv_decomp/src/gamebryo2.2/corelibs/nimain/niquaternion.cpp#L91`) **(PC del fallo)**
- #04 `f_C74DD0+0xb8` `NI2HK` (`../../fnv_decomp/src/fallout/ai/actor_o2_nood_variant.cpp#L1914`)
- #05 `f_C79680+0x2dc` `bhkRagdollController::GetSGPoseLocalSpace` (`../../fnv_decomp/src/fallout/ai/actor_o2_nood_variant_rtm_variant.cpp#L3559`)
- #06 `f_C7D810+0x680` `bhkRagdollController::SyncRagdollTo3D` (`../../fnv_decomp/src/fallout/ai/actor_o2_variant.cpp#L579`)
- #07 `f_9308F0+0xd00` `MobileObject::MoveHavok` (`../../fnv_decomp/src/fallout/ai/actor.cpp#L91291`)
- #08 `f_930C70+0x28c8` `MobileObject::InitHavok` (`../../fnv_decomp/src/fallout/ai/actor_o2_variant_od_oy_noo2_variant.cpp#L4366`)
- #09 `f_56F700+0xb20` `TESObjectREFR::UpdateReference3D` (`../../fnv_decomp/src/fallout_shared/tesobjectrefr.cpp#L40771`)
- #10 `f_451EF0+0xc60` `TES::AttachModel` (`../../fnv_decomp/src/fallout_shared/tes.cpp#L4785`)
- #11 `f_440BA0+0x708` `QueuedReference::Attach` (`../../fnv_decomp/src/fallout_shared/modelloader.cpp#L7255`)
- #12 `f_441800+0x74` `QueuedCharacter::Attach` (`../../fnv_decomp/src/fallout_shared/modelloader.cpp#L386`)
- #13 `f_43FDF0+0xa0` `ProcessLoadedAnimIdle` (`../../fnv_decomp/src/fallout_shared/modelloader_h_unit.cpp`) (tentativo)
- #14 `f_C3DBF0+0x548` `IOManager::UpdateQueue` (`../../fnv_decomp/src/staging/blk_00c20000_od_ob1_variant.cpp#L4008`)
- #15 `f_C3DFA0+0x80c` `IOManager::LoadQueuedPriority` (`../../fnv_decomp/src/staging/blk_00c20000_od_ob1_variant.cpp#L4099`)
- #16 `f_456520+0x84` `IOManager::LoadAllQueuedPriorities` (`../../fnv_decomp/src/staging/blk_00440000_od.cpp#L764`)
- #17 `f_8492B0+0x44c` `BGSSaveLoadGame::InitForms` (`../../fnv_decomp/src/fallout/misc/saveload/bgssaveloadgame.cpp#L2410`)
- #18 `f_847DF0+0x3950` `BGSSaveLoadGame::LoadGame` (`../../fnv_decomp/src/fallout/misc/saveload/bgssaveloadgame.cpp#L2120`)
- #19 `f_850760+0x378` `BGSSaveLoadManager::LoadGame` (`../../fnv_decomp/src/fallout/misc/saveload/bgssaveloadmanager.cpp#L355`)
- #20 `f_8467B0+0xc0` `LoadSaveEntry` (`../../fnv_decomp/src/fallout/misc/saveload/bgssaveloadfile.cpp#L251`) (tentativo)
- #21 `f_7D3190+0x75c` `HandleSaveLoadMenuAction` (`../../fnv_decomp/src/fallout/interface/menus/startmenu.cpp#L2217`) (tentativo)
- #22 `f_7CE9B0+0x1870` `StartMenu::DoClick` (`../../fnv_decomp/src/fallout/interface/menus/startmenu.cpp#L5306`)
- #23 `f_70F6E0+0x2584` `HandleGamepadButton` (`../../fnv_decomp/src/fallout/interface/interfacemanager.cpp#L5116`) (tentativo)
- #24 `f_70C4A0+0x7f18` `InterfaceManager::Idle` (`../../fnv_decomp/src/fallout/interface/interfacemanager.cpp#L2526`)
- #25 `f_702810+0x168` `Interface::Idle` (`../../fnv_decomp/src/fallout/interface/interface.cpp#L797`)
- #26 `f_86FD70+0xa4` `TESMain_OnIdle_DoInterfaceIdle` (`../../fnv_decomp/src/fallout/misc/main.cpp#L862`) (tentativo)
- #27 `f_86E650+0x2604` `Main::OnIdle` (`../../fnv_decomp/src/fallout/misc/main.cpp#L8151`)
- #28 `f_86A850+0x4624` `main` (`../../fnv_decomp/src/fallout/misc/main.cpp#L5745`)
- #29 `f_ECC4DB+0x818` Sin correspondencia

## f_B6DD00 · game.log (`../apk-build/fnv-session.Yo32jV/game.log#L17837`)

CRASH: signal 11 code 2 at address 0x74af2dd011 (thread 28999)

PC nativo `libmain.so+0x4f644f8` · Dirección de acceso en el juego `0x11`

- #03 `f_B6DD00+0xc8` `BSTextureManager::Update` (`../../fnv_decomp/src/bsshader/bstexturemanager_o2_variant.cpp#L138`) **(PC del fallo)**
- #04 `f_86E650+0x1124` `Main::OnIdle` (`../../fnv_decomp/src/fallout/misc/main.cpp#L8151`)
- #05 `f_86A850+0x4624` `main` (`../../fnv_decomp/src/fallout/misc/main.cpp#L5745`)
- #06 `f_ECC4DB+0x818` Sin correspondencia

## f_AEC530 · audio-3d-live.log (`../audio-3d-live.log#L263768`)

CRASH: signal 11 code 2 at address 0x6b3b594007 (thread 26087)

PC nativo `libmain.so+0x15979214` · Dirección de acceso en el juego `0x7`

- #06 `f_AEC530+0x2408` `BSWin32GameSound_Prepare` (`../../fnv_decomp/src/staging/blk_00ae0000_od.cpp#L1913`) (tentativo)
- #07 `f_AF0630+0x344` `BSWin32GameSound_Copy` (`../../fnv_decomp/src/staging/blk_00ae0000_od.cpp#L6487`) (tentativo)
- #08 `f_ADCD80+0x18dc` `BSAudioManager::AddToCache` (`../../fnv_decomp/src/bsaudio/bsaudiomanager.cpp#L1273`)
- #09 `f_ADF080+0x30c74` `BSAudioManager::ProcessMessage` (`../../fnv_decomp/src/bsaudio/bsaudiomanager_ob1_variant.cpp#L3639`)
- #10 `f_ADDC70+0x560` `BSAudioManager::ProcessMessages` (`../../fnv_decomp/src/bsaudio/bsaudiomanager.cpp#L1495`)
- #11 `f_ADDC00+0x648` `BSAudioManager::Process` (`../../fnv_decomp/src/bsaudio/bsaudiomanager.cpp#L1698`)
- #12 `f_ADA1D0+0x12dc` `BSAudioManager::Update` (`../../fnv_decomp/src/bsaudio/bsaudiomanager.cpp#L620`)
- #13 `f_AD7740+0x4c8` `BSAudio::Update` (`../../fnv_decomp/src/bsaudio/bsaudio.cpp#L217`)
- #14 `f_789820+0x9460` `LoadingMenu::Update` (`../../fnv_decomp/src/fallout/interface/menus/loadingmenu.cpp#L1447`)
- #15 `f_78D490+0xf54` `LoadingMenuThread::ThreadProc` (`../../fnv_decomp/src/fallout/interface/menus/loadingmenu.cpp#L268`)
- #16 `f_AA64D0+0x20c` `RunThreadProc` (`../../fnv_decomp/src/bscore/console/bsthread_console.cpp#L69`) (tentativo)

## f_AEB270 · audio-listener-live.log (`../audio-listener-live.log#L233236`)

CRASH: signal 6 code -1 at address 0x288d00005f99 (thread 24713)

PC nativo `libc.so+0x789f0` · Dirección de acceso en el juego `desconocida`

- #05 `f_AEB270+0x11a8` `BSWin32GameSound_Open` (`../../fnv_decomp/src/staging/blk_00ae0000_od.cpp#L5427`) (tentativo)
- #06 `f_AE7050+0x1640` `AudioLoadTask::Run` (`../../fnv_decomp/src/bsaudio/bsaudiomanager_ob1_variant.cpp#L4699`)
- #07 `f_C3FC80+0x248` `CallSecondVirtualMethod` (`../../fnv_decomp/src/staging/blk_00c20000_od.cpp#L210`) (tentativo)
- #08 `f_C410B0+0x17f0` `BSTaskManagerThread<__int64>::ThreadUpdate` (`../../fnv_decomp/src/staging/blk_00c40000_od_ob1_variant.cpp#L18060`)
- #09 `f_C42DA0+0x378` `BSTaskThread_ThreadProc` (`../../fnv_decomp/src/staging/blk_00c40000_od.cpp#L83`) (tentativo)

## f_AEC530 · audio-music-live.log (`../audio-music-live.log#L265342`)

CRASH: signal 11 code 2 at address 0x6b35638007 (thread 26604)

PC nativo `libmain.so+0x1597b894` · Dirección de acceso en el juego `0x7`

- #06 `f_AEC530+0x2408` `BSWin32GameSound_Prepare` (`../../fnv_decomp/src/staging/blk_00ae0000_od.cpp#L1913`) (tentativo)
- #07 `f_AF0630+0x344` `BSWin32GameSound_Copy` (`../../fnv_decomp/src/staging/blk_00ae0000_od.cpp#L6487`) (tentativo)
- #08 `f_ADCD80+0x18dc` `BSAudioManager::AddToCache` (`../../fnv_decomp/src/bsaudio/bsaudiomanager.cpp#L1273`)
- #09 `f_ADF080+0x30c74` `BSAudioManager::ProcessMessage` (`../../fnv_decomp/src/bsaudio/bsaudiomanager_ob1_variant.cpp#L3639`)
- #10 `f_ADDC70+0x560` `BSAudioManager::ProcessMessages` (`../../fnv_decomp/src/bsaudio/bsaudiomanager.cpp#L1495`)
- #11 `f_ADDC00+0x648` `BSAudioManager::Process` (`../../fnv_decomp/src/bsaudio/bsaudiomanager.cpp#L1698`)
- #12 `f_ADA1D0+0x12dc` `BSAudioManager::Update` (`../../fnv_decomp/src/bsaudio/bsaudiomanager.cpp#L620`)
- #13 `f_AD7740+0x4c8` `BSAudio::Update` (`../../fnv_decomp/src/bsaudio/bsaudio.cpp#L217`)
- #14 `f_789820+0x9460` `LoadingMenu::Update` (`../../fnv_decomp/src/fallout/interface/menus/loadingmenu.cpp#L1447`)
- #15 `f_78D490+0xf54` `LoadingMenuThread::ThreadProc` (`../../fnv_decomp/src/fallout/interface/menus/loadingmenu.cpp#L268`)
- #16 `f_AA64D0+0x20c` `RunThreadProc` (`../../fnv_decomp/src/bscore/console/bsthread_console.cpp#L69`) (tentativo)

## f_6286D0 · base-plugins-launch.log (`../base-plugins-launch.log#L88773`)

CRASH: signal 11 code 2 at address 0x6b37d5f058 (thread 22484)

PC nativo `libmain.so+0x77a0d34` · Dirección de acceso en el juego `0x58`

- #03 `f_6286D0+0x124` `GetPackageObjectType` (`../../fnv_decomp/src/fallout/ai/lowprocess.cpp#L209`) (tentativo) **(PC del fallo)**
- #04 `f_6B7CB0+0xc84` `NavMeshInfoMap::CheckAllNavmeshBoundingBoxes` (`../../fnv_decomp/src/fallout_shared/pathfinding/navmeshinfomap.cpp#L80`)
- #05 `f_6B63C0+0x1be0` `NavMeshInfoMap::InitItem` (`../../fnv_decomp/src/fallout_shared/pathfinding/navmeshinfomap.cpp#L128`)
- #06 `f_463070+0x15908` `CompileFiles` (`../../fnv_decomp/src/fallout_shared/tesdatahandler.cpp#L3010`) (tentativo)
- #07 `f_86CF20+0x4390` `Main::InitTES` (`../../fnv_decomp/src/fallout/misc/main.cpp#L7733`)
- #08 `f_86A850+0xbfbc` `main` (`../../fnv_decomp/src/fallout/misc/main.cpp#L5745`)
- #09 `f_ECC4DB+0x1d18` Sin correspondencia

## f_AF2DB0 · dependency-guard-live.log (`../dependency-guard-live.log#L171245`)

CRASH: signal 6 code -1 at address 0x288d000058b9 (thread 22745)

PC nativo `libc.so+0x789f0` · Dirección de acceso en el juego `desconocida`

- #05 `f_AF2DB0+0x258` `UpdateSteamRunningFlag` (`../../fnv_decomp/src/staging/blk_00ae0000_od.cpp#L3526`) (tentativo)
- #06 `f_AF3340+0x4b4` `Update_00af3340` (`../../fnv_decomp/src/bssystemutilities/bssystemutility.cpp#L83`) (tentativo)
- #07 `f_86E650+0x988` `Main::OnIdle` (`../../fnv_decomp/src/fallout/misc/main.cpp#L8151`)
- #08 `f_86A850+0x10fa0` `main` (`../../fnv_decomp/src/fallout/misc/main.cpp#L5745`)
- #09 `f_ECC4DB+0x1d18` Sin correspondencia

## f_6286D0 · directshow-cleanup-launch.log (`../directshow-cleanup-launch.log#L88775`)

CRASH: signal 11 code 2 at address 0x6b37400058 (thread 22052)

PC nativo `libmain.so+0x77a0d34` · Dirección de acceso en el juego `0x58`

- #03 `f_6286D0+0x124` `GetPackageObjectType` (`../../fnv_decomp/src/fallout/ai/lowprocess.cpp#L209`) (tentativo) **(PC del fallo)**
- #04 `f_6B7CB0+0xc84` `NavMeshInfoMap::CheckAllNavmeshBoundingBoxes` (`../../fnv_decomp/src/fallout_shared/pathfinding/navmeshinfomap.cpp#L80`)
- #05 `f_6B63C0+0x1be0` `NavMeshInfoMap::InitItem` (`../../fnv_decomp/src/fallout_shared/pathfinding/navmeshinfomap.cpp#L128`)
- #06 `f_463070+0x15908` `CompileFiles` (`../../fnv_decomp/src/fallout_shared/tesdatahandler.cpp#L3010`) (tentativo)
- #07 `f_86CF20+0x4390` `Main::InitTES` (`../../fnv_decomp/src/fallout/misc/main.cpp#L7733`)
- #08 `f_86A850+0xbfbc` `main` (`../../fnv_decomp/src/fallout/misc/main.cpp#L5745`)
- #09 `f_ECC4DB+0x1d18` Sin correspondencia

## f_A24830 · display-diagnostics.log (`../display-diagnostics.log#L168775`)

CRASH: signal 11 code 2 at address 0x6b37d2c000 (thread 7570)

PC nativo `libmain.so+0xcac633c` · Dirección de acceso en el juego `0x0`

- #03 `f_A24830+0x8fc` `DIEnumDevicesCallback` (`../../fnv_decomp/src/fallout/misc/main.cpp#L13529`) (tentativo) **(PC del fallo)**
- #07 `f_A252D0+0x3e0` `SetEnabled` (`../../fnv_decomp/src/staging/blk_00a20000_od.cpp#L4651`) (tentativo)
- #08 `f_A22660+0x660` `Controls::Controls` (`../../fnv_decomp/src/staging/blk_00a20000_od_ob1_variant.cpp#L6134`)
- #09 `f_86C790+0x69c` `CreateC790Manager` (`../../fnv_decomp/src/staging/blk_00860000_od.cpp#L5984`) (tentativo)
- #10 `f_86C160+0x4940` `??0FUN_0086c160@@QAE@HH@Z` (`../../fnv_decomp/src/staging/blk_00860000_od.cpp#L4130`) (tentativo)
- #11 `f_86A850+0x9d78` `main` (`../../fnv_decomp/src/fallout/misc/main.cpp#L5745`)
- #12 `f_ECC4DB+0x1d18` Sin correspondencia

## f_8367D50 · display-enumeration-launch.log (`../display-enumeration-launch.log#L392167`)

CRASH: signal 11 code 2 at address 0x6b3941400d (thread 9635)

PC nativo `libmain.so+0x159775bc` · Dirección de acceso en el juego `0xd`

- #05 `f_8367D50+0x120` d3dx9 (tabla del port)
- #06 `f_821D991+0x2ec` d3dx9 (tabla del port)
- #07 `f_8226ECE+0x16e8` d3dx9 (tabla del port)
- #08 `f_820D1D5+0x1374` d3dx9 (tabla del port)
- #09 `f_821025E+0x5674` d3dx9 (tabla del port)
- #10 `f_8211266+0x928` d3dx9 (tabla del port)
- #11 `f_EE6E1C+0x120` `D3DXCreateTextureFromFileInMemory_00ee6e1c` (`../../fnv_decomp/src/unmapped/d3dx9shader.cpp#L89`) (tentativo)
- #12 `f_E68A80+0x2e30` `LoadFromFilename` (`../../fnv_decomp/src/staging/blk_00e60000_o2.cpp#L9495`) (tentativo)
- #13 `f_E68EF0+0xc68` `NiXenonSourceTextureData::Create` (`../../fnv_decomp/src/gamebryo2.2/corelibs/niconsolerenderer/niconsolepersistentsrctexturerendererdata.cpp#L6920`)
- #14 `f_E6DC40+0x3e8` `NiDX9Renderer_CreateSourceTexture` (`../../fnv_decomp/src/gamebryo2.2/corelibs/niconsolerenderer/niconsolerenderer.cpp#L946`) (tentativo)
- #15 `f_A5F8B0+0x810` `NiSourceTexture::CreateRendererData` (`../../fnv_decomp/src/staging/blk_00a40000_o2.cpp#L4125`)
- #16 `f_A5FD70+0xd00` `Create` (`../../fnv_decomp/src/gamebryo2.2/corelibs/nimain/nisourcetexture.cpp#L25`) (tentativo)
- #17 `f_B55840+0xaf8` `BSShaderManager::GetTexture` (`../../fnv_decomp/src/bsshader/bsshadermanager.cpp#L218`)
- #18 `f_BB89B0+0x62c` `SetupScanlineDistortion` (`../../fnv_decomp/src/bsshader/imagespaceeffectinterface.cpp#L327`) (tentativo)
- #19 `f_B8B360+0x2c0` `ImageSpaceManager::SetupEffects` (`../../fnv_decomp/src/bsshader/imagespacemanager.cpp#L263`)
- #20 `f_B977D0+0x5c8` `ImageSpaceManager::Initialize` (`../../fnv_decomp/src/bsshader/imagespacemanager.cpp#L1432`)
- #21 `f_B97A80+0xb70` `??0FUN_00b97a80@@QAE@XZ` (`../../fnv_decomp/src/bsshader/bstexturemanager_o2_variant.cpp#L672`) (tentativo)
- #22 `f_B57420+0x1524` `BSShaderManager::Initialize` (`../../fnv_decomp/src/bsshader/bsshadermanager.cpp#L3973`)
- #23 `f_86D590+0x100c` `Main::InitSceneGraph` (`../../fnv_decomp/src/fallout/misc/main.cpp#L14450`)
- #24 `f_86A850+0xaff0` `main` (`../../fnv_decomp/src/fallout/misc/main.cpp#L5745`)
- #25 `f_ECC4DB+0x1d18` Sin correspondencia

## f_BCA980 · fnv-error-pixel7.log (`../fnv-error-pixel7.log#L518044`)

CRASH: signal 6 code -1 at address 0x288d00001b52 (thread 7027)

PC nativo `libc.so+0x789f0` · Dirección de acceso en el juego `desconocida`

- #05 `f_BCA980+0xff4` `SetupMaterial` (`../../fnv_decomp/src/bsshader/tileshader.cpp#L1046`) (tentativo)
- #06 `f_B98E80+0x1a78` `DrawGeometryPass` (`../../fnv_decomp/src/bsshader/bsbatchrenderer.cpp#L1486`) (tentativo)
- #07 `f_B994F0+0x130c` `BSBatchRenderer::RenderPassImmediately` (`../../fnv_decomp/src/bsshader/bsbatchrenderer.cpp#L1188`)
- #08 `f_B64F90+0x4cc` `BSShaderAccumulator_RenderTiles` (`../../fnv_decomp/src/bsshader/bsshaderaccumulator.cpp#L809`) (tentativo)
- #09 `f_B65E80+0x354` `BSShaderAccumulator::FinishAccumulating_Interface` (`../../fnv_decomp/src/bsshader/bsshaderaccumulator.cpp#L448`)
- #10 `f_B66520+0x564` `ApplyRenderMode` (`../../fnv_decomp/src/staging/blk_00b60000_o2.cpp#L567`) (tentativo)
- #11 `f_B6C0D0+0x6b4` `BSShaderUtil::RenderScene` (`../../fnv_decomp/src/bsshader/bsshaderutil.cpp#L78`)
- #12 `f_7134D0+0x3f94` `InterfaceManager::DrawInterface_Screen` (`../../fnv_decomp/src/fallout/interface/interfacemanager.cpp#L6630`)
- #13 `f_713FB0+0x47f0` `RenderMenu` (`../../fnv_decomp/src/fallout/interface/interfacemanager.cpp#L11255`) (tentativo)
- #14 `f_78D080+0x1d7c` `LoadingMenu::ShowChanges` (`../../fnv_decomp/src/fallout/interface/menus/loadingmenu.cpp#L814`)
- #15 `f_7890E0+0x82f8` `LoadingMenu::_Create` (`../../fnv_decomp/src/fallout/interface/menus/loadingmenu.cpp#L1114`)
- #16 `f_788CC0+0x1fec` `LoadingMenu::Create` (`../../fnv_decomp/src/fallout/interface/menus/loadingmenu.cpp#L2253`)
- #17 `f_705E00+0x330` `Interface::CreateLoadingMenu` (`../../fnv_decomp/src/fallout/interface/interface.cpp#L387`)
- #18 `f_457D70+0x15e8` `TES::ShowLoadingMenu` (`../../fnv_decomp/src/fallout_shared/tes.cpp#L7992`)
- #19 `f_93D500+0x4c8` `PlayerCharacter::ClearCellsIfTargetNotLoaded` (`../../fnv_decomp/src/fallout/ai/playercharacter.cpp#L9663`)
- #20 `f_93CCE0+0x8c8` `PlayerCharacter::PositionPlayerExterior` (`../../fnv_decomp/src/fallout/ai/playercharacter.cpp#L8532`)
- #21 `f_93BEA0+0xc1c` `PlayerCharacter::HandlePositionPlayerRequest` (`../../fnv_decomp/src/fallout/ai/playercharacter.cpp#L6921`)
- #22 `f_86F940+0x1a8` `Main::OnIdle_UpdatePlayer` (`../../fnv_decomp/src/fallout/misc/main.cpp#L13675`)
- #23 `f_86E650+0x18b4` `Main::OnIdle` (`../../fnv_decomp/src/fallout/misc/main.cpp#L8151`)
- #24 `f_86A850+0x10fa0` `main` (`../../fnv_decomp/src/fallout/misc/main.cpp#L5745`)
- #25 `f_ECC4DB+0x1d18` Sin correspondencia

## f_68F320 · goodsprings-cleanup-live.log (`../goodsprings-cleanup-live.log#L643451`)

CRASH: signal 11 code 2 at address 0x6b3a24a008 (thread 3820)

PC nativo `libmain.so+0x8137468` · Dirección de acceso en el juego `0x8`

- #03 `f_68F320+0x128` `NavMeshInfo_GetDisabled` (`../../fnv_decomp/src/fallout_shared/pathfinding/navmesh.cpp#L229`) (tentativo) **(PC del fallo)**
- #04 `f_69AD00+0x1ac` `ResolveNavMesh` (`../../fnv_decomp/src/fallout_shared/pathfinding/navmeshinfo_h_unit.cpp`) (tentativo)
- #05 `f_6D9480+0x2730` `IsPathingLocationClear` (`../../fnv_decomp/src/fallout_shared/pathfinding/pathfind.cpp#L6084`) (tentativo)
- #06 `f_6A90A0+0xe5c` `NavMeshSearchClosePoint::IsGoalNode` (`../../fnv_decomp/src/fallout_shared/pathfinding/navmeshsearchclosepoint.cpp#L302`)
- #07 `f_6A8010+0x8a8` `ComputePath` (`../../fnv_decomp/src/fallout_shared/pathfinding/astarsearch_h_unit.cpp`) (tentativo)
- #08 `f_6A7D60+0x5c4` `Search` (`../../fnv_decomp/src/fallout_shared/pathfinding/astarsearch_h_unit.cpp`) (tentativo)
- #09 `f_6A8B60+0x1c64` `NavMeshSearchClosePoint::BuildNodePath` (`../../fnv_decomp/src/fallout_shared/pathfinding/navmeshsearchclosepoint.cpp#L90`)
- #10 `f_6D34D0+0x118c` `Pathing::FindClosePointViaNavMesh` (`../../fnv_decomp/src/fallout_shared/pathfinding/pathfind_ctxr_variant.cpp#L594`)
- #11 `f_6D33C0+0x1ec` `GetObjectPosition` (`../../fnv_decomp/src/fallout/ai/sandboxpackage.cpp#L1063`) (tentativo)
- #12 `f_8ED420+0x8b54` `vfn_84c` (`../../fnv_decomp/src/fallout/ai/highprocess.cpp#L18206`) (tentativo)
- #13 `f_929FC0+0x8cbc` `UpdatePackageState` (`../../fnv_decomp/src/fallout/ai/middlehighprocess.cpp#L28578`) (tentativo)
- #14 `f_8EEEC0+0x1ff74` `Update` (`../../fnv_decomp/src/fallout/ai/highprocess.cpp#L26560`) (tentativo)
- #15 `f_886360+0x4d14` `Actor::Process` (`../../fnv_decomp/src/fallout/ai/actor.cpp#L131142`)
- #16 `f_96BCD0+0x1c78` `MiddleHighProcess::CalculateLightValue` (`../../fnv_decomp/src/fallout/ai/processlists.cpp#L1407`)
- #17 `f_8C7DA0+0x1ad4` `AILinearTaskThreadManager::AIThread1TaskFunc` (`../../fnv_decomp/src/fallout/ai/ailineartaskthreadmanager.cpp#L843`)
- #18 `f_8C7190+0x254` `ExecuteTask` (`../../fnv_decomp/src/bsshader/mtrenderingsystem.cpp#L9`) (tentativo)
- #19 `f_8C7720+0x5dc` `BSLinearTaskThread::ThreadProc` (`../../fnv_decomp/src/bscore/bslineartaskthread_h_unit.cpp#L4`)
- #20 `f_AA64D0+0x1f4` `RunThreadProc` (`../../fnv_decomp/src/bscore/console/bsthread_console.cpp#L69`) (tentativo)

## f_C3C930 · goodsprings-entries-live.log (`../goodsprings-entries-live.log#L603343`)

CRASH: signal 11 code 2 at address 0x6b3e7ec000 (thread 2756)

PC nativo `libmain.so+0xf6fe9bc` · Dirección de acceso en el juego `0x0`

- #03 `f_C3C930+0xf8c` `QueuedFile::CheckFinished` (`../../fnv_decomp/src/bsmain/queuedfiles.cpp#L396`) **(PC del fallo)**
- #04 `f_43C610+0x248` `RunVirtualMethod28` (`../../fnv_decomp/src/fallout_shared/modelloader.cpp#L1136`) (tentativo)
- #05 `f_43C550+0x1304` `QueuedTexture::Finish` (`../../fnv_decomp/src/fallout_shared/modelloader.cpp#L3617`)
- #06 `f_C3FCA0+0x270` `ProcessStateTransitionFourToFive_00c3fca0` (`../../fnv_decomp/src/staging/blk_00c20000_od.cpp#L509`) (tentativo)
- #07 `f_C410B0+0x1a08` `BSTaskManagerThread<__int64>::ThreadUpdate` (`../../fnv_decomp/src/staging/blk_00c40000_od_ob1_variant.cpp#L18060`)
- #08 `f_C42DA0+0x378` `BSTaskThread_ThreadProc` (`../../fnv_decomp/src/staging/blk_00c40000_od.cpp#L83`) (tentativo)

## f_713E20 · goodsprings-guard-crash.log (`../goodsprings-guard-crash.log#L511734`)

CRASH: signal 11 code 2 at address 0x6c3a24f000 (thread 32183)

PC nativo `libmain.so+0x8be179c` · Dirección de acceso en el juego `desconocida`

- #03 `f_713E20+0x83c` `InterfaceManager::UpdateTileModels` (`../../fnv_decomp/src/fallout/interface/interfacemanager.cpp#L12970`) **(PC del fallo)**
- #04 `f_A04200+0x1a20` `Tile::UpdateAll` (`../../fnv_decomp/src/bsmenu/tile_ob1_variant.cpp#L2595`)
- #05 `f_A04200+0x1568` `Tile::UpdateAll` (`../../fnv_decomp/src/bsmenu/tile_ob1_variant.cpp#L2595`)
- #06 `f_78D080+0x1258` `LoadingMenu::ShowChanges` (`../../fnv_decomp/src/fallout/interface/menus/loadingmenu.cpp#L814`)
- #07 `f_7890E0+0x82f8` `LoadingMenu::_Create` (`../../fnv_decomp/src/fallout/interface/menus/loadingmenu.cpp#L1114`)
- #08 `f_788CC0+0x1fec` `LoadingMenu::Create` (`../../fnv_decomp/src/fallout/interface/menus/loadingmenu.cpp#L2253`)
- #09 `f_705E00+0x330` `Interface::CreateLoadingMenu` (`../../fnv_decomp/src/fallout/interface/interface.cpp#L387`)
- #10 `f_457D70+0x15e8` `TES::ShowLoadingMenu` (`../../fnv_decomp/src/fallout_shared/tes.cpp#L7992`)
- #11 `f_93D500+0x4c8` `PlayerCharacter::ClearCellsIfTargetNotLoaded` (`../../fnv_decomp/src/fallout/ai/playercharacter.cpp#L9663`)
- #12 `f_93CCE0+0x8c8` `PlayerCharacter::PositionPlayerExterior` (`../../fnv_decomp/src/fallout/ai/playercharacter.cpp#L8532`)
- #13 `f_93BEA0+0xc1c` `PlayerCharacter::HandlePositionPlayerRequest` (`../../fnv_decomp/src/fallout/ai/playercharacter.cpp#L6921`)
- #14 `f_86F940+0x1a8` `Main::OnIdle_UpdatePlayer` (`../../fnv_decomp/src/fallout/misc/main.cpp#L13675`)
- #15 `f_86E650+0x18b4` `Main::OnIdle` (`../../fnv_decomp/src/fallout/misc/main.cpp#L8151`)
- #16 `f_86A850+0x10fa0` `main` (`../../fnv_decomp/src/fallout/misc/main.cpp#L5745`)
- #17 `f_ECC4DB+0x1d18` Sin correspondencia

## f_A59C60 · goodsprings-previous.log (`../goodsprings-previous.log#L734953`)

CRASH: signal 11 code 2 at address 0x6b3b1910a4 (thread 27233)

PC nativo `libmain.so+0xcef699c` · Dirección de acceso en el juego `0xa4`

- #03 `f_A59C60+0xfc` `NiAVObject_Update` (`../../fnv_decomp/src/staging/blk_00a40000_o2.cpp#L1616`) (tentativo) **(PC del fallo)**
- #04 `f_713E20+0x8c8` `InterfaceManager::UpdateTileModels` (`../../fnv_decomp/src/fallout/interface/interfacemanager.cpp#L12970`)
- #05 `f_A04200+0x1a20` `Tile::UpdateAll` (`../../fnv_decomp/src/bsmenu/tile_ob1_variant.cpp#L2595`)
- #06 `f_A04200+0x1568` `Tile::UpdateAll` (`../../fnv_decomp/src/bsmenu/tile_ob1_variant.cpp#L2595`)
- #07 `f_78D080+0x1258` `LoadingMenu::ShowChanges` (`../../fnv_decomp/src/fallout/interface/menus/loadingmenu.cpp#L814`)
- #08 `f_7890E0+0x82f8` `LoadingMenu::_Create` (`../../fnv_decomp/src/fallout/interface/menus/loadingmenu.cpp#L1114`)
- #09 `f_788CC0+0x1fec` `LoadingMenu::Create` (`../../fnv_decomp/src/fallout/interface/menus/loadingmenu.cpp#L2253`)
- #10 `f_705E00+0x330` `Interface::CreateLoadingMenu` (`../../fnv_decomp/src/fallout/interface/interface.cpp#L387`)
- #11 `f_457D70+0x15e8` `TES::ShowLoadingMenu` (`../../fnv_decomp/src/fallout_shared/tes.cpp#L7992`)
- #12 `f_93D500+0x4c8` `PlayerCharacter::ClearCellsIfTargetNotLoaded` (`../../fnv_decomp/src/fallout/ai/playercharacter.cpp#L9663`)
- #13 `f_93CCE0+0x8c8` `PlayerCharacter::PositionPlayerExterior` (`../../fnv_decomp/src/fallout/ai/playercharacter.cpp#L8532`)
- #14 `f_93BEA0+0xc1c` `PlayerCharacter::HandlePositionPlayerRequest` (`../../fnv_decomp/src/fallout/ai/playercharacter.cpp#L6921`)
- #15 `f_86F940+0x1a8` `Main::OnIdle_UpdatePlayer` (`../../fnv_decomp/src/fallout/misc/main.cpp#L13675`)
- #16 `f_86E650+0x18b4` `Main::OnIdle` (`../../fnv_decomp/src/fallout/misc/main.cpp#L8151`)
- #17 `f_86A850+0x10fa0` `main` (`../../fnv_decomp/src/fallout/misc/main.cpp#L5745`)
- #18 `f_ECC4DB+0x1d18` Sin correspondencia

## f_559450 · goodsprings-sentinel-live.log (`../goodsprings-sentinel-live.log#L497257`)

CRASH: signal 11 code 2 at address 0x6b3817852c (thread 1511)

PC nativo `libmain.so+0x669f9e0` · Dirección de acceso en el juego `0x52c`

- #03 `f_559450+0x120` `Modelloader_GetReferencedThis` (`../../fnv_decomp/src/fallout_shared/modelloader.cpp#L3420`) (tentativo) **(PC del fallo)**
- #04 `f_56C7F0+0x1c8` `GetModel_0056c7f0` (`../../fnv_decomp/src/fallout_shared/tesobjectrefr.cpp#L10096`) (tentativo)
- #05 `f_713E20+0x524` `InterfaceManager::UpdateTileModels` (`../../fnv_decomp/src/fallout/interface/interfacemanager.cpp#L12970`)
- #06 `f_A04200+0x1a20` `Tile::UpdateAll` (`../../fnv_decomp/src/bsmenu/tile_ob1_variant.cpp#L2595`)
- #07 `f_A04200+0x1568` `Tile::UpdateAll` (`../../fnv_decomp/src/bsmenu/tile_ob1_variant.cpp#L2595`)
- #08 `f_78D080+0x1258` `LoadingMenu::ShowChanges` (`../../fnv_decomp/src/fallout/interface/menus/loadingmenu.cpp#L814`)
- #09 `f_7890E0+0x82f8` `LoadingMenu::_Create` (`../../fnv_decomp/src/fallout/interface/menus/loadingmenu.cpp#L1114`)
- #10 `f_788CC0+0x1fec` `LoadingMenu::Create` (`../../fnv_decomp/src/fallout/interface/menus/loadingmenu.cpp#L2253`)
- #11 `f_705E00+0x330` `Interface::CreateLoadingMenu` (`../../fnv_decomp/src/fallout/interface/interface.cpp#L387`)
- #12 `f_457D70+0x15e8` `TES::ShowLoadingMenu` (`../../fnv_decomp/src/fallout_shared/tes.cpp#L7992`)
- #13 `f_93D500+0x4c8` `PlayerCharacter::ClearCellsIfTargetNotLoaded` (`../../fnv_decomp/src/fallout/ai/playercharacter.cpp#L9663`)
- #14 `f_93CCE0+0x8c8` `PlayerCharacter::PositionPlayerExterior` (`../../fnv_decomp/src/fallout/ai/playercharacter.cpp#L8532`)
- #15 `f_93BEA0+0xc1c` `PlayerCharacter::HandlePositionPlayerRequest` (`../../fnv_decomp/src/fallout/ai/playercharacter.cpp#L6921`)
- #16 `f_86F940+0x1a8` `Main::OnIdle_UpdatePlayer` (`../../fnv_decomp/src/fallout/misc/main.cpp#L13675`)
- #17 `f_86E650+0x18b4` `Main::OnIdle` (`../../fnv_decomp/src/fallout/misc/main.cpp#L8151`)
- #18 `f_86A850+0x10fa0` `main` (`../../fnv_decomp/src/fallout/misc/main.cpp#L5745`)
- #19 `f_ECC4DB+0x1d18` Sin correspondencia

## libGLES_mali.so · heap-guard-launch.log (`../heap-guard-launch.log#L464459`)

CRASH: signal 11 code 1 at address 0x50 (thread 10009)

PC nativo `libGLES_mali.so+0x1df955c` · Dirección de acceso en el juego `desconocida`


## f_830B30 · mali-clipdistance-launch.log (`../mali-clipdistance-launch.log#L4570`)

CRASH: signal 11 code 2 at address 0x6b36a4d000 (thread 13621)

PC nativo `libmain.so+0xa3c7a04` · Dirección de acceso en el juego `0x0`

- #03 `f_830B30+0x2d64` `FalloutAudioMedia::ThreadProc` (`../../fnv_decomp/src/staging/blk_00820000_od.cpp#L3129`) **(PC del fallo)**
- #04 `f_82F7B0+0x59c` ``anonymous namespace'::FAMThread::ThreadProc` (`../../fnv_decomp/src/fallout/audio/falloutaudiomedia.cpp#L136`)
- #05 `f_AA64D0+0x20c` `RunThreadProc` (`../../fnv_decomp/src/bscore/console/bsthread_console.cpp#L69`) (tentativo)

## libGLES_mali.so · mali-fragment-variant.log (`../mali-fragment-variant.log#L2382`)

CRASH: signal 11 code 1 at address 0x50 (thread 13301)

PC nativo `libGLES_mali.so+0x1df955c` · Dirección de acceso en el juego `desconocida`


## libGLES_mali.so · mali-no-overlay-launch.log (`../mali-no-overlay-launch.log#L2392`)

CRASH: signal 11 code 1 at address 0x50 (thread 11534)

PC nativo `libGLES_mali.so+0x1df955c` · Dirección de acceso en el juego `desconocida`


## libGLES_mali.so · mali-pipeline-launch.log (`../mali-pipeline-launch.log#L2389`)

CRASH: signal 11 code 1 at address 0x50 (thread 11006)

PC nativo `libGLES_mali.so+0x1df955c` · Dirección de acceso en el juego `desconocida`


## libGLES_mali.so · mali-serialized-launch.log (`../mali-serialized-launch.log#L2386`)

CRASH: signal 11 code 1 at address 0x50 (thread 11891)

PC nativo `libGLES_mali.so+0x1df955c` · Dirección de acceso en el juego `desconocida`


## libGLES_mali.so · mali-shader-capture.log (`../mali-shader-capture.log#L2389`)

CRASH: signal 11 code 1 at address 0x50 (thread 12530)

PC nativo `libGLES_mali.so+0x1df955c` · Dirección de acceso en el juego `desconocida`


## libGLES_mali.so · mali-test-launch.log (`../mali-test-launch.log#L2380`)

CRASH: signal 11 code 1 at address 0x50 (thread 10418)

PC nativo `libGLES_mali.so+0x1df955c` · Dirección de acceso en el juego `desconocida`


## f_A22660 · mouse-swap-launch.log (`../mouse-swap-launch.log#L168784`)

CRASH: signal 6 code -1 at address 0x288d000021c5 (thread 8673)

PC nativo `libc.so+0x789f0` · Dirección de acceso en el juego `desconocida`

- #05 `f_A22660+0x2514` `Controls::Controls` (`../../fnv_decomp/src/staging/blk_00a20000_od_ob1_variant.cpp#L6134`)
- #06 `f_86C790+0x69c` `CreateC790Manager` (`../../fnv_decomp/src/staging/blk_00860000_od.cpp#L5984`) (tentativo)
- #07 `f_86C160+0x4940` `??0FUN_0086c160@@QAE@HH@Z` (`../../fnv_decomp/src/staging/blk_00860000_od.cpp#L4130`) (tentativo)
- #08 `f_86A850+0x9d78` `main` (`../../fnv_decomp/src/fallout/misc/main.cpp#L5745`)
- #09 `f_ECC4DB+0x1d18` Sin correspondencia

## f_94AE40 · o2-load-repeat-previous.log (`../o2-load-repeat-previous.log#L701`)

CRASH: signal 11 code 2 at address 0x71acd1708c (thread 6006)

PC nativo `libmain.so+0x43bd184` · Dirección de acceso en el juego `0x8c`

- #03 `f_94AE40+0xb14` `PlayerCharacter::UpdateCamera` (`../../fnv_decomp/src/fallout/ai/playercharacter.cpp#L18834`) **(PC del fallo)**
- #04 `f_95C730+0x5bc` `PlayerCharacter::FinishLoadGame` (`../../fnv_decomp/src/fallout/ai/playercharacter.cpp#L35727`)
- #05 `f_8492B0+0x83c` `BGSSaveLoadGame::InitForms` (`../../fnv_decomp/src/fallout/misc/saveload/bgssaveloadgame.cpp#L2410`)
- #06 `f_847DF0+0x3950` `BGSSaveLoadGame::LoadGame` (`../../fnv_decomp/src/fallout/misc/saveload/bgssaveloadgame.cpp#L2120`)
- #07 `f_850760+0x378` `BGSSaveLoadManager::LoadGame` (`../../fnv_decomp/src/fallout/misc/saveload/bgssaveloadmanager.cpp#L355`)
- #08 `f_8467B0+0xc0` `LoadSaveEntry` (`../../fnv_decomp/src/fallout/misc/saveload/bgssaveloadfile.cpp#L251`) (tentativo)
- #09 `f_7D3190+0x75c` `HandleSaveLoadMenuAction` (`../../fnv_decomp/src/fallout/interface/menus/startmenu.cpp#L2217`) (tentativo)
- #10 `f_7CE9B0+0x1870` `StartMenu::DoClick` (`../../fnv_decomp/src/fallout/interface/menus/startmenu.cpp#L5306`)
- #11 `f_70F6E0+0x2584` `HandleGamepadButton` (`../../fnv_decomp/src/fallout/interface/interfacemanager.cpp#L5116`) (tentativo)
- #12 `f_70C4A0+0x7f18` `InterfaceManager::Idle` (`../../fnv_decomp/src/fallout/interface/interfacemanager.cpp#L2526`)
- #13 `f_702810+0x168` `Interface::Idle` (`../../fnv_decomp/src/fallout/interface/interface.cpp#L797`)
- #14 `f_86FD70+0xa4` `TESMain_OnIdle_DoInterfaceIdle` (`../../fnv_decomp/src/fallout/misc/main.cpp#L862`) (tentativo)
- #15 `f_86E650+0x2604` `Main::OnIdle` (`../../fnv_decomp/src/fallout/misc/main.cpp#L8151`)
- #16 `f_86A850+0x4624` `main` (`../../fnv_decomp/src/fallout/misc/main.cpp#L5745`)
- #17 `f_ECC4DB+0x818` Sin correspondencia

## f_94AE40 · o2-load-repeat-runtime.log (`../o2-load-repeat-runtime.log#L703`)

CRASH: signal 11 code 2 at address 0x71aa2ee08c (thread 6194)

PC nativo `libmain.so+0x43bd184` · Dirección de acceso en el juego `0x8c`

- #03 `f_94AE40+0xb14` `PlayerCharacter::UpdateCamera` (`../../fnv_decomp/src/fallout/ai/playercharacter.cpp#L18834`) **(PC del fallo)**
- #04 `f_95C730+0x5bc` `PlayerCharacter::FinishLoadGame` (`../../fnv_decomp/src/fallout/ai/playercharacter.cpp#L35727`)
- #05 `f_8492B0+0x83c` `BGSSaveLoadGame::InitForms` (`../../fnv_decomp/src/fallout/misc/saveload/bgssaveloadgame.cpp#L2410`)
- #06 `f_847DF0+0x3950` `BGSSaveLoadGame::LoadGame` (`../../fnv_decomp/src/fallout/misc/saveload/bgssaveloadgame.cpp#L2120`)
- #07 `f_850760+0x378` `BGSSaveLoadManager::LoadGame` (`../../fnv_decomp/src/fallout/misc/saveload/bgssaveloadmanager.cpp#L355`)
- #08 `f_8467B0+0xc0` `LoadSaveEntry` (`../../fnv_decomp/src/fallout/misc/saveload/bgssaveloadfile.cpp#L251`) (tentativo)
- #09 `f_7D3190+0x75c` `HandleSaveLoadMenuAction` (`../../fnv_decomp/src/fallout/interface/menus/startmenu.cpp#L2217`) (tentativo)
- #10 `f_7CE9B0+0x1870` `StartMenu::DoClick` (`../../fnv_decomp/src/fallout/interface/menus/startmenu.cpp#L5306`)
- #11 `f_70F6E0+0x2584` `HandleGamepadButton` (`../../fnv_decomp/src/fallout/interface/interfacemanager.cpp#L5116`) (tentativo)
- #12 `f_70C4A0+0x7f18` `InterfaceManager::Idle` (`../../fnv_decomp/src/fallout/interface/interfacemanager.cpp#L2526`)
- #13 `f_702810+0x168` `Interface::Idle` (`../../fnv_decomp/src/fallout/interface/interface.cpp#L797`)
- #14 `f_86FD70+0xa4` `TESMain_OnIdle_DoInterfaceIdle` (`../../fnv_decomp/src/fallout/misc/main.cpp#L862`) (tentativo)
- #15 `f_86E650+0x2604` `Main::OnIdle` (`../../fnv_decomp/src/fallout/misc/main.cpp#L8151`)
- #16 `f_86A850+0x4624` `main` (`../../fnv_decomp/src/fallout/misc/main.cpp#L5745`)
- #17 `f_ECC4DB+0x818` Sin correspondencia

## f_7B5390 · adaptive-1797299591.log (`../pixel-bench/adaptive-1797299591.log#L3890`)

CRASH: signal 11 code 2 at address 0x74b26f2000 (thread 29038)

PC nativo `libmain.so+0x3a68fa0` · Dirección de acceso en el juego `0x0`

- #03 `f_7B5390+0x60` `PopFrontScript` (`../../fnv_decomp/src/fallout_shared/facegen/bsfacegenanimationdata.cpp#L448`) (tentativo) **(PC del fallo)**
- #04 `f_A07580+0x1c8` `Tile::GetNextDirtyTile` (`../../fnv_decomp/src/bsmenu/tile_ob1_variant.cpp#L2680`)
- #05 `f_A04200+0x260` `Tile::UpdateAll` (`../../fnv_decomp/src/bsmenu/tile_ob1_variant.cpp#L2595`)
- #06 `f_713C70+0x3d4` `InterfaceManager::LastMinuteUpdate` (`../../fnv_decomp/src/fallout/interface/interfacemanager.cpp#L4758`)
- #07 `f_713F00+0x1ac` `InterfaceManager::Accumulate` (`../../fnv_decomp/src/fallout/interface/interfacemanager.cpp#L4822`)
- #08 `f_702870+0x1b8` `Interface::Accumulate` (`../../fnv_decomp/src/fallout/interface/interface.cpp#L837`)
- #09 `f_875FD0+0x368` `Main::DrawWorld_ImageSpace` (`../../fnv_decomp/src/fallout/misc/main.cpp#L10360`)
- #10 `f_870BD0+0x1930` `TESMain_DrawWorldStandard` (`../../fnv_decomp/src/fallout/misc/main.cpp#L12878`) (tentativo)
- #11 `f_8706B0+0x418` `Main::DrawWorld` (`../../fnv_decomp/src/fallout/misc/main.cpp#L1007`)
- #12 `f_86FF70+0x13cc` `Main::Swap` (`../../fnv_decomp/src/fallout/misc/main.cpp#L12567`)
- #13 `f_86E650+0x2cf8` `Main::OnIdle` (`../../fnv_decomp/src/fallout/misc/main.cpp#L8151`)
- #14 `f_86A850+0x4624` `main` (`../../fnv_decomp/src/fallout/misc/main.cpp#L5745`)
- #15 `f_ECC4DB+0x818` Sin correspondencia

## f_BE08C0 · cell-20261214-132733.log (`../pixel-bench/cell-20261214-132733.log#L78676`)

CRASH: signal 11 code 2 at address 0x74ad7a0000 (thread 7921)

PC nativo `libmain.so+0x5275ae4` · Dirección de acceso en el juego `0x0`

- #-1 `f_BE08C0+0x94` `DispatchSubTarget` (`../../fnv_decomp/src/staging/blk_00be0000_o2.cpp#L112`) (tentativo) **(PC del fallo)**

## f_B63E90 · cell-20261214-132733.log (`../pixel-bench/cell-20261214-132733.log#L78692`)

CRASH: signal 11 code 2 at address 0x74ad7a4d80 (thread 7886)

PC nativo `libmain.so+0x4f25dec` · Dirección de acceso en el juego `0x4d80`

- #03 `f_B63E90+0xcc` `ReleasePoolNodes` (`../../fnv_decomp/src/unmapped/bstpersistentlist.cpp#L29`) (tentativo) **(PC del fallo)**
- #03 `f_BE08C0+0x94` `DispatchSubTarget` (`../../fnv_decomp/src/staging/blk_00be0000_o2.cpp#L112`) (tentativo)
- #04 `f_B9A410+0x1a8` `BSBatchRenderer::GeometryGroup::~GeometryGroup` (`../../fnv_decomp/src/bsshader/bsbatchrenderer.cpp#L48`)
- #05 `f_B64F20+0x118` `BSBatchRenderer::ClearAlphaLists` (`../../fnv_decomp/src/bsshader/bsshaderaccumulator.cpp#L200`)
- #06 `f_B650C0+0x55c` `UpdatePasses` (`../../fnv_decomp/src/bsshader/bsshaderaccumulator.cpp#L1541`) (tentativo)
- #07 `f_B65C60+0x5d0` `BSShaderAccumulator::FinishAccumulating_Standard_PostResolveDepth` (`../../fnv_decomp/src/bsshader/bsshaderaccumulator.cpp#L1105`)
- #08 `f_B66570+0x78` `BSShaderAccumulator::FinishAccumulatingPostResolveDepth` (`../../fnv_decomp/src/staging/blk_00b60000_o2.cpp#L313`)
- #04 `f_A80A10+0x43c` `NiGeometry::ProcessClone` (`../../fnv_decomp/src/gamebryo2.2/corelibs/nimain/nigeometry.cpp#L347`)
- #09 `f_873200+0x424c` `Main::DrawWorld_DrawScene` (`../../fnv_decomp/src/fallout/misc/main.cpp#L11444`)
- #05 `f_A5DCE0+0x1c8` `NiNode::ProcessClone` (`../../fnv_decomp/src/gamebryo2.2/corelibs/nimain/ninode.cpp#L450`)
- #10 `f_870BD0+0xd20` `TESMain_DrawWorldStandard` (`../../fnv_decomp/src/fallout/misc/main.cpp#L12878`) (tentativo)
- #11 `f_8706B0+0x418` `Main::DrawWorld` (`../../fnv_decomp/src/fallout/misc/main.cpp#L1007`)
- #06 `f_A5D2C0+0x134` `CloneObject` (`../../fnv_decomp/src/staging/blk_00a40000_o2.cpp#L1845`) (tentativo)
- #12 `f_86FF70+0x13cc` `Main::Swap` (`../../fnv_decomp/src/fallout/misc/main.cpp#L12567`)
- #13 `f_86E650+0x2cf8` `Main::OnIdle` (`../../fnv_decomp/src/fallout/misc/main.cpp#L8151`)
- #14 `f_86A850+0x4624` `main` (`../../fnv_decomp/src/fallout/misc/main.cpp#L5745`)
- #07 `f_50EE50+0x290c` `TESBoundObject::Clone3D` (`../../fnv_decomp/src/fallout_shared/tesobject.cpp#L2546`)
- #15 `f_ECC4DB+0x818` Sin correspondencia
- #08 `f_50EE20+0xc0` `TESBoundObject_Clone3D` (`../../fnv_decomp/src/fallout_shared/tesobject.cpp#L549`) (tentativo)
- #09 `f_56B2D0+0xc08` `TESObjectREFR::Load3D` (`../../fnv_decomp/src/fallout_shared/tesobjectrefr.cpp#L29230`)
- #10 `f_440A90+0x338` `QueuedReference::BackgroundClone` (`../../fnv_decomp/src/fallout_shared/modelloader.cpp#L7198`)
- #11 `f_442350+0xa9c` `BackgroundCloneThread::ThreadUpdate` (`../../fnv_decomp/src/fallout_shared/modelloader.cpp#L7720`)
- #12 `f_C42DA0+0xf4` `BSTaskThread_ThreadProc` (`../../fnv_decomp/src/staging/blk_00c40000_od.cpp#L83`) (tentativo)

## f_4019A0 · cell-20261214-133826.log (`../pixel-bench/cell-20261214-133826.log#L1252`)

CRASH: signal 11 code 2 at address 0x74af2bb054 (thread 10376)

PC nativo `libmain.so+0x7452c20` · Dirección de acceso en el juego `0x54`

- #05 `f_4019A0+0xb4` `WaitForSingleObjectEx` (`../../fnv_decomp/src/fallout_shared/bgsdehydration.cpp#L320`)
- #06 `f_44DD60+0x84` `BSTask_int64_DecRefCount` (`../../fnv_decomp/src/fallout_shared/modelloader.cpp#L3248`) (tentativo)
- #07 `f_C3D980+0x114` `BSSimpleArray_NiPointer_QueuedFile_1024_Clear` (`../../fnv_decomp/src/staging/blk_00c20000_od_ob1_variant.cpp#L3890`) (tentativo)
- #08 `f_C3D380+0x138` `QueuedChildren::`scalar deleting destructor'` (`../../fnv_decomp/src/staging/blk_00c20000_od.cpp#L455`)
- #09 `f_C3C620+0x154` `QueuedFile::~QueuedFile` (`../../fnv_decomp/src/staging/blk_00c20000_od_ob1_variant.cpp#L3331`)
- #10 `f_C3D3E0+0x78` `FUN_00c3d3e0` (`../../fnv_decomp/src/staging/blk_00c20000_od.cpp#L1773`) (tentativo)
- #11 `f_44DD60+0x144` `BSTask_int64_DecRefCount` (`../../fnv_decomp/src/fallout_shared/modelloader.cpp#L3248`) (tentativo)
- #12 `f_6F74F0+0x9c` `AssignTaskReference` (`../../fnv_decomp/src/fallout/ai/middlehighprocess.cpp#L401`) (tentativo)
- #13 `f_91E100+0x1720` `MiddleHighProcess::SetCurrentWeapon` (`../../fnv_decomp/src/fallout/ai/middlehighprocess.cpp#L36853`)
- #14 `f_881D30+0x10cc` `Actor_MoveToHigh` (`../../fnv_decomp/src/fallout/ai/actor.cpp#L98055`) (tentativo)
- #15 `f_575BB0+0x52c` `TESObjectREFR::SetParentCell` (`../../fnv_decomp/src/fallout_shared/tesobjectrefr.cpp#L32679`)
- #16 `f_930700+0xd0` `MobileObject::SetParentCell` (`../../fnv_decomp/src/fallout/ai/actor.cpp#L90351`)
- #17 `f_548230+0x778` `TESObjectCELL::AddReference` (`../../fnv_decomp/src/fallout_shared/tesobjectcell_rtti_variant.cpp#L164`)
- #18 `f_573800+0x1da8` `TESObjectREFR::MoveRefToNewSpace` (`../../fnv_decomp/src/fallout_shared/tesobjectrefr.cpp#L31508`)
- #19 `f_887B90+0x824` `Actor::UpdateNonRenderSafeMovement` (`../../fnv_decomp/src/fallout/ai/actor.cpp#L20344`)
- #20 `f_9781D0+0x934` `ProcessLists::UpdateNonRenderSafeStuff` (`../../fnv_decomp/src/fallout/ai/processlists.cpp#L7100`)
- #21 `f_86F6A0+0x3b4` `Main::UpdateNonRenderSafeAITasks` (`../../fnv_decomp/src/fallout/misc/main.cpp#L2947`)
- #22 `f_86E650+0x2f20` `Main::OnIdle` (`../../fnv_decomp/src/fallout/misc/main.cpp#L8151`)
- #23 `f_86A850+0x4624` `main` (`../../fnv_decomp/src/fallout/misc/main.cpp#L5745`)
- #24 `f_ECC4DB+0x818` Sin correspondencia

## f_AEAFB0 · com-owner-entry-20261214-020126.game.log (`../pixel-bench/com-owner-entry-20261214-020126.game.log#L156730`)

CRASH: signal 6 code -1 at address 0x288d000067a7 (thread 26617)

PC nativo `libc.so+0x789f0` · Dirección de acceso en el juego `desconocida`

- #09 `f_AEAFB0+0x1c0` `??1FUN_00aeafb0@@UAE@XZ` (`../../fnv_decomp/src/staging/blk_00ae0000_od_ob1_variant.cpp#L4007`) (tentativo)
- #10 `f_AF1CC0+0x78` `FUN_00af1cc0` (`../../fnv_decomp/src/staging/blk_00ae0000_od.cpp#L397`) (tentativo)
- #11 `f_ADCD80+0x968` `BSAudioManager::AddToCache` (`../../fnv_decomp/src/bsaudio/bsaudiomanager.cpp#L1273`)
- #12 `f_ADDDD0+0x680` `BSAudioManager::ProcessSoundUpdates` (`../../fnv_decomp/src/bsaudio/bsaudiomanager_ob1_variant.cpp#L7138`)
- #13 `f_ADDC00+0x240` `BSAudioManager::Process` (`../../fnv_decomp/src/bsaudio/bsaudiomanager.cpp#L1698`)
- #14 `f_ADA1D0+0x548` `BSAudioManager::Update` (`../../fnv_decomp/src/bsaudio/bsaudiomanager.cpp#L620`)
- #15 `f_AD7740+0x1a0` `BSAudio::Update` (`../../fnv_decomp/src/bsaudio/bsaudio.cpp#L217`)
- #16 `f_789820+0x1afc` `LoadingMenu::Update` (`../../fnv_decomp/src/fallout/interface/menus/loadingmenu.cpp#L1447`)
- #17 `f_78D490+0x1e8` `LoadingMenuThread::ThreadProc` (`../../fnv_decomp/src/fallout/interface/menus/loadingmenu.cpp#L268`)
- #18 `f_AA64D0+0xa0` `RunThreadProc` (`../../fnv_decomp/src/bscore/console/bsthread_console.cpp#L69`) (tentativo)

## f_E94EE0 · com-surface-play-20261213-213122-1.log (`../pixel-bench/com-surface-play-20261213-213122-1.log#L70047`)

CRASH: signal 11 code 1 at address 0x0 (thread 27049)

PC nativo `libmain.so+0x7439d44` · Dirección de acceso en el juego `desconocida`

- #04 `f_E94EE0+0x108` `NiUnsharedGeometryGroup::ReleaseChip` (`../../fnv_decomp/src/gamebryo2.2/corelibs/niconsolerenderer/niunsharedgeometrygroup.cpp#L70`)
- #05 `f_E98750+0x1ac` `NiGeometryGroup::RemoveObject` (`../../fnv_decomp/src/gamebryo2.2/corelibs/niconsolerenderer/nigeometrygroup.cpp#L14`)
- #06 `f_E94740+0x88` `RemoveAndDeleteBuffer` (`../../fnv_decomp/src/gamebryo2.2/corelibs/niconsolerenderer/nistaticgeometrygroup.cpp#L59`) (tentativo)
- #07 `f_E88E40+0x114` `NiD3DGeometryGroupManager_RemoveObjectFromGroup` (`../../fnv_decomp/src/gamebryo2.2/corelibs/niconsolerenderer/nid3dgeometrygroupmanager.cpp#L247`) (tentativo)
- #08 `f_E71CF0+0x5dc` `RemoveGeomFromGroups` (`../../fnv_decomp/src/gamebryo2.2/corelibs/niconsolerenderer/niconsolerenderer.cpp#L18138`) (tentativo)
- #09 `f_A76040+0x3b4` `NiTriStripsData::~NiTriStripsData` (`../../fnv_decomp/src/gamebryo2.2/corelibs/nimain/nitristripsdata_o2_variant.cpp#L415`)
- #10 `f_A761A0+0x60` `??_GNiTriStripsData@@UAEPAXI@Z` (`../../fnv_decomp/src/gamebryo2.2/corelibs/nimain/nitristripsdata_o2_variant.cpp`) (tentativo)
- #11 `f_CFCC20+0xa4` `DeleteThis` (`../../fnv_decomp/src/gamebryo2.2/corelibs/nimain/nirefobject.cpp#L5`) (tentativo)
- #12 `f_A89760+0x154` `??1FUN_00a89760_cls@@UAE@XZ` (`../../fnv_decomp/src/staging/blk_00a80000_o2.cpp#L1457`) (tentativo)
- #13 `f_A74530+0x60` `DestroyNiTriShape` (`../../fnv_decomp/src/gamebryo2.2/corelibs/nimain/nitrishape.cpp#L26`) (tentativo)
- #14 `f_CFCC20+0xa4` `DeleteThis` (`../../fnv_decomp/src/gamebryo2.2/corelibs/nimain/nirefobject.cpp#L5`) (tentativo)
- #15 `f_A5E930+0x258` `NiNode::~NiNode` (`../../fnv_decomp/src/unmapped/nitpointerlistbase_o2_variant.cpp#L216`)
- #16 `f_B4E1E0+0x234` `??1FUN_00b4e1e0@@UAE@XZ` (`../../fnv_decomp/src/staging/blk_00b40000_o2.cpp#L559`) (tentativo)
- #17 `f_B4ED40+0x60` `BSFadeNode::`scalar deleting destructor'` (`../../fnv_decomp/src/bsshader/bsfadenode.cpp#L293`)
- #18 `f_CFCC20+0xa4` `DeleteThis` (`../../fnv_decomp/src/gamebryo2.2/corelibs/nimain/nirefobject.cpp#L5`) (tentativo)
- #19 `f_C46270+0x160` `??4?$NiPointer@VNiRefObject@@@@QAEAAV0@ABV0@@Z` (`../../fnv_decomp/src/staging/blk_00c40000_od.cpp#L1995`) (tentativo)
- #20 `f_C45B20+0x4bc` `NiTArray<NiPointer<NiRefObject>,NiTNewInterface<NiPointer<NiRefObject> > >::SetSize` (`../../fnv_decomp/src/staging/blk_00c40000_od_ob1_variant.cpp#L15947`)
- #21 `f_C45A80+0x9c` `NiObjectGarbage::ResetSize` (`../../fnv_decomp/src/staging/blk_00c40000_od.cpp#L4002`)
- #22 `f_C458F0+0x404` `NiObjectGarbage::Update` (`../../fnv_decomp/src/staging/blk_00c40000_od_ob1_variant.cpp#L4948`)
- #23 `f_86FF70+0x1bf8` `Main::Swap` (`../../fnv_decomp/src/fallout/misc/main.cpp#L12567`)
- #24 `f_86E650+0x2cf8` `Main::OnIdle` (`../../fnv_decomp/src/fallout/misc/main.cpp#L8151`)
- #25 `f_86A850+0x4624` `main` (`../../fnv_decomp/src/fallout/misc/main.cpp#L5745`)
- #26 `f_ECC4DB+0x818` Sin correspondencia

## f_401970 · dsound-play-20261214-022254.game.log (`../pixel-bench/dsound-play-20261214-022254.game.log#L222804`)

CRASH: signal 11 code 2 at address 0x74ac3ed020 (thread 28941)

PC nativo `libmain.so+0x7451910` · Dirección de acceso en el juego `0x20`

- #05 `f_401970+0x110` `NiRefObject::DecRefCount` (`../../fnv_decomp/src/fallout_shared/bgsdehydration.cpp#L286`)
- #06 `f_868850+0x1474` `GarbageCollector::Update` (`../../fnv_decomp/src/fallout/misc/garbagecollector.cpp#L65`)
- #07 `f_86E650+0x1b90` `Main::OnIdle` (`../../fnv_decomp/src/fallout/misc/main.cpp#L8151`)
- #08 `f_86A850+0x4624` `main` (`../../fnv_decomp/src/fallout/misc/main.cpp#L5745`)
- #09 `f_ECC4DB+0x818` Sin correspondencia

## f_453700 · navmesh-release-play-20261213-210051-1.log (`../pixel-bench/navmesh-release-play-20261213-210051-1.log#L718`)

CRASH: signal 11 code 2 at address 0x74ae1110d0 (thread 25552)

PC nativo `libmain.so+0x24770b4` · Dirección de acceso en el juego `0xd0`

- #03 `f_453700+0x44` `GetProjectileTransformFlag` (`../../fnv_decomp/src/fallout/ai/combat/projectile.cpp#L193`) (tentativo) **(PC del fallo)**
- #04 `f_94AE40+0x4e6c` `PlayerCharacter::UpdateCamera` (`../../fnv_decomp/src/fallout/ai/playercharacter.cpp#L18834`)
- #05 `f_95C730+0x5bc` `PlayerCharacter::FinishLoadGame` (`../../fnv_decomp/src/fallout/ai/playercharacter.cpp#L35727`)
- #06 `f_8492B0+0x83c` `BGSSaveLoadGame::InitForms` (`../../fnv_decomp/src/fallout/misc/saveload/bgssaveloadgame.cpp#L2410`)
- #07 `f_847DF0+0x3950` `BGSSaveLoadGame::LoadGame` (`../../fnv_decomp/src/fallout/misc/saveload/bgssaveloadgame.cpp#L2120`)
- #08 `f_850760+0x378` `BGSSaveLoadManager::LoadGame` (`../../fnv_decomp/src/fallout/misc/saveload/bgssaveloadmanager.cpp#L355`)
- #09 `f_8467B0+0xc0` `LoadSaveEntry` (`../../fnv_decomp/src/fallout/misc/saveload/bgssaveloadfile.cpp#L251`) (tentativo)
- #10 `f_7D3190+0x75c` `HandleSaveLoadMenuAction` (`../../fnv_decomp/src/fallout/interface/menus/startmenu.cpp#L2217`) (tentativo)
- #11 `f_7CE9B0+0x1870` `StartMenu::DoClick` (`../../fnv_decomp/src/fallout/interface/menus/startmenu.cpp#L5306`)
- #12 `f_70F6E0+0x2584` `HandleGamepadButton` (`../../fnv_decomp/src/fallout/interface/interfacemanager.cpp#L5116`) (tentativo)
- #13 `f_70C4A0+0x7f18` `InterfaceManager::Idle` (`../../fnv_decomp/src/fallout/interface/interfacemanager.cpp#L2526`)
- #14 `f_702810+0x168` `Interface::Idle` (`../../fnv_decomp/src/fallout/interface/interface.cpp#L797`)
- #15 `f_86FD70+0xa4` `TESMain_OnIdle_DoInterfaceIdle` (`../../fnv_decomp/src/fallout/misc/main.cpp#L862`) (tentativo)
- #16 `f_86E650+0x2604` `Main::OnIdle` (`../../fnv_decomp/src/fallout/misc/main.cpp#L8151`)
- #17 `f_86A850+0x4624` `main` (`../../fnv_decomp/src/fallout/misc/main.cpp#L5745`)
- #18 `f_ECC4DB+0x818` Sin correspondencia

## f_453700 · navmesh-release-play-20261213-210051-4.log (`../pixel-bench/navmesh-release-play-20261213-210051-4.log#L718`)

CRASH: signal 11 code 2 at address 0x74aba0a0d0 (thread 25665)

PC nativo `libmain.so+0x24770b4` · Dirección de acceso en el juego `0xd0`

- #03 `f_453700+0x44` `GetProjectileTransformFlag` (`../../fnv_decomp/src/fallout/ai/combat/projectile.cpp#L193`) (tentativo) **(PC del fallo)**
- #04 `f_94AE40+0x4e6c` `PlayerCharacter::UpdateCamera` (`../../fnv_decomp/src/fallout/ai/playercharacter.cpp#L18834`)
- #05 `f_95C730+0x5bc` `PlayerCharacter::FinishLoadGame` (`../../fnv_decomp/src/fallout/ai/playercharacter.cpp#L35727`)
- #06 `f_8492B0+0x83c` `BGSSaveLoadGame::InitForms` (`../../fnv_decomp/src/fallout/misc/saveload/bgssaveloadgame.cpp#L2410`)
- #07 `f_847DF0+0x3950` `BGSSaveLoadGame::LoadGame` (`../../fnv_decomp/src/fallout/misc/saveload/bgssaveloadgame.cpp#L2120`)
- #08 `f_850760+0x378` `BGSSaveLoadManager::LoadGame` (`../../fnv_decomp/src/fallout/misc/saveload/bgssaveloadmanager.cpp#L355`)
- #09 `f_8467B0+0xc0` `LoadSaveEntry` (`../../fnv_decomp/src/fallout/misc/saveload/bgssaveloadfile.cpp#L251`) (tentativo)
- #10 `f_7D3190+0x75c` `HandleSaveLoadMenuAction` (`../../fnv_decomp/src/fallout/interface/menus/startmenu.cpp#L2217`) (tentativo)
- #11 `f_7CE9B0+0x1870` `StartMenu::DoClick` (`../../fnv_decomp/src/fallout/interface/menus/startmenu.cpp#L5306`)
- #12 `f_70F6E0+0x2584` `HandleGamepadButton` (`../../fnv_decomp/src/fallout/interface/interfacemanager.cpp#L5116`) (tentativo)
- #13 `f_70C4A0+0x7f18` `InterfaceManager::Idle` (`../../fnv_decomp/src/fallout/interface/interfacemanager.cpp#L2526`)
- #14 `f_702810+0x168` `Interface::Idle` (`../../fnv_decomp/src/fallout/interface/interface.cpp#L797`)
- #15 `f_86FD70+0xa4` `TESMain_OnIdle_DoInterfaceIdle` (`../../fnv_decomp/src/fallout/misc/main.cpp#L862`) (tentativo)
- #16 `f_86E650+0x2604` `Main::OnIdle` (`../../fnv_decomp/src/fallout/misc/main.cpp#L8151`)
- #17 `f_86A850+0x4624` `main` (`../../fnv_decomp/src/fallout/misc/main.cpp#L5745`)
- #18 `f_ECC4DB+0x818` Sin correspondencia

## f_94AE40 · recent-dec13-previous.log (`../pixel-bench/recent-dec13-previous.log#L768`)

CRASH: signal 11 code 2 at address 0x74af5de068 (thread 7423)

PC nativo `libmain.so+0x43c4314` · Dirección de acceso en el juego `0x68`

- #03 `f_94AE40+0x7984` `PlayerCharacter::UpdateCamera` (`../../fnv_decomp/src/fallout/ai/playercharacter.cpp#L18834`) **(PC del fallo)**
- #04 `f_95C730+0x5bc` `PlayerCharacter::FinishLoadGame` (`../../fnv_decomp/src/fallout/ai/playercharacter.cpp#L35727`)
- #05 `f_8492B0+0x83c` `BGSSaveLoadGame::InitForms` (`../../fnv_decomp/src/fallout/misc/saveload/bgssaveloadgame.cpp#L2410`)
- #06 `f_847DF0+0x3950` `BGSSaveLoadGame::LoadGame` (`../../fnv_decomp/src/fallout/misc/saveload/bgssaveloadgame.cpp#L2120`)
- #07 `f_850760+0x378` `BGSSaveLoadManager::LoadGame` (`../../fnv_decomp/src/fallout/misc/saveload/bgssaveloadmanager.cpp#L355`)
- #08 `f_8467B0+0xc0` `LoadSaveEntry` (`../../fnv_decomp/src/fallout/misc/saveload/bgssaveloadfile.cpp#L251`) (tentativo)
- #09 `f_7D3190+0x75c` `HandleSaveLoadMenuAction` (`../../fnv_decomp/src/fallout/interface/menus/startmenu.cpp#L2217`) (tentativo)
- #10 `f_7CE9B0+0x1870` `StartMenu::DoClick` (`../../fnv_decomp/src/fallout/interface/menus/startmenu.cpp#L5306`)
- #11 `f_70F6E0+0x2584` `HandleGamepadButton` (`../../fnv_decomp/src/fallout/interface/interfacemanager.cpp#L5116`) (tentativo)
- #12 `f_70C4A0+0x7f18` `InterfaceManager::Idle` (`../../fnv_decomp/src/fallout/interface/interfacemanager.cpp#L2526`)
- #13 `f_702810+0x168` `Interface::Idle` (`../../fnv_decomp/src/fallout/interface/interface.cpp#L797`)
- #14 `f_86FD70+0xa4` `TESMain_OnIdle_DoInterfaceIdle` (`../../fnv_decomp/src/fallout/misc/main.cpp#L862`) (tentativo)
- #15 `f_86E650+0x2604` `Main::OnIdle` (`../../fnv_decomp/src/fallout/misc/main.cpp#L8151`)
- #16 `f_86A850+0x4624` `main` (`../../fnv_decomp/src/fallout/misc/main.cpp#L5745`)
- #17 `f_ECC4DB+0x818` Sin correspondencia

## f_94AE40 · recent-dec13-runtime.log (`../pixel-bench/recent-dec13-runtime.log#L717`)

CRASH: signal 11 code 2 at address 0x74aca06068 (thread 11434)

PC nativo `libmain.so+0x43c4314` · Dirección de acceso en el juego `0x68`

- #03 `f_94AE40+0x7984` `PlayerCharacter::UpdateCamera` (`../../fnv_decomp/src/fallout/ai/playercharacter.cpp#L18834`) **(PC del fallo)**
- #04 `f_95C730+0x5bc` `PlayerCharacter::FinishLoadGame` (`../../fnv_decomp/src/fallout/ai/playercharacter.cpp#L35727`)
- #05 `f_8492B0+0x83c` `BGSSaveLoadGame::InitForms` (`../../fnv_decomp/src/fallout/misc/saveload/bgssaveloadgame.cpp#L2410`)
- #06 `f_847DF0+0x3950` `BGSSaveLoadGame::LoadGame` (`../../fnv_decomp/src/fallout/misc/saveload/bgssaveloadgame.cpp#L2120`)
- #07 `f_850760+0x378` `BGSSaveLoadManager::LoadGame` (`../../fnv_decomp/src/fallout/misc/saveload/bgssaveloadmanager.cpp#L355`)
- #08 `f_8467B0+0xc0` `LoadSaveEntry` (`../../fnv_decomp/src/fallout/misc/saveload/bgssaveloadfile.cpp#L251`) (tentativo)
- #09 `f_7D3190+0x75c` `HandleSaveLoadMenuAction` (`../../fnv_decomp/src/fallout/interface/menus/startmenu.cpp#L2217`) (tentativo)
- #10 `f_7CE9B0+0x1870` `StartMenu::DoClick` (`../../fnv_decomp/src/fallout/interface/menus/startmenu.cpp#L5306`)
- #11 `f_70F6E0+0x2584` `HandleGamepadButton` (`../../fnv_decomp/src/fallout/interface/interfacemanager.cpp#L5116`) (tentativo)
- #12 `f_70C4A0+0x7f18` `InterfaceManager::Idle` (`../../fnv_decomp/src/fallout/interface/interfacemanager.cpp#L2526`)
- #13 `f_702810+0x168` `Interface::Idle` (`../../fnv_decomp/src/fallout/interface/interface.cpp#L797`)
- #14 `f_86FD70+0xa4` `TESMain_OnIdle_DoInterfaceIdle` (`../../fnv_decomp/src/fallout/misc/main.cpp#L862`) (tentativo)
- #15 `f_86E650+0x2604` `Main::OnIdle` (`../../fnv_decomp/src/fallout/misc/main.cpp#L8151`)
- #16 `f_86A850+0x4624` `main` (`../../fnv_decomp/src/fallout/misc/main.cpp#L5745`)
- #17 `f_ECC4DB+0x818` Sin correspondencia

## f_82271D9 · scene-refs-live-20261213-212044-1.log (`../pixel-bench/scene-refs-live-20261213-212044-1.log#L4360`)

CRASH: signal 11 code 1 at address 0x60 (thread 26295)

PC nativo `libmain.so+0x743c9b4` · Dirección de acceso en el juego `desconocida`

- #04 `f_82271D9+0xf30` d3dx9 (tabla del port)
- #05 `f_820D1D5+0x204` d3dx9 (tabla del port)
- #06 `f_821025E+0x1b18` d3dx9 (tabla del port)
- #07 `f_8211266+0x2c8` d3dx9 (tabla del port)
- #08 `f_E68A80+0xb08` `LoadFromFilename` (`../../fnv_decomp/src/staging/blk_00e60000_o2.cpp#L9495`) (tentativo)
- #09 `f_E68EF0+0x66c` `NiXenonSourceTextureData::Create` (`../../fnv_decomp/src/gamebryo2.2/corelibs/niconsolerenderer/niconsolepersistentsrctexturerendererdata.cpp#L6920`)
- #10 `f_E6DC40+0x13c` `NiDX9Renderer_CreateSourceTexture` (`../../fnv_decomp/src/gamebryo2.2/corelibs/niconsolerenderer/niconsolerenderer.cpp#L946`) (tentativo)
- #11 `f_A5F8B0+0x198` `NiSourceTexture::CreateRendererData` (`../../fnv_decomp/src/staging/blk_00a40000_o2.cpp#L4125`)
- #12 `f_A5FE30+0x4a0` `NiSourceTexture_CreateTexture` (`../../fnv_decomp/src/staging/blk_00a40000_o2.cpp#L3401`) (tentativo)
- #13 `f_43C150+0xf40` `QueuedTexture::Run` (`../../fnv_decomp/src/fallout_shared/modelloader_ctx_variant.cpp#L128`)
- #14 `f_C3FC80+0xa4` `CallSecondVirtualMethod` (`../../fnv_decomp/src/staging/blk_00c20000_od.cpp#L210`) (tentativo)
- #15 `f_C410B0+0x860` `BSTaskManagerThread<__int64>::ThreadUpdate` (`../../fnv_decomp/src/staging/blk_00c40000_od_ob1_variant.cpp#L18060`)
- #16 `f_C42DA0+0xf4` `BSTaskThread_ThreadProc` (`../../fnv_decomp/src/staging/blk_00c40000_od.cpp#L83`) (tentativo)

## f_401970 · scene-transform-crash-20261213-205508-runtime.log (`../pixel-bench/scene-transform-crash-20261213-205508-runtime.log#L1436`)

CRASH: signal 11 code 2 at address 0x74ad70a004 (thread 24315)

PC nativo `libmain.so+0x2226578` · Dirección de acceso en el juego `0x4`

- #03 `f_401970+0x138` `NiRefObject::DecRefCount` (`../../fnv_decomp/src/fallout_shared/bgsdehydration.cpp#L286`) **(PC del fallo)**
- #04 `f_42FDA0+0x88` `Object_ReleaseReferencedObject` (`../../fnv_decomp/src/fallout_shared/pathfinding/navmesh.cpp#L140`) (tentativo)
- #05 `f_42FA40+0x74` `Object_ForwardCall_0042fa40` (`../../fnv_decomp/src/fallout_shared/extradatalist.cpp#L4896`) (tentativo)
- #06 `f_6D9480+0xbdc` `IsPathingLocationClear` (`../../fnv_decomp/src/fallout_shared/pathfinding/pathfind.cpp#L6084`) (tentativo)
- #07 `f_6A90A0+0x4b4` `NavMeshSearchClosePoint::IsGoalNode` (`../../fnv_decomp/src/fallout_shared/pathfinding/navmeshsearchclosepoint.cpp#L302`)
- #08 `f_6A8010+0x244` `ComputePath` (`../../fnv_decomp/src/fallout_shared/pathfinding/astarsearch_h_unit.cpp`) (tentativo)
- #09 `f_6A7D60+0x1a0` `Search` (`../../fnv_decomp/src/fallout_shared/pathfinding/astarsearch_h_unit.cpp`) (tentativo)
- #10 `f_6A8B60+0xa70` `NavMeshSearchClosePoint::BuildNodePath` (`../../fnv_decomp/src/fallout_shared/pathfinding/navmeshsearchclosepoint.cpp#L90`)
- #11 `f_6D34D0+0x4ac` `Pathing::FindClosePointViaNavMesh` (`../../fnv_decomp/src/fallout_shared/pathfinding/pathfind_ctxr_variant.cpp#L594`)
- #12 `f_6D33C0+0x84` `GetObjectPosition` (`../../fnv_decomp/src/fallout/ai/sandboxpackage.cpp#L1063`) (tentativo)
- #13 `f_8ED420+0x3298` `vfn_84c` (`../../fnv_decomp/src/fallout/ai/highprocess.cpp#L18206`) (tentativo)
- #14 `f_929FC0+0x3618` `UpdatePackageState` (`../../fnv_decomp/src/fallout/ai/middlehighprocess.cpp#L28578`) (tentativo)
- #15 `f_8EEEC0+0x10f04` `Update` (`../../fnv_decomp/src/fallout/ai/highprocess.cpp#L26560`) (tentativo)
- #16 `f_886360+0x29c0` `Actor::Process` (`../../fnv_decomp/src/fallout/ai/actor.cpp#L131142`)
- #17 `f_96BCD0+0x910` `MiddleHighProcess::CalculateLightValue` (`../../fnv_decomp/src/fallout/ai/processlists.cpp#L1407`)
- #18 `f_8C7DA0+0x6f8` `AILinearTaskThreadManager::AIThread1TaskFunc` (`../../fnv_decomp/src/fallout/ai/ailineartaskthreadmanager.cpp#L843`)
- #19 `f_8C7190+0xc0` `ExecuteTask` (`../../fnv_decomp/src/bsshader/mtrenderingsystem.cpp#L9`) (tentativo)
- #20 `f_8C7720+0x2e8` `BSLinearTaskThread::ThreadProc` (`../../fnv_decomp/src/bscore/bslineartaskthread_h_unit.cpp#L4`)
- #21 `f_AA64D0+0x8c` `RunThreadProc` (`../../fnv_decomp/src/bscore/console/bsthread_console.cpp#L69`) (tentativo)

## f_B98C80 · thinlto-B-runtime.log (`../pixel-bench/thinlto-B-runtime.log#L1213`)

CRASH: signal 11 code 2 at address 0x71a791d008 (thread 31086)

PC nativo `libmain.so+0x56c034c` · Dirección de acceso en el juego `0x8`

- #03 `f_B98C80+0x34c` `ComputeAlphaDepth` (`../../fnv_decomp/src/bsshader/bsbatchrenderer.cpp#L1314`) (tentativo) **(PC del fallo)**
- #04 `f_B650C0+0x3f4` `UpdatePasses` (`../../fnv_decomp/src/bsshader/bsshaderaccumulator.cpp#L1541`) (tentativo)
- #05 `f_B65C60+0x5d0` `BSShaderAccumulator::FinishAccumulating_Standard_PostResolveDepth` (`../../fnv_decomp/src/bsshader/bsshaderaccumulator.cpp#L1105`)
- #06 `f_B66570+0x78` `BSShaderAccumulator::FinishAccumulatingPostResolveDepth` (`../../fnv_decomp/src/staging/blk_00b60000_o2.cpp#L313`)
- #07 `f_873200+0x61d4` `Main::DrawWorld_DrawScene` (`../../fnv_decomp/src/fallout/misc/main.cpp#L11444`)
- #08 `f_870BD0+0x10dc` `TESMain_DrawWorldStandard` (`../../fnv_decomp/src/fallout/misc/main.cpp#L12878`) (tentativo)
- #09 `f_8706B0+0x4e0` `Main::DrawWorld` (`../../fnv_decomp/src/fallout/misc/main.cpp#L1007`)
- #10 `f_86FF70+0x14f0` `Main::Swap` (`../../fnv_decomp/src/fallout/misc/main.cpp#L12567`)
- #11 `f_86E650+0x3498` `Main::OnIdle` (`../../fnv_decomp/src/fallout/misc/main.cpp#L8151`)
- #12 `f_86A850+0x5940` `main` (`../../fnv_decomp/src/fallout/misc/main.cpp#L5745`)
- #13 `f_ECC4DB+0x818` Sin correspondencia

## f_B98C80 · thinlto-B2-runtime.log (`../pixel-bench/thinlto-B2-runtime.log#L898`)

CRASH: signal 11 code 2 at address 0x71ac8e7008 (thread 1712)

PC nativo `libmain.so+0x56c034c` · Dirección de acceso en el juego `0x8`

- #03 `f_B98C80+0x34c` `ComputeAlphaDepth` (`../../fnv_decomp/src/bsshader/bsbatchrenderer.cpp#L1314`) (tentativo) **(PC del fallo)**
- #04 `f_B650C0+0x3f4` `UpdatePasses` (`../../fnv_decomp/src/bsshader/bsshaderaccumulator.cpp#L1541`) (tentativo)
- #05 `f_B65C60+0x5d0` `BSShaderAccumulator::FinishAccumulating_Standard_PostResolveDepth` (`../../fnv_decomp/src/bsshader/bsshaderaccumulator.cpp#L1105`)
- #06 `f_B66570+0x78` `BSShaderAccumulator::FinishAccumulatingPostResolveDepth` (`../../fnv_decomp/src/staging/blk_00b60000_o2.cpp#L313`)
- #07 `f_873200+0x61d4` `Main::DrawWorld_DrawScene` (`../../fnv_decomp/src/fallout/misc/main.cpp#L11444`)
- #08 `f_870BD0+0x10dc` `TESMain_DrawWorldStandard` (`../../fnv_decomp/src/fallout/misc/main.cpp#L12878`) (tentativo)
- #09 `f_8706B0+0x4e0` `Main::DrawWorld` (`../../fnv_decomp/src/fallout/misc/main.cpp#L1007`)
- #10 `f_86FF70+0x14f0` `Main::Swap` (`../../fnv_decomp/src/fallout/misc/main.cpp#L12567`)
- #11 `f_86E650+0x3498` `Main::OnIdle` (`../../fnv_decomp/src/fallout/misc/main.cpp#L8151`)
- #12 `f_86A850+0x5940` `main` (`../../fnv_decomp/src/fallout/misc/main.cpp#L5745`)
- #13 `f_ECC4DB+0x818` Sin correspondencia

## f_9F31C0 · pixel-frame-pacing-runtime.log (`../pixel-frame-pacing-runtime.log#L2283`)

CRASH: signal 6 code -1 at address 0x288d000039b9 (thread 14806)

PC nativo `libc.so+0x789f0` · Dirección de acceso en el juego `desconocida`

- #05 `f_9F31C0+0x620` `PatrolActorPackageData::ResumeRepeatablePatrol` (`../../fnv_decomp/src/fallout/ai/patrolpackage.cpp#L486`)
- #06 `f_9F2BA0+0x270` `PatrolActorPackageData::Init` (`../../fnv_decomp/src/fallout/ai/patrolpackage.cpp#L67`)
- #07 `f_9122E0+0x124` `FindPatrolTarget` (`../../fnv_decomp/src/fallout/ai/lowprocess.cpp#L2481`) (tentativo)
- #08 `f_9121E0+0x464` `LowProcess::ProcessPatrol` (`../../fnv_decomp/src/fallout/ai/lowprocess.cpp#L2163`)
- #09 `f_90AD40+0x67ec` `Update` (`../../fnv_decomp/src/fallout/ai/lowprocess.cpp#L295`) (tentativo)
- #10 `f_886360+0x29d4` `Actor::Process` (`../../fnv_decomp/src/fallout/ai/actor.cpp#L131142`)
- #11 `f_96B050+0x12fc` `ProcessLists::UpdateLowList` (`../../fnv_decomp/src/fallout/ai/processlists.cpp#L1240`)
- #12 `f_96D810+0xc2c` `ProcessLists::UpdateProcessLists` (`../../fnv_decomp/src/fallout/ai/processlists.cpp#L8381`)
- #13 `f_86F890+0x2a8` `Main::OnIdle_UpdateProcessLists` (`../../fnv_decomp/src/fallout/misc/main.cpp#L833`)
- #14 `f_8705D0+0xc8` `TESMain_PostSwapProcess` (`../../fnv_decomp/src/fallout/misc/main.cpp#L895`) (tentativo)
- #15 `f_86E650+0x2d44` `Main::OnIdle` (`../../fnv_decomp/src/fallout/misc/main.cpp#L8151`)
- #16 `f_86A850+0x4624` `main` (`../../fnv_decomp/src/fallout/misc/main.cpp#L5745`)
- #17 `f_ECC4DB+0x818` Sin correspondencia

## f_68F320 · pixel-latest-runtime.log (`../pixel-latest-runtime.log#L3693`)

CRASH: signal 11 code 2 at address 0x71ac6f2039 (thread 13442)

PC nativo `libmain.so+0x32f9404` · Dirección de acceso en el juego `0x39`

- #03 `f_68F320+0x44` `NavMeshInfo_GetDisabled` (`../../fnv_decomp/src/fallout_shared/pathfinding/navmesh.cpp#L229`) (tentativo) **(PC del fallo)**
- #04 `f_69AD00+0x84` `ResolveNavMesh` (`../../fnv_decomp/src/fallout_shared/pathfinding/navmeshinfo_h_unit.cpp`) (tentativo)
- #05 `f_6D9480+0xd34` `IsPathingLocationClear` (`../../fnv_decomp/src/fallout_shared/pathfinding/pathfind.cpp#L6084`) (tentativo)
- #06 `f_6A90A0+0x4b4` `NavMeshSearchClosePoint::IsGoalNode` (`../../fnv_decomp/src/fallout_shared/pathfinding/navmeshsearchclosepoint.cpp#L302`)
- #07 `f_6A8010+0x244` `ComputePath` (`../../fnv_decomp/src/fallout_shared/pathfinding/astarsearch_h_unit.cpp`) (tentativo)
- #08 `f_6A7D60+0x1a0` `Search` (`../../fnv_decomp/src/fallout_shared/pathfinding/astarsearch_h_unit.cpp`) (tentativo)
- #09 `f_6A8B60+0xa70` `NavMeshSearchClosePoint::BuildNodePath` (`../../fnv_decomp/src/fallout_shared/pathfinding/navmeshsearchclosepoint.cpp#L90`)
- #10 `f_6D34D0+0x4ac` `Pathing::FindClosePointViaNavMesh` (`../../fnv_decomp/src/fallout_shared/pathfinding/pathfind_ctxr_variant.cpp#L594`)
- #11 `f_6D33C0+0x84` `GetObjectPosition` (`../../fnv_decomp/src/fallout/ai/sandboxpackage.cpp#L1063`) (tentativo)
- #12 `f_8ED420+0x3298` `vfn_84c` (`../../fnv_decomp/src/fallout/ai/highprocess.cpp#L18206`) (tentativo)
- #13 `f_929FC0+0x3618` `UpdatePackageState` (`../../fnv_decomp/src/fallout/ai/middlehighprocess.cpp#L28578`) (tentativo)
- #14 `f_8EEEC0+0x10f04` `Update` (`../../fnv_decomp/src/fallout/ai/highprocess.cpp#L26560`) (tentativo)
- #15 `f_886360+0x29c0` `Actor::Process` (`../../fnv_decomp/src/fallout/ai/actor.cpp#L131142`)
- #16 `f_96BCD0+0x910` `MiddleHighProcess::CalculateLightValue` (`../../fnv_decomp/src/fallout/ai/processlists.cpp#L1407`)
- #17 `f_8C7DA0+0x6f8` `AILinearTaskThreadManager::AIThread1TaskFunc` (`../../fnv_decomp/src/fallout/ai/ailineartaskthreadmanager.cpp#L843`)
- #18 `f_8C7190+0xc0` `ExecuteTask` (`../../fnv_decomp/src/bsshader/mtrenderingsystem.cpp#L9`) (tentativo)
- #19 `f_8C7720+0x1dc` `BSLinearTaskThread::ThreadProc` (`../../fnv_decomp/src/bscore/bslineartaskthread_h_unit.cpp#L4`)
- #20 `f_AA64D0+0x8c` `RunThreadProc` (`../../fnv_decomp/src/bscore/console/bsthread_console.cpp#L69`) (tentativo)

## f_A01160 · pixel-previous-runtime.log (`../pixel-previous-runtime.log#L877`)

CRASH: signal 11 code 2 at address 0x71aafe4000 (thread 12995)

PC nativo `libmain.so+0x4866040` · Dirección de acceso en el juego `0x0`

- #03 `f_A01160+0x60` `Tile_ValueSortFunc` (`../../fnv_decomp/src/bsmenu/tile.cpp#L1596`) (tentativo) **(PC del fallo)**
- #04 `f_EC716D+0x388` Sin correspondencia
- #05 `f_A0CB90+0xd0` `BinarySearch` (`../../fnv_decomp/src/bscore/bssimplearray_h_unit.cpp`) (tentativo)
- #06 `f_A00F30+0x254` `Tile::GetValue` (`../../fnv_decomp/src/bsmenu/tile.cpp#L1422`)
- #07 `f_A011B0+0x80` `GetFloat` (`../../fnv_decomp/src/bsmenu/tile.cpp#L106`) (tentativo)
- #08 `f_A04640+0x5fc` `Tile::UpdateTile` (`../../fnv_decomp/src/bsmenu/tile_ob1_variant.cpp#L4768`)
- #09 `f_A04200+0x2d8` `Tile::UpdateAll` (`../../fnv_decomp/src/bsmenu/tile_ob1_variant.cpp#L2595`)
- #10 `f_713C70+0x3d4` `InterfaceManager::LastMinuteUpdate` (`../../fnv_decomp/src/fallout/interface/interfacemanager.cpp#L4758`)
- #11 `f_713F00+0x1ac` `InterfaceManager::Accumulate` (`../../fnv_decomp/src/fallout/interface/interfacemanager.cpp#L4822`)
- #12 `f_702870+0x1b8` `Interface::Accumulate` (`../../fnv_decomp/src/fallout/interface/interface.cpp#L837`)
- #13 `f_875FD0+0x368` `Main::DrawWorld_ImageSpace` (`../../fnv_decomp/src/fallout/misc/main.cpp#L10360`)
- #14 `f_870BD0+0x1930` `TESMain_DrawWorldStandard` (`../../fnv_decomp/src/fallout/misc/main.cpp#L12878`) (tentativo)
- #15 `f_8706B0+0x418` `Main::DrawWorld` (`../../fnv_decomp/src/fallout/misc/main.cpp#L1007`)
- #16 `f_86FF70+0x13cc` `Main::Swap` (`../../fnv_decomp/src/fallout/misc/main.cpp#L12567`)
- #17 `f_86E650+0x2cf8` `Main::OnIdle` (`../../fnv_decomp/src/fallout/misc/main.cpp#L8151`)
- #18 `f_86A850+0x4624` `main` (`../../fnv_decomp/src/fallout/misc/main.cpp#L5745`)
- #19 `f_ECC4DB+0x818` Sin correspondencia

## f_830B30 · resume-baseline.log (`../resume-baseline.log#L4515`)

CRASH: signal 11 code 2 at address 0x6b3acf5000 (thread 14300)

PC nativo `libmain.so+0xa3c7a04` · Dirección de acceso en el juego `0x0`

- #03 `f_830B30+0x2d64` `FalloutAudioMedia::ThreadProc` (`../../fnv_decomp/src/staging/blk_00820000_od.cpp#L3129`) **(PC del fallo)**
- #04 `f_82F7B0+0x59c` ``anonymous namespace'::FAMThread::ThreadProc` (`../../fnv_decomp/src/fallout/audio/falloutaudiomedia.cpp#L136`)
- #05 `f_AA64D0+0x20c` `RunThreadProc` (`../../fnv_decomp/src/bscore/console/bsthread_console.cpp#L69`) (tentativo)

## f_40F6E0 · scene-fix-postload-runtime.log (`../scene-fix-postload-runtime.log#L994`)

CRASH: signal 7 code 1 at address 0x72743ca5ab (thread 8081)

PC nativo `libmain.so+0x744ce30` · Dirección de acceso en el juego `0xc7fc45ab`

- #05 `f_40F6E0+0x104` `NiRefObject::IncRefCount` (`../../fnv_decomp/src/staging/blk_00400000_od.cpp#L312`)
- #06 `f_42FD70+0x9c` `NiPointer<NavMesh>::NiPointer<NavMesh>` (`../../fnv_decomp/src/fallout_shared/pathfinding/navmesh.cpp#L415`)
- #07 `f_464FF0+0x88` `NavMeshPtr_NavMeshPtr_00464ff0` (`../../fnv_decomp/src/staging/blk_00460000_od.cpp#L110`) (tentativo)
- #08 `f_690890+0xe0` `NavMeshPtr::MakeNavMeshPtr` (`../../fnv_decomp/src/staging/blk_00680000_od.cpp#L2543`)
- #09 `f_69AD00+0xf0` `ResolveNavMesh` (`../../fnv_decomp/src/fallout_shared/pathfinding/navmeshinfo_h_unit.cpp`) (tentativo)
- #10 `f_6D9480+0xd34` `IsPathingLocationClear` (`../../fnv_decomp/src/fallout_shared/pathfinding/pathfind.cpp#L6084`) (tentativo)
- #11 `f_6A90A0+0x4b4` `NavMeshSearchClosePoint::IsGoalNode` (`../../fnv_decomp/src/fallout_shared/pathfinding/navmeshsearchclosepoint.cpp#L302`)
- #12 `f_6A8010+0x244` `ComputePath` (`../../fnv_decomp/src/fallout_shared/pathfinding/astarsearch_h_unit.cpp`) (tentativo)
- #13 `f_6A7D60+0x1a0` `Search` (`../../fnv_decomp/src/fallout_shared/pathfinding/astarsearch_h_unit.cpp`) (tentativo)
- #14 `f_6A8B60+0xa70` `NavMeshSearchClosePoint::BuildNodePath` (`../../fnv_decomp/src/fallout_shared/pathfinding/navmeshsearchclosepoint.cpp#L90`)
- #15 `f_6D34D0+0x4ac` `Pathing::FindClosePointViaNavMesh` (`../../fnv_decomp/src/fallout_shared/pathfinding/pathfind_ctxr_variant.cpp#L594`)
- #16 `f_6D33C0+0x84` `GetObjectPosition` (`../../fnv_decomp/src/fallout/ai/sandboxpackage.cpp#L1063`) (tentativo)
- #17 `f_8ED420+0x3298` `vfn_84c` (`../../fnv_decomp/src/fallout/ai/highprocess.cpp#L18206`) (tentativo)
- #18 `f_929FC0+0x3618` `UpdatePackageState` (`../../fnv_decomp/src/fallout/ai/middlehighprocess.cpp#L28578`) (tentativo)
- #19 `f_8EEEC0+0x10f04` `Update` (`../../fnv_decomp/src/fallout/ai/highprocess.cpp#L26560`) (tentativo)
- #20 `f_886360+0x29c0` `Actor::Process` (`../../fnv_decomp/src/fallout/ai/actor.cpp#L131142`)
- #21 `f_96BCD0+0x910` `MiddleHighProcess::CalculateLightValue` (`../../fnv_decomp/src/fallout/ai/processlists.cpp#L1407`)
- #22 `f_8C7DA0+0x6f8` `AILinearTaskThreadManager::AIThread1TaskFunc` (`../../fnv_decomp/src/fallout/ai/ailineartaskthreadmanager.cpp#L843`)
- #23 `f_8C7190+0xc0` `ExecuteTask` (`../../fnv_decomp/src/bsshader/mtrenderingsystem.cpp#L9`) (tentativo)
- #24 `f_8C7720+0x2e8` `BSLinearTaskThread::ThreadProc` (`../../fnv_decomp/src/bscore/bslineartaskthread_h_unit.cpp#L4`)
- #25 `f_AA64D0+0x8c` `RunThreadProc` (`../../fnv_decomp/src/bscore/console/bsthread_console.cpp#L69`) (tentativo)

## f_86A850 · second-launch.log (`../second-launch.log#L87`)

CRASH: signal 6 code -1 at address 0x288d00000b67 (thread 2962)

PC nativo `libc.so+0x789f0` · Dirección de acceso en el juego `desconocida`

- #05 `f_86A850+0x41cc` `main` (`../../fnv_decomp/src/fallout/misc/main.cpp#L5745`)
- #06 `f_ECC4DB+0x1d18` Sin correspondencia

## unknown · startup.log (`../startup.log#L2654`)

CRASH: signal 11 code 2 at address 0x6a019c3000 (thread 990)

PC nativo `desconocido` · Dirección de acceso en el juego `0x0`


## libc.so · touch-metrics-prior.log (`../touch-metrics-prior.log#L236651`)

CRASH: signal 6 code -1 at address 0x288d00001380 (thread 5046)

PC nativo `libc.so+0x72abc` · Dirección de acceso en el juego `desconocida`


## f_559450 · watchdog-load-runtime-crash.log (`../watchdog-load-runtime-crash.log#L703`)

CRASH: signal 11 code 2 at address 0x71a7f01008 (thread 15291)

PC nativo `libmain.so+0x2b51a50` · Dirección de acceso en el juego `0x8`

- #03 `f_559450+0x40` `Modelloader_GetReferencedThis` (`../../fnv_decomp/src/fallout_shared/modelloader.cpp#L3420`) (tentativo) **(PC del fallo)**
- #04 `f_493BD0+0xd8` `Animation::UpdateSceneGraphNoController` (`../../fnv_decomp/src/fallout_shared/animation.cpp#L6433`)
- #05 `f_95C730+0x4fc` `PlayerCharacter::FinishLoadGame` (`../../fnv_decomp/src/fallout/ai/playercharacter.cpp#L35727`)
- #06 `f_8492B0+0x81c` `BGSSaveLoadGame::InitForms` (`../../fnv_decomp/src/fallout/misc/saveload/bgssaveloadgame.cpp#L2410`)
- #07 `f_847DF0+0x3768` `BGSSaveLoadGame::LoadGame` (`../../fnv_decomp/src/fallout/misc/saveload/bgssaveloadgame.cpp#L2120`)
- #08 `f_850760+0x360` `BGSSaveLoadManager::LoadGame` (`../../fnv_decomp/src/fallout/misc/saveload/bgssaveloadmanager.cpp#L355`)
- #09 `f_8467B0+0xc0` `LoadSaveEntry` (`../../fnv_decomp/src/fallout/misc/saveload/bgssaveloadfile.cpp#L251`) (tentativo)
- #10 `f_7D3190+0x74c` `HandleSaveLoadMenuAction` (`../../fnv_decomp/src/fallout/interface/menus/startmenu.cpp#L2217`) (tentativo)
- #11 `f_7CE9B0+0x16f8` `StartMenu::DoClick` (`../../fnv_decomp/src/fallout/interface/menus/startmenu.cpp#L5306`)
- #12 `f_70F6E0+0x2504` `HandleGamepadButton` (`../../fnv_decomp/src/fallout/interface/interfacemanager.cpp#L5116`) (tentativo)
- #13 `f_70C4A0+0x7c00` `InterfaceManager::Idle` (`../../fnv_decomp/src/fallout/interface/interfacemanager.cpp#L2526`)
- #14 `f_702810+0x158` `Interface::Idle` (`../../fnv_decomp/src/fallout/interface/interface.cpp#L797`)
- #15 `f_86FD70+0xac` `TESMain_OnIdle_DoInterfaceIdle` (`../../fnv_decomp/src/fallout/misc/main.cpp#L862`) (tentativo)
- #16 `f_86E650+0x2564` `Main::OnIdle` (`../../fnv_decomp/src/fallout/misc/main.cpp#L8151`)
- #17 `f_86A850+0x4370` `main` (`../../fnv_decomp/src/fallout/misc/main.cpp#L5745`)
- #18 `f_ECC4DB+0x800` Sin correspondencia
