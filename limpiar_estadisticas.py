#!/usr/bin/env python3
"""
Script para limpiar estadísticas antiguas y permitir que se regeneren.
Útil si las estadísticas están "atoradas" en un día específico.

Opciones:
1. Limpiar visitas antiguas (más de 30 días)
2. Limpiar todo y empezar de cero
3. Ver estadísticas actuales
"""

import sqlite3
import sys
from datetime import datetime, timedelta

DB_PATH = "ofertas.db"

def ver_estadisticas():
    """Muestra un resumen de las estadísticas actuales."""
    db = sqlite3.connect(DB_PATH)
    cursor = db.cursor()
    
    print("\n" + "="*60)
    print("📊 ESTADÍSTICAS ACTUALES")
    print("="*60)
    
    # Total de visitas
    total = cursor.execute("SELECT COUNT(*) FROM visitas").fetchone()[0]
    print(f"\n📈 Total de visitas registradas: {total}")
    
    # Usuarios únicos
    usuarios = cursor.execute("SELECT COUNT(DISTINCT session_id) FROM visitas").fetchone()[0]
    print(f"👥 Usuarios únicos: {usuarios}")
    
    # Visitas por día (últimos 10 días)
    print(f"\n📅 Visitas por día (últimos 10):")
    visitas_dia = cursor.execute("""
        SELECT fecha, COUNT(*) as total, COUNT(DISTINCT session_id) as unicos
        FROM visitas
        GROUP BY fecha
        ORDER BY fecha DESC
        LIMIT 10
    """).fetchall()
    
    if visitas_dia:
        for fecha, total, unicos in visitas_dia:
            print(f"   {fecha}: {total} visitas, {unicos} usuarios únicos")
    else:
        print("   (sin datos)")
    
    # Visitas por tipo
    print(f"\n📊 Visitas por tipo:")
    tipos = cursor.execute("""
        SELECT tipo, COUNT(*) as total
        FROM visitas
        GROUP BY tipo
        ORDER BY total DESC
    """).fetchall()
    
    if tipos:
        for tipo, total in tipos:
            print(f"   {tipo}: {total}")
    else:
        print("   (sin datos)")
    
    # Países
    print(f"\n🌍 Países detectados:")
    paises = cursor.execute("""
        SELECT pais, COUNT(DISTINCT session_id) as usuarios
        FROM visitas
        WHERE pais IS NOT NULL
        GROUP BY pais
        ORDER BY usuarios DESC
        LIMIT 5
    """).fetchall()
    
    if paises:
        for pais, usuarios in paises:
            print(f"   {pais}: {usuarios} usuarios")
    else:
        print("   (sin datos de geolocalización)")
    
    # Fecha más antigua y más reciente
    rango = cursor.execute("""
        SELECT MIN(fecha) as primera, MAX(fecha) as ultima
        FROM visitas
    """).fetchone()
    
    if rango[0]:
        print(f"\n📆 Rango de fechas:")
        print(f"   Primera visita: {rango[0]}")
        print(f"   Última visita: {rango[1]}")
    
    db.close()
    print("\n" + "="*60)

def limpiar_antiguas():
    """Elimina visitas de más de 30 días."""
    db = sqlite3.connect(DB_PATH)
    cursor = db.cursor()
    
    fecha_limite = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
    
    # Contar cuántas se van a eliminar
    count = cursor.execute("""
        SELECT COUNT(*) FROM visitas WHERE fecha < ?
    """, (fecha_limite,)).fetchone()[0]
    
    if count == 0:
        print(f"\n✅ No hay visitas antiguas (antes de {fecha_limite}) para eliminar")
        db.close()
        return
    
    print(f"\n⚠️  Se eliminarán {count} visitas anteriores a {fecha_limite}")
    respuesta = input("¿Continuar? (s/n): ")
    
    if respuesta.lower() == 's':
        cursor.execute("DELETE FROM visitas WHERE fecha < ?", (fecha_limite,))
        db.commit()
        print(f"✅ Eliminadas {count} visitas antiguas")
    else:
        print("❌ Operación cancelada")
    
    db.close()

def limpiar_todo():
    """Elimina TODAS las visitas (reseteo completo)."""
    db = sqlite3.connect(DB_PATH)
    cursor = db.cursor()
    
    total = cursor.execute("SELECT COUNT(*) FROM visitas").fetchone()[0]
    
    if total == 0:
        print("\n✅ No hay visitas para eliminar")
        db.close()
        return
    
    print(f"\n⚠️  ¡ATENCIÓN! Se eliminarán TODAS las {total} visitas registradas")
    print("    Esto NO se puede deshacer")
    respuesta = input("¿Estás SEGURO? Escribe 'ELIMINAR' para confirmar: ")
    
    if respuesta == 'ELIMINAR':
        cursor.execute("DELETE FROM visitas")
        db.commit()
        print(f"✅ Eliminadas todas las visitas")
        print("   Ahora se empezarán a registrar nuevas visitas")
    else:
        print("❌ Operación cancelada")
    
    db.close()

def limpiar_duplicados():
    """Elimina posibles duplicados de visitas."""
    db = sqlite3.connect(DB_PATH)
    cursor = db.cursor()
    
    print("\n🔍 Buscando duplicados...")
    
    # Encontrar duplicados: mismo session_id, tipo, recurso_id y fecha
    duplicados = cursor.execute("""
        SELECT session_id, tipo, recurso_id, fecha, COUNT(*) as cuenta
        FROM visitas
        GROUP BY session_id, tipo, COALESCE(recurso_id, 'NULL'), fecha
        HAVING cuenta > 1
    """).fetchall()
    
    if not duplicados:
        print("✅ No se encontraron duplicados")
        db.close()
        return
    
    total_duplicados = sum(d[4] - 1 for d in duplicados)
    print(f"⚠️  Encontrados {len(duplicados)} grupos de duplicados ({total_duplicados} registros extra)")
    
    respuesta = input("¿Eliminar duplicados? (s/n): ")
    
    if respuesta.lower() == 's':
        eliminados = 0
        for session_id, tipo, recurso_id, fecha, cuenta in duplicados:
            # Mantener solo el primer registro de cada grupo
            if recurso_id:
                cursor.execute("""
                    DELETE FROM visitas 
                    WHERE id NOT IN (
                        SELECT MIN(id) FROM visitas 
                        WHERE session_id = ? AND tipo = ? AND recurso_id = ? AND fecha = ?
                    )
                    AND session_id = ? AND tipo = ? AND recurso_id = ? AND fecha = ?
                """, (session_id, tipo, recurso_id, fecha, session_id, tipo, recurso_id, fecha))
            else:
                cursor.execute("""
                    DELETE FROM visitas 
                    WHERE id NOT IN (
                        SELECT MIN(id) FROM visitas 
                        WHERE session_id = ? AND tipo = ? AND recurso_id IS NULL AND fecha = ?
                    )
                    AND session_id = ? AND tipo = ? AND recurso_id IS NULL AND fecha = ?
                """, (session_id, tipo, fecha, session_id, tipo, fecha))
            
            eliminados += cuenta - 1
        
        db.commit()
        print(f"✅ Eliminados {eliminados} registros duplicados")
    else:
        print("❌ Operación cancelada")
    
    db.close()

def menu():
    """Muestra el menú principal."""
    while True:
        print("\n" + "="*60)
        print("🧹 LIMPIEZA DE ESTADÍSTICAS")
        print("="*60)
        print("\n1. Ver estadísticas actuales")
        print("2. Limpiar visitas antiguas (más de 30 días)")
        print("3. Limpiar duplicados")
        print("4. Limpiar TODO (reseteo completo)")
        print("5. Salir")
        
        opcion = input("\nSelecciona una opción (1-5): ")
        
        if opcion == '1':
            ver_estadisticas()
        elif opcion == '2':
            limpiar_antiguas()
        elif opcion == '3':
            limpiar_duplicados()
        elif opcion == '4':
            limpiar_todo()
        elif opcion == '5':
            print("\n👋 ¡Hasta luego!")
            break
        else:
            print("\n❌ Opción inválida")

if __name__ == "__main__":
    try:
        menu()
    except KeyboardInterrupt:
        print("\n\n👋 Operación cancelada por el usuario")
        sys.exit(0)
