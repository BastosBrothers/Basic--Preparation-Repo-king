# Registro en `debates.txt`

Bitácora obligatoria de cambios del proyecto Lomito (gobernanza para agentes e IAs).

## Qué registrar
- Toda modificación de código, docs o configuración del repo.
- Toda **regla nueva** agregada (nunca se editan ni borran reglas existentes).

## Cabecera obligatoria (formato actual)

```text
[YYYY-MM-DD HH:mm:ss ±ZZ:ZZ] | Usuario: <git-name> <git-email> | IP dispositivo: <ipv4-local> (local) / <ipv4-publica> (pública)
Acción: <descripción breve del cambio>
--------------------------------------------------------------------------------
```

| Campo | Origen |
| :--- | :--- |
| Fecha y hora | Reloj local del dispositivo |
| Usuario | `git config user.name` y `git config user.email` |
| IP dispositivo | IPv4 local del equipo que edita; pública si está disponible |

Detalle de regla: `.cursor/rules/06-debates-device-ip.mdc`.

## Notas
- Las entradas históricas anteriores a esta regla pueden no traer IP; las **nuevas** sí deben incluirla.
- Si la IP pública no se puede resolver, usar solo la local y `pública: n/d`.
