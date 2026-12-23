Horizonte Clínico implementa un asistente de preselección de pacientes mediante procesamiento de lenguaje natural basado en reglas, análisis contextual, interpretación temporal y validación de evidencias textuales.

La arquitectura separa la extracción de información del motor de elegibilidad, incorpora protección de identificadores personales y permite registrar las decisiones del médico tratante.

La evaluación sobre las 30 notas etiquetadas obtuvo un F1 macro de 1,0000 frente a 0,2063 del clasificador de referencia. Los diez candidatos fueron identificados correctamente, sin descartes incorrectos. Se verificaron 210 criterios individuales y se ejecutaron satisfactoriamente 333 pruebas automatizadas en una de las ejecuciones de validación.

Se utilizó IA generativa como apoyo durante el análisis del corpus ficticio, diseño, programación, pruebas y documentación. El procesamiento operativo se realiza localmente, sin servicios de inferencia pagados.

Los resultados corresponden al conjunto utilizado durante el desarrollo y requieren validación independiente. La decisión clínica definitiva permanece bajo supervisión humana.

El repositorio incluye la arquitectura, instrucciones de ejecución, métricas, matrices de confusión, análisis de errores y limitaciones.

At.te

Carola J. Guerrero Luco :-)



# Horizonte Clínico

Asistente de preselección de pacientes para estudios clínicos
mediante procesamiento de lenguaje natural, extracción de
evidencias y reglas deterministas de elegibilidad.

## 1. Descripción

Horizonte Clínico fue desarrollado para el desafío técnico
de Operaciones, Tecnología e IA de UC CHRISTUS.

Problema 3: Estudios clínicos, aviso al médico de un posible
candidato.

El sistema procesa notas clínicas ficticias y evalúa los
criterios de inclusión y exclusión del estudio EST-01.

La solución permite identificar posibles candidatos,
detectar información faltante, presentar evidencias textuales
y registrar decisiones del médico tratante.

La clasificación automatizada constituye un mecanismo
de apoyo a la revisión humana.

## 2. Funcionalidades

- Procesamiento de 60 notas clínicas ficticias.
- Protección de datos personales.
- Extracción estructurada de siete criterios clínicos.
- Interpretación de negaciones y antecedentes familiares.
- Evaluación de fechas y períodos.
- Validación de mediciones y límites numéricos.
- Verificación literal de evidencias.
- Clasificación de elegibilidad.
- Avisos médicos de hasta 60 palabras.
- Registro de decisiones médicas.
- Historial de revisiones.
- Dashboard interactivo.
- Evaluación comparativa contra un baseline.
- Generación automática de informes de pruebas.

## 3. Arquitectura y tecnologías

La solución utiliza Python, Pandas, Pydantic, Regex,
Scikit-learn, Streamlit, Plotly y SQLAlchemy.

El procesamiento lingüístico se implementa mediante reglas
explícitas, reconocimiento de patrones y análisis contextual.

El motor de elegibilidad permanece separado de la extracción
de información.

La arquitectura completa se encuentra documentada en
[Arquitectura técnica](docs/architecture.md).

## 4. Requisitos

- Python 3.12 o superior.
- pip.
- Entorno virtual.
- Dependencias incluidas en requirements.txt.

El entorno de desarrollo y evaluación utilizado corresponde
a Python 3.15.3 sobre Windows.

## 5. Instalación

### Windows PowerShell

    python -m venv .venv
    .\.venv\Scripts\Activate.ps1
    python -m pip install -r requirements.txt

### Linux o macOS

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt

## 6. Datos de entrada

Los archivos originales deben conservarse en la siguiente
estructura:

    data/raw/
        notas_clinicas.csv
        etiquetas.csv
        criterios_EST-01.md
        ejemplos_aceptacion.json
        CODIGOS_N231.md
        LEEME.txt
        codigos_n231/
            sexo_biologico_v1.0.0.csv
            tipo_identificador_v1.0.0.csv

Los archivos originales se excluyen del repositorio Git.

Para reproducir la evaluación desde el repositorio es necesario
incorporar el paquete original proporcionado por el desafío.

El conjunto de datos es completamente ficticio.

## 7. Ejecución

### Procesamiento clínico

    python -m src.pipeline

### Evaluación comparativa

    python -m evaluation.evaluate

### Aplicación web

    python -m streamlit run app.py

La aplicación estará disponible localmente en:

http://localhost:8501

### Pruebas automatizadas

    python -m pytest tests/ -v

### Cobertura

    python -m pytest tests/ --cov=src --cov-report=term-missing

Los informes de ejecución se registran en
[Verificación técnica](docs/verificacion.md).

## 8. Protocolo de elegibilidad

Fecha de referencia: 16 de diciembre de 2026.

### Inclusiones

- Edad entre 40 y 75 años.
- Diabetes tipo 2 con antigüedad mínima de un año.
- HbA1c entre 7,5 % y 10,0 %.

### Exclusiones

- Embarazo, conforme a las reglas de aplicabilidad de EST-01.
- VFG inferior a 30 mL/min.
- Uso de insulina.
- Participación en otro estudio durante los últimos seis meses.

### Clasificación

- candidato: cumple las inclusiones y no presenta exclusiones.
- no_candidato: incumple una inclusión o presenta una exclusión.
- revisar: existe información insuficiente sin descarte confirmado.

La ausencia de información se mantiene diferenciada de una
negación explícita.

## 9. Metodología de evaluación

Se utilizaron las 30 notas etiquetadas proporcionadas
por el desafío.

| Clase | Registros |
|---|---:|
| Candidato | 10 |
| No candidato | 14 |
| Revisar | 6 |
| Total | 30 |

La métrica principal seleccionada fue F1 macro, porque asigna
el mismo peso a cada clase y permite evaluar el comportamiento
del sistema ante una distribución desigual.

Como indicador complementario de seguridad se contabilizaron
los candidatos clasificados incorrectamente como no candidatos.

El baseline utiliza coincidencias de palabras clave sin
interpretación contextual.

## 10. Resultados obtenidos

| Métrica | Horizonte Clínico | Baseline |
|---|---:|---:|
| Exactitud | 100,00 % | 43,33 % |
| Precisión macro | 100,00 % | 15,48 % |
| Sensibilidad macro | 100,00 % | 30,95 % |
| F1 macro | 100,00 % | 20,63 % |
| Candidatos identificados | 10/10 | 0/10 |
| Descartes incorrectos de candidatos | 0 | 10 |
| Errores de clasificación | 0 | 17 |
| Tiempo de procesamiento de 60 notas | 0,197 s | 0,023 s |
| Costo de API por nota | USD 0 | USD 0 |

Los tiempos corresponden a una ejecución local y pueden
variar según el entorno.

Se verificaron 210 criterios individuales, correspondientes
a siete criterios por cada una de las 30 notas etiquetadas.

### Matriz de confusión del asistente

| Referencia / Predicción | Candidato | No candidato | Revisar |
|---|---:|---:|---:|
| Candidato | 10 | 0 | 0 |
| No candidato | 0 | 14 | 0 |
| Revisar | 0 | 0 | 6 |

### Matriz de confusión del baseline

| Referencia / Predicción | Candidato | No candidato | Revisar |
|---|---:|---:|---:|
| Candidato | 0 | 10 | 0 |
| No candidato | 0 | 13 | 1 |
| Revisar | 1 | 5 | 0 |

Los resultados se encuentran disponibles en el directorio
results/.

La evaluación corresponde al conjunto utilizado durante
el desarrollo. No constituye una validación clínica externa
ni una estimación independiente de generalización.

## 11. Análisis de tres errores

### NOTA-003

El baseline interpreta la expresión «Sin insulina» como
una exclusión positiva debido a la presencia de la palabra
insulina. El análisis de negación permite interpretar
correctamente la evidencia.

### NOTA-014

El baseline deriva el caso a revisión al no reconocer
diabetes tipo 2. El asistente identifica diabetes tipo 1
y determina el incumplimiento del criterio diagnóstico.

### NOTA-019

El baseline clasifica el registro como candidato pese a
la ausencia de información sobre el uso de insulina.
El asistente conserva la incertidumbre y solicita revisión.

El análisis completo se encuentra en
[Análisis de errores](docs/error_analysis.md).

## 12. Privacidad y trazabilidad

- Procesamiento local de las notas.
- Ocultamiento de datos de contacto.
- Detección de teléfonos, correos electrónicos y RUT.
- Verificación de evidencias contra el texto original.
- Exclusión de identificadores personales en los avisos.
- Separación entre datos originales y resultados.
- Registro de eventos de revisión médica.

No se utilizan servicios externos de inferencia para procesar
el conjunto de notas clínicas.

La detección de identificadores se encuentra limitada a los
formatos contemplados por las reglas implementadas.

## 13. Uso de inteligencia artificial

Durante el desarrollo se utilizó inteligencia artificial
generativa como herramienta de asistencia para:

- Análisis de requisitos.
- Diseño de la arquitectura modular.
- Generación y revisión de código Python.
- Elaboración de expresiones regulares.
- Diseño de pruebas automatizadas.
- Diagnóstico y corrección de errores.
- Desarrollo de la interfaz.
- Preparación de documentación técnica.

Se utilizaron los datos ficticios proporcionados por el
desafío durante el análisis asistido del corpus.

La validación se realizó mediante ejecución local,
comparación con las etiquetas originales, pruebas
automatizadas y revisión de resultados.

El sistema desplegable utiliza procesamiento lingüístico
basado en reglas y no requiere una API generativa durante
la inferencia.

## 14. Costos

El costo de utilización de servicios de inferencia es
de USD 0 por nota.

No se incluyen en esta estimación los costos de infraestructura,
alojamiento o mantenimiento.

## 15. Persistencia

La aplicación utiliza SQLite para ejecución local.

La conexión PostgreSQL puede configurarse mediante
la variable de entorno DATABASE_URL.

Las decisiones disponibles son:

- Pendiente.
- Visto.
- Aceptado para evaluación.
- Descartado.

El historial conserva la secuencia de decisiones.

## 16. Limitaciones

- Conjunto de referencia reducido.
- Ausencia de evaluación externa independiente.
- Dependencia de las estructuras lingüísticas reconocidas.
- Cobertura limitada de expresiones clínicas ambiguas.
- Ausencia de autenticación clínica real.
- Sin integración con fichas clínicas.
- Sin contacto directo con pacientes.

## 17. Consideraciones finales

Horizonte Clínico demuestra la aplicación de procesamiento
de lenguaje natural y reglas auditables para apoyar la
preselección de participantes en estudios clínicos.

La solución prioriza la trazabilidad, la privacidad,
la reproducibilidad y la supervisión humana.

La elegibilidad definitiva corresponde al médico tratante
y al equipo científico.