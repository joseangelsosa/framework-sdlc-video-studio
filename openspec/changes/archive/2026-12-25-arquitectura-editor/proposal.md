# Proposal

## Why
El editor concentra la coordinación de estado, acciones e interfaz y el próximo cambio de vídeo ampliará el modelo y las operaciones. Una arquitectura explícita y una extracción gradual facilitan cambios y reducen acoplamientos.

## What Changes
- Documentar el diagnóstico, responsabilidades, dependencias y arquitectura objetivo inspirada en MVC.
- Extraer una primera responsabilidad de aplicación: estado de sesión y cálculo del estado guardado y de vista previa, sin dependencia de NiceGUI.
- Preservar el comportamiento, archivos existentes y entrada local. Revisar el diseño de vídeo frente a la arquitectura antes de su implementación.
- Dejar identificadas las siguientes extracciones sin comprometer una reescritura completa.

## Capabilities

### New Capabilities
- `editor-architecture`: límites y comportamiento del estado de sesión del editor.

### Modified Capabilities

## Impact
Editor NiceGUI, coordinación del estado, pruebas y documentación técnica. Sin cambio funcional intencionado ni migración de archivos.
