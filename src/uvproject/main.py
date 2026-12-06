import requests

def main():
    url = "https://api.github.com"
    response = requests.get(url)

    print("Status:", response.status_code)
    print("Headers:", response.headers.get("content-type"))
    print("Body:", response.json())

if __name__ == "__main__":
    main()
