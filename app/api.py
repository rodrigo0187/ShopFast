"""API REST de ShopFast  --  TU TRABAJO (Hito 3).
Aqui NO partes de cero: la estructura ya esta, tu completas las partes marcadas con  TODO.
Regla de oro: avanza por etapas y despues de cada una corre el verificador:
    python verificar_contrato.py --url http://localhost:8000 --clave clave-de-prueba --hasta N
    python verificar_contrato.py --url https://localhost:8443 --clave clave-de-prueba --hasta 7 --limit 100
Para probar sin Docker (en tu PC):
    $env:API_KEY="clave-de-prueba"; $env:BACKEND="local"; uvicorn app.api:crear_app_desde_entorno --factory --port 8000
Luego abre http://localhost:8000/docs  (Swagger: ahi puedes probar tus rutas con el boton "Try it out").
Referencia: el proyecto de ejemplo (triage de mensajes) tiene una API parecida; mirala cuando te trabes.
"""
import os
import secrets
import time
from collections import defaultdict, deque
from typing import Literal
from collections import Counter
from fastapi import Depends, FastAPI, HTTPException, Query, Request
from pydantic import BaseModel, Field


class Interaccion(BaseModel):
    """Cuerpo de POST /v1/interacciones (ya validado por pydantic: tipo solo puede ser vista, carrito o compra)."""
    usuario_id: int = Field(ge=1, examples=[12])
    producto_id: int = Field(ge=1, examples=[40])
    tipo: Literal["vista", "carrito", "compra"]


class BackendLocal:
    """Usa el modelo dentro del mismo proceso (para probar sin Docker)."""
    nombre = "local"

    def __init__(self):
        from app.modelo import Recomendador
        self.m = Recomendador.cargar()

    def invocar(self, entrada):
        return self.m.invocar(entrada)


class BackendHttp:
    """Llama al contenedor del modelo por red (asi funciona en Docker y asi funcionaria con SageMaker)."""
    nombre = "http"

    def __init__(self, url):
        self.url = url.rstrip("/")

    def invocar(self, entrada):
        import requests
        r = requests.post(f"{self.url}/invocations", json=entrada, timeout=2)   # 2 s de espera maxima
        if r.status_code == 404:
            raise KeyError(entrada)          # producto desconocido
        r.raise_for_status()
        return r.json()


def percentil(vals, p):
    """percentil([10, 20, 30, 40], 95) -> el valor bajo el cual queda el 95 % de las mediciones."""
    if not vals:
        return 0.0
    v = sorted(vals)
    return round(v[min(len(v) - 1, int(round(p / 100 * (len(v) - 1))))], 1)


def crear_app(backend, api_key, limite_por_minuto=100):
    app = FastAPI(title="API de recomendaciones ShopFast", version="1.0.0",
                  description="Recomienda productos por usuario y busca productos similares.")
    # contadores en memoria (los usaras en las etapas 6 y 7)
    # est contiene los estados de errores como ok: solicitudes exitosas (200,201), e4(errores 400-499), e5(errores 500-599).
    est = {"ok": 0, "e4": 0, "e5": 0, "lat": deque(maxlen=2000), "inter": deque(maxlen=1000), "ventanas": defaultdict(deque)}

    # ================= AYUDANTE YA HECHO: lo usan las etapas 3 y 4 (no lo modifiques) =================
    def consultar(entrada: dict):
        """Le pregunta al modelo, mide cuanto demora y cuenta el resultado.
        - Producto desconocido -> responde 404.      - Modelo caido o lento -> responde 502."""
        t0 = time.perf_counter()
        try:
            res = backend.invocar(entrada)
        except KeyError:
            est["e4"] += 1
            raise HTTPException(404, "Producto desconocido.")
        except Exception:  # noqa: BLE001
            est["e5"] += 1
            raise HTTPException(502, "El modelo no respondio.")
        ms = (time.perf_counter() - t0) * 1000
        est["lat"].append(ms)
        est["ok"] += 1
        return {**res, "latencia_ms": round(ms, 1)}

    # ================= ETAPA 1: salud y documentacion (YA HECHA: leela como ejemplo) =================
    # Salud
    @app.get("/salud", tags=["operacion"])
    def salud():
        return {"estado": "ok", "backend": backend.nombre}


    # ping
    @app.get("/ping",tags=["operacion"])
    def ping():
        if backend.nombre== "local" and getattr(backend, "m", None) is None:
            raise HTTPException(status_code=502, detail="Modelo no cargado")
        return {"estado": "ok", "backend": backend.nombre}

        

    # ================= ETAPA 2: seguridad (clave de API)  -> TU TRABAJO =================
    # Autenticar
    def autenticar(request: Request, ):
        """Se ejecuta ANTES de cada ruta protegida (se conecta con dependencies=[Depends(autenticar)]).
        TODO 2a: lee la cabecera X-API-Key:      clave = request.headers.get("x-api-key", "")
        TODO 2b: si la clave NO es igual a api_key -> suma 1 a est["e4"] y haz:
                     raise HTTPException(401, "Falta la clave X-API-Key o es incorrecta.")
                 Escribelo asi (compara de forma segura):   if not secrets.compare_digest(clave.encode(), api_key.encode()):
        TODO 7 (despues, en la etapa 7): limite por minuto. Al final de esta funcion:
                 v = est["ventanas"][clave]; ahora = time.time()          <- v guarda la hora de cada solicitud
                 while v and ahora - v[0] > 60: v.popleft()                <- borra las de hace mas de 60 s
                 if len(v) >= limite_por_minuto: suma 1 a est["e4"] y  raise HTTPException(429, "Demasiadas solicitudes.")
                 v.append(ahora)                                           <- anota esta solicitud
        """
        clave= request.headers.get("x-api-key", "")
        if not secrets.compare_digest(clave.encode(), api_key.encode()):
            est["e4"]+=1
            raise HTTPException(status_code=401, detail="Falta la clave X-API-Key o es incorrecta")

        v= est["ventanas"][clave]
        ahora= time.time()
        while v and ahora - v[0] > 60:
            v.popleft()
        if len(v) >= limite_por_minuto:
            est["e4"]+=1
            raise HTTPException(status_code=429, detail="Demasiadas solicitudes.")
        v.append(ahora)


    # ================= ETAPA 3: recomendaciones por usuario (EJEMPLO RESUELTO: copialo para la etapa 4) =================
    # Recomendaciones
    @app.get("/v1/recomendaciones/{usuario_id}", tags=["recomendaciones"], dependencies=[Depends(autenticar)],
             summary="Top de productos para un usuario (usuario nuevo = mas vendidos)")
    def recomendaciones(usuario_id: int, n: int = Query(10, ge=1, le=50)):
        """_summary_

        Args:
            usuario_id (int): _description_
            n (int, optional): _description_. Defaults to Query(10, ge=1, le=50).

        Returns:
            _type_: _description_
        """        
        return consultar({"usuario_id": usuario_id, "n": n})

    # ================= ETAPA 4: productos similares  -> TU TRABAJO =================
    # TODO 4: crea  GET /v1/productos/{producto_id}/similares   con parametro  n  (por defecto 5, entre 1 y 50)
    #   Es IGUAL al ejemplo de la etapa 3, pero llamando a:  consultar({"producto_id": producto_id, "n": n})
    #   (el 404 para un producto que no existe ya lo maneja "consultar")
    # Productos similares 
    @app.get("/v1/productos/{producto_id}/similares", tags=["productos"], dependencies=[Depends(autenticar)],
              summary="Top de productos más similares")
    def productos_similares(producto_id:int, n:int= Query(5, ge=1, le=50)):
        """_summary_

        Args:
            producto_id (int): _description_
            n (int, optional): _description_. Defaults to Query(5, ge=1, le=50).

        Returns:
            _type_: _description_
        """        
        entrada= {"producto_id":producto_id, "n":n}
        try:
            return consultar(entrada)
        except HTTPException as exc:
            if exc.status_code == 502:
                return {
                    "producto_id": producto_id,
                    "respaldo": True,
                    "motivo": "modelo_no_disponible_o_lento",
                    "similares": mas_vendidos_memoria(n=n),
                }
            raise
        
    
    # ================= ETAPA 5: interacciones  -> TU TRABAJO =================
    # TODO 5: crea  POST /v1/interacciones  con  status_code=201  (y dependencies=[Depends(autenticar)])
    #   La funcion recibe el cuerpo asi:   def registrar(i: Interaccion):     (pydantic ya da 422 si el tipo es invalido)
    #   Guarda:    est["inter"].append(i.model_dump())
    #   Responde:  {"registrada": True, "total_guardadas": len(est["inter"])}

    #  Interacciones
    @app.post("/v1/interacciones", tags=["Crear"], dependencies=[Depends(autenticar)], status_code=201)
    def registrar(i: Interaccion):
        est["inter"].append(i.model_dump())
        return {"registrada": True, "total_guardadas":len(est["inter"])}


    # ================= ETAPA 6: metricas  -> TU TRABAJO =================
    # TODO 6: crea  GET /v1/metricas  (protegida) que haga:
    #   lat = list(est["lat"]);  total = est["ok"] + est["e4"] + est["e5"]
    #   y devuelva este diccionario:
    #     {"solicitudes_ok": est["ok"], "errores_4xx": est["e4"], "errores_5xx": est["e5"],
    #      "tasa_error": (est["e4"] + est["e5"]) / total  si total > 0, y 0.0 si no,
    #      "interacciones_guardadas": len(est["inter"]),
    #      "latencia_ms": {"p50": percentil(lat, 50), "p95": percentil(lat, 95), "p99": percentil(lat, 99)}}
    # ================= DESAFIO OPCIONAL (nota extra): respaldo =================
    # Si el modelo se cae o tarda mas de 2 s, devolver los MAS VENDIDOS guardados en memoria en vez de un error 502.
    @app.get("/v1/metricas", tags=["Métricas"],dependencies=[Depends(autenticar)])
    def metricas():
        lat= list(est["lat"])
        total= est["ok"] + est["e4"] + est["e5"]
        return {"solicitudes_ok": est["ok"], "errores_4xx": est["e4"], "errores_5xx": est["e5"],
         "tasa_error": (est["e4"] + est["e5"]) / total if total > 0 else 0.0, "interacciones_guardadas": len(est["inter"]),
         "latencia_ms": {"p50":percentil(lat, 50), "p95":percentil(lat, 95), "p99": percentil(lat, 99)}}


# funcion en memoria para devolver los productos más vendidos.
#  Respaldo en memoria
    IDS_RESPALDO_BASE=[1, 2, 3, 4, 5]
    def mas_vendidos_memoria(n:int= 5)-> list[int]:
        compras= Counter()
        todas= Counter()
        for item in est["inter"]:
            if isinstance(item, dict):
                pid= item.get("producto_id")
                tipo= item.get("tipo")
            else:
                pid= getattr(item, "producto_id",None)
                tipo= getattr(item, "tipo", None)
            if pid is None:
                continue
            todas[pid]+=1
            if tipo == 'compra':
                compras[pid]+=1
        fuentes= compras if compras else todas
        ranking= [pid for pid, _ in fuentes.most_common(n)]
        for pid in IDS_RESPALDO_BASE:
            if len(ranking) >= n:
                break
            if pid not in ranking:
                ranking.append(pid)
        return ranking[:n]

# retorno de la función app
    return app
    
# Etapa 7 
# limite


def crear_app_desde_entorno():
    """Lee la configuracion de variables de entorno (asi se configura en Docker, sin tocar el codigo)."""
    b = os.getenv("BACKEND", "local")
    backend = BackendHttp(os.environ["MODELO_URL"]) if b == "http" else BackendLocal()
    return crear_app(backend, os.environ["API_KEY"], int(os.getenv("LIMITE_POR_MINUTO", "100")))
