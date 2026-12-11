# API Yatube 
REST API для сервиса Yamdb. 
 
## Стек API 
1) Python 3.11.6
2) Django 3.2.25
3) Django REST Framework 
4) JWT-аутентификация (djangorestframework-simplejwt) 5.5.1 
5) django-filter
 
## Функционал API 
1) Регистрация и токен (`/api/v1/auth/signup/` и `/api/v1/auth/token/`): регистрация пользователя, получение кода подтверждения на e-mail и JWT-токена. 
2) Пользователи (`/api/v1/users/`): CRUD доступен только для администратора. Каждый пользователь может изменить свои данные через `/api/v1/users/me/` (роль изменить нельзя).
3) Категории (`/api/v1/categories/`): создание и удаление доступно только для администратора. Чтение доступно для всех. 
4) Жанр (`/api/v1/genres/`): создание и удаление доступно только для администратора. Чтение доступно для всех. 
5) Произведение (`/api/v1/titles/`): CRUD доступен только для администратора. Фильтрация по категории, жанру, названию и году. 
6) Отзывы (`/api/v1/titles/{title_id}/reviews/`): CRUD для отзывов с оценкой от 1 до 10. Один пользователь может оставить только один отзыв на произведение. Изменять и удалять отзыв может только автор, модератор или администратор.
7) Комментарии (`/api/v1/titles/{title_id}/reviews/{review_id}/comments/`): CRUD для комментариев к отзывам. Изменять и удалять комментарии может только автор, модератор или администратор. 
8) Рейтинг: средняя оценка произведения рассчитывается автоматически на основе всех его отзывов
 
## Как развернуть проект 
1. Клонируйте репозиторий 
    ```bash 
    git clone github.com/AADrachuk/api_yamdb.git
    cd api_yamdb
2. Создайте и активируйте виртуальное окружение 
    ```bash 
    python3 -m venv venv 
    source venv/bin/activate 
3. Установите зависимости 
    ```bash 
    pip install -r requirements.txt 
4. Выполните миграции 
    ```bash 
    cd yatube_api 
    python manage.py migrate 
5. Запустите сервер 
    ```bash 
    python manage.py runserver 
 
## Примеры запросов и ответов 
1. Регистрация нового пользователя  
    - Запрос:  
        curl -X POST http://127.0.0.1:8000/api/v1/auth/signup/ \
        -H "Content-Type: application/json" \
        -d '{"email": "user@example.com", "username": "user"}'
    - Пример ответа: 
        {
            "email": "user@example.com",
            "username": "user"
        } 
2. Получение JWT-токена
    - Запрос: 
        curl -X POST http://127.0.0.1:8000/api/v1/auth/token/ \
        -H "Content-Type: application/json" \
        -d '{"username": "user", "confirmation_code": "<код из письма>"}'
    - Пример ответа: 
        {
            "token": "..."
        }
3. Создать отзыв на произведение (авторизованный пользователь)
    - Запрос: 
        curl -X POST http://127.0.0.1:8000/api/v1/titles/1/reviews/ \
        -H "Authorization: Bearer <access_token>" \
        -H "Content-Type: application/json" \
        -d '{"text": "Отзыв на фильм", "score": 9}'
    - Пример ответа: 
        {
            "id": 1,
            "text": "Отзыв на фильм",
            "author": "user",
            "score": 9,
            "pub_date": "2026-12-11T12:30:00Z"
        }
4. Добавить комментарий к отзыву
    - Запрос: 
        curl -X POST http://127.0.0.1:8000/api/v1/titles/1/reviews/1/comments/ \
        -H "Authorization: Bearer <access_token>" \
        -H "Content-Type: application/json" \
        -d '{"text": "Комментарий"}'
    - Пример ответа: 
        {
            "id": 1,
            "text": "Комментарий",
            "author": "user",
            "pub_date": "2026-12-11T12:31:00Z"
        }
5. Получить список произведений с фильтром по жанру
    - Запрос: 
        curl http://127.0.0.1:8000/api/v1/titles/?genre=action
    - Пример ответа: 
        {
            "count": 2,
            "next": null,
            "previous": null,
            "results": [
                {
                    "id": 1,
                    "name": "Крепкий орешек",
                    "year": 1988,
                    "rating": 8.0,
                    "category": "action",
                    "genres": ["action"]
                }
            ]
        }

## Автор  
[AADrachuk](https://github.com/AADrachuk) 