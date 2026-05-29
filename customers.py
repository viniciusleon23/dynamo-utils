


from db_manager import get_db_connection, db_manager
from operations import scan_table, put_item, get_item, update_item, delete_item, print_items
from botocore.exceptions import ClientError


class CustomersTable:
    def __init__(self):
        self.table_name = 'customers'
        self.dynamodb = get_db_connection()
    
    def create_table(self):
        """ Las claves serian car_brand (HASH) y customer_id#car_vin (RANGE) """
        
        print(f"Creando tabla: {self.table_name}")
        
        try:
            table = self.dynamodb.create_table(
                TableName=self.table_name,
                KeySchema=[
                    {
                        'AttributeName': 'car_brand',
                        'KeyType': 'HASH'  # Partition Key
                    },
                    {
                        'AttributeName': 'customer_id#car_vin',
                        'KeyType': 'RANGE'  # Sort Key (clave compuesta)
                    }
                ],
                AttributeDefinitions=[
                    {
                        'AttributeName': 'car_brand',
                        'AttributeType': 'S'
                    },
                    {
                        'AttributeName': 'customer_id#car_vin',
                        'AttributeType': 'S'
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
    """Función principal para gestionar la tabla customers"""
    import sys
    
    if not db_manager.test_connection():
        print("No se puede conectar a DynamoDB Local")
        return
    
    customers_table = CustomersTable()
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "create":
            customers_table.create_table()
        elif command == "scan":
            items = scan_table('customers')
            print_items(items, f"Todos los clientes")
        else:
            print("Comandos disponibles: create, insert, scan")
    else:
        print("Tabla CUSTOMERS no existe o no se especificó comando.")
        print("==================")
        print("Comandos disponibles:")
        print("  python customers.py create  - Crear tabla")
        print("  python customers.py insert  - Insertar datos de ejemplo") 
        print("  python customers.py scan    - Ver todos los datos")
        print()
        print("Scripts genéricos:")
        print("  python scan_table.py customers    - Ver datos")
        print("  python delete_table.py customers  - Eliminar tabla")

if __name__ == "__main__":
    main()