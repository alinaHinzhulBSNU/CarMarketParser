import os
import time
import random
import pandas as pd
import settings, parser


# PARSING FUNCTION
def parse_data(start_index = None, end_index = None):
    driver = parser.setup_driver()
    
    # ДЖЕРЕЛО ДАНИХ
    source = pd.read_excel(settings.SOURCE)[start_index:end_index]
    print(len(source))

    # ФОРМУВАННЯ РЕЗУЛЬТАТУ
    i = 1
    total = len(source)

    counter = 0
    try:
        result = list()
        for row in source.itertuples(index=False):
            print(f"\rОброблено записів {i} / {total}         ", end="")
            record = dict()

            code = row.Артикул
            brand = row.Бренд
            URL = settings.BASE_URL + str(code)

            # 1. Артикул
            record["Артикул"] = code

            # 2. Бренд
            record["Бренд"] = brand

            # 3. Пошук посилань на картинки
            df = pd.DataFrame(parser.stealth_data_load(driver=driver, URL=URL))

            try:
                record["Зображення"] = ",".join(set(df.loc[
                    df['src'].str.contains(
                        settings.IMG_URL_BLUEPRINT,
                        na=False
                    ), 'src'
                ].to_list()))
            except:
                record["Зображення"] = None

            result.append(record)
            i = i + 1
            counter = counter + 1

            # like human
            if counter == random.randint(10, 16):
                driver.quit()

                time.sleep(random.randint(3, 7))
                
                driver = parser.setup_driver()
                counter = 0
    except:
        if result:
            df = pd.DataFrame(result).to_excel(f"DATA/result_{start_index}_{end_index}.xlsx", index=False)

    # РЕЗУЛЬТАТ
    df = pd.DataFrame(result).to_excel(f"DATA/result_{start_index}_{end_index}.xlsx", index=False)
    
    driver.quit()


# RUN PROGRAM
if __name__ == "__main__":
    print("\n------------------------------------------------\nПАРСИНГ ЗОБРАЖЕНЬ ДЛЯ АВТОЗАПЧАСТИН (EXIST.UA)\n------------------------------------------------\n")
    start_time = time.time()

    while True:
        option = input("\n1 - Продовжити парсинг обраних частин файлу\n2 - Завершити парсинг\n\n")
        
        if option == "1":
            # 1. Задаємо праметри парсингу
            start_index = None
            end_index = None
            total_len = len(pd.read_excel(settings.SOURCE))
            while not start_index and not end_index:
                try:
                    start_index = int(input("\nВведіть номер початкового елемента: "))
                    end_index = int(input(f"Введіть номер кінцевого елемента (їх загалом {total_len}) шт: "))

                    if end_index > total_len or start_index > total_len or start_index > end_index or start_index < 1:
                        start_index = None
                        end_index = None
                except:
                    start_index = None
                    end_index = None
                print()

            # 2. Парсимо дані
            parse_data(start_index=start_index - 1, end_index=end_index)

        elif option == "2":
            break
        
        else:
            print("Неіснуюча опція!")

    # 3. Пишемо все в один файл
    path = os.getcwd()

    try:
        df = pd.DataFrame()
        for f in os.listdir("DATA/"):
            data = pd.read_excel(f"DATA/{f}")
            df = pd.concat([df, data])
       
        df = df.drop_duplicates()
        df = df[df["Зображення"].notna()]
        
        df.to_excel(f"ALL_DATA.xlsx", index=False)
    except:
        print("Помилка запису зведеного файлу!")

    end_time = time.time()
    print(f"\nЧас парсингу даних ВСІХ виробників: {(end_time - start_time) / 60:.2f} хв\n")
