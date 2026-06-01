# Spideron - H&M Web Scraper

**Extrae productos de H&M Chile** y los almacena en PostgreSQL o CSV.  
Datos brutos listos para enriquecimiento con visión por computadora.

---

## 🎯 Características

✅ **Scraping escalable**: Múltiples géneros y categorías  
✅ **Datos limpios**: Solo extracción, sin enriquecimiento  
✅ **Dos modos de salida**:
  - PostgreSQL (con deduplicación automática)
  - CSV (semicolon-separated)  

✅ **Extracción inteligente**:
  - **Fit**: extraído del nombre del producto (16+ mapeos H&M)
  - **Gender**: extraído de la URL del producto
  - **Tipo de prenda**: clasificación automática (top/bottom/accesorios)

✅ **Manejo de errores**: Reintentos automáticos, logging detallado

---

## 📋 Campos Extraídos

| Campo | Descripción | Tipo |
|-------|-------------|------|
| `store_id` | ID de tienda (siempre 1 para H&M) | int |
| `name` | Nombre del producto | string |
| `price` | Precio en CLP | float |
| `image_url` | URL de imagen | string |
| `product_link` | URL del producto en H&M | string |
| `category` | jeans, camisas, poleras, etc. | string |
| `size` | Tallas disponibles | string |
| `fit` | baggy, slim, loose, etc. | string |
| `in_stock` | Disponibilidad | boolean |
| `dedup_hash` | SKU único | string |
| `garment_type` | top, bottom, accesorios | string |
| `gender` | hombre, mujer | string |
| `created_at` | Timestamp de creación | datetime |
| `last_updated` | Último update | datetime |

---

## 🚀 Instalación

### 1. Clonar repo
```bash
cd ~/dressed
# Ya está en: spideron/
```

### 2. Crear entorno virtual
```bash
python3 -m venv .venv
source .venv/bin/activate  # Linux/Mac
# o: .venv\Scripts\activate  # Windows
```

### 3. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno
```bash
# .env ya incluido con credenciales de Neon
# (Actualiza si cambia la BD)
```

---

## 💻 Uso

### Scraping completo a BD
```bash
python scraper.py
```
Extrae **todos** los géneros y categorías → guarda en PostgreSQL.

### Solo un género
```bash
python scraper.py --genero hombre
python scraper.py --genero mujer
```

### Solo categorías específicas
```bash
python scraper.py --categorias jeans pantalones poleras
```

### Guardar en CSV
```bash
# CSV + BD
python scraper.py --csv productos.csv

# Solo CSV (sin BD)
python scraper.py --csv productos.csv --sin-db

# Género específico a CSV
python scraper.py --genero mujer --csv mujer.csv --sin-db
```

### Limitar páginas
```bash
python scraper.py --max-pages 2  # 2 páginas por categoría (default: 5)
```

### Ejemplos completos
```bash
# Hombres jeans, 1 página, CSV
python scraper.py --genero hombre --categorias jeans --max-pages 1 --csv jeans_hombre.csv --sin-db

# Mujeres poleras y camisas, 3 páginas, a BD
python scraper.py --genero mujer --categorias poleras-y-tops blusas-y-camisas --max-pages 3

# Todo a CSV sin BD
python scraper.py --csv dump_completo.csv --sin-db
```

---

## 📊 Formato CSV

Campos en orden:

```csv
store_id;name;price;image_url;product_link;category;size;fit;in_stock;dedup_hash;garment_type;gender;created_at;last_updated
1;Baggy Jeans;28042.0;https://...jpg;https://cl.hm.com/.../p;jeans;28/32, 30/32;baggy;True;61886;bottom;hombre;2026-05-31T23:22:45.168487;2026-05-31T23:22:45.168487
```

---

## 🗄️ PostgreSQL Schema

```sql
CREATE TABLE garments (
    id SERIAL PRIMARY KEY,
    store_id INTEGER,
    name VARCHAR(500),
    price DECIMAL(10, 2),
    image_url TEXT,
    product_link TEXT UNIQUE,
    category VARCHAR(100),
    size TEXT,
    main_color VARCHAR(50),           -- NULL (para enriquecimiento)
    fit VARCHAR(50),
    style VARCHAR(50),                 -- NULL (para enriquecimiento)
    in_stock BOOLEAN,
    dedup_hash VARCHAR(100) UNIQUE,
    garment_type VARCHAR(50),
    gender VARCHAR(20),
    attributes JSONB,                 -- NULL (para enriquecimiento)
    created_at TIMESTAMP,
    last_updated TIMESTAMP
);
```

**Índices**:
- `idx_dedup_hash` - deduplicación rápida
- `idx_store_category` - búsquedas por tienda/categoría

---

## 🔄 Categorías Disponibles

### Hombre
```
jeans, pantalones, poleras, camisas,
polerones, basicos, sweaters-y-cardigans,
chaquetas-y-abrigos, shorts
```

### Mujer
```
jeans, pantalones, poleras-y-tops, blusas-y-camisas,
polerones, basicos, sweaters-y-cardigans,
chaquetas-y-abrigos, vestidos, faldas, shorts
```

---

## 🎯 Mapeo de Fits

El script mapea 20+ términos de H&M a fits normalizados:

| H&M Original | Fits Normalizados |
|---|---|
| Super Baggy, Baggy | `baggy` |
| Loose Straight, Loose | `loose` |
| Straight | `straight` |
| Relaxed | `relaxed` |
| Regular | `regular` |
| Slim | `slim` |
| Skinny | `skinny` |
| Oversized, Boxy | `oversized` |
| Fitted, Tight | `fitted` |
| Y más... | ... |

---

## 📝 Logging

### Niveles
- **DEBUG**: HTTP requests, JSON parsing, detalles
- **INFO**: Progreso, resumen
- **ERROR**: Fallos críticos

### Ejemplo de salida
```
2026-05-31 23:22:45,100 | INFO | 🚀 Iniciando scraping...
2026-05-31 23:22:45,100 | INFO | Géneros: ['hombre']
2026-05-31 23:22:45,101 | INFO | 📦 Scrapeando hombre > jeans
2026-05-31 23:22:45,101 | INFO |   Página 1/1...
2026-05-31 23:22:45,202 | DEBUG | ✓ HTTP 200 - hombre/jeans p1
2026-05-31 23:22:45,203 | DEBUG | ✓ JSON parseado OK
2026-05-31 23:22:45,203 | DEBUG | ✓ Found 36 edges
2026-05-31 23:22:46,100 | INFO |   ✅ 36 productos en jeans
2026-05-31 23:22:48,150 | INFO | CSV guardado: productos.csv (36 filas)
============================================================
RESUMEN:
  Total procesados: 36
  Guardados en CSV: productos.csv
============================================================
```

---

## 🔐 Seguridad

⚠️ **Archivo `.env` contiene credenciales**
- NO subir a git
- Agregar a `.gitignore`
- Usar variables de entorno en producción

---

## 🐛 Troubleshooting

### "ModuleNotFoundError: No module named 'pandas'"
```bash
pip install pandas
```

### "Error conectando a BD"
Verificar `.env`:
- `DB_HOST` correcto
- `DB_PASSWORD` con caracteres especiales escapados
- Conexión de red activa

### Cero productos extraídos
- Verificar si H&M cambió estructura JSON
- Ver logs DEBUG para detalles
- Revisar `debug_{genero}_{categoria}_{page}.json`

---

## 📞 Soporte

Contactar con el equipo de desarrolladores de Dressed.

---

## 📜 Licencia

Uso interno - Dressed.cl

---

**v1.0** | Spideron | Scraper H&M Chile | Mayo 2026
# spideron
