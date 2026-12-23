# Horizonte Clínico — Arquitectura técnica

## 1. Objetivo

Horizonte Clínico es un asistente de preselección de pacientes
para estudios clínicos que procesa notas clínicas ficticias,
identifica criterios de elegibilidad y proporciona evidencias
textuales verificables para apoyar la decisión médica.

La implementación corresponde al protocolo ficticio EST-01.

## 2. Arquitectura

El sistema utiliza una arquitectura modular basada en Python,
procesamiento de lenguaje natural mediante reglas explícitas,
validación estructurada y un motor determinista de elegibilidad.

El procesamiento se ejecuta localmente, sin transmitir notas
clínicas a servicios externos de inteligencia artificial.

## 3. Flujo de procesamiento

1. Ingesta y validación del conjunto de datos.
2. Validación de códigos de la Norma Técnica N.º 231.
3. Ocultamiento de identificadores personales.
4. Reconocimiento de entidades clínicas.
5. Interpretación contextual, temporal y numérica.
6. Extracción de criterios de inclusión y exclusión.
7. Validación literal de evidencias.
8. Determinación de elegibilidad.
9. Generación de avisos médicos.
10. Registro de decisiones y evaluación de resultados.

## 4. Componentes

| Componente | Responsabilidad |
|---|---|
| config.py | Parámetros y configuración del estudio |
| schemas.py | Contratos de datos mediante Pydantic |
| loader.py | Ingesta y validación estructural |
| privacy.py | Protección de identificadores personales |
| patterns.py | Reconocimiento de patrones lingüísticos |
| context.py | Negaciones, incertidumbre y sujeto |
| temporal.py | Interpretación de fechas y períodos |
| numeric.py | Mediciones, unidades y comparadores |
| diagnosis.py | Identificación diagnóstica y codificación CIE-10 |
| exclusions.py | Evaluación de condiciones excluyentes |
| extractor.py | Orquestación de la extracción |
| evidence.py | Verificación de evidencias literales |
| eligibility.py | Motor de elegibilidad |
| notifications.py | Generación de avisos médicos |
| database.py | Persistencia de decisiones |
| pipeline.py | Integración del procesamiento |
| evaluation/ | Evaluación cuantitativa y baseline |
| dashboard/ | Interfaz y visualización |
| tests/ | Pruebas automatizadas |

## 5. Tecnologías

- Python.
- Pandas.
- Pydantic.
- Regex.
- Python-dateutil.
- Scikit-learn.
- Streamlit.
- Plotly.
- SQLAlchemy.
- SQLite y PostgreSQL.
- Pytest y pytest-cov.

## 6. Decisiones de diseño

### Procesamiento determinista

La estructura del protocolo permitió implementar reglas
explícitas, auditables y reproducibles.

La identificación de entidades se realiza mediante patrones
lingüísticos complementados con análisis de contexto,
negaciones, temporalidad y condiciones numéricas.

La solución no requiere entrenamiento ni inferencia mediante
modelos generativos externos.

### Separación de responsabilidades

La extracción de información clínica se mantiene separada
de la clasificación final, permitiendo modificar reglas
de negocio sin alterar necesariamente los mecanismos de
reconocimiento textual.

### Trazabilidad

Cada criterio evaluado conserva la evidencia textual
correspondiente. La evidencia se verifica contra la nota
original antes de generar el resultado.

### Tratamiento de incertidumbre

Se contemplan los estados cumple, no_cumple, sin_info
y no_aplica.

Cuando existe información insuficiente y no se identifica
una condición confirmada de descarte, el resultado se deriva
a revisión médica.

### Persistencia

El sistema admite SQLite para ejecución local y PostgreSQL
mediante la variable de entorno DATABASE_URL.

Las decisiones médicas se registran como eventos secuenciales,
conservando el historial de estados y la fecha de registro.

## 7. Privacidad

Los datos originales se mantienen separados de los resultados.

El procesamiento incorpora mecanismos de ocultamiento de
nombres presentes en bloques de contacto, teléfonos, correos
electrónicos y RUT.

Las evidencias se comprueban contra el texto protegido.

La cobertura de anonimización corresponde a los formatos
contemplados en el conjunto ficticio y requiere ampliación
antes de considerar documentos clínicos reales.

## 8. Estándares

Se incorporan los catálogos suministrados de la Norma
Técnica N.º 231 y la codificación diagnóstica CIE-10.

- E11: diabetes mellitus tipo 2.
- E10: diabetes mellitus tipo 1.
- Tipo de identificador 7: número de historia clínica.
- Sexo biológico 1: hombre.
- Sexo biológico 2: mujer.

## 9. Reproducibilidad

La fecha de referencia se mantiene fija en el 16 de diciembre
de 2026, conforme al protocolo proporcionado.

Las etiquetas de referencia se consultan durante la evaluación
y permanecen separadas del procesamiento de predicciones.

## 10. Limitaciones

El sistema corresponde a un prototipo desarrollado sobre
información ficticia.

Las reglas lingüísticas pueden presentar limitaciones ante
nuevas estructuras narrativas, contradicciones complejas,
abreviaturas desconocidas y referencias temporales ambiguas.

La aplicación no incorpora autenticación clínica real,
integración con fichas electrónicas ni comunicaciones
directas con pacientes.

La decisión definitiva corresponde al médico tratante
y al equipo científico.