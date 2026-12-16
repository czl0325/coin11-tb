import time
import re

import uiautomator2 as u2
from utils import select_device, start_app, TMALL_APP, get_current_app, task_loop, TMALL_HOME, tmall_no_click

selected_device = select_device()
d = u2.connect(selected_device)
print(f"已成功连接设备：{selected_device}")
start_app(d, TMALL_APP, init=True)
screen_width, screen_height = d.window_size()
ctx = d.watch_context()
ctx.when(xpath='//android.widget.FrameLayout[@resource-id="com.tmall.wireless:id/poplayer_native_state_center_layout_frame_id"]/android.widget.ImageView').click()
ctx.when(xpath='//*[@resource-id="com.alipay.mobile.accountauthbiz:id/close_dialog_button"]').click()
ctx.when("TB1XICqw4v1gK0jSZFFXXb0sXXa-105-105").click()
ctx.when("O1CN01hlloCi1c1pRpyL9bo_!!6000000003541-2-tps-132-132.png_q50.jpg_").click()


def check_in_task():
    package_name1, _ = get_current_app(d)
    if package_name1 != TMALL_APP:
        return False
    task_view1 = d(className="android.widget.TextView", text=r"今日已得")
    task_view2 = d(className="android.widget.TextView", text="做任务 领现金值")
    if task_view1.exists or task_view2.exists:
        return True
    return False


def back_to_task():
    print("开始返回天猫任务页面")
    while True:
        if check_in_task():
            break
        package_name1, activity_name1 = get_current_app(d)
        if package_name1 != TMALL_APP:
            start_app(d, TMALL_APP)
        elif package_name1 == TMALL_APP and activity_name1 == TMALL_HOME:
            to_task()
            time.sleep(1)
        else:
            d.press("back")
            time.sleep(0.2)


def to_task():
    while True:
        shake_btn = d(className="android.widget.ImageView", descriptionMatches=r"必免卡|领现金")
        if shake_btn.exists:
            shake_btn.click()
            print("点击摇钱树")
            time.sleep(3)
        back_btn = d(className="android.widget.TextView", resourceId="com.tmall.wireless:id/search_title_bar_back")
        if back_btn.exists:
            print("点击后退回首页")
            back_btn.click()
            time.sleep(2)
            continue
        _, activity_name = get_current_app(d)
        if activity_name == "com.tmall.wireless.themis.container.TMThemisActivity":
            break
    time.sleep(3)
    withdrawal_btn1 = d(className="android.widget.TextView", text="立即提现")
    if withdrawal_btn1.exists:
        print("点击立即提现")
        withdrawal_btn1.click()
        time.sleep(8)
        withdrawal_btn2 = d.xpath('(//android.widget.TextView[@text="立即提现"])[2]')
        if withdrawal_btn2.exists:
            print("点击弹出框的提现")
            withdrawal_btn2.click()
            time.sleep(2)
    today_btn = d(className="android.widget.TextView", text="今日还可提")
    if today_btn.exists:
        today_btn.click()
        time.sleep(3)
    else:
        earn_btn = d(className="android.widget.TextView", text="赚现金值")
        if earn_btn.exists:
            print("点击赚现金值")
            earn_btn.click()
            time.sleep(3)


to_task()
has_clicked = []
while True:
    try:
        time.sleep(5)
        has_task = False
        get_btn = d(className="android.widget.TextView", textMatches=r"领(取)?奖励")
        if get_btn.exists:
            print("点击领取奖励")
            get_btn.click()
            continue
        cash_btn = d(className="android.widget.TextView", text="领现金")
        if cash_btn.exists:
            print("点击领现金")
            cash_btn.click()
            time.sleep(5)
            back_to_task()
            continue
        task_btn = d.xpath('//android.widget.TextView[@text="领取任务" or @text="去逛逛" or @text="去看看" or @text="去浏览" or @text="去完成"]')
        if task_btn.exists:
            for index in range(len(task_btn.all())):
                title_view = d.xpath(f'(//android.widget.TextView[@text="领取任务" or @text="去逛逛" or @text="去看看" or @text="去浏览" or @text="去完成"])[{index+1}]/../../android.widget.TextView[1]')
                subtitle_view = d.xpath(f'(//android.widget.TextView[@text="领取任务" or @text="去逛逛" or @text="去看看" or @text="去浏览" or @text="去完成"])[{index+1}]/../../android.widget.TextView[2]')
                if title_view.exists:
                    title_text = title_view.get_text()
                    subtitle_text = subtitle_view.get_text()
                    if tmall_no_click(title_text):
                        continue
                    if title_text in has_clicked:
                        continue
                    do_time = 30
                    if subtitle_text is str:
                        second = re.findall(r".*?(\d+)秒.*?", subtitle_text)
                        if len(second) > 0:
                            do_time = int(second[0]) + 3
                    if title_text is str:
                        if "淘宝农场" in title_text or "头条" in title_text or "闲鱼" in title_text:
                            do_time = 8
                    (task_btn.all())[index].click()
                    print(f"点击任务：{title_text}，浏览时间：{do_time}秒")
                    has_clicked.append(title_text)
                    time.sleep(5)
                    has_task = True
                    task_loop(d, back_to_task, duration=do_time)
                    break
        if not has_task:
            break
    except Exception as e:
        back_to_task()
        print(str(e))
ctx.close()
d.shell("settings put system accelerometer_rotation 0")
print("关闭手机自动旋转")
