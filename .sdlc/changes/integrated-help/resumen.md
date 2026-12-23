# Ayuda integrada

El icono junto al tema visual abre un índice con búsqueda. Cada tema tiene un identificador estable y enlaces a temas relacionados. La ayuda funciona sin proyecto. La función open_help permite incorporar enlaces contextuales desde controles en el futuro.

El catálogo cubre proyectos, creación guiada, montaje, cortinillas, voz, subtítulos, música, salida, historial e interfaz. Los temas se conservan en video_studio/help_topics.json.

AGENTS.md exige actualizar la ayuda en cada cambio funcional y registrar los temas revisados. docs/AYUDA-MANTENIMIENTO.md explica el procedimiento.

## Verificación
112 pruebas superadas y OpenSpec validado en modo estricto. El servidor local respondió HTTP 200 con el icono y el diálogo presentes. La navegación se comprobó mediante pruebas de interfaz simulada. Queda pendiente la validación visual en el ordenador del responsable.

La revisión no encontró hallazgos bloqueantes. Candidata 3280338a0bd70bf849eb0441e65866162fccec4b8b86f1e4e91129470526b3fd. Temas revisados mediante sus identificadores en test_help_center.py. Control listo, aceptado por el responsable.

Se corrigió una referencia de prueba en la matriz QA. Se consumió un ciclo de corrección.

## Cierre
Decisión «vale, funciona perfecto. guardemos todo, commit y push de esta versión». Candidata aceptada 68373d835acd79a98d9f4067cccf41387b6a9b1427ef113e6cbb2ca59655b92f. Archivo openspec/changes/archive/2026-12-23-integrated-help.
