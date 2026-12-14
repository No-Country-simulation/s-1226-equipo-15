# Estados asumidos — Frontend (`IA-LEARNING-MENTOR-DS`)

Este documento lista los estados de UI **definidos explícitamente** en el nodo `23:172` de Figma (`IA-LEARNING-MENTOR-DS`) y los estados **derivados/asumidos** a partir de los tokens base para que el equipo de diseño los confirme.

## 1. Estados ya definidos en Figma (nodo `23:172`)

| Componente / Estado | Tokens aplicados en Figma | Referencia |
| --- | --- | --- |
| `Button / Primary` | Fondo `--brand-lavender-accessible` (`#5e56b6`), texto `--surface-card` (`#ffffff`), radio `--radius-button` (`10px`) | `25:223` |
| `Button / Outline` | Fondo `--surface-card` (`#ffffff`), borde `1px` `--brand-lavender` (`#817ae0`), radio `10px` | `25:225` |
| `Button / Warm` | Fondo `--brand-orange` (`#fba720`), texto `--text-primary` (`#121217`), radio `10px` | `25:227` |
| `Button / Focus` | Fondo `--surface-card` (`#ffffff`), borde `2px` `--brand-lavender-accessible` (`#5e56b6`), texto `--brand-lavender-accessible`, radio `9px` | `25:1081` |
| `Button / Disabled` | Fondo `--surface-subtle` (`#f5f4fc`), borde `1px` `--border-default` (`#e6e5ed`), texto `--text-secondary` (`#636370`), radio `9px` | `25:1079` |
| `Input / Default` | Fondo `--surface-card` (`#ffffff`), borde `1px` `--border-default` (`#e6e5ed`), radio `--radius-field` (`8px`) | `25:682` |
| `Input / Focused` | Fondo `--surface-card` (`#ffffff`), borde `1px` `--brand-lavender-accessible` (`#5e56b6`), radio `8px` | `25:685` |
| `Input / Error` | Fondo `--surface-card` (`#ffffff`), borde `1px` `--status-support` (`#d45c59`), texto `--status-support-text` (`#9b3433`), radio `8px` | `25:688` |

## 2. Estados derivados / asumidos (pendientes de confirmación de diseño)

| Componente | Estado | Derivación aplicada desde tokens | Token(s) base |
| --- | --- | --- | --- |
| `Button` (`default` / primary) | `hover` | Mezcla `color-mix(in srgb, var(--primary) 90%, var(--foreground))` (oscurecimiento sutil ~10%) | `--primary` (`#5e56b6`), `--foreground` (`#121217`) |
| `Button` (`default` / primary) | `active` | Mezcla `color-mix(in srgb, var(--primary) 82%, var(--foreground))` | `--primary`, `--foreground` |
| `Button` (`secondary`) | `hover` | Fondo `--surface-subtle` con borde `--brand-lavender` | `--secondary` (`#eceafe`), `--brand-lavender` (`#817ae0`) |
| `Button` (`outline`) | `hover` | Fondo `--brand-lavender-soft` (`#eceafe`), texto `--brand-lavender-accessible` (`#5e56b6`), borde `--brand-lavender` (`#817ae0`) | `--brand-lavender-soft`, `--brand-lavender-accessible`, `--brand-lavender` |
| `Button` (`ghost`) | `hover` | Fondo `--brand-lavender-soft` (`#eceafe`), texto `--brand-lavender-accessible` (`#5e56b6`) | `--brand-lavender-soft`, `--brand-lavender-accessible` |
| `Button` (`destructive`) | `hover` | Mezcla `color-mix(in srgb, var(--destructive) 90%, var(--foreground))` | `--destructive` (`#d45c59`), `--foreground` (`#121217`) |
| `Button` (`warm` / acento) | `hover` | Mezcla `color-mix(in srgb, var(--brand-orange) 90%, var(--foreground))` | `--brand-orange` (`#fba720`), `--foreground` (`#121217`) |
| `Button` / `Input` (genérico) | `focus-visible` | Anillo exterior `outline: 2px solid var(--ring)` con `outline-offset: 2px` (alineado con `Button / Focus`) | `--ring` (`#5e56b6`) |
| `Input` | `disabled` | Fondo `--surface-subtle` (`#f5f4fc`), texto `--text-secondary` (`#636370`), borde `--border-default` (`#e6e5ed`), `cursor: not-allowed` (alineado con `Button / Disabled`) | `--surface-subtle`, `--text-secondary`, `--border-default` |
| `Input` | `aria-invalid` / `error` | Borde `--status-support` (`#d45c59`), texto de error `--status-support-text` (`#9b3433`), ring `--status-support` en focus | `--status-support`, `--status-support-text` |
| `ErrorMessage` / feedback | `error` | Fondo `--status-support-bg` (`#fcebea`), borde `1px` `--status-support` (`#d45c59`), texto `--status-support-text` (`#9b3433`), radio `--radius-card` (`14px`) | `--status-support-bg`, `--status-support`, `--status-support-text` |
| `Spinner` | `loading` | Trazo con `--primary` (`#5e56b6`) y pista con `--border-default` (`#e6e5ed`) | `--primary`, `--border-default` |
