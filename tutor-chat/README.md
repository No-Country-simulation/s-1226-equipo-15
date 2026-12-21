# Vista de chat del tutor (F1)

    npm install
    VITE_MOCK=1 npm run dev   # demo sin backend (sintaxis bash)
    npm run dev               # usa /api/chat en localhost:8000
    npm test && npm run build

## Contrato (propuesto, por confirmar)
Ver `src/chat/api.ts`: POST /api/chat con respuesta SSE `token`, `citation`, `done`, `error`.

## Pendiente fuera de este sub-issue
- Lista real de cursos (hoy fija en `src/main.tsx`).
- Prueba contra el backend real y revisión manual en móvil, teclado y lector de pantalla.
- La conversación no se conserva al recargar. Las respuestas se muestran como texto plano (sin Markdown).
