# Horizonte Clínico — Informe de verificación técnica

## 1. Objetivo

Evaluar la integridad, precisión, reproducibilidad y trazabilidad
del sistema de preselección de pacientes para el estudio clínico
ficticio EST-01.

La estrategia de validación contempla pruebas unitarias,
pruebas de integración, análisis de casos límite y comparación
de los resultados con las etiquetas de referencia proporcionadas
en el conjunto de datos original.

## 2. Alcance de la validación

| Validación | Alcance | Referencia |
|---|---|---|
| Integridad del conjunto de datos | 60 notas clínicas | Dataset original |
| Integridad de las etiquetas | 30 notas etiquetadas | Ground truth |
| Comparación individual | 210 criterios clínicos | R1, R2 |
| Fidelidad de evidencias | Correspondencia textual exacta | CA2 |
| Privacidad de evidencias | Detección de identificadores personales | CA3, parcial |
| Ausencia de HbA1c | Identificación de información faltante | CA4, extracción |
| Uso de insulina | Identificación de criterios de exclusión | CA5, extracción |
| Negaciones | Interpretación del contexto lingüístico | R2 |
| Determinismo | Reproducibilidad de resultados | Control de calidad |
| Inmutabilidad | Preservación de los datos originales | Control de calidad |

Las pruebas de regresión utilizan los archivos originales
proporcionados para el desafío, preservando su contenido y
estructura.

Los casos sintéticos se mantienen exclusivamente en los archivos
de pruebas y no forman parte del conjunto de datos utilizado
para la evaluación oficial.

## 3. Estrategia de validación

La evaluación se estructura en tres niveles:

1. Validación estructural de los datos de entrada.
2. Validación individual de los criterios clínicos extraídos.
3. Validación del resultado de elegibilidad y sus evidencias.

Las etiquetas de referencia permanecen separadas del proceso
de extracción y clasificación.

Las discrepancias se registran mediante el identificador
de la nota, el criterio evaluado, el valor esperado y el
valor obtenido, evitando la exposición de datos personales.

## 4. Análisis de cobertura semántica

El análisis exploratorio del corpus permitió identificar
la necesidad de ampliar la cobertura lingüística del extractor.

La coincidencia con las etiquetas del conjunto de referencia
no garantiza la capacidad de generalización ante nuevas
estructuras narrativas, abreviaturas o expresiones clínicas.

Se establece una estrategia de ampliación basada en patrones
léxicos, expresiones regulares, análisis contextual,
interpretación temporal y validación numérica.

### 4.1. Variantes lingüísticas contempladas

| Criterio | Variantes de reconocimiento previstas |
|---|---|
| Edad | 58 años, 58 años de edad, edad: 58, paciente de 58 años |
| Diagnóstico | DM2, DMII, DM tipo 2, diabetes mellitus tipo II, E11 |
| Antigüedad | Desde 2020, hace tres años, 18 meses de evolución |
| HbA1c | HbA1c, Hb A1c, A1C, hemoglobina glicada, glucosilada y glicosilada |
| Función renal | VFG, TFG, TFGe, eGFR, filtración glomerular estimada |
| Insulina | Uso actual, negación, suspensión, indicación futura y antecedentes familiares |
| Embarazo | Confirmación, descarte, sospecha, prueba pendiente y no aplicabilidad |
| Estudios clínicos | Participación activa, finalizada, futura, rechazada o sin fecha |

### 4.2. Interpretación contextual

El reconocimiento de una entidad clínica requiere identificar
el sujeto, la polaridad, la temporalidad y el grado de certeza
de la información.

Se definen los siguientes casos de referencia para la
validación del criterio de exclusión por uso de insulina.

| Texto de prueba | Resultado esperado |
|---|---|
| Utiliza insulina | cumple |
| Actualmente en tratamiento con insulina | cumple |
| No utiliza insulina | no_cumple |
| Niega uso de insulina | no_cumple |
| Sin tratamiento insulínico | no_cumple |
| Actualmente sin insulina tras suspensión | no_cumple |
| Se considerará iniciar insulina | sin_info |
| Madre en tratamiento con insulina | sin_info |
| Se desconoce si utiliza insulina | sin_info |
| Afirmaciones contradictorias sin referencia temporal | sin_info |

Ante información insuficiente, ambigua o contradictoria,
se prioriza la revisión humana conforme a las reglas R4 y R5.

### 4.3. Pruebas de frontera

Las pruebas de frontera permiten verificar la correcta
aplicación de los límites establecidos por el protocolo EST-01.

| Variable | Valores de prueba | Regla |
|---|---|---|
| Edad | 39, 40, 41, 74, 75, 76 | Entre 40 y 75 años, inclusive |
| HbA1c | 7,4; 7,5; 7,6; 9,9; 10; 10,1 | Entre 7,5 % y 10 %, inclusive |
| VFG | 29,9; 30; 30,1 | Exclusión por valores inferiores a 30 mL/min |
| Antigüedad del diagnóstico | 11, 12 y 13 meses | Mínimo de 12 meses |
| Participación en otro estudio | 5, 6 y 7 meses | Ventana temporal de 6 meses |
| Aplicabilidad del embarazo | 49, 50 y 51 años | No aplica en hombres o mayores de 50 años |

La fecha de referencia del proceso de evaluación corresponde
al 16 de diciembre de 2026.

La cobertura prevista incluye unidades de medida, operadores
de comparación, valores históricos, fechas parciales y
múltiples mediciones.

## 5. Decisión arquitectónica

### 5.1. Modularización del motor de extracción

Se adopta una arquitectura modular para reducir el acoplamiento
entre el reconocimiento de entidades clínicas, la interpretación
contextual y las reglas de elegibilidad.

La separación de responsabilidades facilita el mantenimiento,
la incorporación de nuevas expresiones lingüísticas y la
validación independiente de cada componente.

El módulo extractor.py conserva la responsabilidad de
orquestar el procesamiento y mantener el contrato de salida
definido mediante Pydantic.

### 5.2. Responsabilidades de los componentes

| Componente | Responsabilidad |
|---|---|
| config.py | Configuración y parámetros del protocolo |
| schemas.py | Contratos de datos y validación estructural |
| loader.py | Ingesta y control de integridad |
| privacy.py | Ocultamiento de información personal |
| extractor.py | Orquestación de la extracción clínica |
| patterns.py | Definición de patrones léxicos y expresiones regulares |
| context.py | Negación, incertidumbre, sujeto y temporalidad contextual |
| temporal.py | Interpretación de fechas y períodos |
| numeric.py | Extracción de valores, unidades y comparadores |
| diagnosis.py | Identificación y antigüedad del diagnóstico |
| exclusions.py | Interpretación de criterios de exclusión |
| evidence.py | Verificación de evidencias textuales |
| eligibility.py | Aplicación de las reglas de elegibilidad |

## 6. Limitaciones y control de calidad

La evaluación sobre un conjunto limitado de notas ficticias
no permite establecer la validez clínica externa del sistema.

Las reglas de extracción requieren validación adicional ante
estructuras lingüísticas no representadas en el corpus original.

La arquitectura mantiene la supervisión humana como mecanismo
de decisión final.

## 7. Historial de ejecuciones

Los resultados de las pruebas automatizadas se incorporan
cronológicamente en esta sección mediante Pytest.
### Ejecución del 2026-12-23 00:28:50 UTC

- Python: 3.15.3
- Pytest: 9.2.0
- Código de salida: 0

| Módulo | Total | Aprobadas | Fallidas | Omitidas | Pendientes | Aprobación | Duración (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| [test_extractor](pruebas/test_extractor.md) | 21 | 21 | 0 | 0 | 0 | 100.00 % | 0.308831 |
| [test_patterns](pruebas/test_patterns.md) | 29 | 29 | 0 | 0 | 0 | 100.00 % | 0.086757 |
| [test_privacy](pruebas/test_privacy.md) | 10 | 10 | 0 | 0 | 0 | 100.00 % | 0.167667 |
| **Total** | **60** | **60** | **0** | **0** | **0** | **100.00 %** | **0.563255** |

**Conclusión:** ejecución finalizada sin fallos de pruebas.

---


### Ejecución del 2026-12-23 00:30:43 UTC

- Python: 3.15.3
- Pytest: 9.2.0
- Código de salida: 0

| Módulo | Total | Aprobadas | Fallidas | Omitidas | Pendientes | Aprobación | Duración (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| [test_temporal](pruebas/test_temporal.md) | 59 | 59 | 0 | 0 | 0 | 100.00 % | 0.244880 |
| **Total** | **59** | **59** | **0** | **0** | **0** | **100.00 %** | **0.244880** |

**Conclusión:** ejecución finalizada sin fallos de pruebas.

---


### Ejecución del 2026-12-23 00:34:06 UTC

- Python: 3.15.3
- Pytest: 9.2.0
- Código de salida: 0

| Módulo | Total | Aprobadas | Fallidas | Omitidas | Pendientes | Aprobación | Duración (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| [test_numeric](pruebas/test_numeric.md) | 92 | 92 | 0 | 0 | 0 | 100.00 % | 0.918265 |
| **Total** | **92** | **92** | **0** | **0** | **0** | **100.00 %** | **0.918265** |

**Conclusión:** ejecución finalizada sin fallos de pruebas.

---


### Ejecución del 2026-12-23 00:37:20 UTC

- Python: 3.15.3
- Pytest: 9.2.0
- Código de salida: 2

| Módulo | Total | Aprobadas | Fallidas | Omitidas | Pendientes | Aprobación | Duración (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Total** | **0** | **0** | **0** | **0** | **0** | **0.00 %** | **0.000000** |

**Errores de recolección de pruebas**

- `test_diagnosis.py`

**Conclusión:** no se ejecutaron pruebas.

---


### Ejecución del 2026-12-23 00:40:03 UTC

- Python: 3.15.3
- Pytest: 9.2.0
- Código de salida: 4

| Módulo | Total | Aprobadas | Fallidas | Omitidas | Pendientes | Aprobación | Duración (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Total** | **0** | **0** | **0** | **0** | **0** | **0.00 %** | **0.000000** |

**Conclusión:** no se ejecutaron pruebas.

---


### Ejecución del 2026-12-23 00:41:07 UTC

- Python: 3.15.3
- Pytest: 9.2.0
- Código de salida: 4

| Módulo | Total | Aprobadas | Fallidas | Omitidas | Pendientes | Aprobación | Duración (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Total** | **0** | **0** | **0** | **0** | **0** | **0.00 %** | **0.000000** |

**Conclusión:** no se ejecutaron pruebas.

---


### Ejecución del 2026-12-23 00:42:35 UTC

- Python: 3.15.3
- Pytest: 9.2.0
- Código de salida: 0

| Módulo | Total | Aprobadas | Fallidas | Omitidas | Pendientes | Aprobación | Duración (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| [test_context](pruebas/test_context.md) | 44 | 44 | 0 | 0 | 0 | 100.00 % | 0.463235 |
| [test_diagnosis](pruebas/test_diagnosis.md) | 65 | 65 | 0 | 0 | 0 | 100.00 % | 0.620741 |
| **Total** | **109** | **109** | **0** | **0** | **0** | **100.00 %** | **1.083976** |

**Conclusión:** ejecución finalizada sin fallos de pruebas.

---


### Ejecución del 2026-12-23 00:52:33 UTC

- Python: 3.15.3
- Pytest: 9.2.0
- Código de salida: 0

| Módulo | Total | Aprobadas | Fallidas | Omitidas | Pendientes | Aprobación | Duración (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| [test_acceptance](pruebas/test_acceptance.md) | 13 | 13 | 0 | 0 | 0 | 100.00 % | 1.041296 |
| **Total** | **13** | **13** | **0** | **0** | **0** | **100.00 %** | **1.041296** |

**Conclusión:** ejecución finalizada sin fallos de pruebas.

---


### Ejecución del 2026-12-23 00:52:52 UTC

- Python: 3.15.3
- Pytest: 9.2.0
- Código de salida: 0

| Módulo | Total | Aprobadas | Fallidas | Omitidas | Pendientes | Aprobación | Duración (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| [test_acceptance](pruebas/test_acceptance.md) | 13 | 13 | 0 | 0 | 0 | 100.00 % | 0.914699 |
| [test_context](pruebas/test_context.md) | 44 | 44 | 0 | 0 | 0 | 100.00 % | 0.383610 |
| [test_diagnosis](pruebas/test_diagnosis.md) | 65 | 65 | 0 | 0 | 0 | 100.00 % | 0.521077 |
| [test_extractor](pruebas/test_extractor.md) | 21 | 21 | 0 | 0 | 0 | 100.00 % | 0.537556 |
| [test_numeric](pruebas/test_numeric.md) | 92 | 92 | 0 | 0 | 0 | 100.00 % | 0.616945 |
| [test_patterns](pruebas/test_patterns.md) | 29 | 29 | 0 | 0 | 0 | 100.00 % | 0.120763 |
| [test_privacy](pruebas/test_privacy.md) | 10 | 10 | 0 | 0 | 0 | 100.00 % | 0.169691 |
| [test_temporal](pruebas/test_temporal.md) | 59 | 59 | 0 | 0 | 0 | 100.00 % | 0.238616 |
| **Total** | **333** | **333** | **0** | **0** | **0** | **100.00 %** | **3.502957** |

**Conclusión:** ejecución finalizada sin fallos de pruebas.

---


### Ejecución del 2026-12-23 00:55:58 UTC

- Python: 3.15.3
- Pytest: 9.2.0
- Código de salida: 0

| Módulo | Total | Aprobadas | Fallidas | Omitidas | Pendientes | Aprobación | Duración (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| [test_acceptance](pruebas/test_acceptance.md) | 13 | 13 | 0 | 0 | 0 | 100.00 % | 0.658400 |
| [test_context](pruebas/test_context.md) | 44 | 44 | 0 | 0 | 0 | 100.00 % | 0.315191 |
| [test_diagnosis](pruebas/test_diagnosis.md) | 65 | 65 | 0 | 0 | 0 | 100.00 % | 0.494214 |
| [test_extractor](pruebas/test_extractor.md) | 21 | 21 | 0 | 0 | 0 | 100.00 % | 0.517147 |
| [test_numeric](pruebas/test_numeric.md) | 92 | 92 | 0 | 0 | 0 | 100.00 % | 0.594654 |
| [test_patterns](pruebas/test_patterns.md) | 29 | 29 | 0 | 0 | 0 | 100.00 % | 0.071804 |
| [test_privacy](pruebas/test_privacy.md) | 10 | 10 | 0 | 0 | 0 | 100.00 % | 0.168567 |
| [test_temporal](pruebas/test_temporal.md) | 59 | 59 | 0 | 0 | 0 | 100.00 % | 0.238819 |
| **Total** | **333** | **333** | **0** | **0** | **0** | **100.00 %** | **3.058795** |

**Conclusión:** ejecución finalizada sin fallos de pruebas.

---


### Ejecución del 2026-12-23 00:58:24 UTC

- Python: 3.15.3
- Pytest: 9.2.0
- Código de salida: 0

| Módulo | Total | Aprobadas | Fallidas | Omitidas | Pendientes | Aprobación | Duración (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| [test_acceptance](pruebas/test_acceptance.md) | 13 | 13 | 0 | 0 | 0 | 100.00 % | 0.908312 |
| [test_context](pruebas/test_context.md) | 44 | 44 | 0 | 0 | 0 | 100.00 % | 0.350270 |
| [test_diagnosis](pruebas/test_diagnosis.md) | 65 | 65 | 0 | 0 | 0 | 100.00 % | 0.507232 |
| [test_eligibility](pruebas/test_eligibility.md) | 19 | 19 | 0 | 0 | 0 | 100.00 % | 0.049479 |
| [test_evidence](pruebas/test_evidence.md) | 13 | 13 | 0 | 0 | 0 | 100.00 % | 0.610322 |
| [test_extractor](pruebas/test_extractor.md) | 21 | 21 | 0 | 0 | 0 | 100.00 % | 0.549993 |
| [test_notifications](pruebas/test_notifications.md) | 12 | 12 | 0 | 0 | 0 | 100.00 % | 0.269146 |
| [test_numeric](pruebas/test_numeric.md) | 92 | 92 | 0 | 0 | 0 | 100.00 % | 0.572685 |
| [test_patterns](pruebas/test_patterns.md) | 29 | 29 | 0 | 0 | 0 | 100.00 % | 0.097809 |
| [test_privacy](pruebas/test_privacy.md) | 10 | 10 | 0 | 0 | 0 | 100.00 % | 0.192415 |
| [test_temporal](pruebas/test_temporal.md) | 59 | 59 | 0 | 0 | 0 | 100.00 % | 0.209347 |
| **Total** | **377** | **377** | **0** | **0** | **0** | **100.00 %** | **4.317010** |

**Conclusión:** ejecución finalizada sin fallos de pruebas.

---


### Ejecución del 2026-12-23 01:42:51 UTC

- Python: 3.15.3
- Pytest: 9.2.0
- Código de salida: 0

| Módulo | Total | Aprobadas | Fallidas | Omitidas | Pendientes | Aprobación | Duración (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| [test_acceptance](pruebas/test_acceptance.md) | 13 | 13 | 0 | 0 | 0 | 100.00 % | 0.874203 |
| [test_context](pruebas/test_context.md) | 44 | 44 | 0 | 0 | 0 | 100.00 % | 0.403260 |
| [test_diagnosis](pruebas/test_diagnosis.md) | 65 | 65 | 0 | 0 | 0 | 100.00 % | 0.624935 |
| [test_eligibility](pruebas/test_eligibility.md) | 19 | 19 | 0 | 0 | 0 | 100.00 % | 0.059317 |
| [test_evidence](pruebas/test_evidence.md) | 13 | 13 | 0 | 0 | 0 | 100.00 % | 0.772128 |
| [test_extractor](pruebas/test_extractor.md) | 21 | 21 | 0 | 0 | 0 | 100.00 % | 0.670555 |
| [test_notifications](pruebas/test_notifications.md) | 12 | 12 | 0 | 0 | 0 | 100.00 % | 0.299379 |
| [test_numeric](pruebas/test_numeric.md) | 92 | 92 | 0 | 0 | 0 | 100.00 % | 0.565457 |
| [test_patterns](pruebas/test_patterns.md) | 29 | 29 | 0 | 0 | 0 | 100.00 % | 0.088924 |
| [test_privacy](pruebas/test_privacy.md) | 10 | 10 | 0 | 0 | 0 | 100.00 % | 0.172549 |
| [test_temporal](pruebas/test_temporal.md) | 59 | 59 | 0 | 0 | 0 | 100.00 % | 0.194024 |
| **Total** | **377** | **377** | **0** | **0** | **0** | **100.00 %** | **4.724730** |

**Conclusión:** ejecución finalizada sin fallos de pruebas.

---

