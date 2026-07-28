import subprocess
import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import threading
import time
import random
import psutil
import base64
import tempfile

current_process = None
abort_flag = False

def set_icon_from_base64(root, icon_base64):
    icon_data = base64.b64decode(icon_base64)
    with tempfile.NamedTemporaryFile(suffix=".ico", delete=False) as f:
        f.write(icon_data)
        temp_path = f.name
    root.iconbitmap(temp_path)
    def cleanup():
        try:
            os.unlink(temp_path)
        except:
            pass
    root.bind("<Destroy>", lambda e: cleanup())

def install_single(path):
    """安裝 UWP 套件"""
    global current_process, abort_flag
    
    cmd = f'powershell -Command "Add-AppxPackage -Path \'{path}\'"'
    current_process = subprocess.Popen(
        cmd,
        shell=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    
    try:
        stdout, stderr = current_process.communicate()
        if abort_flag:
            return False, "安裝已中止"
        if current_process.returncode == 0:
            return True, stdout
        else:
            return False, stderr
    except:
        return False, "安裝異常"
    finally:
        current_process = None

def kill_current_process():
    """強制終止目前的安裝程序"""
    global current_process, abort_flag
    if current_process and current_process.poll() is None:
        try:
            parent = psutil.Process(current_process.pid)
            children = parent.children(recursive=True)
            for child in children:
                child.kill()
            parent.kill()
        except:
            pass
        current_process = None
    abort_flag = True

def animate_progress(bar, start, end, step=1, delay=0.02):
    """動畫顯示進度條"""
    if start < end:
        for current in range(start, end + step, step):
            if abort_flag:
                break
            bar['value'] = min(current, 100)
            bar.update_idletasks()
            time.sleep(delay)
    else:
        for current in range(start, end - step, -step):
            if abort_flag:
                break
            bar['value'] = max(current, 0)
            bar.update_idletasks()
            time.sleep(delay)
    
    bar['value'] = end
    bar.update_idletasks()

def on_closing(root):
    """處理視窗關閉事件"""
    global abort_flag
    if current_process and current_process.poll() is None:
        if messagebox.askyesno("確認", "安裝正在進行中，確定要退出嗎？"):
            kill_current_process()
            root.destroy()
    else:
        root.destroy()

def get_random_pause_point():
    """取得隨機暫停點"""
    while True:
        point = random.randint(30, 60)
        if point != 50:
            return point

def main():
    """主程式進入點"""
    global abort_flag
    
    # 取得關聯啟動的檔案路徑
    launch_files = []
    if len(sys.argv) > 1:
        for arg in sys.argv[1:]:
            if os.path.isfile(arg) and arg.lower().endswith(('.appx', '.appxbundle')):
                launch_files.append(arg)
    
    root = tk.Tk()
    root.title("UWP 安裝器")
    root.resizable(False, False)
    
    # 圖示
    ICON_BASE64 = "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"
    set_icon_from_base64(root, ICON_BASE64)
    
    root.protocol("WM_DELETE_WINDOW", lambda: on_closing(root))
    
    selected_files = []
    installing = False

    def update_file_display():
        """更新檔案列表顯示"""
        if len(selected_files) <= 3:
            display = "\n".join(os.path.basename(p) for p in selected_files)
        else:
            display = "\n".join(os.path.basename(p) for p in selected_files[:3])
            display += f"\n... 還有 {len(selected_files)-3} 個檔案"
        
        file_list_var.set(f"已選擇 {len(selected_files)} 個檔案：\n{display}")
        confirm_btn.config(state=tk.NORMAL if selected_files else tk.DISABLED)

    def pick_files():
        """選擇 UWP 套件檔案"""
        nonlocal selected_files
        if installing:
            return
        paths = filedialog.askopenfilenames(
            title="選擇 UWP 套件",
            filetypes=[("UWP 套件", "*.appx;*.appxbundle"), ("所有檔案", "*.*")]
        )
        if paths:
            selected_files = list(paths)
            update_file_display()

    def install_thread():
        """處理實際安裝流程"""
        nonlocal installing
        global abort_flag
        abort_flag = False
        
        total = len(selected_files)
        success = 0

        for i, path in enumerate(selected_files):
            if abort_flag:
                break
                
            filename = os.path.basename(path)
            status_var.set(f"正在安裝 ({i+1}/{total}): {filename}")
            abort_btn.config(state=tk.NORMAL)
            
            animate_progress(bar, 0, 5, step=1, delay=0.1)
            time.sleep(0.5)
            
            result_holder = {'ok': False, 'done': False}
            def run_install():
                ok, output = install_single(path)
                if not abort_flag:
                    result_holder['ok'] = ok
                result_holder['done'] = True
            
            threading.Thread(target=run_install, daemon=True).start()
            
            pause_point = get_random_pause_point()
            
            waited = 0
            while waited < 15 and not result_holder['done'] and not abort_flag:
                time.sleep(0.1)
                waited += 0.1
                if waited % 1 == 0:
                    current = bar['value']
                    if current < pause_point - 5:
                        bar['value'] = current + 1
                        bar.update_idletasks()
            
            if abort_flag:
                kill_current_process()
                status_var.set("安裝已中止")
                break
                
            if result_holder['done']:
                if result_holder['ok']:
                    animate_progress(bar, bar['value'], 100, step=5, delay=0.05)
                    success += 1
                else:
                    animate_progress(bar, bar['value'], 0, step=5, delay=0.05)
            else:
                animate_progress(bar, bar['value'], pause_point, step=3, delay=0.1)
                while not result_holder['done'] and not abort_flag:
                    time.sleep(0.1)
                if not abort_flag:
                    if result_holder['ok']:
                        animate_progress(bar, pause_point, 100, step=5, delay=0.05)
                        success += 1
                    else:
                        animate_progress(bar, pause_point, 0, step=5, delay=0.05)
        
        if not abort_flag:
            status_var.set("安裝完成！")
            messagebox.showinfo("完成", f"成功安裝：{success}/{total}")
        else:
            status_var.set("安裝已中止")
        
        abort_btn.config(state=tk.DISABLED)
        installing = False
        pick_btn.config(state=tk.NORMAL)
        confirm_btn.config(state=tk.DISABLED)
        file_list_var.set("請選擇 UWP 套件檔案")
        selected_files.clear()
        bar['value'] = 0

    def start_install():
        """開始安裝"""
        nonlocal installing
        if not selected_files or installing:
            return
        installing = True
        confirm_btn.config(state=tk.DISABLED)
        pick_btn.config(state=tk.DISABLED)
        bar['value'] = 0
        threading.Thread(target=install_thread, daemon=True).start()

    def abort_install():
        """中止安裝"""
        global abort_flag
        abort_flag = True
        kill_current_process()
        abort_btn.config(state=tk.DISABLED)
        status_var.set("正在中止安裝...")

    # 界面
    title_label = tk.Label(root, text="UWP 套件安裝器", font=("微軟正黑體", 14, "bold"))
    title_label.pack(pady=15)

    file_list_var = tk.StringVar(value="請選擇 UWP 套件檔案")
    file_label = tk.Label(root, textvariable=file_list_var, font=("微軟正黑體", 9), 
                          fg="gray", wraplength=500, justify=tk.LEFT, 
                          relief=tk.GROOVE, padx=10, pady=5)
    file_label.pack(pady=5, padx=20, fill=tk.X)

    btn_frame = tk.Frame(root)
    btn_frame.pack(pady=10)

    pick_btn = tk.Button(btn_frame, text="📁 選擇檔案", command=pick_files, 
                         width=15, height=1, font=("微軟正黑體", 10))
    pick_btn.pack(side=tk.LEFT, padx=5)

    confirm_btn = tk.Button(btn_frame, text="▶ 開始安裝", command=start_install, 
                            width=15, height=1, font=("微軟正黑體", 10), state=tk.DISABLED)
    confirm_btn.pack(side=tk.LEFT, padx=5)

    abort_btn = tk.Button(btn_frame, text="⏹ 中止安裝", command=abort_install, 
                          width=15, height=1, font=("微軟正黑體", 10), state=tk.DISABLED, 
                          fg="red")
    abort_btn.pack(side=tk.LEFT, padx=5)

    status_var = tk.StringVar(value="等待操作...")
    status_label = tk.Label(root, textvariable=status_var, font=("微軟正黑體", 10), 
                           wraplength=500, pady=5)
    status_label.pack(pady=5, padx=20, fill=tk.X)

    bar_frame = tk.Frame(root)
    bar_frame.pack(pady=10, padx=20, fill=tk.X)

    bar = ttk.Progressbar(bar_frame, length=450, mode='determinate')
    bar.pack(fill=tk.X)

    # 版權
    copyright_frame = tk.Frame(root)
    copyright_frame.pack(pady=8, fill=tk.X)
    
    copyright_label = tk.Label(
        copyright_frame,
        text="© 2026 Yerz_凝 | 採用 GPL v3 開源授權",
        font=("微軟正黑體", 8),
        fg="#999999"
    )
    copyright_label.pack()

    # 關聯啟動的檔案
    if launch_files:
        selected_files.extend(launch_files)
        update_file_display()

    root.update_idletasks()
    root.geometry("")

    root.mainloop()

if __name__ == "__main__":
    main()