#!/usr/bin/env python3
"""
Script de migración para agregar campos de geolocalización a la tabla visitas.
Ejecutar en el VPS: python3 migrar_geolocalizacion.py
"""

import sqlite3
import sys

DB_PATH = "ofertas.db"

def migrar():
    """Agrega columnas de geolocalización a la tabla visitas."""
    try:
        db = sqlite3.connect(DB_PATH)
        cursor = db.cursor()
        
        print("🔍 Verificando estructura de la tabla visitas...")
        
        # Obtener columnas actuales
        columnas_actuales = [fila[1] for fila in cursor.execute("PRAGMA table_info(visitas)").fetchall()]
        print(f"   Columnas actuales: {', '.join(columnas_actuales)}")
        
        cambios = []
        
        # Agregar columna 'region' si no existe
        if "region" not in columnas_actuales:
            cursor.execute("ALTER TABLE visitas ADD COLUMN region TEXT")
            cambios.append("region TEXT")
            print("   ✅ Agregada columna: region")
        else:
            print("   ⏭️  Columna 'region' ya existe")
        
        # Agregar columna 'pais' si no existe
        if "pais" not in columnas_actuales:
            cursor.execute("ALTER TABLE visitas ADD COLUMN pais TEXT")
            cambios.append("pais TEXT")
            print("   ✅ Agregada columna: pais")
        else:
            print("   ⏭️  Columna 'pais' ya existe")
        
        # Agregar columna 'pais_codigo' si no existe
        if "pais_codigo" not in columnas_actuales:
            cursor.execute("ALTER TABLE visitas ADD COLUMN pais_codigo TEXT")
            cambios.append("pais_codigo TEXT")
            print("   ✅ Agregada columna: pais_codigo")
        else:
            print("   ⏭️  Columna 'pais_codigo' ya existe")
        
        # Agregar columna 'latitud' si no existe
        if "latitud" not in columnas_actuales:
            cursor.execute("ALTER TABLE visitas ADD COLUMN latitud REAL")
            cambios.append("latitud REAL")
            print("   ✅ Agregada columna: latitud")
        else:
            print("   ⏭️  Columna 'latitud' ya existe")
        
        # Agregar columna 'longitud' si no existe
        if "longitud" not in columnas_actuales:
            cursor.execute("ALTER TABLE visitas ADD COLUMN longitud REAL")
            cambios.append("longitud REAL")
            print("   ✅ Agregada columna: longitud")
        else:
            print("   ⏭️  Columna 'longitud' ya existe")
        
        # Confirmar cambios
        if cambios:
            db.commit()
            print(f"\n✅ Migración completada exitosamente!")
            print(f"   Se agregaron {len(cambios)} columnas nuevas:")
            for col in cambios:
                print(f"   - {col}")
        else:
            print("\n✅ No se requieren cambios. La base de datos ya está actualizada.")
        
        # Verificar estructura final
        columnas_finales = [fila[1] for fila in cursor.execute("PRAGMA table_info(visitas)").fetchall()]
        print(f"\n📋 Estructura final de la tabla visitas:")
        for col in columnas_finales:
            print(f"   - {col}")
        
        # Mostrar conteo de registros
        total_visitas = cursor.execute("SELECT COUNT(*) FROM visitas").fetchone()[0]
        print(f"\n📊 Total de registros en visitas: {total_visitas}")
        
        db.close()
        return True
        
    except sqlite3.Error as e:
        print(f"\n❌ Error de base de datos: {e}")
        return False
    except Exception as e:
        print(f"\n❌ Error inesperado: {e}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("🗄️  MIGRACIÓN: Geolocalización de Usuarios")
    print("=" * 60)
    print()
    
    exito = migrar()
    
    print()
    print("=" * 60)
    if exito:
        print("✅ Migración completada con éxito")
        print()
        print("🔄 Ahora reinicia tu aplicación Flask:")
        print("   sudo systemctl restart zuppon")
        print()
        print("📊 Los nuevos gráficos de países y regiones estarán")
        print("   disponibles en /panel/estadisticas")
    else:
        print("❌ La migración falló")
        print("   Revisa los errores anteriores")
        sys.exit(1)
    print("=" * 60)
