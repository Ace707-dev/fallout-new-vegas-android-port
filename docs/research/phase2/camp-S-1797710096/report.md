# Perfil de CPU por función

80 ventanas completas · 40 pares · 0 incidencias de lectura.

La prioridad usa el tiempo propio estimado del hilo de presentación. Los tiempos se expresan en ms por cuadro muestreado. Las ventanas con pérdidas quedan fuera de la clasificación.

Inicio cubre los primeros 120 segundos registrados. Sostenido empieza a los 300 segundos. Consultar el estado térmico en windows.csv antes de interpretar esas etapas.

Las diferencias de pairs.csv son perfil menos control. Cambiar de escena o cargar una partida puede alterar la comparación.

## Comparación por periodo y estado térmico de Android

Solo las ventanas de control aportan FPS y CPU a esta tabla. El estado térmico es el observado al cerrar la ventana.

| Sesión | Modo | Periodo | Estado | Ventanas | FPS | CPU ms/cuadro | Batería °C |
|---|---|---|---|---:|---:|---:|---:|
| 1797710096 | S | inicio | 0 | 5 | 29.76 | 44.38 | s/d |
| 1797710096 | S | intermedio | 0 | 9 | 30.00 | 52.76 | s/d |
| 1797710096 | S | sostenido | 0 | 2 | 29.90 | 53.32 | s/d |
| 1797710096 | S | sostenido | 1 | 24 | 28.44 | 74.40 | s/d |

## 1797710096 · S · inicio

| Dirección | Función | Llamadas/cuadro | Propio | Presentación | Calidad |
|---|---|---:|---:|---:|---|
| 0044E550 | Owner_44e550::j_GetFirst_LockFreeMapInterface_LockFreeMap_PAVTESObjectREFR_V_NiPointer_VQueuedReference_QAE_NIAAPAVTESObjectREFR_AAV_NiPointer_VQueuedReference_Z | 5039.0 | 9.605222 | 9.605222 | medir A/B |
| 00B98E80 | DrawGeometryPass | 1590.1 | 8.663497 | 8.663497 | medir A/B |
| 0044B8D0 | FUN_0044b8d0_Class::ProcessIteration | 1.0 | 4.383794 | 4.383794 | medir A/B |
| 0062C250 | ??DNiTransform@@QBE?AV0@ABV0@@Z | 2750.333 | 4.504864 | 4.161166 | medir A/B |
| 00B994F0 | BSBatchRenderer::RenderPassImmediately | 1687.4 | 3.754215 | 3.754215 | medir A/B |
| 00559450 | Modelloader_GetReferencedThis | 17917.767 | 3.828907 | 3.562788 | revisar ruido |
| 00A5DD70 | NiNode::UpdateDownwardPass | 832.033 | 3.452274 | 3.452274 | medir A/B |
| 00A59E00 | NiAVObject::OnVisible | 4090.9 | 3.356217 | 3.356217 | medir A/B |
| 00E74840 | fnv_00e74840::Renderer::DrawGeometry | 1513.4 | 2.033972 | 2.033972 | medir A/B |
| 00439E90 | Point3Offset::ProjectileLaunched | 4940.8 | 2.060503 | 1.968618 | medir A/B |
| 00A5DBE0 | NiNode::OnVisible | 1684.8 | 1.812706 | 1.812706 | medir A/B |
| 004B4500 | ??DNiMatrix3@@QBE?AVNiPoint3@@ABV1@@Z | 3054.967 | 1.394819 | 1.279093 | medir A/B |

## 1797710096 · S · intermedio

| Dirección | Función | Llamadas/cuadro | Propio | Presentación | Calidad |
|---|---|---:|---:|---:|---|
| 00B98E80 | DrawGeometryPass | 2299.556 | 13.337091 | 13.337091 | medir A/B |
| 0062C250 | ??DNiTransform@@QBE?AV0@ABV0@@Z | 3859.185 | 6.892921 | 6.339775 | medir A/B |
| 00B994F0 | BSBatchRenderer::RenderPassImmediately | 2434.0 | 5.585274 | 5.585274 | medir A/B |
| 00A5DD70 | NiNode::UpdateDownwardPass | 1165.148 | 5.25258 | 5.25258 | medir A/B |
| 00A59E00 | NiAVObject::OnVisible | 5821.074 | 5.236463 | 5.236463 | medir A/B |
| 0044E550 | Owner_44e550::j_GetFirst_LockFreeMapInterface_LockFreeMap_PAVTESObjectREFR_V_NiPointer_VQueuedReference_QAE_NIAAPAVTESObjectREFR_AAV_NiPointer_VQueuedReference_Z | 5039.0 | 4.615756 | 4.615756 | medir A/B |
| 00E74840 | fnv_00e74840::Renderer::DrawGeometry | 2197.63 | 3.149129 | 3.149129 | medir A/B |
| 00439E90 | Point3Offset::ProjectileLaunched | 6985.741 | 3.300745 | 3.146744 | medir A/B |
| 00A5DBE0 | NiNode::OnVisible | 2408.944 | 2.807443 | 2.807443 | medir A/B |
| 0044B8D0 | FUN_0044b8d0_Class::ProcessIteration | 1.0 | 2.424514 | 2.424514 | medir A/B |
| 004B4500 | ??DNiMatrix3@@QBE?AVNiPoint3@@ABV1@@Z | 4278.5 | 2.199702 | 2.016325 | medir A/B |
| 00B64020 | ProcessCommands | 2234.833 | 1.879797 | 1.879797 | medir A/B |

## 1797710096 · S · sostenido

| Dirección | Función | Llamadas/cuadro | Propio | Presentación | Calidad |
|---|---|---:|---:|---:|---|
| 00B98E80 | DrawGeometryPass | 2308.743 | 15.95174 | 15.95174 | medir A/B |
| 0062C250 | ??DNiTransform@@QBE?AV0@ABV0@@Z | 3897.861 | 8.975077 | 7.925684 | medir A/B |
| 00B994F0 | BSBatchRenderer::RenderPassImmediately | 2444.576 | 6.787474 | 6.787474 | medir A/B |
| 00A59E00 | NiAVObject::OnVisible | 5851.917 | 6.579427 | 6.579427 | medir A/B |
| 00A5DD70 | NiNode::UpdateDownwardPass | 1169.826 | 6.444794 | 6.444794 | medir A/B |
| 0044E550 | Owner_44e550::j_GetFirst_LockFreeMapInterface_LockFreeMap_PAVTESObjectREFR_V_NiPointer_VQueuedReference_QAE_NIAAPAVTESObjectREFR_AAV_NiPointer_VQueuedReference_Z | 5039.0 | 5.66782 | 5.66782 | medir A/B |
| 00439E90 | Point3Offset::ProjectileLaunched | 7009.542 | 4.51183 | 4.122952 | medir A/B |
| 00E74840 | fnv_00e74840::Renderer::DrawGeometry | 2207.646 | 3.667415 | 3.667415 | medir A/B |
| 00A5DBE0 | NiNode::OnVisible | 2421.521 | 3.394151 | 3.394151 | medir A/B |
| 0044B8D0 | FUN_0044b8d0_Class::ProcessIteration | 1.0 | 2.803347 | 2.803347 | medir A/B |
| 004B4500 | ??DNiMatrix3@@QBE?AVNiPoint3@@ABV1@@Z | 4332.368 | 3.229104 | 2.685451 | medir A/B |
| 004A3760 | NiPosData::ComputePositionAtTime | 4292.083 | 2.841164 | 2.476732 | medir A/B |

## 1797710096 · S · total

| Dirección | Función | Llamadas/cuadro | Propio | Presentación | Calidad |
|---|---|---:|---:|---:|---|
| 00B98E80 | DrawGeometryPass | 2212.009 | 14.373502 | 14.373502 | medir A/B |
| 0062C250 | ??DNiTransform@@QBE?AV0@ABV0@@Z | 3737.711 | 7.893749 | 7.054743 | medir A/B |
| 00B994F0 | BSBatchRenderer::RenderPassImmediately | 2342.443 | 6.10363 | 6.10363 | medir A/B |
| 0044E550 | Owner_44e550::j_GetFirst_LockFreeMapInterface_LockFreeMap_PAVTESObjectREFR_V_NiPointer_VQueuedReference_QAE_NIAAPAVTESObjectREFR_AAV_NiPointer_VQueuedReference_Z | 5039.0 | 5.936726 | 5.936726 | medir A/B |
| 00A59E00 | NiAVObject::OnVisible | 5612.899 | 5.83725 | 5.83725 | medir A/B |
| 00A5DD70 | NiNode::UpdateDownwardPass | 1124.272 | 5.768675 | 5.768675 | medir A/B |
| 00439E90 | Point3Offset::ProjectileLaunched | 6731.702 | 3.902451 | 3.60828 | medir A/B |
| 00E74840 | fnv_00e74840::Renderer::DrawGeometry | 2113.925 | 3.329737 | 3.329737 | medir A/B |
| 00A5DBE0 | NiNode::OnVisible | 2321.605 | 3.047109 | 3.047109 | medir A/B |
| 0044B8D0 | FUN_0044b8d0_Class::ProcessIteration | 1.0 | 2.921577 | 2.921577 | medir A/B |
| 004B4500 | ??DNiMatrix3@@QBE?AVNiPoint3@@ABV1@@Z | 4151.531 | 2.743945 | 2.341927 | medir A/B |
| 004A3760 | NiPosData::ComputePositionAtTime | 4115.224 | 2.433152 | 2.155544 | medir A/B |

## 1797710096 · S · térmico 0

| Dirección | Función | Llamadas/cuadro | Propio | Presentación | Calidad |
|---|---|---:|---:|---:|---|
| 00B98E80 | DrawGeometryPass | 2078.781 | 11.978386 | 11.978386 | medir A/B |
| 0044E550 | Owner_44e550::j_GetFirst_LockFreeMapInterface_LockFreeMap_PAVTESObjectREFR_V_NiPointer_VQueuedReference_QAE_NIAAPAVTESObjectREFR_AAV_NiPointer_VQueuedReference_Z | 5039.0 | 6.219991 | 6.219991 | medir A/B |
| 0062C250 | ??DNiTransform@@QBE?AV0@ABV0@@Z | 3522.885 | 6.222124 | 5.727859 | medir A/B |
| 00B994F0 | BSBatchRenderer::RenderPassImmediately | 2201.688 | 5.053493 | 5.053493 | medir A/B |
| 00A5DD70 | NiNode::UpdateDownwardPass | 1063.479 | 4.737037 | 4.737037 | medir A/B |
| 00A59E00 | NiAVObject::OnVisible | 5281.26 | 4.703536 | 4.703536 | medir A/B |
| 0044B8D0 | FUN_0044b8d0_Class::ProcessIteration | 1.0 | 3.055043 | 3.055043 | medir A/B |
| 00E74840 | fnv_00e74840::Renderer::DrawGeometry | 1984.729 | 2.828923 | 2.828923 | medir A/B |
| 00439E90 | Point3Offset::ProjectileLaunched | 6354.542 | 2.958909 | 2.821663 | medir A/B |
| 00A5DBE0 | NiNode::OnVisible | 2182.906 | 2.524313 | 2.524313 | medir A/B |
| 00559450 | Modelloader_GetReferencedThis | 19895.552 | 2.284053 | 1.855543 | revisar ruido |
| 004B4500 | ??DNiMatrix3@@QBE?AVNiPoint3@@ABV1@@Z | 3906.417 | 1.979129 | 1.814514 | medir A/B |

## 1797710096 · S · térmico 1

| Dirección | Función | Llamadas/cuadro | Propio | Presentación | Calidad |
|---|---|---:|---:|---:|---|
| 00B98E80 | DrawGeometryPass | 2308.902 | 16.115405 | 16.115405 | medir A/B |
| 0062C250 | ??DNiTransform@@QBE?AV0@ABV0@@Z | 3893.947 | 9.109476 | 8.019749 | medir A/B |
| 00B994F0 | BSBatchRenderer::RenderPassImmediately | 2444.811 | 6.867365 | 6.867365 | medir A/B |
| 00A59E00 | NiAVObject::OnVisible | 5854.091 | 6.66177 | 6.66177 | medir A/B |
| 00A5DD70 | NiNode::UpdateDownwardPass | 1168.485 | 6.518957 | 6.518957 | medir A/B |
| 0044E550 | Owner_44e550::j_GetFirst_LockFreeMapInterface_LockFreeMap_PAVTESObjectREFR_V_NiPointer_VQueuedReference_QAE_NIAAPAVTESObjectREFR_AAV_NiPointer_VQueuedReference_Z | 5039.0 | 5.730715 | 5.730715 | medir A/B |
| 00439E90 | Point3Offset::ProjectileLaunched | 7006.0 | 4.588664 | 4.180365 | medir A/B |
| 00E74840 | fnv_00e74840::Renderer::DrawGeometry | 2207.886 | 3.693964 | 3.693964 | medir A/B |
| 00A5DBE0 | NiNode::OnVisible | 2422.477 | 3.427325 | 3.427325 | medir A/B |
| 0044B8D0 | FUN_0044b8d0_Class::ProcessIteration | 1.0 | 2.82451 | 2.82451 | medir A/B |
| 004B4500 | ??DNiMatrix3@@QBE?AVNiPoint3@@ABV1@@Z | 4329.795 | 3.300175 | 2.725499 | medir A/B |
| 004A3760 | NiPosData::ComputePositionAtTime | 4288.25 | 2.896245 | 2.514006 | medir A/B |
