# 🗄️ Client Manager (Netology Homework)

Простая программа на Python для управления клиентами с использованием PostgreSQL.

---

## 📋 Описание

Программа позволяет:
- ✅ Создавать структуру базы данных
- ✅ Добавлять новых клиентов (имя, фамилия, email)
- ✅ Добавлять телефоны клиентам (у клиента может быть несколько телефонов или ни одного)
- ✅ Изменять данные клиента
- ✅ Удалять телефоны и клиентов
- ✅ Искать клиентов по имени, фамилии, email или телефону

---

## ⚙️ Требования

- **Python 3.10+**
- **PostgreSQL**
- **psycopg2**

Установка библиотеки:

```bash
pip install psycopg2-binary
```

---

## 🚀 Запуск

1. **Создайте файл `sql_password.py`** с паролем от БД:

```python
# sql_password.py
sql_password = "ваш_пароль_от_postgres"
```

2. **Настройте подключение** в начале файла:

```python
conn = psycopg2.connect(
    database="netology_homework",
    user="postgres", 
    password=sql_password
)
```

3. **Запустите скрипт:**

```bash
python HW_1_work_SQL_from_Python.py
```

> ⚠️ Файл `sql_password.py` добавлен в `.gitignore` — не коммитьте его в репозиторий!

---

## 🗄️ Структура базы данных

### Таблица `clients`
| Поле        | Тип                 | Описание      |
| ----------- | ------------------- | ------------- |
| `client_id` | SERIAL PRIMARY KEY  | Уникальный ID |
| `name`      | VARCHAR(100)        | Имя           |
| `surname`   | VARCHAR(100)        | Фамилия       |
| `email`     | VARCHAR(100) UNIQUE | Email         |

### Таблица `phones`
| Поле        | Тип                        | Описание          |
| ----------- | -------------------------- | ----------------- |
| `phone_id`  | SERIAL PRIMARY KEY         | Уникальный ID     |
| `client_id` | INTEGER REFERENCES clients | Ссылка на клиента |
| `phone`     | VARCHAR(20)                | Номер телефона    |

> При удалении клиента его телефоны удаляются автоматически (`ON DELETE CASCADE`).

---

## 📦 Функции

| Функция                                                                                   | Описание                                  |
| ----------------------------------------------------------------------------------------- | ----------------------------------------- |
| `create_db(cur, conn)`                                                                    | Создаёт таблицы `clients` и `phones`      |
| `add_new_client(cur, conn, name, surname, email)`                                         | Добавляет клиента, возвращает `client_id` |
| `add_phone(cur, conn, client_id, phone)`                                                  | Добавляет телефон клиенту                 |
| `change_client(cur, conn, client_id, name=None, surname=None, email=None)`                | Изменяет данные клиента                   |
| `delete_phone(cur, conn, client_id)`                                                      | Интерактивно удаляет телефон              |
| `delete_client(cur, conn, client_id)`                                                     | Удаляет клиента                           |
| `find_client(cur, conn, client_id=None, name=None, surname=None, email=None, phone=None)` | Поиск по любому параметру                 |

---

## 💻 Пример использования

```python
with conn.cursor() as cur:
    # Создаём таблицы
    create_db(cur, conn)
    
    # Добавляем клиента
    client_id = add_new_client(cur, conn, "Иван", "Иванов", "ivan@example.com")
    
    # Добавляем телефон
    add_phone(cur, conn, client_id, "+79991234567")
    
    # Ищем клиента
    find_client(cur, conn, surname="Иванов")
    
    # Изменяем данные
    change_client(cur, conn, client_id, email="new@example.com")
```

---

## 🔐 Безопасность

- Все запросы параметризованы (защита от SQL-инъекций)
- Пароль вынесен в отдельный файл `sql_password.py`
- Используется `commit()`/`rollback()` для транзакций

---

> 📝 **Задание курса «Базы данных» от Нетологии**  
> - Автор: Васильев Дмитрий
> - Группа: SQLPY-142
> - Дата: 26.03.2026
