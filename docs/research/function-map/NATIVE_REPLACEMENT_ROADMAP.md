# Mapa de funciones · New Vegas 1.4.0.525

Explorar funciones (`index.html`) · [Tabla completa](functions.csv) · [Símbolos sin entrada](unmatched.csv)

92770 entradas del recompilador. 68406 coinciden por dirección con el decomp.

## Cobertura

- ajustada · 9
- instrumentada · 2
- nativa · 4
- parcial · 4
- protección · 4
- recompilada · 92747
- alta · 19520
- baja · 13192
- media · 60058
- direct · 416763
- dispatch · 1183
- dynamic · 2429
- indirect · 60189
- legacy · 421
- main · 231
- crashes · 60
- windows · 933
- rejected · 541
- unmatched · 251

## Funciones recurrentes en el perfil del hilo principal

Orden por presencia en bloques históricos. El máximo corresponde a un bloque. Las sesiones mezclan escenas y modos.

| Dirección | Función | Bloques | Máximo | Complejidad | Estado |
|---|---|---:|---:|---|---|
| 00AA6AA0 (`index.html#00AA6AA0`) | MemoryPool::Allocate | 230 | 2.8 % | media | ajustada |
| 0044E550 (`index.html#0044E550`) | Owner_44e550::j_GetFirst_LockFreeMapInterface_LockFreeMap_PAVTESObjectREFR_V_NiPointer_VQueuedReference_QAE_NIAAPAVTESObjectREFR_AAV_NiPointer_VQueuedReference_Z | 221 | 10.1 % | alta | ajustada |
| 00E6FBB0 (`index.html#00E6FBB0`) | XRenderer::NiDX9Renderer_SetModelTransform | 214 | 1.6 % | alta | recompilada |
| 00A59E00 (`index.html#00A59E00`) | NiAVObject::OnVisible | 213 | 1.5 % | alta | recompilada |
| 00B64020 (`index.html#00B64020`) | ProcessCommands | 212 | 2.4 % | alta | ajustada |
| 00E71FE0 (`index.html#00E71FE0`) | GeometryPacketBuilder::PrepareGeometryPacket | 212 | 1.6 % | alta | recompilada |
| 00E74840 (`index.html#00E74840`) | fnv_00e74840::Renderer::DrawGeometry | 184 | 1.3 % | alta | recompilada |
| 00A7F3F0 (`index.html#00A7F3F0`) | NiBound::Merge | 177 | 1.4 % | media | recompilada |
| 00416870 (`index.html#00416870`) | FUN_00416870_t::SetComponents | 173 | 1.6 % | baja | ajustada |
| 00A5DD70 (`index.html#00A5DD70`) | NiNode::UpdateDownwardPass | 163 | 2.1 % | alta | ajustada |
| 00439E90 (`index.html#00439E90`) | Point3Offset::ProjectileLaunched | 157 | 1.5 % | media | recompilada |
| 0062C250 (`index.html#0062C250`) | NiTransform::operator* | 155 | 1.6 % | media | nativa |
| 00B9A120 (`index.html#00B9A120`) | BSBatchRenderer::RenderNextRenderPass | 152 | 1.3 % | alta | recompilada |
| 00E90B10 (`index.html#00E90B10`) | fnv_00e90b10::FUN_00e90b10_shell::GetTextureData | 144 | 1.1 % | alta | recompilada |
| 0043F8D0 (`index.html#0043F8D0`) | ??DNiMatrix3@@QBE?AV0@ABV0@@Z | 133 | 1.8 % | media | ajustada |
| 004B4500 (`index.html#004B4500`) | ??DNiMatrix3@@QBE?AVNiPoint3@@ABV1@@Z | 132 | 1.8 % | media | recompilada |
| 00A7FDD0 (`index.html#00A7FDD0`) | NiBound::Update | 128 | 1.5 % | media | recompilada |
| 00B70820 (`index.html#00B70820`) | UpdateWaterTint | 113 | 1 % | alta | parcial |
| 00E826D0 (`index.html#00E826D0`) | NiD3DShaderConstantMap::ConfigureShaderConstantMap | 108 | 1.1 % | alta | recompilada |
| 0044B8D0 (`index.html#0044B8D0`) | FUN_0044b8d0_Class::ProcessIteration | 104 | 7.8 % | alta | recompilada |
| 00A5DBE0 (`index.html#00A5DBE0`) | NiNode::OnVisible | 97 | 1 % | media | recompilada |
| 00559450 (`index.html#00559450`) | Modelloader_GetReferencedThis | 74 | 2.4 % | baja | ajustada |
| 004A3760 (`index.html#004A3760`) | NiPosData::ComputePositionAtTime | 74 | 1 % | media | recompilada |
| 00E72C20 (`index.html#00E72C20`) | FUN_00e72c20_cls::NiDX9Renderer_IsHardwareSkinned | 73 | 1 % | alta | recompilada |
| 00439EF0 (`index.html#00439EF0`) | FUN_00439ef0_class::SubtractIntoVector | 63 | 1.1 % | media | recompilada |

## Interpretación

La complejidad describe el código generado. El estado refleja las rutas experimentales inventariadas. Verificar el modo activo antes de comparar.
Las pilas sitúan funciones en un cierre y por sí solas no identifican la causa. Los contadores pueden solaparse. No sumar tiempos inclusivos.
Las llamadas indirectas conservan su expresión en SQLite. Las entradas rechazadas no pertenecen al conjunto ejecutable indexado.

## Identificación

- exe_sha256 · 19406942e48724d797300c4ea6be9ac69a32f670b8c35db09279a2258422739f
- version · 1.4.0.525
- schema · 1
- units_sha256 · c2a4cb73a34d2028b8509977111f1cb21981e846152425445c1397972156919d
- generated_sha256 · 85f5cedb0b54ade7f4deec0de04ff5d3d9bfc65aa4fe2257544388274c277059
- logs_scanned · 449
