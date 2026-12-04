import os
import subprocess
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from datetime import datetime

APP_TITLE = "SW20 Flash Manager"
DANGEROUS_PARTITIONS = {"nvram", "nvdata", "protect1", "protect2", "proinfo", "seccfg", "secro", "keystore", "oemkeystore"}

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("760x570")
        self.minsize(680, 500)
        self.adb_path = tk.StringVar()
        self.status = tk.StringVar(value="Connect the watch by USB and enable USB debugging.")
        self.device = None
        self._style()
        self._ui()

    def _style(self):
        self.configure(bg="#101722")
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure(".", font=("Segoe UI", 10), background="#101722", foreground="#e8eef7")
        s.configure("TFrame", background="#101722")
        s.configure("TLabel", background="#101722", foreground="#e8eef7")
        s.configure("Title.TLabel", font=("Segoe UI", 20, "bold"), foreground="#7dd3fc")
        s.configure("TButton", padding=8, background="#26364a", foreground="#ffffff")
        s.map("TButton", background=[("active", "#36516d")])
        s.configure("TEntry", fieldbackground="#1b2735", foreground="#ffffff")
        s.configure("Treeview", background="#172333", fieldbackground="#172333", foreground="#e8eef7")
        s.configure("Treeview.Heading", background="#26364a", foreground="#ffffff")

    def _ui(self):
        root = ttk.Frame(self, padding=18); root.pack(fill="both", expand=True)
        ttk.Label(root, text="SW20 FLASH MANAGER", style="Title.TLabel").pack(anchor="w")
        ttk.Label(root, text="Safe diagnostics for SmartWatcher ESSENCE SW20").pack(anchor="w", pady=(2,14))
        row = ttk.Frame(root); row.pack(fill="x", pady=4)
        ttk.Label(row, text="ADB executable:").pack(side="left")
        ttk.Entry(row, textvariable=self.adb_path).pack(side="left", fill="x", expand=True, padx=8)
        ttk.Button(row, text="Browse", command=self.choose_adb).pack(side="right")
        actions = ttk.Frame(root); actions.pack(fill="x", pady=10)
        ttk.Button(actions, text="Detect watch", command=self.detect).pack(side="left", padx=(0,8))
        ttk.Button(actions, text="Save diagnostic report", command=self.save_report).pack(side="left", padx=8)
        ttk.Button(actions, text="Inspect scatter file", command=self.inspect_scatter).pack(side="left", padx=8)
        self.info = tk.Text(root, height=13, bg="#172333", fg="#e8eef7", insertbackground="white",
                            relief="flat", padx=12, pady=10, wrap="word")
        self.info.pack(fill="both", expand=True, pady=8)
        self.info.insert("end", "Device information will appear here.\n\nSafety: this version does NOT format, erase, unlock, or flash the watch.\nA diagnostic report is not a full firmware backup.")
        self.info.configure(state="disabled")
        ttk.Label(root, textvariable=self.status, foreground="#7dd3fc").pack(anchor="w", pady=(6,0))
        ttk.Label(root, text="SW20 / MTK6580 • Read-only mode", foreground="#91a4ba").pack(anchor="e")

    def choose_adb(self):
        p = filedialog.askopenfilename(title="Select adb.exe", filetypes=[("ADB executable","adb.exe"),("Executable","*.exe"),("All files","*.*")])
        if p: self.adb_path.set(p)

    def run_adb(self, *args, timeout=20):
        p = self.adb_path.get().strip()
        if not p or not os.path.isfile(p): raise RuntimeError("Select a valid adb.exe first.")
        r = subprocess.run([p, *args], capture_output=True, text=True, timeout=timeout, creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
        if r.returncode != 0 and not r.stdout.strip(): raise RuntimeError((r.stderr or "ADB command failed").strip())
        return r.stdout.strip() or r.stderr.strip()

    def _set_text(self, value):
        self.info.configure(state="normal"); self.info.delete("1.0","end"); self.info.insert("end",value); self.info.configure(state="disabled")

    def _background(self, fn):
        self.status.set("Working…")
        def worker():
            try: result = fn()
            except Exception as e: result = "ERROR: " + str(e)
            self.after(0, lambda: self._show_result(result))
        threading.Thread(target=worker,daemon=True).start()

    def _show_result(self, result):
        self._set_text(result); self.status.set("Ready")

    def detect(self):
        def work():
            devices = self.run_adb("devices")
            lines = [x.split()[0] for x in devices.splitlines()[1:] if len(x.split()) >= 2 and x.split()[1] == "device"]
            if not lines: return "No authorized ADB device found.\n\nCheck USB debugging, accept the authorization prompt on the watch, and try another data cable."
            self.device = lines[0]
            props = {}
            for key in ("ro.product.model","ro.product.device","ro.build.version.release","ro.build.version.sdk","ro.product.board","ro.hardware"):
                props[key] = self.run_adb("-s",self.device,"shell","getprop",key)
            return "CONNECTED DEVICE\n" + "\n".join(f"{k}: {v}" for k,v in props.items()) + f"\nADB ID: {self.device}\n\nRead-only detection completed."
        self._background(work)

    def save_report(self):
        # Ask for destination on the UI thread before starting worker.
        folder = filedialog.askdirectory(title="Choose a folder for the diagnostic report")
        if not folder: return
        def work():
            stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            out = os.path.join(folder, f"SW20_diagnostics_{stamp}.txt")
            commands = {
                "DEVICE PROPERTIES": ["shell","getprop"],
                "PARTITION LINKS": ["shell","ls","-l","/dev/block/platform/mtk-msdc.0/by-name"],
                "KERNEL PARTITIONS": ["shell","cat","/proc/partitions"],
                "MOUNTS": ["shell","cat","/proc/mounts"],
                "ANDROID VERSION": ["shell","getprop","ro.build.version.release"]
            }
            device = self.device
            if not device:
                lines = [x.split()[0] for x in self.run_adb("devices").splitlines()[1:] if len(x.split()) >= 2 and x.split()[1] == "device"]
                if not lines: raise RuntimeError("No authorized ADB device found.")
                device = lines[0]
            chunks = ["SW20 FLASH MANAGER - READ-ONLY DIAGNOSTIC REPORT", "Created: "+datetime.now().isoformat(), "ADB device: "+device, ""]
            for title,args in commands.items():
                chunks += ["\n### "+title, self.run_adb("-s",device,*args,timeout=45)]
            with open(out,"w",encoding="utf-8") as f: f.write("\n".join(chunks))
            return "Report saved:\n"+out+"\n\nThis is diagnostic information only, not a full firmware backup."
        self._background(work)

    def inspect_scatter(self):
        p = filedialog.askopenfilename(title="Choose MediaTek scatter text file", filetypes=[("Scatter files","*.txt"),("Text files","*.txt"),("All files","*.*")])
        if not p: return
        try:
            data = open(p,encoding="utf-8",errors="replace").read()
            names = []
            for line in data.splitlines():
                t = line.strip()
                if t.startswith("partition_name:"):
                    name = t.split(":",1)[1].strip()
                    names.append(name + ("  [PROTECTED - DO NOT MODIFY]" if name.lower() in DANGEROUS_PARTITIONS else ""))
            if not names: raise ValueError("No partition_name entries found. This may not be a valid scatter file.")
            self._set_text("SCATTER INSPECTION (NO FLASHING)\nFile: "+p+"\n\n"+"\n".join(names)+"\n\nA scatter file alone does not prove firmware compatibility.")
            self.status.set(f"Found {len(names)} partition entries")
        except Exception as e: messagebox.showerror("Scatter inspection",str(e))

if __name__ == "__main__":
    App().mainloop()
