# Бюро знахідок

## Запуск

У папці `lost_and_found` виконайте команди в активному віртуальному середовищі Python.

```sh
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

- [Головна сторінка](http://127.0.0.1:8000/)
- [Django Admin](http://127.0.0.1:8000/admin/)

У стартовій базі вже є повідомлення про загублені речі. Щоб створити власний обліковий запис адміністратора, виконайте `python manage.py createsuperuser`.
