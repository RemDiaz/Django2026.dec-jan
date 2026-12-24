# Django2026.dec-jan
# Фильмы и сериалы

Курсовая работа по серверной разработке.
Вариант 01. Целевая оценка — 5.

## Используемые технологии

- asgiref==3.14.0
- Django==5.2.20
- djangorestframework==3.18.3
- sqlparse==0.6.1
- tzdata==2026.6

## Установка проекта

```powershell
git clone https://github.com/RemDiaz/Django2026.dec-jan.git
cd Django2026.dec-jan

python -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install -r requirements.txt
```

## Создание локального секретного ключа

Выполняется один раз при первой установке.

```powershell
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())" | Set-Content -Encoding ascii .secret_key
```

## Подготовка базы данных

```powershell
python manage.py migrate
python manage.py loaddata catalog
```

## Создание администратора

```powershell
python manage.py createsuperuser
```

## Создание тестовых пользователей

```powershell
python manage.py shell
```

В оболочке Django выполнить команды.

```python
from django.contrib.auth import get_user_model

User = get_user_model()

User.objects.create_user(username="UserAnna")
User.objects.create_user(username="UserAlex")

exit()
```

Установить пароли в терминале.

```powershell
python manage.py changepassword UserAnna
python manage.py changepassword UserAlex
```

## Запуск сервера

```powershell
python manage.py runserver
```

## Основные адреса

| Метод | Адрес | Назначение |
|---|---|---|
| GET | /api/movies/ | Каталог |
| GET | /api/movies/{id}/ | Карточка фильма |
| GET | /api/reviews/ | Личные отзывы |
| POST | /api/reviews/ | Создание отзыва |
| DELETE | /api/reviews/{id}/ | Удаление отзыва |

Административная панель — http://127.0.0.1:8000/admin/

Авторизация — http://127.0.0.1:8000/api-auth/login/?next=/api/reviews/


## Примеры запросов

### Успешное создание отзыва

Выполняется после авторизации.

POST /api/reviews/

```json
{
    "movie": 7,
    "rating": 10,
    "text": "Грустный финал"
}
```

Ожидаемый результат — 201 Created.

### Ошибка при создании отзыва

POST /api/reviews/

```json
{
    "movie": 7,
    "rating": 11,
    "text": "Грустный финал"
}
```

Ожидаемый результат — 400 Bad Request с ошибкой поля rating.