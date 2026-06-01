#!/usr/bin/env python3
"""
Spideron - H&M Web Scraper
Extrae productos de H&M Chile y los almacena en PostgreSQL o CSV.

Uso:
    python scraper.py                              # scraping completo a BD
    python scraper.py --genero hombre              # solo género hombre
    python scraper.py --csv productos.csv          # guardar en CSV
    python scraper.py --genero mujer --csv out.csv # mujer a CSV
    python scraper.py --sin-db --csv out.csv       # CSV sin BD
"""

import json
import logging
import os
import sys
import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Optional

import requests
from bs4 import BeautifulSoup

try:
    import pandas as pd
except ImportError:
    pd = None

try:
    import psycopg2
except ImportError:
    psycopg2 = None

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

# ── CONFIGURACIÓN ──────────────────────────────────────────────────────────────

# Cargar variables de entorno
if load_dotenv:
    load_dotenv()

BASE_URL = "https://cl.hm.com"
STORE_ID = 1

CATEGORIAS = {
    "hombre": [
        "jeans", "pantalones", "poleras", "camisas",
        "polerones", "basicos", "sweaters-y-cardigans",
        "chaquetas-y-abrigos", "shorts",
    ],
    "mujer": [
        "jeans", "pantalones", "poleras-y-tops", "blusas-y-camisas",
        "polerones", "basicos", "sweaters-y-cardigans",
        "chaquetas-y-abrigos", "vestidos", "faldas", "shorts",
    ],
}

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "es-CL,es;q=0.9",
}

# DB - desde variables de entorno
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_SSLMODE = os.getenv("DB_SSLMODE", "require")

DB_DSN = (
    f"postgresql://{DB_USER}:{DB_PASSWORD}"
    f"@{DB_HOST}:{DB_PORT}/{DB_NAME}?sslmode={DB_SSLMODE}&channel_binding=require"
)

# ── LOGGING ────────────────────────────────────────────────────────────────────

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s | %(levelname)s | %(message)s"
)
logger = logging.getLogger(__name__)

# ── MODELOS ────────────────────────────────────────────────────────────────────

@dataclass
class Producto:
    """Producto extraído de H&M."""
    store_id: int
    name: str
    price: float
    image_url: str
    product_link: str
    category: str
    size: str
    main_color: Optional[str] = None
    fit: Optional[str] = None
    style: Optional[str] = None
    in_stock: bool = True
    dedup_hash: str = ""
    garment_type: Optional[str] = None
    gender: str = ""
    attributes: dict = None
    created_at: str = None
    last_updated: str = None

    def __post_init__(self):
        if not self.dedup_hash:
            self.dedup_hash = self.product_link.split("/")[-2]
        if not self.attributes:
            self.attributes = {}
        now = datetime.now().isoformat()
        if not self.created_at:
            self.created_at = now
        if not self.last_updated:
            self.last_updated = now

    def to_db_row(self):
        """Tupla para INSERT en garments (solo datos brutos de scraping)."""
        return (
            self.store_id,
            self.name,
            self.price,
            self.image_url,
            self.product_link,
            self.category,
            self.size,
            None,  # main_color NULL
            self.fit or "",
            None,  # style NULL
            self.in_stock,
            self.dedup_hash,
            self.garment_type or "",
            self.gender,
            None,  # attributes NULL
            self.created_at,
            self.last_updated,
        )


# ── SCRAPING ───────────────────────────────────────────────────────────────────

def scrape_pagina(genero: str, categoria: str, page: int = 1) -> list[Producto]:
    """Extrae productos de una página de categoría."""
    params = {
        "category-1": genero,
        "category-2": categoria,
        "fuzzy": "0",
        "operator": "and",
        "facets": "category-1,category-2,fuzzy,operator",
        "sort": "score_desc",
        "page": str(page),
    }

    try:
        resp = requests.get(
            f"{BASE_URL}/{genero}/{categoria}",
            params=params,
            headers=HEADERS,
            timeout=20,
        )
        resp.raise_for_status()
        logger.debug(f"✓ HTTP {resp.status_code} - {genero}/{categoria} p{page}")
    except Exception as e:
        logger.error(f"Error descargando {genero}/{categoria} p{page}: {e}")
        return []

    soup = BeautifulSoup(resp.text, "html.parser")
    script = soup.find("script", {"id": "__NEXT_DATA__"})
    if not script:
        logger.debug(f"⚠ No __NEXT_DATA__ en {genero}/{categoria} p{page}")
        return []

    try:
        data = json.loads(script.string)
        logger.debug(f"✓ JSON parseado OK")
    except json.JSONDecodeError as e:
        logger.error(f"Error parseando JSON: {e}")
        return []

    # Estructura: props → pageProps → data → search → products → edges
    try:
        edges = (
            data.get("props", {})
            .get("pageProps", {})
            .get("data", {})
            .get("search", {})
            .get("products", {})
            .get("edges", [])
        )
        logger.debug(f"✓ Found {len(edges)} edges")
    except (KeyError, TypeError) as e:
        logger.warning(f"Error en estructura JSON {genero}/{categoria} p{page}: {e}")
        return []

    productos = []
    for edge in edges:
        try:
            p = _extraer_producto(edge, genero, categoria)
            if p:
                productos.append(p)
        except Exception as e:
            logger.debug(f"Error extrayendo producto: {e}")

    return productos


def _extraer_producto(edge: dict, genero: str, categoria: str) -> Optional[Producto]:
    """Extrae un producto del nodo JSON."""
    try:
        node = edge.get("node", {})
        offer = node.get("offers", {}).get("offers", [{}])[0]
        variants = node.get("isVariantOf", {}).get("skuVariants", {}).get("allVariantsByName", {})

        sku = node.get("sku", "")
        name = node.get("isVariantOf", {}).get("name", "")
        price = float(offer.get("price", 0))
        in_stock = "InStock" in offer.get("availability", "")
        image_url = (node.get("image", [{}])[0].get("url", "")) if node.get("image") else ""

        slug = node.get("slug", "")
        product_link = f"{BASE_URL}/{slug}/p"
        gender_extraido = slug.split("/")[0] if "/" in slug else genero

        sizes_raw = (
            variants.get("Talla Hombre", []) or
            variants.get("Talla Mujer", []) or
            variants.get("Talla Sportswear", []) or
            []
        )
        size = ", ".join(sizes_raw)

        garment_type = _clasificar_tipo(categoria)
        fit = _extraer_fit(name)

        return Producto(
            store_id=STORE_ID,
            name=name,
            price=price,
            image_url=image_url,
            product_link=product_link,
            category=categoria,
            size=size,
            fit=fit,
            in_stock=in_stock,
            dedup_hash=sku,
            garment_type=garment_type,
            gender=gender_extraido,
        )
    except Exception as e:
        logger.debug(f"Error en _extraer_producto: {e}")
        return None


def _clasificar_tipo(categoria: str) -> str:
    """Clasifica categoría en top/bottom/accesorios."""
    tops = {"poleras", "camisas", "polerones", "basicos", "sweaters-y-cardigans", "chaquetas-y-abrigos", "blusas-y-camisas", "vestidos"}
    bottoms = {"jeans", "pantalones", "faldas", "shorts"}
    
    if categoria in tops:
        return "top"
    elif categoria in bottoms:
        return "bottom"
    return "accesorios"


def _extraer_fit(nombre: str) -> Optional[str]:
    """Extrae fit del nombre del producto."""
    if not nombre:
        return None
    
    nombre_lower = nombre.lower()
    fit_mappings = {
        "super baggy": "baggy",
        "loose straight": "loose",
        "wide leg": "wide",
        "original straight": "straight",
        "muscle": "muscle",
        "boxy": "boxy",
        "oversized": "oversized",
        "bootcut": "bootcut",
        "tapered": "tapered",
        "loose": "loose",
        "baggy": "baggy",
        "straight": "straight",
        "relaxed": "relaxed",
        "regular": "regular",
        "slim": "slim",
        "skinny": "skinny",
        "wide": "wide",
        "cropped": "cropped",
        "tight": "tight",
        "boyfriend": "boyfriend",
        "mom": "mom",
        "flare": "flare",
        "comfort": "comfort",
        "fitted": "fitted",
    }
    
    for term in sorted(fit_mappings.keys(), key=len, reverse=True):
        if term in nombre_lower:
            return fit_mappings[term]
    
    return None


# ── BASE DE DATOS ──────────────────────────────────────────────────────────────

def conectar_db():
    """Abre conexión a PostgreSQL."""
    if not psycopg2:
        logger.error("❌ Instala psycopg2: pip install psycopg2-binary")
        sys.exit(1)
    try:
        conn = psycopg2.connect(DB_DSN)
        conn.autocommit = False
        logger.info("✅ Conectado a PostgreSQL")
        return conn
    except Exception as e:
        logger.error(f"❌ Error conectando a BD: {e}")
        sys.exit(1)


def crear_tabla_si_no_existe(conn):
    """Crea tabla garments si no existe."""
    sql = """
    CREATE TABLE IF NOT EXISTS garments (
        id SERIAL PRIMARY KEY,
        store_id INTEGER NOT NULL,
        name VARCHAR(500) NOT NULL,
        price DECIMAL(10, 2),
        image_url TEXT,
        product_link TEXT UNIQUE,
        category VARCHAR(100),
        size TEXT,
        main_color VARCHAR(50),
        fit VARCHAR(50),
        style VARCHAR(50),
        in_stock BOOLEAN DEFAULT TRUE,
        dedup_hash VARCHAR(100) UNIQUE,
        garment_type VARCHAR(50),
        gender VARCHAR(20),
        attributes JSONB,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    CREATE INDEX IF NOT EXISTS idx_dedup_hash ON garments(dedup_hash);
    CREATE INDEX IF NOT EXISTS idx_store_category ON garments(store_id, category);
    """
    try:
        with conn.cursor() as cur:
            cur.execute(sql)
        conn.commit()
        logger.info("✅ Tabla garments verificada")
    except Exception as e:
        logger.error(f"Error creando tabla: {e}")


def insertar_productos(conn, productos: list[Producto]) -> dict:
    """Inserta productos en garments (upsert por dedup_hash)."""
    if not productos:
        return {"total": 0, "insertados": 0, "actualizados": 0, "errores": 0}

    sql = """
    INSERT INTO garments (
        store_id, name, price, image_url, product_link,
        category, size, main_color, fit, style,
        in_stock, dedup_hash, garment_type, gender, attributes,
        created_at, last_updated
    ) VALUES %s
    ON CONFLICT (dedup_hash) DO UPDATE SET
        price = EXCLUDED.price,
        image_url = EXCLUDED.image_url,
        size = EXCLUDED.size,
        in_stock = EXCLUDED.in_stock,
        last_updated = NOW();
    """

    rows = [p.to_db_row() for p in productos]
    stats = {"total": len(productos), "insertados": 0, "actualizados": 0, "errores": 0}

    try:
        from psycopg2.extras import execute_values
        with conn.cursor() as cur:
            execute_values(cur, sql, rows)
        conn.commit()
        stats["insertados"] = len(productos)
        logger.info(f"✅ {len(productos)} productos insertados/actualizados")
    except Exception as e:
        conn.rollback()
        logger.error(f"❌ Error insertando productos: {e}")
        stats["errores"] = len(productos)

    return stats


def guardar_csv(productos: list[Producto], path: Path = None) -> Path:
    """Guarda productos en CSV."""
    if not pd:
        logger.error("❌ Instala pandas: pip install pandas")
        sys.exit(1)
    
    if path is None:
        path = Path("hm_productos.csv")
    
    rows = []
    for p in productos:
        row = {
            "store_id": p.store_id,
            "name": p.name,
            "price": p.price,
            "image_url": p.image_url,
            "product_link": p.product_link,
            "category": p.category,
            "size": p.size,
            "fit": p.fit,
            "in_stock": p.in_stock,
            "dedup_hash": p.dedup_hash,
            "garment_type": p.garment_type,
            "gender": p.gender,
            "created_at": p.created_at,
            "last_updated": p.last_updated,
        }
        rows.append(row)
    
    df = pd.DataFrame(rows)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, sep=";", index=False)
    logger.info(f"✅ CSV guardado: {path} ({len(df)} filas)")
    return path


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Spideron - H&M Scraper Chile")
    parser.add_argument("--genero", choices=["hombre", "mujer"], help="Scrappear solo un género")
    parser.add_argument("--categorias", nargs="+", help="Categorías específicas")
    parser.add_argument("--max-pages", type=int, default=5, help="Máx páginas por categoría")
    parser.add_argument("--csv", type=str, help="Guardar en CSV")
    parser.add_argument("--sin-db", action="store_true", help="No guardar en BD")
    args = parser.parse_args()

    # Validación
    if args.csv and args.sin_db:
        logger.info("✅ Modo: Extraer a CSV (sin BD)")
    elif args.csv:
        logger.info("✅ Modo: Extraer a CSV y guardar en BD")
    
    # Filtrar categorías
    categorias = CATEGORIAS.copy()
    if args.genero:
        categorias = {args.genero: categorias[args.genero]}
    if args.categorias:
        for g in categorias:
            categorias[g] = [c for c in categorias[g] if c in args.categorias]

    # Conexión DB
    conn = None
    if not args.sin_db:
        conn = conectar_db()
        crear_tabla_si_no_existe(conn)

    logger.info(f"🚀 Iniciando scraping...")
    logger.info(f"Géneros: {list(categorias.keys())}")

    total_stats = {"total": 0, "insertados": 0, "actualizados": 0, "errores": 0}
    todos_productos = []

    # Scraping
    for genero, cats in categorias.items():
        for categoria in cats:
            logger.info(f"\n📦 Scrapeando {genero} > {categoria}")
            cat_productos = []

            for page in range(1, args.max_pages + 1):
                logger.info(f"  Página {page}/{args.max_pages}...")
                prods = scrape_pagina(genero, categoria, page)

                if not prods:
                    logger.info(f"  No hay más productos")
                    break

                cat_productos.extend(prods)
                time.sleep(0.8)

            # Guardar en BD
            if cat_productos and conn:
                logger.info(f"  💾 Guardando {len(cat_productos)} en BD...")
                stats = insertar_productos(conn, cat_productos)
                for k, v in stats.items():
                    total_stats[k] += v
            
            # Acumular para CSV
            if args.csv:
                todos_productos.extend(cat_productos)

            logger.info(f"  ✅ {len(cat_productos)} productos en {categoria}")
            time.sleep(1.5)

    # Guardar CSV
    if args.csv and todos_productos:
        logger.info(f"\n💾 Guardando {len(todos_productos)} productos a CSV...")
        guardar_csv(todos_productos, Path(args.csv))

    # Resumen
    logger.info(f"\n{'='*60}")
    logger.info(f"RESUMEN:")
    logger.info(f"  Total procesados: {len(todos_productos) if args.csv else total_stats['total']}")
    if not args.sin_db:
        logger.info(f"  Insertados en BD: {total_stats['insertados']}")
        logger.info(f"  Errores: {total_stats['errores']}")
    if args.csv:
        logger.info(f"  Guardados en CSV: {args.csv}")
    logger.info(f"{'='*60}\n")

    if conn:
        conn.close()


if __name__ == "__main__":
    main()
