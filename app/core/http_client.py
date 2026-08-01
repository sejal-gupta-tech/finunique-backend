import httpx
from app.config import settings

class HTTPClient:
    client: httpx.AsyncClient | None = None

    @classmethod
    def start(cls):
        cls.client = httpx.AsyncClient(
            timeout=settings.REQUEST_TIMEOUT,
            headers={
                "Accept": "application/json",
                "Content-Type": "application/json"
            }
        )

    @classmethod
    async def stop(cls):
        if cls.client is not None:
            await cls.client.aclose()
            cls.client = None

    @classmethod
    def get_client(cls) -> httpx.AsyncClient:
        if cls.client is None:
            raise RuntimeError("HTTPClient is not initialized. Make sure to call start() in lifespan.")
        return cls.client
