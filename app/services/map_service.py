import os
import requests


class MapService:

    BASE_URL = "https://maps.apigw.ntruss.com/map-direction/v1/driving"

    @staticmethod
    def get_directions(
        start: str,
        goal: str,
        option: str = "trafast"
    ):

        headers = {
            "x-ncp-apigw-api-key-id": os.getenv("NAVER_MAP_CLIENT_ID"),
            "x-ncp-apigw-api-key": os.getenv("NAVER_MAP_CLIENT_SECRET"),
        }

        params = {
            "start": start,
            "goal": goal,
            "option": option,
        }

        response = requests.get(
            MapService.BASE_URL,
            headers=headers,
            params=params,
            timeout=10,
        )

        print(response.status_code)
        print(response.text)

        response.raise_for_status()

        return response.json()