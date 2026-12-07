import os
import re
from datetime import datetime

from backend.core.user import (
    User,
    UserLocalSaving,
    UserCloudSaving,
    UserCombined,
)
from backend.core.security import hash_password
from backend.database.connection import load_users, save_users


def run_app():
    # Завантаження збережених користувачів:
    # {логін_малими_літерами: дані}
    users = load_users()
    current_user = None

    # -------------------- Вхід / реєстрація --------------------

    while current_user is None:
        print("\nВхід в систему")
        print(
            "Якщо у вас немає облікового запису, будь ласка зареєструйтесь."
            "\n1 - реєстрація"
            "\n2 - вхід в систему"
            "\n3 - вихід"
        )

        register_or_login = input("Ваш вибір: ")

        if not register_or_login.isdigit():
            print("Введіть ціле число!")
            continue

        register_or_login = int(register_or_login)

        # Реєстрація
        if register_or_login == 1:
            print()
            print("Перший етап")
            print("=" * 10, "Способи збереження інформації користувача", "=" * 10)
            print(
                "1. Локальне збереження",
                "\n2. Збереження в хмарі",
                "\n3. Збереження локально + в хмару",
            )

            saving_method = input("Оберіть спосіб збереження: ")

            if not saving_method.isdigit():
                print("Введіть ціле число!")
                continue

            saving_method = int(saving_method)

            if saving_method < 1 or saving_method > 3:
                print("Введене число поза діапазоном списку")
                continue

            # Логін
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

            # Пароль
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
                # Локальне збереження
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

                # Хмарне збереження
                case 2:
                    while True:
                        email = input("Email: ").strip()

                        if re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
                            break

                        print("Некоректний email (приклад: name@example.com)")

                    user = UserCloudSaving(username, password, email)

                # Локальне та хмарне збереження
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

            print("=" * 10, "User", "=" * 10)
            print(user.username)
            print("\nДругий етап")

            # Вибір виду діяльності та розділів
            while True:
                print(
                    "\nСписок видів діяльності:"
                    "\n1. Учень/школа"
                    "\n2. Студент/університет"
                    "\n3. Робота"
                )

                activities = input("Оберіть ваш вид діяльності: ")

                if not activities.isdigit():
                    print("Введіть ціле число!")
                    continue

                activities = int(activities)

                if activities < 1 or activities > 3:
                    print("Введене число поза діапазоном списку")
                    continue

                match activities:
                    case 1:
                        activity_name = "Учень/школа"
                        items = [
                            "Предмети з домашніми завданнями",
                            "Проекти",
                            "Робота",
                            "Додаткове навчання",
                            "Секції/Клуби",
                            "Розклад занять",
                        ]

                    case 2:
                        activity_name = "Студент/університет"
                        items = [
                            "Предмети з лабораторними",
                            "Проекти",
                            "Робота",
                            "Додаткове навчання",
                            "Секції/Клуби",
                            "Розклад занять",
                            "Розклад сесії/практики",
                        ]

                    case 3:
                        activity_name = "Робота"
                        items = [
                            "Робота",
                            "Додаткові проекти",
                            "Додаткова робота",
                            "Додаткове навчання",
                            "Розклад робочих годин",
                        ]

                max_option = len(items)

                while True:
                    print(f"\n{activity_name}")
                    print("Оберіть те, що бажаєте відслідковувати/конспектувати/планувати")

                    for number, item in enumerate(items, start=1):
                        print(f"    {number}. {item}")

                    print(
                        "Введіть один або кілька номерів через пробіл "
                        "(наприклад: 2 або 1 3 5)"
                    )

                    raw = input("> ").split()

                    if not raw:
                        print("Помилка: ви нічого не обрали")
                        continue

                    if not all(item.isdigit() for item in raw):
                        print("Помилка: вводьте лише цифри через пробіл")
                        continue

                    employment_list = list(map(int, raw))

                    if not all(1 <= number <= max_option for number in employment_list):
                        print(f"Помилка: обирайте номери від 1 до {max_option}")
                        continue

                    if len(employment_list) != len(set(employment_list)):
                        print("Помилка: список містить однакові значення")
                        continue

                    break

                user.activity = activity_name
                user.tracked = [items[number - 1] for number in employment_list]
                break

            # Збереження нового користувача
            users[user.username.lower()] = user.to_dict()
            save_users(users)

            print(f"\nГотово! Користувача «{user.username}» зареєстровано.")
            print("Ви обрали:", ", ".join(user.tracked))

            # Одразу входимо після реєстрації
            current_user = users[user.username.lower()]

        # Вхід у систему
        elif register_or_login == 2:
            print("=" * 10, "\nВхід", "=" * 10)

            for attempt in range(3):
                username = input("Логін: ")
                password = input("Пароль: ")

                record = users.get(username.lower())

                if (
                    record is not None
                    and hash_password(password, record["salt"])[1]
                    == record["password_hash"]
                ):
                    print("Вхід успішний")
                    current_user = record
                    break
                else:
                    print("Невірний логін або пароль")
            else:
                print("Забагато невдалих спроб, повертаємось до початкового меню")

        # Вихід
        elif register_or_login == 3:
            print("До побачення!")
            return

        else:
            print("Введіть 1, 2 або 3")

    # -------------------- Головне меню --------------------

    if current_user is not None:
        print(f"\nВітаємо, {current_user['username']}!")
        print("Вид діяльності:", current_user["activity"])
        print("Ви відстежуєте:", ", ".join(current_user["tracked"]))

    while current_user is not None:
        print("\n" + "=" * 10, "Головне меню", "=" * 10)
        print("1. Головна сторінка")
        print("2. Звички")
        print("3. Статистика")
        print("4. Книги")
        print("5. Налаштування")
        print("6. Напрями діяльності")
        print("0. Вихід")

        main_choice = input("Ваш вибір: ")

        if not main_choice.isdigit():
            print("Введіть ціле число!")
            continue

        main_choice = int(main_choice)

        if not 0 <= main_choice <= 6:
            print("Введено не коректне значення")
            continue

        match main_choice:
            # Головна сторінка
            case 1:
                print("1. Розклад на день/тиждень/місяць/рік")
                print("2. Найближчі дедлайни")
                print("3. Додати завдання/подію")
                print("4. Видалити подію/завдання")
                print("5. Автоскладання розкладу на тиждень")
                print("0. Назад")

                number_menu1 = input("Введіть бажаний номер меню: ")

                if not number_menu1.isdigit():
                    print("Введіть ціле число!")
                    continue

                number_menu1 = int(number_menu1)

                if not 0 <= number_menu1 <= 5:
                    print("Введено не коректне значення")
                    continue

                match number_menu1:
                    case 1:
                        print()
                        print("="*30)
                        
                        print("1. Розклад на день")
                        print("2. Розклад на тиждень")
                        print("3. Розклад на місяць")
                        print("4. Розклад на рік")

                        number_schedule = int(input("Введіть номер сиписку: "))

                        match number_schedule:
                            case 1:
                                print()
                                print("="*10,"Розклад на день","="*10)


                            case 2:
                                print()
                                print("="*10,"Розклад на тиждень","="*10)

                            case 3:
                                print()
                                print("="*10,"Розклад на місяць","="*10)

                            case 4:
                                print()
                                print("="*10,"Розклад на рік","="*10)
                                

                                
                    case 3:
                        print(
                            "\n",
                            "=" * 10,
                            "Додавання нового завдання чи події",
                            "=" * 10,
                        )

                        task_event = input(
                            "Щоб додати ПОДІЮ введіть - 1 / "
                            "Щоб додати ЗАВДАННЯ введіть - 2: "
                        )

                        if not task_event.isdigit():
                            print("Введіть ціле число!")
                            continue

                        task_event = int(task_event)

                        if task_event not in (1, 2):
                            print("Введено не коректне значення")
                            continue

                        match task_event:
                            # Створення події
                            case 1:
                                print("\n", "=" * 10, "СТВОРЕННЯ ПОДІЇ", "=" * 10)

                                name_event = input("Назва: ")
                                description_event = input("Опис: ")
                                data_event = input("Введіть дату (ДД.ММ.РРРР): ")

                                try:
                                    data_event = datetime.strptime(
                                        data_event, "%d.%m.%Y"
                                    ).date()
                                except ValueError:
                                    print("Некоректна дата")
                                    continue

                                event = {
                                    "name": name_event,
                                    "description": description_event,
                                    "date": data_event
                                }

                                if "events" not in current_user:
                                    current_user["events"] = []

                                current_user["events"].append(event)
                                events = current_user.get("events", [])


                                save_users(users)

                                print ("Подію успішно створено!")

             

                            # Створення завдання
                            case 2:
                                print("\n", "=" * 10, "СТВОРЕННЯ ЗАВДАННЯ", "=" * 10)

                                name_task = input("Назва: ")
                                description_task = input("Опис: ")
                                date_task = input("Введіть дату (ДД.ММ.РРРР): ")

                                try:
                                    date_task = datetime.strptime(
                                        date_task, "%d.%m.%Y"
                                    ).date()
                                except ValueError:
                                    print("Некоректна дата")
                                    continue

                                task = {
                                    "name": name_task,
                                    "description": description_task,
                                    "date": date_task
                                }

                                if "tasks" not in current_user:
                                    current_user["tasks"] = []

                                current_user["tasks"].append(task)
                                tasks = current_user.get("tasks", [])

                                save_users(users)

                                print ("Завдання успішно створено!")


                                pass

                    case 4:
                        print("="*10,"ВИДАЛЕННЯ ПОДІЇ/ЗАВДАННЯ","="*10)

                        event_or_task = int(input("1 - видалити подію/2 - видалити завдання: "))

                        #-----------------------видалення події--------------------
                        if event_or_task == 1:
                            print ("ПОДІЇ")

                            for number, event in enumerate(events, start=1):
                                print(f"{number}. {event['name']} | {event['date']}")

                            number_event = input("Введіть номер події: ")

                            if number_event.isdigit():
                                number_event = int(number_event)

                                if 1 <= number_event <= len(events):
                                    selected_event = events[number_event - 1]
                                    deleted_event = events.pop(number_event - 1)
                                    save_users(users)
                                    print(f"Подію «{deleted_event['name']}» успішно видалено!")

                                else:
                                    print("Події з таким номером не існує")

                            else:
                                print("Введіть ціле число!")

                        #----------------------видалення завдання-------------------
                        elif event_or_task == 2:
                            print ("ЗАВДАННЯ")

                            for number, task in enumerate(tasks, start=1):
                                print(f"{number}. {task['name']} | {task['date']}")

                            number_task = input("Введіть номер завдання: ")

                            if number_task.isdigit():
                                number_task = int(number_task)

                                if 1 <= number_task <= len(tasks):
                                    selected_task = tasks[number_task - 1]
                                    deleted_task = tasks.pop(number_task - 1)
                                    save_users(users)
                                    print(f"Подію «{deleted_task['name']}» успішно видалено!")

                                else:
                                    print("Події з таким номером не існує")

                            else:
                                print("Введіть ціле число!")
                        else:
                            print ("Некоректно введено значення!")
                            continue
                        pass

                    case 0:
                        continue

                    case _:
                        pass

            # Звички
            case 2:
                print("1. Список звичок на сьогодні")
                print("2. Позначити виконану")
                print("3. Додати звичку")
                print("4. Статистика звичок")
                print("5. Видалити звичку")
                print("0. Назад")

            # Статистика
            case 3:
                print("Загальна статистика")
                print("0. Назад")

            # Книги
            case 4:
                print("1. Список книг")
                print("2. Додати книгу")
                print("3. Додати прочитані сторінки")
                print("4. Видалити книгу")
                print("0. Назад")

            # Налаштування
            case 5:
                print("1. Особисті дані")
                print("2. Вигляд програми")
                print("3. Керування часом")
                print("4. Стабільні звички")
                print("0. Назад")

            # Перехід до меню напрямів діяльності
            case 6:
                break

            # Вихід з програми
            case 0:
                print("До побачення!")
                return

            case _:
                print("Введіть число від 0 до 6")

    # -------------------- Меню напрямів діяльності --------------------

    if current_user is None:
        print("Вихід")
        return

    print(current_user)

    activity = current_user.get("activity")

    if activity == "Учень/школа":
        print("=" * 10, "Меню", "=" * 10)

        for number, item in enumerate(current_user["tracked"], start=1):
            print(f"{number}. {item}")

        number_list = input("Введіть номер значення меню зі списку: ")

        if not number_list.isdigit():
            print("Введіть ціле число!")
            return

        number_list = int(number_list)
        tracked = current_user["tracked"]

        if not 1 <= number_list <= len(tracked):
            print("Такого пункту меню немає")
            return

        value = tracked[number_list - 1]

        match value:
            case "Предмети з домашніми завданнями":
                print("1. Список предметів")
                print("2. Список домашніх завдань")
                print("3. Дедлайни домашніх завдань")
                print("4. Розклад предметів")
                print("5. Статистика домашніх завдань")
                print("6. Додати предмет")
                print("7. Видалити")
                print("0. Назад")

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

            case "Робота":
                print("1. Розклад робочих годин")
                print("2. Додати відпустку")
                print("3. Робочі завдання")
                print("4. Дедлайни робочих завдань")
                print("5. Видалити")
                print("0. Назад")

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

            case "Секції/Клуби":
                print("1. Список секцій/клубів")
                print("2. Додати секцію/клуб")
                print("3. Розклад секцій")
                print("4. Видалити")
                print("0. Назад")

            case "Розклад":
                print("Загальний розклад")

            case "Розклад занять":
                print("1. Переглянути розклад")
                print("2. Додати заняття")
                print("3. Змінити заняття")
                print("4. Додаткові події в школі")
                print("5. Видалити заняття")
                print("0. Назад")

    elif activity == "Студент/університет":
        print("=" * 10, "Меню", "=" * 10)

        for number, item in enumerate(current_user["tracked"], start=1):
            print(f"{number}. {item}")

        number_list = input("Введіть номер значення меню зі списку: ")

        if not number_list.isdigit():
            print("Введіть ціле число!")
            return

        number_list = int(number_list)
        tracked = current_user["tracked"]

        if not 1 <= number_list <= len(tracked):
            print("Такого пункту меню немає")
            return

        value = tracked[number_list - 1]

        match value:
            case "Предмети з лабораторними":
                print("1. Список предметів")
                print("2. Лабораторні по предмету")
                print("3. Дедлайни лабораторних")
                print("4. Статистика виконання")
                print("5. Додати предмет")
                print("6. Видалити")
                print("0. Назад")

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

            case "Робота":
                print("1. Розклад робочих годин")
                print("2. Додати відпустку")
                print("3. Робочі завдання")
                print("4. Дедлайни робочих завдань")
                print("5. Видалити")
                print("0. Назад")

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

            case "Секції/Клуби":
                print("1. Список секцій/клубів")
                print("2. Додати секцію/клуб")
                print("3. Розклад секцій")
                print("4. Видалити")
                print("0. Назад")

            case "Розклад занять":
                print("1. Переглянути розклад пар")
                print("2. Додати пару")
                print("3. Змінити пару")
                print("4. Додаткові події в університеті")
                print("5. Видалити пару")
                print("0. Назад")

            case "Розклад сесії/практики":
                print("1. Переглянути сесію/практику")
                print("2. Додати екзамен/залік/практику")
                print("3. Видалити")
                print("0. Назад")

    else:
        print("=" * 10, "Меню", "=" * 10)

        for number, item in enumerate(current_user["tracked"], start=1):
            print(f"{number}. {item}")

        number_list = input("Введіть номер значення меню зі списку: ")

        if not number_list.isdigit():
            print("Введіть ціле число!")
            return

        number_list = int(number_list)
        tracked = current_user["tracked"]

        if not 1 <= number_list <= len(tracked):
            print("Такого пункту меню немає")
            return

        value = tracked[number_list - 1]

        match value:
            case "Робота":
                print("1. Розклад робочих годин")
                print("2. Розклад вихідних")
                print("3. Додати відпустку")
                print("4. Робочі завдання та дедлайни")
                print("5. Статистика виконання")
                print("6. Видалити")
                print("0. Назад")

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

            case "Додаткова робота":
                print("1. Розклад робочих годин")
                print("2. Завдання та дедлайни")
                print("3. Додати")
                print("4. Видалити")
                print("0. Назад")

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

            case "Розклад робочих годин":
                print("1. Переглянути розклад")
                print("2. Налаштування розкладу")
                print("3. Додати зміну")
                print("4. Додати перерву")
                print("5. Змінити")
                print("6. Видалити")
                print("0. Назад")


if __name__ == "__main__":
    run_app()
