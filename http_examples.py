#!/usr/bin/env python3
"""
Ejemplos de peticiones HTTP directas a DynamoDB Local
Muestra cómo hacer requests sin usar boto3
"""

import requests
import json
import hmac
import hashlib
import urllib.parse
from datetime import datetime


class DynamoDBHTTPClient:
    def __init__(self, endpoint="http://localhost:1001"):
        self.endpoint = endpoint
        self.access_key = "dummy"
        self.secret_key = "dummy"
        self.region = "us-east-1"
        self.service = "dynamodb"
    
    def _sign_request(self, method, url, headers, payload):
        """Firmar request para AWS (simplificado para DynamoDB Local)"""
        # Para DynamoDB Local, podemos usar credenciales dummy sin firma real
        headers.update({
            'Authorization': f'AWS4-HMAC-SHA256 Credential={self.access_key}/20240210/{self.region}/{self.service}/aws4_request',
            'X-Amz-Date': datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')
        })
        return headers
    
    def list_tables(self):
        """Listar tablas usando HTTP directo"""
        print("=== Listar Tablas ===")
        
        headers = {
            'Content-Type': 'application/x-amz-json-1.0',
            'X-Amz-Target': 'DynamoDB_20120810.ListTables'
        }
        
        headers = self._sign_request('POST', self.endpoint, headers, '{}')
        
        response = requests.post(self.endpoint, headers=headers, data='{}')
        
        print(f"Status: {response.status_code}")
        print(f"Response: {response.text}")
        return response.json() if response.status_code == 200 else None
    
    def put_item(self, table_name, item):
        """Insertar item usando HTTP directo"""
        print(f"=== Insertar Item en {table_name} ===")
        
        # Convertir item a formato DynamoDB
        dynamodb_item = self._convert_to_dynamodb_format(item)
        
        payload = {
            'TableName': table_name,
            'Item': dynamodb_item
        }
        
        headers = {
            'Content-Type': 'application/x-amz-json-1.0',
            'X-Amz-Target': 'DynamoDB_20120810.PutItem'
        }
        
        headers = self._sign_request('POST', self.endpoint, headers, json.dumps(payload))
        
        response = requests.post(self.endpoint, headers=headers, data=json.dumps(payload))
        
        print(f"Status: {response.status_code}")
        print(f"Request: {json.dumps(payload, indent=2)}")
        print(f"Response: {response.text}")
        return response.status_code == 200
    
    def get_item(self, table_name, key):
        """Obtener item usando HTTP directo"""
        print(f"=== Obtener Item de {table_name} ===")
        
        # Convertir clave a formato DynamoDB
        dynamodb_key = self._convert_to_dynamodb_format(key)
        
        payload = {
            'TableName': table_name,
            'Key': dynamodb_key
        }
        
        headers = {
            'Content-Type': 'application/x-amz-json-1.0',
            'X-Amz-Target': 'DynamoDB_20120810.GetItem'
        }
        
        headers = self._sign_request('POST', self.endpoint, headers, json.dumps(payload))
        
        response = requests.post(self.endpoint, headers=headers, data=json.dumps(payload))
        
        print(f"Status: {response.status_code}")
        print(f"Response: {response.text}")
        return response.json() if response.status_code == 200 else None
    
    def _convert_to_dynamodb_format(self, item):
        """Convertir item Python a formato DynamoDB"""
        dynamodb_item = {}
        
        for key, value in item.items():
            if isinstance(value, str):
                dynamodb_item[key] = {'S': value}
            elif isinstance(value, (int, float)):
                dynamodb_item[key] = {'N': str(value)}
            elif isinstance(value, bool):
                dynamodb_item[key] = {'BOOL': value}
            elif isinstance(value, dict):
                # Para objetos anidados, usar formato Map
                dynamodb_item[key] = {'M': self._convert_to_dynamodb_format(value)}
            elif isinstance(value, list):
                # Para listas
                dynamodb_item[key] = {'L': [self._convert_single_value(v) for v in value]}
            else:
                # Por defecto, tratar como string
                dynamodb_item[key] = {'S': str(value)}
        
        return dynamodb_item
    
    def _convert_single_value(self, value):
        """Convertir un valor individual a formato DynamoDB"""
        if isinstance(value, str):
            return {'S': value}
        elif isinstance(value, (int, float)):
            return {'N': str(value)}
        elif isinstance(value, bool):
            return {'BOOL': value}
        else:
            return {'S': str(value)}


def test_http_operations():
    """Probar operaciones HTTP con DynamoDB Local"""
    client = DynamoDBHTTPClient()
    
    # 1. Listar tablas
    tables = client.list_tables()
    
    if tables and 'task' in tables.get('TableNames', []):
        # 2. Insertar una nueva tarea
        new_task = {
            'dealer_id': 'dealer003',
            'task_id': 'task_2024_003',
            'title': 'Revisar documentación',
            'description': 'Actualizar manuales de procedimientos',
            'status': 'pending',
            'priority': 'low',
            'assigned_to': 'Luis Rodriguez'
        }
        
        success = client.put_item('task', new_task)
        
        if success:
            # 3. Recuperar la tarea insertada
            key = {
                'dealer_id': 'dealer003',
                'task_id': 'task_2024_003'
            }
            
            result = client.get_item('task', key)
            
            if result and 'Item' in result:
                print("\n=== Tarea Recuperada ===")
                item = result['Item']
                print(f"Titulo: {item['title']['S']}")
                print(f"Estado: {item['status']['S']}")
                print(f"Asignado a: {item['assigned_to']['S']}")
        
    else:
        print("La tabla 'task' no existe. Ejecuta primero: python task.py create")


def show_curl_examples():
    """Mostrar ejemplos de curl equivalentes"""
    print("\n" + "="*60)
    print("EJEMPLOS DE CURL EQUIVALENTES")
    print("="*60)
    
    print("\n1. Listar tablas:")
    print("""curl -X POST http://localhost:1001 \\
  -H "Content-Type: application/x-amz-json-1.0" \\
  -H "X-Amz-Target: DynamoDB_20120810.ListTables" \\
  -H "Authorization: AWS4-HMAC-SHA256 Credential=dummy/20240210/us-east-1/dynamodb/aws4_request" \\
  -d '{}'""")
    
    print("\n2. Insertar item:")
    insert_payload = {
        "TableName": "task",
        "Item": {
            "dealer_id": {"S": "dealer999"},
            "task_id": {"S": "task_http_001"},
            "title": {"S": "Tarea desde HTTP"},
            "status": {"S": "pending"}
        }
    }
    
    print(f"""curl -X POST http://localhost:1001 \\
  -H "Content-Type: application/x-amz-json-1.0" \\
  -H "X-Amz-Target: DynamoDB_20120810.PutItem" \\
  -H "Authorization: AWS4-HMAC-SHA256 Credential=dummy/20240210/us-east-1/dynamodb/aws4_request" \\
  -d '{json.dumps(insert_payload)}'""")
    
    print("\n3. Obtener item:")
    get_payload = {
        "TableName": "task",
        "Key": {
            "dealer_id": {"S": "dealer999"},
            "task_id": {"S": "task_http_001"}
        }
    }
    
    print(f"""curl -X POST http://localhost:1001 \\
  -H "Content-Type: application/x-amz-json-1.0" \\
  -H "X-Amz-Target: DynamoDB_20120810.GetItem" \\
  -H "Authorization: AWS4-HMAC-SHA256 Credential=dummy/20240210/us-east-1/dynamodb/aws4_request" \\
  -d '{json.dumps(get_payload)}'""")


if __name__ == "__main__":
    print("Probando operaciones HTTP directas con DynamoDB Local")
    print("="*60)
    
    test_http_operations()
    show_curl_examples()
    
    print(f"\n{'='*60}")
    print("NOTA: Es más fácil y recomendado usar boto3 como en main.py y task.py")
    print("Estos ejemplos son solo para mostrar la API REST subyacente.")