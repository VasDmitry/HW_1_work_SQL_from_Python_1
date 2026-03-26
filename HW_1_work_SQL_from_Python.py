import psycopg2
from sql_password import sql_password

conn = psycopg2.connect(database="netology_homework", user="postgres", password=sql_password)

def create_db(cur, conn):
    try:
        # Создаем таблицу clients
        cur.execute("""
                CREATE TABLE IF NOT EXISTS clients(
                client_id SERIAL PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                surname VARCHAR(100) NOT NULL,
                email VARCHAR(100) NOT NULL UNIQUE);
                """)
        
        # Создаем таблицу phones
        cur.execute("""
                CREATE TABLE IF NOT EXISTS phones(
                phone_id SERIAL PRIMARY KEY,
                client_id INTEGER REFERENCES clients(client_id) ON DELETE CASCADE,
                phone VARCHAR(20) NOT NULL);
                """)
                
        conn.commit()
        print(f"✅ Структура БД успешно создана")
    except Exception as e:
        conn.rollback()
        print(f"❌ Ошибка создания БД: {e}")
        raise
    return 

def add_new_client(cur, conn, name: str, surname: str, email: str) -> int:
    name = name.strip()
    surname = surname.strip()
    email = email.strip()

    if not name or not surname or not email:
        raise ValueError("❌ Ошибка при вводе имени, фамилии или email. Проверьте вводимые данные.")
    
    if '@' not in email:
        raise ValueError("❌ Ошибка. Похоже, что вы ввели некорректный email.")

    try:
        cur.execute("""
                INSERT INTO clients(name, surname, email) 
                VALUES(%s, %s, %s)
                RETURNING client_id, name, surname;
                """, (name, surname, email))
        client_id = cur.fetchone()[0]
        conn.commit()
        print(f"✅ Новый клиент {name} {surname} с email {email} добавлен в таблицу clients. client_id: {client_id}")
        return client_id

    except Exception as e:
        conn.rollback()
        print(f"❌ Ошибка добавления нового клиента: {e}")
        raise

def add_phone(cur, conn, client_id: int, phone: str) -> int:
    """
    Добавляет новый телефон в таблицу phones по id клиента.
    """
    
    if not (type(client_id) == int):
        raise ValueError("❌ Ошибка. ID клиента должен быть числом.")
    
    phone = phone.strip()
    
    if not phone:
        raise ValueError("❌ Ошибка. Номер телефона обязателен.")
    
    try:
        cur.execute("""
                SELECT 1 FROM phones
                WHERE client_id = %s AND phone = %s;
                """, (client_id, phone))
        
        if cur.fetchone():
            raise ValueError(f"⚠️ Телефон {phone} для клиента с ID {client_id} уже существует.")
        
        cur.execute("""
                INSERT INTO phones(client_id, phone) 
                VALUES(%s, %s)
                RETURNING phone_id, client_id, phone;
                """, (client_id, phone))
        phone_id = cur.fetchone()[0]
        conn.commit()
        print(f"✅ Новый номер телефон {phone} для клиента с ID {client_id} добавлен в таблицу phones. phone_id: {phone_id}")
        return phone_id

    except Exception as e:
        conn.rollback()
        print(f"❌ Ошибка добавления нового номера телефона: {e}")
        raise

def change_client(cur, conn, client_id: int, name: str = None, surname: str = None, email: str = None):
    """
    Изменяет данные клиента в таблице clients.
    Выводит, какие именно поля и на что изменились.
    """
    try:
        # ✅ Шаг 1: Получаем текущие данные клиента
        cur.execute("""
            SELECT name, surname, email FROM clients 
            WHERE client_id = %s
            """, (client_id,))
        
        current_data = cur.fetchone()
        
        if not current_data:
            raise ValueError(f"Клиент с ID {client_id} не найден")
        
        old_name, old_surname, old_email = current_data
        
        # ✅ Шаг 2: Формируем список изменений
        client_find_fields = []
        client_values = []
        changes = []  # ✅ Для вывода: (поле, старое, новое)
        
        if name is not None:
            name = name.strip()
            if not name:
                raise ValueError("Имя не может быть пустым")
            if name != old_name:  # ✅ Только если значение изменилось
                client_find_fields.append("name = %s")
                client_values.append(name)
                changes.append(f"name: '{old_name}' → '{name}'")
        
        if surname is not None:
            surname = surname.strip()
            if not surname:
                raise ValueError("Фамилия не может быть пустой")
            if surname != old_surname:  # ✅ Только если значение изменилось
                client_find_fields.append("surname = %s")
                client_values.append(surname)
                changes.append(f"surname: '{old_surname}' → '{surname}'")
        
        if email is not None:
            email = email.strip()
            if not email or '@' not in email:
                raise ValueError("Некорректный email")
            if email != old_email:  # ✅ Только если значение изменилось
                client_find_fields.append("email = %s")
                client_values.append(email)
                changes.append(f"email: '{old_email}' → '{email}'")
        
        # ✅ Шаг 3: Проверяем, что есть изменения
        if not client_find_fields:
            raise ValueError("Нет изменений для обновления (все значения совпадают с текущими)")
        
        # ✅ Шаг 4: Выполняем UPDATE
        client_values.append(client_id)
        query = f"""
            UPDATE clients 
            SET {', '.join(client_find_fields)} 
            WHERE client_id = %s
            """
        cur.execute(query, client_values)
        
        if cur.rowcount == 0:
            raise ValueError(f"Клиент с ID {client_id} не найден")
        
        conn.commit()
        
        # ✅ Шаг 5: Выводим изменения
        print(f"✅ Данные клиента с ID {client_id} успешно изменены:")
        for change in changes:
            print(f"   📝 {change}")
        
    except Exception as e:
        conn.rollback()
        print(f"❌ Ошибка изменения данных клиента: {e}")
        raise

def delete_phone(cur, conn, client_id: int):
    """
        Выводит все существующие телефоны из таблицы phones по client_id 
        и удаляет выбранный из списка.
    """
    try:
        cur.execute("""
                    SELECT phone_id, phone FROM phones
                    WHERE client_id = %s;
                    """, (client_id,))
        
        current_data = cur.fetchall()

        if not current_data:
            raise ValueError(f"⚠️ У клиента с ID {client_id} нет телефонов в таблице phones.")
        
        print(f"Id телефонов и номера телефонов для клиента с client_id: {client_id}:")

        phone_ids = []
        for phone_id, phone in current_data:
            print(f"📃 phone_id: {phone_id}, phone: {phone}")
            phone_ids.append(phone_id)

        try:
            phone_id = int(input('Введите phone_id, который хотите удалить или 0, если передумали: '))
        except ValueError:
            raise ValueError("❌ Введите корректное число")

        if phone_id == 0:
            print("⚠️ Удаление отменено пользователем.")
            return

        if phone_id not in phone_ids:
            raise ValueError("❌ Такого phone_id не существует. Удаление прервано.")

        cur.execute("""
                    DELETE FROM phones
                    WHERE phone_id = %s;
                    """, (phone_id,))

        conn.commit()
        print(f"✅ Телефон с phone_id {phone_id} для клиента с client_id {client_id} удален из таблицы phones.") 

    except Exception as e:
        conn.rollback()
        print(f"❌ Ошибка удаления номера телефона: {e}")
        raise

def delete_client(cur, conn, client_id: int):
    """
    Удаляет клиента по client_id.
    """
    try:
        # ✅ Шаг 1: Получаем текущие данные клиента
        cur.execute("""
            SELECT * FROM clients 
            WHERE client_id = %s
            """, (client_id,))
        
        current_data = cur.fetchone()
        
        if not current_data:
            raise ValueError(f"Клиент с ID {client_id} не найден")
        
        # ✅ Шаг 2: Удаляем клиента из таблицы clients
        cur.execute("""
                    DELETE FROM clients
                    WHERE client_id = %s;
                    """, (client_id,))
        
        conn.commit()
        print(f"✅ Клиент с client_id {client_id} удален из таблицы clients.")

    except Exception as e:
        conn.rollback()
        print(f"❌ Ошибка удаления клиента: {e}")
        raise

def find_client(cur, conn, client_id: int = None, name: str = None, 
                surname: str = None, email: str = None, phone: str = None):
    """
    Поиск клиента по client_id, имени, фамилии, email или номеру телефона.
    Все параметры необязательны — можно комбинировать.
    """
    try:
        # ✅ Шаг 1: Проверяем, что передан хотя бы один параметр
        if not any([client_id, name, surname, email, phone]):
            raise ValueError("Укажите хотя бы один параметр для поиска!")
        
        # ✅ Шаг 2: Формируем динамический запрос с JOIN
        query = """
            SELECT DISTINCT 
                c.client_id, 
                c.name, 
                c.surname, 
                c.email,
                p.phone
            FROM clients c
            LEFT JOIN phones p ON c.client_id = p.client_id
            WHERE 1=1
        """
        
        values = []
        finding_print = []
        
        # Поиск по client_id (точное совпадение)
        if client_id is not None:
            query += " AND c.client_id = %s"
            values.append(client_id)
            finding_print.append(f"client_id = {client_id}")
        
        # Поиск по имени (частичное совпадение, регистронезависимо)
        if name is not None:
            name = name.strip()
            if name:
                query += " AND c.name ILIKE %s"
                values.append(f"%{name}%")
                finding_print.append(f"name = '{name}'")
        
        # Поиск по фамилии (частичное совпадение, регистронезависимо)
        if surname is not None:
            surname = surname.strip()
            if surname:
                query += " AND c.surname ILIKE %s"
                values.append(f"%{surname}%")
                finding_print.append(f"surname = '{surname}'")
        
        # Поиск по email (частичное совпадение, регистронезависимо)
        if email is not None:
            email = email.strip()
            if email:
                query += " AND c.email ILIKE %s"
                values.append(f"%{email}%")
                finding_print.append(f"email = '{email}'")
        
        # Поиск по телефону (частичное совпадение)
        if phone is not None:
            phone = phone.strip()
            if phone:
                query += " AND p.phone ILIKE %s"
                values.append(f"%{phone}%")
                finding_print.append(f"phone = '{phone}'")
        
        # ✅ Шаг 3: Выполняем запрос
        cur.execute(query, values)
        results = cur.fetchall()
        
        # ✅ Шаг 4: Обрабатываем результаты
        if not results:
            print(f"✅ Поиск завершен. ❌ Клиент с {', '.join(finding_print)} не найден.")
            return None
        
        # ✅ Шаг 5: Группируем телефоны по клиенту
        clients_dict = {}
        for row in results:
            cid, cname, csurname, cemail, cphone = row
            
            if cid not in clients_dict:
                clients_dict[cid] = {
                    'client_id': cid,
                    'name': cname,
                    'surname': csurname,
                    'email': cemail,
                    'phones': []
                }
            
            if cphone:
                clients_dict[cid]['phones'].append(cphone)
        
        # ✅ Шаг 6: Выводим результаты
        print(f"\n✅ Поиск завершен. ✅ Найдено клиентов: {len(clients_dict)}")
        print(f"   Параметры поиска: {', '.join(finding_print)}")
        print("-" * 80)
        
        for client in clients_dict.values():
            print(f"👤 client_id: {client['client_id']}")
            print(f"   Имя: {client['name']}")
            print(f"   Фамилия: {client['surname']}")
            print(f"   Email: {client['email']}")
            print(f"   Телефоны: {', '.join(client['phones']) if client['phones'] else 'нет'}")
            print("-" * 80)
        
        return clients_dict
    
    except Exception as e:
        conn.rollback()
        print(f"❌ Ошибка поиска клиента: {e}")
        raise

# 📝 Проверка работы функций
with conn.cursor() as cur:
    cur.execute("""
                DROP TABLE clients CASCADE;
                DROP TABLE phones;
                """)
    
    # ✅ Создание БД
    create_db(cur, conn)

    # ✅ Добавление клиента
    add_new_client(cur, conn, name='Дмитрий', surname='Васильев', email='vd@mail.com')
    add_new_client(cur, conn, name='Александр', surname='Васильев', email='va@mail.com')
    add_new_client(cur, conn, name='Виталий', surname='Васильев', email='vv@mail.com')
    
    # ✅ Добвление телефона
    add_phone(cur, conn, client_id=1, phone='89997774343')
    add_phone(cur, conn, client_id=1, phone='7777777')
    add_phone(cur, conn, client_id=2, phone='+7(909)0909090')

    # ✅ Изменение данных клиента
    change_client(cur, conn, 1, name='Дима', email='vdd@mail.com')

    # ✅ Удаление телефона
    delete_phone(cur, conn, client_id=1)

    # ✅ Удаление клиента
    delete_client(cur, conn, client_id=3)

    # ✅ Поиск клиента
    find_client(cur, conn, surname='васильев')
    find_client(cur, conn, email='vs_dim@mail.ru')

conn.close()