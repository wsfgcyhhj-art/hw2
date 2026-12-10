# Домашние задания 2–5

Каталог товаров на Django REST Framework. База данных — SQLite.

## Запуск

Нужен Python 3.10–3.14.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python manage.py migrate
.venv/bin/python manage.py loaddata demo
env DJANGO_DEBUG=1 .venv/bin/python manage.py runserver
```

## API

- [Товары с отзывами](http://127.0.0.1:8000/api/v1/products/reviews/) — `GET /api/v1/products/reviews/`. Поле `rating` содержит среднее значение `stars` по отзывам товара. У товара без отзывов `reviews` — пустой список, `rating` — `null`.
- [Категории](http://127.0.0.1:8000/api/v1/categories/) — `GET /api/v1/categories/`. Поле `products_count` показывает число товаров в категории.

Оценка `stars` — целое число от 1 до 5. Чтобы добавлять товары и отзывы через [админку](http://127.0.0.1:8000/admin/), создайте пользователя командой `.venv/bin/python manage.py createsuperuser`.

### Создание, изменение и удаление

| Ресурс | Список и создание (`GET`, `POST`) | Просмотр и изменение (`GET`, `PUT`, `PATCH`, `DELETE`) | Поля для создания |
| --- | --- | --- | --- |
| Категории | `/api/v1/categories/` | `/api/v1/categories/<id>/` | `name` |
| Товары | `/api/v1/products/` | `/api/v1/products/<id>/` | `name`, `price`, `category` (ID), необязательное `description` |
| Отзывы | `/api/v1/reviews/` | `/api/v1/reviews/<id>/` | `product` (ID), `text`, `stars` |

Создание возвращает `201`, удаление — `204`, запрос к отсутствующей записи — `404`. При удалении категории удаляются её товары и их отзывы. При удалении товара удаляются его отзывы.

### Валидация

API возвращает `400` с ошибками по полям. Цена должна быть неотрицательной, названия и текст отзыва — непустыми, а ID категории или товара должен ссылаться на существующую запись. `POST` и `PUT` проверяют обязательные поля. Для `PATCH` нужно передать хотя бы одно поле. Неизвестные поля и поля только для чтения отклоняются.

### Регистрация и вход

| Запрос | Данные JSON | Результат |
| --- | --- | --- |
| `POST /api/v1/users/register/` | `username`, `email`, `password` | `201`, создан неактивный пользователь |
| `POST /api/v1/users/confirm/` | `username`, `code` (строка из шести цифр) | `200`, аккаунт активирован |
| `POST /api/v1/users/login/` | `username`, `password` | `200`, ответ содержит `token` |

После регистрации откройте новое письмо в папке `.mail/` и возьмите код из тела письма. Код действует 15 минут, допускает до пяти попыток и удаляется после подтверждения. До активации вход вернёт `400`. Полученный токен можно передать в заголовке `Authorization: Token <token>`.

## Тесты

```sh
.venv/bin/python manage.py test
```
