# 🚀 Deploy Rápido de Geolocalización en VPS

## Opción 1: Script Automático (Recomendado)

```bash
# 1. Subir archivos al VPS
scp app.py migrar_geolocalizacion.py deploy_geolocalizacion.sh usuario@tu-vps:/ruta/app/
scp templates/estadisticas_admin.html usuario@tu-vps:/ruta/app/templates/

# 2. Conectarse al VPS
ssh usuario@tu-vps

# 3. Ir al directorio de la app
cd /ruta/app/

# 4. Ejecutar el script de deploy
bash deploy_geolocalizacion.sh
```

**El script hará:**
- ✅ Backup de la base de datos
- ✅ Migración de la BD (agregar columnas)
- ✅ Verificar estructura
- ✅ Reiniciar la aplicación automáticamente

---

## Opción 2: Manual

```bash
# 1. Conectarse al VPS
ssh usuario@tu-vps

# 2. Ir al directorio
cd /ruta/app/

# 3. Backup de la BD
cp ofertas.db ofertas_backup_$(date +%Y%m%d).db

# 4. Ejecutar migración
python3 migrar_geolocalizacion.py

# 5. Reiniciar la app
sudo systemctl restart zuppon
# o
sudo supervisorctl restart zuppon
```

---

## Verificar que Funciona

1. Ve a: `https://tu-sitio.com/login`
2. Entra como admin
3. Ve a: `https://tu-sitio.com/panel/estadisticas`
4. Deberías ver 2 gráficos nuevos:
   - **🌍 Países de Origen**
   - **📌 Regiones/Estados**

---

## Generar Datos de Prueba

Los gráficos estarán vacíos al principio. Para generar datos:

1. Visita el sitio desde diferentes dispositivos
2. Navega por ofertas
3. Espera 10-15 minutos
4. Recarga `/panel/estadisticas`

---

## Troubleshooting

### No se ven los gráficos nuevos

```bash
# Ver logs
sudo journalctl -u zuppon -f

# Verificar columnas en BD
sqlite3 ofertas.db "PRAGMA table_info(visitas);"
# Deberías ver: region, pais, pais_codigo, latitud, longitud
```

### Error de API de geolocalización

Ver consola del navegador (F12) o logs del servidor.

Límite: 1000 requests/día en ipapi.co

---

## ⚡ Resumen de Comandos

```bash
# Todo en uno
scp app.py migrar_geolocalizacion.py deploy_geolocalizacion.sh templates/estadisticas_admin.html usuario@vps:/app/ && \
ssh usuario@vps "cd /app && bash deploy_geolocalizacion.sh"
```

**¡Listo!** 🎉
