# PC 상태 펫 — 설정 창 (한 화면: 위 펫 카드 3장 + 아래 공통 설정)
from PySide6.QtCore import Qt, QTimer, QPointF, QRectF
from PySide6.QtGui import (QFont, QColor, QPainter, QLinearGradient, QPainterPath, QGuiApplication, QBrush,
                           QPixmap, QIcon, QFontDatabase)
from PySide6.QtCore import QSize
from PySide6.QtWidgets import (QWidget, QLabel, QLineEdit, QComboBox, QSlider, QCheckBox, QPushButton, QScrollArea,
                               QHBoxLayout, QVBoxLayout, QGridLayout, QButtonGroup, QSpinBox, QFrame,
                               QGraphicsDropShadowEffect)

import os, sys
import psutil

# 숫자 설명 한 곳 (설정 카드·사용법·둘러보기·펫에 마우스 올리기에서 같이 씀)
# 이름, 비유, 한 줄 설명, 쉬운 긴 설명
METRIC_INFO = {
    'cpu': ('🧠 CPU', '컴퓨터 두뇌', '컴퓨터 두뇌가 일하는 정도',
            '컴퓨터 두뇌가 얼마나 열심히 계산하는지예요. 게임·영상 편집·프로그램 여러 개를 돌리면 바빠져요.'),
    'mem': ('💾 메모리', '작업 책상', '작업 책상이 찬 정도',
            '프로그램을 펼쳐 두는 책상이 얼마나 찼는지예요. 창·탭을 많이 열수록 차고, 꽉 차면 느려져요.'),
    'bat': ('🔋 배터리', '남은 힘', '노트북 배터리 남은 양',
            '노트북 배터리가 얼마나 남았는지예요. 데스크톱에는 배터리가 없어요.'),
    'disk': ('💽 디스크', '책장', '책장에서 파일 읽고 쓰기',
             '파일이 든 책장에서 책을 꺼내고 꽂는 속도예요(남은 용량 아님). 프로그램을 켤 때·파일 복사·업데이트 때 바빠져요.'),
    'net': ('📶 인터넷', '택배', '인터넷 택배 주고받기',
            '인터넷으로 주고받는 택배 양이에요. 유튜브·넷플릭스를 보거나 파일을 받으면 바빠져요.'),
    'cal': ('📅 일정', '비서', '다음 일정까지 남은 시간',
            '📅 일정 창(펫 오른쪽 클릭)에 적어 둔 다음 일정을 이름표에 보여 줘요. 미리 알림(기본 10분 전)과 시간이 되면 화면 가운데로 와서 알려 줘요.'),
}


def apply_pc_type(s, t):
    # 노트북/데스크톱 고르기: 데스크톱이면 배터리 맡던 펫은 인터넷으로, 노트북이면 되돌림
    s['pc_type'] = t
    for d in s['dogs'].values():
        if t == 'desktop' and d['metric'] == 'bat':
            d['metric'] = 'net'; d['was_bat'] = True
        elif t == 'laptop' and d.pop('was_bat', False) and d['metric'] == 'net':
            d['metric'] = 'bat'
    s['alerts']['bat']['on'] = t == 'laptop'


def has_battery():
    try:
        return psutil.sensors_battery() is not None
    except Exception:
        return False
UI = os.path.join(getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__))), 'ui').replace('\\', '/')
SPRITES = os.path.join(os.path.dirname(UI), 'sprites')
FONTS = os.path.join(os.path.dirname(UI), 'fonts')
FONT_M = 'Gmarket Sans TTF Medium'
FONT_B = 'Gmarket Sans TTF Bold'
CARD_COLORS = {'shiba': ('#FFE7C2', '#FFC98A'), 'pome': ('#FFE2D2', '#FFB894'), 'samo': ('#EAF4FF', '#C9E2FF'),
               'cat': ('#FFEBD0', '#FFCB8E'), 'bunny': ('#FFE8F0', '#FFC4DA'), 'hammy': ('#F6E9DA', '#E4C7A4'),
               'peng': ('#EAF0F6', '#C6D3E2'), 'panda': ('#F0F4EC', '#CFE0C4'), 'duck': ('#FFF6CC', '#FFE27A')}

QSS = f"""
QWidget#root {{ background: #FFF9F2; }}
QLabel {{ font-family: '{FONT_M}'; color: #4A3B2C; font-size: 13px; }}
QLabel[class="title"] {{ font-family: '{FONT_B}'; font-size: 22px; color: #3A2A1A; }}
QLabel[class="sec"] {{ font-family: '{FONT_B}'; font-size: 15px; color: #3A2A1A; }}
QLabel[class="big"] {{ font-family: '{FONT_B}'; font-size: 20px; color: #3A2A1A; }}
QLabel[class="hint"] {{ color: #9A8670; font-size: 12px; }}
QLineEdit, QComboBox, QSpinBox {{ font-family: '{FONT_M}'; font-size: 13px; padding: 5px 8px;
  border: 1px solid #E5D3BD; border-radius: 9px; background: white; color: #3A2A1A; }}
QComboBox::drop-down {{ border: none; width: 22px; }}
QComboBox QAbstractItemView {{ font-family: '{FONT_M}'; background: white; selection-background-color: #FFD9A8; color: #3A2A1A; }}
QCheckBox {{ font-family: '{FONT_M}'; font-size: 13px; color: #4A3B2C; spacing: 8px; }}
QCheckBox::indicator {{ width: 40px; height: 22px; image: url({UI}/toggle_off.svg); }}
QCheckBox::indicator:checked {{ image: url({UI}/toggle_on.svg); }}
QSlider::groove:horizontal {{ height: 6px; background: #EADCCB; border-radius: 3px; }}
QSlider::sub-page:horizontal {{ background: #FFB35C; border-radius: 3px; }}
QSlider::handle:horizontal {{ width: 18px; height: 18px; margin: -7px 0; border-radius: 9px;
  background: white; border: 2px solid #FF9F43; }}
QPushButton {{ font-family: '{FONT_M}'; font-size: 13px; padding: 7px 14px; border-radius: 10px;
  border: 1px solid #E5D3BD; background: white; color: #4A3B2C; }}
QPushButton:hover {{ background: #FFF1E0; }}
QPushButton:checked {{ background: #FF9F43; color: white; border: 1px solid #FF9F43; }}
QPushButton#primary {{ background: #FF9F43; color: white; border: none; font-family: '{FONT_B}'; }}
QPushButton#primary:hover {{ background: #FF8C1A; }}
QFrame#panel {{ background: white; border-radius: 16px; border: 1px solid #F0E2D0; }}
"""


def load_fonts():
    # 글꼴을 프로그램 안에서 불러옴(받는 사람 PC에 Gmarket Sans가 없어도 똑같이 보이게)
    if os.path.isdir(FONTS):
        for f in os.listdir(FONTS):
            if f.lower().endswith('.ttf'):
                QFontDatabase.addApplicationFont(os.path.join(FONTS, f))


_PIX = {}


def char_pix(key, px):
    # 캐릭터 고르기 칸에 쓰는 앉은 그림(08.png)
    if (key, px) not in _PIX:
        pm = QPixmap(os.path.join(SPRITES, key, '08.png'))
        pm = pm.scaled(px * 2, px * 2, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        pm.setDevicePixelRatio(2)
        _PIX[(key, px)] = pm
    return _PIX[(key, px)]


class CharGrid(QWidget):
    """캐릭터 그림 칸을 늘어놓고 누르면 고르는 판 (설정 카드·펫 오른쪽 클릭·둘러보기에서 같이 씀)"""
    def __init__(self, char_list, kind_names, on_pick, cols=5, icon=30):
        super().__init__()
        self.on_pick = on_pick
        self.setStyleSheet(
            "QPushButton#chr { padding: 2px; border-radius: 10px; background: rgba(255,255,255,150);"
            " border: 2px solid transparent; }"
            "QPushButton#chr:hover { background: white; border: 2px solid #FFD2A0; }"
            "QPushButton#chr:checked { background: #FF9F43; border: 3px solid #D9700F; }")     # 고른 칸은 주황으로 꽉
        g = QGridLayout(self); g.setContentsMargins(0, 0, 0, 0); g.setSpacing(4)
        self.grp = QButtonGroup(self); self.grp.setExclusive(True)
        self.btns = {}
        for i, key in enumerate(char_list):
            b = QPushButton(); b.setObjectName('chr'); b.setCheckable(True)
            b.setIcon(QIcon(char_pix(key, icon))); b.setIconSize(QSize(icon, icon))
            b.setFixedSize(icon + 8, icon + 8); b.setToolTip(kind_names[key]); b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda _=False, k=key: self.on_pick(k))
            self.grp.addButton(b); self.btns[key] = b
            g.addWidget(b, i // cols, i % cols)

    def set_current(self, key):
        if key in self.btns:
            self.btns[key].setChecked(True)


def lab(text, cls=None):
    l = QLabel(text)
    if cls:
        l.setProperty('class', cls)
    return l


def shadow(w, blur=24, dy=6, alpha=50):
    e = QGraphicsDropShadowEffect(w)
    e.setBlurRadius(blur); e.setOffset(0, dy); e.setColor(QColor(120, 80, 30, alpha))
    w.setGraphicsEffect(e)


class Preview(QWidget):
    """카드 안에서 움직이는 펫 미리보기"""
    def __init__(self, dog):
        super().__init__()
        self.dog = dog
        self.setFixedSize(130, 74)

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        d = self.dog
        f = d.frame()
        dpr = self.devicePixelRatioF()
        pm = d.pixmap(62, dpr, frame=f, direction=1)
        w, h = pm.width() / dpr, pm.height() / dpr
        p.setBrush(QColor(0, 0, 0, 25)); p.setPen(Qt.NoPen)
        p.drawEllipse(QRectF(self.width() / 2 - 40, self.height() - 12, 80, 10))
        p.drawPixmap(QPointF((self.width() - w) / 2, self.height() - 7 - h), pm)
        p.end()


class Card(QFrame):
    def __init__(self, ui, dog, kind_names, metrics, char_list):
        super().__init__()
        self.ui, self.dog, self.kind_names = ui, dog, kind_names
        self.c1, self.c2 = CARD_COLORS.get(dog.char, CARD_COLORS['shiba'])
        kind_name = kind_names[dog.char]
        self.setFixedWidth(244)
        v = QVBoxLayout(self); v.setContentsMargins(20, 10, 20, 12); v.setSpacing(8)
        top = QHBoxLayout()
        self.title = lab(kind_name, 'sec')
        self.show_cb = QCheckBox('보이기')
        self.rm = QPushButton('✕'); self.rm.setFixedSize(26, 26); self.rm.setToolTip('이 펫 빼기')
        self.rm.setStyleSheet('QPushButton { padding: 0; border-radius: 13px; font-size: 12px; background: rgba(255,255,255,170); }'
                              'QPushButton:hover { background: #FFDCC8; color: #B23A00; }')
        self.rm.clicked.connect(lambda: self.ui.remove_card(self))
        top.addWidget(self.title); top.addStretch(1); top.addWidget(self.show_cb); top.addWidget(self.rm)
        v.addLayout(top)
        row = QHBoxLayout()
        self.pv = Preview(dog)
        row.addWidget(self.pv)
        col = QVBoxLayout(); col.setSpacing(0)
        col.addStretch(1)
        self.big = lab('', 'big'); self.big.setAlignment(Qt.AlignRight)
        self.small = lab('', 'hint'); self.small.setAlignment(Qt.AlignRight)
        col.addWidget(self.big); col.addWidget(self.small)
        row.addLayout(col)
        v.addLayout(row)
        self.char_g = CharGrid(char_list, kind_names, self.char_changed, cols=5, icon=30)
        v.addWidget(self.char_g)
        g = QGridLayout(); g.setHorizontalSpacing(8); g.setVerticalSpacing(5)
        g.addWidget(lab('이름'), 1, 0)
        self.name_e = QLineEdit(); self.name_e.setPlaceholderText('예: 콩이'); self.name_e.setMaxLength(8)
        g.addWidget(self.name_e, 1, 1)
        g.addWidget(lab('맡을 숫자'), 2, 0)
        self.metric_c = QComboBox()
        bat_ok = has_battery()
        for i, (key, nm) in enumerate(metrics):
            info = METRIC_INFO[key]
            self.metric_c.addItem(nm if key != 'bat' or bat_ok else '배터리 (이 PC엔 없음)', key)
            self.metric_c.setItemData(i, info[3], Qt.ToolTipRole)
            if key == 'bat' and not bat_ok:
                self.metric_c.model().item(i).setEnabled(False)
        g.addWidget(self.metric_c, 2, 1)
        self.metric_h = lab('', 'hint')
        g.addWidget(self.metric_h, 3, 0, 1, 2)
        g.addWidget(lab('크기'), 4, 0)
        sz = QHBoxLayout()
        self.size_s = QSlider(Qt.Horizontal); self.size_s.setRange(30, 150)
        self.size_l = lab('60'); self.size_l.setFixedWidth(28)
        sz.addWidget(self.size_s); sz.addWidget(self.size_l)
        g.addLayout(sz, 4, 1)
        v.addLayout(g)
        self.load()
        self.show_cb.toggled.connect(self.changed)
        self.name_e.textChanged.connect(self.changed)
        self.metric_c.currentIndexChanged.connect(self.changed)
        self.size_s.valueChanged.connect(self.changed)

    def load(self):
        c = self.dog.cfg
        for w in (self.show_cb, self.name_e, self.metric_c, self.size_s):
            w.blockSignals(True)
        self.char_g.set_current(self.dog.char)
        self.show_cb.setChecked(c['show'])
        self.name_e.setText(c.get('name', ''))
        self.metric_c.setCurrentIndex(max(0, self.metric_c.findData(c['metric'])))
        self.size_s.setValue(int(c['size'])); self.size_l.setText(str(int(c['size'])))
        for w in (self.show_cb, self.name_e, self.metric_c, self.size_s):
            w.blockSignals(False)
        self.show_metric_hint()

    def show_metric_hint(self):
        info = METRIC_INFO[self.dog.cfg['metric']]
        self.metric_h.setText(f'💡 {info[0].split()[1]} = {info[2]}')
        self.metric_h.setToolTip(info[3]); self.metric_c.setToolTip(info[3])

    def changed(self, *_):
        c = self.dog.cfg
        c['show'] = self.show_cb.isChecked()
        c['name'] = self.name_e.text().strip()
        old_metric = c['metric']
        c['metric'] = self.metric_c.currentData()
        self.show_metric_hint()
        size_changed = int(c['size']) != self.size_s.value()
        c['size'] = self.size_s.value(); self.size_l.setText(str(self.size_s.value()))
        if c['metric'] != old_metric:
            self.dog.think = 0
        self.ui.apply(size_changed)

    def char_changed(self, ch):
        self.dog.cfg['char'] = ch
        self.dog.load_char(ch)
        self.sync_char()
        self.dog.bubble, self.dog.bubble_t = '짠! 바뀌었어요', 2.5      # 화면의 펫이 바로 알려 줌
        self.ui.apply(True)

    def mousePressEvent(self, e):
        # 카드를 누르면 화면에서 그 펫이 '나 여기!' (어느 펫 카드인지 알 수 있게)
        self.dog.bubble, self.dog.bubble_t = '나 여기!', 2.0
        super().mousePressEvent(e)

    def sync_char(self):
        # 펫 오른쪽 클릭·둘러보기에서 바꿨을 때도 카드 모양을 맞춤
        ch = self.dog.char
        self.char_g.set_current(ch)
        self.title.setText(self.kind_names[ch])
        self.c1, self.c2 = CARD_COLORS.get(ch, CARD_COLORS['shiba'])
        self.update()

    def refresh(self, stats):
        m = self.dog.cfg['metric']
        if m == 'cal':
            import calendar_ui
            self.big.setText(calendar_ui.big_text(self.dog.ctrl.s, pet=self.dog.kind))
        else:
            self.big.setText(stats.big(m))
        names = {'cpu': 'CPU', 'mem': '메모리', 'bat': '배터리', 'disk': '디스크', 'net': '인터넷', 'cal': '일정'}
        pose = {'walk': '걷는 중', 'run': '뛰는 중', 'sit': '앉아 있음', 'lie': '엎드림', 'sleep': '자는 중',
                'stretch': '기지개', 'dizzy': '어지러움', 'shake': '털기', 'hero': '멋진 착지!'}
        state = {'held': '잡혀 있음', 'fly': '날아가는 중', 'wall': '벽 타는 중', 'ceil': '천장 매달림'}.get(self.dog.mode, pose.get(self.dog.pose, ''))
        self.small.setText(f'{names[m]} · {state}')
        self.pv.update()

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect()).adjusted(4, 2, -4, -8)
        for i in range(6, 0, -1):                      # 아래로 번지는 부드러운 그림자
            sp = QPainterPath(); sp.addRoundedRect(r.adjusted(-i * 0.6, i, i * 0.6, i * 0.9), 18 + i, 18 + i)
            p.fillPath(sp, QBrush(QColor(140, 90, 30, 7)))
        g = QLinearGradient(r.topLeft(), r.bottomRight())
        g.setColorAt(0, QColor(self.c1)); g.setColorAt(1, QColor(self.c2))
        path = QPainterPath(); path.addRoundedRect(r, 18, 18)
        p.fillPath(path, QBrush(g))
        hl = QLinearGradient(r.topLeft(), QPointF(r.left(), r.top() + r.height() * 0.45))
        hl.setColorAt(0, QColor(255, 255, 255, 120)); hl.setColorAt(1, QColor(255, 255, 255, 0))
        p.fillPath(path, QBrush(hl))
        p.setPen(QColor(255, 255, 255, 200)); p.drawPath(path)
        p.end()

def segmented(options, current, on_change):
    box = QHBoxLayout(); box.setSpacing(6)
    grp = QButtonGroup(box)
    grp.setExclusive(True)
    for key, text in options:
        b = QPushButton(text); b.setCheckable(True); b.setChecked(key == current)
        b.clicked.connect(lambda _=False, k=key: on_change(k))
        grp.addButton(b); box.addWidget(b)
    box.addStretch(1)
    box._grp = grp
    return box


class SettingsWindow(QWidget):
    def __init__(self, ctrl, save, set_autostart, kind_names, metrics, char_list, open_help=None):
        super().__init__(None, Qt.Window)
        self.ctrl, self.save, self.set_autostart = ctrl, save, set_autostart
        s = ctrl.s
        self.setObjectName('root')
        self.setWindowTitle('PC 상태 펫 설정')
        self.setStyleSheet(QSS)
        from PySide6.QtGui import QIcon
        import os
        self.setWindowIcon(QIcon(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'icon.ico')))
        root = QVBoxLayout(self); root.setContentsMargins(24, 16, 24, 16); root.setSpacing(10)

        head = QHBoxLayout()
        hv = QVBoxLayout(); hv.setSpacing(2)
        hv.addWidget(lab('🐾 PC 상태 펫', 'title'))
        hv.addWidget(lab('펫마다 그림을 눌러 캐릭터를 고르고, 맡을 숫자·크기·이름을 정해 주세요. 바꾸면 바로 적용돼요.', 'hint'))
        head.addLayout(hv); head.addStretch(1)
        root.addLayout(head)

        # 펫 카드(3장까지 한눈에, 더 늘리면 옆으로 밀어 보기) + 맨 끝 ➕ 펫 추가
        self.card_args = (kind_names, metrics, char_list)
        self.cards = [Card(self, d, kind_names, metrics, char_list) for d in ctrl.dogs]
        holder = QWidget(); holder.setStyleSheet('background: transparent;')
        self.cards_l = QHBoxLayout(holder); self.cards_l.setContentsMargins(0, 0, 0, 0); self.cards_l.setSpacing(16)
        for c in self.cards:
            self.cards_l.addWidget(c)
        self.add_b = QPushButton('➕\n펫 추가'); self.add_b.setFixedWidth(120); self.add_b.setCursor(Qt.PointingHandCursor)
        self.add_b.setStyleSheet(f"QPushButton {{ font-family: '{FONT_B}'; font-size: 15px; color: #B0683A; border: 2px dashed #F0C89A;"
                                 " border-radius: 18px; background: rgba(255,255,255,120); }"
                                 "QPushButton:hover { background: #FFF1E0; border-color: #FF9F43; }"
                                 "QPushButton:disabled { color: #C9B8A6; border-color: #E8DCCD; }")
        self.add_b.clicked.connect(self.add_card)
        self.cards_l.addWidget(self.add_b); self.cards_l.addStretch(1)
        self.scroll = QScrollArea(); self.scroll.setWidget(holder); self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.NoFrame)
        self.scroll.setStyleSheet('QScrollArea { background: transparent; }'
                                  'QScrollBar:horizontal { height: 10px; background: #F3E6D6; border-radius: 5px; margin: 0 40px; }'
                                  'QScrollBar::handle:horizontal { background: #FFB35C; border-radius: 5px; min-width: 60px; }'
                                  'QScrollBar::add-line, QScrollBar::sub-line { width: 0; }')
        self.scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.scroll.setFixedWidth(3 * 244 + 3 * 16 + 120 + 4)
        root.addWidget(self.scroll)
        self.fit_cards()

        panel = QFrame(); panel.setObjectName('panel'); shadow(panel, 20, 4, 30)
        pg = QGridLayout(panel); pg.setContentsMargins(20, 16, 20, 18); pg.setHorizontalSpacing(28); pg.setVerticalSpacing(10)

        # 왼쪽: 움직임·모양
        left = QVBoxLayout(); left.setSpacing(9)
        left.addWidget(lab('움직임과 모양', 'sec'))
        rowa = QHBoxLayout(); rowa.addWidget(lab('전체 크기'))
        self.all_size = QSlider(Qt.Horizontal); self.all_size.setRange(30, 150)
        self.all_size.setValue(int(sum(d.cfg['size'] for d in ctrl.dogs) / len(ctrl.dogs)))
        self.all_size_l = lab(str(self.all_size.value())); self.all_size_l.setFixedWidth(28)
        self.all_size.valueChanged.connect(self.set_all_size)
        rowa.addWidget(self.all_size, 1); rowa.addWidget(self.all_size_l)
        left.addLayout(rowa)
        left.addWidget(lab('활발함'))
        left.addLayout(segmented([('calm', '😴 느긋'), ('normal', '🐕 보통'), ('lively', '⚡ 활발')],
                                 s.get('activity', 'normal'), lambda k: self.set_key('activity', k)))
        left.addWidget(lab('벽·천장 타기'))
        left.addLayout(segmented([('off', '안 타기'), ('wall', '🧗 벽만'), ('all', '🙌 벽+천장')],
                                 s.get('climb', 'all'), lambda k: self.set_key('climb', k)))
        left.addWidget(lab('이름표'))
        left.addLayout(segmented([('always', '항상'), ('hover', '마우스 올릴 때만'), ('hidden', '숨김')],
                                 s.get('label', 'always'), lambda k: self.set_key('label', k)))
        left.addStretch(1)
        pg.addLayout(left, 0, 0)

        # 가운데: 켜고 끄기
        mid = QVBoxLayout(); mid.setSpacing(9)
        mid.addWidget(lab('켜고 끄기', 'sec'))
        for key, text in [('cross_monitor', '모니터 넘나들기'), ('perch', '창 위에 걸터앉기'),
                          ('hide_fullscreen', '전체화면일 때 숨기기'), ('autostart', '컴퓨터 켤 때 자동 실행'),
                          ('trick', '떨어질 때 묘기 (낙하산·슈퍼맨·공중제비)')]:
            cb = QCheckBox(text); cb.setChecked(bool(s.get(key, True)))
            cb.toggled.connect(lambda on, k=key: self.set_key(k, on))
            mid.addWidget(cb)
        mid.addWidget(lab('묘기는 어디서'))
        mid.addLayout(segmented([('ceil', '🙌 천장에서만'), ('both', '🧗 벽에서도')],
                                s.get('trick_from', 'ceil'), lambda k: self.set_key('trick_from', k)))
        mid.addStretch(1)
        pg.addLayout(mid, 0, 1)

        # 오른쪽: 경고 알림
        right = QVBoxLayout(); right.setSpacing(9)
        right.addWidget(lab('경고 알림 (펫 말풍선)', 'sec'))
        A = s['alerts']
        self.alert_cb = {}
        for key, text, suffix in [('cpu', 'CPU가', '% 넘으면'), ('mem', '메모리가', '% 넘으면'), ('bat', '배터리가', '% 아래면')]:
            r = QHBoxLayout()
            cb = QCheckBox(text); cb.setChecked(A[key]['on'])
            self.alert_cb[key] = cb
            sp = QSpinBox(); sp.setRange(5, 99); sp.setValue(int(A[key]['value'])); sp.setFixedWidth(58)
            sp.setButtonSymbols(QSpinBox.NoButtons); sp.setAlignment(Qt.AlignCenter)
            cb.toggled.connect(lambda on, k=key: self.set_alert(k, 'on', on))
            sp.valueChanged.connect(lambda v, k=key: self.set_alert(k, 'value', v))
            r.addWidget(cb); r.addWidget(sp); r.addWidget(lab(suffix)); r.addStretch(1)
            right.addLayout(r)
        right.addWidget(lab('같은 경고는 5분에 한 번만 띄워요.', 'hint'))
        right.addWidget(lab('이 컴퓨터는', 'sec'))
        self.pc_seg = segmented([('laptop', '💻 노트북'), ('desktop', '🖥️ 데스크톱')], s.get('pc_type', 'laptop'), self.set_pc_type)
        for b in self.pc_seg._grp.buttons():
            b.setToolTip('데스크톱이면 배터리 대신 인터넷을 맡아요.')
        right.addLayout(self.pc_seg)
        right.addStretch(1)
        pg.addLayout(right, 0, 2)
        root.addWidget(panel)

        foot = QHBoxLayout()
        b_call = QPushButton('🏠 모두 바닥으로 부르기'); b_call.clicked.connect(ctrl.call_all)
        b_test = QPushButton('💬 말풍선 시험'); b_test.clicked.connect(self.test_bubble)
        b_help = QPushButton('📖 사용법')
        if open_help:
            b_help.clicked.connect(open_help)
        b_close = QPushButton('닫기'); b_close.setObjectName('primary'); b_close.clicked.connect(self.close)
        self.ver = lab('', 'hint'); self.ver.setOpenExternalLinks(True)
        foot.addWidget(b_call); foot.addWidget(b_test); foot.addWidget(b_help)
        if hasattr(ctrl, 'open_url'):
            b_req = QPushButton('💡 개발 요청'); b_req.clicked.connect(lambda: ctrl.open_url(ctrl.request_url))
            b_don = QPushButton('🐾 같이 후원하기'); b_don.clicked.connect(lambda: ctrl.open_url(ctrl.donate_url))
            b_don.setToolTip('유기동물 간식 나눔: AI 도구비·서버비만 빼고 전부 유기동물 보호소에 후원해요. 내역은 매달 공개!')
            foot.addWidget(b_req); foot.addWidget(b_don)
        if hasattr(ctrl, 'open_calendar'):
            b_cal = QPushButton('📅 일정'); b_cal.clicked.connect(ctrl.open_calendar)
            foot.insertWidget(0, b_cal)
        foot.addStretch(1)
        foot.addWidget(self.ver); foot.addSpacing(10); foot.addWidget(b_close)
        root.addLayout(foot)

        self.timer = QTimer(self); self.timer.timeout.connect(self.refresh)
        self.adjustSize()

    def show_center(self):
        for c in self.cards:
            c.load()
        scr = QGuiApplication.primaryScreen().availableGeometry()
        self.adjustSize()
        # 제목 막대(약 32px)까지 화면 안에 들어가게, 작은 노트북 화면이면 위에 붙임
        self.move(scr.center().x() - self.width() // 2, scr.y() + max(0, (scr.height() - self.height() - 32) // 2))
        self.show(); self.raise_(); self.activateWindow()
        self.timer.start(100)

    def closeEvent(self, e):
        self.timer.stop()
        super().closeEvent(e)

    def refresh(self):
        for c in self.cards:
            c.refresh(self.ctrl.stats)
        st = getattr(self.ctrl, 'integrity', 'dev')
        if getattr(self, '_ver_st', None) != st:
            self._ver_st = st
            from verify import LABEL, OFFICIAL_URL
            text = f"{LABEL[st][0]} v{getattr(self.ctrl, 'version', '')}"
            if st in ('modified', 'unofficial'):
                text += f' · <a href="{OFFICIAL_URL}">공식 판 받기</a>'
            self.ver.setText(text); self.ver.setToolTip(LABEL[st][1])

    def apply(self, size_changed=False):
        if size_changed:
            self.ctrl.resize_all()
        self.ctrl.apply_visibility()
        self.save(self.ctrl.s)

    def fit_cards(self):
        h = max(c.sizeHint().height() for c in self.cards)
        many = len(self.cards) > 3
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOn if many else Qt.ScrollBarAlwaysOff)
        self.scroll.setFixedHeight(h + (12 if many else 0))
        self.add_b.setFixedHeight(h - 10)
        full = len(self.cards) >= getattr(self.ctrl, 'max_pets', 8)
        self.add_b.setEnabled(not full); self.add_b.setText('최대\n8마리' if full else '➕\n펫 추가')
        for c in self.cards:
            c.rm.setVisible(len(self.cards) > 1)

    def add_card(self):
        d = self.ctrl.add_pet()
        if d is None:
            return
        c = Card(self, d, *self.card_args)
        self.cards.append(c)
        self.cards_l.insertWidget(len(self.cards) - 1, c)
        self.fit_cards()
        QTimer.singleShot(50, lambda: self.scroll.horizontalScrollBar().setValue(self.scroll.horizontalScrollBar().maximum()))

    def remove_card(self, card):
        if self.ctrl.remove_pet(card.dog):
            self.cards.remove(card)
            card.setParent(None); card.deleteLater()
            self.fit_cards()

    def set_all_size(self, v):
        self.all_size_l.setText(str(v))
        for d in self.ctrl.dogs:
            d.cfg['size'] = v
        for c in self.cards:
            c.load()
        self.apply(True)

    def set_key(self, k, v):
        self.ctrl.s[k] = v
        if k == 'autostart':
            self.set_autostart(v)
        if k == 'activity':
            for d in self.ctrl.dogs:
                d.think = 0
        if k == 'climb':
            for d in self.ctrl.dogs:                      # 끈 자리에 있던 펫은 내려옴
                if (v == 'off' and d.mode in ('wall', 'ceil')) or (v == 'wall' and d.mode == 'ceil'):
                    d.drop()
        self.apply()

    def set_pc_type(self, t):
        apply_pc_type(self.ctrl.s, t)
        for d in self.ctrl.dogs:
            d.think = 0
        for c in self.cards:
            c.load()
        cb = self.alert_cb['bat']; cb.blockSignals(True); cb.setChecked(self.ctrl.s['alerts']['bat']['on']); cb.blockSignals(False)
        self.apply()

    def set_alert(self, m, field, v):
        self.ctrl.s['alerts'][m][field] = v
        self.save(self.ctrl.s)

    def test_bubble(self):
        for d in self.ctrl.dogs:
            if d.cfg['show']:
                d.bubble, d.bubble_t = '멍! 시험 알림이에요', 4.0
