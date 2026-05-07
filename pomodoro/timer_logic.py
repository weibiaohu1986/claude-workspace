from enum import Enum

from PyQt6.QtCore import QObject, QTimer, pyqtSignal


class TimerState(Enum):
    IDLE = "idle"
    RUNNING = "running"
    PAUSED = "paused"


class TimerMode(Enum):
    WORK = "work"
    SHORT_BREAK = "short_break"
    LONG_BREAK = "long_break"


class PomodoroTimer(QObject):
    tick = pyqtSignal(int)
    state_changed = pyqtSignal(object)
    mode_changed = pyqtSignal(object)
    completed = pyqtSignal(object)

    def __init__(self, config: dict, parent=None):
        super().__init__(parent)
        self.config = config
        self.state = TimerState.IDLE
        self.mode = TimerMode.WORK
        self.completed_pomodoros = 0
        self._remaining = self._duration_for(self.mode) * 60
        self._timer = QTimer(self)
        self._timer.setInterval(1000)
        self._timer.timeout.connect(self._on_tick)

    def _duration_for(self, mode: TimerMode) -> int:
        if mode == TimerMode.WORK:
            return int(self.config.get("work_duration", 25))
        if mode == TimerMode.SHORT_BREAK:
            return int(self.config.get("short_break_duration", 5))
        if mode == TimerMode.LONG_BREAK:
            return int(self.config.get("long_break_duration", 15))
        return 25

    def total_seconds(self) -> int:
        return self._duration_for(self.mode) * 60

    def remaining_seconds(self) -> int:
        return self._remaining

    def _on_tick(self):
        if self._remaining > 0:
            self._remaining -= 1
            self.tick.emit(self._remaining)
        if self._remaining <= 0:
            self._on_completed()

    def _on_completed(self):
        self._timer.stop()
        finished_mode = self.mode
        if finished_mode == TimerMode.WORK:
            self.completed_pomodoros += 1
        self.state = TimerState.IDLE
        self.state_changed.emit(self.state)
        self.completed.emit(finished_mode)
        self._move_to_next_mode(finished_mode)
        auto_start = (
            (finished_mode == TimerMode.WORK and self.config.get("auto_start_breaks", True))
            or (finished_mode != TimerMode.WORK and self.config.get("auto_start_work", False))
        )
        if auto_start:
            self.start()

    def _move_to_next_mode(self, finished_mode: TimerMode):
        if finished_mode == TimerMode.WORK:
            long_break_after = max(1, int(self.config.get("long_break_after", 4)))
            if self.completed_pomodoros > 0 and self.completed_pomodoros % long_break_after == 0:
                next_mode = TimerMode.LONG_BREAK
            else:
                next_mode = TimerMode.SHORT_BREAK
        else:
            next_mode = TimerMode.WORK
        self.set_mode(next_mode)

    def set_mode(self, mode: TimerMode):
        self._timer.stop()
        self.mode = mode
        self._remaining = self._duration_for(mode) * 60
        self.state = TimerState.IDLE
        self.state_changed.emit(self.state)
        self.mode_changed.emit(self.mode)
        self.tick.emit(self._remaining)

    def start(self):
        if self.state == TimerState.RUNNING:
            return
        if self._remaining <= 0:
            self._remaining = self._duration_for(self.mode) * 60
            self.tick.emit(self._remaining)
        self._timer.start()
        self.state = TimerState.RUNNING
        self.state_changed.emit(self.state)

    def pause(self):
        if self.state != TimerState.RUNNING:
            return
        self._timer.stop()
        self.state = TimerState.PAUSED
        self.state_changed.emit(self.state)

    def reset(self):
        self._timer.stop()
        self._remaining = self._duration_for(self.mode) * 60
        self.state = TimerState.IDLE
        self.state_changed.emit(self.state)
        self.tick.emit(self._remaining)

    def skip(self):
        self._on_completed()

    def update_config(self, config: dict):
        self.config = config
        if self.state == TimerState.IDLE:
            self._remaining = self._duration_for(self.mode) * 60
            self.tick.emit(self._remaining)
