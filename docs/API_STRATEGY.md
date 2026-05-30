# Estrategia de APIs e IA

MagicIA funciona en dos modos:

## 1. Modo local premium

Usa plantillas determinísticas de alta calidad. Sirve para demo, validación de flujo y piloto sin costo variable.

## 2. Modo IA externa

Si se configura `OPENAI_API_KEY`, los agentes pueden usar OpenAI para enriquecer razonamiento, adaptación de materiales y generación estructurada. La variable recomendada es:

```env
OPENAI_MODEL=gpt-5.5
```

Recomendación económica:

- Usar plantillas locales para demo masiva.
- Usar IA externa solo cuando el profesor presiona generar paquete final.
- En piloto, medir tokens por curso y costo por profesor.
- Guardar artefactos para no regenerar innecesariamente.

## Regla de excelencia

No ahorrar en calidad del paquete final. Ahorrar en repeticiones, caché y uso inteligente de modelos.
