import requests
import json
import os
from datetime import datetime

URL = "https://www.cbr-xml-daily.ru/daily_json.js"
SAVE_FILE = "save.json"

def load_currency_data():
    try:
        response = requests.get(URL, timeout=10)
        response.raise_for_status()
        data = response.json()
        print(f" Данные успешно загружены: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        return data['Valute']
    except requests.exceptions.RequestException as e:
        print(f" Ошибка загрузки данных: {e}")
        return None
    except (KeyError, json.JSONDecodeError) as e:
        print(f" Ошибка обработки данных: {e}")
        return None

def load_groups():
    try:
        with open(SAVE_FILE, 'r', encoding='utf-8') as file:
            return json.load(file)
    except FileNotFoundError:
        return {}
    except json.JSONDecodeError:
        print("Файл сохранения поврежден. Создаем новый")
        return {}

def save_groups(groups):
    with open(SAVE_FILE, 'w', encoding='utf-8') as file:
        json.dump(groups, file, ensure_ascii=False, indent=2)
    print("Группы сохранены в файл!")

def display_all_currencies(currencies):
    if not currencies:
        print("Нет данных для отображения")
        return
    
    print("\n" + "="*100)
    print(" ТЕКУЩИЙ КУРС ВСЕХ ВАЛЮТ (к 1 рублю)")
    print("="*100)
    print(f"{'Код':<6} {'Валюта':<40} {'Номинал':<10} {'Курс':<15} {'Изменение':<10}")
    print("-"*100)
    
    for code, info in sorted(currencies.items()):
        change = info['Value'] - info['Previous']
        change_symbol = "▲" if change > 0 else "▼" if change < 0 else "•"
        
        rate = info['Value'] / info['Nominal']
        
        print(f"{code:<6} {info['Name'][:38]:<40} {info['Nominal']:<10} {rate:>10.4f} ₽   {change_symbol} {abs(change):.4f}")
    
    print("="*100)

def display_currency_by_code(currencies, code):
    code = code.upper()
    if code in currencies:
        info = currencies[code]
        print(f"\n {info['Name']} ({code})")
        print("-"*50)
        print(f" Номинал: {info['Nominal']}")
        print(f" Курс: {info['Value']} ₽ за {info['Nominal']} {info['Name']}")
        print(f" Курс за 1 единицу: {(info['Value']/info['Nominal']):.4f} ₽")
        
        change = info['Value'] - info['Previous']
        change_percent = (change / info['Previous']) * 100
        if change > 0:
            print(f"Изменение: ▲ +{change:.4f} ₽ (+{change_percent:.2f}%)")
        elif change < 0:
            print(f"Изменение: ▼ {change:.4f} ₽ ({change_percent:.2f}%)")
        else:
            print(f"Изменение: • 0.0000 ₽ (0.00%)")
    else:
        print(f"Валюта с кодом '{code}' не найдена")

def create_group(groups, currencies):
    if not currencies:
        print("Нет данных о валютах для создания группы")
        return groups
    
    print("\n СОЗДАНИЕ НОВОЙ ГРУППЫ")
    print("-"*50)
    
    group_name = input("Введите название группы: ").strip()
    if not group_name:
        print("Название группы не может быть пустым")
        return groups
    
    if group_name in groups:
        print(f" Группа '{group_name}' уже существует")
        return groups
    
    print("\n Доступные валюты (коды):", ", ".join(sorted(currencies.keys())[:10]), "...")
    
    currencies_input = input("Введите коды валют через пробел: ").strip().upper().split()
    
    valid_currencies = []
    for code in currencies_input:
        if code in currencies:
            valid_currencies.append(code)
        else:
            print(f"Валюта '{code}' не найдена и будет пропущена")
    
    if valid_currencies:
        groups[group_name] = valid_currencies
        print(f"Группа '{group_name}' создана с {len(valid_currencies)} валютами")
        save_groups(groups)
    else:
        print("Не добавлено ни одной корректной валюты")
    
    return groups

def view_all_groups(groups, currencies):
    if not groups:
        print("Нет созданных групп")
        return
    
    print("\n" + "="*100)
    print("ВСЕ ГРУППЫ ВАЛЮТ")
    print("="*100)
    
    for group_name, currency_codes in groups.items():
        print(f"\n Группа: {group_name} ({len(currency_codes)} валют)")
        print("-"*80)
        
        if not currency_codes:
            print("Группа пуста")
            continue
        
        print(f"{'Код':<6} {'Валюта':<40} {'Курс за 1 ед.':<15}")
        for code in currency_codes:
            if code in currencies:
                info = currencies[code]
                rate = info['Value'] / info['Nominal']
                print(f"{code:<6} {info['Name'][:38]:<40} {rate:>10.4f} ₽")
            else:
                print(f"{code:<6} {' Данные недоступны':<40}")
    
    print("\n" + "="*100)

def modify_group(groups, currencies):
    if not groups:
        print("Нет созданных групп")
        return groups
    
    print("\n РЕДАКТИРОВАНИЕ ГРУППЫ")
    print("-"*50)
    
    print("Доступные группы:")
    for i, group in enumerate(groups.keys(), 1):
        print(f"{i}. {group}")
    
    group_name = input("\n Введите название группы для редактирования: ").strip()
    
    if group_name not in groups:
        print(f" Группа '{group_name}' не найдена")
        return groups
    
    print(f"\n Текущий состав группы '{group_name}':")
    current_currencies = groups[group_name]
    if current_currencies:
        for code in current_currencies:
            if code in currencies:
                print(f"  • {code} - {currencies[code]['Name']}")
            else:
                print(f"  • {code} -  данные недоступны")
    else:
        print("  Группа пуста")
    
    print("\n Выберите действие:")
    print("1. Добавить валюту")
    print("2. Удалить валюту")
    
    choice = input("Ваш выбор (1/2): ").strip()
    
    if choice == '1':
        print("\n Доступные валюты:", ", ".join(sorted(currencies.keys())))
        new_codes = input("Введите коды валют для добавления через пробел: ").strip().upper().split()
        
        added = []
        for code in new_codes:
            if code in currencies and code not in current_currencies:
                current_currencies.append(code)
                added.append(code)
            elif code in currencies:
                print(f" Валюта '{code}' уже есть в группе")
            else:
                print(f" Валюта '{code}' не найдена")
        
        if added:
            groups[group_name] = current_currencies
            print(f" Добавлено валют: {len(added)}")
            save_groups(groups)
    
    elif choice == '2':
        if not current_currencies:
            print("В группе нет валют для удаления")
            return groups
        
        print("\n Валюты в группе:")
        for i, code in enumerate(current_currencies, 1):
            if code in currencies:
                print(f"{i}. {code} - {currencies[code]['Name']}")
            else:
                print(f"{i}. {code} -  данные недоступны")
        
        try:
            indices = input("Введите номера валют для удаления через пробел: ").strip().split()
            indices = [int(i) - 1 for i in indices]
            indices.sort(reverse=True)
            
            removed = []
            for idx in indices:
                if 0 <= idx < len(current_currencies):
                    removed.append(current_currencies.pop(idx))
            
            if removed:
                groups[group_name] = current_currencies
                print(f" Удалено валют: {len(removed)}")
                save_groups(groups)
        except ValueError:
            print("Некорректный ввод")
    
    return groups

def view_group_rates(groups, currencies):
    if not groups:
        print("📭 Нет созданных групп")
        return
    
    print("\n ПРОСМОТР КУРСОВ ГРУППЫ")
    print("-"*50)
    
    print("Доступные группы:")
    for i, group in enumerate(groups.keys(), 1):
        print(f"{i}. {group}")
    
    group_name = input("\n Введите название группы: ").strip()
    
    if group_name not in groups:
        print(f" Группа '{group_name}' не найдена")
        return
    
    print(f"\n КУРСЫ ВАЛЮТ В ГРУППЕ '{group_name}'")
    print("="*80)
    
    currency_codes = groups[group_name]
    if not currency_codes:
        print("Группа пуста")
        return
    
    total_change = 0
    valid_count = 0
    
    print(f"{'Код':<6} {'Валюта':<40} {'Курс':<12} {'Номинал':<8} {'Изменение':<12}")
    print("-"*80)
    
    for code in currency_codes:
        if code in currencies:
            info = currencies[code]
            rate = info['Value'] / info['Nominal']
            change = info['Value'] - info['Previous']
            total_change += change
            valid_count += 1
            
            change_symbol = "▲" if change > 0 else "▼" if change < 0 else "•"
            print(f"{code:<6} {info['Name'][:38]:<40} {rate:>8.4f} ₽   {info['Nominal']:<8} {change_symbol} {change:>+8.4f}")
        else:
            print(f"{code:<6} {' Данные недоступны':<40}")
    
    if valid_count > 0:
        print("-"*80)
        print(f" Среднее изменение по группе: {total_change/valid_count:+.4f} ₽")
    print("="*80)

def main():
    print("╔" + "═" * 58 + "╗")
    print("║" + " " * 15 + "МОНИТОРИНГ КУРСОВ ВАЛЮТ" + " " * 16 + "║")
    print("╚" + "═" * 58 + "╝")
    
    currencies = load_currency_data()
    if not currencies:
        print(" Не удалось загрузить данные. Программа завершена.")
        return
    
    groups = load_groups()
    print(f"Загружено групп: {len(groups)}")
    
    while True:
        print("\n" + "="*60)
        print(" ГЛАВНОЕ МЕНЮ")
        print("="*60)
        print("1.  Просмотр всех валют")
        print("2.  Поиск валюты по коду")
        print("3.  Создать группу валют")
        print("4.  Просмотреть все группы")
        print("5.  Просмотр курсов группы")
        print("6.  Редактировать группу")
        print("7.  Сохранить группы в файл")
        print("8.  Обновить данные с сайта")
        print("9.  Выход")
        print("="*60)
        
        choice = input("Выберите действие (1-9): ").strip()
        
        if choice == '1':
            display_all_currencies(currencies)
        
        elif choice == '2':
            code = input("Введите код валюты (например, USD, EUR): ").strip()
            display_currency_by_code(currencies, code)
        
        elif choice == '3':
            groups = create_group(groups, currencies)
        
        elif choice == '4':
            view_all_groups(groups, currencies)
        
        elif choice == '5':
            view_group_rates(groups, currencies)
        
        elif choice == '6':
            groups = modify_group(groups, currencies)
        
        elif choice == '7':
            save_groups(groups)
        
        elif choice == '8':
            print("Обновление данных...")
            new_currencies = load_currency_data()
            if new_currencies:
                currencies = new_currencies
                print("Данные обновлены")
        
        elif choice == '9':
            save_groups(groups)
            break
        
        else:
            print("Неверный выбор. Пожалуйста, выберите 1-9")
        
        input("\n Нажмите Enter для продолжения...")

if __name__ == "__main__":
    main()