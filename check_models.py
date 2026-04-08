import httpx, os, json
from dotenv import load_dotenv
from pathlib import Path
load_dotenv(Path('.env'))
key = os.environ.get('OPENROUTER_API_KEY','')
r = httpx.get('https://openrouter.ai/api/v1/models', headers={'Authorization': f'Bearer {key}'})
models = r.json().get('data', [])
free = [m for m in models if ':free' in m.get('id','')]
for m in free[:25]:
    print(f"{m['id']:60s} ctx:{m.get('context_length',0):>7}")
print(f'Total free: {len(free)}')
