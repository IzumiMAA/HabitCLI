#-------------Users type-------------

#Основний користувач
class User:
    def __init__(self, username, password):
        self.username = username
        self.password = password

#Локальне збереження в файл
class UserLocalSaving(User):
    def __init__(self, username, password, folder):
        super().__init__(username, password)
        self.folder = folder

#Збереження в хмарі за допомогою електронної пошти(автоматичне створення теки для інформації на диску)
class UserCloudSaving(User):
    def __init__(self, username, password, email):
        super().__init__(username, password)
        self.email = email

#Збереження локально в файл та в хмару
class UserCombined(User):
    def __init__(self, username, password, email, folder):
        super().__init__(username, password)
        self.email = email
        self.folder = folder


#--------------------StartProg-----------------------

while True:
    print ("Вхід в систему")
    print ("Якщо у вас немає облікового запису, будь ласка зареєструйтесь.(Уведіть '1' для реєстрації)>, уведіть '2' для входу в систему: ")

    register_or_login = input()

    #перевірка на число (текст)
    if register_or_login.isdigit():
        register_or_login = int(register_or_login)
    else:
        print("Введіть ціле число!")

    #реєстрація
    if register_or_login == 1:
        print ()
        print ("Перший етап")

        print ("="*10,"Способи збереження інформації користувача","="*10)
        print ("1. Локальне збереження",
               "\n2. Збереження в хмарі",
               "\n3. Збереження локально + в хмару")

        saving_method = input("Оберіть спосіб збереження: ")

        #Перевірка значення чи число ціл і чи не текст
        if saving_method.isdigit():
            saving_method = int(saving_method)
        else:
            print("Введіть ціле число!")

        match saving_method:
            #Створення профілю з локальним збереженням
            case 1: 
                username = input("Логін: ")
                password = input("Пароль: ")            
                folder = input("Folder: ")

                user = UserLocalSaving(username, password, folder)

            #Створення профілю з хмарним збереженням
            case 2: 
                username = input("Логін: ")
                password = input("Пароль: ")
                email = input("Email: ")

                user = UserCloudSaving(username, password, email)

            #Створення користувача з локальним та хмарним збереженням
            case 3:
                username = input("Логін: ")
                password = input("Пароль: ")

                folder = input("Folder: ")
                email = input("Email: ")

                user = UserCombined(username, password, folder, email)

            case _:
                print("Помилка введення значення")

        
        print ("\nДругий етап")

        while True:
            
            print ("\nСписок видів діяльності:"
                   "\n1. Учень/школа"
                   "\n2. Студент/унічерситет"
                   "\n3. Робота")

            activities = input("Оберіть ваш вид діяльності: ")

            #перевірка правильності введення числа та перевірка на int
            if activities.isdigit():
                activities = int(activities)
                if activities < 0 and activities > 3:
                    print("Введене число поза діапазоном списку")
                    continue
            else:
                print("Введіть ціле число!")

    
            match activities:
                case 1:
                    while True:
                        print ("\nУчень/Школа")
                        print ("Оберіть те що бажаєте відслідковувати/конспектувати/планувати"
                                "\n"," "*4,"1. Предмети з домашніми завданнями!!!"
                                "\n"," "*4,"2. Проекти"
                                "\n"," "*4,"3. Робота"
                                "\n"," "*4,"4. Додаткове навчання"
                                "\n"," "*4,"5. Секції/Клуби"
                                "\nРозклад"
                                "\n"," "*4,"6. Розклад занять")

                        employment_list = list(map(int, input().split()))

                        #перевірка діапазону масиву
                        if len(employment_list) > 6:
                            print ("Переповнення доступного діапазону значень")

                        #Перевірка значення на діапазон введеного значення
                        is_valid = all(6 < x < 1 for x in employment_list)
                        if is_valid:
                            print ()
                        else:
                            print("Помилка: Введено значення поза діапазоном списку")

                        #перевірка на однакові значення
                        has_duplicates = len(employment_list) != len(set(employment_list))

    
                case 2:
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
    
                   employment_list = list(map(int, input().split()))
    
                case 3:
                   print ("\nРобота")
                   print ("Оберіть те що бажаєте відслідковувати/конспектувати/планувати"
                           "\n"," "*4,"1. Робота"
                           "\n"," "*4,"2. Додаткові проекти"
                           "\n"," "*4,"3. Додаткова робота"
                           "\n"," "*4,"4. Додаткове навчання"
                           "\nРозклад"
                           "\n"," "*4,"5. Розклад робочих годин")
    
                   employment_list = list(map(int, input().split()))


    #Вхід в систему
    elif register_or_login == 2:
        print("\nВхід")

    #Помилка введення правильності значення числа
    else:
        print("Error")










    

