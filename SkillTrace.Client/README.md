# adaptive-lms-web

Веб-клієнт адаптивної платформи навчання. Next.js 16 (App Router, React 19),
TypeScript, TailwindCSS, TanStack Query, axios, react-hook-form + zod.

## Запуск

```bash
npm install
cp .env.example .env.local # BACKEND_API_URL — адреса FastAPI (типово :8000)
npm run dev
```

`next.config.ts` переписує `/api/*` на бекенд, тож усі виклики — same-origin,
а refresh-cookie лишається first-party.

## Автентифікація

Access-токен тримається в памʼяті (`src/lib/auth/token-store.ts`), refresh-токен —
у httpOnly-cookie від бекенда. На завантаженні `AuthProvider` робить один
`/auth/refresh`; 401 запускає тихе оновлення токена й повтор запиту (інтерсептор
axios). `proxy.ts` перевіряє лише наявність сесійної cookie — реальну авторизацію
робить бекенд.

## Структура

```
src/
  app/            маршрути (сторінки)
  features/       домени: auth, courses, learning, manage, groups,
                  knowledge, ai, ratings, account
  lib/api/        axios-клієнт + інтерсептор
  lib/auth/       token store + AuthProvider/useAuth
  components/ui/  базові компоненти
  proxy.ts        перевірка сесії
```
