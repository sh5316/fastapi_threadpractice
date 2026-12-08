# =====================================================================
#  [쓰레드 06] Queue — 생산자 · 소비자 패턴  (학생용)
# =====================================================================
#  📌 주문 접수(생산자 1명)가 큐에 넣고, 요리사(소비자 3명)가 꺼내서 처리
#
#  📚 작업 순서 : TODO 1 → 4
#  ▶ 실행 : python 06_queue_producer_consumer.py
#  ✅ 완성 기준 : 주문 9개 처리 · 약 0.9초 · 요리사 3명이 3개씩 나눠 처리
# =====================================================================
import queue
import threading
import time

orders: queue.Queue = queue.Queue(maxsize=3)     # 내부에 Lock이 있어 여러 쓰레드가 안전하게 사용
done_log = []
log_lock = threading.Lock()


def cook() -> None:
    """소비자"""
    name = threading.current_thread().name
    while True:
        # TODO 1:
        #   ① order = orders.get()          ← 비어 있으면 들어올 때까지 기다림
        #   ② order가 None이면 (종료 신호) orders.task_done() 후 break
        #   ③ time.sleep(0.3)               ← 요리 시간
        #   ④ with log_lock: done_log.append((order, name))
        #   ⑤ print(f"  🍳 {name}: {order} 완료")
        #   ⑥ orders.task_done()            ← "하나 처리 끝" 알림 (빠뜨리면 join이 영원히 대기!)
        # ← TODO 1을 작성한 뒤 이 줄을 지우세요
        order = orders.get()
        if order is None:
            orders.task_done()
            break
        time.sleep(0.3)
        with log_lock:
            done_log.append((order,name))
        print(f"🍳 {name}: {order} 완료")
        orders.task_done()


def take_orders() -> None:
    """생산자"""
    # TODO 2: "주문1" ~ "주문9" 를 orders.put() 으로 넣고 접수 메시지 출력
    for i in range(1,10):
        orders.put(f"주문{i}")
        print(f"📝 접수: 주문{i}")

buf: queue.Queue = queue.Queue(maxsize=3)   # 최대 3개까지만 쌓임
t0 = time.perf_counter()
def ts(): return f"{time.perf_counter() - t0:4.1f}s"

def fast_producer():
    for i in range(1, 7):
        buf.put(i)                          # 꽉 차면 자리가 날 때까지 기다림
        print(f"  {ts()} 생산 {i}  (큐 크기 {buf.qsize()})")
    buf.put(None)                           # 종료 신호

def slow_consumer():
    while (item := buf.get()) is not None:  # None 이 나올 때까지 반복
        time.sleep(0.5)                     # 소비가 느림
        print(f"  {ts()}          소비 {item}")

p = threading.Thread(target=fast_producer); c = threading.Thread(target=slow_consumer)
p.start(); c.start(); p.join(); c.join()
    


start = time.perf_counter()
# TODO 3: 요리사 쓰레드 3개 생성 (name="요리사1"~"요리사3") 후 start
chefs = [threading.Thread(target=cook, name =f"요리사{i}") for i in range(1,4)]
for chef in chefs: chef.start()


take_orders()
# TODO 4:
#   ① orders.join()                       ← 넣은 주문이 모두 task_done 될 때까지 대기
#   ② 요리사 수만큼 orders.put(None)       ← 종료 신호
#   ③ 모든 요리사 join()
orders.join()
for _ in chefs:
    orders.put(None)
for c in chefs: c.join()

print(f"\n  처리한 주문 {len(done_log)}개  ⏱ {time.perf_counter() - start:.2f}초")


# ---------------------------------------------------------------------
# 🤔 생각해 보기
#   1) ⑥ task_done()을 빠뜨리면 어떻게 될까?
# orders. join으로 넘어가지 않고 멈춤상태에서 작동하지 않습니다.
#   2) 종료 신호(None)를 요리사 수보다 적게 넣으면?
#    None을 받지 못한 요리사의 경우는 계속 get에서 무한 대기중 상태가 되어버린다. 그래서 쓰레드를 기다리다 멈추게됩니다.
#   3) FastAPI의 쓰레드 풀도 내부적으로 "일을 넣고 → 일꾼이 꺼내 가는" 구조다.
#      ThreadPoolExecutor와 이 예제의 공통점은?
#      생산자와 소비자가 직접 연결되지 않고 큐를통해 분리된다. 주문자는 누가
#      요리하는지 몰라도되고 쓰레드를 미리 만들어두고 재사용한다.
# ---------------------------------------------------------------------
