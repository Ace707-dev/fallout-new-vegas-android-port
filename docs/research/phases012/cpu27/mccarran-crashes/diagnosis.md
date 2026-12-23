# Diagnóstico de cierres

## crash-04.log

CRASH: signal 6 code -1 at address 0x288d000052a5 (thread 21185)

- `FNVCache: session=1797930100 mode=W window=2 frames=300 fps=12.04 cpu_ms_frame=90.134 p95_ms=39.26 max_ms=13153.83 mismatch=0 failures=0`
- `bad call: target=8bfc4d89 esp=103ff400 ecx=0101dce4 edx=8bfc4d89`
- `FATAL: no recompiled code at 8bfc4d89 (return address 00a59c76)`

### Pila del juego

- 05 · `f_A59C60` · FUN_00a59c60_cls::NiAVObject_Update (blk_00a40000_o2.cpp, línea 1616)
- 06 · `f_713E20` · InterfaceManager::UpdateTileModels (interfacemanager.cpp, línea 12970)
- 07 · `f_A04200` · Tile::UpdateAll (tile_ob1_variant.cpp, línea 2595)
- 08 · `f_A04200` · Tile::UpdateAll (tile_ob1_variant.cpp, línea 2595)
- 09 · `f_78D080` · LoadingMenu::ShowChanges (loadingmenu.cpp, línea 814)
- 10 · `f_7890E0` · LoadingMenu::_Create (loadingmenu.cpp, línea 1114)
- 11 · `f_788CC0` · LoadingMenu::Create (loadingmenu.cpp, línea 2253)
- 12 · `f_705E00` · Interface::CreateLoadingMenu (interface.cpp, línea 387)
- 13 · `f_457D70` · TES::ShowLoadingMenu (tes.cpp, línea 7992)
- 14 · `f_93CDF0` · PlayerCharacter::FastTravel (playercharacter.cpp, línea 9417)
- 15 · `f_93BEA0` · PlayerCharacter::HandlePositionPlayerRequest (playercharacter.cpp, línea 6921)
- 16 · `f_86F940` · Main::OnIdle_UpdatePlayer (main.cpp, línea 13675)
- 17 · `f_86E650` · Main::OnIdle (main.cpp, línea 8151)
- 18 · `f_86A850` · main (main.cpp, línea 5745)
- 19 · `f_ECC4DB` · f_ECC4DB

## crash-05.log

CRASH: signal 7 code 1 at address 0x71efcab08a (thread 21626)

- `FNVCache: session=1797930156 mode=W window=2 frames=300 fps=12.43 cpu_ms_frame=84.168 p95_ms=38.41 max_ms=12303.41 mismatch=0 failures=0`

### Pila del juego

- 05 · `f_401970` · NiRefObject::DecRefCount (bgsdehydration.cpp, línea 286)
- 06 · `f_45CEC0` · ??1?$NiPointer@VNiNode@@@@QAE@XZ (actormover.cpp, línea 792)
- 07 · `f_8228F0` · GO::FUN_008228f0 (blk_00820000_od.cpp, línea 555)
- 08 · `f_822820` · VParticleShaderProperty::V?$NiPointer::?$BSSimpleArray::ReleaseElements (magicshaderhiteffect.cpp, línea 521)
- 09 · `f_6C6200` · VParticleShaderProperty::V?$NiPointer::?$BSSimpleArray::RemoveAll (magicshaderhiteffect.cpp, línea 465)
- 10 · `f_87D480` · Arr3520::ResetVirtualTableAndRemoveAll (blk_00860000_od.cpp, línea 547)
- 11 · `f_C5AC00` · ??1FUN_00c5ac00@fnv_00c5ac00@@UAE@XZ (blk_00c40000_od_ob1_variant.cpp, línea 13410)
- 12 · `f_C5BAE0` · BSPortalGraph::`scalar deleting destructor' (blk_00c40000_od.cpp, línea 1643)
- 13 · `f_CFCC20` · NiRefObject::DeleteThis (nirefobject.cpp, línea 5)
- 14 · `f_401970` · NiRefObject::DecRefCount (bgsdehydration.cpp, línea 286)
- 15 · `f_66B0D0` · ??4?$NiPointer@VNiAVObject@@@@QAEAAV0@PAVNiAVObject@@@Z (nishader.cpp, línea 13)
- 16 · `f_583270` · TESWorldSpace::ClearPortalGraph (tesworldspace.cpp, línea 1635)
- 17 · `f_545C10` · TESObjectCELL::ClearPortalGraph (tesobjectcell.cpp, línea 6522)
- 18 · `f_54B750` · TESObjectCELL::ClearReference3D (tesobjectcell.cpp, línea 12920)
- 19 · `f_462290` · TESDataHandler::UnloadCell (tesdatahandler.cpp, línea 5284)
- 20 · `f_455200` · TES::FreeExteriorBuffer (tes.cpp, línea 2583)
- 21 · `f_4539A0` · TES::ClearAllCells (tes.cpp, línea 5136)
- 22 · `f_93D500` · PlayerCharacter::ClearCellsIfTargetNotLoaded (playercharacter.cpp, línea 9663)
- 23 · `f_93CCE0` · PlayerCharacter::PositionPlayerExterior (playercharacter.cpp, línea 8532)
- 24 · `f_93BEA0` · PlayerCharacter::HandlePositionPlayerRequest (playercharacter.cpp, línea 6921)
- 25 · `f_86F940` · Main::OnIdle_UpdatePlayer (main.cpp, línea 13675)
- 26 · `f_86E650` · Main::OnIdle (main.cpp, línea 8151)
- 27 · `f_86A850` · main (main.cpp, línea 5745)
- 28 · `f_ECC4DB` · f_ECC4DB

## crash-06.log

CRASH: signal 6 code -1 at address 0x288d00007b48 (thread 31608)


### Pila del juego


## log.previous.txt

CRASH: signal 7 code 1 at address 0x71efcab08a (thread 21626)

- `FNVCache: session=1797930156 mode=W window=2 frames=300 fps=12.43 cpu_ms_frame=84.168 p95_ms=38.41 max_ms=12303.41 mismatch=0 failures=0`

### Pila del juego

- 05 · `f_401970` · NiRefObject::DecRefCount (bgsdehydration.cpp, línea 286)
- 06 · `f_45CEC0` · ??1?$NiPointer@VNiNode@@@@QAE@XZ (actormover.cpp, línea 792)
- 07 · `f_8228F0` · GO::FUN_008228f0 (blk_00820000_od.cpp, línea 555)
- 08 · `f_822820` · VParticleShaderProperty::V?$NiPointer::?$BSSimpleArray::ReleaseElements (magicshaderhiteffect.cpp, línea 521)
- 09 · `f_6C6200` · VParticleShaderProperty::V?$NiPointer::?$BSSimpleArray::RemoveAll (magicshaderhiteffect.cpp, línea 465)
- 10 · `f_87D480` · Arr3520::ResetVirtualTableAndRemoveAll (blk_00860000_od.cpp, línea 547)
- 11 · `f_C5AC00` · ??1FUN_00c5ac00@fnv_00c5ac00@@UAE@XZ (blk_00c40000_od_ob1_variant.cpp, línea 13410)
- 12 · `f_C5BAE0` · BSPortalGraph::`scalar deleting destructor' (blk_00c40000_od.cpp, línea 1643)
- 13 · `f_CFCC20` · NiRefObject::DeleteThis (nirefobject.cpp, línea 5)
- 14 · `f_401970` · NiRefObject::DecRefCount (bgsdehydration.cpp, línea 286)
- 15 · `f_66B0D0` · ??4?$NiPointer@VNiAVObject@@@@QAEAAV0@PAVNiAVObject@@@Z (nishader.cpp, línea 13)
- 16 · `f_583270` · TESWorldSpace::ClearPortalGraph (tesworldspace.cpp, línea 1635)
- 17 · `f_545C10` · TESObjectCELL::ClearPortalGraph (tesobjectcell.cpp, línea 6522)
- 18 · `f_54B750` · TESObjectCELL::ClearReference3D (tesobjectcell.cpp, línea 12920)
- 19 · `f_462290` · TESDataHandler::UnloadCell (tesdatahandler.cpp, línea 5284)
- 20 · `f_455200` · TES::FreeExteriorBuffer (tes.cpp, línea 2583)
- 21 · `f_4539A0` · TES::ClearAllCells (tes.cpp, línea 5136)
- 22 · `f_93D500` · PlayerCharacter::ClearCellsIfTargetNotLoaded (playercharacter.cpp, línea 9663)
- 23 · `f_93CCE0` · PlayerCharacter::PositionPlayerExterior (playercharacter.cpp, línea 8532)
- 24 · `f_93BEA0` · PlayerCharacter::HandlePositionPlayerRequest (playercharacter.cpp, línea 6921)
- 25 · `f_86F940` · Main::OnIdle_UpdatePlayer (main.cpp, línea 13675)
- 26 · `f_86E650` · Main::OnIdle (main.cpp, línea 8151)
- 27 · `f_86A850` · main (main.cpp, línea 5745)
- 28 · `f_ECC4DB` · f_ECC4DB
