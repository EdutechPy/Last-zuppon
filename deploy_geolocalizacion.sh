#!/bin/bash

# Script para desplegar la funcionalidad de geolocalización en el VPS
# Uso: bash deploy_geolocalizacion.sh

set -e  # Salir si hay algún error

echo "============================================================"
echo "🌍 DESPLIEGUE: Sistema de Geolocalización de Usuarios"
echo "============================================================"
echo ""

# Colores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Función para imprimir con color
print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

# 1. Verificar que estamos en el directorio correcto
print_info "Verificando directorio..."
if [ ! -f "app.py" ]; then
    print_error "No se encuentra app.py en este directorio"
    echo "Por favor ejecuta este script desde el directorio de la aplicación"
    exit 1
fi
print_success "Directorio correcto"
echo ""

# 2. Hacer backup de la base de datos
print_info "Creando backup de la base de datos..."
if [ -f "ofertas.db" ]; then
    BACKUP_FILE="ofertas_backup_$(date +%Y%m%d_%H%M%S).db"
    cp ofertas.db "$BACKUP_FILE"
    print_success "Backup creado: $BACKUP_FILE"
else
    print_warning "No se encontró ofertas.db, se creará una nueva"
fi
echo ""

# 3. Ejecutar migración de base de datos
print_info "Ejecutando migración de base de datos..."
if [ -f "migrar_geolocalizacion.py" ]; then
    python3 migrar_geolocalizacion.py
    if [ $? -eq 0 ]; then
        print_success "Migración completada exitosamente"
    else
        print_error "Error en la migración"
        exit 1
    fi
else
    print_error "No se encuentra migrar_geolocalizacion.py"
    exit 1
fi
echo ""

# 4. Verificar que las columnas se agregaron
print_info "Verificando estructura de la base de datos..."
COLUMNAS=$(sqlite3 ofertas.db "PRAGMA table_info(visitas);" | grep -E "(region|pais|pais_codigo|latitud|longitud)" | wc -l)
if [ "$COLUMNAS" -ge 5 ]; then
    print_success "Todas las columnas de geolocalización existen"
else
    print_error "Faltan columnas de geolocalización ($COLUMNAS/5 encontradas)"
    exit 1
fi
echo ""

# 5. Verificar que los archivos necesarios existen
print_info "Verificando archivos necesarios..."
ARCHIVOS=("app.py" "templates/estadisticas_admin.html")
for archivo in "${ARCHIVOS[@]}"; do
    if [ -f "$archivo" ]; then
        print_success "$archivo existe"
    else
        print_error "$archivo no encontrado"
        exit 1
    fi
done
echo ""

# 6. Detectar método de ejecución y reiniciar
print_info "Detectando método de ejecución de la aplicación..."
echo ""

REINICIADO=false

# Opción 1: systemd
if systemctl list-units --type=service --all | grep -q "zuppon"; then
    print_info "Detectado servicio systemd"
    sudo systemctl restart zuppon
    sleep 2
    if systemctl is-active --quiet zuppon; then
        print_success "Servicio reiniciado correctamente (systemd)"
        REINICIADO=true
    else
        print_error "Error al reiniciar el servicio"
        sudo systemctl status zuppon
    fi
fi

# Opción 2: supervisor
if command -v supervisorctl &> /dev/null && supervisorctl status | grep -q "zuppon"; then
    print_info "Detectado supervisord"
    sudo supervisorctl restart zuppon
    sleep 2
    if supervisorctl status zuppon | grep -q "RUNNING"; then
        print_success "Servicio reiniciado correctamente (supervisor)"
        REINICIADO=true
    else
        print_error "Error al reiniciar el servicio"
        supervisorctl status zuppon
    fi
fi

# Opción 3: proceso manual
if [ "$REINICIADO" = false ]; then
    print_warning "No se detectó systemd ni supervisor"
    print_info "Buscando procesos Python ejecutando app.py..."
    
    PID=$(pgrep -f "python.*app.py")
    if [ ! -z "$PID" ]; then
        print_info "Encontrado proceso con PID: $PID"
        echo "Para reiniciar manualmente, ejecuta:"
        echo "  kill $PID"
        echo "  nohup python3 app.py > app.log 2>&1 &"
    else
        print_warning "No se encontró proceso ejecutando app.py"
        echo "Inicia la aplicación manualmente:"
        echo "  python3 app.py"
    fi
fi

echo ""
echo "============================================================"
print_success "DESPLIEGUE COMPLETADO"
echo "============================================================"
echo ""
print_info "Próximos pasos:"
echo "1. Verifica que la aplicación esté ejecutándose"
echo "2. Ve a tu sitio web y accede como admin"
echo "3. Ve a /panel/estadisticas"
echo "4. Deberías ver los nuevos gráficos:"
echo "   - 🌍 Países de Origen"
echo "   - 📌 Regiones/Estados"
echo ""
print_info "Para verificar logs:"
echo "  sudo journalctl -u zuppon -f"
echo "  # o"
echo "  tail -f app.log"
echo ""
print_info "Genera algunas visitas al sitio para ver datos en los gráficos"
echo ""
echo "============================================================"
