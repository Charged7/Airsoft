# Airsoft Picker

Лендинг + каталог-рекомендатор страйкбольних приводів. Без покупок — квіз, рекомендації, Telegram-консультація.

## Стек

- Django 6
- Django templates для HTML-сторінок
- Vanilla CSS у відокремлених CSS-файлах
- SQLite для local і Render

## Швидкий старт (Windows)

```powershell
cd d:\Django\Airsoft
py -m venv venv
.\venv\Scripts\pip install -r requirements.txt
copy .env.example .env

.\venv\Scripts\python manage.py migrate
.\venv\Scripts\python manage.py seed_products
.\venv\Scripts\python manage.py createsuperuser
.\venv\Scripts\python manage.py runserver
```

Відкрийте: http://127.0.0.1:8000/

## Сторінки

| URL | Опис |
|---|---|
| `/` | Головна сторінка + каталог під кнопками |
| `/catalog/` | Окрема сторінка каталогу |
| `/catalog/?type=AEG&role=cqb` | Каталог з фільтрами через query params |
| `/product/<slug>/` | Детальна сторінка приводу |
| `/quiz/` | HTML-форма квізу |
| `/results/<id>/` | Серверно збережений результат квізу |
| `/admin/` | Django admin |

## Архітектура

HTML рендериться через Django templates, а стилі лежать окремо:

- `picker/templates/base.html` — спільний layout;
- `picker/templates/pages/` — сторінки;
- `picker/templates/partials/` — повторно використовувані HTML-блоки;
- `picker/static/css/base.css` — змінні, reset, базова типографіка;
- `picker/static/css/layout.css` — header, footer, контейнер, основна сітка;
- `picker/static/css/components.css` — кнопки, картки, бейджі, панелі;
- `picker/static/css/pages.css` — hero, каталог, product detail, results;
- `picker/static/css/forms.css` — quiz form, radio options, alerts;
- `picker/views.py` — server-rendered views і обробка квізу;
- `picker/services/scoring.py` — алгоритм рекомендацій.

## Admin

http://127.0.0.1:8000/admin/ — редагування приводів.

## Telegram

Встановіть `TELEGRAM_USERNAME` у `.env`. Можна вказати `Akallday762`, `@Akallday762` або повний URL `https://t.me/Akallday762` — проєкт нормалізує значення для посилання.

## Production (Render)

Проєкт підготовлений для Render без PostgreSQL: `render.yaml` створює Python Web Service, build збирає static files, а start запускає `migrate`, `seed_products` і Gunicorn.

Детальна інструкція: [RENDER_DEPLOY.md](RENDER_DEPLOY.md)
