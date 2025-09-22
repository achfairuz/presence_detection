import requests

class APIClient:
    def __init__(self, base_url: str):
        self.base_url = base_url
        
    def send_event(self, data: list[dict]):
        url = f"{self.base_url}"
        response = requests.post(url=url, json=data)
        return response.json()
