#!/bin/bash
# Instalación rápida de Spideron

echo "🚀 Instalando Spideron..."

# 1. Crear venv
python3 -m venv .venv
source .venv/bin/activate

# 2. Instalar dependencias
pip install --upgrade pip
pip install -r requirements.txt

echo "✅ Instalación completada!"
echo ""
echo "Próximos pasos:"
echo "1. Verificar .env con credenciales de BD"
echo "2. Ejecutar: python scraper.py --help"
echo "3. Ejecutar: python scraper.py --genero hombre --max-pages 1 --csv test.csv --sin-db"
echo ""
