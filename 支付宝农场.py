import re
import time

import uiautomator2 as u2
from uiautomator2 import Direction
from utils import check_chars_exist, get_current_app, task_loop, ALIPAY_APP, start_app, APP_START_CONFIG

time1 = time.time()
unclick_btn = []
is_end = False
in_other_app = False
d = u2.connect()
start_app(d, ALIPAY_APP, init=True)
screen_width, screen_height = d.window_size()
have_clicked = {}


def check_in_task():
    package_name, _ = get_current_app(d)
    if package_name != ALIPAY_APP:
        return False
    if d(classNameMatches=r"android.widget.TextView|android.view.View", text="做任务集肥料").exists:
        return True
    return False


def back_to_task():
    print("开始返回任务页面")
    while True:
        temp_package, temp_activity = get_current_app(d)
        if temp_package is None or temp_activity is None or "Ext2ContainerActivity" in temp_activity:
            continue
        print(f"{temp_package}--{temp_activity}")
        if ALIPAY_APP not in temp_package:
            print(f"回到原始APP,{ALIPAY_APP}")
            start_app(d, ALIPAY_APP)
            jump_btn = d(resourceId="com.taobao.taobao:id/tv_close", text="跳过")
            if jump_btn.exists:
                jump_btn.click()
                time.sleep(2)
        else:
            if check_in_task():
                print("当前是任务列表画面，不能继续返回")
                break
            else:
                if APP_START_CONFIG[ALIPAY_APP] in temp_activity:
                    to_farm()
                    continue
                close_btn1 = d.xpath("//android.widget.FrameLayout[@resource-id='com.alipay.multiplatform.phone.xriver_integration:id/frameLayout_rightButton1']/android.widget.LinearLayout/android.widget.RelativeLayout/android.widget.RelativeLayout/android.widget.FrameLayout[2]")
                if close_btn1.exists:
                    close_btn2 = d.xpath('//android.webkit.WebView/android.view.View/android.view.View[1]/android.view.View/android.view.View/android.widget.TextView')
                    if close_btn2.exists:
                        print("关闭广告")
                        close_btn2.click()
                        time.sleep(2)
                    print("点击关闭小程序按钮")
                    close_btn1.click()
                    time.sleep(1)
                    continue
                task_view = d.xpath('//android.widget.TextView[contains(@text, "限时下单任务")]')
                if task_view.exists:
                    close_btn2 = d.xpath('//android.widget.TextView[contains(@text, "限时下单任务")]/preceding-sibling::android.view.View[1]')
                    if close_btn2.exists:
                        print("点击关闭限时下单任务按钮")
                        close_btn2.click()
                        time.sleep(1)
                        continue
                print("点击后退")
                d.press("back")
                time.sleep(0.3)


d.watcher.when("O1CN012qVB9n1tvZ8ATEQGu_!!6000000005964-2-tps-144-144").click()
d.watcher.when(xpath="//android.app.Dialog//android.widget.Button[@text='关闭']").click()
d.watcher.start()

def to_farm():
    while True:
        farm_btn = d(resourceId="com.alipay.android.phone.openplatform.app:id/app_text", className="android.widget.TextView", text="芭芭农场")
        if farm_btn.exists:
            print("点击芭芭农场按钮，进入芭芭农场首页")
            farm_btn.click()
            time.sleep(5)
        # close_btn = d(className="android.widget.Button", text="关闭")
        # if close_btn.exists:
        #     print("点击关闭按钮")
        #     close_btn.click()
        #     time.sleep(2)
        task_btn = d(className="android.widget.Button", description="任务列表")
        if task_btn.exists:
            print("点击任务列表", task_btn.center()[0], task_btn.center()[1])
            task_btn.click()
            time.sleep(5)
        if check_in_task():
            break


def close_dialog():
    close_btn = d(className="android.widget.Button", text="关闭")
    if close_btn.exists:
        print("点击关闭弹窗")
        close_btn.click()
        time.sleep(2)


to_farm()
finish_count = 0
error_count = 0
while True:
    try:
        time.sleep(6)
        close_dialog()
        get_btn = d(className="android.widget.Button", text="领取")
        if get_btn.exists:
            get_btn.click()
            time.sleep(2)
        to_btn = d.xpath('//android.widget.Button[@text="去逛逛" or @text="去完成"]')
        if to_btn.exists:
            print("去完成按钮存在")
            need_click_view = None
            need_click_name = ""
            for index, view in enumerate(to_btn.all()):
                name_view = d.xpath(f'(//android.widget.Button[@text="去逛逛" or @text="去完成"])[{index+1}]/parent::android.view.View/preceding-sibling::android.view.View[1]')
                if name_view.exists:
                    name_text = name_view.text
                    if check_chars_exist(name_text):
                        continue
                    if have_clicked.get(name_text):
                        have_clicked[name_text] += 1
                    else:
                        have_clicked[name_text] = 1
                    if have_clicked.get(name_text) > 2:
                        continue
                    need_click_view = view
                    need_click_name = name_text
                    break
            if need_click_view:
                need_click_view.click()
                print(f"点击按钮:{need_click_name}")
                duration = re.findall(r".*(?:浏览|逛|玩)(\d+)s.*", need_click_name)
                if len(duration) > 0:
                    duration = int(duration[0]) + 3
                else:
                    duration = 18
                    if "试玩" in need_click_name:
                        duration = 33
                print(f"共需要浏览{duration}秒")
                time.sleep(4)
                task_loop(d, back_to_task, origin_app=ALIPAY_APP, duration=duration)
                finish_count = finish_count + 1
            else:
                error_count += 1
                print("未找到可点击按钮", error_count)
                if error_count >= 2:
                    break
        else:
            print("没有查找到去完成按钮，退出循环")
            break
    except Exception as e:
        print(e)
        continue
d.watcher.remove()
print(f"共自动化完成{finish_count}个任务")
d.shell("settings put system accelerometer_rotation 0")
print("关闭手机自动旋转")
time2 = time.time()
minutes, seconds = divmod(int(time2 - time1), 60)  # 同时计算分钟和秒
print(f"共耗时: {minutes} 分钟 {seconds} 秒")
