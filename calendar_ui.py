# PC 상태 펫 — 📅 일정 (v17)
#   일정은 settings.json의 'events'에만 저장(인터넷으로 보내지 않음), 미리 알림은 'remind_min'(기본 10분 전)
#   일정 하나: {id, date 'YYYY-MM-DD', time 'HH:MM', text, repeat: none/daily/weekdays/weekly, pet: 'all' 또는 펫 칸 키}
from datetime import datetime, date, timedelta
from PySide6.QtCore import Qt, QDate, QTime, QTimer, QEvent
from PySide6.QtGui import QTextCharFormat, QFont, QColor, QGuiApplication
from PySide6.QtWidgets import (QWidget, QCalendarWidget, QListWidget, QListWidgetItem, QTimeEdit, QLineEdit,
                               QComboBox, QPushButton, QSpinBox, QHBoxLayout, QVBoxLayout, QLabel)

REPEAT = [('none', '한 번'), ('daily', '매일'), ('weekdays', '평일마다'), ('weekly', '매주')]
REPEAT_NAME = dict(REPEAT)
WD = '월화수목금토일'


def occurs(ev, day):
    try:
        d0 = date.fromisoformat(ev['date'])
    except Exception:
        return False
    if day < d0:
        return False
    r = ev.get('repeat', 'none')
    if r == 'daily':
        return True
    if r == 'weekdays':
        return day.weekday() < 5
    if r == 'weekly':
        return day.weekday() == d0.weekday()
    return day == d0


def day_events(events, day):
    return sorted((e for e in events if occurs(e, day)), key=lambda e: e['time'])


def at(day, ev):
    h, m = map(int, ev['time'].split(':'))
    return datetime(day.year, day.month, day.day, h, m)


def next_event(events, now):
    """지금 이후 가장 가까운 일정 (시각, 일정), 8일 안에 없으면 None"""
    for i in range(8):
        day = now.date() + timedelta(days=i)
        for e in day_events(events, day):
            t = at(day, e)
            if t > now:
                return t, e
    return None


def short(text, n=5):
    text = text.strip()
    return text if len(text) <= n else text[:n] + '…'


def for_pet(events, pet):
    """그 펫이 알려 줄 일정(모두에게 + 그 펫), pet이 None이면 전부"""
    return events if pet is None else [e for e in events if e.get('pet', 'all') in ('all', pet)]


def label_text(s, now=None, pet=None):
    """'일정' 맡은 펫 이름표 (펫 창 폭이 좁아 짧게)"""
    now = now or datetime.now()
    nx = next_event(for_pet(s.get('events', []), pet), now)
    if not nx:
        return '📅 일정 없음'
    t, e = nx
    mins = -int(-(t - now).total_seconds() // 60)
    if mins <= 60:
        return f'⏰ {mins}분 뒤 {short(e["text"])}'
    if t.date() == now.date():
        return f'⏰ {t:%H:%M} {short(e["text"])}'
    if t.date() == now.date() + timedelta(days=1):
        return f'📅 내일 {t:%H:%M}'
    return f'📅 {t.month}/{t.day} {t:%H:%M}'


def big_text(s, now=None, pet=None):
    """설정 창 카드에 크게"""
    now = now or datetime.now()
    nx = next_event(for_pet(s.get('events', []), pet), now)
    return f'{nx[0]:%H:%M}' if nx and nx[0].date() == now.date() else '없음'


def due(events, now, remind, fired):
    """지금 띄울 알림 목록 [('pre', 일정, 남은 분) / ('now', 일정, 0)] — fired에 넣어 한 번만"""
    out = []
    for e in day_events(events, now.date()):
        t = at(now.date(), e)
        key = (e['id'], now.date().isoformat())
        if remind > 0 and t - timedelta(minutes=remind) <= now < t and (key, 'pre') not in fired:
            fired.add((key, 'pre'))
            out.append(('pre', e, -int(-(t - now).total_seconds() // 60)))
        if t <= now < t + timedelta(minutes=2) and (key, 'now') not in fired:   # 켤 때 2분 넘게 지난 건 안 띄움
            fired.add((key, 'now'))
            out.append(('now', e, 0))
    return out


# ---------- 알림 창 ----------
class AlertPopup(QWidget):
    def __init__(self, ev, when, on_snooze, who='', char=None):
        super().__init__(None, Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        from settings_ui import QSS, lab, shadow, char_pix
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.setStyleSheet(QSS)
        box = QWidget(self); box.setObjectName('root')
        box.setStyleSheet('QWidget#root { background: #FFF9F2; border: 2px solid #FFC98A; border-radius: 18px; }')
        v = QVBoxLayout(box); v.setContentsMargins(22, 18, 22, 18); v.setSpacing(8)
        head = QHBoxLayout(); head.setSpacing(10)
        if char:                                             # 한 마리 일정: 그 펫 그림
            pic = QLabel(); pic.setPixmap(char_pix(char, 52)); head.addWidget(pic)
        hv = QVBoxLayout(); hv.setSpacing(2)
        hv.addWidget(lab(f'⏰ {when}  일정 시간이에요!', 'sec'))
        if who:
            hv.addWidget(lab(f'{"🐾 모두" if who == "모두" else who}가 알려요', 'hint'))
        head.addLayout(hv); head.addStretch(1)
        v.addLayout(head)
        t = lab(ev['text'], 'big'); t.setWordWrap(True); t.setMaximumWidth(360)
        v.addWidget(t)
        h = QHBoxLayout()
        b_sn = QPushButton('5분 뒤 다시'); b_sn.clicked.connect(lambda: (on_snooze(ev), self.close()))
        b_ok = QPushButton('확인'); b_ok.setObjectName('primary'); b_ok.clicked.connect(self.close)
        h.addStretch(1); h.addWidget(b_sn); h.addWidget(b_ok)
        v.addLayout(h)
        outer = QVBoxLayout(self); outer.setContentsMargins(12, 12, 12, 12); outer.addWidget(box)
        self.setAttribute(Qt.WA_TranslucentBackground)
        shadow(box)
        self.adjustSize()

    def show_center(self):
        a = QGuiApplication.primaryScreen().availableGeometry()
        self.move(a.center().x() - self.width() // 2, a.center().y() - self.height() // 2 - 60)
        self.show(); self.raise_(); self.activateWindow()


# ---------- 일정 창 ----------
class CalendarWindow(QWidget):
    def __init__(self, ctrl, save):
        super().__init__(None, Qt.Window)
        from settings_ui import QSS, lab
        self.ctrl, self.save = ctrl, save
        self.setWindowTitle('📅 PC 상태 펫 — 일정')
        self.setObjectName('root'); self.setStyleSheet(QSS)
        s = ctrl.s
        s.setdefault('events', []); s.setdefault('remind_min', 10)

        root = QVBoxLayout(self); root.setContentsMargins(22, 18, 22, 18); root.setSpacing(12)
        root.addWidget(lab('📅 일정', 'title'))
        root.addWidget(lab('시간이 되면 펫이 화면 가운데로 와서 알려 줘요. 일정은 이 컴퓨터에만 저장돼요.', 'hint'))

        # 누가 알려 줄까: 🐾 모두 / 펫마다 (고른 칸은 주황으로 꽉 채움)
        pick = QHBoxLayout(); pick.setSpacing(8)
        pick.addWidget(lab('누가 알려 줄까요?', 'sec'))
        self.pet_box = QHBoxLayout(); self.pet_box.setSpacing(6)
        pick.addLayout(self.pet_box); pick.addStretch(1)
        root.addLayout(pick)
        self.pet = 'all'
        self.pet_btns = []

        body = QHBoxLayout(); body.setSpacing(18)
        self.cal = QCalendarWidget(); self.cal.setGridVisible(False)
        self.cal.setVerticalHeaderFormat(QCalendarWidget.NoVerticalHeader)
        self.cal.setMinimumSize(340, 270)
        self.cal.setStyleSheet(
            "QCalendarWidget QWidget#qt_calendar_navigationbar { background: #FFD9AE; border-radius: 10px; }"
            "QCalendarWidget QToolButton { color: #3A2A1A; background: transparent; font-family: 'Gmarket Sans TTF Bold'; font-size: 14px; padding: 4px 8px; }"
            "QCalendarWidget QToolButton:hover { background: #FFE7C9; border-radius: 8px; }"
            "QCalendarWidget QAbstractItemView { selection-background-color: #FF9F43; selection-color: white; outline: 0; }")
        self.cal.selectionChanged.connect(self.show_day)
        self.cal.currentPageChanged.connect(lambda *_: self.mark_days())
        body.addWidget(self.cal)

        right = QVBoxLayout(); right.setSpacing(8)
        self.day_t = lab('', 'sec'); right.addWidget(self.day_t)
        self.lst = QListWidget(); self.lst.setMinimumWidth(320)
        self.lst.setStyleSheet("QListWidget { background: white; border: 1px solid #F0E2D0; border-radius: 10px; padding: 4px; font-size: 13px; }"
                               "QListWidget::item { padding: 6px; } QListWidget::item:selected { background: #FFE7C9; color: #3A2A1A; }")
        right.addWidget(self.lst, 1)
        b_del = QPushButton('🗑️ 고른 일정 지우기'); b_del.clicked.connect(self.delete)
        right.addWidget(b_del, 0, Qt.AlignRight)
        body.addLayout(right, 1)
        root.addLayout(body, 1)

        add = QHBoxLayout(); add.setSpacing(8)
        # 시간 칸: 숫자 4개만 치면 됨(1520 → 15:20), Enter → 내용 칸, 내용 칸 Enter → 저장
        self.tm = QLineEdit(); self.tm.setInputMask('99:99'); self.tm.setFixedWidth(72); self.tm.setAlignment(Qt.AlignCenter)
        self.tm.setText(f'{(datetime.now().hour + 1) % 24:02d}:00')
        self.txt = QLineEdit(); self.txt.setPlaceholderText('예: 부장님 업무보고'); self.txt.setMaxLength(60)
        self.txt.returnPressed.connect(self.add)
        self.tm.returnPressed.connect(self.time_done)
        self.tm.installEventFilter(self)                     # 시간 칸에 들어오면 맨 앞부터 덮어쓰기
        self.rep = QComboBox()
        for k, n in REPEAT:
            self.rep.addItem(n, k)
        b_add = QPushButton('➕ 추가'); b_add.setObjectName('primary'); b_add.clicked.connect(self.add)
        add.addWidget(lab('시간')); add.addWidget(self.tm); add.addWidget(self.txt, 1); add.addWidget(self.rep); add.addWidget(b_add)
        root.addLayout(add)

        rm = QHBoxLayout()
        rm.addWidget(lab('미리 알림'))
        self.rm = QSpinBox(); self.rm.setRange(0, 120); self.rm.setValue(int(s['remind_min'])); self.rm.setFixedWidth(64)
        self.rm.setAlignment(Qt.AlignCenter); self.rm.setButtonSymbols(QSpinBox.NoButtons)
        self.rm.valueChanged.connect(self.set_remind)
        rm.addWidget(self.rm); rm.addWidget(lab('분 전에 펫이 말풍선으로 먼저 알려 줘요 (0이면 안 알림)', 'hint')); rm.addStretch(1)
        root.addLayout(rm)
        self.build_pets(); self.show_day(); self.mark_days()

    def eventFilter(self, obj, e):
        if obj is self.tm and e.type() == QEvent.FocusIn:
            QTimer.singleShot(0, lambda: self.tm.setCursorPosition(0))
        return super().eventFilter(obj, e)

    def time_value(self):
        try:
            h, m = map(int, self.tm.text().split(':'))
        except ValueError:
            return None
        return f'{h:02d}:{m:02d}' if 0 <= h < 24 and 0 <= m < 60 else None

    def time_done(self):
        if self.time_value():
            self.txt.setFocus(); self.txt.selectAll()
        else:
            self.tm.setStyleSheet('border: 2px solid #E0603A;'); self.tm.setCursorPosition(0)

    def build_pets(self):
        from settings_ui import char_pix
        from PySide6.QtGui import QIcon
        from PySide6.QtCore import QSize
        for b in self.pet_btns:
            b.setParent(None); b.deleteLater()
        self.pet_btns = []
        keys = [d.kind for d in self.ctrl.dogs]
        if self.pet not in keys:
            self.pet = 'all'
        for key, text, char in [('all', '🐾 모두', None)] + [(d.kind, d.title, d.char) for d in self.ctrl.dogs]:
            b = QPushButton(text); b.setCheckable(True); b.setChecked(key == self.pet)
            b.setCursor(Qt.PointingHandCursor)
            if char:
                b.setIcon(QIcon(char_pix(char, 26))); b.setIconSize(QSize(26, 26))
            b.setStyleSheet("QPushButton { padding: 5px 12px; border-radius: 14px; border: 2px solid #F0E2D0; background: white; }"
                            "QPushButton:checked { background: #FF9F43; color: white; border: 2px solid #FF9F43; font-family: 'Gmarket Sans TTF Bold'; }")
            b.clicked.connect(lambda _=False, k=key: self.set_pet(k))
            self.pet_box.addWidget(b); self.pet_btns.append(b)

    def set_pet(self, key):
        self.pet = key
        for b, k in zip(self.pet_btns, ['all'] + [d.kind for d in self.ctrl.dogs]):
            b.setChecked(k == key)

    def pet_name(self, key):
        d = next((d for d in self.ctrl.dogs if d.kind == key), None)
        return d.title if d else '모두'

    def sel_date(self):
        return self.cal.selectedDate().toPython()

    def show_day(self):
        day = self.sel_date()
        self.day_t.setText(f'{day.month}월 {day.day}일 ({WD[day.weekday()]})' + (' · 오늘' if day == date.today() else ''))
        self.lst.clear()
        evs = day_events(self.ctrl.s['events'], day)
        if not evs:
            it = QListWidgetItem('일정이 없어요. 아래에서 추가해 보세요.'); it.setFlags(Qt.NoItemFlags); self.lst.addItem(it)
        for e in evs:
            rep = '' if e.get('repeat', 'none') == 'none' else f'  🔁 {REPEAT_NAME[e["repeat"]]}'
            who = '🐾 모두' if e.get('pet', 'all') == 'all' else f'🐕 {self.pet_name(e["pet"])}'
            it = QListWidgetItem(f'⏰ {e["time"]}  {e["text"]}{rep}   → {who}'); it.setData(Qt.UserRole, e['id'])
            self.lst.addItem(it)

    def mark_days(self):
        y, m = self.cal.yearShown(), self.cal.monthShown()
        bold = QTextCharFormat(); bold.setFontWeight(QFont.Bold); bold.setBackground(QColor('#FFE7C9'))
        self.cal.setDateTextFormat(QDate(), QTextCharFormat())          # 전부 지우고 다시
        d = date(y, m, 1)
        while d.month == m:
            if day_events(self.ctrl.s['events'], d):
                self.cal.setDateTextFormat(QDate(d.year, d.month, d.day), bold)
            d += timedelta(days=1)

    def add(self):
        text = self.txt.text().strip()
        tv = self.time_value()
        if not tv:
            self.time_done(); self.tm.setFocus(); return
        self.tm.setStyleSheet('')
        if not text:
            self.txt.setFocus(); return
        ev = {'id': f'{datetime.now():%Y%m%d%H%M%S%f}', 'date': self.sel_date().isoformat(),
              'time': tv, 'text': text, 'repeat': self.rep.currentData(), 'pet': self.pet}
        self.ctrl.s['events'].append(ev)
        self.save(); self.txt.clear(); self.show_day(); self.mark_days()
        self.tm.setFocus()                                    # 바로 다음 일정 시간 입력

    def delete(self):
        it = self.lst.currentItem()
        eid = it.data(Qt.UserRole) if it else None
        if not eid:
            return
        self.ctrl.s['events'] = [e for e in self.ctrl.s['events'] if e['id'] != eid]
        self.save(); self.show_day(); self.mark_days()

    def set_remind(self, v):
        self.ctrl.s['remind_min'] = v
        self.save()

    def show_center(self):
        self.build_pets()                                        # 펫을 늘리고 줄였을 수 있어서 열 때마다
        self.cal.setSelectedDate(QDate.currentDate()); self.show_day(); self.mark_days()
        self.adjustSize()
        a = QGuiApplication.primaryScreen().availableGeometry()
        self.move(a.center().x() - self.width() // 2, a.y() + max(0, (a.height() - self.height() - 32) // 2))
        self.show(); self.raise_(); self.activateWindow()
        self.tm.setFocus()                                        # 열자마자 시간부터 칠 수 있게


if __name__ == '__main__':          # 자체 점검
    evs = [{'id': '1', 'date': '2026-12-18', 'time': '15:20', 'text': '부장 업무보고', 'repeat': 'none'},
           {'id': '2', 'date': '2026-12-14', 'time': '09:00', 'text': '주간회의', 'repeat': 'weekly'},
           {'id': '3', 'date': '2026-12-01', 'time': '12:00', 'text': '점심', 'repeat': 'weekdays'}]
    fri = date(2026, 12, 18)
    assert [e['id'] for e in day_events(evs, fri)] == ['3', '1']
    assert [e['id'] for e in day_events(evs, date(2026, 12, 21))] == ['2', '3']     # 월요일
    assert day_events(evs, date(2026, 12, 19)) == []                                # 토요일
    now = datetime(2026, 12, 18, 15, 5)
    fired = set()
    assert due(evs, now, 10, fired) == []
    assert due(evs, datetime(2026, 12, 18, 15, 11), 10, fired) == [('pre', evs[0], 9)]
    assert due(evs, datetime(2026, 12, 18, 15, 12), 10, fired) == []                # 한 번만
    assert due(evs, datetime(2026, 12, 18, 15, 20, 30), 10, fired) == [('now', evs[0], 0)]
    assert due(evs, datetime(2026, 12, 18, 15, 25), 10, set()) == []                 # 2분 넘게 지난 건 안 띄움
    assert due(evs, datetime(2026, 12, 18, 15, 11), 0, set()) == []                  # 미리 알림 끔
    s = {'events': evs}
    assert label_text(s, now) == '⏰ 15분 뒤 부장 업무…', label_text(s, now)
    assert label_text(s, datetime(2026, 12, 18, 13, 0)) == '⏰ 15:20 부장 업무…'
    assert label_text(s, datetime(2026, 12, 18, 16, 0)) == '📅 12/21 09:00'       # 금요일 오후 → 월요일
    assert label_text(s, datetime(2026, 12, 20, 16, 0)) == '📅 내일 09:00'
    assert label_text({'events': []}) == '📅 일정 없음'
    evs2 = [dict(evs[0], pet='pome'), dict(evs[1], pet='all')]
    assert [e['id'] for e in for_pet(evs2, 'shiba')] == ['2'] and len(for_pet(evs2, 'pome')) == 2
    assert label_text({'events': evs2}, now, pet='shiba') == '📅 12/21 09:00'
    print('ok')
