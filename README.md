# Blog API (Django + DRF)

REST API для простого блога.

## Возможности
- Token-auth
- Гости читают только опубликованные посты
- CRUD для постов (редактировать/удалять может только автор)
- Комментарии к постам: список/создание
- Изменение/удаление комментариев только владельцем
- Документация Swagger и ReDoc

## Эндпоинты
- `GET /api/v1/posts/` — список постов (с пагинацией)
- `POST /api/v1/posts/` — создать пост (только авторизованный)
- `GET /api/v1/posts/{id}/` — детальный пост
- `PUT /api/v1/posts/{id}/` — обновить пост (только автор)
- `DELETE /api/v1/posts/{id}/` — удалить пост (только автор)
- `GET /api/v1/posts/{id}/comments/` — список комментариев поста
- `POST /api/v1/posts/{id}/comments/` — добавить комментарий
- `GET /api/v1/comments/{id}/` — детальный комментарий
- `PUT /api/v1/comments/{id}/` — обновить комментарий (только автор)
- `DELETE /api/v1/comments/{id}/` — удалить комментарий (только автор)
- `POST /api/v1/users/registration/` — регистрация пользователя
- `POST /api/v1/users/authorization/` — получить token по логину/паролю

## Документация
- Swagger UI: `/swagger/`
- ReDoc: `/redoc/`

## Как запустить
1. Создать и активировать виртуальное окружение:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

2. Установить зависимости:
```bash
pip install -r requirements.txt
```

3. Подготовить `.env` и PostgreSQL:
```bash
cp .env.example .env
```
Создай БД в PostgreSQL (например `blog_db`) и проверь значения `DB_*` в `.env`.

4. Применить миграции:
```bash
python manage.py migrate
```

5. Создать суперпользователя (по желанию):
```bash
python manage.py createsuperuser
```

6. Запустить сервер:
```bash
python manage.py runserver
```

## Авторизация через токен
1. Получить токен:
```bash
curl -X POST http://127.0.0.1:8000/api/v1/users/authorization/ \\
  -H "Content-Type: application/json" \\
  -d '{"username":"your_username","password":"your_password"}'
```

2. Передавать токен в заголовке:
```text
Authorization: Token <your_token>
```
