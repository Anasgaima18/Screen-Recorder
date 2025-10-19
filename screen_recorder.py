import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import pyautogui
import cv2
import numpy as np
import threading
import time
from datetime import datetime
from pathlib import Path
from dataclasses import dataclass
from enum import Enum
from typing import Optional
import queue


class RecordingState(Enum):
    """Enum for recording states."""
    IDLE = "idle"
    RECORDING = "recording"
    PAUSED = "paused"


@dataclass
class RecordingConfig:
    """Configuration for screen recording."""
    fps: int = 30
    codec: str = "XVID"
    output_path: Path = None
    quality: str = "High"
    
    def __post_init__(self):
        if self.output_path is None:
            self.output_path = Path.home() / "Videos" / "ScreenRecorder"
        self.output_path.mkdir(parents=True, exist_ok=True)


class Theme:
    """Modern professional color theme."""
    
    PRIMARY = "#2563EB"
    PRIMARY_HOVER = "#1D4ED8"
    PRIMARY_DARK = "#1E40AF"
    
    SUCCESS = "#10B981"
    SUCCESS_HOVER = "#059669"
    
    WARNING = "#F59E0B"
    WARNING_HOVER = "#D97706"
    
    DANGER = "#EF4444"
    DANGER_HOVER = "#DC2626"
    
    BG_PRIMARY = "#FFFFFF"
    BG_SECONDARY = "#F8FAFC"
    BG_TERTIARY = "#F1F5F9"
    
    TEXT_PRIMARY = "#0F172A"
    TEXT_SECONDARY = "#475569"
    TEXT_TERTIARY = "#94A3B8"
    
    BORDER = "#E2E8F0"


class ScreenRecorder:
    """Core screen recording engine."""
    
    def __init__(self, config: RecordingConfig):
        self.config = config
        self.state = RecordingState.IDLE
        self.video_writer: Optional[cv2.VideoWriter] = None
        self.output_file: Optional[Path] = None
        self.start_time: float = 0.0
        self.pause_duration: float = 0.0
        self.pause_start_time: float = 0.0
        self.event_queue: queue.Queue = queue.Queue()
        self.frame_count: int = 0
        
    def get_codec_fourcc(self) -> int:
        return cv2.VideoWriter_fourcc(*self.config.codec)
    
    def start(self) -> bool:
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            self.output_file = self.config.output_path / f"recording_{timestamp}.avi"
            
            screen_size = pyautogui.size()
            fourcc = self.get_codec_fourcc()
            
            self.video_writer = cv2.VideoWriter(
                str(self.output_file),
                fourcc,
                self.config.fps,
                screen_size
            )
            
            if not self.video_writer.isOpened():
                raise RuntimeError("Failed to initialize video writer")
            
            self.state = RecordingState.RECORDING
            self.start_time = time.time()
            self.pause_duration = 0.0
            self.frame_count = 0
            return True
        except Exception as e:
            self.event_queue.put(("error", str(e)))
            return False
    
    def pause(self) -> None:
        if self.state == RecordingState.RECORDING:
            self.state = RecordingState.PAUSED
            self.pause_start_time = time.time()
    
    def resume(self) -> None:
        if self.state == RecordingState.PAUSED:
            self.pause_duration += time.time() - self.pause_start_time
            self.state = RecordingState.RECORDING
    
    def stop(self) -> Optional[Path]:
        if self.video_writer:
            self.video_writer.release()
            self.video_writer = None
        
        self.state = RecordingState.IDLE
        return self.output_file if self.output_file and self.output_file.exists() else None
    
    def get_elapsed_time(self) -> float:
        if self.state == RecordingState.IDLE:
            return 0.0
        elapsed = time.time() - self.start_time - self.pause_duration
        return max(0.0, elapsed)
    
    def capture_frame(self) -> Optional[np.ndarray]:
        if self.state != RecordingState.RECORDING:
            return None
        
        try:
            img = pyautogui.screenshot()
            frame = np.array(img)
            return cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
        except Exception as e:
            self.event_queue.put(("error", str(e)))
            return None
    
    def write_frame(self, frame: np.ndarray) -> bool:
        if self.video_writer and frame is not None:
            self.video_writer.write(frame)
            self.frame_count += 1
            return True
        return False


class ScreenRecorderApp:
    """Professional Screen Recorder Application."""
    
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Screen Recorder Pro")
        self.root.geometry("520x750")
        self.root.resizable(False, False)
        self.root.configure(bg=Theme.BG_PRIMARY)
        
        # Initialize recorder
        self.config = RecordingConfig()
        self.recorder = ScreenRecorder(self.config)
        self.recording_thread: Optional[threading.Thread] = None
        
        # Setup styles
        self._setup_styles()
        
        # Create UI
        self._create_ui()
        
        # Bind close event
        self.root.protocol("WM_DELETE_WINDOW", self._on_closing)
    
    def _setup_styles(self):
        """Configure ttk styles."""
        style = ttk.Style()
        style.theme_use("clam")
        
        style.configure(
            "TCombobox",
            fieldbackground=Theme.BG_PRIMARY,
            background=Theme.BG_PRIMARY,
            foreground=Theme.TEXT_PRIMARY,
            borderwidth=1
        )
        
        style.configure(
            "TSpinbox",
            fieldbackground=Theme.BG_PRIMARY,
            background=Theme.BG_PRIMARY,
            foreground=Theme.TEXT_PRIMARY,
            borderwidth=1
        )
    
    def _create_ui(self):
        """Create the complete UI."""
        # Header
        self._create_header()
        
        # Main container
        main = tk.Frame(self.root, bg=Theme.BG_PRIMARY)
        main.pack(fill=tk.BOTH, expand=True, padx=16, pady=16)
        
        # Status Section
        self._create_status_section(main)
        
        # Settings Section
        self._create_settings_section(main)
        
        # Control Section
        self._create_control_section(main)
    
    def _create_header(self):
        """Create professional header."""
        header = tk.Frame(self.root, bg=Theme.PRIMARY, height=70)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        title_label = tk.Label(
            header,
            text="🎬 Screen Recorder Pro",
            font=("Segoe UI", 16, "bold"),
            bg=Theme.PRIMARY,
            fg=Theme.BG_PRIMARY
        )
        title_label.pack(pady=16)
    
    def _create_status_section(self, parent):
        """Create status display section."""
        title = tk.Label(
            parent,
            text="Recording Status",
            font=("Segoe UI", 11, "bold"),
            bg=Theme.BG_PRIMARY,
            fg=Theme.TEXT_PRIMARY
        )
        title.pack(anchor=tk.W, pady=(0, 10))
        
        status_box = tk.Frame(
            parent,
            bg=Theme.BG_SECONDARY,
            relief=tk.SOLID,
            bd=1,
            highlightbackground=Theme.BORDER,
            highlightthickness=0
        )
        status_box.pack(fill=tk.X, pady=(0, 20))
        
        status_inner = tk.Frame(status_box, bg=Theme.BG_SECONDARY)
        status_inner.pack(fill=tk.X, padx=14, pady=10)
        
        self.indicator = tk.Canvas(
            status_inner,
            width=10,
            height=10,
            bg=Theme.BG_SECONDARY,
            highlightthickness=0,
            relief=tk.FLAT,
            bd=0
        )
        self.indicator.pack(side=tk.LEFT, padx=(0, 10))
        self.indicator.create_oval(1, 1, 9, 9, fill=Theme.SUCCESS, outline="")
        
        self.status_label = tk.Label(
            status_inner,
            text="Ready to record",
            font=("Segoe UI", 9),
            bg=Theme.BG_SECONDARY,
            fg=Theme.TEXT_PRIMARY
        )
        self.status_label.pack(side=tk.LEFT)
        
        timer_inner = tk.Frame(status_box, bg=Theme.BG_SECONDARY)
        timer_inner.pack(fill=tk.X, padx=14, pady=(0, 10))
        
        timer_label = tk.Label(
            timer_inner,
            text="Elapsed:",
            font=("Segoe UI", 8),
            bg=Theme.BG_SECONDARY,
            fg=Theme.TEXT_SECONDARY
        )
        timer_label.pack(anchor=tk.W)
        
        self.timer_display = tk.Label(
            timer_inner,
            text="00:00:00",
            font=("Segoe UI", 28, "bold"),
            bg=Theme.BG_SECONDARY,
            fg=Theme.PRIMARY
        )
        self.timer_display.pack(anchor=tk.W, pady=(4, 0))
    
    def _create_settings_section(self, parent):
        """Create settings section."""
        title = tk.Label(
            parent,
            text="Settings",
            font=("Segoe UI", 11, "bold"),
            bg=Theme.BG_PRIMARY,
            fg=Theme.TEXT_PRIMARY
        )
        title.pack(anchor=tk.W, pady=(0, 10))
        
        settings_box = tk.Frame(
            parent,
            bg=Theme.BG_SECONDARY,
            relief=tk.SOLID,
            bd=1,
            highlightbackground=Theme.BORDER,
            highlightthickness=0
        )
        settings_box.pack(fill=tk.X, pady=(0, 20))
        
        # FPS
        fps_frame = tk.Frame(settings_box, bg=Theme.BG_SECONDARY)
        fps_frame.pack(fill=tk.X, padx=14, pady=10)
        
        tk.Label(
            fps_frame,
            text="FPS:",
            font=("Segoe UI", 9),
            bg=Theme.BG_SECONDARY,
            fg=Theme.TEXT_PRIMARY,
            width=12,
            anchor=tk.W
        ).pack(side=tk.LEFT)
        
        self.fps_var = tk.StringVar(value="30")
        fps_spin = ttk.Spinbox(
            fps_frame,
            from_=10,
            to=60,
            textvariable=self.fps_var,
            width=15,
            command=self._update_fps
        )
        fps_spin.pack(side=tk.RIGHT)
        
        # Codec
        codec_frame = tk.Frame(settings_box, bg=Theme.BG_SECONDARY)
        codec_frame.pack(fill=tk.X, padx=14, pady=10)
        
        tk.Label(
            codec_frame,
            text="Codec:",
            font=("Segoe UI", 9),
            bg=Theme.BG_SECONDARY,
            fg=Theme.TEXT_PRIMARY,
            width=12,
            anchor=tk.W
        ).pack(side=tk.LEFT)
        
        self.codec_var = tk.StringVar(value="XVID")
        codec_combo = ttk.Combobox(
            codec_frame,
            textvariable=self.codec_var,
            values=["XVID", "MJPG", "MP4V", "WMV1"],
            width=15,
            state="readonly"
        )
        codec_combo.pack(side=tk.RIGHT)
        codec_combo.bind("<<ComboboxSelected>>", self._update_codec)
        
        # Quality
        quality_frame = tk.Frame(settings_box, bg=Theme.BG_SECONDARY)
        quality_frame.pack(fill=tk.X, padx=14, pady=10)
        
        tk.Label(
            quality_frame,
            text="Quality:",
            font=("Segoe UI", 9),
            bg=Theme.BG_SECONDARY,
            fg=Theme.TEXT_PRIMARY,
            width=12,
            anchor=tk.W
        ).pack(side=tk.LEFT)
        
        self.quality_var = tk.StringVar(value="High")
        quality_combo = ttk.Combobox(
            quality_frame,
            textvariable=self.quality_var,
            values=["Low", "Medium", "High", "Ultra"],
            width=15,
            state="readonly"
        )
        quality_combo.pack(side=tk.RIGHT)
        quality_combo.bind("<<ComboboxSelected>>", self._update_quality)
        
        # Output Path
        path_frame = tk.Frame(settings_box, bg=Theme.BG_SECONDARY)
        path_frame.pack(fill=tk.X, padx=14, pady=10)
        
        tk.Label(
            path_frame,
            text="Location:",
            font=("Segoe UI", 9),
            bg=Theme.BG_SECONDARY,
            fg=Theme.TEXT_PRIMARY,
            width=12,
            anchor=tk.W
        ).pack(side=tk.LEFT)
        
        browse_btn = tk.Button(
            path_frame,
            text="Browse",
            font=("Segoe UI", 8, "bold"),
            bg=Theme.PRIMARY,
            fg=Theme.BG_PRIMARY,
            relief=tk.FLAT,
            padx=14,
            pady=4,
            cursor="hand2",
            command=self._browse_output_path,
            activebackground=Theme.PRIMARY_HOVER,
            activeforeground=Theme.BG_PRIMARY,
            bd=0,
            highlightthickness=0
        )
        browse_btn.pack(side=tk.RIGHT)
        
        # Path display
        self.path_label = tk.Label(
            settings_box,
            text=str(self.config.output_path)[:45] + "...",
            font=("Segoe UI", 7),
            bg=Theme.BG_SECONDARY,
            fg=Theme.TEXT_TERTIARY,
            anchor=tk.W,
            wraplength=400,
            justify=tk.LEFT
        )
        self.path_label.pack(fill=tk.X, padx=14, pady=(0, 8))
    
    def _create_control_section(self, parent):
        """Create control buttons section."""
        control_frame = tk.Frame(parent, bg=Theme.BG_PRIMARY)
        control_frame.pack(fill=tk.X, pady=(0, 0))
        
        # Record button
        self.record_btn = tk.Button(
            control_frame,
            text="⚫ Start Recording",
            font=("Segoe UI", 11, "bold"),
            bg=Theme.SUCCESS,
            fg=Theme.BG_PRIMARY,
            relief=tk.FLAT,
            padx=16,
            pady=12,
            cursor="hand2",
            command=self._toggle_recording,
            activebackground=Theme.SUCCESS_HOVER,
            activeforeground=Theme.BG_PRIMARY,
            bd=0,
            highlightthickness=0
        )
        self.record_btn.pack(side=tk.LEFT, expand=True, fill=tk.BOTH, padx=(0, 8))
        
        # Pause button
        self.pause_btn = tk.Button(
            control_frame,
            text="⏸ Pause",
            font=("Segoe UI", 11, "bold"),
            bg=Theme.WARNING,
            fg=Theme.BG_PRIMARY,
            relief=tk.FLAT,
            padx=16,
            pady=12,
            cursor="hand2",
            command=self._toggle_pause,
            state=tk.DISABLED,
            activebackground=Theme.WARNING_HOVER,
            activeforeground=Theme.BG_PRIMARY,
            bd=0,
            highlightthickness=0
        )
        self.pause_btn.pack(side=tk.LEFT, expand=True, fill=tk.BOTH, padx=(8, 0))
    
    def _update_fps(self):
        """Update FPS setting."""
        try:
            self.config.fps = int(self.fps_var.get())
        except ValueError:
            self.config.fps = 30
            self.fps_var.set("30")
    
    def _update_codec(self, event=None):
        """Update codec setting."""
        self.config.codec = self.codec_var.get()
    
    def _update_quality(self, event=None):
        """Update quality setting."""
        self.config.quality = self.quality_var.get()
    
    def _browse_output_path(self):
        """Browse for output directory."""
        folder = filedialog.askdirectory(initialdir=str(self.config.output_path))
        if folder:
            self.config.output_path = Path(folder)
            display_path = folder if len(folder) < 45 else folder[:42] + "..."
            self.path_label.config(text=display_path)
    
    def _toggle_recording(self):
        """Toggle recording on/off."""
        if self.recorder.state == RecordingState.IDLE:
            self._start_recording()
        else:
            self._stop_recording()
    
    def _toggle_pause(self):
        """Toggle pause/resume."""
        if self.recorder.state == RecordingState.RECORDING:
            self.recorder.pause()
            self.pause_btn.config(text="▶ Resume", bg=Theme.SUCCESS, activebackground=Theme.SUCCESS_HOVER)
            self.status_label.config(text="Paused", fg=Theme.WARNING)
            self.indicator.delete("all")
            self.indicator.create_oval(1, 1, 9, 9, fill=Theme.WARNING, outline="")
        elif self.recorder.state == RecordingState.PAUSED:
            self.recorder.resume()
            self.pause_btn.config(text="⏸ Pause", bg=Theme.WARNING, activebackground=Theme.WARNING_HOVER)
            self.status_label.config(text="Recording...", fg=Theme.DANGER)
            self.indicator.delete("all")
            self.indicator.create_oval(1, 1, 9, 9, fill=Theme.DANGER, outline="")
    
    def _start_recording(self):
        """Start recording."""
        self.recorder.config = self.config
        
        if not self.recorder.start():
            messagebox.showerror("Error", "Failed to start recording")
            return
        
        self.root.iconify()
        time.sleep(0.3)
        
        # Update UI
        self.record_btn.config(text="⏹ Stop Recording", bg=Theme.DANGER, activebackground=Theme.DANGER_HOVER)
        self.pause_btn.config(state=tk.NORMAL)
        self.status_label.config(text="Recording...", fg=Theme.DANGER)
        self.indicator.delete("all")
        self.indicator.create_oval(1, 1, 9, 9, fill=Theme.DANGER, outline="")
        
        # Start recording thread
        self.recording_thread = threading.Thread(target=self._record_loop, daemon=True)
        self.recording_thread.start()
        
        # Update timer
        self._update_timer()
    
    def _stop_recording(self):
        """Stop recording."""
        output_file = self.recorder.stop()
        
        if self.recording_thread and self.recording_thread.is_alive():
            self.recording_thread.join(timeout=2)
        
        self.root.deiconify()
        self.root.lift()
        self.root.focus_force()
        
        # Update UI
        self.record_btn.config(text="⚫ Start Recording", bg=Theme.SUCCESS, activebackground=Theme.SUCCESS_HOVER)
        self.pause_btn.config(state=tk.DISABLED, text="⏸ Pause", bg=Theme.WARNING, activebackground=Theme.WARNING_HOVER)
        self.status_label.config(text="Ready to record", fg=Theme.TEXT_PRIMARY)
        self.timer_display.config(text="00:00:00")
        self.indicator.delete("all")
        self.indicator.create_oval(1, 1, 9, 9, fill=Theme.SUCCESS, outline="")
        
        if output_file:
            messagebox.showinfo(
                "✓ Recording Complete",
                f"Video saved successfully\n\n{output_file}"
            )
    
    def _record_loop(self):
        """Main recording loop."""
        try:
            while self.recorder.state != RecordingState.IDLE:
                if self.recorder.state == RecordingState.RECORDING:
                    frame = self.recorder.capture_frame()
                    if frame is not None:
                        self.recorder.write_frame(frame)
                    time.sleep(1 / self.config.fps)
                else:
                    time.sleep(0.05)
        except Exception as e:
            self.recorder.event_queue.put(("error", str(e)))
    
    def _update_timer(self):
        """Update timer display."""
        if self.recorder.state != RecordingState.IDLE:
            elapsed = self.recorder.get_elapsed_time()
            hours = int(elapsed // 3600)
            minutes = int((elapsed % 3600) // 60)
            seconds = int(elapsed % 60)
            self.timer_display.config(text=f"{hours:02d}:{minutes:02d}:{seconds:02d}")
            self.root.after(1000, self._update_timer)
    
    def _on_closing(self):
        """Handle application closing."""
        if self.recorder.state != RecordingState.IDLE:
            if messagebox.askokcancel("Quit", "Recording in progress. Stop and quit?"):
                self._stop_recording()
                self.root.destroy()
        else:
            self.root.destroy()


def main():
    """Application entry point."""
    root = tk.Tk()
    app = ScreenRecorderApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()