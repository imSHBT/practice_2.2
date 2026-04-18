import requests
import json
from datetime import datetime

BASE_URL = "https://api.github.com"
HEADERS = {
    'Accept': 'application/vnd.github.v3+json',
    'User-Agent': 'GitHub-Info-App/1.0'
}

def make_request(url):
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Ошибка запроса: {e}")
        return None
    except json.JSONDecodeError:
        print("Ошибка обработки ответа сервера")
        return None

def get_user_profile(username):
    print(f"\n Поиск пользователя '{username}'...")
    
    user_data = make_request(f"{BASE_URL}/users/{username}")
    if not user_data:
        return None
    
    print("\n" + "="*60)
    print(f" ПРОФИЛЬ ПОЛЬЗОВАТЕЛЯ: {user_data.get('login')}")
    print("="*60)
    
    print(f" Имя: {user_data.get('name', 'Не указано')}")
    print(f" Профиль: {user_data.get('html_url')}")
    print(f" Дата регистрации: {user_data.get('created_at', '')[:10]}")
    
    print("\n СТАТИСТИКА:")
    
    repos_count = user_data.get('public_repos', 0)
    print(f" Публичных репозиториев: {repos_count}")
    
    followers = user_data.get('followers', 0)
    following = user_data.get('following', 0)
    print(f" Подписчиков: {followers}")
    print(f" Подписок: {following}")
    
    issues_url = f"{BASE_URL}/search/issues?q=author:{username}+type:issue"
    issues_data = make_request(issues_url)
    if issues_data:
        issues_count = issues_data.get('total_count', 0)
        print(f" Обсуждений (issues): {issues_count}")
    else:
        print(" Обсуждений: информация недоступна")
    
    print(f"\n Локация: {user_data.get('location', 'Не указана')}")
    print(f" Компания: {user_data.get('company', 'Не указана')}")
    if user_data.get('bio'):
        print(f" Bio: {user_data['bio']}")
    
    print("="*60)
    return user_data

def get_user_repos(username):
    print(f"\n Загрузка репозиториев пользователя '{username}'...")
    
    repos = make_request(f"{BASE_URL}/users/{username}/repos?per_page=100&sort=updated")
    if repos is None:
        return
    
    if not repos:
        print(f" У пользователя {username} нет публичных репозиториев")
        return
    
    print(f"\n" + "="*100)
    print(f" РЕПОЗИТОРИИ ПОЛЬЗОВАТЕЛЯ {username} (найдено: {len(repos)})")
    print("="*100)
    
    for i, repo in enumerate(repos, 1):
        print(f"\n{i}.  {repo['name']}")
        print(f"    {repo['html_url']}")
        print(f"    Описание: {repo['description'] or 'Нет описания'}")
        print(f"    Звезд: {repo['stargazers_count']} | 🍴 Форков: {repo['forks_count']}")
        print(f"    Просмотров: {repo.get('watchers_count', 0)}")
        print(f"    Язык: {repo.get('language', 'Не указан')}")
        print(f"    Видимость: {'Приватный' if repo['private'] else 'Публичный'}")
        print(f"    Ветка по умолчанию: {repo['default_branch']}")
        print(f"    Последнее обновление: {repo['updated_at'][:10]}")
        print("-"*80)

def search_repositories(query):
    print(f"\n Поиск репозиториев по запросу: '{query}'")
    
    search_url = f"{BASE_URL}/search/repositories?q={query}&per_page=10"
    data = make_request(search_url)
    
    if not data or 'items' not in data:
        print(" Ошибка при поиске")
        return
    
    total = data.get('total_count', 0)
    items = data.get('items', [])
    
    print(f"\n" + "="*100)
    print(f" РЕЗУЛЬТАТЫ ПОИСКА: {query} (найдено: {total})")
    print("="*100)
    
    if not items:
        print(" Ничего не найдено")
        return
    
    for i, repo in enumerate(items[:10], 1):
        print(f"\n{i}.  {repo['full_name']}")
        print(f"    {repo['html_url']}")
        print(f"    Описание: {repo['description'] or 'Нет описания'}")
        print(f"    Звезд: {repo['stargazers_count']} | 🍴 Форков: {repo['forks_count']}")
        print(f"    Язык: {repo.get('language', 'Не указан')}")
        print(f"    Владелец: {repo['owner']['login']}")
        print(f"    Создан: {repo['created_at'][:10]}")
        print("-"*80)
    
    if total > 10:
        print(f"\n... и еще {total - 10} результатов")

def print_menu():
    print("\n" + "="*60)
    print(" GITHUB ИНФОРМАЦИОННОЕ ПРИЛОЖЕНИЕ")
    print("="*60)
    print("1.  Просмотр профиля пользователя")
    print("2.  Получить все репозитории пользователя")
    print("3.  Поиск репозиториев по названию")
    print("4.  Выход")
    print("="*60)

def main():
    print(" Добро пожаловать в GitHub Info App!")
    
    while True:
        print_menu()
        choice = input("Выберите действие (1-4): ").strip()
        
        if choice == '1':
            username = input("Введите имя пользователя GitHub: ").strip()
            if username:
                get_user_profile(username)
            else:
                print(" Имя пользователя не может быть пустым")
        
        elif choice == '2':
            username = input("Введите имя пользователя GitHub: ").strip()
            if username:
                get_user_repos(username)
            else:
                print(" Имя пользователя не может быть пустым")
        
        elif choice == '3':
            query = input("Введите название для поиска: ").strip()
            if query:
                search_repositories(query)
            else:
                print(" Запрос не может быть пустым")
        
        elif choice == '4':
            print(" До свидания!")
            break
        
        else:
            print(" Неверный выбор. Пожалуйста, выберите 1-4")
        
        input("\n Нажмите Enter для продолжения...")

if __name__ == "__main__":
    main()