# APG BI Dashboard - Nueva Arquitectura

## 🏗️ Arquitectura Implementada

Este documento describe la nueva arquitectura escalable implementada para el APG BI Dashboard con autenticación completa, gestión de sesiones por empresa, y sistema de caching con Redis.

## 📋 Características Principales

### ✅ Sistema de Autenticación y Autorización
- **Base de datos PostgreSQL** con modelos completos de usuarios, empresas y perfiles
- **Roles de usuario**: Administrador, Contador, Invitado, Empresa
- **Sistema de permisos granular** por módulos (costos, producción, ventas, sistema)
- **Gestión de sesiones con Redis** para aislamiento por empresa
- **Autenticación segura** con bcrypt para passwords

### ✅ Gestión de Sesiones
- **Redis como backend de sesiones** (DB 0)
- **Aislamiento completo por empresa** - sin cruce de datos
- **Sesiones persistentes** con TTL configurable (8 horas por defecto)
- **Tracking de actividad** y gestión de sesiones múltiples por usuario

### ✅ Sistema de Caching
- **Redis para caching** (DB 1) con estrategias avanzadas
- **Cache por empresa** para aislamiento de datos
- **Invalidación inteligente** por patrones
- **Decoradores para caching automático** de funciones

### ✅ Docker & Orquestación
- **Docker Compose** completo con PostgreSQL, Redis, Nginx
- **Healthchecks** para todos los servicios
- **Volúmenes persistentes** para datos
- **Configuración de desarrollo y producción**

### ✅ Estructura Escalable
- **Separación de responsabilidades** en módulos
- **Middleware de autenticación** reutilizable
- **Scripts de gestión** automatizados
- **Sistema de logging** y monitoreo

## 🗂️ Nueva Estructura del Proyecto

```
apg-bi/
├── 📁 core/                          # Núcleo del sistema
│   ├── session_manager.py           # Gestión de sesiones con Redis
│   ├── auth_middleware.py           # Middleware de autenticación
│   ├── cache_manager.py             # Sistema de caching avanzado
│   ├── components.py                # Componentes base
│   ├── dashboard_factory.py         # Factory de dashboards
│   └── data_manager.py              # Gestión de datos
├── 📁 scripts/                       # Scripts de gestión
│   ├── manage.py                    # Script principal de gestión
│   └── init_db.py                   # Inicialización de base de datos
├── 📁 docker/                        # Configuración Docker
│   ├── redis.conf                   # Configuración Redis
│   ├── postgresql.conf              # Configuración PostgreSQL
│   ├── nginx.conf                   # Configuración Nginx
│   └── init-db/                     # Scripts de inicialización DB
│       ├── 01-init.sql              # Configuración inicial
│       └── 02-seed-data.sql         # Datos de ejemplo
├── models.py                         # Modelos SQLAlchemy mejorados
├── auth.py                          # Sistema de autenticación
├── app.py                           # Aplicación principal actualizada
├── docker-compose.yml               # Orquestación completa
├── requirements.txt                 # Dependencias actualizadas
└── Makefile                         # Comandos de gestión
```

## 🗄️ Esquema de Base de Datos

### Tablas Principales

#### `companies` - Empresas
```sql
- id (PK)
- name (UNIQUE)
- description, email, phone, address, website
- created_at, updated_at, is_active
```

#### `users` - Usuarios
```sql
- id (PK)
- username (UNIQUE), email (UNIQUE)
- password_hash (bcrypt)
- company_id (FK → companies.id)
- role (ENUM: admin, contador, invitado, empresa)
- is_active, is_admin
- created_at, updated_at, last_login
```

#### `user_profiles` - Perfiles de Usuario
```sql
- id (PK)
- user_id (FK → users.id, UNIQUE)
- first_name, last_name, phone
- position, department
- avatar_url, bio, birth_date, hire_date
- created_at, updated_at
```

#### `user_sessions` - Sesiones de Usuario
```sql
- id (PK)
- session_id (UNIQUE)
- user_id (FK → users.id)
- company_id (FK → companies.id)
- ip_address, user_agent
- created_at, last_activity, expires_at
- is_active
```

#### `permissions` - Permisos del Sistema
```sql
- id (PK)
- name (UNIQUE)
- description, module, action
- created_at
```

#### `role_permissions` - Permisos por Rol
```sql
- id (PK)
- role (ENUM)
- permission_id (FK → permissions.id)
- company_id (FK → companies.id, nullable)
- created_at
```

## 🔐 Sistema de Roles y Permisos

### Roles Disponibles
- **ADMIN**: Acceso completo a todo el sistema
- **CONTADOR**: Acceso a costos, producción, ventas (read/write)
- **EMPRESA**: Acceso a todos los módulos de negocio (read/write)
- **INVITADO**: Solo lectura en módulos principales

### Módulos y Acciones
- **Módulos**: `costos`, `produccion`, `ventas`, `sistema`, `usuarios`
- **Acciones**: `read`, `write`, `delete`, `admin`

### Permisos por Rol
```python
ADMIN: Todos los permisos
CONTADOR: costos.*, produccion.*, ventas.* (read/write), usuarios.read
EMPRESA: costos.*, produccion.*, ventas.*, sistema.read (read/write)
INVITADO: costos.read, produccion.read, ventas.read
```

## 🚀 Guía de Instalación y Uso

### 1. Configuración Inicial
```bash
# Clonar y configurar
git clone <repository>
cd apg-bi

# Configuración automática
python scripts/manage.py setup
# o usando Make
make setup
```

### 2. Inicializar Base de Datos
```bash
# Crear tablas y datos de ejemplo
python scripts/init_db.py

# Para resetear completamente
python scripts/init_db.py --reset
```

### 3. Iniciar Servicios
```bash
# Usando script de gestión
python scripts/manage.py start

# Usando Make
make start

# Con servicios de monitoreo
make start-monitoring
```

### 4. Acceder al Sistema
- **Dashboard**: http://localhost:8777
- **pgAdmin**: http://localhost:8080 (admin@apg.com / admin123)
- **Redis Commander**: http://localhost:8081 (admin / admin123)

### 5. Usuarios de Prueba
```
admin / password123      (Administrador)
contador / password123   (Contador)
empresa / password123    (Empresa)
invitado / password123   (Invitado)
```

## 🛠️ Comandos de Gestión

### Scripts Python
```bash
# Gestión general
python scripts/manage.py setup|start|stop|status|logs|backup|restore|clean

# Base de datos
python scripts/init_db.py [--reset] [--verbose]
```

### Makefile
```bash
make help              # Ver todos los comandos
make setup             # Configuración inicial
make start             # Iniciar servicios
make stop              # Detener servicios
make logs              # Ver logs
make backup            # Backup de BD
make clean             # Limpiar sistema
make health            # Verificar salud
```

## 🔧 API Endpoints

### Autenticación
```http
POST /login              # Iniciar sesión
POST /logout             # Cerrar sesión
POST /register           # Registrar usuario
GET  /session            # Información de sesión actual
```

### Gestión
```http
GET  /companies          # Empresas del usuario
GET  /health             # Health check del sistema
```

### Headers de Autenticación
```http
# Cookie (recomendado)
Cookie: session_id=<session_id>

# Header Authorization
Authorization: Bearer <session_id>
```

## 🗃️ Redis - Estructura de Datos

### Base de Datos 0 - Sesiones
```
session:<session_id>                 # Datos de sesión
user_sessions:<user_id>              # Lista de sesiones del usuario
company_data:<company_id>            # Cache de datos de empresa
```

### Base de Datos 1 - Cache
```
data:company_<id>:<key>              # Cache de datos por empresa
query:company_<id>:<query_hash>      # Cache de consultas
user:company_<id>:<user_id>          # Cache de datos de usuario
dashboard:company_<id>:<dashboard>   # Cache de dashboards
```

## 🔒 Seguridad Implementada

### Autenticación
- **Passwords hasheados** con bcrypt
- **Sesiones seguras** con TTL y tracking
- **Cookies HTTPOnly** y Secure
- **Validación de IP y User-Agent**

### Autorización
- **Middleware de permisos** por endpoint
- **Aislamiento por empresa** en todos los datos
- **Decoradores de autorización** reutilizables
- **Validación de roles** en tiempo real

### Datos
- **Aislamiento completo** por empresa en cache y sesiones
- **Invalidación automática** de cache al cambiar datos
- **Audit trail** opcional en base de datos
- **Backup automático** configurable

## 📊 Monitoreo y Logging

### Health Checks
- **Aplicación**: http://localhost:8777/health
- **Base de datos**: Verificación de conexión
- **Redis**: Verificación de ping y estadísticas

### Logs
```bash
# Ver logs en tiempo real
make logs

# Logs específicos
make logs-app    # Solo aplicación
make logs-db     # Solo PostgreSQL
make logs-redis  # Solo Redis
```

### Métricas de Redis
- Sesiones activas por empresa
- Hit rate del cache
- Uso de memoria
- Estadísticas por prefijo

## 🔄 Estrategias de Caching

### Cache Automático
```python
@cache_result(ttl=3600, prefix='data')
def expensive_query(company_id, params):
    # Función que se cachea automáticamente
    pass

@invalidate_cache_on_change(['user_*', 'company_*'])
def update_user_data(user_id, company_id, data):
    # Invalida cache automáticamente al cambiar datos
    pass
```

### Cache Manual
```python
cache_manager = get_cache_manager()

# Guardar
cache_manager.set('key', data, ttl=3600, company_id=123)

# Obtener
data = cache_manager.get('key', company_id=123)

# Invalidar por patrón
cache_manager.invalidate_pattern('user_*', company_id=123)
```

## 🚀 Escalabilidad

### Horizontal
- **Redis Cluster** para múltiples nodos
- **PostgreSQL Read Replicas** para consultas
- **Load Balancer** con Nginx
- **Separación de servicios** por contenedores

### Vertical
- **Connection Pooling** en PostgreSQL
- **Memory management** optimizado en Redis
- **Query optimization** con índices
- **Async operations** donde sea posible

## 📝 Próximos Pasos

### Funcionalidades Pendientes
1. **Dashboard personalizable** por empresa
2. **Reportes automáticos** por email
3. **API REST completa** para integraciones
4. **Websockets** para actualizaciones en tiempo real
5. **Exportación de datos** en múltiples formatos

### Mejoras Técnicas
1. **Tests unitarios** y de integración
2. **CI/CD pipeline** automatizado
3. **Monitoring avanzado** con Prometheus
4. **SSL/TLS** en producción
5. **Backup automático** a S3/similar

## 🤝 Contribución

Para contribuir al proyecto:

1. Crea un branch para tu feature
2. Implementa los cambios con tests
3. Ejecuta `make lint` y `make test`
4. Crea un Pull Request

## 📞 Soporte

Para soporte técnico o preguntas sobre la arquitectura:

- 📧 Email: soporte@apg.com
- 📚 Documentación: /docs
- 🐛 Issues: GitHub Issues

---

**APG BI Dashboard v2.0** - Arquitectura escalable con autenticación completa y gestión de sesiones por empresa.
