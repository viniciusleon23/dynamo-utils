#!/usr/bin/env python3
"""
DynamoDB Connection Manager
Manejo centralizado de la conexión con DynamoDB Local
"""

import boto3
from botocore.exceptions import ClientError, EndpointConnectionError
import os
from dotenv import load_dotenv
import time

# Cargar variables de entorno
load_dotenv()

class DynamoDBManager:
    def __init__(self):
        """Inicializar cliente DynamoDB Local"""
        self.endpoint_url = os.getenv('DYNAMODB_ENDPOINT', 'http://localhost:1001')
        self.region = os.getenv('AWS_REGION', 'us-east-1')
        
        # Configurar cliente para DynamoDB Local
        self.dynamodb = boto3.resource(
            'dynamodb',
            endpoint_url=self.endpoint_url,
            region_name=self.region,
            aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID', 'dummy'),
            aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY', 'dummy')
        )
        
        self.client = boto3.client(
            'dynamodb',
            endpoint_url=self.endpoint_url,
            region_name=self.region,
            aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID', 'dummy'),
            aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY', 'dummy')
        )
    
    def test_connection(self, max_retries=5):
        """
        Verificar conexión con DynamoDB Local
        
        Args:
            max_retries (int): Número máximo de reintentos
            
        Returns:
            bool: True si la conexión es exitosa
        """
        print(f"Probando conexión con DynamoDB Local en {self.endpoint_url}")
        
        for attempt in range(max_retries):
            try:
                # Intentar listar tablas existentes
                response = self.client.list_tables()
                print(f"Conexión exitosa!")
                print(f"Tablas existentes: {response.get('TableNames', [])}")
                return True
                
            except EndpointConnectionError:
                print(f"Intento {attempt + 1}/{max_retries}: No se puede conectar al endpoint")
                if attempt < max_retries - 1:
                    print("Esperando 3 segundos antes del siguiente intento...")
                    time.sleep(3)
                    
            except ClientError as e:
                print(f"Error del cliente DynamoDB: {e}")
                return False
                
            except Exception as e:
                print(f"Error inesperado: {e}")
                return False
        
        print(f"No se pudo establecer conexión después de {max_retries} intentos")
        print("Asegúrate de que DynamoDB Local esté ejecutándose:")
        print("   docker compose up -d dynamodb")
        return False
    
    def get_service_info(self):
        """Obtener información del servicio DynamoDB Local"""
        return {
            'endpoint': self.endpoint_url,
            'region': self.region,
            'admin_ui': f"http://localhost:{os.getenv('ADMIN_UI_PORT', '1002')}",
            'status': 'Connected' if self.test_connection() else 'Disconnected'
        }
    
    def list_tables(self):
        """Listar todas las tablas"""
        try:
            response = self.client.list_tables()
            return response.get('TableNames', [])
        except ClientError as e:
            print(f"Error listando tablas: {e}")
            return []
    
    def table_exists(self, table_name):
        """Verificar si una tabla existe"""
        tables = self.list_tables()
        return table_name in tables

# Instancia global del manager
db_manager = DynamoDBManager()

def get_db_connection():
    """Obtener conexión a DynamoDB"""
    return db_manager.dynamodb

def get_db_client():
    """Obtener cliente DynamoDB"""
    return db_manager.client

if __name__ == "__main__":
    print("Verificando conexión con DynamoDB Local")
    print("=" * 50)
    
    if db_manager.test_connection():
        print("\nInformación del servicio:")
        info = db_manager.get_service_info()
        for key, value in info.items():
            print(f"   {key.capitalize()}: {value}")
        
        print(f"\nTablas disponibles: {db_manager.list_tables()}")
        print("Sistema listo para usar!")
    else:
        print("\nPara iniciar el servicio ejecuta:")
        print("   docker compose up -d")