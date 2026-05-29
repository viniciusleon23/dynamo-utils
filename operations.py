#!/usr/bin/env python3
"""
Operaciones CRUD Genéricas para DynamoDB
Funciones reutilizables para cualquier tabla
"""

from db_manager import get_db_connection, get_db_client
from botocore.exceptions import ClientError
import json

def scan_table(table_name, limit=None):
    """
    Hacer scan completo de una tabla
    
    Args:
        table_name (str): Nombre de la tabla
        limit (int): Límite de items a retornar
        
    Returns:
        list: Lista de items encontrados
    """
    dynamodb = get_db_connection()
    
    try:
        table = dynamodb.Table(table_name)
        
        if limit:
            response = table.scan(Limit=limit)
        else:
            response = table.scan()
        
        items = response.get('Items', [])
        
        # Continuar scan si hay más datos (paginación)
        while 'LastEvaluatedKey' in response and not limit:
            response = table.scan(ExclusiveStartKey=response['LastEvaluatedKey'])
            items.extend(response.get('Items', []))
        
        return items
        
    except ClientError as e:
        print(f"Error haciendo scan de {table_name}: {e}")
        return []

def get_item(table_name, key):
    """
    Obtener un item específico por su clave
    
    Args:
        table_name (str): Nombre de la tabla
        key (dict): Clave del item
        
    Returns:
        dict: Item encontrado o None
    """
    dynamodb = get_db_connection()
    
    try:
        table = dynamodb.Table(table_name)
        response = table.get_item(Key=key)
        return response.get('Item')
        
    except ClientError as e:
        print(f"Error obteniendo item de {table_name}: {e}")
        return None

def put_item(table_name, item):
    """
    Insertar o actualizar un item
    
    Args:
        table_name (str): Nombre de la tabla
        item (dict): Item a insertar
        
    Returns:
        bool: True si fue exitoso
    """
    dynamodb = get_db_connection()
    
    try:
        table = dynamodb.Table(table_name)
        table.put_item(Item=item)
        return True
        
    except ClientError as e:
        print(f"Error insertando item en {table_name}: {e}")
        return False

def delete_item(table_name, key):
    """
    Eliminar un item específico
    
    Args:
        table_name (str): Nombre de la tabla
        key (dict): Clave del item a eliminar
        
    Returns:
        bool: True si fue exitoso
    """
    dynamodb = get_db_connection()
    
    try:
        table = dynamodb.Table(table_name)
        table.delete_item(Key=key)
        return True
        
    except ClientError as e:
        print(f"Error eliminando item de {table_name}: {e}")
        return False

def update_item(table_name, key, update_expression, expression_values, expression_names=None):
    """
    Actualizar un item específico
    
    Args:
        table_name (str): Nombre de la tabla
        key (dict): Clave del item
        update_expression (str): Expresión de actualización
        expression_values (dict): Valores para la expresión
        expression_names (dict): Nombres de atributos (opcional)
        
    Returns:
        dict: Respuesta de la actualización o None
    """
    dynamodb = get_db_connection()
    
    try:
        table = dynamodb.Table(table_name)
        
        kwargs = {
            'Key': key,
            'UpdateExpression': update_expression,
            'ExpressionAttributeValues': expression_values,
            'ReturnValues': 'UPDATED_NEW'
        }
        
        if expression_names:
            kwargs['ExpressionAttributeNames'] = expression_names
        
        response = table.update_item(**kwargs)
        return response
        
    except ClientError as e:
        print(f"Error actualizando item en {table_name}: {e}")
        return None

def query_table(table_name, key_condition_expression, expression_values, limit=None):
    """
    Hacer query en una tabla
    
    Args:
        table_name (str): Nombre de la tabla
        key_condition_expression (str): Condición de consulta
        expression_values (dict): Valores para la condición
        limit (int): Límite de resultados
        
    Returns:
        list: Items encontrados
    """
    dynamodb = get_db_connection()
    
    try:
        table = dynamodb.Table(table_name)
        
        kwargs = {
            'KeyConditionExpression': key_condition_expression,
            'ExpressionAttributeValues': expression_values
        }
        
        if limit:
            kwargs['Limit'] = limit
        
        response = table.query(**kwargs)
        return response.get('Items', [])
        
    except ClientError as e:
        print(f"Error haciendo query en {table_name}: {e}")
        return []

def print_items(items, title="Items encontrados"):
    """
    Imprimir items de forma legible
    
    Args:
        items (list): Lista de items
        title (str): Título para mostrar
    """
    print(f"\n{title}:")
    print("=" * len(title))
    
    if not items:
        print("   No se encontraron items")
        return
    
    print(f"   Total: {len(items)} items\n")
    
    for i, item in enumerate(items, 1):
        print(f"   [{i}] {json.dumps(item, indent=6, default=str, ensure_ascii=False)}")
        print()

def table_info(table_name):
    """
    Mostrar información básica de una tabla
    
    Args:
        table_name (str): Nombre de la tabla
    """
    client = get_db_client()
    
    try:
        response = client.describe_table(TableName=table_name)
        table_desc = response['Table']
        
        print(f"\nInformación de tabla: {table_name}")
        print("=" * 40)
        print(f"   Estado: {table_desc['TableStatus']}")
        print(f"   Creada: {table_desc['CreationDateTime']}")
        print(f"   Elementos: {table_desc.get('ItemCount', 'N/A')}")
        
        print("\n   Esquema de claves:")
        for key in table_desc['KeySchema']:
            key_type = "Partition Key" if key['KeyType'] == 'HASH' else "Sort Key"
            print(f"      {key['AttributeName']} ({key_type})")
        
        # Mostrar GSI si existen
        if 'GlobalSecondaryIndexes' in table_desc:
            print("\n   Índices Secundarios Globales:")
            for gsi in table_desc['GlobalSecondaryIndexes']:
                print(f"      {gsi['IndexName']}")
        
    except ClientError as e:
        print(f"Error obteniendo información de {table_name}: {e}")