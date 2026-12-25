# J&G Mesa de Ayuda TI · Backend

## Requisitos

- Docker y Docker Compose

## Instalación

```bash
git clone <url-del-repositorio> ict_helpdesk_backend
cd ict_helpdesk_backend
cp .env.example .env
```

Completar en `.env`: `POSTGRES_PASSWORD`, `SUPERVISOR_EMAIL`, `SUPERVISOR_PASSWORD`.

```bash
docker compose up --build -d
```

## Verificación

```bash
curl http://localhost:8000/api/health/
```

## Iniciar sesión

```bash
curl -X POST http://localhost:8000/api/auth/login/ -H "Content-Type: application/json" -d "{\"email\":\"<SUPERVISOR_EMAIL>\",\"password\":\"<SUPERVISOR_PASSWORD>\"}"
```

## Rutas

| Método | Ruta |
|---|---|
| POST | /api/auth/login/ |
| POST | /api/auth/refresh/ |
| POST | /api/auth/logout/ |
| GET | /api/auth/me/ |
| POST | /api/auth/change-password/ |
| GET | /api/menu/ |
| GET, POST | /api/categories/ |
| GET, PUT, PATCH, DELETE | /api/categories/{id}/ |
| GET, POST | /api/users/ |
| GET, PUT, PATCH, DELETE | /api/users/{id}/ |
| GET | /api/brand/ |
| GET | /api/health/ |
| GET | /static/brand/ |

## Roles

Los roles son grupos de Django. La API los identifica con el código del campo `role`.

| Código en la API | Grupo de Django |
|---|---|
| user | Usuario |
| technician | Técnico |
| supervisor | Supervisor |

Si una cuenta está en varios grupos, se aplica el rol de mayor jerarquía. Sin ninguno de estos grupos, no tiene acceso a los módulos.

## Pruebas

```bash
docker compose exec api python manage.py test
```

## Registros

```bash
docker compose logs -f api
```

## Detener

```bash
docker compose down
```

## Reiniciar desde cero

```bash
docker compose down -v
docker compose up --build -d
```
