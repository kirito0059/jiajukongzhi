import time
import gpiod

# 语音输入
CAB_IN    = 50
FAN_IN    = 51
LIGHT_IN  = 71

# 外设输出
SERVO_PIN = 33
FAN_OUT   = 49
LED_OUT   = 72

chip = gpiod.Chip("gpiochip0")

# 三路输入
line_cab = chip.get_line(CAB_IN)
line_cab.request(consumer="cab", type=gpiod.LINE_REQ_DIR_IN)

line_fan_sig = chip.get_line(FAN_IN)
line_fan_sig.request(consumer="fan", type=gpiod.LINE_REQ_DIR_IN)

line_light_sig = chip.get_line(LIGHT_IN)
line_light_sig.request(consumer="light", type=gpiod.LINE_REQ_DIR_IN)

# 三路输出
line_servo = chip.get_line(SERVO_PIN)
line_servo.request(consumer="servo", type=gpiod.LINE_REQ_DIR_OUT)

line_fan = chip.get_line(FAN_OUT)
line_fan.request(consumer="fan_drv", type=gpiod.LINE_REQ_DIR_OUT)

line_led = chip.get_line(LED_OUT)
line_led.request(consumer="led_drv", type=gpiod.LINE_REQ_DIR_OUT)

# 舵机函数【已修改：旋转方向反转】
def servo_set(angle):
    # 反向脉宽计算，实现舵机转向颠倒
    pulse = 0.0025 - angle * 0.002 / 180
    cycle = 0.02
    for _ in range(30):
        line_servo.set_value(1)
        time.sleep(pulse)
        line_servo.set_value(0)
        time.sleep(cycle - pulse)
    line_servo.set_value(0)

# 初始状态
servo_set(0)
line_fan.set_value(0)
line_led.set_value(0)
state_cab = "close"
state_fan = "off"
state_light = "off"

print("=== 语音智能家居 ===")
print("打开/关闭柜子")
print("打开/关闭风扇")
print("开灯/关灯")

try:
    while True:
        # 柜子
        cab_val = line_cab.get_value()
        if cab_val == 1 and state_cab != "open":
            print("✅ 打开柜子")
            servo_set(90)
            state_cab = "open"
        elif cab_val == 0 and state_cab != "close":
            print("✅ 关闭柜子")
            servo_set(0)
            state_cab = "close"

        # 风扇（高电平导通）
        fan_val = line_fan_sig.get_value()
        if fan_val == 1 and state_fan != "on":
            print("✅ 打开风扇")
            line_fan.set_value(1)
            state_fan = "on"
        elif fan_val == 0 and state_fan != "off":
            print("✅ 关闭风扇")
            line_fan.set_value(0)
            state_fan = "off"

        # 灯光
        light_val = line_light_sig.get_value()
        if light_val == 1 and state_light != "on":
            print("✅ 打开灯光")
            line_led.set_value(1)
            state_light = "on"
        elif light_val == 0 and state_light != "off":
            print("✅ 关闭灯光")
            line_led.set_value(0)
            state_light = "off"

        time.sleep(0.25)

except KeyboardInterrupt:
    line_cab.release()
    line_fan_sig.release()
    line_light_sig.release()
    line_servo.release()
    line_fan.release()
    line_led.release()
    print("\n程序退出")
