# Informe técnico · ShopFast

Integrantes: Rodrigo Aedo, Martina López   Fecha: 

Escribe de 2 a 6 líneas por punto. Claro y corto vale más que largo y vago. Entre paréntesis está el indicador que se evalúa.

## 1.1 Introducción y objetivos (IE1, IE2)
> Problema de ShopFast y meta del proyecto:
- ShopFast es una tienda online de electrónica con mas de 50000 mil clientes y cerca de 5000 mil productos, actualmente la tienda se encuentra estancada en el 2,3% de conversión y un ticket promedio de $85 dólares. Nuestro objetivo es implementar un sistema de recomendaciones que pueda aumentar la conversión a un 4% y un ticket promedio de $120. el sistema estara bajo restricciones de latencia < 500 ms, soporte a 50000 usuarios, 99%  de disponibilidad en horario comercial y un tope de $200 dólares/mes en la nube.
---
## Stakeholder internos
- Los stakeholders interno (ShopFast y equipo Técnico),gerente y direccion del proyecto (complimiento de objetivos y metas de conversión, ticket, disponibilidad y presupuesto). el equipo de desarrollo y analista estaran acargo de (implementar, probar, operar y monitorear el sistema).

## Stakeholders Externos
> - Los stakeholders externos son clientes y usuarios finales (recibir recomendaciones relevantes y rapidas), ademas de los proveedores e inversionistas que daran estabilidad operativa, escalabilidad y retorno del negocio.


## Medición del modelo
![alt text](img_plan_informe/shopfast_rec_3_users.png)

| Métrica | Valor |
|---|---:|
| Factores | 8 |
| Interacciones | 150000 |
| Usuarios | 5000 |
| Productos | 500 |
| RMSE | 0.906 |
| RMSE (solo promedio usuario) | 0.995 |
| Precision@10 | 0.0744 |
| Precision@10 (más vendidos) | 0.0543 |
| Segundos de entrenamiento | 2.2 |

- Al ejecutar el modelo con los 3 usuarios, podemos observar que el modelo base del paquete inicial comienza con 8 factores de dimensiones que indica o representa los rasgos ocultos que aprende el modelo para describir a los usuarios y productos. Luego tenemos la interacciones que son los registros históricos como clics, compras o valoraciones, que son usados para entrenar y evaluar el modelo con un cantidad de 150.000 interacciones. los 5000 usuarios son la cantidad de clientes presentes en el dataset de entrenamiento y evaluación del modelo. 500 productos incluidos en el dataset del modelo que corresponde al catálogo total de shopfast donde el total de productos es de 5000.
- Posteriormente pasamos a las métricas como rmse, raiz error cuadratico medio que fue de 0.906 prediccion de puntaje del modelo sobre el conjutno de prueba, por lo que consideramos un buen puntaje ya que reduce en  0.089 menos en comparación a 0.995.
- Finalmente obtenemos una Precisión@10 de 0,0744 (7,44 %, superior al 5,43 % de los productos más vendidos). Estas métricas son optimistas porque se calcularon sobre datos sintéticos y productos ya existentes en una evaluación offline, sin reflejar aún la variabilidad.

---

## 1.2 Contexto y alcance (IE9, IE21)
- **Diagrama C4 nivel 1** (usuarios y sistemas externos):
- Interfaces externas y flujo general de datos:
- Modelo C1 Contexto
- ![alt text](img_plan_informe/imgC1.png)
- Explicación C1:
- Los usuarios/clientes interactúan con el sitio web ShopFast (catalogo de productos electrónicos), que envia peticiones al sistema de recomendaciones(Nucleo de la solución) para obtener recomendaciones. Consultar productos similares y registrar interacciones.
- Por otro lado los desarrolladores, analistas y QA, interactúan con el sistema para operar, revisar resultados y verificar su comportamiento.
- Finalmente como sistema externo se integra GitHub/ Github Actions para ejecutar de forma automatizada las pruebas de contrato y carga(CI), sirviendo como base para la integración continua y el despliegue continuo.


## Hito 3 verificación contrato y de docs(IE21, IL3.3)
- ![alt text](img_plan_informe/contrato.png)

## Docs(Swagger)
- ![alt text](img_plan_informe/swagger_docs.png)
- Que hace cada metodo de ruta;
- Las rutas son los comportamientos esperados de cada uso,
- GET ("v1/recomendaciones/{usuario_id}"), top de 10 productos del usuario, en caso de que fuera un usuario nuevo y no entregara error entregara los más vendidos, esta viene protegida por la X-Api-key(headers, cabecera HTTP) y la clave por defecto en el etorno de prueba.
- GET ("/v1/metricas"), corresponde a las peticiones, errores, latencia p/50, p/95 y métricas obtenidas durante el entrenamiento.
- POST ("/v1/interacciones"), registro de las interacciones como clics o compras.(protegida)
- GET ("v1/salud"), estado del servicio esta no se encuentra protegida.

- Se tomaron en consideración los errores a verificar.
    - 401: petición sin clave o con clave incorrecta en rutas protegidas.
    - 404: producto desconocido (en similares).
    - 422: datos inválidos en parámetros o cuerpo de la petición.
    - 429: demasiadas peticiones, al superar el límite de 100 por minuto.
    - 502: el modelo no responde y no hay respaldo configurado, si el modelo cae el respaldo en memoria de los más vendidos, puede devolver ese respaldo en vez de fallar.

---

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
- El sistema se desplego mediante docker compose con el gateway Nginx HTTPS, el servicio de modelo, la api y el dashboard(streamlit), se verfica que el dashboard opera exclusivamente sobre la api, presentandos las recomendaciones de los usuarios, la latencia de respuesta y los indicadores operativos como, solicitudes ok, tasa de error y percentil 95.

## contenedores Docker
- ![alt text](img_plan_informe/contenedores.png)

## docker compose ps
- ![alt text](img_plan_informe/docker_ps.png)

- Se configuraron dos réplicas para evaluar el reparto de solicitudes y la adaptabilidad del servicio frente a los fallos de instancias. En nuestro experimento medidos entre 1 a 10 usuarios simultaneos con 0.0% de error, la latencia promedio se ubico dentro de 11.9 ms y 118.3, el percentil 95 entre 90.5 y 118.3 ms, cumpliendo todas los casos del umbral establecido de 500 ms. si una réplica cae, las peticiones se dirigen a la réplica que se encuentra activa, esto evita la caida total del servicio.

| Réplicas | Usuarios simultáneos | Latencia (ms) | p95 (ms) | Errores (%) | ¿Cumple 500 ms? |
|----------|----------------------|---------------|----------|-------------|-----------------|
| 1        | 1                    | 118.3         | 118.3    | 0.0         | Sí              |
| 1        | 5                    | 11.9          | 118.3    | 0.0         | Sí              |
| 1        | 10                   | 16.5          | 118.3    | 0.0         | Sí              |
| 2        | 5                    | 14.3          | 118.3    | 0.0         | Sí              |
| 2        | 10                   | 90.5          | 90.5     | 0.0         | Sí              |

- ![alt text](img_plan_informe/scale_mod_api_2.png)

- Pipeline CI/CD: qué hace cada etapa:
- El pipeline esta configurado para ejecutar tareas cuando se genere un push y pull requests, con un perfil acotado de 10 usuarios, un ratio de 2 usuarios, durante 20 segundos, generando un reporte de locust(reporte_locust.html).
- se levanta el entorno complento construyendo el stack con docker compose up -d build (API_KEY=clave-de-prueba, LIMITE_POR_MINUTO="100") y espera hasta que https://localhost:8443/salud y http://localhost:8501 respondan, posteriormente valida el contrato contra el gateway.

- ![alt text](img_plan_informe/ci_cd.png)

- evidencias (verificar contrato)
- ![alt text](img_plan_informe/contrato.png)

## 1.6 Recursos y conceptos clave (IE4, IE9, IE15)
- ¿Por qué CPU y no GPU para este modelo?
- En este caso como se trata de un modelo simple con datos sinteticos y que responde con una latencia por debajo de 500ms no requiere de mayor costo computacional, ya que entrega respuesta en ms. por otro lado el costo es menor dado que se ejecuta de manera local usando la CPU y evita un mayor costo si se implementara GPU, por lo tanto tambien su despliegue en entornos locales simplifica el escalado horizontal mediante réplicas de servicios.
- si usaramos una GPU el costo es mayor y solo se usuaria si el modelo creciera en tamano o el volumen de concurrencia saturara el sistema como los nucleos de la CPU.

- Dimensionamiento medido (tabla del Hito 5) y conclusión:
- En todos los escenarios medidos (1 a 10 usuarios simultáneos y 1 o 2 réplicas), la solución cumple con el límite de 500 ms (0.0 % de error), con latencias promedio entre 11.9 ms y 118.3 ms y p95 entre 90.5 ms y 118.3 ms. Con 2 réplicas y 10 usuarios concurrentes el p95 baja a 90.5 ms (frente a 118.3 ms con 1 réplica), aunque la carga probada es moderada y no muestra colapso ni saturación crítica.

- Seguridad aplicada (clave de API, HTTPS, límite de solicitudes):
- Las solicitudes son validadas con X-API-Key tanto en pruebas locales como en el workflow, lo se restrigue el acceso no autorizado a los endpoints.
- El gateway es el punto de entrada, donde expone el trafico de cifrado https (https://localhost:8443) se parando la exposicion externa de los contenedores.
- El limite de solicitudes, este servicio controla las peticiones mediante la configuracion establecida por el limite por minuto configurado en 100 dentro del archivo docker compose.yml, con el objetivo de proteger al backend frente a solicitudes que llegan de golpe en poco tiempo.

- Monitoreo (métricas, logs, dashboard):
- Métricas: se registran métricas de rendimiento y salud del servicio, incluyendo latencia promedio, percentil p95, tasa de error, solicitudes exitosas y uso de respaldo (fallback).
- Logs: tanto el diagnóstico manual (docker compose logs) como el workflow de CI (docker compose logs --tail=100 ante fallos) permiten inspeccionar la salida de los contenedores para rastrear errores o caídas.
- Dashboard: la interfaz en Streamlit consume la API y expone de forma visual las recomendaciones generadas, los avisos de respaldo y los indicadores operativos clave (Solicitudes OK, Tasa de error, p95 (ms) y Respaldos usados).

## 1.7 Decisiones y calidad (IE11, IE2)
- Tres decisiones clave y su justificación:
- Justificación, el modelo de recomendación y la cantidad de volumen de carga que se otorgo de 10 usuarios simultaneos evaluados, ya entregan respuestas por debajo de 500 ms, ejecutar en CPU reduce el costo computacional y la complejidad de integrar una GPU, ya que mantiene la portabilidad en contenedores y permite escalar horizontalmente.

- Requisitos de calidad y cómo los mediste (latencia, disponibilidad, seguridad):
## Atributos de calidad

### 1. Latencia
- **Criterio:** Respuesta promedio y `p95` por debajo de `500 ms`.
- **Método de medición:** Pruebas de carga con Locust.
- **Escenarios evaluados:**
  - Usuarios simultáneos: `1`, `5` y `10`.
  - Réplicas: `1` y `2`.
- **Resultados:**
  - Latencia promedio: entre `11.9 ms` y `118.3 ms`.
  - Latencia `p95`: entre `90.5 ms` y `118.3 ms`.

---

### 2. Disponibilidad
- **Criterio:** `0.0 %` de errores en los escenarios probados y continuidad ante la caída de una réplica.
- **Método de medición:**
  - Ejecuciones de Locust.
  - Verificación de los *endpoints* `/salud` y *dashboard*.
- **Resultados:**
  - Tasa de error: `0.0 %`.
  - Con `2` réplicas, el balanceador redirige el tráfico hacia la instancia sana cuando una réplica falla.

---

### 3. Seguridad
- **Criterio:** Acceso autenticado, canal cifrado y control del ritmo de peticiones.
- **Método de medición:**
  - Verificación de contrato mediante `verificar_contrato.py`.
  - Validación de autenticación con `X-API-Key`.
  - Verificación de acceso externo mediante HTTPS (`8443`) a través de Nginx.
- **Resultados:**
  - Autenticación mediante API Key.
  - Comunicación cifrada mediante HTTPS.
  - Configuración de `LIMITE_POR_MINUTO` en `100` peticiones para controlar las ráfagas hacia el *backend*.


## 1.8 Integración y resultados (IE19, IE21)
- Cómo se desplegaría el modelo en SageMaker (`/ping`, `/invocations`):
- El contenedor del modelo expone su servicio HTTP en el puerto 8080 para cumplir el contrato de SageMaker:
- GET /ping: chequeo de salud que responde 200 cuando el modelo está cargado y listo para recibir tráfico (o 503 si aún no está disponible).
- ping curl -i http://localhost:8080/ping

- Cómo se comunican los servicios y cómo viajan los datos de forma segura:
- El flujo y la comunicación del cliente ingresa por el gateway (https:8443), que enruta hacia api (http://api:8000) en la red interna de Docker Compose; el - dashboard (8501) también consume a api, y api consulta al modelo vía BackendHttp (http://modelo:8080/invocations).
- ![alt text](img_plan_informe/invocations.png)

- Seguridad en tránsito y acceso: el tráfico externo se cifra mediante TLS en el gateway, mientras las rutas protegidas de api exigen autenticación por X-API-Key y aplican control de tasa (LIMITE_POR_MINUTO) con manejo controlado de errores (401, 404, 422, 429, 502 y respaldo).

## Pytest
-![alt text](img_plan_informe/pytest.png)