# 🔧 Fix: Estadísticas Atoradas en un Día

## 🐛 Problema

Las estadísticas se quedaron "atoradas" en el día 7 y no registran más visitas.

**Síntomas:**
- Gráfico de visitas no sube ni baja
- Siempre muestra los mismos datos
- No se ven visitas nuevas aunque haya tráfico

## 🔍 Causa

La función `registrar_visita()` tenía una **deduplicación muy agresiva**:
- Solo registraba **1 visita por usuario por día por tipo**
- Ejemplo: Si un usuario visitaba el index el día 7, ya no se contaban más visitas al index ese día
- Esto causaba que los datos se "congelaran"

## ✅ Solución Aplicada

Se modificó la lógica de deduplicación en `app.py`:

**Antes (problema):**
```python
# Una sola visita por tipo+día = se atoraba
existe = db.execute("""
    SELECT 1 FROM visitas 
    WHERE session_id = ? AND tipo = ? AND fecha = ? 
    LIMIT 1
""")
```

**Ahora (correcto):**
```python
# Visitas por recurso específico = datos realistas
if recurso_id:
    # Para ofertas: cuenta cada oferta visitada
    existe = db.execute("""
        SELECT 1 FROM visitas 
        WHERE session_id = ? AND tipo = ? AND recurso_id = ? AND fecha = ?
        LIMIT 1
    """)
else:
    # Para páginas generales: una por día
    existe = db.execute("""
        SELECT 1 FROM visitas 
        WHERE session_id = ? AND tipo = ? AND fecha = ? 
        AND recurso_id IS NULL
        LIMIT 1
    """)
```

## 🚀 Cómo Aplicar el Fix

### Opción 1: Solo actualizar el código

```bash
# En el VPS
cd /app
# Subir el nuevo app.py
sudo systemctl restart zuppon
```

✅ **Las nuevas visitas se registrarán correctamente**  
⚠️ **Los datos antiguos seguirán "atorados"**

### Opción 2: Limpiar estadísticas antiguas (Recomendado)

```bash
# 1. Subir el nuevo código
scp app.py limpiar_estadisticas.py usuario@vps:/app/

# 2. En el VPS
cd /app

# 3. Ver las estadísticas actuales
python3 limpiar_estadisticas.py
# Seleccionar opción 1 para ver el estado

# 4. Limpiar duplicados (si hay)
# Seleccionar opción 3

# 5. Reiniciar la app
sudo systemctl restart zuppon
```

### Opción 3: Reseteo completo (empezar de cero)

```bash
# En el VPS
cd /app
python3 limpiar_estadisticas.py
# Seleccionar opción 4 para limpiar TODO
# Escribir "ELIMINAR" para confirmar

# Reiniciar
sudo systemctl restart zuppon
```

## 📊 Qué Datos se Registrarán Ahora

| Escenario | Antes | Ahora |
|-----------|-------|-------|
| Usuario visita 5 ofertas el mismo día | 1 visita | 5 visitas |
| Usuario vuelve al index 3 veces | 1 visita | 1 visita |
| Usuario ve una oferta 2 veces | 1 visita | 1 visita |
| Usuario visita ofertas en diferentes días | ✅ Funciona | ✅ Funciona |

**Resultado:** Datos más realistas y gráficos que se actualizan diariamente

## 🧪 Verificar que Funciona

1. Después del fix, visita tu sitio
2. Navega por varias ofertas
3. Espera 5 minutos
4. Ve a `/panel/estadisticas`
5. Deberías ver el gráfico actualizado con la fecha de hoy

## 🔍 Debugging

### Ver cuántas visitas hay hoy

```bash
sqlite3 ofertas.db

sqlite> SELECT fecha, COUNT(*) FROM visitas 
        WHERE fecha = date('now') 
        GROUP BY fecha;
```

### Ver todas las fechas con visitas

```bash
sqlite> SELECT fecha, COUNT(*) as total, COUNT(DISTINCT session_id) as unicos
        FROM visitas
        GROUP BY fecha
        ORDER BY fecha DESC
        LIMIT 10;
```

### Ver si hay duplicados

```bash
sqlite> SELECT session_id, tipo, fecha, COUNT(*) as cuenta
        FROM visitas
        GROUP BY session_id, tipo, fecha
        HAVING cuenta > 1;
```

## 📝 Script de Limpieza

El script `limpiar_estadisticas.py` incluye:

1. **Ver estadísticas** - Resumen completo de datos
2. **Limpiar antiguas** - Elimina visitas de más de 30 días
3. **Limpiar duplicados** - Elimina registros duplicados
4. **Limpiar TODO** - Reseteo completo (cuidado!)

## ⚠️ Notas Importantes

1. **Backup recomendado:** Siempre haz backup antes de limpiar
   ```bash
   cp ofertas.db ofertas_backup_$(date +%Y%m%d).db
   ```

2. **Los gráficos necesitan datos:** Si limpias todo, los gráficos estarán vacíos hasta que haya visitas nuevas

3. **Usuarios únicos:** El conteo de usuarios únicos ahora será más preciso

4. **Geolocalización:** Seguirá funcionando con el nuevo código

## ✅ Checklist de Aplicación

- [ ] Hacer backup de ofertas.db
- [ ] Subir nuevo app.py al VPS
- [ ] (Opcional) Ejecutar limpiar_estadisticas.py
- [ ] Reiniciar la aplicación
- [ ] Generar visitas de prueba
- [ ] Verificar que el gráfico se actualiza
- [ ] Confirmar que hoy aparece en las estadísticas

---

**Fecha de fix:** Diciembre 2024  
**Archivos modificados:**
- `app.py` - Función `registrar_visita()`
- `limpiar_estadisticas.py` - Script de limpieza (nuevo)
