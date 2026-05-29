#!/usr/bin/env python3
"""
Tabla TASK - Definición y gestión
Tabla para gestionar tareas de concesionarios
"""

from db_manager import get_db_connection, db_manager
from operations import scan_table, put_item, get_item, update_item, delete_item, print_items
from botocore.exceptions import ClientError


class TaskTable:
    def __init__(self):
        self.table_name = 'task'
        self.dynamodb = get_db_connection()
    
    def create_table(self):
        """Crear tabla task con claves dealer_id y task_id y GSI útiles"""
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
                        'AttributeName': 'task_id',
                        'KeyType': 'RANGE'  # Sort Key
                    }
                ],
                AttributeDefinitions=[
                    {
                        'AttributeName': 'dealer_id',
                        'AttributeType': 'S'
                    },
                    {
                        'AttributeName': 'task_id',
                        'AttributeType': 'S'
                    },
                    {
                        'AttributeName': 'appointment_id',
                        'AttributeType': 'S'
                    },
                    {
                        'AttributeName': 'type',
                        'AttributeType': 'S'
                    },
                    {
                        'AttributeName': 'assigned_to',
                        'AttributeType': 'S'
                    },
                    {
                        'AttributeName': 'preprogramming_planned_start_at',
                        'AttributeType': 'S'
                    },
                    {
                        'AttributeName': 'preprogramming_planned_start_at_assigned_to',
                        'AttributeType': 'S'
                    },
                    {
                        'AttributeName': 'preprogramming_planned_start_at_type',
                        'AttributeType': 'S'
                    },
                    {
                        'AttributeName': 'task_status',
                        'AttributeType': 'S'
                    }
                ],
                GlobalSecondaryIndexes=[
                    {
                        'IndexName': 'appointment_id-type-index',
                        'KeySchema': [
                            {
                                'AttributeName': 'appointment_id',
                                'KeyType': 'HASH'
                            },
                            {
                                'AttributeName': 'type',
                                'KeyType': 'RANGE'
                            }
                        ],
                        'Projection': {
                            'ProjectionType': 'ALL'
                        }
                    },
                    {
                        'IndexName': 'assigned_to_dealer-index',
                        'KeySchema': [
                            {
                                'AttributeName': 'dealer_id',
                                'KeyType': 'HASH'
                            },
                            {
                                'AttributeName': 'assigned_to',
                                'KeyType': 'RANGE'
                            }
                        ],
                        'Projection': {
                            'ProjectionType': 'ALL'
                        }
                    },

                    {
                        'IndexName': 'dealer_id-preprogramming_planned_start_at-index',
                        'KeySchema': [
                            {
                                'AttributeName': 'dealer_id',
                                'KeyType': 'HASH'
                            },
                            {
                                'AttributeName': 'preprogramming_planned_start_at',
                                'KeyType': 'RANGE'
                            }
                        ],
                        'Projection': {
                            'ProjectionType': 'ALL'
                        }
                    },
                    {
                        'IndexName': 'dealer_id-preprogramming_planned_start_at-assigned_to-index',
                        'KeySchema': [
                            {
                                'AttributeName': 'dealer_id',
                                'KeyType': 'HASH'
                            },
                            {
                                'AttributeName': 'preprogramming_planned_start_at_assigned_to',
                                'KeyType': 'RANGE'
                            }
                        ],
                        'Projection': {
                            'ProjectionType': 'ALL'
                        }
                    },
                    {
                        'IndexName': 'dealer_id-preprogramming_planned_start_at-type-index',
                        'KeySchema': [
                            {
                                'AttributeName': 'dealer_id',
                                'KeyType': 'HASH'
                            },
                            {
                                'AttributeName': 'preprogramming_planned_start_at_type',
                                'KeyType': 'RANGE'
                            }
                        ],
                        'Projection': {
                            'ProjectionType': 'ALL'
                        }
                    },
                    {
                        'IndexName': 'dealer_id-task_status-index',
                        'KeySchema': [
                            {
                                'AttributeName': 'dealer_id',
                                'KeyType': 'HASH'
                            },
                            {
                                'AttributeName': 'task_status',
                                'KeyType': 'RANGE'
                            }
                        ],
                        'Projection': {
                            'ProjectionType': 'ALL'
                        }
                    },
                    {
                        'IndexName': 'dealer_id-appointment_id-index',
                        'KeySchema': [
                            {
                                'AttributeName': 'dealer_id',
                                'KeyType': 'HASH'
                            },
                            {
                                'AttributeName': 'appointment_id',
                                'KeyType': 'RANGE'
                            }
                        ],
                        'Projection': {
                            'ProjectionType': 'ALL'
                        }
                    },
                    {
                        'IndexName': 'dealer_id-check_in_id-type-index',
                        'KeySchema': [
                            {
                                'AttributeName': 'dealer_id',
                                'KeyType': 'HASH'
                            },
                            {
                                'AttributeName': 'check_in_id_type',
                                'KeyType': 'RANGE'
                            }
                        ],
                        'Projection': {
                            'ProjectionType': 'ALL'
                        }
                    },
                    {
                        'IndexName': 'dealer_id-planned_start_at-index',
                        'KeySchema': [
                            {
                                'AttributeName': 'dealer_id',
                                'KeyType': 'HASH'
                            },
                            {
                                'AttributeName': 'planned_start_at',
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
    
    def insert_sample_data(self):
        """Insertar datos de ejemplo"""
        print(f"Insertando datos de ejemplo en {self.table_name}")
        
        sample_tasks = [
            {
                'dealer_id': 'D1',
                'task_id': '8e511236-8cbe-4322-9c79-5b7bb91e10ea',
                'appointment_id': 'ee8d3d4b2c4844299da6a183d84fa6d3',
                'type': 'asesor',
                'sub_type': 'recepcion_vehiculo',
                'title': 'Recepción de vehículo - Mazda 3',
                'description': 'Cliente solicita revisión de frenos y cambio de aceite',
                'status': 'pending',
                'priority': 'high',
                'assigned_to': '7116c4f6-a37d-4345-bada-4223e3f8e38a',
                'created_at': '2026-02-10T17:54:44.595180+00:00',
                'due_date': '2026-02-11T09:30:00',
                'planned_at': '2026-02-11T09:00:00',
                'start_at': '2026-02-11T09:00:00',
                'end_at': '2026-02-11T09:30:00',
                'planned_datetime': '2026-02-11T09:00:00',
                'planned_datetime_assigned_to': '2026-02-11T09:00:00#7116c4f6-a37d-4345-bada-4223e3f8e38a',
                'planned_datetime_type': '2026-02-11T09:00:00#asesor',
                'type_start_at': 'asesor#2026-02-11T09:00:00',
                'is_active': True,
                'is_productive': True,
                'color': '#A7F08A'
            },
            {
                'dealer_id': 'D1',
                'task_id': '62ab3c5c-adaf-4f2e-a64e-6c608e6a40cb',
                'appointment_id': 'ee8d3d4b2c4844299da6a183d84fa6d3',
                'type': 'mantenimiento',
                'sub_type': 'servicio_general',
                'title': 'Mantenimiento - Frenos y aceite',
                'description': 'Revisión de frenos y cambio de aceite - Mazda 3',
                'status': 'in_progress',
                'priority': 'medium',
                'assigned_to': 'b234c5d6-e78f-4567-8901-234567890123',
                'created_at': '2026-02-10T17:54:44.595180+00:00',
                'due_date': '2026-02-11T11:00:00',
                'planned_at': '2026-02-11T09:01:00',
                'start_at': '2026-02-11T09:01:00',
                'end_at': '2026-02-11T11:00:00',
                'planned_datetime': '2026-02-11T09:01:00',
                'planned_datetime_assigned_to': '2026-02-11T09:01:00#b234c5d6-e78f-4567-8901-234567890123',
                'planned_datetime_type': '2026-02-11T09:01:00#mantenimiento',
                'type_start_at': 'mantenimiento#2026-02-11T09:01:00',
                'is_active': True,
                'is_productive': True,
                'color': '#FFB347'
            },
            {
                'dealer_id': 'D1',
                'task_id': '11d66bee-952b-4642-8dc2-222a48cda8b9',
                'appointment_id': 'ee8d3d4b2c4844299da6a183d84fa6d3',
                'type': 'entrega_vehiculo',
                'sub_type': 'entrega_final',
                'title': 'Entrega de vehículo - Mazda 3',
                'description': 'Entrega del vehículo al cliente después del servicio',
                'status': 'pending',
                'priority': 'high',
                'assigned_to': '7116c4f6-a37d-4345-bada-4223e3f8e38a',
                'created_at': '2026-02-10T17:54:44.595180+00:00',
                'due_date': '2026-02-11T12:00:00',
                'planned_at': '2026-02-11T11:30:00',
                'start_at': '2026-02-11T11:30:00',
                'end_at': '2026-02-11T12:00:00',
                'planned_datetime': '2026-02-11T11:30:00',
                'planned_datetime_assigned_to': '2026-02-11T11:30:00#7116c4f6-a37d-4345-bada-4223e3f8e38a',
                'planned_datetime_type': '2026-02-11T11:30:00#entrega_vehiculo',
                'type_start_at': 'entrega_vehiculo#2026-02-11T11:30:00',
                'is_active': True,
                'is_productive': True,
                'color': '#87CEEB'
            },
            {
                'dealer_id': 'D2',
                'task_id': 'aa111111-1111-1111-1111-111111111111',
                'appointment_id': 'ff9e4e5c3d5955409eb7b294e95fa7e4',
                'type': 'asesor',
                'sub_type': 'consulta_ventas',
                'title': 'Consulta de ventas - Honda Civic',
                'description': 'Cliente interesado en Honda Civic 2024',
                'status': 'completed',
                'priority': 'medium',
                'assigned_to': 'c345d6e7-f89a-5678-9012-345678901234',
                'created_at': '2026-02-11T08:30:00.000000+00:00',
                'due_date': '2026-02-11T10:00:00',
                'planned_at': '2026-02-11T09:15:00',
                'start_at': '2026-02-11T09:15:00',
                'end_at': '2026-02-11T10:00:00',
                'planned_datetime': '2026-02-11T09:15:00',
                'planned_datetime_assigned_to': '2026-02-11T09:15:00#c345d6e7-f89a-5678-9012-345678901234',
                'planned_datetime_type': '2026-02-11T09:15:00#asesor',
                'type_start_at': 'asesor#2026-02-11T09:15:00',
                'is_active': True,
                'is_productive': True,
                'color': '#98FB98'
            }
        ]
        
        for task in sample_tasks:
            if put_item(self.table_name, task):
                print(f"   Insertado: {task['title']}")
            else:
                print(f"   Error insertando: {task['title']}")
        
        print(f"{len(sample_tasks)} tareas procesadas")
        return True


def main():
    """Función principal para gestionar la tabla task"""
    import sys
    
    if not db_manager.test_connection():
        print("No se puede conectar a DynamoDB Local")
        return
    
    task_table = TaskTable()
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "create":
            task_table.create_table()
        elif command == "insert":
            task_table.insert_sample_data()
        elif command == "scan":
            items = scan_table('task')
            print_items(items, f"Todas las tareas")
        else:
            print("Comandos disponibles: create, insert, scan")
    else:
        print("Tabla TASK")
        print("=========")
        print("Comandos disponibles:")
        print("  python task.py create  - Crear tabla con GSI")
        print("  python task.py insert  - Insertar datos de ejemplo") 
        print("  python task.py scan    - Ver todos los datos")
        print()
        print("Scripts genéricos:")
        print("  python scan_table.py task    - Ver datos")
        print("  python delete_table.py task  - Eliminar tabla")
        print()
        print("GSI disponibles:")
        print("  GSI ORIGINALES (mantenidos):")
        print("  ========================================")
        print("  appointment_id-type-index               - Buscar por appointment_id + type")
        print("  assigned_to_dealer-index                - Buscar por dealer_id + assigned_to") 
        print("  dealer_id-start_at-index                - Buscar por dealer_id + start_at")
        print("  dealer_id-type_start_at-index           - Buscar por dealer_id + type_start_at")
        print("")
        print("  GSI NUEVOS (ordenamiento temporal):")
        print("  ========================================")
        print("  dealer_id-planned_datetime-index                - Todas las actividades por fecha (ordenadas)")
        print("  dealer_id-planned_datetime_assigned_to-index    - Por fecha + usuario específico (ordenadas)")
        print("  dealer_id-planned_datetime_type-index           - Por fecha + tipo de usuario (ordenadas)")
        print("")
        print("  CONSULTAS SOPORTADAS:")
        print("  ?dealer_id=D1&date=2026-02-11                           # Todas las actividades del día")
        print("  ?dealer_id=D1&date=2026-02-11&user_id=7116c4f6...       # Usuario específico")
        print("  ?dealer_id=D1&date=2026-02-11&user_type=asesor          # Tipo de usuario")
        print("")
        print("  ORDEN CRONOLÓGICO GARANTIZADO:")
        print("  9:00 -> 9:01 -> 9:15 -> 11:30 (orden exacto por minutos)")
        print("")
        print("  PARA DISPONIBILIDAD:")
        print("  Consultar actividades del día y calcular gaps entre end_at y start_at")

if __name__ == "__main__":
    main()