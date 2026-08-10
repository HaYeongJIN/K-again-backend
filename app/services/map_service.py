import logging
import os
import requests
from requests.exceptions import ConnectionError, HTTPError, RequestException, Timeout


logger = logging.getLogger(__name__)


class MapServiceError(Exception):
    def __init__(self, status_code: int, detail: str):
        self.status_code = status_code
        self.detail = detail
        super().__init__(detail)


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

        try:
            response = requests.get(
                MapService.BASE_URL,
                headers=headers,
                params=params,
                timeout=10,
            )
            response.raise_for_status()
            logger.info(
                "Naver directions request completed: status_code=%s",
                response.status_code,
            )
            return response.json()
        except (Timeout, ConnectionError) as error:
            logger.warning("Naver directions service unavailable: %s", type(error).__name__)
            raise MapServiceError(503, "Naver 지도 서비스에 연결할 수 없습니다.") from error
        except HTTPError as error:
            logger.warning("Naver directions API returned an error: %s", error.response.status_code)
            raise MapServiceError(502, "Naver 지도 서비스가 오류를 반환했습니다.") from error
        except RequestException as error:
            logger.warning("Naver directions request failed: %s", type(error).__name__)
            raise MapServiceError(502, "Naver 지도 요청에 실패했습니다.") from error
