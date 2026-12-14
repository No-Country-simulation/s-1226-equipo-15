# AI Learning Mentor — Frontend

Esqueleto del frontend construido con **Next.js (App Router)**, **TypeScript**, **Tailwind CSS v4** y **shadcn/ui** (sin modo oscuro), conectado al sistema de diseño `IA-LEARNING-MENTOR-DS`.

## Requisitos

- **Node.js 22+** (verificado en CI)
- **npm**

## Puesta en marcha (local)

1. Instala las dependencias:

   ```bash
   cd frontend
   npm ci
   ```

2. Configura las variables de entorno:

   ```bash
   cp .env.example .env.local
   ```

   Edita `.env.local` si tu backend FastAPI corre en otra URL (por defecto `http://localhost:8000`).

3. Inicia el servidor de desarrollo:

   ```bash
   npm run dev
   ```

   La aplicación quedará disponible en `http://localhost:3000`.

## Scripts disponibles (CI)

Estos mismos comandos se ejecutan en `.github/workflows/ci.yml`:

```bash
npm run lint       # ESLint directo (eslint .)
npm run typecheck  # Verificación de tipos (tsc --noEmit)
npm test           # Tests unitarios (vitest run)
npm run build      # Build de producción (next build)
```

## Despliegue en Vercel

1. Importa el repositorio en [Vercel](https://vercel.com/).
2. En **Project Settings → Root Directory**, selecciona **`frontend`**.
3. En **Environment Variables**, agrega:
   - `NEXT_PUBLIC_API_URL`: URL pública de tu API FastAPI (ej. `https://tu-backend.up.railway.app`).
4. Deja el **Framework Preset** en **Next.js** (Vercel detecta `npm run build` automáticamente) y ejecuta **Deploy**.
