#!/usr/bin/env python3
"""
Scan Table - Script genérico para ver datos de cualquier tabla
Uso: python scan_table.py [nombre_tabla] [--limit N]
"""

import sys
from db_manager import db_manager
from operations import scan_table, print_items, table_info


def main():
    if len(sys.argv) < 2:
        print("Uso: python scan_table.py [nombre_tabla] [--limit N]")
        print()
        print("Tablas disponibles:")
        tables = db_manager.list_tables()
        if tables:
            for table in tables:
                print(f"  - {table}")
        else:
            print("  No hay tablas disponibles")
            print("  Ejecuta: docker compose up -d")
        return
    
    table_name = sys.argv[1]
    limit = None
    
    # Verificar si se especificó un límite
    if len(sys.argv) > 2 and sys.argv[2] == '--limit' and len(sys.argv) > 3:
        try:
            limit = int(sys.argv[3])
        except ValueError:
            print("El límite debe ser un número entero")
            return
    
    if not db_manager.test_connection():
        print("No se puede conectar a DynamoDB Local")
        return
    
    if not db_manager.table_exists(table_name):
        print(f"La tabla '{table_name}' no existe")
        print(f"Tablas disponibles: {db_manager.list_tables()}")
        return
    
    # Mostrar información de la tabla
    table_info(table_name)
    
    # Hacer scan de los datos
    print(f"\nHaciendo scan de la tabla '{table_name}'...")
    if limit:
        print(f"Límite: {limit} items")
    
    items = scan_table(table_name, limit)
    
    if items:
        print_items(items, f"Datos de {table_name}")
    else:
        print("No se encontraron datos en la tabla")


if __name__ == "__main__":
    main()