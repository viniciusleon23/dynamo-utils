#!/usr/bin/env python3
"""
Tabla APPOINTMENTS - Definición y gestión  
Tabla para gestionar citas de concesionarios
"""

from db_manager import get_db_connection, db_manager
from operations import scan_table, put_item, get_item, update_item, delete_item, print_items
from botocore.exceptions import ClientError


class AppointmentsTable:
    def __init__(self):
        self.table_name = 'appointments'
        self.dynamodb = get_db_connection()
    
    def create_table(self):
        """Crear tabla appointments con claves dealer_id y appointment_date#appointment_id"""
        print(f"Creando tabla: {self.table_name}")
        
        try:
            table = self.dynamodb.create_table(
                TableName=self.table_name,
                KeySchema=[
                    {
                        'AttributeName': 'dealer_id',
                        'KeyType': 'HASH'  # Partition Key
                    },
                    {
                        'AttributeName': 'appointment_date#appointment_id',
                        'KeyType': 'RANGE'  # Sort Key (clave compuesta)
                    }
                ],
                AttributeDefinitions=[
                    {
                        'AttributeName': 'dealer_id',
                        'AttributeType': 'S'
                    },
                    {
                        'AttributeName': 'appointment_date#appointment_id',
                        'AttributeType': 'S'
                    }
                ],
                GlobalSecondaryIndexes=[
                    {
                        'IndexName': 'dealer_id-car_vin-index',
                        'KeySchema': [
                            {
                                'AttributeName': 'dealer_id',
                                'KeyType': 'HASH'
                            },
                            {
                                'AttributeName': 'car_vin',
                                'KeyType': 'RANGE'
                            }
                            
                        ],

                        'Projection': {
                            'ProjectionType': 'ALL'
                        }
                    },
                    {
                        'IndexName': 'dealer_id-car_license_plate-index',
                        'KeySchema': [
                            {
                                'AttributeName': 'dealer_id',
                                'KeyType': 'HASH'
                            },
                            {
                                'AttributeName': 'car_license_plate',
                                'KeyType': 'RANGE'
                            }
                            
                        ],

                        'Projection': {
                            'ProjectionType': 'ALL'
                        }
                    }

                ],

                BillingMode='PAY_PER_REQUEST'

           
            )
            
            print("Esperando que la tabla esté activa...")
            table.wait_until_exists()
            print(f"Tabla '{self.table_name}' creada exitosamente")
            return True
            
        except ClientError as e:
            if e.response['Error']['Code'] == 'ResourceInUseException':
                print(f"La tabla '{self.table_name}' ya existe")
                return True
            else:
                print(f"Error creando tabla: {e}")
                return False


def main():
    """Función principal para gestionar la tabla appointments"""
    import sys
    
    if not db_manager.test_connection():
        print("No se puede conectar a DynamoDB Local")
        return
    
    appointments_table = AppointmentsTable()
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "create":
            appointments_table.create_table()
        elif command == "scan":
            items = scan_table('appointments')
            print_items(items, f"Todas las citas")
        else:
            print("Comandos disponibles: create, insert, scan")
    else:
        print("Tabla APPOINTMENTS")
        print("==================")
        print("Comandos disponibles:")
        print("  python appointments.py create  - Crear tabla")
        print("  python appointments.py insert  - Insertar datos de ejemplo") 
        print("  python appointments.py scan    - Ver todos los datos")
        print()
        print("Scripts genéricos:")
        print("  python scan_table.py appointments    - Ver datos")
        print("  python delete_table.py appointments  - Eliminar tabla")

if __name__ == "__main__":
    main()