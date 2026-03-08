import tkinter as tk
from tkinter import messagebox
import time
import threading
import winsound
import sys
import os
import shutil
import subprocess

# 配置项
EYE_TIME = 20 * 60  # 20 分钟 (秒)
BODY_TIME = 30 * 60  # 30 分钟 (秒)
APP_NAME = "HealthGuard"

# 🎨 科技感配色方案
COLORS = {
    'bg_primary': '#0d1117',  # 深空黑背景
    'bg_secondary': '#161b22',  # 次级背景
    'bg_card': '#21262d',  # 卡片背景
    'accent_blue': '#58a6ff',  # 科技蓝
    'accent_red': '#ff6b6b',  # 警示红
    'accent_green': '#fa0f59',  # 成功绿
    'text_primary': '#f0f6fc',  # 主文字
    'text_secondary': '#8b949e',  # 次级文字
    'border': '#30363d',  # 边框色
    'button_bg': '#238636',  # 按钮背景
    'button_hover': '#2ea043',  # 按钮悬停
}


class HealthApp:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_NAME)
        self.root.geometry("450x560")
        self.root.resizable(False, False)
        self.root.configure(bg=COLORS['bg_primary'])

        # 设置窗口图标（如果有）
        try:
            if os.path.exists('health_icon.ico'):
                self.root.iconbitmap('health_icon.ico')
        except:
            pass

        # 计时器变量
        self.eye_remaining = EYE_TIME
        self.body_remaining = BODY_TIME
        self.running = False

        # === 顶部标题栏 ===
        self.header_frame = tk.Frame(root, bg=COLORS['bg_secondary'], height=60)
        self.header_frame.pack(fill=tk.X, padx=10, pady=10)
        self.header_frame.pack_propagate(False)

        self.label_info = tk.Label(
            self.header_frame,
            text="🛡️ 健康守护助手",
            font=("Microsoft YaHei UI", 16, "bold"),
            bg=COLORS['bg_secondary'],
            fg=COLORS['accent_blue']
        )
        self.label_info.pack(pady=15)

        # === 主内容卡片 ===
        self.card_frame = tk.Frame(root, bg=COLORS['bg_card'], relief=tk.FLAT)
        self.card_frame.pack(padx=20, pady=10, fill=tk.BOTH, expand=True)

        # 护眼计时器
        self.eye_frame = tk.Frame(self.card_frame, bg=COLORS['bg_secondary'])
        self.eye_frame.pack(padx=15, pady=10, fill=tk.X)

        self.label_eye_title = tk.Label(
            self.eye_frame,
            text="👁️ 护眼倒计时",
            font=("Microsoft YaHei UI", 11, "bold"),
            bg=COLORS['bg_secondary'],
            fg=COLORS['text_secondary']
        )
        self.label_eye_title.pack(pady=(10, 5))

        self.label_eye = tk.Label(
            self.eye_frame,
            text=f"{self.format_time(self.eye_remaining)}",
            font=("Consolas", 28, "bold"),
            bg=COLORS['bg_secondary'],
            fg=COLORS['accent_blue']
        )
        self.label_eye.pack(pady=(0, 10))

        # 分隔线
        self.separator = tk.Frame(self.card_frame, bg=COLORS['border'], height=1)
        self.separator.pack(fill=tk.X, padx=15, pady=5)

        # 久坐计时器
        self.body_frame = tk.Frame(self.card_frame, bg=COLORS['bg_secondary'])
        self.body_frame.pack(padx=15, pady=10, fill=tk.X)

        self.label_body_title = tk.Label(
            self.body_frame,
            text="🪑 久坐倒计时",
            font=("Microsoft YaHei UI", 11, "bold"),
            bg=COLORS['bg_secondary'],
            fg=COLORS['text_secondary']
        )
        self.label_body_title.pack(pady=(10, 5))

        self.label_body = tk.Label(
            self.body_frame,
            text=f"{self.format_time(self.body_remaining)}",
            font=("Consolas", 28, "bold"),
            bg=COLORS['bg_secondary'],
            fg=COLORS['accent_red']
        )
        self.label_body.pack(pady=(0, 10))

        # === 按钮区域 ===
        self.btn_frame = tk.Frame(root, bg=COLORS['bg_primary'])
        self.btn_frame.pack(pady=15)

        button_style = {
            'font': ("Microsoft YaHei UI", 10, "bold"),
            'fg': COLORS['text_primary'],
            'bg': COLORS['bg_card'],
            'activebackground': COLORS['button_bg'],
            'activeforeground': COLORS['text_primary'],
            'relief': tk.FLAT,
            'padx': 20,
            'pady': 10,
            'cursor': 'hand2'
        }

        self.btn_start = tk.Button(self.btn_frame, text="▶ 开始监控", command=self.start_timer, **button_style)
        self.btn_start.pack(side=tk.LEFT, padx=10)

        self.btn_reset = tk.Button(self.btn_frame, text="🔄 重置计时", command=self.reset_timer, **button_style)
        self.btn_reset.pack(side=tk.LEFT, padx=10)

        # 绑定悬停效果
        self.bind_hover_effect(self.btn_start, COLORS['bg_card'], COLORS['button_bg'])
        self.bind_hover_effect(self.btn_reset, COLORS['bg_card'], COLORS['button_bg'])

        # === 自启按钮 ===
        self.btn_auto = tk.Button(
            root,
            text="⚡ 设置开机自启",
            command=self.toggle_startup,
            font=("Microsoft YaHei UI", 10, "bold"),
            fg=COLORS['text_primary'],
            bg=COLORS['accent_blue'],
            activebackground=COLORS['accent_blue'],
            activeforeground=COLORS['text_primary'],
            relief=tk.FLAT,
            padx=25,
            pady=10,
            cursor='hand2'
        )
        self.btn_auto.pack(pady=10)
        self.bind_hover_effect(self.btn_auto, COLORS['accent_blue'], '#4080d0')

        # === 底部状态栏 ===
        # === 底部状态栏 ===
        self.status_frame = tk.Frame(root, bg=COLORS['bg_primary'])
        self.status_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=15, pady=10)

        # 左侧：状态信息
        self.status_label = tk.Label(
            self.status_frame,
            text="● 状态：未启动",
            fg=COLORS['text_secondary'],
            font=("Consolas", 9),
            bg=COLORS['bg_primary']
        )
        self.status_label.pack(side=tk.LEFT)

        # 右侧：开发者信息
        self.dev_label = tk.Label(
            self.status_frame,
            text="Developer: 大泞",
            fg=COLORS['text_secondary'],
            font=("Consolas", 8),
            bg=COLORS['bg_primary']
        )
        self.dev_label.pack(side=tk.RIGHT)

        # 检查是否自启
        self.check_startup_status()

    def bind_hover_effect(self, widget, normal_color, hover_color):
        """按钮悬停效果"""

        def on_enter(e):
            widget.configure(bg=hover_color)

        def on_leave(e):
            widget.configure(bg=normal_color)

        widget.bind("<Enter>", on_enter)
        widget.bind("<Leave>", on_leave)

    def format_time(self, seconds):
        m, s = divmod(seconds, 60)
        return f"{m:02d}:{s:02d}"

    def start_timer(self):
        if self.running:
            return
        self.running = True
        self.status_label.config(text="● 状态：监控中...", fg=COLORS['accent_green'])
        self.btn_start.config(state=tk.DISABLED, bg=COLORS['border'])
        self.thread = threading.Thread(target=self.run_loop)
        self.thread.daemon = True
        self.thread.start()

    def reset_timer(self):
        self.eye_remaining = EYE_TIME
        self.body_remaining = BODY_TIME
        self.update_labels()
        self.status_label.config(text="● 状态：已重置", fg=COLORS['text_secondary'])
        self.btn_start.config(state=tk.NORMAL, bg=COLORS['bg_card'])

    def run_loop(self):
        while self.running:
            time.sleep(1)
            if self.eye_remaining > 0:
                self.eye_remaining -= 1
            else:
                self.trigger_alert("护眼时间到！", "请远眺 20 秒，看 6 米外物体。")
                self.eye_remaining = EYE_TIME

            if self.body_remaining > 0:
                self.body_remaining -= 1
            else:
                self.trigger_alert("久坐时间到！", "请起身活动 5 分钟，喝水或拉伸。")
                self.body_remaining = BODY_TIME

            self.update_labels()

    def update_labels(self):
        self.label_eye.config(text=f"{self.format_time(self.eye_remaining)}")
        self.label_body.config(text=f"{self.format_time(self.body_remaining)}")

    def trigger_alert(self, title, message):
        winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)

        alert_win = tk.Toplevel(self.root)
        alert_win.title(title)
        alert_win.geometry("350x180")
        alert_win.configure(bg=COLORS['bg_card'])
        alert_win.attributes('-topmost', True)

        # 尝试设置图标
        try:
            if os.path.exists('health_icon.ico'):
                alert_win.iconbitmap('health_icon.ico')
        except:
            pass

        tk.Label(
            alert_win,
            text=message,
            font=("Microsoft YaHei UI", 11),
            bg=COLORS['bg_card'],
            fg=COLORS['text_primary'],
            pady=30
        ).pack()

        tk.Button(
            alert_win,
            text="✓ 我知道了，立即休息",
            command=alert_win.destroy,
            bg=COLORS['accent_green'],
            fg=COLORS['text_primary'],
            font=("Microsoft YaHei UI", 10, "bold"),
            relief=tk.FLAT,
            padx=20,
            pady=8,
            cursor='hand2'
        ).pack()

        self.root.attributes('-topmost', True)
        self.root.after(2000, lambda: self.root.attributes('-topmost', False))

    def get_exe_path(self):
        if getattr(sys, 'frozen', False):
            return sys.executable
        else:
            return os.path.abspath(__file__)

    def get_startup_folder(self):
        return os.path.join(os.environ['APPDATA'],
                            r'Microsoft\Windows\Start Menu\Programs\Startup')

    def get_shortcut_path(self):
        return os.path.join(self.get_startup_folder(), f"{APP_NAME}.lnk")

    def toggle_startup(self):
        exe_path = self.get_exe_path()
        shortcut_path = self.get_shortcut_path()

        try:
            if os.path.exists(shortcut_path):
                os.remove(shortcut_path)
                messagebox.showinfo("提示", "已取消开机自启")
                self.btn_auto.config(text="⚡ 设置开机自启")
            else:
                ps_script = f"""
                $WshShell = New-Object -comObject WScript.Shell
                $Shortcut = $WshShell.CreateShortcut("{shortcut_path}")
                $Shortcut.TargetPath = "{exe_path}"
                $Shortcut.WorkingDirectory = "{os.path.dirname(exe_path)}"
                $Shortcut.Description = "健康守护助手"
                $Shortcut.Save()
                """

                subprocess.run(['powershell', '-Command', ps_script],
                               check=True, capture_output=True)
                messagebox.showinfo("提示", "✓ 已设置开机自启\n下次重启电脑将自动运行")
                self.btn_auto.config(text="⚡ 取消开机自启")
        except Exception as e:
            messagebox.showerror("错误", f"设置失败：{str(e)}")

    def check_startup_status(self):
        shortcut_path = self.get_shortcut_path()
        if os.path.exists(shortcut_path):
            self.btn_auto.config(text="⚡ 取消开机自启")
        else:
            self.btn_auto.config(text="⚡ 设置开机自启")


if __name__ == "__main__":
    root = tk.Tk()

    # 设置窗口图标（如果有）
    try:
        if os.path.exists('health_icon.ico'):
            root.iconbitmap('health_icon.ico')
    except:
        pass

    app = HealthApp(root)
    root.mainloop()