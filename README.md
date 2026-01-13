# Chat Messages API

REST API для управления чатами и сообщениями, построенная на Django и Django REST Framework.

## Описание проекта

API предоставляет функциональность для:
- Создания чатов
- Отправки сообщений в чаты
- Получения чатов с последними сообщениями
- Удаления чатов (с каскадным удалением сообщений)

## Технологии

- **Django 4.2.7** - веб-фреймворк
- **Django REST Framework 3.14.0** - для создания REST API
- **PostgreSQL 15** - база данных
- **Docker & Docker Compose** - контейнеризация
- **pytest** - тестирование

## Структура проекта

```
chat-messages-api/
├── chat_api/          # Основной проект Django
│   ├── settings.py    # Настройки проекта
│   ├── urls.py        # Главный URL-конфигуратор
│   └── ...
├── chats/             # Приложение для чатов и сообщений
│   ├── models.py      # Модели Chat и Message
│   ├── views.py       # API endpoints
│   ├── serializers.py # Сериализаторы
│   ├── urls.py        # URL-маршруты
│   └── tests.py       # Тесты
├── docker-compose.yml # Конфигурация Docker Compose
├── Dockerfile         # Образ Docker для приложения
├── requirements.txt   # Зависимости Python
└── README.md          # Документация
```

## Модели данных

### Chat (Чат)
- `id`: int (автоинкремент)
- `title`: str (1-200 символов, не пустой)
- `created_at`: datetime (автоматически)

### Message (Сообщение)
- `id`: int (автоинкремент)
- `chat_id`: int (внешний ключ на Chat)
- `text`: str (1-5000 символов, не пустой)
- `created_at`: datetime (автоматически)

**Связь**: Chat 1—N Message (каскадное удаление)

## API Endpoints

### POST /chats/
Создать новый чат.

**Request Body:**
```json
{
  "title": "Название чата"
}
```

**Response:** 201 Created
```json
{
  "id": 1,
  "title": "Название чата",
  "created_at": "2024-01-01T12:00:00Z",
  "messages": []
}
```

### POST /chats/{id}/messages/
Отправить сообщение в чат.

**Request Body:**
```json
{
  "text": "Текст сообщения"
}
```

**Response:** 201 Created
```json
{
  "id": 1,
  "chat_id": 1,
  "text": "Текст сообщения",
  "created_at": "2024-01-01T12:00:00Z"
}
```

**Ошибки:**
- 404 Not Found - чат не существует

### GET /chats/{id}
Получить чат с последними сообщениями.

**Query Parameters:**
- `limit` (опционально): количество сообщений (по умолчанию 20, максимум 100)

**Response:** 200 OK
```json
{
  "id": 1,
  "title": "Название чата",
  "created_at": "2024-01-01T12:00:00Z",
  "messages": [
    {
      "id": 1,
      "chat_id": 1,
      "text": "Сообщение 1",
      "created_at": "2024-01-01T12:00:00Z"
    },
    {
      "id": 2,
      "chat_id": 1,
      "text": "Сообщение 2",
      "created_at": "2024-01-01T12:01:00Z"
    }
  ]
}
```

**Ошибки:**
- 404 Not Found - чат не существует

### DELETE /chats/{id}
Удалить чат вместе со всеми сообщениями.

**Response:** 204 No Content

**Ошибки:**
- 404 Not Found - чат не существует

## Валидация

### Title (название чата)
- Не может быть пустым
- Длина: 1-200 символов
- Пробелы по краям автоматически обрезаются

### Text (текст сообщения)
- Не может быть пустым
- Длина: 1-5000 символов
- Пробелы по краям автоматически обрезаются

## Запуск проекта

### Требования
- Docker и Docker Compose

### Инструкция по запуску

1. Клонируйте репозиторий:
```bash
git clone <repository-url>
cd chat-messages-api
```

2. Запустите проект с помощью Docker Compose:
```bash
docker-compose up --build
```

Это команда:
- Создаст и запустит контейнер PostgreSQL
- Создаст и запустит контейнер Django приложения
- Выполнит миграции базы данных
- Запустит сервер разработки на порту 8000

3. API будет доступно по адресу: `http://localhost:8000`

### Остановка проекта

```bash
docker-compose down
```

Для удаления данных базы данных:
```bash
docker-compose down -v
```

## Тестирование

Запуск тестов:

```bash
docker-compose exec web pytest
```

С покрытием кода:
```bash
docker-compose exec web pytest --cov=chats
```

## Логгирование

Приложение использует встроенное логгирование Django. Логи выводятся в консоль и включают:
- Создание чатов и сообщений
- Ошибки валидации
- Операции получения и удаления

## Разработка

### Локальная разработка (без Docker)

1. Установите зависимости:
```bash
pip install -r requirements.txt
```

2. Настройте PostgreSQL и создайте базу данных `chat_db`

3. Настройте переменные окружения или отредактируйте `chat_api/settings.py`

4. Выполните миграции:
```bash
python manage.py migrate
```

5. Запустите сервер:
```bash
python manage.py runserver
```

### Создание миграций

```bash
docker-compose exec web python manage.py makemigrations
docker-compose exec web python manage.py migrate
```

## Архитектура

Проект следует принципам чистой архитектуры:
- **Модели** (`models.py`) - бизнес-логика и валидация на уровне модели
- **Сериализаторы** (`serializers.py`) - валидация входных данных и сериализация ответов
- **Views** (`views.py`) - обработка HTTP-запросов
- **URLs** (`urls.py`) - маршрутизация

Все операции с базой данных выполняются через Django ORM, что обеспечивает:
- Защиту от SQL-инъекций
- Каскадное удаление сообщений при удалении чата
- Индексы для оптимизации запросов

## Лицензия

Этот проект создан в рамках тестового задания.
