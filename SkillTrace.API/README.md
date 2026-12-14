# SkillTrace.API

Бекенд адаптивної платформи навчання: FastAPI, async SQLAlchemy, PostgreSQL.
Рушій knowledge tracing (BKT/IRT) лежить у `ktlab/`.

## Запуск

```
pip install -r requirements.txt
docker compose up --build      # Postgres + API на :8000
```

Або локально на SQLite:

```
.\run-api.ps1
```

Демо-акаунти (пароль `password123`): `student@demo.io`, `teacher@demo.io`, `admin@demo.io`.

## Структура

```
app/
  domain/          сутності + інтерфейси репозиторіїв
  application/     сценарії (auth, courses, learning, manage, groups,
                   analysis, research, profile, ai) + DTO
  infrastructure/  моделі, репозиторії, рушій (knowledge.py), AI-адаптери, міграції
  api/             роутери + залежності
  core/            конфіг, engine/session, безпека (argon2 + JWT)
ktlab/             BKT/IRT
dev_api/           старий in-memory варіант, не потрібен для роботи
```

## AI

Генерація з тексту або файлу (PDF/DOCX/TXT): картки (`POST /ai/flashcards`),
тест (`POST /ai/quiz`), конспект (`POST /ai/lesson`), курс (`POST /ai/course`).
Колоди: `GET /me/decks`, `GET /decks/{id}`, `DELETE /decks/{id}`.
Пояснення хибних відповідей вмикається на курс (`aiExplanations`) і повертається
через `POST /courses/{id}/questions/{qid}/explain`.

Провайдер обирається за наявністю `ANTHROPIC_API_KEY`: з ключем — Claude Haiku 5.5,
без ключа — офлайн-генератор без мережі. Вхідний матеріал обрізається до бюджету
(`app/infrastructure/ai/limits.py`), тож запит лишається в межах ліміту токенів.

## Демо-дані

За `SEED_ON_STARTUP=true` база наповнюється користувачами, курсами з темами/уроками/
тестами, групами, записами й відповідями; мастерство рахується рушієм. Крім трьох
демо-акаунтів є згенеровані `teacher1..6@demo.io` і `student1..40@demo.io`
(пароль `password123`).

## Дослідження (BKT vs IRT)

`GET /research/comparison` рахує порівняння на held-out розбитті. За замовчуванням
корпус синтетичний. Щоб узяти реальний ASSISTments 2009-2010, завантажте CSV
(напр. з Kaggle), покладіть його в проєкт, скажімо `data/assistments/`, і задайте
в `.env`:

```
ASSISTMENTS_CSV=data/assistments
```

Можна вказати конкретний файл або теку — код сам знайде CSV і розбере колонки.
Після перезапуску API підпис у вкладці зміниться на «ASSISTments (…)», а метрики
перерахуються на реальних даних.

Великий файл не вантажиться повністю: читаються лише потрібні колонки й перші
`RESEARCH_MAX_ROWS` рядків (типово 300000). Обчислення йде у фоні — перший запит
одразу повертає статус «обчислюється», а сторінка сама оновиться з результатом.

### Обчислювальний експеримент і графіки

Повний експеримент (5-кратна перехресна перевірка за студентами на всьому наборі
ASSISTments 2012–2013) і графіки до розділу 4 запускаються двома сценаріями:

```
python scripts/run_experiment.py --data data/assistments/2012-2013-data-with-predictions-4-final.csv --out results
python scripts/make_figures.py --results results --out figures
```

Перший сценарій записує в `results/` прогнози моделей за тестовими частинами,
параметри моделей, часові показники та `summary.json` з метриками. Другий будує PNG-
графіки (`figures/`) модулем `ktlab/experiment/plots.py`. Для прискорення на 2,7 млн
відповідей використано тотожні реалізації моделей з `ktlab/experiment/accel.py`
(функція `check_equivalence` порівнює їх із робочими класами). Довірчі інтервали
рахуються кластерним бутстрепом (`--bootstrap`, типово 1000 повторень, це найдовший
етап). Вихідні описи UML- та ER-діаграм лежать у `docs/diagrams/`.

## Міграції

```
docker compose up db
alembic revision --autogenerate -m "initial"
alembic upgrade head        # у .env: SEED_ON_STARTUP=false
```
