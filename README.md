# ShopFast · Paquete inicial para estudiantes (EFT ITY1102)

Empieza por **`PASO_A_PASO.md`**: ahí está todo, hito por hito.

## Qué viene listo y qué haces tú

| Carpeta o archivo | Estado |
|---|---|
| `datos/`, `entrenamiento/`, `modelo/` | **Listo.** Datos sintéticos y modelo de recomendación (SVD) |
| `app/modelo.py`, `app/servidor_modelo.py` | **Listo.** No los modifiques: son el contrato con SageMaker |
| `app/api.py` | **Tuyo (Hito 3).** Casi armada: un ayudante y la etapa 3 resueltos; completas los `TODO` copiando el patrón. **Es lo que más pesa en la nota** |
| `docker-compose.yml` | **Tuyo (Hito 4).** Completas los `TODO` |
| `.github/workflows/ci.yml` | **Tuyo (Hito 6).** Completas los `TODO` |
| `pruebas/test_api.py` | **Tuyo (Hito 5).** Escribes al menos 5 pruebas |
| `gateway/`, `dashboard/`, `Dockerfile.*` | **Listo.** Los usas desde el compose |
| `verificar_contrato.py` | **Listo.** Te dice, etapa por etapa, si tu API cumple |
| `informe_plantilla.md` | **Tuyo (Hito 7).** Plantilla del informe |

## Prueba rápida de que tu PC está bien

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1; pip install -r requirements.txt
pytest pruebas/test_modelo.py -q
```

Debe decir `10 passed`.

Los datos son **inventados** y las métricas son **optimistas**: no representan a clientes reales.

## Docker Compose 
- desde la terminal ejecuta el siguiente comando
```
docker compose up -d -build
```

## Comprobar el estado del contenedor
```
docker compose ps
```
## Obtener reporte Locust
- desde la terminal lanzar lo siguiente
- -u cantidad de usuarios, r razon por segundo, -t duración total de la prueba

locust -f locustfile.py --host https://localhost:8443 -u 10 -r 5 -t 30s --html locust_reporte.html


## Verificar Contrato 
- desde tu terminal ejecuta la siguiente linea de comando
- python -m verificar_contrato.py --url https://localhost:8443 --clave clave-de-prueba --hatas 7 --limit 100

## Acceder al dashboard
- ejecuta lo siguiente en tu nevagador
```
https://localhost:8501
```
## Acceder a docs (swagger)
```
http://localhost:8443/docs
```

## Comprobar si el puerto esta abierto
```
curl -i http://localhost:8501_stcore/health
```
## Generar el pytest sin ruido de warnings
- desde la terminal ejecuta la siguiente linea de comando
```
pytest pruebas -q
```
## Generar reporte.xml en la carpeta actual 
```
pytest pruebas -q --junitxml=pytest-report.xml 
```

## Generar más de una replica o instancia y luego verificar esa nueva instancia
```
docker compose up -d --scale modelo=2 --scale api=2
docker stats --no-stream
```
## verificar nueva instancia
```
docker compose ps
```
## revisar el tráfico si estan llegando ambas replicas 
```
docker compose logs --tail=30 api modelo
```
