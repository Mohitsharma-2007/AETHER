import asyncio
import httpx
from core.api.server import app

async def test():
    async with httpx.AsyncClient(app=app, base_url='http://test') as client:
        # 1. Test search
        r = await client.post('/api/search', json={'task': 'FastAPI'})
        print('Search:', r.status_code, r.json())
        
        # 2. Test OS exec
        r2 = await client.post('/api/exec', json={'command': 'echo hello'})
        print('Exec:', r2.status_code, r2.json())

asyncio.run(test())
