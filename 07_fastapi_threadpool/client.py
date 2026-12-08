# =====================================================================
#  [쓰레드 07] 동시 요청 클라이언트  (강사용)
# =====================================================================
#  서버(main.py)를 먼저 실행한 뒤:  python client.py
#  각 엔드포인트에 요청 5개를 "동시에" 보내고 전체 시간과 처리한 쓰레드를 출력한다.
#  ※ 클라이언트도 쓰레드 풀(05에서 배운 ThreadPoolExecutor)로 동시에 요청한다.
# =====================================================================
import time
from concurrent.futures import ThreadPoolExecutor

import httpx

BASE = "http://127.0.0.1:8000"


def call(path: str) -> dict:
    return httpx.get(BASE + path, timeout=30).json()


for path in ["/sync", "/async-block", "/async-ok"]:
    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=5) as executor:
        results = list(executor.map(call, [path] * 5))
    sec = time.perf_counter() - start
    threads = sorted({r["thread"] for r in results})

    print(f"{path:<13} 요청 5개 동시 → {sec:.2f}초   (서로 다른 쓰레드 {len(threads)}개)")
    for name in threads:
        print(f"{'':<13} - {name}")
    print()
