# 🚨 FIX URGENTE: Estadísticas Atoradas + Sin Geolocalización

## 🐛 Problemas Actuales

1. ❌ Usuarios únicos se quedó en **451** y no sube
2. ❌ **No salen datos de ubicación** (gráficos vacíos)
3. ❌ Las estadísticas están "congeladas"

---

## ⚡ SOLUCIÓN RÁPIDA (3 comandos)

### Desde tu máquina local:

```bash
# 1. Subir todos los archivos al VPS
scp app.py migrar_geolocalizacion.py diagnostico_estadisticas.py fix_completo_estadisticas.sh limpiar_estadisticas.py usuario@vps:/ruta/app/
```

### En el VPS:

```bash
# 2. Conectarse
ssh usuario@vps

# 3. Ir al directorio de la app
cd /ruta/app/

# 4. Ejecutar el fix completo
bash fix_completo_estadisticas.sh
```

**¡Listo!** Ahora visita tu sitio y verifica `/panel/estadisticas`

---

## 🔍 ¿Qué hace el fix?

1. ✅ Hace backup de tu base de datos
2. ✅ Ejecuta diagnóstico completo
3. ✅ Agrega columnas de geolocalización
4. ✅ Reinicia la aplicación automáticamente
5. ✅ Te da instrucciones de verificación

---

## 📊 Si quieres RESETEAR las estadísticas

(Empezar de cero, eliminar los 451 usuarios antiguos)

```bash
# En el VPS
cd /ruta/app/
python3 limpiar_estadisticas.py

# Menú interactivo:
# Opción 1: Ver estadísticas actuales
# Opción 3: Limpiar duplicados
# Opción 4: Limpiar TODO (reseteo completo)
```

**Para reseteo completo:**
1. Selecciona opción `4`
2. Escribe `ELIMINAR` para confirmar
3. Reinicia: `sudo systemctl restart zuppon`

---

## 🧪 Verificar que Funciona

### Opción 1: Desde la Web
1. Ve a: `https://tu-sitio.com/panel/estadisticas`
2. Deberías ver:
   - ✅ Fecha de **HOY** en gráfico de visitas
   - ✅ Número de usuarios **cambiando** (no fijo en 451)
   - ✅ Gráficos de **Países** y **Regiones** con datos

### Opción 2: Desde la Terminal

```bash
# Ver visitas de hoy
sqlite3 ofertas.db "SELECT COUNT(*) FROM visitas WHERE fecha = date('now');"

# Ver últimos 5 días
sqlite3 ofertas.db "SELECT fecha, COUNT(*) FROM visitas GROUP BY fecha ORDER BY fecha DESC LIMIT 5;"

# Ver si hay datos de geolocalización
sqlite3 ofertas.db "SELECT pais, COUNT(*) FROM visitas WHERE pais IS NOT NULL GROUP BY pais;"
```

---

## 🎯 Generar Datos de Prueba

Para que los gráficos se llenen:

1. **Visita tu sitio** desde diferentes dispositivos
2. **Navega por 5-10 ofertas** diferentes
3. **Visita eventos** y **profesionales**
4. **Espera 10 minutos**
5. **Recarga** `/panel/estadisticas`

**Importante:** Visita desde redes **NO locales** (WiFi normal, 4G) para que se detecte la ubicación.

---

## 🔧 Troubleshooting

### Problema: Sigue sin mostrar datos de ubicación

**Causa:** Visitas antiguas no tienen geolocalización

**Solución:**
```bash
# Ver cuántas visitas tienen país
sqlite3 ofertas.db "SELECT COUNT(*) FROM visitas WHERE pais IS NOT NULL;"

# Si da 0, las visitas son anteriores a la migración
# Opciones:
# A) Genera visitas nuevas y espera
# B) Resetea: python3 limpiar_estadisticas.py (opción 4)
```

### Problema: Número de usuarios no sube de 451

**Causa:** Deduplicación antigua muy agresiva

**Solución:**
```bash
# El nuevo app.py ya tiene el fix
# Solo reinicia la aplicación
sudo systemctl restart zuppon

# Genera visitas nuevas
# El número empezará a cambiar
```

### Problema: Gráficos vacíos pero hay datos en la BD

**Solución:**
1. Abre la consola del navegador (F12)
2. Busca errores de JavaScript o Chart.js
3. Verifica que carga: `https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js`

---

## 📝 Archivos del Fix

| Archivo | Qué hace |
|---------|----------|
| `app.py` | ✅ Fix de deduplicación + geolocalización |
| `migrar_geolocalizacion.py` | Agrega columnas a la BD |
| `diagnostico_estadisticas.py` | Diagnóstico completo |
| `limpiar_estadisticas.py` | Limpieza interactiva |
| `fix_completo_estadisticas.sh` | Todo-en-uno automatizado |

---

## ⏱️ Timeline Esperado

| Tiempo | Qué verás |
|--------|-----------|
| 0 min | Ejecutas el fix |
| +5 min | Generas visitas al sitio |
| +10 min | Visitas registradas en BD |
| +15 min | Recargadas `/panel/estadisticas` |
| +15 min | ✅ Gráficos actualizados |

---

## ✅ Checklist

- [ ] Subir archivos al VPS
- [ ] Ejecutar `bash fix_completo_estadisticas.sh`
- [ ] Reiniciar aplicación
- [ ] Generar 10 visitas de prueba
- [ ] Verificar fecha de HOY en gráfico
- [ ] Verificar que 451 ya no es fijo
- [ ] Verificar gráficos de países/regiones
- [ ] (Opcional) Resetear estadísticas antiguas

---

**Fecha:** Diciembre 2024  
**Urgencia:** 🔴 Alta  
**Tiempo estimado:** 10-15 minutos
