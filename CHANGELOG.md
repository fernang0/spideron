# Changelog - Spideron

## v1.0 - 2026-05-31

### ✨ Características
- ✅ Scraping de productos H&M Chile
- ✅ Extracción de campos: name, price, image, fit, gender, categoria, talla, etc.
- ✅ Dos modos de salida: PostgreSQL + CSV
- ✅ Deduplicación automática por SKU
- ✅ Mapeo de 20+ fits H&M
- ✅ Clasificación automática (top/bottom/accesorios)
- ✅ Logging detallado (DEBUG/INFO/ERROR)
- ✅ Manejo de errores y reintentos
- ✅ Soporte múltiples géneros y categorías

### 🔧 Improvements
- Limpieza de código vs versión anterior
- Remover hardcoded data (style, main_color, attributes)
- Solo datos brutos de scraping
- Mejor separación de responsabilidades
- Documentación completa

### 📦 Dependencias
- requests >= 2.31
- beautifulsoup4 >= 4.12
- pandas >= 2.0
- psycopg2-binary >= 2.9
- python-dotenv >= 1.0
- lxml >= 4.9

### 🗄️ Base de Datos
- Schema con 18 campos
- Deduplicación por `dedup_hash`
- Índices para performance
- Timestamps automáticos (created_at, last_updated)

### 📊 Campos Extraídos
- store_id (1 = H&M)
- name
- price
- image_url
- product_link
- category (jeans, camisas, etc.)
- size (e.g., "28/32, 30/32")
- fit (baggy, slim, loose, etc.)
- in_stock
- dedup_hash (SKU)
- garment_type (top, bottom, accesorios)
- gender (hombre, mujer)
- created_at
- last_updated

### 📁 Archivos Incluidos
- scraper.py (430 líneas)
- requirements.txt
- .env (con credenciales Neon)
- .gitignore
- install.sh
- README.md (documentación completa)
- EJEMPLOS.md (casos de uso)
- CONFIG_AVANZADA.md (desarrollo)
- INDICE.md (esta carpeta)
- CHANGELOG.md

### 🎯 Casos de Uso Soportados
- Scraping completo a BD
- Scraping completo a CSV
- Solo un género
- Categorías específicas
- Limitar páginas
- CSV sin BD
- Actualizaciones de precios

### 🚀 Comandos Ejemplo
```bash
# CSV solo
python scraper.py --genero hombre --csv test.csv --sin-db

# BD + CSV
python scraper.py --genero mujer --categorias jeans --csv jeans_mujer.csv

# Todo
python scraper.py --max-pages 3
```

### 🐛 Bugs Corregidos
- Estructura JSON incorrecta (props → pageProps → data → search → products → edges)
- Módulos opcionales sin import guard
- Datos de enriquecimiento en tabla de scraping
- Falta de timestamps en Producto

### ⚙️ Configuración
- PostgreSQL Neon (variable .env)
- Delays ajustables entre páginas
- Fit mappings personalizables
- User-Agent configurable

### 📝 Documentación
- README completo con instalación y uso
- EJEMPLOS con 10+ casos prácticos
- CONFIG_AVANZADA para desarrollo
- Este CHANGELOG

### ✅ Testing
- Extracción de productos verificada
- CSV format validado
- DB inserts probados
- Deduplicación verificada

### 🔐 Seguridad
- .env no incluido en git
- Credenciales en variables de entorno
- SSL/TLS para PostgreSQL

### 📈 Performance
- Pausa de 0.8s entre páginas
- Pausa de 1.5s entre categorías
- Concurrent processing posible
- CSV export con pandas (optimizado)

### 🎓 Próximos Pasos Recomendados
1. Instalar con `./install.sh`
2. Verificar .env
3. Test con `--genero hombre --max-pages 1 --csv test.csv --sin-db`
4. Producción: agregar a cron/scheduler
5. Opcional: agregar webhook notifications

---

## v0.9 (versión anterior)

- Scraping básico funcionando
- Estructura JSON necesitaba corrección
- Datos con enriquecimiento innecesario

---

## Roadmap Futuro

- [ ] Soporte múltiples tiendas
- [ ] API GraphQL en lugar de HTML parsing
- [ ] Caché de requests
- [ ] Proxy rotation
- [ ] Webhook notifications (Slack/Discord)
- [ ] Dashboard de monitoreo
- [ ] Machine learning para detección de cambios
- [ ] Sincronización con Shopify

---

**Mantenido por**: Equipo Developed  
**Última actualización**: 2026-05-31
