# Manual Operativo de Servicios, SLA y Soporte Técnico

> **Documento base para ingesta RAG (Vector Store `manuales_soporte`)**  
> Versión: 2.0 · Uso: Asistente Autónomo WhatsApp Business

---

## 1. Planes de Servicio y SLA (Acuerdos de Nivel de Servicio)

| Plan | Alcance Incluido | Tiempo de Respuesta (SLA) | Horario de Soporte | Escalado Directo |
|---|---|---|---|---|
| **Starter PyME** | 1 flujo n8n productivo, monitoreo básico, hasta 2.000 ejecuciones/mes | Máx. **24 h hábiles** | Lunes a Viernes 09:00–18:00 | Mail de soporte (`soporte@empresa.com`) |
| **Growth B2B** | Hasta 5 flujos n8n + 1 Agente RAG WhatsApp, 15.000 ejecuciones/mes, backups diarios | Máx. **4 h hábiles** | Lunes a Viernes 08:00–20:00 | Ticket prioritario + alerta a guardia |
| **Enterprise / SLA Crítico** | Flujos ilimitados, VPS dedicado, observabilidad 24/7 y evaluación continua | Máx. **30 min** (incidentes P1) | **24/7 los 365 días** | Derivación inmediata a Ingeniero de Guardia |

---

## 2. Política de Cambios, Mantenimiento e Incidentes

1. **Incidentes Críticos (P1 — Caída de producción):** Si un webhook productivo devuelve error `5xx` sostenido por más de 5 minutos o hay bloqueo en Meta Cloud API, se considera P1. El asistente debe registrar el ticket como `CRITICO` y derivar de inmediato al ingeniero de guardia (`DERIVAR_HUMANO`).
2. **Solicitudes de Modificación (Change Request):** Cualquier ajuste de prompt, agregado de un nuevo nodo o cambio de credenciales fuera del plan contratado requiere presupuesto aprobado. El asistente **tiene prohibido cotizar montos cerrados sin validación comercial**; debe clasificar como `CREAR_TICKET` para revisión del equipo.
3. **Consultas de Estado y Facturación:** El asistente puede informar fechas de renovación y SLA según la fila del cliente en Google Sheets, pero **no puede emitir notas de crédito, aplicar descuentos ni modificar contratos**.
4. **Privacidad y Seguridad (Zero-Secrets):** Nunca solicitar contraseñas en texto plano, API Keys ni tokens por WhatsApp. Ante envío accidental de credenciales por el usuario, indicar que se revoque la clave y derivar a soporte humano.

---

## 3. Preguntas Frecuentes Operativas (FAQ)

- **¿Cómo actualizo los PDFs de mi bot RAG?** Subiendo el nuevo archivo `.pdf` o `.md` a la carpeta compartida de Google Drive (`Base Conocimiento`). El flujo de Ingesta RAG re-indexa los chunks automáticamente con el mismo modelo de embeddings (`text-embedding-3-small`).
- **¿Qué pasa si Meta Cloud API o la base vectorial se caen?** El workflow cuenta con reintentos automáticos y un camino de contingencia (`IF` + `Error Trigger`) que notifica al equipo técnico por Gmail sin perder el mensaje del cliente.
- **¿Cuál es el límite de adjuntos en WhatsApp?** Imágenes y PDFs hasta 16 MB; audios de voz hasta 5 minutos.
