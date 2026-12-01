# Клуб настільних ігор

## Запуск

У папці `board_game_club` виконайте команди в активному віртуальному середовищі Python.

```sh
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

- [Каталог ігор](http://127.0.0.1:8000/)
- [Django Admin](http://127.0.0.1:8000/admin/)

У стартовій базі вже є ігри. Якщо база порожня, додайте гру з увімкненим `is_available` через Django Admin. Щоб створити власний обліковий запис адміністратора, виконайте `python manage.py createsuperuser`.

## Облікові записи для вправ

У Django Admin створіть активного користувача `member` для подання заявок. Для вправи з чергою створіть також активного користувача `club_worker` і додайте до групи «Працівники клубу» лише його.
