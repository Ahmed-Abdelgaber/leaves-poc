import httpx

class OperateClient:
    def __init__(self, base_url: str = "http://localhost:8080"):
        self._base = base_url.rstrip("/")
        self._client = httpx.AsyncClient(base_url=self._base, timeout=15.0)

    async def login_cookie(self, username: str = "demo", password: str = "demo") -> None:
        # Self-managed dev convenience per docs (stores cookie in session)
        r = await self._client.post("/api/login", params={"username": username, "password": password})
        r.raise_for_status()

    async def get_process_instance(self, key: str | int) -> dict:
        r = await self._client.get(f"/v1/process-instances/{key}")
        r.raise_for_status()
        return r.json()

    async def get_statistics(self, key: str | int) -> list[dict]:
        r = await self._client.get(f"/v1/process-instances/{key}/statistics")
        r.raise_for_status()
        return r.json()

    async def search_variables(self, key: str | int) -> dict:
        # Minimal: all variables for the instance
        body = {"filter": {"processInstanceKey": int(key)}}
        r = await self._client.post("/v1/variables/search", json=body)
        r.raise_for_status()
        return r.json()

    async def close(self):
        await self._client.aclose()
