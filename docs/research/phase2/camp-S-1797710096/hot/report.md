# Perfil de CPU por función

12 ventanas completas · 6 pares · 0 incidencias de lectura.

La prioridad usa el tiempo propio estimado del hilo de presentación. Los tiempos se expresan en ms por cuadro muestreado. Las ventanas con pérdidas quedan fuera de la clasificación.

Inicio cubre los primeros 120 segundos registrados. Sostenido empieza a los 300 segundos. Consultar el estado térmico en windows.csv antes de interpretar esas etapas.

Las diferencias de pairs.csv son perfil menos control. Cambiar de escena o cargar una partida puede alterar la comparación.

## Comparación por periodo y estado térmico de Android

Solo las ventanas de control aportan FPS y CPU a esta tabla. El estado térmico es el observado al cerrar la ventana.

| Sesión | Modo | Periodo | Estado | Ventanas | FPS | CPU ms/cuadro | Batería °C |
|---|---|---|---|---:|---:|---:|---:|
| 1797710096 | S | inicio | 1 | 5 | 27.67 | 79.14 | s/d |
| 1797710096 | S | intermedio | 1 | 1 | 25.52 | 82.78 | s/d |

## 1797710096 · S · inicio

| Dirección | Función | Llamadas/cuadro | Propio | Presentación | Calidad |
|---|---|---:|---:|---:|---|
| 00B98E80 | DrawGeometryPass | 2293.567 | 19.012829 | 19.012829 | medir A/B |
| 0062C250 | ??DNiTransform@@QBE?AV0@ABV0@@Z | 3880.833 | 10.221649 | 8.993141 | medir A/B |
| 00B994F0 | BSBatchRenderer::RenderPassImmediately | 2428.567 | 8.374792 | 8.374792 | medir A/B |
| 00A59E00 | NiAVObject::OnVisible | 5836.233 | 7.779642 | 7.779642 | medir A/B |
| 00A5DD70 | NiNode::UpdateDownwardPass | 1170.9 | 7.668084 | 7.668084 | medir A/B |
| 0044E550 | Owner_44e550::j_GetFirst_LockFreeMapInterface_LockFreeMap_PAVTESObjectREFR_V_NiPointer_VQueuedReference_QAE_NIAAPAVTESObjectREFR_AAV_NiPointer_VQueuedReference_Z | 5039.0 | 6.408511 | 6.408511 | medir A/B |
| 00439E90 | Point3Offset::ProjectileLaunched | 6975.667 | 5.309741 | 4.849758 | medir A/B |
| 00E74840 | fnv_00e74840::Renderer::DrawGeometry | 2193.067 | 4.392845 | 4.392845 | medir A/B |
| 00A5DBE0 | NiNode::OnVisible | 2410.633 | 3.856202 | 3.856202 | medir A/B |
| 004B4500 | ??DNiMatrix3@@QBE?AVNiPoint3@@ABV1@@Z | 4321.567 | 3.803649 | 3.184904 | medir A/B |
| 00B64020 | ProcessCommands | 2265.667 | 3.144795 | 3.144795 | medir A/B |
| 0044B8D0 | FUN_0044b8d0_Class::ProcessIteration | 1.0 | 3.012172 | 3.012172 | medir A/B |

## 1797710096 · S · total

| Dirección | Función | Llamadas/cuadro | Propio | Presentación | Calidad |
|---|---|---:|---:|---:|---|
| 00B98E80 | DrawGeometryPass | 2293.567 | 19.012829 | 19.012829 | medir A/B |
| 0062C250 | ??DNiTransform@@QBE?AV0@ABV0@@Z | 3880.833 | 10.221649 | 8.993141 | medir A/B |
| 00B994F0 | BSBatchRenderer::RenderPassImmediately | 2428.567 | 8.374792 | 8.374792 | medir A/B |
| 00A59E00 | NiAVObject::OnVisible | 5836.233 | 7.779642 | 7.779642 | medir A/B |
| 00A5DD70 | NiNode::UpdateDownwardPass | 1170.9 | 7.668084 | 7.668084 | medir A/B |
| 0044E550 | Owner_44e550::j_GetFirst_LockFreeMapInterface_LockFreeMap_PAVTESObjectREFR_V_NiPointer_VQueuedReference_QAE_NIAAPAVTESObjectREFR_AAV_NiPointer_VQueuedReference_Z | 5039.0 | 6.408511 | 6.408511 | medir A/B |
| 00439E90 | Point3Offset::ProjectileLaunched | 6975.667 | 5.309741 | 4.849758 | medir A/B |
| 00E74840 | fnv_00e74840::Renderer::DrawGeometry | 2193.067 | 4.392845 | 4.392845 | medir A/B |
| 00A5DBE0 | NiNode::OnVisible | 2410.633 | 3.856202 | 3.856202 | medir A/B |
| 004B4500 | ??DNiMatrix3@@QBE?AVNiPoint3@@ABV1@@Z | 4321.567 | 3.803649 | 3.184904 | medir A/B |
| 00B64020 | ProcessCommands | 2265.667 | 3.144795 | 3.144795 | medir A/B |
| 0044B8D0 | FUN_0044b8d0_Class::ProcessIteration | 1.0 | 3.012172 | 3.012172 | medir A/B |

## 1797710096 · S · térmico 1

| Dirección | Función | Llamadas/cuadro | Propio | Presentación | Calidad |
|---|---|---:|---:|---:|---|
| 00B98E80 | DrawGeometryPass | 2293.567 | 19.012829 | 19.012829 | medir A/B |
| 0062C250 | ??DNiTransform@@QBE?AV0@ABV0@@Z | 3880.833 | 10.221649 | 8.993141 | medir A/B |
| 00B994F0 | BSBatchRenderer::RenderPassImmediately | 2428.567 | 8.374792 | 8.374792 | medir A/B |
| 00A59E00 | NiAVObject::OnVisible | 5836.233 | 7.779642 | 7.779642 | medir A/B |
| 00A5DD70 | NiNode::UpdateDownwardPass | 1170.9 | 7.668084 | 7.668084 | medir A/B |
| 0044E550 | Owner_44e550::j_GetFirst_LockFreeMapInterface_LockFreeMap_PAVTESObjectREFR_V_NiPointer_VQueuedReference_QAE_NIAAPAVTESObjectREFR_AAV_NiPointer_VQueuedReference_Z | 5039.0 | 6.408511 | 6.408511 | medir A/B |
| 00439E90 | Point3Offset::ProjectileLaunched | 6975.667 | 5.309741 | 4.849758 | medir A/B |
| 00E74840 | fnv_00e74840::Renderer::DrawGeometry | 2193.067 | 4.392845 | 4.392845 | medir A/B |
| 00A5DBE0 | NiNode::OnVisible | 2410.633 | 3.856202 | 3.856202 | medir A/B |
| 004B4500 | ??DNiMatrix3@@QBE?AVNiPoint3@@ABV1@@Z | 4321.567 | 3.803649 | 3.184904 | medir A/B |
| 00B64020 | ProcessCommands | 2265.667 | 3.144795 | 3.144795 | medir A/B |
| 0044B8D0 | FUN_0044b8d0_Class::ProcessIteration | 1.0 | 3.012172 | 3.012172 | medir A/B |
