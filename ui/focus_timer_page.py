"""专注计时页面：番茄钟（倒计时）与正计时（累加），记录保存与当日统计。"""
from __future__ import annotations

from datetime import datetime

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QButtonGroup,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from models.focus_record import MODE_POMODORO, MODE_TIMER
from service import config_service, focus_timer_service

_MS_PER_SEC = 1000


def _fmt_clock(seconds: int) -> str:
    h = seconds // 3600
    m = (seconds % 3600) // 60
    s = seconds % 60
    return f"{h:02d}:{m:02d}:{s:02d}"


def _fmt_duration(seconds: int) -> str:
    h = seconds // 3600
    m = (seconds % 3600) // 60
    s = seconds % 60
    if h > 0:
        return f"{h}小时{m}分{s}秒"
    if m > 0:
        return f"{m}分{s}秒"
    return f"{s}秒"


def _now_hms() -> str:
    return datetime.now().strftime("%H:%M:%S")


def _today() -> str:
    return datetime.now().strftime("%Y-%m-%d")


class FocusTimerPage(QWidget):
    def __init__(self, notify, parent=None):
        super().__init__(parent)
        self._notify = notify

        self._mode = MODE_POMODORO
        self._state = "idle"          # idle / running / paused
        self._phase = "work"          # work / break
        self._remaining = 0
        self._elapsed = 0
        self._session_start: str | None = None

        self._timer = QTimer(self)
        self._timer.setInterval(_MS_PER_SEC)
        self._timer.timeout.connect(self._tick)

        self._build_ui()
        self._load_settings()
        self._set_mode(MODE_POMODORO)

    # ---------- UI ----------
    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(16)

        # 模式切换
        mode_row = QHBoxLayout()
        self._pomodoro_btn = QPushButton("番茄钟模式")
        self._pomodoro_btn.setCheckable(True)
        self._timer_mode_btn = QPushButton("正计时模式")
        self._timer_mode_btn.setCheckable(True)
        self._mode_group = QButtonGroup(self)
        self._mode_group.addButton(self._pomodoro_btn)
        self._mode_group.addButton(self._timer_mode_btn)
        self._mode_group.setExclusive(True)
        self._pomodoro_btn.clicked.connect(lambda: self._set_mode(MODE_POMODORO))
        self._timer_mode_btn.clicked.connect(lambda: self._set_mode(MODE_TIMER))
        mode_row.addWidget(self._pomodoro_btn)
        mode_row.addWidget(self._timer_mode_btn)
        mode_row.addStretch(1)
        layout.addLayout(mode_row)

        # 番茄钟时长设置
        self._settings_widget = QWidget()
        settings_row = QHBoxLayout(self._settings_widget)
        settings_row.setContentsMargins(0, 0, 0, 0)
        settings_row.addStretch(1)
        settings_row.addWidget(QLabel("工作"))
        self._work_spin = QSpinBox()
        self._work_spin.setRange(1, 180)
        self._work_spin.setSuffix(" 分钟")
        self._work_spin.setFixedWidth(100)
        settings_row.addWidget(self._work_spin)
        settings_row.addWidget(QLabel("休息"))
        self._break_spin = QSpinBox()
        self._break_spin.setRange(1, 60)
        self._break_spin.setSuffix(" 分钟")
        self._break_spin.setFixedWidth(100)
        settings_row.addWidget(self._break_spin)
        settings_row.addStretch(1)
        layout.addWidget(self._settings_widget)

        # 阶段提示
        self._phase_label = QLabel("")
        self._phase_label.setAlignment(Qt.AlignCenter)
        self._phase_label.setStyleSheet("font-size: 15px; color: #2c6e6e; font-weight: bold;")
        layout.addWidget(self._phase_label)

        # 时间显示
        self._time_label = QLabel("00:00:00")
        self._time_label.setAlignment(Qt.AlignCenter)
        self._time_label.setStyleSheet(
            "font-family: Consolas, 'Microsoft YaHei'; font-size: 64px;"
            " font-weight: bold; color: #1f3a3a;"
        )
        layout.addWidget(self._time_label)

        # 控制按钮
        ctrl_row = QHBoxLayout()
        ctrl_row.addStretch(1)
        self._start_btn = QPushButton("开始")
        self._pause_btn = QPushButton("暂停")
        self._resume_btn = QPushButton("继续")
        self._reset_btn = QPushButton("重置")
        for btn in (self._start_btn, self._pause_btn, self._resume_btn, self._reset_btn):
            btn.setMinimumSize(88, 44)
            ctrl_row.addWidget(btn)
        ctrl_row.addStretch(1)
        self._start_btn.clicked.connect(self._start)
        self._pause_btn.clicked.connect(self._pause)
        self._resume_btn.clicked.connect(self._resume)
        self._reset_btn.clicked.connect(self._reset)
        layout.addLayout(ctrl_row)

        # 今日记录
        rec_title = QLabel("今日专注记录")
        rec_title.setStyleSheet("font-size: 14px; font-weight: bold; color: #2f4f4f;")
        layout.addWidget(rec_title)

        self._records = QListWidget()
        self._records.setMinimumHeight(120)
        layout.addWidget(self._records, 1)

        self._total_label = QLabel("今日总专注：0秒")
        self._total_label.setStyleSheet("color: #2c6e6e; font-weight: bold;")
        layout.addWidget(self._total_label)

    def _load_settings(self) -> None:
        self._settings = config_service.load_settings()
        work_min = int(self._settings["pomodoro_work_minutes"])
        break_min = int(self._settings["pomodoro_break_minutes"])
        self._work_seconds = work_min * 60
        self._break_seconds = break_min * 60
        self._work_spin.blockSignals(True)
        self._break_spin.blockSignals(True)
        self._work_spin.setValue(work_min)
        self._break_spin.setValue(break_min)
        self._work_spin.blockSignals(False)
        self._break_spin.blockSignals(False)
        self._work_spin.valueChanged.connect(self._on_settings_changed)
        self._break_spin.valueChanged.connect(self._on_settings_changed)

    def _on_settings_changed(self) -> None:
        work_min = self._work_spin.value()
        break_min = self._break_spin.value()
        self._work_seconds = work_min * 60
        self._break_seconds = break_min * 60
        self._settings["pomodoro_work_minutes"] = work_min
        self._settings["pomodoro_break_minutes"] = break_min
        config_service.save_settings(self._settings)
        # 空闲状态且处于工作阶段时，实时更新倒计时显示
        if self._state == "idle" and self._mode == MODE_POMODORO and self._phase == "work":
            self._remaining = self._work_seconds
            self._update_display()

    # ---------- 模式与状态 ----------
    def _set_mode(self, mode: str) -> None:
        self._stop_timer()
        self._mode = mode
        self._state = "idle"
        self._elapsed = 0
        if mode == MODE_POMODORO:
            self._phase = "work"
            self._remaining = self._work_seconds
            self._pomodoro_btn.setChecked(True)
        else:
            self._timer_mode_btn.setChecked(True)
        self._settings_widget.setVisible(mode == MODE_POMODORO)
        self._update_display()
        self._update_controls()

    def _start(self) -> None:
        if self._mode == MODE_POMODORO:
            if self._state == "idle":
                self._phase = "work"
                self._remaining = self._work_seconds
            self._session_start = _now_hms()
        else:
            self._session_start = _now_hms()
        self._state = "running"
        self._timer.start()
        self._update_controls()

    def _pause(self) -> None:
        self._stop_timer()
        self._state = "paused"
        self._update_controls()

    def _resume(self) -> None:
        if self._state != "paused":
            return
        if self._session_start is None:
            self._session_start = _now_hms()
        self._state = "running"
        self._timer.start()
        self._update_controls()

    def _reset(self) -> None:
        self._stop_timer()
        if self._mode == MODE_TIMER and self._elapsed > 0:
            self._save_timer_record()
            self._notify("已保存本次专注记录")
        self._elapsed = 0
        self._session_start = None
        if self._mode == MODE_POMODORO:
            self._phase = "work"
            self._remaining = self._work_seconds
        self._state = "idle"
        self._update_display()
        self._update_controls()

    def _tick(self) -> None:
        if self._mode == MODE_POMODORO:
            self._remaining -= 1
            if self._remaining <= 0:
                self._pomodoro_phase_complete()
            self._update_display()
        else:
            self._elapsed += 1
            self._update_display()

    def _pomodoro_phase_complete(self) -> None:
        if self._phase == "work":
            self._save_pomodoro_record()
            self._phase = "break"
            self._remaining = self._break_seconds
            if self._settings.get("auto_start_break", True):
                self._notify("工作番茄钟完成，休息一下吧")
            else:
                self._stop_timer()
                self._state = "paused"
                QMessageBox.information(self, "休息时间", "工作结束，休息一下吧！\n点击「继续」开始休息。")
                self._update_controls()
        else:
            self._phase = "work"
            self._remaining = self._work_seconds
            self._session_start = _now_hms()
            self._notify("休息结束，开始新的工作番茄钟")

    def _save_pomodoro_record(self) -> None:
        end = _now_hms()
        start = self._session_start or end
        focus_timer_service.save_record(
            _today(), self._work_seconds, MODE_POMODORO, start, end
        )
        self._session_start = _now_hms()
        self.refresh_records()

    def _save_timer_record(self) -> None:
        end = _now_hms()
        start = self._session_start or end
        focus_timer_service.save_record(
            _today(), self._elapsed, MODE_TIMER, start, end
        )
        self.refresh_records()

    def _stop_timer(self) -> None:
        if self._timer.isActive():
            self._timer.stop()

    # ---------- 显示 ----------
    def _update_display(self) -> None:
        if self._mode == MODE_POMODORO:
            self._time_label.setText(_fmt_clock(max(0, self._remaining)))
            if self._state == "idle":
                self._phase_label.setText("就绪")
            else:
                self._phase_label.setText("工作中" if self._phase == "work" else "休息中")
        else:
            self._time_label.setText(_fmt_clock(self._elapsed))
            if self._state == "idle":
                self._phase_label.setText("就绪")
            elif self._state == "running":
                self._phase_label.setText("专注中")
            else:
                self._phase_label.setText("已暂停")

    def _update_controls(self) -> None:
        self._start_btn.setVisible(self._state == "idle")
        self._pause_btn.setVisible(self._state == "running")
        self._resume_btn.setVisible(self._state == "paused")
        # 正计时重置可保存记录，番茄钟重置回到初始
        self._reset_btn.setVisible(self._state != "idle")

    # ---------- 记录 ----------
    def refresh_records(self) -> None:
        records = focus_timer_service.get_records_by_date(_today())
        self._records.clear()
        for r in records:
            mode_name = "番茄钟" if r.mode == MODE_POMODORO else "正计时"
            self._records.addItem(
                f"{r.start_time} - {r.end_time}  ·  {mode_name}  ·  {_fmt_duration(r.duration_seconds)}"
            )
        total = focus_timer_service.get_total_seconds_by_date(_today())
        self._total_label.setText(f"今日总专注：{_fmt_duration(total)}")

    def showEvent(self, event) -> None:
        super().showEvent(event)
        self.refresh_records()
