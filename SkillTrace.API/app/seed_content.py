from __future__ import annotations


COURSES: list[dict] = [
    {
        "key": "grammar", "title": "Граматика: часи англійської",
        "description": "Present і Past: коли який час уживати, з прикладами й практикою.",
        "category": "Мови", "visibility": "public", "ai": True,
        "tags": ["grammar", "intermediate", "exam"],
        "topics": [
            {
                "title": "Present Simple",
                "lesson": (
                    "Present Simple описує регулярні дії, звички, розклади та загальні факти: "
                    "«I work from home», «Water boils at 100°C». Для he/she/it до дієслова додають "
                    "закінчення -s: «She works».\n\n"
                    "Заперечення і питання утворюються за допомогою do/does: «I do not (don't) smoke», "
                    "«Does he drive?». Типові маркери часу: always, usually, often, every day, on Mondays."
                ),
                "questions": [
                    ("Оберіть правильну форму: «She ___ coffee every morning.»",
                     [("drinks", True), ("drink", False), ("is drinking", False), ("drank", False)]),
                    ("Як правильно поставити заперечення: «They ___ like fish.»",
                     [("don't", True), ("doesn't", False), ("aren't", False), ("not", False)]),
                    ("Який маркер часу типовий для Present Simple?",
                     [("every day", True), ("now", False), ("at the moment", False), ("yesterday", False)]),
                ],
            },
            {
                "title": "Present Continuous",
                "lesson": (
                    "Present Continuous (be + V-ing) описує дію, що відбувається саме зараз або "
                    "тимчасово в цей період: «I am writing an email», «She is studying this month».\n\n"
                    "Маркери: now, at the moment, currently, today. Деякі дієслова стану (know, want, "
                    "like, believe) зазвичай не вживають у Continuous."
                ),
                "questions": [
                    ("Оберіть правильну форму: «Look! The baby ___ .»",
                     [("is sleeping", True), ("sleeps", False), ("sleep", False), ("slept", False)]),
                    ("Яке дієслово зазвичай НЕ вживається в Present Continuous?",
                     [("know", True), ("run", False), ("read", False), ("play", False)]),
                    ("Який маркер часу вказує на Present Continuous?",
                     [("at the moment", True), ("every week", False), ("usually", False), ("last year", False)]),
                ],
            },
            {
                "title": "Present Perfect",
                "lesson": (
                    "Present Perfect (have/has + V3) повʼязує минуле з теперішнім: результат або досвід, "
                    "коли час не важливий: «I have finished the report», «She has visited Paris».\n\n"
                    "Маркери: already, yet, just, ever, never, since, for. Порівняйте з Past Simple, "
                    "який уживають для завершеної дії з конкретним часом (yesterday, in 2019)."
                ),
                "questions": [
                    ("Оберіть правильну форму: «I ___ my keys, I can't find them.»",
                     [("have lost", True), ("lost", False), ("am losing", False), ("lose", False)]),
                    ("Який маркер часу характерний для Present Perfect?",
                     [("already", True), ("yesterday", False), ("in 2019", False), ("two days ago", False)]),
                    ("«She ___ in London since 2020.» Оберіть правильний варіант.",
                     [("has lived", True), ("lives", False), ("lived", False), ("is living", False)]),
                ],
            },
            {
                "title": "Past Simple",
                "lesson": (
                    "Past Simple описує завершену дію в минулому з указівкою (чи розумінням) часу: "
                    "«I visited my grandmother last week». Правильні дієслова беруть -ed (worked), "
                    "неправильні мають власну форму (go → went, see → saw).\n\n"
                    "Питання й заперечення утворюють через did: «Did you call him?», «I didn't see her». "
                    "Маркери: yesterday, last week, ago, in 2010."
                ),
                "questions": [
                    ("Оберіть правильну форму: «We ___ to the cinema yesterday.»",
                     [("went", True), ("go", False), ("have gone", False), ("are going", False)]),
                    ("Як утворити питання: «___ you finish the task?»",
                     [("Did", True), ("Do", False), ("Have", False), ("Are", False)]),
                    ("Яке дієслово є неправильним (irregular)?",
                     [("see → saw", True), ("work → worked", False), ("play → played", False), ("open → opened", False)]),
                ],
            },
        ],
    },
    {
        "key": "business-en", "title": "Ділова англійська",
        "description": "Листування, телефонні перемовини та презентації англійською.",
        "category": "Мови", "visibility": "public", "ai": False,
        "tags": ["business", "intermediate"],
        "topics": [
            {
                "title": "Ділове листування",
                "lesson": (
                    "Формальний лист має чітку структуру: звертання (Dear Mr Smith,), вступ із метою, "
                    "основну частину, заклик до дії та підпис (Best regards,). Уникайте сленгу й скорочень.\n\n"
                    "Для незнайомого адресата використовують «Dear Sir or Madam» і завершення «Yours faithfully»; "
                    "коли ім'я відоме — «Dear Mr/Ms …» і «Yours sincerely»."
                ),
                "questions": [
                    ("Яке завершення доречне, якщо ви НЕ знаєте імені адресата?",
                     [("Yours faithfully", True), ("Yours sincerely", False), ("See you", False), ("Cheers", False)]),
                    ("Що є доречним формальним звертанням?",
                     [("Dear Ms Taylor,", True), ("Hey!", False), ("Yo team,", False), ("Hiya,", False)]),
                    ("Що НЕ варто вживати в офіційному листі?",
                     [("сленг і скорочення", True), ("чітку структуру", False), ("ввічливе звертання", False), ("підпис", False)]),
                ],
            },
            {
                "title": "Телефонні перемовини",
                "lesson": (
                    "Телефонна розмова має свої кліше: «Could I speak to…?», «Who's calling, please?», "
                    "«I'm calling about…», «Could you hold on?». Важливо уточнювати й перепитувати: "
                    "«Could you repeat that?», «Let me confirm…».\n\n"
                    "Наприкінці підсумуйте домовленості й подякуйте: «So, we agreed to… Thank you for your time»."
                ),
                "questions": [
                    ("Як ввічливо попросити з'єднати з колегою?",
                     [("Could I speak to Mr Lee, please?", True), ("Give me Lee.", False), ("I want Lee now.", False), ("Lee?", False)]),
                    ("Яка фраза означає «зачекайте на лінії»?",
                     [("Could you hold on?", True), ("Hang up.", False), ("Call back.", False), ("Speak up.", False)]),
                    ("Що доречно зробити наприкінці дзвінка?",
                     [("підсумувати домовленості", True), ("різко покласти слухавку", False), ("змінити тему", False), ("мовчати", False)]),
                ],
            },
            {
                "title": "Презентації",
                "lesson": (
                    "Структура презентації: вступ (тема й план), основна частина (аргументи з даними), "
                    "висновок і заклик. Сигнальні фрази ведуть слухача: «Let me start by…», «Moving on to…», "
                    "«To sum up…».\n\n"
                    "Візуалізація має підкріплювати думку, а не дублювати текст. Готуйтеся до запитань: "
                    "«That's a good question…»."
                ),
                "questions": [
                    ("Яка фраза сигналізує перехід до наступного пункту?",
                     [("Moving on to…", True), ("The end.", False), ("I don't know.", False), ("Anyway, bye.", False)]),
                    ("Чим має бути слайд із графіком?",
                     [("підкріпленням думки", True), ("копією всього тексту", False), ("списком усіх даних", False), ("прикрасою без змісту", False)]),
                    ("Як доречно почати презентацію?",
                     [("Let me start by outlining the plan.", True), ("So… um… yeah.", False), ("Questions first.", False), ("No intro needed.", False)]),
                ],
            },
        ],
    },
    {
        "key": "python", "title": "Основи Python",
        "description": "Перші кроки у програмуванні: змінні, умови, цикли та функції.",
        "category": "Програмування", "visibility": "public", "ai": True,
        "tags": ["python", "beginner"],
        "topics": [
            {
                "title": "Змінні та типи даних",
                "lesson": (
                    "Змінна — це імʼя, звʼязане зі значенням: «x = 5». Python визначає тип автоматично. "
                    "Базові типи: int (цілі), float (дробові), str (рядки), bool (True/False).\n\n"
                    "Перетворення типів: int(\"5\") → 5, str(5) → \"5\". Функція type(x) повертає тип значення."
                ),
                "questions": [
                    ("Який тип має значення 3.14 у Python?",
                     [("float", True), ("int", False), ("str", False), ("bool", False)]),
                    ("Що поверне вираз int(\"7\")?",
                     [("число 7", True), ("рядок \"7\"", False), ("помилку", False), ("7.0", False)]),
                    ("Як оголосити рядкову змінну?",
                     [("name = \"Олег\"", True), ("name = 42", False), ("name = True", False), ("name = 3.5", False)]),
                ],
            },
            {
                "title": "Умовні оператори",
                "lesson": (
                    "Умова виконує код залежно від істинності виразу: if / elif / else. "
                    "Блоки виділяють відступами (зазвичай 4 пробіли).\n\n"
                    "Оператори порівняння: ==, !=, <, >, <=, >=. Логічні: and, or, not. "
                    "Приклад: «if age >= 18: print('дорослий')»."
                ),
                "questions": [
                    ("Який оператор перевіряє рівність значень?",
                     [("==", True), ("=", False), ("!=", False), ("=>", False)]),
                    ("Що виконається, якщо жодна умова if/elif не істинна?",
                     [("блок else", True), ("перший elif", False), ("нічого ніколи", False), ("помилка", False)]),
                    ("Як виділяють блоки коду в Python?",
                     [("відступами", True), ("фігурними дужками", False), ("крапкою з комою", False), ("словом end", False)]),
                ],
            },
            {
                "title": "Цикли",
                "lesson": (
                    "Цикл for перебирає елементи послідовності: «for i in range(5): …» дає 0..4. "
                    "Цикл while повторює, доки умова істинна.\n\n"
                    "Керування: break перериває цикл, continue пропускає ітерацію. "
                    "range(1, 10, 2) задає початок, кінець (не включно) та крок."
                ),
                "questions": [
                    ("Скільки разів виконається тіло циклу «for i in range(3)»?",
                     [("3", True), ("2", False), ("4", False), ("0", False)]),
                    ("Який оператор негайно перериває цикл?",
                     [("break", True), ("continue", False), ("pass", False), ("stop", False)]),
                    ("Що робить continue?",
                     [("пропускає поточну ітерацію", True), ("завершує програму", False), ("перериває цикл", False), ("повторює все з початку", False)]),
                ],
            },
            {
                "title": "Функції",
                "lesson": (
                    "Функція інкапсулює код і може повертати значення: «def add(a, b): return a + b». "
                    "Виклик: «add(2, 3)» → 5.\n\n"
                    "Параметри можуть мати значення за замовчуванням: «def greet(name='світ'): …». "
                    "Функції зменшують повторення та покращують читабельність."
                ),
                "questions": [
                    ("Яким словом оголошують функцію в Python?",
                     [("def", True), ("func", False), ("function", False), ("fn", False)]),
                    ("Що повертає «def f(): return 2 + 2» при виклику f()?",
                     [("4", True), ("None", False), ("\"2+2\"", False), ("помилку", False)]),
                    ("Навіщо потрібні функції?",
                     [("щоб уникнути повторення коду", True), ("щоб сповільнити програму", False), ("щоб видалити змінні", False), ("щоб замінити цикли", False)]),
                ],
            },
        ],
    },
    {
        "key": "webdev", "title": "Веброзробка: HTML і CSS",
        "description": "Побудова та стилізація сторінок: структура HTML і верстка CSS.",
        "category": "Програмування", "visibility": "public", "ai": False,
        "tags": ["web", "frontend", "beginner"],
        "topics": [
            {
                "title": "Структура HTML",
                "lesson": (
                    "HTML-документ починається з <!DOCTYPE html> і містить <html> з двома частинами: "
                    "<head> (метадані, заголовок вкладки) і <body> (видимий вміст).\n\n"
                    "Елементи задають тегами: <p> — абзац, <h1>…<h6> — заголовки, <a> — посилання, <img> — зображення."
                ),
                "questions": [
                    ("Який тег містить видимий вміст сторінки?",
                     [("<body>", True), ("<head>", False), ("<title>", False), ("<meta>", False)]),
                    ("Який тег задає абзац тексту?",
                     [("<p>", True), ("<a>", False), ("<div>", False), ("<h1>", False)]),
                    ("Де розміщують заголовок вкладки <title>?",
                     [("у <head>", True), ("у <body>", False), ("у <footer>", False), ("поза <html>", False)]),
                ],
            },
            {
                "title": "Семантичні теги",
                "lesson": (
                    "Семантичні теги описують зміст: <header>, <nav>, <main>, <article>, <section>, <footer>. "
                    "Вони покращують доступність і SEO порівняно з «порожнім» <div>.\n\n"
                    "Наприклад, навігацію краще обгорнути в <nav>, а основний контент — у <main>."
                ),
                "questions": [
                    ("Який тег найкраще підходить для навігаційного меню?",
                     [("<nav>", True), ("<div>", False), ("<span>", False), ("<p>", False)]),
                    ("Навіщо потрібні семантичні теги?",
                     [("для доступності й SEO", True), ("щоб сповільнити сайт", False), ("лише для кольору", False), ("вони застарілі", False)]),
                    ("Який тег позначає основний вміст сторінки?",
                     [("<main>", True), ("<aside>", False), ("<footer>", False), ("<head>", False)]),
                ],
            },
            {
                "title": "Селектори CSS",
                "lesson": (
                    "CSS задає вигляд елементів. Селектори: за тегом (p), за класом (.btn), за id (#main). "
                    "Правило: «selector { property: value; }», напр. «.btn { color: white; }».\n\n"
                    "Специфічність зростає: тег < клас < id. Inline-стилі мають найвищий пріоритет."
                ),
                "questions": [
                    ("Який символ позначає селектор класу?",
                     [(". (крапка)", True), ("# (решітка)", False), ("* (зірочка)", False), ("@ (равлик)", False)]),
                    ("Який селектор має найвищу специфічність?",
                     [("id (#main)", True), ("клас (.btn)", False), ("тег (p)", False), ("універсальний (*)", False)]),
                    ("Як задати колір тексту в CSS?",
                     [("color: red;", True), ("text-colour = red", False), ("font: red;", False), ("background: red;", False)]),
                ],
            },
            {
                "title": "Flexbox",
                "lesson": (
                    "Flexbox вирівнює елементи в рядок або стовпець. Контейнеру задають «display: flex». "
                    "Напрям — flex-direction (row/column).\n\n"
                    "justify-content вирівнює вздовж головної осі, align-items — вздовж поперечної. "
                    "gap задає відстань між елементами."
                ),
                "questions": [
                    ("Що вмикає флекс-розкладку для контейнера?",
                     [("display: flex;", True), ("display: block;", False), ("float: left;", False), ("position: flex;", False)]),
                    ("Яка властивість вирівнює елементи вздовж головної осі?",
                     [("justify-content", True), ("align-items", False), ("flex-direction", False), ("gap", False)]),
                    ("Що задає flex-direction: column?",
                     [("розташування у стовпець", True), ("розташування у рядок", False), ("колір фону", False), ("розмір шрифту", False)]),
                ],
            },
        ],
    },
    {
        "key": "sql", "title": "Бази даних і SQL",
        "description": "Реляційна модель і запити: SELECT, WHERE, JOIN та агрегація.",
        "category": "Програмування", "visibility": "public", "ai": True,
        "tags": ["sql", "database", "beginner"],
        "topics": [
            {
                "title": "Реляційна модель",
                "lesson": (
                    "Дані зберігають у таблицях (відношеннях): рядки — записи, стовпці — атрибути. "
                    "Первинний ключ (PRIMARY KEY) унікально ідентифікує рядок.\n\n"
                    "Зовнішній ключ (FOREIGN KEY) посилається на первинний ключ іншої таблиці, задаючи звʼязок."
                ),
                "questions": [
                    ("Що унікально ідентифікує рядок у таблиці?",
                     [("первинний ключ", True), ("зовнішній ключ", False), ("індекс", False), ("стовпець NULL", False)]),
                    ("Чим є стовпці таблиці?",
                     [("атрибутами записів", True), ("окремими базами", False), ("запитами", False), ("користувачами", False)]),
                    ("Для чого потрібен зовнішній ключ?",
                     [("щоб звʼязати таблиці", True), ("щоб видалити базу", False), ("щоб пришвидшити CPU", False), ("щоб шифрувати дані", False)]),
                ],
            },
            {
                "title": "SELECT і WHERE",
                "lesson": (
                    "Запит вибірки: «SELECT name, age FROM users;». Зірочка * обирає всі стовпці. "
                    "Фільтр WHERE обмежує рядки: «SELECT * FROM users WHERE age > 18;».\n\n"
                    "Сортування: ORDER BY age DESC. Обмеження кількості: LIMIT 10."
                ),
                "questions": [
                    ("Яке ключове слово фільтрує рядки за умовою?",
                     [("WHERE", True), ("ORDER BY", False), ("GROUP BY", False), ("LIMIT", False)]),
                    ("Що обирає «SELECT *»?",
                     [("усі стовпці", True), ("лише перший стовпець", False), ("лише ключі", False), ("нічого", False)]),
                    ("Як відсортувати результат за спаданням?",
                     [("ORDER BY ... DESC", True), ("SORT DOWN", False), ("WHERE DESC", False), ("LIMIT DESC", False)]),
                ],
            },
            {
                "title": "JOIN",
                "lesson": (
                    "JOIN обʼєднує рядки з кількох таблиць за умовою. INNER JOIN повертає лише ті рядки, "
                    "де є збіг в обох таблицях: «SELECT * FROM orders JOIN users ON orders.user_id = users.id;».\n\n"
                    "LEFT JOIN зберігає всі рядки лівої таблиці, доповнюючи NULL там, де збігу немає."
                ),
                "questions": [
                    ("Що повертає INNER JOIN?",
                     [("рядки зі збігом в обох таблицях", True), ("усі рядки обох таблиць", False), ("лише ліву таблицю", False), ("лише праву таблицю", False)]),
                    ("Яке ключове слово задає умову зʼєднання?",
                     [("ON", True), ("WHERE ONLY", False), ("AS", False), ("USING ALL", False)]),
                    ("Чим LEFT JOIN відрізняється від INNER JOIN?",
                     [("зберігає всі рядки лівої таблиці", True), ("видаляє ліву таблицю", False), ("не потребує умови", False), ("працює лише з одним стовпцем", False)]),
                ],
            },
            {
                "title": "Агрегація та GROUP BY",
                "lesson": (
                    "Агрегатні функції обчислюють підсумки: COUNT, SUM, AVG, MIN, MAX. "
                    "GROUP BY групує рядки перед агрегацією: «SELECT category, COUNT(*) FROM products GROUP BY category;».\n\n"
                    "HAVING фільтрує вже згруповані результати (на відміну від WHERE, що діє до групування)."
                ),
                "questions": [
                    ("Яка функція рахує кількість рядків?",
                     [("COUNT", True), ("SUM", False), ("AVG", False), ("MAX", False)]),
                    ("Що робить GROUP BY?",
                     [("групує рядки для агрегації", True), ("сортує за зростанням", False), ("видаляє дублікати стовпців", False), ("створює таблицю", False)]),
                    ("Чим фільтрують уже згруповані результати?",
                     [("HAVING", True), ("WHERE", False), ("ORDER BY", False), ("LIMIT", False)]),
                ],
            },
        ],
    },
    {
        "key": "calculus", "title": "Основи математичного аналізу",
        "description": "Границі, похідна й інтеграл — інтуїція та базові правила.",
        "category": "Математика", "visibility": "public", "ai": False,
        "tags": ["math", "calculus"],
        "topics": [
            {
                "title": "Границі",
                "lesson": (
                    "Границя описує поведінку функції при наближенні аргументу до точки. "
                    "Запис lim(x→a) f(x) = L означає, що значення f(x) наближаються до L.\n\n"
                    "Границі — фундамент для означення неперервності та похідної. "
                    "Наприклад, lim(x→0) sin(x)/x = 1."
                ),
                "questions": [
                    ("Що описує границя функції в точці?",
                     [("поведінку при наближенні до точки", True), ("точне значення в нескінченності", False), ("площу під графіком", False), ("кут нахилу осі", False)]),
                    ("Чому дорівнює lim(x→0) sin(x)/x?",
                     [("1", True), ("0", False), ("нескінченності", False), ("не існує", False)]),
                    ("Границі є основою для означення…",
                     [("похідної та неперервності", True), ("лише множення", False), ("тільки матриць", False), ("відсотків", False)]),
                ],
            },
            {
                "title": "Похідна",
                "lesson": (
                    "Похідна f'(x) — це миттєва швидкість зміни функції, геометрично — кутовий коефіцієнт "
                    "дотичної до графіка. Означається через границю різницевого відношення.\n\n"
                    "Базові правила: (x^n)' = n·x^(n-1), (c)' = 0, похідна суми дорівнює сумі похідних."
                ),
                "questions": [
                    ("Чому геометрично дорівнює похідна в точці?",
                     [("нахилу дотичної", True), ("площі фігури", False), ("довжині кривої", False), ("значенню функції", False)]),
                    ("Чому дорівнює похідна (x^3)'?",
                     [("3x^2", True), ("x^2", False), ("3x", False), ("x^3/3", False)]),
                    ("Чому дорівнює похідна сталої (c)'?",
                     [("0", True), ("1", False), ("c", False), ("нескінченності", False)]),
                ],
            },
            {
                "title": "Інтеграл",
                "lesson": (
                    "Невизначений інтеграл — операція, обернена до диференціювання: ∫f(x)dx = F(x) + C, "
                    "де F'(x) = f(x). Визначений інтеграл обчислює площу під кривою на відрізку.\n\n"
                    "Базова формула: ∫x^n dx = x^(n+1)/(n+1) + C (для n ≠ -1)."
                ),
                "questions": [
                    ("Інтегрування є операцією, оберненою до…",
                     [("диференціювання", True), ("додавання", False), ("множення матриць", False), ("округлення", False)]),
                    ("Що геометрично обчислює визначений інтеграл?",
                     [("площу під кривою", True), ("нахил дотичної", False), ("довжину осі", False), ("значення границі", False)]),
                    ("Чому дорівнює ∫x^2 dx?",
                     [("x^3/3 + C", True), ("2x + C", False), ("x^3 + C", False), ("x/3 + C", False)]),
                ],
            },
        ],
    },
]
