# Informe técnico · ShopFast

Integrantes: Rodrigo Aedo, Martina López   Fecha: 

Escribe de 2 a 6 líneas por punto. Claro y corto vale más que largo y vago. Entre paréntesis está el indicador que se evalúa.

## 1.1 Introducción y objetivos (IE1, IE2)
> Problema de ShopFast y meta del proyecto:
> La empresa ShopFast es una tienda de ventas online de productos electrónicos, que cuenta con más de 50.000 clientes y alrededor de unos 5.000 productos para la venta. Inicialmente la empresa se encuentra estancada en sus ventas y solo el 2,3% corresponde a compras realizadas y con un ticket promedio (ingresos totales por ventas / numero total de compras o pedidos) de $85 dólares. nuestro objetivo es revertir la situacion permitiendo llegar a una conversión del 4% de las compras y con un ticket promedio en $120 dólares por compra.
> Nuestra propuesta es disenar un sistema que permita aumentar los tickets promedios por compra y aumentar las ventas en un 4% mediante un sistema de recomendación.

---

> - Stakeholders (quién y qué necesita):
> - Stakeholder internos
> - Los stakeholders interno son los que participaran directamente dentro del proyecto (ShopFast, Equipo Técnico)
> + Director del proyecto.
> + Desarrolladores.
> + Analistas.
> + Gerentes.
> + Equipo de trabajo.
>
> ## Stakeholders Externos
> - Los stakeholders externos son personas o entidades que no forman parte del equipo pero si tienen un interés o influencia en el proyecto (Clientes).
> - Clientes
> - Usuarios finales.
> - Proveedores.
> - Inversionistas.

---

- Restricciones (tiempo de respuesta, disponibilidad, presupuesto):
- ¿Por qué tu solución responde al objetivo del negocio?

## 1.2 Contexto y alcance (IE9, IE21)
- **Diagrama C4 nivel 1** (usuarios y sistemas externos):
- Interfaces externas y flujo general de datos:
- Modelo C1 Contexto
- ![alt text](img_plan_informe/imgC1.png)
- Explicación C1:
- Los usuarios/clientes interactúan con el sitio web ShopFast (catalogo de productos electrónicos), que envia peticiones al sistema de recomendaciones(Nucleo de la solución) para obtener recomendaciones. Consultar productos similares y registrar interacciones.
- Por otro lado los desarrolladores, analistas y QA, interactúan con el sistema para operar, revisar resultados y verificar su comportamiento.
- Finalmente como sistema externo se integra GitHub/ Github Actions para ejecutar de forma automatizada las pruebas de contrato y carga(CI), sirviendo como base para la integración continua y el despliegue continuo.

## 1.3 Estrategia de solución (IE11, IE2)
- Arquitectura elegida y por qué:
- Alternativas que descartaste (mínimo 1) y por qué:
- Principios de diseño aplicados (escalabilidad, flexibilidad, seguridad, observabilidad, confiabilidad):

## 1.4 Bloques de construcción (IE9)
- **C4 nivel 2** (contenedores): dibuja los 4 de tu `docker-compose.yml` y explica en una línea qué hace cada uno
- Modelo C2 Contenedores
- ![alt text](img_plan_informe/imgC2.png)
- Explicación C2:
- Entradas externas y CI, el sitio web (externo) envia peticiones al Gateway (Nginx 8443) mediante HTTPS incluyendo la cabecera X-API-Key. Simultaneamente GitHub Actions envia peticiones HTTPS automatizadas hacia el mismo Gateway durente el CI para ejecutar las pruebas de contrato y Locust.
- Flujo interno del núcleo, el gateway termina en TLS y envia la peticion o trafico de red interna a la API (FastApi 8000) donde se valida la clave, el limite de 100 solicitudes por minuto y se orquestan las operaciones. por otra parte la API invoca al **Modelo de recomendación** para calcular las recomendaciones, productos similiras o registrar interacciones.
visualización y operación, el dashboard (streamlit 8501), consulta los datos a la API por red interna y es utilizada vía HTTP por operadores, analistas o desarrolladores y QA, para revisar el estado y los resultados del sistema(Métricas).

## 1.5 Runtime y despliegue (IE17, IE13, IE7)
- Qué pasa, paso a paso, cuando un cliente pide recomendaciones:
- El sistema arroja las 10 recomendaciones con el producto que mas le gusta respecto que son celulares, este se realizo con un número de usuarios igual a 3.
- donde se realizo 1 solictud, con una tasa de error del 0.0%, percentil_95 149.3 y respaldos usados 0 todo con una latencia de respuesta del 149.3 ms.

- Cómo se balancea y qué pasa si una réplica se cae:
- Pipeline CI/CD: qué hace cada etapa:
- evidencias (verificar contrato)
- ![alt text](img_plan_informe/ver_contrato_8443.png)




## 1.6 Recursos y conceptos clave (IE4, IE9, IE15)
- ¿Por qué CPU y no GPU para este modelo?
- Dimensionamiento medido (tabla del Hito 5) y conclusión:
- Seguridad aplicada (clave de API, HTTPS, límite de solicitudes):
- Monitoreo (métricas, logs, dashboard):

## 1.7 Decisiones y calidad (IE11, IE2)
- Tres decisiones clave y su justificación:
- Requisitos de calidad y cómo los mediste (latencia, disponibilidad, seguridad):

## 1.8 Integración y resultados (IE19, IE21)
- Cómo se desplegaría el modelo en SageMaker (`/ping`, `/invocations`):
- Tabla de costos de las dos opciones (con los supuestos fijos del Hito 7) y cuál eliges:
- Cómo se comunican los servicios y cómo viajan los datos de forma segura:

## 1.9 Riesgos y referencias (IE23)
| Riesgo | Probabilidad | Impacto | Mitigación |
|---|---|---|---|
| | | | |
| | | | |
| | | | |

Limitaciones honestas (datos inventados, métricas optimistas, qué **no** pudiste probar):

Referencias (APA):
