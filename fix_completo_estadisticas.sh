#!/bin/bash

# Script completo para arreglar estadísticas atoradas + agregar geolocalización
# Ejecutar: bash fix_completo_estadisticas.sh

set -e

echo "============================================================"
echo "🔧 FIX COMPLETO: Estadísticas + Geolocalización"
echo "============================================================"
echo ""

# Colores
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

print_success() { echo -e "${GREEN}✅ $1${NC}"; }
print_error() { echo -e "${RED}❌ $1${NC}"; }
print_info() { echo -e "${BLUE}ℹ️  $1${NC}"; }
print_warning() { echo -e "${YELLOW}⚠️  $1${NC}"; }

# 1. Verificar archivos
print_info "Verificando archivos necesarios..."
if [ ! -f "app.py" ]; then
    print_error "app.py no encontrado"
    exit 1
fi
print_success "Archivos encontrados"
echo ""

# 2. Backup
print_info "Creando backup de la base de datos..."
if [ -f "ofertas.db" ]; then
    BACKUP_FILE="ofertas_backup_$(date +%Y%m%d_%H%M%S).db"
    cp ofertas.db "$BACKUP_FILE"
    print_success "Backup: $BACKUP_FILE"
else
    print_warning "No se encontró ofertas.db"
fi
echo ""

# 3. Ejecutar diagnóstico
print_info "Ejecutando diagnóstico..."
if [ -f "diagnostico_estadisticas.py" ]; then
    python3 diagnostico_estadisticas.py
    echo ""
    read -p "¿Continuar con el fix? (s/n): " continuar
    if [ "$continuar" != "s" ]; then
        print_warning "Operación cancelada"
        exit 0
    fi
fi
echo ""

# 4. Migración de geolocalización
print_info "Aplicando migración de geolocalización..."
if [ -f "migrar_geolocalizacion.py" ]; then
    python3 migrar_geolocalizacion.py
    if [ $? -eq 0 ]; then
        print_success "Migración completada"
    else
        print_error "Error en migración"
        exit 1
    fi
else
    print_warning "migrar_geolocalizacion.py no encontrado, saltando..."
fi
echo ""

# 5. Verificar si reiniciar la app
print_info "Detectando método de ejecución..."
REINICIADO=false

# Opción 1: systemd
if systemctl list-units --type=service --all 2>/dev/null | grep -q "zuppon"; then
    print_info "Detectado: systemd"
    sudo systemctl restart zuppon
    sleep 3
    if systemctl is-active --quiet zuppon 2>/dev/null; then
        print_success "Aplicación reiniciada (systemd)"
        REINICIADO=true
    else
        print_error "Error al reiniciar"
        sudo systemctl status zuppon
    fi
fi

# Opción 2: supervisor
if command -v supervisorctl &> /dev/null && supervisorctl status 2>/dev/null | grep -q "zuppon"; then
    print_info "Detectado: supervisor"
    sudo supervisorctl restart zuppon
    sleep 3
    if supervisorctl status zuppon 2>/dev/null | grep -q "RUNNING"; then
        print_success "Aplicación reiniciada (supervisor)"
        REINICIADO=true
    fi
fi

# Opción 3: manual
if [ "$REINICIADO" = false ]; then
    print_warning "No se detectó systemd ni supervisor"
    PID=$(pgrep -f "python.*app.py" 2>/dev/null)
    if [ ! -z "$PID" ]; then
        print_info "Proceso encontrado: PID $PID"
        echo "Para reiniciar manualmente:"
        echo "  kill $PID"
        echo "  nohup python3 app.py > app.log 2>&1 &"
    else
        print_warning "No se encontró proceso de Python"
        echo "Inicia la aplicación:"
        echo "  python3 app.py"
    fi
fi

echo ""
echo "============================================================"
print_success "FIX COMPLETADO"
echo "============================================================"
echo ""
print_info "Próximos pasos para verificar:"
echo ""
echo "1. Ve a tu sitio web"
echo "2. Navega por varias ofertas"
echo "3. Espera 5 minutos"
echo "4. Ve a /panel/estadisticas"
echo "5. Deberías ver:"
echo "   • Fecha de HOY en el gráfico de visitas"
echo "   • Número de usuarios aumentado"
echo "   • Datos en gráficos de países/regiones"
echo ""
print_info "Para verificar en la base de datos:"
echo "sqlite3 ofertas.db \"SELECT fecha, COUNT(*) FROM visitas GROUP BY fecha ORDER BY fecha DESC LIMIT 5;\""
echo ""
echo "============================================================"
