#!/usr/bin/env python3
"""
Clear Table Data - Elimina todos los items de una tabla sin borrar la tabla
Soporta DynamoDB Local y AWS producción.

Uso: python clear_table_data.py [nombre_tabla] [--force] [--region REGION]

Ejemplos:
  python clear_table_data.py MiTabla                        # DynamoDB Local
  python clear_table_data.py MiTabla --aws                  # AWS (región por defecto)
  python clear_table_data.py MiTabla --aws --region us-east-1
"""

import sys
import boto3
from botocore.exceptions import ClientError


def build_dynamodb(use_aws=False, region='us-east-1'):
    """Crear recurso DynamoDB según el entorno."""
    if use_aws:
        return boto3.resource('dynamodb', region_name=region)
    # DynamoDB Local
    import os
    from dotenv import load_dotenv
    load_dotenv()
    endpoint = os.getenv('DYNAMODB_ENDPOINT', 'http://localhost:1001')
    return boto3.resource(
        'dynamodb',
        endpoint_url=endpoint,
        region_name=region,
        aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID', 'dummy'),
        aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY', 'dummy'),
    )


def clear_table_data(table_name, dynamodb, force=False):
    """
    Eliminar todos los items de una tabla conservando la estructura.

    Args:
        table_name (str): Nombre de la tabla
        dynamodb: Recurso boto3 DynamoDB
        force (bool): Eliminar sin pedir confirmación

    Returns:
        bool: True si fue exitoso
    """
    if not force:
        print(f"ADVERTENCIA: Estás a punto de eliminar TODOS los datos de '{table_name}'")
        print("La tabla se conservará pero quedará vacía. Esta acción NO se puede deshacer.")
        response = input("¿Estás seguro? Escribe 'confirmar' para continuar: ")
        if response.lower() != 'confirmar':
            print("Operación cancelada")
            return False

    try:
        table = dynamodb.Table(table_name)
        table.load()  # Verifica que la tabla exista y carga key_schema

        key_names = [ks['AttributeName'] for ks in table.key_schema]

        print(f"\nEscaneando tabla '{table_name}'...")

        scan_kwargs = {}
        total_deleted = 0

        while True:
            response = table.scan(**scan_kwargs)
            items = response.get('Items', [])

            if not items:
                break

            print(f"  Eliminando lote de {len(items)} items...")

            with table.batch_writer() as batch:
                for item in items:
                    key = {k: item[k] for k in key_names}
                    batch.delete_item(Key=key)

            total_deleted += len(items)

            last_key = response.get('LastEvaluatedKey')
            if not last_key:
                break
            scan_kwargs['ExclusiveStartKey'] = last_key

        print(f"\nSe eliminaron {total_deleted} items de la tabla '{table_name}'")
        print(f"La tabla '{table_name}' sigue activa y vacía")
        return True

    except ClientError as e:
        code = e.response['Error']['Code']
        if code == 'ResourceNotFoundException':
            print(f"La tabla '{table_name}' no existe")
        else:
            print(f"Error eliminando datos: {e}")
        return False
    except Exception as e:
        print(f"Error inesperado: {e}")
        return False


def main():
    args = sys.argv[1:]

    if not args or '--help' in args or '-h' in args:
        print(__doc__)
        return

    table_name = args[0]
    force = '--force' in args
    use_aws = '--aws' in args

    region = 'us-east-1'
    if '--region' in args:
        idx = args.index('--region')
        if idx + 1 < len(args):
            region = args[idx + 1]

    dynamodb = build_dynamodb(use_aws=use_aws, region=region)
    env_label = f"AWS ({region})" if use_aws else "DynamoDB Local"
    print(f"Conectando a {env_label}...")

    clear_table_data(table_name, dynamodb, force=force)


if __name__ == '__main__':
    main()
