# Horizonte-Clinico
 Sistema de apoyo a la identificación de posibles candidatos para estudios clínicos mediante análisis de notas clínicas, evidencia textual y supervisión médica.  Mantendría una identidad visual académica y hospitalaria, inspirada en el contexto de UC CHRISTUS, sin atribuirle una afiliación institucional oficial.


Archivo	Responsabilidad
app.py	Entrada principal de Streamlit
config.py	Configuración y constantes
schemas.py	Modelos Pydantic
loader.py	Lectura y validación de datasets
privacy.py	Ocultamiento de nombres, RUT, teléfonos y correos
extractor.py	Extracción de información clínica mediante NLP
evidence.py	Verificación literal de evidencias
eligibility.py	Motor de reglas EST-01
notifications.py	Avisos de máximo 60 palabras
database.py	Persistencia de decisiones médicas
pipeline.py	Orquestación del procesamiento
baseline.py	Clasificador simple de palabras clave
metrics.py	Métricas de evaluación
evaluate.py	Ejecución reproducible de la evaluación



notas_clinicas.csv
        │
        ▼
     loader.py
        │
        ▼
    privacy.py
        │
        ▼
   extractor.py
        │
        ▼
    evidence.py
        │
        ▼
  eligibility.py
        │
        ├── notifications.py
        ├── database.py
        └── dashboard/


notas_clinicas.csv
        │
        ▼
   Procesamiento
        │
        ▼
   Predicciones
        │
        ├──────────── etiquetas.csv
        │                    │
        ▼                    ▼
             Evaluación
                  │
                  ▼
         Métricas y errores






