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
python manage.py loaddata catalog extra_movies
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


## 2. Реализовать бизнес-правило и написать API-тесты

### 2.1. Валидация

При создании отзыва пользователь может поставить фильму целую
оценку от 1 до 10 включительно.

Для проверки необходимо запустить сервер и авторизоваться
под пользователем UserAnna.

```powershell
python manage.py runserver
```

Страница входа:

http://127.0.0.1:8000/api-auth/login/?next=/api/reviews/

Страница отзывов:

http://127.0.0.1:8000/api/reviews/

В форме Raw data выбрать формат application/json.

При повторном запросе GET /api/reviews/ ранее созданный
отзыв сохраняет оценку 10. Новая запись не появляется.

### 2.2. Автоматические тесты

Для запуска тестов второго пункта выполнить команду:

```powershell
python manage.py test movies.tests.ReviewAPITests -v 2
```

Проверяемые сценарии:

1. Создание отзыва авторизованным пользователем.
2. Проверка допустимых границ оценки и отклонение
   некорректных значений.
3. Запрет создания отзыва без авторизации.
4. Получение только собственных отзывов.

Ожидаемый результат:

```text
Ran 4 tests

OK
```

## Проверка пагинации каталога

Каталог фильмов и сериалов доступен без авторизации.
На одной странице отображается не более 10 объектов.

Сортировка выполняется по названию и идентификатору.

| Метод | Адрес | Ожидаемый результат |
|---|---|---|
| GET | /api/movies/?page=1 | 200 OK, 10 объектов |
| GET | /api/movies/?page=2 | 200 OK, 1 объект |
| GET | /api/movies/?page=3 | 404 Not Found |

В демонстрационных данных содержится 11 объектов, включая
два фильма с названием «Бегущий по лезвию», имеющих разные
идентификаторы и годы выпуска.

## Проверка фильтрации каталога

Для фильтрации каталога используется библиотека django-filter.

Фильтрация доступна без авторизации. Для проверки необходимо
загрузить демонстрационные данные и запустить сервер.

```powershell
python manage.py loaddata catalog extra_movies
python manage.py runserver
```

### Доступные фильтры

| Метод | Адрес | Назначение |
|---|---|---|
| GET | /api/movies/?genre=2 | Фильмы и сериалы жанра «Фантастика» |
| GET | /api/movies/?year=2011 | Записи 2011 года |
| GET | /api/movies/?min_duration=130 | Продолжительность от 130 минут |
| GET | /api/movies/?is_series=false | Только фильмы |
| GET | /api/movies/?archived=false | Только неархивные записи |

### Комбинация фильтров

GET /api/movies/?genre=2&archived=false

Возвращает неархивные записи жанра «Фантастика».

### Отсутствие совпадений

GET /api/movies/?year=2020

Ожидаемый результат — HTTP 200 OK, count равен 0,
поле results содержит пустой список.


## 5. Добавить поиск по части текста

Реализован поиск фильмов и сериалов по части названия
с использованием SearchFilter из Django REST framework.

Поиск доступен без авторизации.
Для передачи поискового запроса используется параметр search.

### Проверка поиска

| Метод | URL | Ожидаемый результат |
|---|---|---|
| GET | /api/movies/?search=лезв | Два фильма «Бегущий по лезвию» |
| GET | /api/movies/?search=Интер | Фильм «Интерстеллар» |
| GET | /api/movies/?search=zzz | Пустой список результатов |
| GET | /api/movies/?search=лезв&archived=false | «Бегущий по лезвию» 2017 года |

Во всех случаях ожидается HTTP 200 OK.

Поиск поддерживает совместную работу с фильтрацией
и пагинацией каталога.


## 6. Дополнительное действие получения фильмов текущего года

Для получения фильмов текущего года реализовано дополнительное
действие `recent` с использованием декоратора `@action`.

Действие доступно без авторизации.

### Подготовка демонстрационных данных

На чистой базе после выполнения миграций необходимо загрузить фикстуры.

```powershell
python manage.py loaddata catalog
python manage.py loaddata extra_movies
python manage.py loaddata recent_movie
```

Если первые две фикстуры уже загружены, достаточно выполнить
только последнюю команду.

### Запуск сервера

```powershell
python manage.py runserver
```

### Проверка дополнительного действия

| Метод | Адрес | Ожидаемый результат |
|---|---|---|
| GET | `/api/movies/recent/` | Фильмы текущего года |
| GET | `/api/movies/recent/?search=света` | Поиск среди фильмов текущего года |
| GET | `/api/movies/recent/?year=2011` | Пустой список при несовпадении года |

При выполнении запроса в 2026 году возвращается фильм
«Проект „Конец света“» с идентификатором 18.

Текущий год определяется автоматически. При проверке в другом
году необходимо добавить фильм соответствующего года выпуска.

Если подходящие записи отсутствуют, сервер возвращает
статус 200 OK и пустой список в поле `results`.