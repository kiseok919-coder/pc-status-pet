# PC 상태 펫 — 사용법 창 + 처음 켤 때 둘러보기(3장)
# 그림은 지금 첫 번째 자리 펫의 실제 프레임을 그대로 그려 씀(캐릭터를 바꾸면 그림도 따라 바뀜)
from PySide6.QtCore import Qt, QPointF
from PySide6.QtGui import QPainter, QPixmap, QColor, QGuiApplication
from PySide6.QtWidgets import (QWidget, QLabel, QPushButton, QCheckBox, QHBoxLayout, QVBoxLayout, QScrollArea, QFrame,
                               QStackedWidget)
from settings_ui import QSS, lab, shadow, CharGrid, METRIC_INFO, segmented, apply_pc_type

# (제목, 그림 프레임 종류, 설명 줄들)
SECTIONS = [
    ('펫이 하는 일', 'sit', [
        '펫 세 마리가 작업표시줄 위를 걸어 다니며 컴퓨터 상태를 하나씩 맡아 보여 줘요.',
        '처음엔 시바 = CPU, 포메 = 메모리, 사모예드 = 배터리. 맡을 숫자는 설정 창에서 바꿔요.',
        '캐릭터는 9종이에요. 펫을 오른쪽 클릭해 그림을 누르거나, 설정 창 카드의 그림 칸을 누르면 바로 바뀌어요.',
        '이름표 아이콘: 🧠 CPU · 💾 메모리 · 🔋 배터리 · 💽 디스크 · 📶 인터넷',
        '오른쪽에 붙는 표시: 🔥 CPU 80% 넘음 · 💦 메모리 85% 넘음 · ⚡ 충전 중']),
    ('숫자가 뜻하는 것', 'sit', [f'{v[0]} = {v[1]}. {v[3]}' for v in METRIC_INFO.values()] +
        ['💻 노트북 / 🖥️ 데스크톱은 처음에 자동으로 골라 두고, 둘러보기나 설정 창 "이 컴퓨터는"에서 바꿀 수 있어요. 데스크톱이면 배터리 대신 인터넷을 맡아요.']),
    ('행동으로 읽는 상태', 'run', [
        '😴 자고 있으면 → 컴퓨터가 한가해요.',
        '🏃 뛰고 땀(💦)까지 흘리면 → CPU가 아주 바빠요.',
        '🫧 털이 부풀면 → 메모리를 많이 쓰고 있어요. 너무 많으면 엎드려 쉬어요.',
        '🔋 배터리가 20% 아래면 엎드리고, 10% 아래면 잠들어요. 충전 중이면 얌전히 앉아 있어요.']),
    ('잡고 던지며 놀기', 'held', [
        '펫 몸을 마우스로 꾹 잡으면 대롱대롱 매달려요. 흔들면 버둥버둥!',
        '휙 던지면 날아가서 벽·천장에 튕기고 착지해요. 너무 세게 떨어지면 어지러워하다가 몸을 털어요.',
        '창 제목줄 위에 떨어뜨리면 걸터앉아 그 창 위를 걸어 다녀요. 창을 옮기면 따라가고, 닫으면 떨어져요.',
        '펫 둘레의 투명한 곳은 클릭이 그대로 통과해서 다른 일을 방해하지 않아요.']),
    ('벽 타기와 천장 매달리기', 'wall', [
        '걷다가 화면 끝에 닿으면 가끔 벽을 타고 올라가고, 천장에 닿으면 매달려 건너가요.',
        '적당한 힘으로 벽이나 천장에 던지거나, 바로 옆에 살짝 놓아도 철썩 붙어요. 너무 세게 던지면 튕겨 나와요.',
        '벽·천장에 있을 때 마우스가 가까이 가면 "깜짝!" 하고 떨어져요. 스크롤바나 탭을 가리지 않게 하려는 거예요.',
        '모니터를 여러 대 쓰면 옆 모니터로 걸어서 넘어가거나 폴짝 뛰어 건너가요.']),
    ('떨어질 때 묘기', 'para', [
        '천장에서 힘이 빠져 떨어질 때 가끔 묘기를 부려요.',
        '🪂 낙하산: 살랑살랑 천천히 내려와요.',
        '🦸 슈퍼맨: 망토를 휘날리며 날아 내려와 멋지게 착지해요.',
        '🤸 공중제비: 빙글빙글 돌며 떨어져요. 설정에서 끄거나 "벽에서도" 하게 바꿀 수 있어요.']),
    ('경고 말풍선', 'sit', [
        'CPU·메모리가 너무 높거나 배터리가 너무 낮으면 그 숫자를 맡은 펫 머리 위에 노란 말풍선이 떠요.',
        '예: "멍! CPU 95%", "낑… 배터리 15%". 같은 경고는 5분에 한 번만 떠요.',
        '기준 숫자는 설정 창 오른쪽 아래 "경고 알림"에서 바꿔요.']),
    ('설정 창 여는 법과 트레이 메뉴', 'sleep', [
        '작업표시줄 오른쪽 아래 트레이의 펫 아이콘을 두 번 누르면 설정 창이 열려요. 바탕화면 아이콘을 한 번 더 눌러도 열려요.',
        '트레이 아이콘을 오른쪽 클릭: 설정 열기 · 모두 바닥으로 부르기 · 잠시 숨기기 · 끄기',
        '전체화면으로 영화·게임을 하면 그 모니터의 펫은 알아서 숨어요.',
        '컴퓨터 켤 때 자동 실행은 설정 창 "켜고 끄기"에서 끌 수 있어요.']),
]

TOUR = [
    ('반가워요! 🐾', 'sit', '작업표시줄 위의 펫들이 컴퓨터 상태를 보여 줘요.\n이름표에 CPU·메모리·배터리 숫자가 떠요.'),
    ('행동을 보면 상태가 보여요', 'run', '자면 한가하고, 땀 흘리며 뛰면 바빠요.\n털이 부풀면 메모리를 많이 쓰는 중이에요.'),
    ('같이 놀아요', 'held', '잡아서 던지고, 벽·천장에 붙여 보세요.\n펫을 오른쪽 클릭하면 캐릭터 바꾸기와 설정이 있어요.'),
]


def pose_frame(dog, kind):
    """설명용 그림 프레임 번호"""
    if kind == 'held':
        return 12
    if kind == 'run':
        return 4
    if kind == 'wall' and dog.climb_f:
        return dog.climb_f[0]
    if kind == 'para' and dog.para_f:
        return dog.para_f[0]
    return {'sit': 8, 'sleep': 10}.get(kind, 8)


class PetPic(QWidget):
    def __init__(self, dog, kind, size=96):
        super().__init__()
        self.dog, self.kind, self.sz = dog, kind, size
        self.setFixedSize(int(size * 1.4), int(size * 1.4))

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        dpr = self.devicePixelRatioF()
        pm = self.dog.pixmap(self.sz, dpr, frame=pose_frame(self.dog, self.kind), direction=1)
        w, h = pm.width() / dpr, pm.height() / dpr
        s = min(1.0, self.width() / w, self.height() / h)
        p.translate(self.width() / 2, self.height() / 2); p.scale(s, s)
        p.drawPixmap(QPointF(-w / 2, -h / 2), pm)
        p.end()


class HelpWindow(QWidget):
    def __init__(self, ctrl):
        super().__init__(None, Qt.Window)
        self.setObjectName('root'); self.setStyleSheet(QSS)
        self.setWindowTitle('PC 상태 펫 사용법')
        dog = ctrl.dogs[0]
        root = QVBoxLayout(self); root.setContentsMargins(24, 20, 24, 20); root.setSpacing(12)
        root.addWidget(lab('📖 PC 상태 펫 사용법', 'title'))
        root.addWidget(lab('처음 보는 분도 1분이면 다 알 수 있어요.', 'hint'))
        sc = QScrollArea(); sc.setWidgetResizable(True); sc.setFrameShape(QFrame.NoFrame)
        sc.setStyleSheet('QScrollArea, QScrollArea > QWidget > QWidget { background: transparent; }')
        body = QWidget(); bv = QVBoxLayout(body); bv.setSpacing(14); bv.setContentsMargins(4, 4, 12, 4)
        for i, (title, kind, lines) in enumerate(SECTIONS):
            card = QFrame(); card.setObjectName('panel'); shadow(card, 16, 3, 25)
            h = QHBoxLayout(card); h.setContentsMargins(16, 14, 18, 14); h.setSpacing(14)
            h.addWidget(PetPic(dog, kind, 80), 0, Qt.AlignTop)
            v = QVBoxLayout(); v.setSpacing(6)
            v.addWidget(lab(f'{i + 1}. {title}', 'sec'))
            for ln in lines:
                l = lab(ln); l.setWordWrap(True); v.addWidget(l)
            h.addLayout(v, 1)
            bv.addWidget(card)
        bv.addStretch(1)
        sc.setWidget(body)
        root.addWidget(sc, 1)
        foot = QHBoxLayout(); foot.addStretch(1)
        b = QPushButton('닫기'); b.setObjectName('primary'); b.clicked.connect(self.close)
        foot.addWidget(b); root.addLayout(foot)
        self.resize(640, 720)

    def show_center(self):
        scr = QGuiApplication.primaryScreen().availableGeometry()
        self.resize(640, min(720, scr.height() - 60))
        self.move(scr.center().x() - self.width() // 2, scr.center().y() - self.height() // 2)
        self.show(); self.raise_(); self.activateWindow()


class TourWindow(QWidget):
    """처음 켤 때 한 번 뜨는 3장 둘러보기"""
    def __init__(self, ctrl, on_help, on_done):
        super().__init__(None, Qt.Window | Qt.WindowStaysOnTopHint)
        self.setObjectName('root'); self.setStyleSheet(QSS)
        self.setWindowTitle('PC 상태 펫')
        self.on_help, self.on_done = on_help, on_done
        dog = ctrl.dogs[0]
        root = QVBoxLayout(self); root.setContentsMargins(28, 24, 28, 22); root.setSpacing(14)
        self.stack = QStackedWidget()
        for title, kind, text in TOUR:
            pg = QWidget(); v = QVBoxLayout(pg); v.setSpacing(10)
            v.addWidget(PetPic(dog, kind, 110), 0, Qt.AlignHCenter)
            t = lab(title, 'title'); t.setAlignment(Qt.AlignCenter); v.addWidget(t)
            d = lab(text); d.setAlignment(Qt.AlignCenter); d.setWordWrap(True); v.addWidget(d)
            self.stack.addWidget(pg)
        pick = QWidget(); pv = QVBoxLayout(pick); pv.setSpacing(6); pv.setContentsMargins(0, 0, 0, 0)
        t = lab('함께할 친구를 골라요', 'title'); t.setAlignment(Qt.AlignCenter); pv.addWidget(t)
        h = lab('그림을 누르면 바로 바뀌어요. 나중에 펫을 오른쪽 클릭해도 바꿀 수 있어요.', 'hint')
        h.setAlignment(Qt.AlignCenter); h.setWordWrap(True); pv.addWidget(h)
        pc = QHBoxLayout(); pc.addStretch(1); pc.addWidget(lab('이 컴퓨터는'))
        pcs = segmented([('laptop', '💻 노트북'), ('desktop', '🖥️ 데스크톱')], ctrl.s.get('pc_type', 'laptop'), self.set_pc)
        pcs.takeAt(pcs.count() - 1); pc.addLayout(pcs); pc.addStretch(1)   # 가운데 정렬(끝 여백 뺌)
        pv.addLayout(pc)
        self.ctrl, self.grids, self.rows = ctrl, [], []
        for d in ctrl.dogs:
            rl = lab('', 'sec'); pv.addWidget(rl); self.rows.append(rl)
            g = CharGrid(ctrl.char_list, ctrl.kind_names, lambda k, d=d: ctrl.set_char(d, k), cols=9, icon=34)
            g.set_current(d.char); pv.addWidget(g, 0, Qt.AlignHCenter); self.grids.append(g)
        self.show_rows()
        pv.addStretch(1)
        self.stack.insertWidget(1, pick)
        root.addWidget(self.stack)
        self.dots = lab(''); self.dots.setAlignment(Qt.AlignCenter); root.addWidget(self.dots)
        row = QHBoxLayout()
        self.skip = QPushButton('건너뛰기'); self.skip.clicked.connect(self.finish)
        self.more = QPushButton('📖 사용법 전체 보기'); self.more.clicked.connect(self.open_help)
        self.next = QPushButton('다음'); self.next.setObjectName('primary'); self.next.clicked.connect(self.go)
        row.addWidget(self.skip); row.addStretch(1); row.addWidget(self.more); row.addWidget(self.next)
        self.auto = QCheckBox('컴퓨터 켤 때 같이 켜기'); self.auto.setCursor(Qt.PointingHandCursor)
        root.addWidget(self.auto, 0, Qt.AlignHCenter)
        root.addLayout(row)
        self.setFixedSize(470, 450)
        self.update_nav()

    def show_rows(self):
        for d, rl in zip(self.ctrl.dogs, self.rows):
            mi = METRIC_INFO[d.metric]
            rl.setText(f"{mi[0]} 맡을 친구  <span style='color:#9A8670; font-size:12px'>({mi[2]})</span>")
            rl.setToolTip(mi[3])

    def set_pc(self, t):
        apply_pc_type(self.ctrl.s, t)
        for d in self.ctrl.dogs:
            d.think = 0
        self.show_rows()
        if hasattr(self.ctrl, 'save'):
            self.ctrl.save()

    def update_nav(self):
        i, n = self.stack.currentIndex(), self.stack.count()
        self.dots.setText('  '.join('●' if k == i else '○' for k in range(n)))
        last = i == n - 1
        self.next.setText('시작하기' if last else '다음')
        self.more.setVisible(last)
        self.skip.setVisible(not last)
        self.auto.setVisible(last)

    def go(self):
        i = self.stack.currentIndex()
        if i < self.stack.count() - 1:
            self.stack.setCurrentIndex(i + 1); self.update_nav()
        else:
            self.finish()

    def open_help(self):
        self.finish(); self.on_help()

    def finish(self):
        last = self.stack.currentIndex() == self.stack.count() - 1
        self.on_done(self.auto.isChecked() if last else None); self.close()

    def show_center(self):
        scr = QGuiApplication.primaryScreen().availableGeometry()
        self.move(scr.center().x() - self.width() // 2, scr.center().y() - self.height() // 2)
        self.show(); self.raise_(); self.activateWindow()
