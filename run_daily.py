#!/usr/bin/env python3
"""
每日定时任务入口 (替代 cron_rps.sh)
在容器中运行: python run_daily.py
流程:
  1. 运行 rps_calc.py 计算板块 RPS (写入 static/rps_data.json)
  2. 检查 rps_run_status.json 是否成功
  3. 成功则运行 recommend.py 生成每日推荐
  4. 周五/周日额外运行 weekly_review.py
"""
import sys
import subprocess
import json
from datetime import datetime
from pathlib import Path

STATIC_DIR = Path(__file__).parent / "static"
RUN_STATUS_FILE = STATIC_DIR / "rps_run_status.json"


def run_script(name: str) -> tuple[int, str]:
    """运行子脚本，返回 (exit_code, output)"""
    print(f"\n{'='*60}")
    print(f"[RUN] {name}")
    print(f"{'='*60}")
    try:
        result = subprocess.run(
            [sys.executable, name],
            capture_output=True,
            text=True,
            timeout=600,  # 10分钟超时
        )
        print(result.stdout)
        if result.stderr:
            print(result.stderr, file=sys.stderr)
        return result.returncode, result.stdout
    except subprocess.TimeoutExpired:
        print(f"[ERROR] {name} 超时 (10min)")
        return -1, "timeout"
    except Exception as e:
        print(f"[ERROR] {name} 执行异常: {e}")
        return -1, str(e)


def check_rps_success() -> bool:
    """检查 rps_run_status.json 是否标记成功"""
    if not RUN_STATUS_FILE.exists():
        print("[WARN] rps_run_status.json 不存在")
        return False
    try:
        with open(RUN_STATUS_FILE, encoding="utf-8") as f:
            status = json.load(f)
        success = status.get("success", False)
        mode = status.get("mode", "unknown")
        print(f"[STATUS] RPS 运行状态: success={success}, mode={mode}")
        return success
    except Exception as e:
        print(f"[ERROR] 读取运行状态失败: {e}")
        return False


def is_weekly_day() -> bool:
    """判断是否为周五(4)或周日(6)，需生成周度复盘"""
    wd = datetime.now().weekday()
    return wd in (4, 6)


def main():
    print(f"\n{'#'*60}")
    print(f"# 每日定时任务启动 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'#'*60}")

    # 1. RPS 计算 (核心)
    exit_code, _ = run_script("rps_calc.py")
    if exit_code != 0:
        print("[FAIL] rps_calc.py 非零退出，但仍尝试检查状态文件...")

    # 2. 校验 RPS 结果
    if not check_rps_success():
        print("[ABORT] RPS 计算未成功，跳过后续推荐生成")
        sys.exit(1)

    # 3. 每日推荐
    exit_code, _ = run_script("recommend.py")
    if exit_code != 0:
        print("[WARN] recommend.py 退出码非零，但继续...")

    # 4. 每日复盘 (可选，不阻断)
    run_script("daily_review.py")

    # 5. 周度复盘 (周五/周日)
    if is_weekly_day():
        print("[INFO] 今日为周五/周日，运行周度复盘...")
        run_script("weekly_review.py")
    else:
        print(f"[INFO] 今日周{datetime.now().weekday()+1}，跳过周度复盘")

    # 6. 周度推荐 (周五/周日也可跑，视需求)
    # run_script("recommend_weekly.py")

    print(f"\n{'#'*60}")
    print(f"# 每日定时任务完成 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'#'*60}")


if __name__ == "__main__":
    main()