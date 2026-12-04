#!/usr/bin/env python3
"""
Script de diagnóstico para identificar por qué las estadísticas no funcionan.
Ejecutar: python3 diagnostico_estadisticas.py
"""

import sqlite3
from datetime import datetime, timedelta

DB_PATH = "ofertas.db"

def diagnosticar():
    print("="*70)
    print("🔍 DIAGNÓSTICO DE ESTADÍSTICAS")
    print("="*70)
    print()
    
    db = sqlite3.connect(DB_PATH)
    cursor = db.cursor()
    
    # 1. Verificar estructura de la tabla
    print("1️⃣  Verificando estructura de la tabla 'visitas'...")
    columnas = [col[1] for col in cursor.execute("PRAGMA table_info(visitas)").fetchall()]
    print(f"   Columnas encontradas: {len(columnas)}")
    
    columnas_geo = ['region', 'pais', 'pais_codigo', 'latitud', 'longitud']
    faltantes = [col for col in columnas_geo if col not in columnas]
    
    if faltantes:
        print(f"   ❌ FALTAN columnas de geolocalización: {', '.join(faltantes)}")
        print(f"   → Solución: Ejecutar 'python3 migrar_geolocalizacion.py'")
    else:
        print(f"   ✅ Todas las columnas de geolocalización existen")
    print()
    
    # 2. Total de visitas
    print("2️⃣  Contando visitas totales...")
    total_visitas = cursor.execute("SELECT COUNT(*) FROM visitas").fetchone()[0]
    print(f"   Total de visitas: {total_visitas}")
    
    if total_visitas == 0:
        print(f"   ⚠️  No hay visitas registradas")
        db.close()
        return
    print()
    
    # 3. Usuarios únicos
    print("3️⃣  Contando usuarios únicos (30 días)...")
    usuarios_30d = cursor.execute("""
        SELECT COUNT(DISTINCT session_id) 
        FROM visitas 
        WHERE fecha >= date('now', '-30 days')
    """).fetchone()[0]
    print(f"   Usuarios únicos (30 días): {usuarios_30d}")
    
    usuarios_total = cursor.execute("SELECT COUNT(DISTINCT session_id) FROM visitas").fetchone()[0]
    print(f"   Usuarios únicos (total histórico): {usuarios_total}")
    print()
    
    # 4. Distribución por fechas
    print("4️⃣  Analizando distribución por fechas...")
    fechas = cursor.execute("""
        SELECT fecha, COUNT(*) as visitas, COUNT(DISTINCT session_id) as usuarios
        FROM visitas
        GROUP BY fecha
        ORDER BY fecha DESC
        LIMIT 15
    """).fetchall()
    
    if fechas:
        print(f"   Últimas 15 fechas con actividad:")
        for fecha, visitas, usuarios in fechas:
            print(f"      {fecha}: {visitas} visitas, {usuarios} usuarios")
        
        # Verificar si hay actividad reciente
        hoy = datetime.now().strftime('%Y-%m-%d')
        ayer = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
        
        tiene_hoy = any(f[0] == hoy for f in fechas)
        tiene_ayer = any(f[0] == ayer for f in fechas)
        
        if not tiene_hoy:
            print(f"   ⚠️  NO hay visitas registradas HOY ({hoy})")
        else:
            print(f"   ✅ Hay visitas de HOY")
            
        if not tiene_ayer:
            print(f"   ⚠️  NO hay visitas de AYER ({ayer})")
    else:
        print(f"   ❌ No hay visitas en la base de datos")
    print()
    
    # 5. Verificar datos de geolocalización
    print("5️⃣  Verificando datos de geolocalización...")
    
    if 'pais' in columnas:
        visitas_con_pais = cursor.execute("""
            SELECT COUNT(*) FROM visitas WHERE pais IS NOT NULL
        """).fetchone()[0]
        
        visitas_sin_pais = cursor.execute("""
            SELECT COUNT(*) FROM visitas WHERE pais IS NULL
        """).fetchone()[0]
        
        print(f"   Visitas con país detectado: {visitas_con_pais}")
        print(f"   Visitas sin país: {visitas_sin_pais}")
        
        if visitas_con_pais == 0:
            print(f"   ❌ NINGUNA visita tiene datos de geolocalización")
            print(f"   → Causas posibles:")
            print(f"      • Las columnas se agregaron después de las visitas existentes")
            print(f"      • La API de geolocalización no está funcionando")
            print(f"      • Todas las visitas son de IPs locales (127.0.0.1)")
        else:
            print(f"   ✅ Hay datos de geolocalización")
            
            # Mostrar top 5 países
            paises = cursor.execute("""
                SELECT pais, COUNT(*) as visitas
                FROM visitas
                WHERE pais IS NOT NULL
                GROUP BY pais
                ORDER BY visitas DESC
                LIMIT 5
            """).fetchall()
            
            if paises:
                print(f"   Top 5 países:")
                for pais, visitas in paises:
                    print(f"      {pais}: {visitas} visitas")
    else:
        print(f"   ❌ Columna 'pais' no existe - ejecutar migración")
    print()
    
    # 6. Verificar IPs
    print("6️⃣  Analizando direcciones IP...")
    ips = cursor.execute("""
        SELECT ip, COUNT(*) as veces
        FROM visitas
        GROUP BY ip
        ORDER BY veces DESC
        LIMIT 10
    """).fetchall()
    
    if ips:
        print(f"   Top 10 IPs:")
        ips_locales = 0
        for ip, veces in ips:
            es_local = ip.startswith('127.') or ip.startswith('192.168.') or ip == 'localhost'
            etiqueta = "🏠 LOCAL" if es_local else "🌐 EXTERNA"
            print(f"      {ip}: {veces} visitas {etiqueta}")
            if es_local:
                ips_locales += veces
        
        if ips_locales > 0:
            print(f"   ⚠️  {ips_locales} visitas son de IPs locales (no se geolocalizan)")
    print()
    
    # 7. Verificar duplicados
    print("7️⃣  Buscando posibles duplicados...")
    duplicados = cursor.execute("""
        SELECT session_id, tipo, fecha, COUNT(*) as cuenta
        FROM visitas
        GROUP BY session_id, tipo, fecha
        HAVING cuenta > 10
        ORDER BY cuenta DESC
        LIMIT 5
    """).fetchall()
    
    if duplicados:
        print(f"   ⚠️  Encontrados {len(duplicados)} grupos con muchas visitas repetidas:")
        for session_id, tipo, fecha, cuenta in duplicados:
            print(f"      {fecha} - {tipo}: {cuenta} veces (sesión: {session_id[:10]}...)")
        print(f"   → Esto puede causar conteos inflados")
    else:
        print(f"   ✅ No se detectaron duplicados significativos")
    print()
    
    # 8. Resumen y recomendaciones
    print("="*70)
    print("📋 RESUMEN Y RECOMENDACIONES")
    print("="*70)
    
    problemas = []
    soluciones = []
    
    if faltantes:
        problemas.append("❌ Faltan columnas de geolocalización")
        soluciones.append("   → Ejecutar: python3 migrar_geolocalizacion.py")
    
    if not tiene_hoy and total_visitas > 0:
        problemas.append("❌ No hay visitas de hoy (estadísticas atoradas)")
        soluciones.append("   → Reiniciar la aplicación: sudo systemctl restart zuppon")
        soluciones.append("   → Visitar el sitio para generar visitas nuevas")
    
    if 'pais' in columnas and visitas_con_pais == 0 and visitas_sin_pais > 0:
        problemas.append("❌ Visitas existentes sin datos de geolocalización")
        soluciones.append("   → Las visitas antiguas no tienen geolocalización")
        soluciones.append("   → Las nuevas visitas SÍ tendrán geolocalización")
        soluciones.append("   → Opcional: limpiar visitas antiguas con limpiar_estadisticas.py")
    
    if ips_locales > total_visitas * 0.8:
        problemas.append("⚠️  Mayoría de visitas son de IPs locales")
        soluciones.append("   → Las IPs locales no se geolocalizan")
        soluciones.append("   → Visitar desde diferentes redes para obtener datos reales")
    
    if duplicados:
        problemas.append("⚠️  Detectados registros duplicados")
        soluciones.append("   → Ejecutar: python3 limpiar_estadisticas.py (opción 3)")
    
    if not problemas:
        print("✅ No se detectaron problemas mayores")
        print()
        print("Si aún no ves datos en los gráficos:")
        print("   1. Verifica que Chart.js esté cargando (consola del navegador)")
        print("   2. Genera algunas visitas al sitio")
        print("   3. Espera 5-10 minutos y recarga /panel/estadisticas")
    else:
        print(f"Problemas detectados ({len(problemas)}):")
        for problema in problemas:
            print(f"   {problema}")
        print()
        print("Soluciones recomendadas:")
        for solucion in soluciones:
            print(solucion)
    
    print()
    print("="*70)
    
    db.close()

if __name__ == "__main__":
    try:
        diagnosticar()
    except Exception as e:
        print(f"\n❌ Error durante el diagnóstico: {e}")
        import traceback
        traceback.print_exc()
