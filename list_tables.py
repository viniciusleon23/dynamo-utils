#!/usr/bin/env python3
"""
Lista todas las tablas y su información básica
"""

from db_manager import db_manager
from operations import table_info


def main():
    if not db_manager.test_connection():
        print("No se puede conectar a DynamoDB Local")
        return
    
    tables = db_manager.list_tables()
    
    if not tables:
        print("No hay tablas creadas")
        print("\nPara crear tablas:")
        print("  python task.py create")
        print("  python appointments.py create")
        return
    
    print(f"Tablas disponibles ({len(tables)}):")
    print("=" * 40)
    
    for table_name in tables:
        table_info(table_name)
        print()
    
    print("Scripts disponibles:")
    print("  python scan_table.py [tabla]     - Ver datos")
    print("  python delete_table.py [tabla]   - Eliminar")


if __name__ == "__main__":
    main()