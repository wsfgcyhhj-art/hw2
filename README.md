# Домашнее задание 2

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

## Тесты

```sh
.venv/bin/python manage.py test
```
