# Деплой Airsoft Picker на Render

Цей проєкт підготовлений як один Django Web Service на Render без PostgreSQL. Дані товарів беруться з management command `seed_products`, тому після першого старту на Render каталог має бути заповнений автоматично.

## 1. Як працює Render-запуск

```mermaid
flowchart TD
    Git["GitHub/GitLab repo"] --> Render["Render Web Service"]
    Render --> Build["bash scripts/render-build.sh"]
    Build --> Deps["pip install -r requirements.txt"]
    Build --> Static["collectstatic + WhiteNoise"]
    Render --> Start["bash scripts/render-start.sh"]
    Start --> Migrate["python manage.py migrate --noinput"]
    Migrate --> Seed["python manage.py seed_products"]
    Seed --> SQLite["SQLite db.sqlite3"]
    Seed --> Gunicorn["gunicorn config.wsgi:application"]
    Gunicorn --> Site["/catalog/, /quiz/, /product/<slug>/"]
    Gunicorn --> Health["/health/"]
```

Дані проходять так: Render бере код із Git, під час build встановлює залежності й збирає static files, а під час start створює/оновлює SQLite-базу, додає товари через `seed_products` і запускає Gunicorn на порту Render.

## 2. Що вже додано в проєкт

- `render.yaml` — Blueprint для Render Web Service.
- `.python-version` — фіксує Python 3.12.
- `scripts/render-build.sh` — встановлює залежності й запускає `collectstatic`.
- `scripts/render-start.sh` — запускає `migrate`, `seed_products`, потім Gunicorn.
- `/health/` — легкий endpoint для health check Render.
- SQLite використовується як єдина база. `DATABASE_URL` і `psycopg` більше не потрібні.

## 3. Підготовка репозиторію

Render має бачити проєкт у GitHub, GitLab або Bitbucket.

Якщо репозиторій ще не підключений:

```powershell
cd D:\Django\Airsoft
git init
git add .
git commit -m "Prepare Render deployment"
git branch -M main
git remote add origin https://github.com/<your-user>/<your-repo>.git
git push -u origin main
```

Якщо repo вже існує, достатньо:

```powershell
git add .
git commit -m "Prepare Render deployment"
git push
```

## 4. Створення сервісу на Render

1. Відкрий Render Dashboard.
2. Натисни `New` -> `Blueprint`.
3. Обери GitHub/GitLab/Bitbucket репозиторій із цим проєктом.
4. Render прочитає `render.yaml`.
5. Перевір сервіс `airsoft-picker`.
6. Натисни `Apply`.
7. Дочекайся завершення build і deploy.

У логах очікувано має бути приблизно так:

```text
python manage.py migrate --noinput
Applying picker.0001_initial... OK
python manage.py seed_products
Seed complete: 10 created, 0 updated
gunicorn config.wsgi:application --bind 0.0.0.0:<PORT>
```

Якщо база вже існувала в межах того самого instance, seed може показати `0 created, 10 updated` — це нормально.

## 5. Що перевірити після деплою

Відкрий:

- `https://<your-service>.onrender.com/health/` — має показати `ok`;
- `https://<your-service>.onrender.com/catalog/` — мають бути товари, наприклад `M4 AEG`;
- `https://<your-service>.onrender.com/quiz/` — квіз має відкриватися;
- пройди квіз і перевір сторінку `/results/<id>/`.

## 6. Важливо про SQLite на Render Free

Поточний `render.yaml` використовує `plan: free` і звичайний SQLite-файл у файловій системі сервісу. Це достатньо, щоб товари показувались, бо `seed_products` запускається при кожному старті.

Обмеження free-plan SQLite:

- зміни, внесені через Django admin, можуть зникнути після redeploy/restart;
- результати квізу можуть не бути довготривалими;
- це підходить для демо, каталогу й навчального деплою, але не для production-даних користувачів.

## 7. Якщо треба зберігати SQLite постійно

Для постійної SQLite-бази потрібен Render persistent disk, а це вже не free-сценарій.

У Dashboard:

1. Зміни plan сервісу з `free` на `starter` або вище.
2. Додай Disk:
   - mount path: `/opt/render/project/src/render_data`;
   - size: `1 GB` або більше.
3. Додай environment variable:

```text
SQLITE_PATH=/opt/render/project/src/render_data/db.sqlite3
```

`scripts/render-start.sh` автоматично створить директорію, виконає migrations і idempotent seed. Товари не дублюватимуться, бо `seed_products` використовує `update_or_create` по `slug`.

## 8. Якщо deploy падає

Перевір у Render logs:

- `ModuleNotFoundError` — залежність відсутня в `requirements.txt`;
- `DisallowedHost` — перевір `ALLOWED_HOSTS` і `RENDER_EXTERNAL_HOSTNAME`;
- `CSRF verification failed` — перевір `CSRF_TRUSTED_ORIGINS`;
- `no such table` — не пройшов `python manage.py migrate`;
- порожній каталог — не пройшов `python manage.py seed_products`.

Локальна швидка перевірка:

```powershell
python manage.py check
python manage.py test
python manage.py migrate
python manage.py seed_products
python manage.py runserver
```
