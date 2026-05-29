#!/usr/bin/env python3
"""
Delete Table - Script genérico para eliminar cualquier tabla
Uso: python delete_table.py [nombre_tabla] [--force]
"""

import sys
from db_manager import get_db_connection, db_manager
from botocore.exceptions import ClientError


def delete_table(table_name, force=False):
    """
    Eliminar una tabla específica
    
    Args:
        table_name (str): Nombre de la tabla
        force (bool): Eliminar sin confirmación
    
    Returns:
        bool: True si fue exitoso
    """
    dynamodb = get_db_connection()
    
    if not force:
        print(f"ADVERTENCIA: Estás a punto de eliminar la tabla '{table_name}'")
        print("Esta acción NO se puede deshacer y se perderán TODOS los datos")
        
        response = input("¿Estás seguro? Escribe 'eliminar' para confirmar: ")
        if response.lower() != 'eliminar':
            print("Operación cancelada")
            return False
    
    try:
        table = dynamodb.Table(table_name)
        
        # Verificar que la tabla exista
        table.load()
        
        # Eliminar la tabla
        table.delete()
        
        print(f"Eliminando tabla '{table_name}'...")
        
        # Esperar hasta que la tabla sea eliminada
        waiter = db_manager.client.get_waiter('table_not_exists')
        waiter.wait(TableName=table_name)
        
        print(f"Tabla '{table_name}' eliminada exitosamente")
        return True
        
    except ClientError as e:
        if e.response['Error']['Code'] == 'ResourceNotFoundException':
            print(f"La tabla '{table_name}' no existe")
            return True
        else:
            print(f"Error eliminando tabla: {e}")
            return False
    except Exception as e:
        print(f"Error inesperado: {e}")
        return False


def main():
    if len(sys.argv) < 2:
        print("Uso: python delete_table.py [nombre_tabla] [--force]")
        print()
        print("Tablas disponibles:")
        tables = db_manager.list_tables()
        if tables:
            for table in tables:
                print(f"  - {table}")
        else:
            print("  No hay tablas disponibles")
        print()
        print("Opciones:")
        print("  --force  Eliminar sin confirmación (peligroso)")
        return
    
    table_name = sys.argv[1]
    force = '--force' in sys.argv
    
    if not db_manager.test_connection():
        print("No se puede conectar a DynamoDB Local")
        return
    
    if not db_manager.table_exists(table_name):
        print(f"La tabla '{table_name}' no existe")
        print(f"Tablas disponibles: {db_manager.list_tables()}")
        return
    
    # Mostrar información antes de eliminar
    from operations import table_info
    table_info(table_name)
    
    # Eliminar la tabla
    delete_table(table_name, force)


if __name__ == "__main__":
    main()