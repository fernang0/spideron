# Spideron - Índice de Documentación

## 📁 Estructura

```
spideron/
├── scraper.py              # Script principal
├── requirements.txt        # Dependencias Python
├── .env                   # Variables de entorno (credenciales)
├── .gitignore             # Archivos ignorados en git
├── install.sh             # Script de instalación rápida
│
├── README.md              # Documentación completa (LEER PRIMERO)
├── EJEMPLOS.md            # Ejemplos de uso
├── CONFIG_AVANZADA.md     # Configuración avanzada
└── INDICE.md              # Este archivo
```

---

## 🚀 Inicio Rápido

1. **Instalar**
   ```bash
   chmod +x install.sh
   ./install.sh
   ```

2. **Verificar .env**
   ```bash
   cat .env
   ```

3. **Primer test**
   ```bash
   python scraper.py --genero hombre --categorias jeans --csv test.csv --sin-db --max-pages 1
   ```

4. **Ver resultado**
   ```bash
   head -5 test.csv
   ```

---

## 📚 Documentación

### [README.md](README.md) - Lectura Obligatoria
- Qué es Spideron
- Características
- Campos extraídos
- Instalación
- Uso básico y avanzado
- Troubleshooting

### [EJEMPLOS.md](EJEMPLOS.md) - Casos de Uso
- CSV sin BD
- Múltiples categorías
- BD + CSV
- Scraping completo
- Batch processing
- Performance tips

### [CONFIG_AVANZADA.md](CONFIG_AVANZADA.md) - Desarrollo
- Modificar delays
- Nuevas categorías
- Cambiar User-Agent
- Mapeo de fits
- Proxy support
- Docker
- Testing

---

## 📋 Archivos

### `scraper.py` (430 líneas)
Script principal con lógica de:
- Scraping HTTP
- Parsing JSON
- Extracción de datos
- Guardado en BD/CSV

### `requirements.txt`
Dependencias Python:
- `requests` - HTTP
- `beautifulsoup4` - HTML parsing
- `pandas` - CSV export
- `psycopg2-binary` - PostgreSQL
- `python-dotenv` - .env support

### `.env`
Variables de entorno:
- Credenciales PostgreSQL Neon
- NO subir a git
- Incluye connection string completo

### `install.sh`
Script bash para instalar:
- Crear venv
- pip install requirements
- Guía de próximos pasos

### `.gitignore`
Archivos ignorados:
- `.env` (credenciales)
- `*.csv` (datos)
- `__pycache__/` (compilados)
- `.venv/` (virtual env)
- `logs/` (archivos log)
- Y más...

---

## 🎯 Flujo de Trabajo

```
┌─────────────────────┐
│   Ejecutar Script   │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│ Descargar páginas   │ (requests + BeautifulSoup)
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│ Parsear JSON        │ (__NEXT_DATA__)
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│ Extraer productos   │ (name, price, fit, etc.)
└──────────┬──────────┘
           │
           ▼
┌──────────────────────────┐
│  ¿Guardar en BD?         │
│   ├─ SI → PostgreSQL     │
│   └─ NO → Solo CSV       │
└──────────┬───────────────┘
           │
           ▼
┌──────────────────────────┐
│  ¿Generar CSV?           │
│   ├─ SI → CSV export     │
│   └─ NO → Terminar       │
└──────────┬───────────────┘
           │
           ▼
┌─────────────────────┐
│     Completado ✅    │
└─────────────────────┘
```

---

## 🔧 Troubleshooting Rápido

| Error | Solución |
|-------|----------|
| `ModuleNotFoundError: pandas` | `pip install pandas` |
| `Error conectando BD` | Verificar `.env` |
| Cero productos | Ver logs DEBUG |
| Muy lento | Reducir `--max-pages` |

Ver [README.md#🐛-troubleshooting](README.md#-troubleshooting) para más.

---

## 💡 Tips Pro

- **Test rápido**: `--genero hombre --max-pages 1 --sin-db`
- **Exportar todo**: `--csv dump.csv --sin-db`
- **Ver logs**: `python scraper.py 2>&1 | tee logfile.log`
- **Cron diario**: Agregar a crontab con `--csv backups/daily_$(date +%Y%m%d).csv`

---

## 📞 Preguntas Frecuentes

**¿Por qué `attributes` es NULL?**  
Porque el scraper solo extrae datos brutos. El enriquecimiento es un paso posterior.

**¿Cómo actualizo precios?**  
Ejecuta el scraper nuevamente. Deduplicación automática por `dedup_hash`.

**¿Puedo agregar más tiendas?**  
Sí, duplicar lógica para otros dominos (h&m.com, etc.) y agregar `store_id` diferente.

**¿Es legal scrapear H&M?**  
Verificar términos de servicio. Usar delays prudentes.

---

## 🎓 Estructura de Datos

```python
@dataclass
class Producto:
    store_id: int          # 1 para H&M Chile
    name: str              # "Baggy Jeans"
    price: float           # 28042.0
    image_url: str         # URL imagen
    product_link: str      # URL producto
    category: str          # "jeans"
    size: str              # "28/32, 30/32, ..."
    fit: Optional[str]     # "baggy"
    in_stock: bool         # True/False
    dedup_hash: str        # SKU (61886)
    garment_type: str      # "bottom"
    gender: str            # "hombre"/"mujer"
    created_at: str        # ISO datetime
    last_updated: str      # ISO datetime
```

---

## 🚀 Próximos Pasos

1. ✅ Leer [README.md](README.md)
2. ✅ Ejecutar instalación
3. ✅ Probar con `--genero hombre --max-pages 1 --csv test.csv --sin-db`
4. ✅ Revisar [EJEMPLOS.md](EJEMPLOS.md) para casos de uso
5. ✅ Opcional: [CONFIG_AVANZADA.md](CONFIG_AVANZADA.md) para personalización

---

## 📊 Stats

- **Líneas de código**: ~430 (scraper.py)
- **Dependencias**: 5
- **Categorías soportadas**: 20+
- **Campos extraídos**: 14
- **Fits mapeados**: 20+

---

**v1.0** | Spideron | Mayo 2026 | Dressed.cl
