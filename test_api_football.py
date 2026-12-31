from api_football import check_api_football

try:
    data = check_api_football()

    if data.get("errors"):
        print("API върна грешка:", data["errors"])
    else:
        print("ВРЪЗКАТА Е УСПЕШНА!")
        print("Информация за акаунта:")
        print(data.get("response"))

except Exception as error:
    print("Грешка при връзката:", error)