# Horizonte Clínico — Análisis de errores

## 1. Evaluación comparativa

La evaluación se realizó sobre 30 notas clínicas etiquetadas
del estudio ficticio EST-01.

Se compararon dos estrategias de clasificación:

- Clasificador de referencia basado en palabras clave.
- Asistente modular con interpretación contextual,
  temporal y numérica.

## 2. Resultados

| Métrica | Asistente | Baseline |
|---|---:|---:|
| Exactitud | 100,00 % | 43,33 % |
| Precisión macro | 100,00 % | 15,48 % |
| Sensibilidad macro | 100,00 % | 30,95 % |
| F1 macro | 100,00 % | 20,63 % |
| Candidatos identificados correctamente | 10 | 0 |
| Candidatos descartados incorrectamente | 0 | 10 |
| Errores de clasificación | 0 | 17 |

## 3. Análisis individual de errores del baseline

### Caso 1. NOTA-003 — Interpretación de negaciones

| Variable | Resultado |
|---|---|
| Referencia | candidato |
| Baseline | no_candidato |
| Asistente | candidato |

Evidencia textual:

> Sin insulina.

El clasificador de referencia identifica la palabra
«insulina» como condición excluyente sin interpretar
la negación que la precede.

La estrategia contextual reconoce la ausencia explícita
del tratamiento y evita el descarte incorrecto.

Impacto potencial: pérdida de una oportunidad de
evaluación para un paciente que cumple el protocolo.

### Caso 2. NOTA-014 — Diferenciación diagnóstica

| Variable | Resultado |
|---|---|
| Referencia | no_candidato |
| Baseline | revisar |
| Asistente | no_candidato |

Evidencia textual:

> Diabetes mellitus tipo 1 desde 2009

El clasificador de referencia no encuentra una expresión
positiva de diabetes tipo 2 y deriva el registro a revisión.

El asistente identifica explícitamente el diagnóstico
de diabetes tipo 1, correspondiente a E10, y determina
el incumplimiento del criterio de inclusión establecido
para diabetes tipo 2, correspondiente a E11.

Impacto potencial: incremento innecesario de la carga
de revisión del equipo científico.

### Caso 3. NOTA-019 — Información clínica ausente

| Variable | Resultado |
|---|---|
| Referencia | revisar |
| Baseline | candidato |
| Asistente | revisar |

La nota contiene información sobre edad, diagnóstico,
HbA1c y función renal, pero no aporta evidencia suficiente
para determinar el uso actual de insulina.

El clasificador de referencia interpreta la ausencia
de una palabra excluyente como ausencia de la condición.

El asistente conserva el estado sin_info y deriva
el registro a revisión médica.

Impacto potencial: preselección de un paciente sin haber
verificado todas las condiciones necesarias.

## 4. Evaluación individual de criterios

| Criterio | Evaluaciones | Aciertos | Errores |
|---|---:|---:|---:|
| Edad | 30 | 30 | 0 |
| Diagnóstico | 30 | 30 | 0 |
| HbA1c | 30 | 30 | 0 |
| Embarazo | 30 | 30 | 0 |
| Función renal | 30 | 30 | 0 |
| Insulina | 30 | 30 | 0 |
| Otro estudio | 30 | 30 | 0 |
| Total | 210 | 210 | 0 |

## 5. Limitaciones y posibles errores del asistente

La evaluación realizada no identificó discrepancias
del asistente sobre las 30 notas etiquetadas.

Esta coincidencia debe interpretarse considerando que
el corpus y sus etiquetas fueron utilizados durante
el desarrollo y ajuste de las reglas.

Se identifican los siguientes escenarios de riesgo
para futuras evaluaciones:

- Negaciones con alcance sintáctico complejo.
- Diferentes sujetos dentro de una misma cláusula.
- Mediciones históricas y actuales contradictorias.
- Referencias temporales incompletas.
- Abreviaturas no contempladas.
- Identificadores personales en formatos desconocidos.

Estos escenarios constituyen hipótesis de fallo y no
errores observados en la evaluación oficial.

## 6. Conclusión

El procesamiento contextual permitió resolver errores
asociados con la interpretación literal de palabras clave.

La muestra disponible resulta insuficiente para establecer
capacidad de generalización clínica.

Se requiere una evaluación independiente sobre nuevos
documentos y supervisión humana antes de considerar
cualquier utilización fuera del entorno de demostración.