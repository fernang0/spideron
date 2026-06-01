# Ejemplos de Uso - Spideron

## Básico - CSV sin BD

Extraer hombres jeans a CSV sin guardar en BD:
```bash
python scraper.py --genero hombre --categorias jeans --csv jeans_hombre.csv --sin-db --max-pages 1
```

**Output**: `jeans_hombre.csv` con 36 productos

---

## Múltiples Categorías - CSV

Extraer mujeres (poleras y camisas) a CSV:
```bash
python scraper.py --genero mujer --categorias poleras-y-tops blusas-y-camisas --csv mujer_top.csv --sin-db --max-pages 2
```

**Output**: `mujer_top.csv` con ~72 productos (36 por categoría x 2 páginas)

---

## BD + CSV

Guardar hombres pantalones en BD Y CSV:
```bash
python scraper.py --genero hombre --categorias pantalones --csv pantalones_hombre.csv --max-pages 1
```

**Output**:
- PostgreSQL: `garments` tabla con nuevos registros
- CSV: `pantalones_hombre.csv`

---

## Scraping Completo

Extraer TODO (todos géneros, todas categorías):
```bash
python scraper.py --max-pages 3
```

**Duration**: ~30-45 minutos  
**Approx. productos**: 1500-2000 (200-300 por categoría)

---

## Exportar Todo a CSV

Extraer TODO a CSV sin guardar en BD:
```bash
python scraper.py --csv dump_completo.csv --sin-db --max-pages 2
```

**Output**: 1 archivo CSV con todos los productos

---

## Solo Jeans (Ambos Géneros)

```bash
python scraper.py --categorias jeans --csv jeans_todos.csv --sin-db --max-pages 1
```

Extrae:
- hombre/jeans
- mujer/jeans

---

## Batch - Múltiples Extracciones

### Script `batch.sh`
```bash
#!/bin/bash
echo "Extrayendo hombres..."
python scraper.py --genero hombre --csv hombre.csv --sin-db --max-pages 2

echo "Extrayendo mujeres..."
python scraper.py --genero mujer --csv mujer.csv --sin-db --max-pages 2

echo "✅ Listo!"
```

Ejecutar:
```bash
chmod +x batch.sh
./batch.sh
```

---

## Con Base de Datos

### Crear tabla
```bash
python scraper.py --max-pages 0  # Solo crea tabla
```

### Cargar datos
```bash
python scraper.py --genero hombre --categorias jeans --max-pages 1
```

### Verificar en BD
```bash
psql -h ep-odd-mouse-anaer86n-pooler.c-6.us-east-1.aws.neon.tech \
     -U neondb_owner \
     -d neondb \
     -c "SELECT COUNT(*) FROM garments WHERE gender='hombre' AND category='jeans';"
```

---

## Actualizar Precios

Ejecutar nuevamente para actualizar precios/stock de productos existentes:
```bash
python scraper.py --genero hombre --categorias jeans
```

(Deduplicación automática por `dedup_hash`)

---

## Debug - Ver JSON Crudo

Si hay error, verás archivo `debug_{genero}_{categoria}_{page}.json`:
```bash
cat debug_hombre_jeans_1.json | jq .
```

---

## Performance Tips

1. **Reducir `--max-pages`** para pruebas rápidas:
   ```bash
   python scraper.py --genero hombre --max-pages 1
   ```

2. **Categorías específicas** en vez de todas:
   ```bash
   python scraper.py --categorias jeans pantalones
   ```

3. **CSV sin BD es más rápido**:
   ```bash
   python scraper.py --csv out.csv --sin-db
   ```

4. **Ajustar delays** en código si necesita ir más rápido (cambiar `time.sleep()`)

---

## Monitoreo

### Ver logs en tiempo real
```bash
python scraper.py | tee scraping_$(date +%s).log
```

### Guardar logs
```bash
python scraper.py > logs/scraping_2026-05-31.log 2>&1
```

---

## Integración Continua

### Ejecutar diariamente (cron)
```bash
# .env debe tener credenciales configuradas
0 2 * * * cd /home/fernag0/dressed/spideron && ./.venv/bin/python scraper.py --csv backups/daily_$(date +\%Y\%m\%d).csv --sin-db
```

---
