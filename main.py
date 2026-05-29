#!/usr/bin/env python3
"""
Sistema de Gestión DynamoDB Local
Punto de entrada principal del sistema
"""

from db_manager import db_manager


def main():
    """Función principal del sistema"""
    print("Sistema de Gestión DynamoDB Local")
    print("=" * 40)
    
    # Verificar conexión
    if db_manager.test_connection():
        print("\nInformación del servicio:")
        info = db_manager.get_service_info()
        for key, value in info.items():
            print(f"   {key.capitalize()}: {value}")
        
        print(f"\nAdmin UI disponible en: {info['admin_ui']}")
        print("Sistema listo para usar!")
        
        # Mostrar tablas disponibles
        tables = db_manager.list_tables()
        if tables:
            print(f"\nTablas disponibles: {tables}")
        
        print("\n" + "="*40)
        print("COMANDOS DISPONIBLES")
        print("="*40)
        
        print("\nGestión de tablas:")
        print("  python list_tables.py           - Ver todas las tablas")
        print("  python scan_table.py [tabla]    - Ver datos de una tabla") 
        print("  python delete_table.py [tabla]  - Eliminar tabla")
        
        print("\nTablas específicas:")
        print("  python task.py                  - Gestión de tareas")
        print("  python appointments.py          - Gestión de citas")
        
        print(f"\nAdmin UI: {info['admin_ui']}")
        
    else:
        print("\nPara iniciar el servicio ejecuta:")
        print("   docker compose up -d")


if __name__ == "__main__":
    main()
