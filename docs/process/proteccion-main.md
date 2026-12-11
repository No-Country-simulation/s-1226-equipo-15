# Protección de `main`

Regla acordada: `main` siempre desplegable, solo se entra por PR.

## GitHub (interfaz web)

1. *Settings → Branches → Add branch ruleset*, patrón `main`.
2. Activar **Require a pull request before merging** y **Require approvals: 1**.
3. Activar **Require status checks to pass before merging** y seleccionar el check `backend (lint, tipos, tests y build)` del workflow `CI`.
4. Activar **Require branches to be up to date before merging**.
5. Desactivar **Allow direct pushes**, **Allow force pushes** y **Allow deletions**.
6. En *Merge button*, elegir solo **Squash and merge**.

## Script con token (opcional)

Requiere un token con permiso `administration:write` sobre el repo. El token **nunca** se guarda en el repo.

```powershell
$env:GITHUB_TOKEN = "<token>"
./scripts/protect_main.ps1
```

El script usa la API de GitHub y aplica la misma configuración. Si la protección ya está activa, no hay nada más que hacer.