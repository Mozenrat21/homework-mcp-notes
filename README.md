# Notes MCP Server

Домашнє завдання до заняття 16: **MCP (Model Context Protocol): AI Tools Architecture**.

У цьому проєкті реалізовано власний MCP-сервер з нуля та підключено його до Claude Desktop через `claude_desktop_config.json`.

## 1. Ідея проєкту

Проєкт реалізує простий локальний сервер нотаток.

Claude Desktop може через MCP-сервер:

* додавати нотатки;
* шукати нотатки;
* показувати останні нотатки;
* читати ресурс із короткою статистикою по нотатках.

Дані зберігаються локально у файлі:

```text
data/notes.json
```

Тема обрана з рекомендованих варіантів домашнього завдання — **Notes**.

## 2. Стек

* Python 3.10+
* офіційний пакет `mcp`
* MCP transport: `stdio`
* Claude Desktop
* локальне JSON-сховище

## 3. Структура проєкту

```text
lesson-16-mcp-notes/
├── server.py
├── README.md
├── requirements.txt
├── claude_desktop_config.json
├── data/
│   └── notes.json
└── examples/
    ├── 01_add_note.png
    ├── 02_search_notes.png
    └── 03_list_notes.png
```

## 4. Встановлення

Створити віртуальне середовище:

```powershell
python -m venv .venv
```

Активувати його:

```powershell
.\.venv\Scripts\Activate.ps1
```

Встановити залежності:

```powershell
pip install -r requirements.txt
```

Перевірити версію Python:

```powershell
python --version
```

Очікувано має бути Python 3.10 або новіше.

Перевірити встановлення MCP SDK:

```powershell
pip show mcp
```

## 5. Перевірка сервера локально

Перед підключенням до Claude Desktop сервер можна перевірити локально.

Перевірка синтаксису:

```powershell
python -m py_compile server.py
```

Функціональна перевірка tools і resource:

```powershell
python -c "from server import add_note, search_notes, list_notes, notes_summary; print(add_note('Test note about MCP homework', 'homework')); print(search_notes('MCP')); print(list_notes()); print(notes_summary())"
```

Очікуваний результат:

* нотатка успішно додається;
* пошук знаходить нотатку;
* список останніх нотаток повертається;
* resource повертає JSON-статистику по нотатках.

## 6. Підключення до Claude Desktop

Для підключення MCP-сервера використовується файл:

```text
claude_desktop_config.json
```

Приклад конфігурації:

```json
{
  "mcpServers": {
    "notes-mcp-server": {
      "command": "X:\\dev\\AI engineering\\lesson-16-mcp-notes\\.venv\\Scripts\\python.exe",
      "args": [
        "X:\\dev\\AI engineering\\lesson-16-mcp-notes\\server.py"
      ]
    }
  }
}
```

На Windows цей конфіг потрібно скопіювати у:

```text
%APPDATA%\Claude\claude_desktop_config.json
```

Після зміни конфігу Claude Desktop потрібно повністю перезапустити.

## 7. Tools

Сервер експортує 3 tools.

### 7.1. `add_note`

Додає нову нотатку у локальний JSON-файл.

Аргументи:

| Аргумент | Тип    | Обов’язковий | Опис                                    |
| -------- | ------ | -----------: | --------------------------------------- |
| `text`   | string |          так | Текст нотатки                           |
| `tag`    | string |           ні | Тег нотатки. За замовчуванням `general` |

Приклад запиту в Claude Desktop:

```text
Use notes-mcp-server to add a note: "MCP server works with Claude Desktop" with tag "homework".
```

### 7.2. `search_notes`

Шукає нотатки за текстом. Додатково можна фільтрувати за тегом.

Аргументи:

| Аргумент | Тип     | Обов’язковий | Опис                                                    |
| -------- | ------- | -----------: | ------------------------------------------------------- |
| `query`  | string  |          так | Текст для пошуку                                        |
| `tag`    | string  |           ні | Фільтр за тегом                                         |
| `limit`  | integer |           ні | Максимальна кількість результатів. За замовчуванням `5` |

Приклад запиту в Claude Desktop:

```text
Search my notes for "MCP".
```

### 7.3. `list_notes`

Показує останні збережені нотатки.

Аргументи:

| Аргумент | Тип     | Обов’язковий | Опис                                                 |
| -------- | ------- | -----------: | ---------------------------------------------------- |
| `limit`  | integer |           ні | Максимальна кількість нотаток. За замовчуванням `10` |
| `tag`    | string  |           ні | Фільтр за тегом                                      |

Приклад запиту в Claude Desktop:

```text
Show my latest notes from notes-mcp-server.
```

## 8. Resource

Сервер також експортує resource:

```text
notes://summary
```

Це read-only ресурс, який повертає коротку статистику по збережених нотатках.

Resource містить:

* загальну кількість нотаток;
* кількість нотаток по тегах;
* останні створені нотатки.

Приклад запиту в Claude Desktop:

```text
Can you read the notes://summary resource from notes-mcp-server and explain what it contains?
```

## 9. Приклади діалогів у Claude Desktop

Скріншоти діалогів з Claude Desktop збережені у папці `examples/`.

| Файл                           | Що показує                                  |
| ------------------------------ | ------------------------------------------- |
| `examples/01_add_note.png`     | Claude Desktop викликає tool `add_note`     |
| `examples/02_search_notes.png` | Claude Desktop викликає tool `search_notes` |
| `examples/03_list_notes.png`   | Claude Desktop викликає tool `list_notes`   |

## 10. Обмеження рішення

Поточна реалізація є навчальним прикладом і має такі обмеження:

* нотатки зберігаються у локальному JSON-файлі, а не в базі даних;
* немає авторизації користувачів;
* немає захисту від одночасного запису у файл;
* пошук працює як простий substring search, без embeddings і semantic search;
* сервер призначений для локального використання з Claude Desktop;
* рішення не варто використовувати для чутливих або production-даних;
* час створення нотаток зберігається в UTC.

## 11. Що реалізовано по вимогах ДЗ

| Вимога                          | Реалізація                                                  |
| ------------------------------- | ----------------------------------------------------------- |
| Власний MCP-сервер з нуля       | Реалізовано у `server.py`                                   |
| 2+ tools                        | Реалізовано `add_note`, `search_notes`, `list_notes`        |
| Один tool з required аргументом | `add_note(text)`, `search_notes(query)`                     |
| Один tool з optional аргументом | `tag`, `limit`                                              |
| 1+ resource                     | `notes://summary`                                           |
| Реальна логіка                  | Нотатки реально читаються і записуються у `data/notes.json` |
| Python 3.10+                    | Використано Python 3.12                                     |
| Офіційний пакет `mcp`           | Використано MCP Python SDK                                  |
| Transport `stdio`               | Сервер запускається через `mcp.run(transport="stdio")`      |
| Підключення до Claude Desktop   | Використано `claude_desktop_config.json`                    |
| 3 приклади діалогів             | Додано скріншоти у папку `examples/`                        |

## 12. Висновок

У результаті створено локальний MCP-сервер, який розширює можливості Claude Desktop через власні tools і resource.

Claude Desktop може не просто відповідати текстом, а викликати функції сервера: додавати нотатки, шукати їх, показувати список і читати summary-resource.

Це демонструє базову архітектуру MCP:

```text
Claude Desktop → MCP Client → MCP Server → Tools / Resources → Local Data
```
