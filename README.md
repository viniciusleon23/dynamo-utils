# DynamoDB Local - Sistema Modular

Sistema completo para gestión de DynamoDB Local con arquitectura modular y escalable.

## 🚀 Setup Rápido

### 1. Levantar Servicios
```bash
# Iniciar DynamoDB Local y Admin UI
docker compose up -d

# Verificar que los servicios estén ejecutándose
docker compose ps
```

### 2. Configurar Python
```bash
# Instalar dependencias
pip install -r requirements.txt

# Verificar conexión
python main.py
```

### 3. Crear Tablas del Sistema
```bash
# Crear tabla task (con GSI para consultas avanzadas)
python task.py create
python task.py insert

# Crear tabla appointments (estructura simple)
python appointments.py create
python appointments.py insert

# Verificar que todo esté creado
python list_tables.py
```

## 📋 Servicios Incluidos

- **DynamoDB Local** (puerto 1001): Base de datos NoSQL local
- **DynamoDB Admin UI** (puerto 1002): Interfaz web para gestión visual

## 🏗️ Arquitectura Modular

### Archivos Base
- **`db_manager.py`** - Gestión centralizada de conexión
- **`operations.py`** - Operaciones CRUD genéricas reutilizables
- **`main.py`** - Dashboard principal del sistema

### Definiciones de Tablas
- **`task.py`** - Tabla de tareas con GSI optimizados
- **`appointments.py`** - Tabla de citas (estructura simple)

### Scripts Operativos 
- **`list_tables.py`** - Ver todas las tablas e información
- **`scan_table.py`** - Visualizar datos de cualquier tabla
- **`delete_table.py`** - Eliminar tablas con confirmación

## 🔧 Comandos Principales

### Sistema General
```bash
python main.py              # Dashboard y estado del sistema
python list_tables.py       # Ver todas las tablas disponibles
```

### Gestión por Tabla Específica
```bash
# Tabla TASK (con GSI)
python task.py               # Ver comandos disponibles
python task.py create        # Crear tabla con índices
python task.py insert        # Datos de ejemplo
python task.py scan          # Ver datos

# Tabla APPOINTMENTS  
python appointments.py       # Ver comandos disponibles
python appointments.py create # Crear tabla simple
python appointments.py insert # Datos de ejemplo
python appointments.py scan   # Ver datos
```

### Scripts Genéricos (Cualquier Tabla)
```bash
# Ver datos
python scan_table.py [tabla]              # Todos los datos
python scan_table.py [tabla] --limit 10   # Con límite

# Gestión de tablas
python delete_table.py [tabla]            # Eliminar (con confirmación)
python delete_table.py [tabla] --force    # Eliminar sin confirmar
```

## 📊 Estructura de Tablas

### Task Table
**Claves:** `dealer_id` (PK) + `task_id` (SK)

**GSI Disponibles:**
- **AssignedToIndex**: `assigned_to` + `due_date` (tareas por persona)
- **StatusIndex**: `status` + `priority` (tareas por estado)  
- **DealerStatusIndex**: `dealer_id` + `status` (tareas por dealer y estado)

**Campos:** title, description, status, priority, assigned_to, due_date, created_at

### Appointments Table  
**Claves:** `dealer_id` (PK) + `appointment_date#appointment_id` (SK)

**Sin GSI** (estructura optimizada para simplicidad)

**Campos:** customer_id, customer_name, customer_phone, customer_email, appointment_type, vehicle_of_interest, appointment_status, appointment_time, sales_rep, notes, created_at

## 🌐 Interfaces Web

- **DynamoDB Admin UI**: http://localhost:1002
- **DynamoDB Local endpoint**: http://localhost:1001

## 💡 Agregar Nueva Tabla

1. **Crear archivo** `nueva_tabla.py` basado en el patrón:
```python
#!/usr/bin/env python3
"""
Tabla NUEVA_TABLA - Definición y gestión
"""

from db_manager import get_db_connection, db_manager
from operations import scan_table, put_item, print_items
from botocore.exceptions import ClientError

class NuevaTablaTable:
    def __init__(self):
        self.table_name = 'nueva_tabla'
        self.dynamodb = get_db_connection()
    
    def create_table(self):
        # Definir esquema con KeySchema, AttributeDefinitions
        # Agregar GSI si son necesarios
        pass
    
    def insert_sample_data(self):
        # Datos de ejemplo usando put_item()
        pass

def main():
    # Lógica de comandos create, insert, scan
    pass

if __name__ == "__main__":
    main()
```

2. **Los scripts genéricos funcionan automáticamente** con la nueva tabla
3. **Actualizar `main.py`** para incluir la nueva tabla en la ayuda

## 🔍 Ejemplos de Uso

### Setup Completo desde Cero
```bash
# 1. Levantar servicios
docker compose up -d

# 2. Instalar dependencias  
pip install -r requirements.txt

# 3. Verificar conexión
python main.py

# 4. Crear todas las tablas
python task.py create && python task.py insert
python appointments.py create && python appointments.py insert

# 5. Verificar todo funcionando
python list_tables.py
```

### Operaciones Cotidianas
```bash
# Ver estado general
python main.py

# Ver datos de una tabla específica  
python scan_table.py task --limit 5

# Agregar datos nuevos (usar directamente las clases)
python -c "from task import TaskTable; t=TaskTable(); t.insert_sample_data()"

# Limpiar y recrear tabla
python delete_table.py task --force
python task.py create
```

## 🐛 Troubleshooting

### Error de conexión
```bash
# Verificar servicios
docker compose ps

# Ver logs si hay problemas
docker compose logs dynamodb

# Reiniciar servicios
docker compose down && docker compose up -d
```

### Puerto ocupado  
```bash
# Verificar qué usa los puertos
lsof -i :1001
lsof -i :1002

# Cambiar puertos en docker-compose.yml y .env si necesario
```

### Reset completo
```bash
# Eliminar todo y empezar de nuevo
docker compose down -v
docker compose up -d
python main.py
python task.py create && python task.py insert
python appointments.py create && python appointments.py insert
```

## 📚 Recursos

- [Documentación DynamoDB](https://docs.aws.amazon.com/dynamodb/)
- [Boto3 DynamoDB Guide](https://boto3.amazonaws.com/v1/documentation/api/latest/guide/dynamodb.html)
- [DynamoDB Local](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/DynamoDBLocal.html)
- [Admin UI GitHub](https://github.com/aaronshaf/dynamodb-admin)