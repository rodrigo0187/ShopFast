from locust import HttpUser, between, task
import random

class ShopFastUser(HttpUser):
    wait_time= between(0.2, 1.0)

    def on_start(self):
        self.client.verify= False
        self.headers={
            "X-API-Key": "clave-de-prueba",
            "Content-Type": "application/json",
        }

    @task(5)
    def recomnedacion_usuario(self):
        usuario_id= random.randint(1,50)
        with self.client.get(
            f"/v1/recomendaciones/{usuario_id}?n=10",
            headers=self.headers,
            name="/v1/recomendaciones/[id]",
            catch_response=True,
        )as resp:
            if resp.status_code==429:
                resp.failure("Rate limit (429) alcanzado")
            elif resp.status_code!=200:
                resp.failure(f"Http inesperado: {resp.status_code}")
            elif resp.elapsed.total_seconds() *1000 > 500:
                resp.failure(f"Latencia > 500 ms({resp.elapsed.total_seconds()*1000:.1f}ms)")
            else:
                resp.success()

    @task(2)
    def productos_similares(self):
        producto_id= random.randint(1,20)
        with self.client.get(
            f"/v1/productos/{producto_id}/similares",
            headers=self.headers,
            name=f"/v1/productos/[id]/similares",
            catch_response=True,
        ) as resp:
            if resp.status_code not in (200,404,429):
                resp.failure(f"HTTP inesperado: {resp.status_code}")
            elif resp.status_code==429:
                resp.failure(f"Rate limite (429) alcanzado")

    @task(1)
    def registrar_interaccion(self):
        payload={
            "usuario_id": random.randint(1,50),
            "producto_id": random.randint(1,20),
            "tipo": random.choice([
                "vista","clic","compra"
            ]),
        }
        with self.client.post(
            "/v1/interacciones",
            json=payload,
            headers=self.headers,
            name="/v1/interacciones",
            catch_response=True
        )as resp:
            if resp.status_code == 429:
                resp.failure("Rate limit (429) alcanzado")
            elif resp.status_code !=201:
                resp.failure(f"HTTP inesperado {resp.status_code}")
