---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

Optimiza este prompt:

a ver, necesito que en el servicio de pagos arregles lo de los reintentos, está en src/payments/retry.ts. ahorita
reintenta infinito cuando el proveedor devuelve 503 y eso nos tumbó producción el martes. que sean máximo 5 intentos
con backoff exponencial empezando en 200ms. no toques la interfaz pública PaymentClient porque la usan otros equipos,
y no metas librerías nuevas. los tests se corren con pnpm test payments
