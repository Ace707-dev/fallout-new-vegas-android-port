# Fase 3.1 · Prioridades ARM64 para Fallout New Vegas

[Explorador interactivo](index.html) · [100 candidatas](top100.csv) · [6.788 funciones activas](activas.csv)

## Decisión propuesta

Medir primero **MemoryPool::GetFreePageIndex** (0x00AA6DB0, puesto 6). En la captura tiene 4.753.592 entradas y un bloque con 7.087.631.686 ejecuciones. Son unas 1.491 ejecuciones de ese bloque por entrada, no 1.491 llamadas a la función. La implementación busca el primer 0xFFFF en palabras de 16 bits. El C recompilado lee la base en +0x48 y el límite en +0x4C. El único llamador directo identificado es MemoryPool::Allocate (0x00AA6AA0, retorno 0x00AA6ACE). Este último aparece en 230 de 231 perfiles históricos del hilo principal. La búsqueda en sí no aparece entre las funciones destacadas de esos perfiles. No atribuirle el tiempo del asignador.

1. Medir en la versión de control iteraciones, llamadas y nanosegundos propios por hilo. Separar carga, pausa, juego fijo y transición de celdas.
2. Comparar una búsqueda escalar nativa y una NEON de ocho palabras con cola escalar. Mantener el bloqueo del llamador. Validar índice inicial, último índice, coincidencias múltiples, ausencia, longitud cero y fin de página. No leer más allá del límite. Comprobar que la memoria permanece estable antes de ampliar el ancho de lectura.
3. Validar contra el original en entradas idénticas, comparar registros y devolver 0xFFFFFFFF cuando no hay coincidencia. Si los datos cambian durante la consulta, descartar la comparación. Conservar la ruta original ante discrepancias.
4. Siguiente lote recomendado por facilidad de prueba: 00416870, 00439EF0 y 00A7F3F0. Medir SetComponents y la resta por separado y en conjunto para no duplicar el ahorro de llamadas anidadas. Reservar NiNode::OnVisible para una prueba que mida el recorrido sin imputarle todo el trabajo de los hijos.

## Alcance

Se cruzaron 6.788 funciones activas de 12.792 entradas f_ en 13 de 64 módulos del juego Steam 1.4.0.525. 6.737 tienen ancla @fnv comprobada en el código, 34 solo archivo sin una línea inequívoca y 17 no tienen símbolo. Se encontraron los 6.788 símbolos en la biblioteca ARM64 de control. Los nombres de la comunidad pueden describir solo uno de varios usos de una misma dirección. Primero verificar el cuerpo y la convención de llamada.

La captura suma 3.510.774.972 entradas. El top 100 reúne 1.686.660.345 (48.0 % de las entradas). Esta proporción no es tiempo de CPU ni ahorro previsto. LLVM registró también auxiliares del recompilador. El máximo de 23.126.953.770 corresponde a par8 en exe_35.c, fuera del universo f_.

Se tomó el perfil acumulado de la ventana 30 de CPU27. La columna posteriores resta la instantánea de juego de la ventana 4, sin mezclar las capturas. Incluye recorrido, combate, VATS y tiempo de pausa. No permite atribución por escena ni por hilo. Comparar pico_bloque con llamadas para identificar bucles. pico_posterior es el máximo de las diferencias de contadores homólogos. No sumar contadores de bloques como si fueran llamadas.

## Criterio de prioridad

Quedaron 1.570 elegibles. Se apartaron las entradas sin ancla, protecciones y reemplazos existentes, rutas sensibles de sincronización, cuerpos triviales sin actividad significativa y funciones que conviene descomponer antes. activas.csv registra la primera causa de exclusión o el puesto entre todas las elegibles. No se excluyen por defecto los ajustes de C que todavía no sustituyen toda la función. El control ya ejecuta ARM64 generado. Aquí se evalúan implementaciones nativas directas que eviten parte de la emulación x86.

La puntuación es una heurística de ingeniería, sin unidades. Usa N entradas, D entradas posteriores, B máximo de bloque, S bytes del símbolo de CPU28 sin PGO, H perfiles históricos en los que aparece y C llamadores directos distintos. La escala logarítmica y los límites evitan que domine una sola función o un cuerpo enorme.

    trabajo = N × sqrt(min(S,1024)/64) + max(0,B−N)
    puntos = 5,5 × log10(1+trabajo) + 20 × ln(1+H)/ln(232)
           + 8 × D/N + min(9,3 × log2(max(1,B/N))) + 8 × min(1,C/10)
           − penalizaciones

indice_trabajo es el valor redondeado de trabajo, un indicador de carga relativa basado en actividad y tamaño estático. No representa ciclos, tiempo ni instrucciones dinámicas.

Se restan 6 puntos por riesgo medio y 16 por alto, 7 por más de 350 líneas, 3 por ajustes previos, 5 por símbolos menores de 80 bytes y 3 por identificación media. Riesgo alto incluye llamadas indirectas, sincronización, ciclo de vida o complejidad alta. Riesgo medio incluye llamadas directas, escrituras TS, múltiples ramas o historial en pilas. Hay excepciones por dirección tras revisar el decomp. El riesgo bajo aún requiere pruebas. La complejidad del mapa se calcula sobre el C generado. El contador de escrituras solo recoge TS8, TS16 y TS32. No es una prueba de pureza.

Los 231 perfiles históricos del hilo principal proceden de varias sesiones del índice local. pct_si_aparece es la media porcentual solo cuando aparece. Para 9 candidatas también hay una estimación inclusiva en el hilo de presentación de CPU26, control W=0 en Camp McCarran, ventanas 12–20 y 112–120, 48 cuadros muestreados sin pérdidas declaradas. Se resta la calibración del reloj, se exigen al menos 20 muestras cronometradas y se extrapola por llamadas/cuadro. Las funciones anidadas y recursivas se solapan y pueden superar el tiempo de cuadro. No sumar ni usar como coste propio. Cuando falta una medición, la celda queda vacía. El tamaño del símbolo tampoco mide instrucciones ejecutadas.

## Clasificación completa

| Puesto | Dirección x86 | Función u operación | Llamadas | Complejidad | Riesgo | Estrategia | Puntos |
|---:|---|---|---:|---|---|---|---:|
| 1 | 0x00416870 | Asignar tres componentes | 60.363.106 | baja | bajo | Piloto | 75.54 |
| 2 | 0x00A5DBE0 | NiNode::OnVisible | 3.563.861 | media | medio | Piloto | 70.94 |
| 3 | 0x00439EF0 | Resta de NiPoint3 | 46.846.371 | media | medio | Piloto | 69.43 |
| 4 | 0x00A7F3F0 | NiBound::Merge | 13.618.685 | media | medio | Piloto | 69.26 |
| 5 | 0x00559450 | Leer la palabra apuntada | 375.149.516 | baja | medio | Integrar | 68.86 |
| 6 | 0x00AA6DB0 | Buscar página libre | 4.753.592 | baja | medio | Piloto | 64.82 |
| 7 | 0x0044B8D0 | Iteración bajo bloqueo | 21.507 | alta | alto | Investigar | 62.00 |
| 8 | 0x00A59E00 | NiAVObject::OnVisible | 15.412.355 | alta | alto | Investigar | 59.42 |
| 9 | 0x00A1E380 | Buscar en BSMapBase | 2.190.387 | alta | alto | Investigar | 59.41 |
| 10 | 0x0044DEC0 | Leer sin el bit inferior | 297.527.080 | baja | medio | Integrar | 56.76 |
| 11 | 0x00436AA0 | Dirección de subobjeto | 29.322.196 | baja | bajo | Integrar | 56.72 |
| 12 | 0x0044E550 | Iterar LockFreeMap | 97.864.176 | alta | alto | Investigar | 56.01 |
| 13 | 0x0043F8D0 | Producto NiMatrix3 | 103.316 | media | medio | Función | 54.66 |
| 14 | 0x0040FE80 | Consultar bit de tipo extra | 12.226.958 | baja | bajo | Función | 54.62 |
| 15 | 0x00B9A120 | Avanzar pase de renderizado | 232.897 | alta | alto | Investigar | 54.49 |
| 16 | 0x0044DDC0 | Lectura de miembro | 113.444.482 | baja | medio | Integrar | 54.28 |
| 17 | 0x0040EB10 | Comparación FloatEQ | 15.605.901 | media | medio | Función | 54.03 |
| 18 | 0x00456630 | FUN_00456630_Class::NiAVObject_GetBit | 11.104.988 | baja | bajo | Integrar | 53.75 |
| 19 | 0x0045CD60 | GetActiveEffectCaster | 3.087.936 | baja | bajo | Integrar | 53.38 |
| 20 | 0x00424940 | FUN_00424940_shell::InterfaceManager_GetMenuMode | 3.956.370 | baja | bajo | Integrar | 53.19 |
| 21 | 0x00A86530 | NiScreenLODData::UpdateScreenBound | 920.908 | media | medio | Función | 53.01 |
| 22 | 0x009AD610 | BSFadeNode::QUserData | 6.229.683 | baja | bajo | Integrar | 52.95 |
| 23 | 0x00401170 | TESForm::GetFormType | 9.643.192 | baja | bajo | Integrar | 52.65 |
| 24 | 0x00A5DD70 | NiNode::UpdateDownwardPass | 5.600.183 | alta | alto | Investigar | 52.55 |
| 25 | 0x00440DA0 | TESForm::GetDisabled | 5.440.156 | baja | bajo | Integrar | 52.26 |
| 26 | 0x0044EE20 | Dirección de elemento | 98.724.860 | baja | medio | Integrar | 51.79 |
| 27 | 0x00560D30 | bhkCharacterController::GetVectorElement | 5.209.329 | baja | bajo | Integrar | 51.79 |
| 28 | 0x006A1440 | Object_GetIndexedValue_006a1440 | 4.404.726 | baja | bajo | Integrar | 51.55 |
| 29 | 0x00408860 | fabsf_00408860 | 23.221.129 | media | medio | Integrar | 51.49 |
| 30 | 0x00452DC0 | Construir NiPoint2 | 2.311.211 | baja | bajo | Integrar | 51.29 |
| 31 | 0x00414430 | Construir NiColorA | 2.897.200 | baja | bajo | Función | 51.25 |
| 32 | 0x0041CA90 | FUN_0041ca90::get | 2.382.297 | baja | bajo | Integrar | 51.10 |
| 33 | 0x00AA6AA0 | MemoryPool::Allocate | 8.884.751 | media | alto | Investigar | 51.07 |
| 34 | 0x00408840 | std::abs | 23.186.457 | media | medio | Integrar | 51.03 |
| 35 | 0x00425FD0 | TESObjectCELL::IsCellInterior | 3.353.871 | baja | bajo | Integrar | 51.03 |
| 36 | 0x00A040A0 | sa040a0::Owner::IsAllChildrenFlag0 | 61.309 | baja | bajo | Función | 50.86 |
| 37 | 0x00576D30 | FUN_00576d30_shell::TESForm_IsStillLoading | 2.766.549 | baja | bajo | Integrar | 50.78 |
| 38 | 0x00AA1360 | NiStricmp | 274.159 | media | medio | Función | 50.61 |
| 39 | 0x00403E20 | Setting_Float_00403e20 | 3.291.501 | baja | bajo | Función | 50.58 |
| 40 | 0x00558DD0 | FUN_00558dd0_class::GetElementAddress16 | 2.603.896 | baja | bajo | Integrar | 50.58 |
| 41 | 0x005582D0 | NavMeshTriangle::GetVert_005582d0 | 3.127.592 | baja | bajo | Integrar | 50.50 |
| 42 | 0x004587D0 | HK2NI | 1.096.229 | baja | bajo | Integrar | 50.42 |
| 43 | 0x00406D90 | FloatToInt | 2.191.044 | baja | bajo | Integrar | 50.35 |
| 44 | 0x00B994F0 | BSBatchRenderer::RenderPassImmediately | 3.253.566 | alta | alto | Investigar | 50.33 |
| 45 | 0x00410220 | BaseExtraList::GetExtraData | 11.207.510 | media | medio | Función | 50.23 |
| 46 | 0x004013E0 | TESForm::GetInitialized | 2.400.847 | baja | bajo | Integrar | 50.18 |
| 47 | 0x0040EBD0 | BSMIN | 2.053.348 | baja | bajo | Función | 50.13 |
| 48 | 0x009938B0 | NiTArray_char_NiTMallocInterface_char_GetEffectiveSize | 989.091 | baja | bajo | Integrar | 49.98 |
| 49 | 0x009D9F40 | FUN_009d9f40_Class::CombatGroup_GetLastSearchAreaUpdate… | 3.001.574 | baja | bajo | Integrar | 49.98 |
| 50 | 0x0045BB20 | FUN_0045bb20_cls::ApplyScaled | 7.256.356 | media | medio | Función | 49.56 |
| 51 | 0x00458A10 | S00458a10_Vector::hkVector4_setSub4 | 578.865 | media | medio | Función | 49.55 |
| 52 | 0x00A68BF0 | NiAVObject::UpdateWorldLoc | 10.003.395 | media | medio | Función | 49.43 |
| 53 | 0x006B9710 | FUN_006b9710_Class::GetSum | 10.466.366 | baja | bajo | Integrar | 49.42 |
| 54 | 0x0055B980 | BGSMessageInitAccess::GetIconFormID | 1.382.237 | baja | bajo | Integrar | 49.30 |
| 55 | 0x00A03D40 | Tile::GetMenuTile | 567.421 | media | medio | Función | 48.98 |
| 56 | 0x00455490 | TES::RunScripts | 9.001 | alta | alto | Investigar | 48.95 |
| 57 | 0x00404010 | BSMAX_00404010 | 885.445 | baja | bajo | Función | 48.90 |
| 58 | 0x006B9130 | TimeoutTimer::CombatTimer_GetTargetTime | 1.367.150 | baja | bajo | Integrar | 48.90 |
| 59 | 0x0043B4A0 | NiNode::GetAt | 7.578.922 | media | medio | Integrar | 48.78 |
| 60 | 0x0043D450 | FUN_0043d450_Owner::NiAVObject_GetWorldBound | 734.968 | baja | bajo | Función | 48.76 |
| 61 | 0x0043B5D0 | TESObjectTREE::GetData | 869.253 | baja | bajo | Integrar | 48.70 |
| 62 | 0x0044DE20 | FUN_0044de20_cls::IsFlagSet | 98.493.854 | baja | medio | Integrar | 48.44 |
| 63 | 0x0043FCD0 | TESObjectREFR::Get3D | 4.879.959 | media | medio | Función | 48.36 |
| 64 | 0x00438B90 | FUN_00438b90_class::BSSimpleArray_NavMeshInfo_1024_Shou… | 1.215.285 | baja | bajo | Función | 48.29 |
| 65 | 0x0043B230 | NiObjectNET::GetControllers | 12.371.434 | media | medio | Integrar | 48.18 |
| 66 | 0x0043B4D0 | FUN_0043b4d0_shell::CFilter_GetLayer | 691.081 | baja | bajo | Integrar | 48.11 |
| 67 | 0x00450FD0 | FUN_00450fd0_class::GetByteAtOffset38 | 930.070 | baja | bajo | Integrar | 48.07 |
| 68 | 0x00406D70 | ActorValue_IsFlagSet | 1.084.307 | baja | bajo | Integrar | 48.01 |
| 69 | 0x00438AF0 | IPAVCombatThreatRecord_nitmapbase::V?$NiTMapItem::V?$DF… | 134.778 | alta | alto | Investigar | 47.85 |
| 70 | 0x0044D5C0 | Interfaz local por hilo | 98.900.197 | media | alto | Investigar | 47.64 |
| 71 | 0x00A69400 | ??0FUN_00a69400@@QAE@PAX@Z | 52.863 | media | medio | Función | 47.58 |
| 72 | 0x009A3830 | Actor_AreReferencedValuesEqual | 3.080.526 | baja | bajo | Integrar | 47.46 |
| 73 | 0x004077C0 | FUN_004077c0_shell::TESForm_GetTemporary | 1.257.454 | baja | bajo | Integrar | 47.43 |
| 74 | 0x00439180 | MyPoint439180::ScaleComponents | 653.167 | baja | bajo | Función | 47.37 |
| 75 | 0x00457990 | Magnitud de NiPoint3 | 5.232.870 | media | medio | Función | 47.31 |
| 76 | 0x00AA70C0 | NodeSorter::SortList | 372 | media | medio | Función | 47.20 |
| 77 | 0x00439F50 | Columna de NiMatrix3 | 361.946 | baja | bajo | Función | 47.12 |
| 78 | 0x0043B480 | NiNode::GetNumChildren | 4.294.078 | media | medio | Integrar | 46.95 |
| 79 | 0x00A0D1B0 | FUN_00a0d1b0_cls::HashKey | 766.667 | media | medio | Función | 46.73 |
| 80 | 0x0045CB90 | FUN_0045cb90_cls::TESObjectLAND_HasVertices | 1.009.960 | baja | bajo | Función | 46.72 |
| 81 | 0x0043A010 | FUN_0043a010_shell::NiGeometry_AddProperty | 3.691.247 | media | medio | Función | 46.63 |
| 82 | 0x0045C650 | FUN_0045c650_shell::hkpMotion_getLinearVelocity | 794.176 | baja | bajo | Integrar | 46.60 |
| 83 | 0x00401050 | ??_H@YGXPAXIHP6EPAX0@Z@Z | 955.846 | alta | alto | Investigar | 46.37 |
| 84 | 0x00B61370 | TallGrassShaderProperty::RemoveFromTerrainChunk | 196.592 | media | medio | Función | 46.33 |
| 85 | 0x004019B0 | sqrt_004019b0 | 5.792.918 | media | medio | Integrar | 46.30 |
| 86 | 0x004579E0 | NiSqrt_004579e0 | 5.760.950 | media | medio | Integrar | 46.29 |
| 87 | 0x00455620 | TESQuest::GetEnabled | 5.762.511 | media | medio | Integrar | 46.17 |
| 88 | 0x004280F0 | FormChangeMask::ContainsAnyFlags | 1.207.310 | baja | bajo | Integrar | 46.14 |
| 89 | 0x00430830 | TESRecipe::GetData | 570.671 | baja | bajo | Integrar | 46.14 |
| 90 | 0x00458700 | hkVector4::getSimdAt | 1.084.117 | media | medio | Función | 46.03 |
| 91 | 0x00458A60 | VecMask::hkVector4_compareLessThanEqual4 | 594.138 | media | medio | Función | 45.94 |
| 92 | 0x0045BB80 | NiAVObject::GetWorldTranslate | 461.285 | baja | bajo | Integrar | 45.83 |
| 93 | 0x006B81D0 | S006b81d0::IsKeyEqual | 23.153.006 | baja | bajo | Integrar | 45.68 |
| 94 | 0x00459000 | TES::FindActorBaseValue | 7.544 | media | medio | Función | 45.66 |
| 95 | 0x00456650 | NiGeometry::GetVertexCount | 3.937.295 | media | medio | Integrar | 45.54 |
| 96 | 0x004226E0 | FUN_004226e0_shell::TESDataHandler_GetClearingData | 277.260 | baja | bajo | Integrar | 45.34 |
| 97 | 0x00566950 | MiddleHighProcess::IsActorInCombat | 369.152 | baja | bajo | Integrar | 45.33 |
| 98 | 0x0043D4D0 | Setting_Int | 3.179.172 | baja | medio | Función | 45.25 |
| 99 | 0x00561440 | hkVector4::dot4 | 1.476.950 | media | medio | Función | 45.25 |
| 100 | 0x00401680 | TESFile::IsEndianConversionRequired | 3.154.110 | baja | bajo | Integrar | 45.20 |

## Reproducción

Desde la raíz del port ejecutar python -X utf8 -B tools/rank31.py con el árbol generado restaurado. El script lee el decomp, el índice SQLite, los perfiles de CPU27, la biblioteca de control CPU28 y los registros de CPU26. No altera el port ni el teléfono.

Perfil SHA-256 `d6e416345916ddc617fe31b3bbec9d4fac571b21fe7576105685145e0e719de4`
Control SHA-256 `366d0216c9ca6f2a0a3de01ea90b79fd5b76e6ce8779c3b6ee5bf3633b18b219`
