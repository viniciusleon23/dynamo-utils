
from db_manager import get_db_connection, db_manager
from operations import scan_table, put_item, get_item, update_item, delete_item, print_items
from botocore.exceptions import ClientError


class MailServiceConfigTable:
    def __init__(self):
        self.table_name = 'mail_service_config'
        self.dynamodb = get_db_connection()
    
    def create_table(self):
        """ Las claves serian template_id (HASH)"""
        
        print(f"Creando tabla: {self.table_name}")
        
        try:
            table = self.dynamodb.create_table(
                TableName=self.table_name,
                KeySchema=[
                    {
                        'AttributeName': 'template_id',
                        'KeyType': 'HASH'  # Partition Key
                    }
                ],
                AttributeDefinitions=[
                    {
                        'AttributeName': 'template_id',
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
    """Función principal para gestionar la tabla mail_service_config"""
    import sys
    
    if not db_manager.test_connection():
        print("No se puede conectar a DynamoDB Local")
        return
    
    mail_service_config_table = MailServiceConfigTable()
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "create":
            mail_service_config_table.create_table()
        elif command == "scan":
            items = scan_table('mail_service_config')
            print_items(items, f"Todos los datos de configuración de correo")
        else:
            print("Comandos disponibles: create, insert, scan")
    else:
        print("Tabla MAIL_SERVICE_CONFIG no existe o no se especificó comando.")
        print("==================")
        print("Comandos disponibles:")
        print("  python mail_service_config.py create  - Crear tabla")
        print("  python mail_service_config.py insert  - Insertar datos de ejemplo") 
        print("  python mail_service_config.py scan    - Ver todos los datos")
        print()
        print("Scripts genéricos:")
        print("  python scan_table.py mail_service_config    - Ver datos")
        print("  python delete_table.py mail_service_config  - Eliminar tabla")

if __name__ == "__main__":
    main()