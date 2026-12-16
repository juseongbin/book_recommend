
import os
import json
import requests

from datetime import datetime, timedelta
from dotenv import load_dotenv

# API 설정
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

load_dotenv(os.path.join(ROOT, ".env"))
API_KEY = os.getenv("DATA4LIBRARY")

URL = "https://data4library.kr/api/loanItemSrch"

# 연령 코드
age_codes = [
    "-1", "0", "6", "8", "14",
    "20", "30", "40", "50", "60",
    "a8", "a10", "a12", "a14", "a17"
]

# 저장 폴더
national_dir = os.path.join(ROOT, "data", "raw", "national")
age_dir = os.path.join(ROOT, "data", "raw", "age")

os.makedirs(national_dir, exist_ok=True)
os.makedirs(age_dir, exist_ok=True)


# API 데이터 수집 함수
def get_api_data(start_dt, end_dt, age=None):

    params = {
        "authKey": API_KEY,
        "startDt": start_dt,
        "endDt": end_dt,
        "pageNo": 1,
        "pageSize": 5000,
        "format": "json"
    }

    if age is not None:
        params["age"] = age

    response = requests.get(URL, params=params)
    response.raise_for_status()

    data = response.json()

    if "docs" not in data.get("response", {}):
        print("API 응답 확인 필요")
        print(data)
        return None

    books = [item["doc"] for item in data["response"]["docs"]]

    return books


# 월별 데이터 수집
start_date = datetime(2023, 12, 1)

for i in range(36):

    # 월의 시작일과 마지막 날짜
    next_month = (start_date.replace(day=28) + timedelta(days=4)).replace(day=1)
    last_day = next_month - timedelta(days=1)

    period = start_date.strftime("%Y-%m")
    start_dt = start_date.strftime("%Y-%m-%d")
    end_dt = last_day.strftime("%Y-%m-%d")

    print(f"\n===== {period} 수집 확인 =====")

    # 1. 전국 데이터 수집
    file_name = f"national_{period}.json"
    file_path = os.path.join(national_dir, file_name)

    if not os.path.exists(file_path):
        try:
            books = get_api_data(start_dt, end_dt)

            if books is not None:
                with open(file_path, "w", encoding="utf-8") as f:
                    json.dump(books, f, ensure_ascii=False, indent=2)

                print(f"전국 {period} 수집 완료: {len(books)}건")
            else:
                print(f"전국 {period} 수집 실패")

        except Exception as e:
            print(f"전국 {period} 수집 실패: {e}")

    else:
        print(f"전국 {period} 파일 존재 - 건너뜀")

    # 2. 연령별 데이터 수집
    for age in age_codes:

        file_name = f"age_{age}_{period}.json"
        file_path = os.path.join(age_dir, file_name)

        if not os.path.exists(file_path):
            try:
                books = get_api_data(start_dt, end_dt, age)

                if books is not None:
                    with open(file_path, "w", encoding="utf-8") as f:
                        json.dump(books, f, ensure_ascii=False, indent=2)

                    print(f"연령 {age} / {period} 수집 완료: {len(books)}건")
                else:
                    print(f"연령 {age} / {period} 수집 실패")

            except Exception as e:
                print(f"연령 {age} / {period} 수집 실패: {e}")

        else:
            print(f"연령 {age} / {period} 파일 존재 - 건너뜀")

    # 다음 달로 이동
    start_date = next_month

print("\n전체 수집 작업 완료")
