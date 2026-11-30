from __future__ import annotations
import os, sys, subprocess, threading, time, platform, webbrowser
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog

APP_NAME = 'PhoneBridge PC'
ROOT = Path(__file__).resolve().parent
# PyInstaller one-folder builds keep bundled data under _MEIPASS.
RESOURCE_ROOT = Path(getattr(sys, '_MEIPASS', ROOT))
TOOLS = RESOURCE_ROOT / 'tools'
ADB = TOOLS / ('adb.exe' if os.name == 'nt' else 'adb')
SCRCPY = TOOLS / ('scrcpy.exe' if os.name == 'nt' else 'scrcpy')

BG = '#0b1020'; PANEL = '#121a2c'; PANEL2 = '#182238'; LINE = '#26344e'
TEXT = '#edf3ff'; MUTED = '#91a0ba'; ACCENT = '#61d5c4'; BLUE = '#72a7ff'; RED = '#ff7185'

class PhoneBridge(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_NAME); self.geometry('1180x780'); self.minsize(980, 680)
        self.configure(bg=BG)
        self.device_id = None; self.device_info = {}; self.busy = False; self.mirror_profile = 'low_latency'
        self.protocol('WM_DELETE_WINDOW', self._on_close)
        self._style(); self._layout(); self.refresh_devices(silent=True)
        self.after(2500, self._poll_devices)

    def _on_close(self):
        self.destroy()

    def _style(self):
        s = ttk.Style(self); s.theme_use('clam')
        s.configure('TFrame', background=BG); s.configure('Panel.TFrame', background=PANEL)
        s.configure('TLabel', background=BG, foreground=TEXT, font=('Segoe UI', 10))
        s.configure('Muted.TLabel', background=BG, foreground=MUTED, font=('Segoe UI', 9))
        s.configure('Panel.TLabel', background=PANEL, foreground=TEXT, font=('Segoe UI', 10))
        s.configure('Title.TLabel', background=BG, foreground=TEXT, font=('Segoe UI Semibold', 22))
        s.configure('Sub.TLabel', background=BG, foreground=MUTED, font=('Segoe UI', 10))
        s.configure('TButton', font=('Segoe UI Semibold', 9), padding=(12, 9), background=PANEL2, foreground=TEXT, borderwidth=0)
        s.map('TButton', background=[('active', '#263652'), ('disabled', '#202a3d')])
        s.configure('Accent.TButton', background=ACCENT, foreground='#07151b')
        s.map('Accent.TButton', background=[('active', '#8be8db')])
        s.configure('Treeview', background=PANEL2, fieldbackground=PANEL2, foreground=TEXT, rowheight=28, borderwidth=0)
        s.configure('Treeview.Heading', background=PANEL, foreground=MUTED, relief='flat', font=('Segoe UI Semibold', 9))
        s.map('Treeview', background=[('selected', '#245b69')])
        s.configure('TCombobox', fieldbackground=PANEL2, background=PANEL2, foreground=TEXT, arrowcolor=TEXT)

    def _layout(self):
        header = tk.Frame(self, bg=BG); header.pack(fill='x', padx=28, pady=(22, 12))
        logo = tk.Frame(header, bg=ACCENT, width=42, height=42); logo.pack(side='left'); logo.pack_propagate(False)
        tk.Label(logo, text='PB', bg=ACCENT, fg='#07151b', font=('Segoe UI Black', 14)).pack(expand=True)
        titlebox = tk.Frame(header, bg=BG); titlebox.pack(side='left', padx=13)
        ttk.Label(titlebox, text='PhoneBridge PC', style='Title.TLabel').pack(anchor='w')
        ttk.Label(titlebox, text='Your phone. Connected to your desktop.', style='Sub.TLabel').pack(anchor='w')
        self.status_pill = tk.Label(header, text='●  Checking devices', bg=PANEL2, fg=MUTED, padx=13, pady=8, font=('Segoe UI Semibold', 9)); self.status_pill.pack(side='right', pady=5)

        body = tk.Frame(self, bg=BG); body.pack(fill='both', expand=True, padx=28, pady=10)
        left = tk.Frame(body, bg=PANEL, width=290); left.pack(side='left', fill='y'); left.pack_propagate(False)
        tk.Label(left, text='CONNECTION', bg=PANEL, fg=MUTED, font=('Segoe UI Semibold', 9)).pack(anchor='w', padx=18, pady=(18, 9))
        self.device_combo = ttk.Combobox(left, state='readonly'); self.device_combo.pack(fill='x', padx=18)
        self.device_combo.bind('<<ComboboxSelected>>', self._select_device)
        row = tk.Frame(left, bg=PANEL); row.pack(fill='x', padx=18, pady=10)
        ttk.Button(row, text='↻  Refresh', command=self.refresh_devices).pack(side='left', fill='x', expand=True)
        ttk.Button(row, text='Wi-Fi setup', command=self.wifi_help).pack(side='left', padx=(7,0))
        self.device_card = tk.Frame(left, bg=PANEL2); self.device_card.pack(fill='x', padx=18, pady=(8, 14))
        self.device_name = tk.Label(self.device_card, text='No phone connected', bg=PANEL2, fg=TEXT, font=('Segoe UI Semibold', 11)); self.device_name.pack(anchor='w', padx=13, pady=(12,3))
        self.device_detail = tk.Label(self.device_card, text='Connect an Android phone with USB', bg=PANEL2, fg=MUTED, font=('Segoe UI', 9), justify='left', wraplength=235); self.device_detail.pack(anchor='w', padx=13, pady=(0,12))
        tk.Label(left, text='QUICK ACTIONS', bg=PANEL, fg=MUTED, font=('Segoe UI Semibold', 9)).pack(anchor='w', padx=18, pady=(5,8))
        ttk.Button(left, text='▣  Mirror screen', style='Accent.TButton', command=self.mirror).pack(fill='x', padx=18, pady=4)
        ttk.Button(left, text='⚙  Mirror quality', command=self.mirror_settings).pack(fill='x', padx=18, pady=4)
        ttk.Button(left, text='●  Record screen', command=self.record).pack(fill='x', padx=18, pady=4)
        ttk.Button(left, text='▧  Take screenshot', command=self.screenshot).pack(fill='x', padx=18, pady=4)
        ttk.Button(left, text='⇩  Import phone photos', command=self.import_photos).pack(fill='x', padx=18, pady=4)
        ttk.Button(left, text='⇧  Send files to phone', command=self.send_files).pack(fill='x', padx=18, pady=4)
        ttk.Button(left, text='iPhone photo import', command=self.iphone_import).pack(fill='x', padx=18, pady=4)
        ttk.Button(left, text='⚙  Smart diagnostics', command=self.diagnostics).pack(fill='x', padx=18, pady=4)
        ttk.Button(left, text='✦  Ask ChatGPT about a problem', command=self.ask_ai).pack(fill='x', padx=18, pady=4)
        ttk.Button(left, text='ⓘ  Connection guide', command=self.connection_guide).pack(fill='x', padx=18, pady=4)

        right = tk.Frame(body, bg=BG); right.pack(side='left', fill='both', expand=True, padx=(18,0))
        stats = tk.Frame(right, bg=BG); stats.pack(fill='x')
        self._stat(stats, 'DEVICE STATUS', 'Waiting for phone', 'Android via USB or Wi-Fi')
        self._stat(stats, 'CONNECTION', 'ADB + scrcpy', 'Local connection · no cloud')
        self._stat(stats, 'PRIVACY', 'On your network', 'No account required')
        section = tk.Frame(right, bg=PANEL); section.pack(fill='both', expand=True, pady=(16,0))
        top = tk.Frame(section, bg=PANEL); top.pack(fill='x', padx=18, pady=(16,8))
        tk.Label(top, text='Activity & device details', bg=PANEL, fg=TEXT, font=('Segoe UI Semibold', 13)).pack(side='left')
        ttk.Button(top, text='Clear log', command=self.clear_log).pack(side='right')
        self.log = tk.Text(section, bg='#0e1627', fg='#c9d7ec', insertbackground=TEXT, relief='flat', font=('Cascadia Mono', 9), padx=14, pady=12, wrap='word')
        self.log.pack(fill='both', expand=True, padx=18, pady=(4,18)); self.log.configure(state='disabled')
        footer = tk.Frame(self, bg=BG); footer.pack(fill='x', padx=28, pady=(0,17))
        tk.Label(footer, text='ANDROID: full feature set  •  IPHONE: photo import supported; screen control is restricted by iOS', bg=BG, fg=MUTED, font=('Segoe UI', 8)).pack(side='left')
        tk.Label(footer, text='v1.1.0  |  PhoneBridge', bg=BG, fg=MUTED, font=('Segoe UI', 8)).pack(side='right')
        self.log_msg('Welcome to PhoneBridge PC. Connect an Android phone and approve USB debugging to get started.')
        self.log_msg('Smart diagnostics and guided ChatGPT support are available in the left panel.')

    def _stat(self, parent, label, value, detail):
        card = tk.Frame(parent, bg=PANEL, padx=14, pady=12); card.pack(side='left', fill='both', expand=True, padx=(0,9))
        tk.Label(card, text=label, bg=PANEL, fg=MUTED, font=('Segoe UI Semibold', 8)).pack(anchor='w')
        tk.Label(card, text=value, bg=PANEL, fg=TEXT, font=('Segoe UI Semibold', 11)).pack(anchor='w', pady=(5,2))
        tk.Label(card, text=detail, bg=PANEL, fg=MUTED, font=('Segoe UI', 8)).pack(anchor='w')

    def log_msg(self, msg):
        self.log.configure(state='normal'); self.log.insert('end', f'[{time.strftime("%H:%M:%S")}]  {msg}\n'); self.log.see('end'); self.log.configure(state='disabled')
    def clear_log(self): self.log.configure(state='normal'); self.log.delete('1.0','end'); self.log.configure(state='disabled')
    def _run(self, args, timeout=30, check=True):
        return subprocess.run([str(x) for x in args], capture_output=True, text=True, timeout=timeout, creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0), check=check)
    def _adb(self, *args, device=True):
        cmd=[ADB]
        if device and self.device_id: cmd += ['-s', self.device_id]
        cmd += list(args); return self._run(cmd)
    def _ensure_tools(self):
        if not ADB.exists():
            messagebox.showerror('Android tools missing', 'The Android Platform Tools are missing. Reinstall PhoneBridge PC or run setup.bat from the source folder.'); return False
        return True
    def refresh_devices(self, silent=False):
        def work():
            if not ADB.exists(): devices=[]
            else:
                try:
                    self._run([ADB,'start-server'], timeout=15, check=False)
                    out=self._run([ADB,'devices'], timeout=15, check=False).stdout
                    devices=[line.split('\t')[0] for line in out.splitlines() if '\tdevice' in line]
                except Exception: devices=[]
            self.after(0, lambda: self._set_devices(devices, silent))
        threading.Thread(target=work, daemon=True).start()
    def _set_devices(self, devices, silent):
        old=self.device_id; self.device_combo['values']=devices
        if old in devices: self.device_combo.set(old); self.device_id=old
        elif devices: self.device_combo.current(0); self.device_id=devices[0]
        else: self.device_combo.set(''); self.device_id=None
        if self.device_id:
            self.status_pill.configure(text='●  Android connected', fg=ACCENT)
            self.device_name.configure(text='Android device ready'); self.device_detail.configure(text=self.device_id+'\nUSB debugging enabled')
            if not silent: self.log_msg('Connected device: '+self.device_id)
            self._load_info()
        else:
            self.status_pill.configure(text='●  No device detected', fg=MUTED)
            self.device_name.configure(text='No phone connected'); self.device_detail.configure(text='Connect an Android phone with USB and allow USB debugging.')
    def _load_info(self):
        if not self.device_id or not ADB.exists(): return
        def work():
            try:
                model=self._adb('shell','getprop','ro.product.model').stdout.strip()
                android=self._adb('shell','getprop','ro.build.version.release').stdout.strip()
                self.after(0,lambda:self.device_detail.configure(text=f'{model or self.device_id}\nAndroid {android}  ·  {self.device_id}'))
            except Exception: pass
        threading.Thread(target=work,daemon=True).start()
    def _select_device(self, _=None): self.device_id=self.device_combo.get() or None; self._load_info()
    def _poll_devices(self): self.refresh_devices(silent=True); self.after(5000,self._poll_devices)
    def _need_device(self):
        if not self._ensure_tools(): return False
        if not self.device_id: messagebox.showinfo('Connect a phone','Connect an Android phone, enable Developer options → USB debugging, then press Refresh.'); return False
        return True
    def _tool(self, args, label, timeout=120):
        if not self._need_device(): return
        def work():
            try:
                p=self._run(args,timeout=timeout,check=False)
                if p.returncode==0: self.after(0,lambda:self.log_msg(label+' completed.'))
                else: self.after(0,lambda:self.log_msg(label+' failed: '+(p.stderr or p.stdout).strip()[:500]))
            except Exception as e: self.after(0,lambda:self.log_msg(label+' error: '+str(e)))
        threading.Thread(target=work,daemon=True).start()
    def mirror_settings(self):
        choice = simpledialog.askstring(
            'Screen quality',
            'Choose a mirroring profile:\n\n1 = Low latency (recommended for this PC)\n2 = Balanced quality\n3 = High quality\n\nEnter 1, 2, or 3:',
            initialvalue='1',
            parent=self
        )
        if choice is None: return
        profiles = {'1': 'low_latency', '2': 'balanced', '3': 'high_quality'}
        if choice.strip() not in profiles:
            messagebox.showinfo('Screen quality', 'Please enter 1, 2, or 3.')
            return
        self.mirror_profile = profiles[choice.strip()]
        names = {'low_latency': 'Low latency', 'balanced': 'Balanced', 'high_quality': 'High quality'}
        self.log_msg('Mirroring profile set to ' + names[self.mirror_profile] + '.')

    def _launch_external(self, args, label):
        """Launch long-running scrcpy windows without a blocking timeout."""
        if not self._need_device(): return
        try:
            flags = getattr(subprocess, 'CREATE_NO_WINDOW', 0)
            proc = subprocess.Popen(
                [str(x) for x in args],
                cwd=str(TOOLS),
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=flags
            )
            self.log_msg(f'{label} launched (process {proc.pid}). Close its window when finished.')
        except Exception as e:
            messagebox.showerror(label + ' failed', str(e))

    def mirror(self):
        if not self._need_device(): return
        if not SCRCPY.exists(): messagebox.showerror('scrcpy missing','The scrcpy files are missing. Reinstall PhoneBridge PC or run setup.bat from the source folder.'); return
        # H.264 is broadly hardware-decoded by Android and Windows. Audio forwarding
        # remains enabled by scrcpy's default when the Android version supports it.
        profiles = {
            'low_latency': ['--max-size', '1280', '--video-bit-rate', '8M', '--max-fps', '60', '--video-codec', 'h264'],
            'balanced': ['--max-size', '1600', '--video-bit-rate', '12M', '--max-fps', '60', '--video-codec', 'h264'],
            'high_quality': ['--max-size', '1920', '--video-bit-rate', '16M', '--max-fps', '60', '--video-codec', 'h264'],
        }
        args = [SCRCPY, '-s', self.device_id, *profiles[self.mirror_profile],
                '--window-title', 'PhoneBridge • Android', '--stay-awake']
        self._launch_external(args, 'Screen mirroring')
    def record(self):
        if not self._need_device(): return
        if not SCRCPY.exists(): messagebox.showerror('scrcpy missing','The scrcpy files are missing. Reinstall PhoneBridge PC or run setup.bat from the source folder.'); return
        path=filedialog.asksaveasfilename(defaultextension='.mp4',initialfile='phone-recording.mp4',filetypes=[('MP4 video','*.mp4')])
        if path: self._launch_external([SCRCPY,'-s',self.device_id,'--record',path,'--window-title','PhoneBridge • Recording'],'Screen recording')
    def screenshot(self):
        if not self._need_device(): return
        path=filedialog.asksaveasfilename(defaultextension='.png',initialfile='phone-screenshot.png',filetypes=[('PNG image','*.png')])
        if not path:return
        def work():
            try:
                remote='/sdcard/phonebridge-screenshot.png'; self._adb('shell','screencap','-p',remote); self._adb('pull',remote,path); self._adb('shell','rm',remote)
                self.after(0,lambda:self.log_msg('Screenshot saved: '+path))
            except Exception as e:self.after(0,lambda:messagebox.showerror('Screenshot failed',str(e)))
        threading.Thread(target=work,daemon=True).start()
    def import_photos(self):
        if not self._need_device(): return
        folder=filedialog.askdirectory(title='Choose a folder for imported phone photos')
        if not folder:return
        def work():
            try:
                dest=Path(folder); remote='/sdcard/DCIM/'; p=self._adb('pull',remote,str(dest))
                self.after(0,lambda:self.log_msg('Photo import finished. '+(p.stdout.strip() or str(dest))))
            except Exception as e:self.after(0,lambda:messagebox.showerror('Import failed',str(e)))
        threading.Thread(target=work,daemon=True).start()
    def send_files(self):
        if not self._need_device(): return
        files=filedialog.askopenfilenames(title='Select files to send')
        if not files:return
        def work():
            sent = 0
            failed = []
            for f in files:
                try:
                    result = self._adb('push', f, '/sdcard/Download/')
                    if result.returncode == 0:
                        sent += 1
                    else:
                        failed.append(f'{Path(f).name}: {(result.stderr or result.stdout).strip()[:180]}')
                except Exception as e:
                    failed.append(f'{Path(f).name}: {e}')
            def report():
                self.log_msg(f'File transfer finished: {sent}/{len(files)} file(s) sent.')
                for error in failed:
                    self.log_msg('Transfer failed — ' + error)
            self.after(0, report)
        threading.Thread(target=work,daemon=True).start()
    def wifi_help(self):
        if not self._ensure_tools(): return
        pair_address = simpledialog.askstring('Wireless debugging', 'On your Android phone open Developer options → Wireless debugging → Pair device with pairing code.\n\nEnter the pairing IP and port (example: 192.168.1.20:37123):', parent=self)
        if not pair_address: return
        pair_code = simpledialog.askstring('Pairing code', 'Enter the six-digit pairing code shown on your phone:', parent=self)
        if not pair_code: return
        connect_address = simpledialog.askstring('Connect device', 'Now return to the Wireless debugging main screen.\nEnter the IP address and port shown under IP address & port (example: 192.168.1.20:42815):', parent=self)
        if not connect_address: return
        def work():
            try:
                pair = self._run([ADB, 'pair', pair_address.strip(), pair_code.strip()], timeout=60, check=False)
                if pair.returncode != 0:
                    detail = (pair.stderr or pair.stdout).strip()
                    self.after(0, lambda: messagebox.showerror('Pairing failed', detail or 'ADB could not pair with this phone.'))
                    return
                connect = self._run([ADB, 'connect', connect_address.strip()], timeout=30, check=False)
                if connect.returncode != 0 or 'connected' not in (connect.stdout + connect.stderr).lower():
                    detail = (connect.stderr or connect.stdout).strip()
                    self.after(0, lambda: messagebox.showerror('Connection failed', detail or 'ADB could not connect to the phone.'))
                    return
                self.after(0, lambda: self.log_msg('Wireless Android device paired and connected: ' + connect_address.strip()))
                self.after(300, lambda: self.refresh_devices(silent=False))
            except Exception as e:
                self.after(0, lambda: messagebox.showerror('Wireless setup failed', str(e)))
        threading.Thread(target=work, daemon=True).start()
    def iphone_import(self):
        messagebox.showinfo('Import photos from iPhone','Connect the iPhone by USB, unlock it, tap “Trust This Computer”, then open Windows Photos → Import → From a connected device.\n\nPhoneBridge can guide you to the Windows import workflow, but iOS does not expose Android-style USB debugging or unrestricted remote control. Full iPhone screen control is not supported.')


    def diagnostics(self):
        """Build a local troubleshooting report; nothing is uploaded."""
        lines = [
            'PhoneBridge PC — Diagnostic report',
            'Time: ' + time.strftime('%Y-%m-%d %H:%M:%S'),
            'Windows: ' + platform.platform(),
            'Python: ' + sys.version.split()[0],
            'ADB path: ' + str(ADB),
            'ADB available: ' + str(ADB.exists()),
            'scrcpy path: ' + str(SCRCPY),
            'scrcpy available: ' + str(SCRCPY.exists()),
            'Selected device: ' + str(self.device_id or 'None'),
        ]
        if ADB.exists():
            try:
                p = self._run([ADB, 'devices', '-l'], timeout=15, check=False)
                lines.append('ADB devices:\n' + (p.stdout.strip() or '(none)'))
                if self.device_id:
                    for prop, label in [('ro.product.manufacturer', 'Manufacturer'),
                                        ('ro.product.model', 'Model'),
                                        ('ro.build.version.release', 'Android')]:
                        q = self._run([ADB, '-s', self.device_id, 'shell', 'getprop', prop],
                                      timeout=10, check=False)
                        lines.append(label + ': ' + q.stdout.strip())
            except Exception as e:
                lines.append('ADB diagnostic error: ' + str(e))
        report = '\n'.join(lines)
        self._last_diagnostic_report = report
        win = tk.Toplevel(self); win.title('PhoneBridge diagnostics'); win.geometry('760x520')
        win.configure(bg=BG)
        tk.Label(win, text='Local diagnostic report', bg=BG, fg=TEXT,
                 font=('Segoe UI Semibold', 15)).pack(anchor='w', padx=16, pady=(14, 6))
        box = tk.Text(win, bg='#0e1627', fg='#c9d7ec', insertbackground=TEXT,
                      relief='flat', font=('Cascadia Mono', 9), wrap='word')
        box.pack(fill='both', expand=True, padx=16, pady=8)
        box.insert('1.0', report); box.configure(state='disabled')
        ttk.Button(win, text='Copy report', command=lambda: self._copy_text(report)).pack(anchor='e', padx=16, pady=(0, 14))
        self.log_msg('Generated a local diagnostic report. It has not been uploaded.')

    def _copy_text(self, value):
        self.clipboard_clear()
        self.clipboard_append(value)
        self.update()
        self.log_msg('Diagnostic report copied to clipboard.')

    def ask_ai(self):
        report = getattr(self, '_last_diagnostic_report', None)
        if not report:
            self.diagnostics()
            report = getattr(self, '_last_diagnostic_report', '')
        if not report: return
        prompt = ('Help me troubleshoot PhoneBridge PC. Analyze this diagnostic report, '
                  'identify likely causes, and give safe step-by-step fixes. Do not assume '
                  'features that are not listed.\n\n' + report)
        self._copy_text(prompt)
        webbrowser.open('https://chatgpt.com/')
        messagebox.showinfo('ChatGPT support',
            'A troubleshooting prompt and your diagnostic report were copied to the clipboard. '
            'ChatGPT is now opening. Review the report, then paste it yourself. Nothing was sent automatically.')

    def connection_guide(self):
        messagebox.showinfo('PhoneBridge connection guide',
            'USB (recommended):\n'
            '1. Use a data-capable USB cable and unlock your Android phone.\n'
            '2. Enable Developer options, then USB debugging.\n'
            '3. Connect the phone and accept the “Allow USB debugging” prompt.\n'
            '4. Press Refresh, select your phone, then Mirror screen.\n\n'
            'Wi-Fi: connect both devices to the same trusted network. On Android 11+, '
            'open Developer options → Wireless debugging and use the Wi-Fi setup button.\n\n'
            'For security, turn off Wireless debugging and revoke debugging authorizations '
            'when you no longer trust the PC or network.')

if __name__ == '__main__':
    try: PhoneBridge().mainloop()
    except Exception as e:
        try: messagebox.showerror(APP_NAME, str(e))
        except Exception: print(e)
