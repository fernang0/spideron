# Configuración Avanzada - Spideron

## Modificar Delays

En `scraper.py`, ajusta:

```python
time.sleep(0.8)   # Pausa entre páginas (línea ~510)
time.sleep(1.5)   # Pausa entre categorías (línea ~530)
```

Reducir = scraping más rápido pero más riesgo de bloqueo.  
Aumentar = más seguro pero más lento.

---

## Agregar Nuevas Categorías

En `scraper.py`, agregar a `CATEGORIAS`:

```python
CATEGORIAS = {
    "hombre": [
        "jeans", "pantalones",
        "mi-nueva-categoria",  # ← Aquí
    ],
    ...
}
```

---

## Cambiar User-Agent

Si H&M bloquea requests, cambiar User-Agent en `HEADERS`:

```python
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)...",
    ...
}
```

---

## Modificar Mapeo de Fits

En función `_extraer_fit()`:

```python
fit_mappings = {
    "mi-nuevo-fit": "fit-normalizado",
    ...
}
```

---

## Cambiar Campos del CSV

En función `guardar_csv()`, modificar `row` dict:

```python
row = {
    "store_id": p.store_id,
    "campo_nuevo": p.alguna_propiedad,
    ...
}
```

---

## Logging Personalizado

Cambiar nivel en `scraper.py`:

```python
logging.basicConfig(
    level=logging.INFO,  # DEBUG, INFO, WARNING, ERROR
    ...
)
```

---

## Variables de Entorno

Agregar nuevas a `.env`:

```
DB_HOST=...
CUSTOM_VAR=valor
```

Acceder en código:

```python
import os
custom_val = os.getenv("CUSTOM_VAR")
```

---

## Filtrado Avanzado por CLI

Agregar a `argparse` en `main()`:

```python
parser.add_argument("--min-price", type=float, help="Precio mínimo")
parser.add_argument("--max-price", type=float, help="Precio máximo")
```

Luego filtrar en `_extraer_producto()`.

---

## Usar Proxy

En `scrape_pagina()`:

```python
proxies = {
    "http": "http://proxy.ejemplo.com:8080",
    "https": "https://proxy.ejemplo.com:8080",
}
resp = requests.get(..., proxies=proxies)
```

---

## Retry con Exponential Backoff

Reemplazar `try/except` en `scrape_pagina()`:

```python
import time
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

session = requests.Session()
retry = Retry(total=3, backoff_factor=0.3)
adapter = HTTPAdapter(max_retries=retry)
session.mount('https://', adapter)
resp = session.get(...)
```

---

## Caché de Requests

Usar `requests-cache`:

```bash
pip install requests-cache
```

```python
import requests_cache
session = requests_cache.CachedSession(
    'cache', 
    expire_after=86400  # 24 horas
)
```

---

## Webhook Notifications

Agregar al final de `main()`:

```python
import requests

webhook_url = os.getenv("WEBHOOK_URL")
if webhook_url:
    requests.post(webhook_url, json={
        "total": len(todos_productos),
        "status": "completado"
    })
```

---

## Integración Slack

```bash
pip install slack-sdk
```

```python
from slack_sdk import WebClient

client = WebClient(token=os.getenv("SLACK_BOT_TOKEN"))
client.chat_postMessage(
    channel="#scraping",
    text=f"✅ Scraping completado: {len(productos)} productos"
)
```

---

## Docker

Crear `Dockerfile`:

```dockerfile
FROM python:3.10-slim
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
CMD ["python", "scraper.py"]
```

Build:
```bash
docker build -t spideron .
docker run --env-file .env spideron
```

---

## Performance Profiling

Medir tiempo de ejecución:

```bash
time python scraper.py --genero hombre --max-pages 1
```

---

## Testing

Crear `test_scraper.py`:

```python
import unittest
from scraper import _extraer_fit, _clasificar_tipo

class TestScraper(unittest.TestCase):
    def test_fit_extraction(self):
        self.assertEqual(_extraer_fit("Baggy Jeans"), "baggy")
    
    def test_type_classification(self):
        self.assertEqual(_clasificar_tipo("jeans"), "bottom")

if __name__ == '__main__':
    unittest.main()
```

---
