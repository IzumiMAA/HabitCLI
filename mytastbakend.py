import hashlib
import json
import os
import re
import secrets
from datetime import datetime

# Файл користувачів лежить поруч зі скриптом, незалежно від того, звідки запущено програму
USERS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "users.json")


#Хешування пароля (пароль у відкритому вигляді не зберігаємо)
def hash_password(password, salt=None):
    if salt is None:
        salt = secrets.token_hex(16)
    pw_hash = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), bytes.fromhex(salt), 100_000
    ).hex()
    return salt, pw_hash


#-------------Users type-------------

#Основний користувач
class User:
    def __init__(self, username, password):
        self.username = username
        self.salt, self.password_hash = hash_password(password)
        self.activity: str | None = None   # рядок або None
        self.tracked: list[str] = []       # список рядків

    def to_dict(self):
        return {
            "type": "base",
            "username": self.username,
            "salt": self.salt,
            "password_hash": self.password_hash,
            "activity": self.activity,
            "tracked": self.tracked,
        }

#Локальне збереження в файл
class UserLocalSaving(User):
    def __init__(self, username, password, folder):
        super().__init__(username, password)
        self.folder = folder

    def to_dict(self):
        data = super().to_dict()
        data["type"] = "local"
        data["folder"] = self.folder
        return data

#Збереження в хмарі за допомогою електронної пошти(автоматичне створення теки для інформації на диску)
class UserCloudSaving(User):
    def __init__(self, username, password, email):
        super().__init__(username, password)
        self.email = email

    def to_dict(self):
        data = super().to_dict()
        data["type"] = "cloud"
        data["email"] = self.email
        return data

#Збереження локально в файл та в хмару
class UserCombined(User):
    def __init__(self, username, password, email, folder):
        super().__init__(username, password)
        self.email = email
        self.folder = folder

    def to_dict(self):
        data = super().to_dict()
        data["type"] = "combined"
        data["email"] = self.email
        data["folder"] = self.folder
        return data


#--------------------StartProg-----------------------

#Завантаження збережених користувачів {логін_малими_літерами: дані}
users = {}
if os.path.exists(USERS_FILE):
    try:
        with open(USERS_FILE, "r", encoding="utf-8") as f:
            users = json.load(f)
    except (json.JSONDecodeError, OSError):
        print("Попередження: не вдалося прочитати файл користувачів, починаємо з порожнього.")
        users = {}

current_user = None #ніхто не увійшов

while current_user is None:
    print("\nВхід в систему")
    print("Якщо у вас немає облікового запису, будь ласка зареєструйтесь."
          "\n1 - реєстрація"
          "\n2 - вхід в систему"
          "\n3 - вихід")

    register_or_login = input("Ваш вибір: ")

    #перевірка на число (текст)
    if register_or_login.isdigit():
        register_or_login = int(register_or_login)
    else:
        print("Введіть ціле число!")
        continue

    #реєстрація
    if register_or_login == 1:
        print ()
        print ("Перший етап")

        print ("="*10,"Способи збереження інформації користувача","="*10)
        print ("1. Локальне збереження",
               "\n2. Збереження в хмарі",
               "\n3. Збереження локально + в хмару")

        saving_method = input("Оберіть спосіб збереження: ")

        #Перевірка значення чи число ціле і чи не текст
        if saving_method.isdigit():
            saving_method = int(saving_method)
        else:
            print("Введіть ціле число!")
            continue

        if saving_method < 1 or saving_method > 3:
            print("Введене число поза діапазоном списку")
            continue

        #Логін (спільний для всіх способів збереження)
        while True:
            username = input("Логін: ").strip()
            if len(username) < 3:
                print("Логін має містити щонайменше 3 символи")
                continue
            if " " in username:
                print("Логін не повинен містити пробілів")
                continue
            if username.lower() in users:
                print("Такий логін уже зайнятий, оберіть інший")
                continue
            break

        #Пароль (спільний для всіх способів збереження)
        while True:
            password = input("Пароль (мінімум 6 символів): ")
            if len(password) < 6:
                print("Пароль занадто короткий")
                continue
            if input("Повторіть пароль: ") != password:
                print("Паролі не збігаються")
                continue
            break

        match saving_method:
            #Створення профілю з локальним збереженням
            case 1:
                while True:
                    folder = input("Folder: ").strip()
                    if not folder:
                        print("Шлях не може бути порожнім")
                        continue
                    try:
                        os.makedirs(folder, exist_ok=True)
                    except OSError as error:
                        print(f"Не вдалося створити теку: {error}")
                        continue
                    break

                user = UserLocalSaving(username, password, folder)

            #Створення профілю з хмарним збереженням
            case 2:
                while True:
                    email = input("Email: ").strip()
                    if re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
                        break
                    print("Некоректний email (приклад: name@example.com)")

                user = UserCloudSaving(username, password, email)

            #Створення користувача з локальним та хмарним збереженням
            case 3:
                while True:
                    folder = input("Folder: ").strip()
                    if not folder:
                        print("Шлях не може бути порожнім")
                        continue
                    try:
                        os.makedirs(folder, exist_ok=True)
                    except OSError as error:
                        print(f"Не вдалося створити теку: {error}")
                        continue
                    break

                while True:
                    email = input("Email: ").strip()
                    if re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
                        break
                    print("Некоректний email (приклад: name@example.com)")

                user = UserCombined(username, password, email, folder)

            case _:
                print("Помилка введення значення")
                continue

        print ("="*10,"User","="*10)
        print (user.username)

        print ("\nДругий етап")

        while True:

            print ("\nСписок видів діяльності:"
                   "\n1. Учень/школа"
                   "\n2. Студент/університет"
                   "\n3. Робота")

            activities = input("Оберіть ваш вид діяльності: ")

            #перевірка правильності введення числа та перевірка на int
            if activities.isdigit():
                activities = int(activities)
                if activities < 1 or activities > 3:
                    print("Введене число поза діапазоном списку")
                    continue
            else:
                print("Введіть ціле число!")
                continue


            match activities:
                case 1:
                    activity_name = "Учень/школа"
                    items = ["Предмети з домашніми завданнями", "Проекти", "Робота",
                             "Додаткове навчання", "Секції/Клуби", "Розклад занять"]
                    MAX_OPTION = len(items)  # кількість пунктів меню
                    while True:
                        print("\nУчень/Школа")
                        print("Оберіть те, що бажаєте відслідковувати/конспектувати/планувати"
                              "\n", " " * 4, "1. Предмети з домашніми завданнями!!!"
                              "\n", " " * 4, "2. Проекти"
                              "\n", " " * 4, "3. Робота"
                              "\n", " " * 4, "4. Додаткове навчання"
                              "\n", " " * 4, "5. Секції/Клуби"
                              "\nРозклад"
                              "\n", " " * 4, "6. Розклад занять")
                        print("Введіть один або кілька номерів через пробіл (наприклад: 2 або 1 3 5)")

                        raw = input("> ").split()

                        # 1. Перевірка на порожній ввід
                        if not raw:
                            print("Помилка: ви нічого не обрали")
                            continue

                        # 2. Перевірка, що всі елементи є числами
                        if not all(item.isdigit() for item in raw):
                            print("Помилка: вводьте лише цифри через пробіл")
                            continue

                        employment_list = list(map(int, raw))

                        # 3. Перевірка діапазону значень
                        if not all(1 <= x <= MAX_OPTION for x in employment_list):
                            print(f"Помилка: обирайте номери від 1 до {MAX_OPTION}")
                            continue

                        # 4. Перевірка на дублікати
                        if len(employment_list) != len(set(employment_list)):
                            print("Помилка: список містить однакові значення")
                            continue

                        break


                case 2:
                    activity_name = "Студент/університет"
                    items = ["Предмети з лабораторними", "Проекти", "Робота",
                             "Додаткове навчання", "Секції/Клуби", "Розклад занять",
                             "Розклад сесії/практики"]
                    MAX_OPTION = len(items)  # кількість пунктів меню
                    while True:
                        print ("\nСтудент/Університет")
                        print ("Оберіть те що бажаєте відслідковувати/конспектувати/планувати"
                                "\n"," "*4,"1. Предмети з лабораторними!!!"
                                "\n"," "*4,"2. Проекти"
                                "\n"," "*4,"3. Робота"
                                "\n"," "*4,"4. Додаткове навчання"
                                "\n"," "*4,"5. Секції/Клуби"
                                "\nРозклад"
                                "\n"," "*4,"6. Розклад занять"
                                "\n"," "*4,"7. Розклад сесії/практики")
                        print("Введіть один або кілька номерів через пробіл (наприклад: 2 або 1 3 5)")

                        raw = input("> ").split()

                        # 1. Перевірка на порожній ввід
                        if not raw:
                            print("Помилка: ви нічого не обрали")
                            continue

                        # 2. Перевірка, що всі елементи є числами
                        if not all(item.isdigit() for item in raw):
                            print("Помилка: вводьте лише цифри через пробіл")
                            continue

                        employment_list = list(map(int, raw))

                        # 3. Перевірка діапазону значень
                        if not all(1 <= x <= MAX_OPTION for x in employment_list):
                            print(f"Помилка: обирайте номери від 1 до {MAX_OPTION}")
                            continue

                        # 4. Перевірка на дублікати
                        if len(employment_list) != len(set(employment_list)):
                            print("Помилка: список містить однакові значення")
                            continue

                        break

                case 3:
                    activity_name = "Робота"
                    items = ["Робота", "Додаткові проекти", "Додаткова робота",
                             "Додаткове навчання", "Розклад робочих годин"]
                    MAX_OPTION = len(items)  # кількість пунктів меню
                    while True:

                        print ("\nРобота")
                        print ("Оберіть те що бажаєте відслідковувати/конспектувати/планувати"
                                "\n"," "*4,"1. Робота"
                                "\n"," "*4,"2. Додаткові проекти"
                                "\n"," "*4,"3. Додаткова робота"
                                "\n"," "*4,"4. Додаткове навчання"
                                "\nРозклад"
                                "\n"," "*4,"5. Розклад робочих годин")
                        print("Введіть один або кілька номерів через пробіл (наприклад: 2 або 1 3 5)")

                        raw = input("> ").split()

                        # 1. Перевірка на порожній ввід
                        if not raw:
                            print("Помилка: ви нічого не обрали")
                            continue

                        # 2. Перевірка, що всі елементи є числами
                        if not all(item.isdigit() for item in raw):
                            print("Помилка: вводьте лише цифри через пробіл")
                            continue

                        employment_list = list(map(int, raw))

                        # 3. Перевірка діапазону значень
                        if not all(1 <= x <= MAX_OPTION for x in employment_list):
                            print(f"Помилка: обирайте номери від 1 до {MAX_OPTION}")
                            continue

                        # 4. Перевірка на дублікати
                        if len(employment_list) != len(set(employment_list)):
                            print("Помилка: список містить однакові значення")
                            continue

                        break

            #Запис вибору в користувача (номери -> назви пунктів)
            user.activity = activity_name
            user.tracked = [items[number - 1] for number in employment_list]

            break   # вихід з циклу вибору виду діяльності

        #Збереження користувача у файл
        users[user.username.lower()] = user.to_dict()
        with open(USERS_FILE, "w", encoding="utf-8") as f:
            json.dump(users, f, ensure_ascii=False, indent=4)

        print(f"\nГотово! Користувача «{user.username}» зареєстровано.")
        print("Ви обрали:", ", ".join(user.tracked))

        current_user = users[user.username.lower()]   # одразу входимо після реєстрації

    #Вхід в систему
    elif register_or_login == 2:
        print("="*10,"\nВхід","="*10)
        for attempt in range(3):
            username = input("Логін: ")
            password = input("Пароль: ")

            record = users.get(username.lower())
            if record is not None and hash_password(password, record["salt"])[1] == record["password_hash"]:
                print("Вхід успішний")
                current_user = record #дані користувача що увійшов
                break
            else:
                print("Невірний логін або пароль")
        else:
            print("Забагато невдалих спроб, повертаємось до початкового меню")


    #Вихід з програми
    elif register_or_login == 3:
        print("До побачення!")
        break

    #Помилка введення правильності значення числа
    else:
        print("Введіть 1, 2 або 3")


#---------------Головне меню--------------

if current_user is not None:
    print(f"\nВітаємо, {current_user['username']}!")
    print("Вид діяльності:", current_user["activity"])
    print("Ви відстежуєте:", ", ".join(current_user["tracked"]))

while current_user is not None:
    print("\n" + "="*10, "Головне меню", "="*10)
    print("1. Головна сторінка")
    print("2. Звички")
    print("3. Статистика")
    print("4. Книги")
    print("5. Налаштування")
    print("6. Напрями діяльності")
    print("0. Вихід")

    main_choice = input("Ваш вибір: ")
    #перевірка на правильність введеного значення

    if int(main_choice) > 6 or int(main_choice) < 0:
        print ("Введено не коректне значення")
        continue

    if main_choice.isdigit():
        main_choice = int(main_choice)
    else:
        print("Введіть ціле число!")
        continue

    match main_choice:
        #Головна сторінка
        case 1:
            print("1. Розклад на день/тиждень/місяць/рік")
            print("2. Найближчі дедлайни")
            print("3. Додати завдання/подію")
            print("4. Видалити подію")
            print("5. Автоскладання розкладу на тиждень")
            print("0. Назад")

            number_menu1 = input("Введіть бажаний номер меню: ")
            #перевірка на правильність введеного значення
            if int(number_menu1) > 5 or int (number_menu1) < 0:
                print("Введено не коректне значення")
                continue

            if number_menu1.isdecimal():
                number_menu1 = int(number_menu1)
            else:
                print("Введіть ціле число!")
                continue

            match number_menu1:
                case 3:
                    print ("\n","="*10,"Додавання новога завдання чи події","="*10)
                    task_event = input("Щоб додати ПОДІЮ введіть - 1/ Щоб додати ЗАВДАННЯ введіть - 2: ")
                    # перевірка на правильність введення значення
                    if int(task_event) > 2 or int(task_event) < 0 :
                        print("Введено не коректне значення")
                        continue
                    if task_event.isdecimal():
                        task_event = int(task_event)
                    else:
                        print("Введіть ціле число!")
                        continue

                    match task_event:
                        #Створення події
                        case 1:
                            print ("\n","="*10,"СТВОРЕННЯ ПОДІЇ","="*10)
                            
                            name_event = input("Назва: ")
                            description_event = input("Опис: ")
                            data_event = input("Введіть дату (ДД.ММ.РРРР): ")

                            #перевірка на коректність дати 
                            try:
                                data_event = datetime.strptime(
                                    data_event, "%d.%m.%Y"
                                    ).date()
                            except ValueError:
                                print("Некоректна дата!")
                                continue

                            # Перевіряємо, чи є список подій
                            if "events" not in current_user:
                                current_user["events"] = []

                            # Створюємо подію
                            event = {
                                "name": name_event,
                                "description": description_event,
                                "date": data_event.isoformat()
                            }

                            # Додаємо подію конкретному користувачу
                            current_user["events"].append(event)

                            # Зберігаємо зміни у JSON
                            
                            print("Подію успішно створено!")











        #Звички
        case 2:
            print("1. Список звичок на сьогодні")
            print("2. Позначити виконану")
            print("3. Додати звичку")
            print("4. Статистика звичок")
            print("5. Видалити звичку")
            print("0. Назад")

        #Статистика
        case 3:
            print("Загальна статистика")
            print("0. Назад")

        #Книги
        case 4:
            print("1. Список книг")
            print("2. Додати книгу")
            print("3. Додати прочитані сторінки")
            print("4. Видалити книгу")
            print("0. Назад")

        #Налаштування
        case 5:
            print("1. Особисті дані")
            print("2. Вигляд програми")
            print("3. Керування часом")
            print("4. Стабільні звички")
            print("0. Назад")

        #Перехід до меню напрямів діяльності (код нижче)
        case 6:
            break

        #Вихід з програми
        case 0:
            print("До побачення!")
            exit()

        case _:
            print("Введіть число від 0 до 6")


#---------------Меню користувачів--------------

if current_user is None:
    print("Вихід")

else:
    print(current_user)

    #перевірки на відомості про користувача
    activity = current_user.get("activity")

    if activity == "Учень/школа" :
        print ("="*10,"Меню","="*10)
        for number, item in enumerate(current_user["tracked"], start=1):
            print(f"{number}. {item}")

        number_list = int(input("Введіть номер значення меню зі списку: "))
        tracked = current_user["tracked"]
        value = tracked[number_list - 1]

        match value:
        #Предмети з домашніми завданнями
            case "Предмети з домашніми завданнями":
                print("1. Список предметів")
                print("2. Список домашніх завдань")
                print("3. Дедлайни домашніх завдань")
                print("4. Розклад предметів")
                print("5. Статистика домашніх завдань")
                print("6. Додати предмет")
                print("7. Видалити")
                print("0. Назад")

        #Проекти
            case "Проекти":
                print("1. Список проєктів")
                print("2. Додати проєкт")
                print("3. Переглянути етапи проєкту")
                print("4. Додати етапи до проєкту")
                print("5. Дедлайни проєктів та етапів")
                print("6. Позначити проєкт активним/неактивним")
                print("7. Позначити виконані/викреслені завдання")
                print("8. Статистика проєктів")
                print("9. Видалити")
                print("0. Назад")

        #Робота
            case "Робота":
                print("1. Розклад робочих годин")
                print("2. Додати відпустку")
                print("3. Робочі завдання")
                print("4. Дедлайни робочих завдань")
                print("5. Видалити")
                print("0. Назад")

        #Додаткове навчання
            case "Додаткове навчання":
                print("1. Теми для вивчення")
                print("2. Підтеми")
                print("3. Додати тему")
                print("4. Позначити вивчені/викреслені")
                print("5. Призупинити вивчення")
                print("6. Статистика навчання")
                print("7. Дедлайни")
                print("8. Видалити")
                print("0. Назад")

        #Секції/Клуби
            case "Секції/Клуби":
                print("1. Список секцій/клубів")
                print("2. Додати секцію/клуб")
                print("3. Розклад секцій")
                print("4. Видалити")
                print("0. Назад")

        #Розклад
            case "Розклад":
                print("Загальний розклад")

        #Розклад занять
            case "Розклад занять":
                print("1. Переглянути розклад")
                print("2. Додати заняття")
                print("3. Змінити заняття")
                print("4. Додаткові події в школі")
                print("5. Видалити заняття")
                print("0. Назад")


    elif activity == "Студент/університет":
        print ("="*10,"Меню","="*10)
        for number, item in enumerate(current_user["tracked"], start=1):
            print(f"{number}. {item}")

        number_list = int(input("Введіть номер значення меню зі списку: "))
        tracked = current_user["tracked"]
        value = tracked[number_list - 1]

        match value:
        #Предмети з лабораторними
            case "Предмети з лабораторними" :
                print("1. Список предметів")
                print("2. Лабораторні по предмету")
                print("3. Дедлайни лабораторних")
                print("4. Статистика виконання")
                print("5. Додати предмет")
                print("6. Видалити")
                print("0. Назад")

        #Проекти
            case "Проекти":
                print("1. Список проєктів")
                print("2. Додати проєкт")
                print("3. Переглянути етапи проєкту")
                print("4. Додати етапи до проєкту")
                print("5. Дедлайни проєктів та етапів")
                print("6. Позначити проєкт активним/неактивним")
                print("7. Позначити виконані/викреслені завдання")
                print("8. Статистика проєктів")
                print("9. Видалити")
                print("0. Назад")

        #Робота
            case "Робота":
                print("1. Розклад робочих годин")
                print("2. Додати відпустку")
                print("3. Робочі завдання")
                print("4. Дедлайни робочих завдань")
                print("5. Видалити")
                print("0. Назад")

        #Додаткове навчання
            case "Додаткове навчання":
                print("1. Теми для вивчення")
                print("2. Підтеми")
                print("3. Додати тему")
                print("4. Позначити вивчені/викреслені")
                print("5. Призупинити вивчення")
                print("6. Статистика навчання")
                print("7. Дедлайни")
                print("8. Видалити")
                print("0. Назад")

        #Секції/Клуби
            case "Секції/Клуби":
                print("1. Список секцій/клубів")
                print("2. Додати секцію/клуб")
                print("3. Розклад секцій")
                print("4. Видалити")
                print("0. Назад")

        #Розклад занять
            case "Розклад занять":
                print("1. Переглянути розклад пар")
                print("2. Додати пару")
                print("3. Змінити пару")
                print("4. Додаткові події в університеті")
                print("5. Видалити пару")
                print("0. Назад")

        #Розклад сесії/практики
            case "Розклад сесії/практики":
                print("1. Переглянути сесію/практику")
                print("2. Додати екзамен/залік/практику")
                print("3. Видалити")
                print("0. Назад")

    else:
        print ("="*10,"Меню","="*10)
        for number, item in enumerate(current_user["tracked"], start=1):
            print(f"{number}. {item}")

        number_list = int(input("Введіть номер значення меню зі списку: "))
        tracked = current_user["tracked"]
        value = tracked[number_list - 1]

        match value:
        #Робота
            case "Робота":
                print("1. Розклад робочих годин")
                print("2. Розклад вихідних")
                print("3. Додати відпустку")
                print("4. Робочі завдання та дедлайни")
                print("5. Статистика виконання")
                print("6. Видалити")
                print("0. Назад")

        #Додаткові проекти
            case "Додаткові проекти":
                print("1. Список проєктів")
                print("2. Додати проєкт")
                print("3. Переглянути етапи проєкту")
                print("4. Додати етапи до проєкту")
                print("5. Дедлайни проєктів та етапів")
                print("6. Позначити проєкт активним/неактивним")
                print("7. Позначити виконані/викреслені завдання")
                print("8. Статистика проєктів")
                print("9. Видалити")
                print("0. Назад")

        #Додаткова робота
            case "Додаткова робота":
                print("1. Розклад робочих годин")
                print("2. Завдання та дедлайни")
                print("3. Додати")
                print("4. Видалити")
                print("0. Назад")

        #Додаткове навчання
            case "Додаткове навчання":
                print("1. Теми для вивчення")
                print("2. Підтеми")
                print("3. Додати тему")
                print("4. Позначити вивчені/викреслені")
                print("5. Призупинити вивчення")
                print("6. Статистика навчання")
                print("7. Дедлайни")
                print("8. Видалити")
                print("0. Назад")

        #Розклад робочих годин
            case "Розклад робочих годин":
                print("1. Переглянути розклад")
                print("2. Налаштування розкладу")
                print("3. Додати зміну")
                print("4. Додати перерву")
                print("5. Змінити")
                print("6. Видалити")
                print("0. Назад")