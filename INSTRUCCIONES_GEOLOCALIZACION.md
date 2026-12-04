# 🌍 Instrucciones para Activar Geolocalización en el VPS

## 📋 Pasos para Implementar

### 1️⃣ Subir los Archivos al VPS

Desde tu máquina local, sube los archivos modificados:

```bash
# Opción A: Usando SCP (reemplaza con tus datos)
scp app.py usuario@tu-vps:/ruta/a/tu/app/
scp templates/estadisticas_admin.html usuario@tu-vps:/ruta/a/tu/app/templates/
scp migrar_geolocalizacion.py usuario@tu-vps:/ruta/a/tu/app/

# Opción B: Usando Git (si tienes repositorio)
# En el VPS:
cd /ruta/a/tu/app/
git pull origin main
```

### 2️⃣ Ejecutar la Migración de Base de Datos

```bash
# Conectarse al VPS
ssh usuario@tu-vps

# Ir al directorio de la aplicación
cd /ruta/a/tu/app/

# Ejecutar el script de migración
python3 migrar_geolocalizacion.py
```

**Deberías ver algo como:**
```
============================================================
🗄️  MIGRACIÓN: Geolocalización de Usuarios
============================================================

🔍 Verificando estructura de la tabla visitas...
   Columnas actuales: id, session_id, tipo, recurso_id, ...
   ✅ Agregada columna: region
   ✅ Agregada columna: pais
   ✅ Agregada columna: pais_codigo
   ✅ Agregada columna: latitud
   ✅ Agregada columna: longitud

✅ Migración completada exitosamente!
   Se agregaron 5 columnas nuevas
============================================================
```

### 3️⃣ Reiniciar la Aplicación

```bash
# Si usas systemd
sudo systemctl restart zuppon

# O si usas supervisor
sudo supervisorctl restart zuppon

# O si usas screen/tmux, mata el proceso y vuelve a iniciar
pkill -f "python3 app.py"
python3 app.py
```

### 4️⃣ Verificar que Funciona

1. Ve a tu sitio web
2. Entra como admin: `/login`
3. Ve a: `/panel/estadisticas`
4. Deberías ver **dos nuevos gráficos**:
   - 🌍 Países de Origen
   - 📌 Regiones/Estados

## 🔍 Verificar Logs

```bash
# Ver logs de la aplicación
sudo journalctl -u zuppon -f

# O si usas un archivo de log
tail -f /var/log/zuppon/app.log
```

Busca mensajes como:
```
Error obteniendo ubicación de IP 123.45.67.89: ...
```

## 🚨 Troubleshooting

### Problema: No se ven los nuevos gráficos

**Solución 1:** Verifica que Chart.js esté cargando
- Abre la consola del navegador (F12)
- Busca errores de red o JavaScript

**Solución 2:** Verifica que las columnas existen
```bash
sqlite3 ofertas.db
sqlite> PRAGMA table_info(visitas);
# Deberías ver: region, pais, pais_codigo, latitud, longitud
```

**Solución 3:** Genera algunas visitas
- Visita el sitio desde diferentes dispositivos
- Espera 1-2 días para que se acumulen datos

### Problema: Error de API de geolocalización

**Causa:** Límite de 1000 requests/día de ipapi.co

**Soluciones:**
1. Espera 24 horas para que se resetee
2. O usa otra API (ver alternativas abajo)

### Problema: Solo muestra IPs locales (127.0.0.1)

**Causa:** Estás en desarrollo local o detrás de un proxy

**Solución:** Verifica la configuración del proxy reverso (nginx/apache)

Para nginx, asegúrate de tener:
```nginx
location / {
    proxy_pass http://127.0.0.1:5000;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header Host $host;
}
```

## 📊 Alternativas de API de Geolocalización

Si ipapi.co te da problemas, puedes usar:

### Opción 1: ip-api.com (Gratis)
```python
url = f'http://ip-api.com/json/{ip}'
# 45 requests/minuto gratis
```

### Opción 2: ipinfo.io (50k/mes gratis)
```python
url = f'https://ipinfo.io/{ip}/json'
# Requiere API token para más de 50k/mes
```

### Opción 3: MaxMind GeoLite2 (Offline, ilimitado)
- Descargar base de datos local
- No requiere llamadas API
- Actualizar mensualmente

## 📈 Próximos Pasos

Una vez funcionando, puedes:

1. **Agregar mapa interactivo** con pins de visitantes
2. **Filtrar ofertas** por país/región del visitante
3. **Sugerencias automáticas** basadas en ubicación
4. **Analytics por país** para cada negocio
5. **Exportar datos** de geolocalización a CSV

## 🔐 Privacidad

**Nota importante:** Estás recopilando datos de ubicación de usuarios.

Considera:
- Agregar aviso en tu política de privacidad
- No almacenar IPs por más de 90 días (GDPR)
- Ofrecer opt-out si es requerido

## ✅ Checklist de Implementación

- [ ] Subir archivos al VPS
- [ ] Ejecutar migración de BD
- [ ] Reiniciar aplicación
- [ ] Verificar que carga Chart.js
- [ ] Ver gráficos en /panel/estadisticas
- [ ] Generar visitas de prueba
- [ ] Verificar que se registran países/regiones
- [ ] Actualizar política de privacidad (opcional)

---

**¿Problemas?** Revisa los logs y la consola del navegador (F12)
