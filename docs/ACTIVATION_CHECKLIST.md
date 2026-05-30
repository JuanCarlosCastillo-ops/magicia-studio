# Checklist de activación

## Antes de compartir

- [ ] Cambiar `OPERATOR_TOKEN`.
- [ ] Correr `python scripts/self_check.py`.
- [ ] Correr `pytest -q`.
- [ ] Probar crear curso desde panel.
- [ ] Exportar paquete.
- [ ] Revisar que `QUALITY_REPORT.md` esté en readiness `activation_ready_no_lms`.

## Para piloto con profesores

- [ ] Recoger 3 sílabos reales.
- [ ] Generar 3 paquetes.
- [ ] Pedir feedback de utilidad, claridad y tiempo ahorrado.
- [ ] Medir tiempo manual vs MagicIA.
- [ ] No activar LMS todavía.

## Para piloto con LMS

- [ ] Conseguir sandbox.
- [ ] Credenciales API oficiales.
- [ ] Definir permisos.
- [ ] Mantener `EDUPILOT_DRY_RUN=true` en primera prueba.
- [ ] Ejecutar solo borradores.
- [ ] Aprobar manualmente todo lo sensible.
