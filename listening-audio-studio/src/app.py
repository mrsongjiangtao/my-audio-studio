from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path
from tkinter import filedialog, messagebox
import tkinter as tk
from tkinter import ttk

import pyttsx3

try:
    import winsound
except ImportError:  # pragma: no cover - this app is intended for Windows.
    winsound = None


APP_NAME = "听力音频工坊"
DEFAULT_TEXT = "The first light of dawn spills gently over the quiet neighborhood."
INVALID_FILENAME_CHARS = r'[<>:"/\\|?*\x00-\x1f]'


class Voice:
    def __init__(self, voice_id: str, name: str) -> None:
        self.id = voice_id
        self.name = name

    def label(self) -> str:
        return self.name


def app_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


def ffmpeg_path() -> Path:
    candidates = [
        app_dir() / "ffmpeg.exe",
        app_dir() / "vendor" / "ffmpeg.exe",
        Path(getattr(sys, "_MEIPASS", app_dir())) / "ffmpeg.exe",
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return Path("ffmpeg.exe")


def sanitize_filename(name: str) -> str:
    cleaned = re.sub(INVALID_FILENAME_CHARS, "_", name).strip().strip(".")
    return cleaned or "听力"


def new_engine() -> pyttsx3.Engine:
    return pyttsx3.init("sapi5")


def scan_voices() -> list[Voice]:
    engine = new_engine()
    voices = []
    for voice in engine.getProperty("voices"):
        voices.append(Voice(str(voice.id), str(voice.name)))
    engine.stop()
    return voices


def synthesize_wav(text: str, voice_id: str, rate: int, wav_path: Path) -> None:
    engine = new_engine()
    engine.setProperty("voice", voice_id)
    engine.setProperty("rate", int(rate))
    engine.save_to_file(text, str(wav_path))
    engine.runAndWait()
    engine.stop()

    deadline = time.time() + 5
    while time.time() < deadline:
        if wav_path.exists() and wav_path.stat().st_size > 1024:
            return
        time.sleep(0.1)
    raise RuntimeError("语音文件生成失败，请换一个音色或稍后重试。")


def convert_wav_to_mp3(wav_path: Path, mp3_path: Path) -> None:
    ffmpeg = ffmpeg_path()
    if not ffmpeg.exists():
        raise RuntimeError("找不到 ffmpeg.exe，安装包可能不完整。")

    command = [
        str(ffmpeg),
        "-y",
        "-i",
        str(wav_path),
        "-codec:a",
        "libmp3lame",
        "-b:a",
        "128k",
        str(mp3_path),
    ]
    completed = subprocess.run(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    if completed.returncode != 0:
        raise RuntimeError("MP3 转换失败：\n" + completed.stderr[-1000:])


class App(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title(APP_NAME)
        self.geometry("860x620")
        self.minsize(760, 540)

        self.voices: list[Voice] = []
        self.preview_file: Path | None = None
        self.is_busy = False

        self.text_var = tk.StringVar(value=DEFAULT_TEXT)
        self.voice_var = tk.StringVar()
        self.rate_var = tk.IntVar(value=155)
        self.filename_var = tk.StringVar(value="听力")
        self.output_dir_var = tk.StringVar(value=str(Path.home() / "Desktop"))
        self.status_var = tk.StringVar(value="正在扫描系统音色...")

        self._build_ui()
        self.after(100, self.load_voices)

    def _build_ui(self) -> None:
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        root = ttk.Frame(self, padding=16)
        root.grid(row=0, column=0, sticky="nsew")
        root.columnconfigure(0, weight=1)
        root.rowconfigure(1, weight=1)

        title = ttk.Label(root, text=APP_NAME, font=("Microsoft YaHei UI", 18, "bold"))
        title.grid(row=0, column=0, sticky="w", pady=(0, 12))

        text_frame = ttk.LabelFrame(root, text="文本")
        text_frame.grid(row=1, column=0, sticky="nsew")
        text_frame.columnconfigure(0, weight=1)
        text_frame.rowconfigure(0, weight=1)

        self.text_box = tk.Text(
            text_frame,
            wrap="word",
            font=("Microsoft YaHei UI", 11),
            undo=True,
            height=12,
        )
        self.text_box.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        self.text_box.insert("1.0", DEFAULT_TEXT)

        controls = ttk.Frame(root)
        controls.grid(row=2, column=0, sticky="ew", pady=(14, 0))
        controls.columnconfigure(1, weight=1)

        ttk.Label(controls, text="音色").grid(row=0, column=0, sticky="w", padx=(0, 8), pady=6)
        self.voice_combo = ttk.Combobox(controls, textvariable=self.voice_var, state="readonly")
        self.voice_combo.grid(row=0, column=1, sticky="ew", pady=6)

        ttk.Button(controls, text="重新扫描", command=self.load_voices).grid(
            row=0, column=2, sticky="e", padx=(10, 0), pady=6
        )

        ttk.Label(controls, text="语速").grid(row=1, column=0, sticky="w", padx=(0, 8), pady=6)
        rate_row = ttk.Frame(controls)
        rate_row.grid(row=1, column=1, sticky="ew", pady=6)
        rate_row.columnconfigure(0, weight=1)
        ttk.Scale(
            rate_row,
            from_=80,
            to=240,
            orient="horizontal",
            variable=self.rate_var,
            command=lambda _value: self.rate_label.configure(text=str(self.rate_var.get())),
        ).grid(row=0, column=0, sticky="ew")
        self.rate_label = ttk.Label(rate_row, text=str(self.rate_var.get()), width=4)
        self.rate_label.grid(row=0, column=1, sticky="e", padx=(8, 0))

        ttk.Label(controls, text="文件名").grid(row=2, column=0, sticky="w", padx=(0, 8), pady=6)
        ttk.Entry(controls, textvariable=self.filename_var).grid(row=2, column=1, sticky="ew", pady=6)
        ttk.Label(controls, text=".mp3").grid(row=2, column=2, sticky="w", padx=(10, 0), pady=6)

        ttk.Label(controls, text="保存到").grid(row=3, column=0, sticky="w", padx=(0, 8), pady=6)
        ttk.Entry(controls, textvariable=self.output_dir_var).grid(row=3, column=1, sticky="ew", pady=6)
        ttk.Button(controls, text="选择目录", command=self.choose_output_dir).grid(
            row=3, column=2, sticky="e", padx=(10, 0), pady=6
        )

        actions = ttk.Frame(root)
        actions.grid(row=3, column=0, sticky="ew", pady=(14, 0))
        actions.columnconfigure(0, weight=1)
        self.status_label = ttk.Label(actions, textvariable=self.status_var)
        self.status_label.grid(row=0, column=0, sticky="w")
        ttk.Button(actions, text="停止试听", command=self.stop_preview).grid(row=0, column=1, padx=(10, 0))
        ttk.Button(actions, text="试听", command=self.preview).grid(row=0, column=2, padx=(10, 0))
        ttk.Button(actions, text="生成 MP3", command=self.generate_mp3).grid(row=0, column=3, padx=(10, 0))

    def load_voices(self) -> None:
        def work() -> None:
            try:
                voices = scan_voices()
                self.after(0, lambda: self.set_voices(voices))
            except Exception as exc:
                self.after(0, lambda: messagebox.showerror(APP_NAME, str(exc)))

        self.status_var.set("正在扫描系统音色...")
        threading.Thread(target=work, daemon=True).start()

    def set_voices(self, voices: list[Voice]) -> None:
        self.voices = voices
        labels = [voice.label() for voice in voices]
        self.voice_combo["values"] = labels
        if labels:
            self.voice_combo.current(0)
            self.status_var.set(f"已找到 {len(labels)} 个系统音色。")
        else:
            self.status_var.set("没有找到系统音色，请先在 Windows 设置中安装语音。")

    def selected_voice(self) -> Voice:
        index = self.voice_combo.current()
        if index < 0 or index >= len(self.voices):
            raise RuntimeError("请先选择一个音色。")
        return self.voices[index]

    def current_text(self) -> str:
        text = self.text_box.get("1.0", "end").strip()
        if not text:
            raise RuntimeError("请输入要朗读的文本。")
        return text

    def choose_output_dir(self) -> None:
        directory = filedialog.askdirectory(initialdir=self.output_dir_var.get())
        if directory:
            self.output_dir_var.set(directory)

    def run_busy(self, label: str, target) -> None:
        if self.is_busy:
            messagebox.showinfo(APP_NAME, "当前任务还没完成，请稍等。")
            return

        def work() -> None:
            self.is_busy = True
            self.after(0, lambda: self.status_var.set(label))
            try:
                target()
            except Exception as exc:
                self.after(0, lambda: messagebox.showerror(APP_NAME, str(exc)))
                self.after(0, lambda: self.status_var.set("操作失败。"))
            finally:
                self.is_busy = False

        threading.Thread(target=work, daemon=True).start()

    def preview(self) -> None:
        def work() -> None:
            text = self.current_text()
            voice = self.selected_voice()
            fd, temp_name = tempfile.mkstemp(prefix="listening-preview-", suffix=".wav")
            os.close(fd)
            wav_path = Path(temp_name)
            synthesize_wav(text, voice.id, self.rate_var.get(), wav_path)
            self.preview_file = wav_path
            if winsound is None:
                raise RuntimeError("试听功能只支持 Windows。")
            winsound.PlaySound(str(wav_path), winsound.SND_FILENAME | winsound.SND_ASYNC)
            self.after(0, lambda: self.status_var.set("正在试听。"))

        self.run_busy("正在生成试听...", work)

    def stop_preview(self) -> None:
        if winsound is not None:
            winsound.PlaySound(None, winsound.SND_PURGE)
        self.status_var.set("已停止试听。")

    def generate_mp3(self) -> None:
        def work() -> None:
            text = self.current_text()
            voice = self.selected_voice()
            output_dir = Path(self.output_dir_var.get()).expanduser()
            output_dir.mkdir(parents=True, exist_ok=True)
            filename = sanitize_filename(self.filename_var.get())
            mp3_path = output_dir / f"{filename}.mp3"

            with tempfile.TemporaryDirectory(prefix="listening-audio-") as temp_dir:
                wav_path = Path(temp_dir) / "speech.wav"
                synthesize_wav(text, voice.id, self.rate_var.get(), wav_path)
                convert_wav_to_mp3(wav_path, mp3_path)

            self.after(0, lambda: self.status_var.set(f"已生成：{mp3_path}"))
            self.after(0, lambda: messagebox.showinfo(APP_NAME, f"MP3 已生成：\n{mp3_path}"))

        self.run_busy("正在生成 MP3...", work)


if __name__ == "__main__":
    App().mainloop()
