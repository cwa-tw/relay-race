import argparse
import json
import os
import time
from datetime import datetime

# 每位跑者跑一棒要幾秒：2012 倫敦奧運 4x100 公尺男子接力決賽，牙買加隊的逐棒成績
LEG_SECONDS_BY_RUNNER = {
    "Nesta Carter": 10.28,
    "Michael Frater": 9.07,
    "Yohan Blake": 9.09,
    "Usain Bolt": 8.70,
}

parser = argparse.ArgumentParser()
parser.add_argument("--this-runner", required=True)   # 這一棒是誰（Task 設定裡寫死）
parser.add_argument("--previous-runner", default="")  # 上一棒是誰（VF 從上一棒交過來；第一棒是空的）
args = parser.parse_args()

start_time = os.environ["START_TIME"]                 # 團隊的起跑時間（同上）

is_first_leg = args.previous_runner == ""             # 沒有上一棒，就是第一棒

if is_first_leg:
    start_time = datetime.now().isoformat()           # 第一棒起跑：記下團隊的起跑時間
    print(f"我是 {args.this_runner}，跑第一棒。")
else:
    print(f"我是 {args.this_runner}，接棒 {args.previous_runner}。")

time.sleep(LEG_SECONDS_BY_RUNNER[args.this_runner])   # 跑這一棒：照這位跑者的成績

team_time = (datetime.now() - datetime.fromisoformat(start_time)).total_seconds()
print(f"我跑完了，團隊累積成績 {team_time:.1f} 秒。")

# 把接力棒寫進共享儲存，VF 讀回來交給下一棒
with open("/file_exchange_space/baton.json", "w") as f:
    json.dump({"runner": args.this_runner, "start_time": start_time}, f)
