import RPi.GPIO as GPIO
import time
import random

# ========= 七段顯示器接腳 =========
seg_a  = 26
seg_b  = 19
seg_c  = 6
seg_d  = 5
seg_e  = 11
seg_f  = 13
seg_g  = 25
seg_dp = 10

# 位選 (D0=最右, D3=最左)
seg_d0 = 12
seg_d1 = 16
seg_d2 = 20
seg_d3 = 4

# ========= 按鈕、LED =========
BTN_PIN  = 3
LED_PINS = [17, 27, 22]   # 紅、黃、綠

# ========= 遊戲設定 =========
TOTAL_TURNS = 6


# ========= GPIO 初始化 =========
GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)

GPIO.setup(seg_a,  GPIO.OUT)
GPIO.setup(seg_b,  GPIO.OUT)
GPIO.setup(seg_c,  GPIO.OUT)
GPIO.setup(seg_d,  GPIO.OUT)
GPIO.setup(seg_e,  GPIO.OUT)
GPIO.setup(seg_f,  GPIO.OUT)
GPIO.setup(seg_g,  GPIO.OUT)
GPIO.setup(seg_dp, GPIO.OUT)
GPIO.setup(seg_d0, GPIO.OUT)
GPIO.setup(seg_d1, GPIO.OUT)
GPIO.setup(seg_d2, GPIO.OUT)
GPIO.setup(seg_d3, GPIO.OUT)

for pin in LED_PINS:
    GPIO.setup(pin, GPIO.OUT)
    GPIO.output(pin, 0)

GPIO.setup(BTN_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)


# ========= 段碼表 (a, b, c, d, e, f, g, dp；1=亮 共陰極) =========
Segment_num = [
    [1, 1, 1, 1, 1, 1, 0, 0],  # 0
    [0, 1, 1, 0, 0, 0, 0, 0],  # 1
    [1, 1, 0, 1, 1, 0, 1, 0],  # 2
    [1, 1, 1, 1, 0, 0, 1, 0],  # 3
    [0, 1, 1, 0, 0, 1, 1, 0],  # 4
    [1, 0, 1, 1, 0, 1, 1, 0],  # 5
    [1, 0, 1, 1, 1, 1, 1, 0],  # 6
    [1, 1, 1, 0, 0, 0, 0, 0],  # 7
    [1, 1, 1, 1, 1, 1, 1, 0],  # 8
    [1, 1, 1, 1, 0, 1, 1, 0],  # 9
]


# ========= 顯示函式 =========
def seg_num(number):
    """寫入段碼"""
    GPIO.output(seg_a,  Segment_num[number][0])
    GPIO.output(seg_b,  Segment_num[number][1])
    GPIO.output(seg_c,  Segment_num[number][2])
    GPIO.output(seg_d,  Segment_num[number][3])
    GPIO.output(seg_e,  Segment_num[number][4])
    GPIO.output(seg_f,  Segment_num[number][5])
    GPIO.output(seg_g,  Segment_num[number][6])
    GPIO.output(seg_dp, Segment_num[number][7])


def sel_d0():
    """只點亮最右那一位 (D0)，其餘三位關閉"""
    GPIO.output(seg_d0, 0)
    GPIO.output(seg_d1, 1)
    GPIO.output(seg_d2, 1)
    GPIO.output(seg_d3, 1)


def sel_off():
    """全部位關閉"""
    GPIO.output(seg_d0, 1)
    GPIO.output(seg_d1, 1)
    GPIO.output(seg_d2, 1)
    GPIO.output(seg_d3, 1)


def show(n):
    """於最右那一位顯示一個數字 (0~9)"""
    seg_num(n)
    sel_d0()


# ========= 按鈕 =========
def wait_for_button():
    """等待按鈕按下並放開 (簡易防彈跳)"""
    while GPIO.input(BTN_PIN) == 1:
        time.sleep(0.01)
    time.sleep(0.05)
    while GPIO.input(BTN_PIN) == 0:
        time.sleep(0.01)


# ========= 遊戲邏輯 =========
def play_roulette():
    """跑一輪輪盤；回傳 True=安全, False=中彈"""
    print(">>> 輪盤轉動中...")
    delay = 0.05
    for i in range(15):
        idx = i % 3
        GPIO.output(LED_PINS[idx], 1)
        time.sleep(delay)
        GPIO.output(LED_PINS[idx], 0)
        delay += 0.02

    is_hit = random.choice([True, False, False, False, False, False])

    if is_hit:
        print("💥 砰！你中彈了！")
        for _ in range(10):
            GPIO.output(LED_PINS[0], 1)
            time.sleep(0.1)
            GPIO.output(LED_PINS[0], 0)
            time.sleep(0.1)
        return False
    else:
        print("🍀 安全過關！")
        GPIO.output(LED_PINS[2], 1)
        time.sleep(1.0)
        GPIO.output(LED_PINS[2], 0)
        return True


# ========= 主程式 =========
print("樹莓派俄羅斯輪盤啟動！")
print(f"按鈕: GPIO {BTN_PIN} | 顯示器只在最右那一位顯示剩餘次數")

remaining = TOTAL_TURNS
show(remaining)
print(f"剩餘次數: {remaining}，請按下按鈕開始")

try:
    while True:
        wait_for_button()

        # 已歸 0：再按一下重置
        if remaining <= 0:
            remaining = TOTAL_TURNS
            show(remaining)
            print(f"--- 重置遊戲，剩餘次數: {remaining} ---")
            continue

        survived = play_roulette()
        show(remaining)  # 輪盤跑完後恢復顯示

        if not survived:
            remaining = 0
            show(0)
            print("遊戲結束！再按一次按鈕重新開始")
        else:
            remaining -= 1
            show(remaining)
            if remaining == 0:
                print("🎉 全部過關！再按一次按鈕重新開始")
                for _ in range(5):
                    for p in LED_PINS:
                        GPIO.output(p, 1)
                    time.sleep(0.2)
                    for p in LED_PINS:
                        GPIO.output(p, 0)
                    time.sleep(0.2)
                show(0)

except KeyboardInterrupt:
    print("\n結束程式...")
finally:
    sel_off()
    for p in LED_PINS:
        GPIO.output(p, 0)
    GPIO.cleanup()
