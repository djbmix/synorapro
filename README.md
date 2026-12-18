# Synora Pro
Sincroniza tus carpetas de música (Género → Subgénero) con **Serato**, **Rekordbox** y **Traktor**. macOS y Windows (beta).

- Añade **varias carpetas** en «Carpetas a sincronizar»; cada una es un crate/carpeta raíz y se actualizan sin pisarse.
- **CREAR PLAYLIST** la primera vez, **ACTUALIZAR** cuando agregues o quites música.
- **Resumen de operaciones** (plegable): vista previa de cambios, registro de lo que se hizo y botón Restaurar.
- Discos externos (Serato y Traktor), backup automático con Restaurar, carpeta vigilada y actualizaciones desde Configuración.
- Rekordbox: se agrega a tu XML y al final se importa desde Rekordbox (la app te guía).
- Serato: opción de mantener los crates en orden alfabético.

## Descargas
Pestaña **Actions → Artifacts** (cada push) o **Releases** (cuando creas un tag `v0.7.0`).
- macOS: `.dmg` (arrastra la app a Aplicaciones). `intel`, `apple-silicon` o `universal`.
- Windows: `.zip` (descomprime y abre `Synora Pro.exe`). Beta: sin probar en Windows real.

## Ejecutar desde el código
    pip install -r requirements.txt && python main.py

## Notas de compatibilidad
Para no perder tus backups, la carpeta de datos interna (`DJSyncManager`) y la carpeta «DJ Sync Manager» que se crea dentro de Rekordbox/Traktor se mantienen con ese nombre.
