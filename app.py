# PC 상태 펫 v18 — 작업표시줄 위를 걸어다니는 펫 3마리
#   v18(1.4.2): 9종 걷기·천장·벽 12장 새 그림 · 천장·벽은 당길 때만 이동 · 입체 땀방울 · 날리면 25%만 벽에 붙음
#   v18(1.4.1): 🐾 같이 후원하기(유기동물 간식 나눔) — 후원금은 AI 도구비·서버비 빼고 전부 유기동물 보호소, 내역 매달 공개
#        + 기관용 판(org.flag: 인터넷 안 씀·자동 업데이트 빠짐·링크는 QR) · 다른 앱 뒤로 숨던 문제 고침(SetWindowPos argtypes: HWND_TOPMOST가 64비트에서 조용히 실패하던 것)
#   v17: 🔄 자동 업데이트(켤 때 20초 뒤·6시간마다 GitHub 최신 판 확인 → 받고 공식 서명 맞을 때만 바꾸고 다시 켬, updater.py)
#        펫 늘리기·줄이기(설정 창 ➕ 카드·✕, 최대 8마리) · 일정마다 알려 줄 펫(모두/한 마리) · 간식 주기는 QR 안내 페이지로(카카오페이 링크는 PC에서 404)
#        📅 일정 — 시간이 되면 펫이 화면 가운데로 와서 알림 창(확인·5분 뒤 다시), 미리 알림(기본 10분 전, 일정 창에서 바꿈), 맡을 숫자에 '일정'
#   v16: 모니터 작업 영역을 1초마다 다시 읽음(켜자마자 뜨면 보조 모니터 작업표시줄 밑으로 내려가던 문제)
#   v15: 💡 개발 요청 · 🦴 간식 주기(후원) 버튼 — 펫 오른쪽 클릭 · 트레이 · 설정 창 아래
#   v14: 정품 확인(공식 판 서명 검사, verify.py) — 설정 창 아래 · 트레이 메뉴 맨 위, 수정된 판이면 알림
#   기본: 시바 = CPU, 포메 = 메모리, 사모예드 = 배터리 (설정 창에서 바꿈: CPU·메모리·배터리·디스크·인터넷)
#   v2: 잡기 · 던지기 · 창 제목줄 위에 걸터앉기
#   v3: 확장 모니터 넘나들기 · 설정 창(크기·이름·맡을 숫자·활발함·이름표·경고 알림·자동 실행) · 걷기 8장
#   v5: 화면 바깥 벽 타기 · 천장 매달려 가기(설정: 안 타기/벽만/벽+천장), 마우스가 다가오면 깜짝 놀라 떨어짐
#   v6: 벽·천장으로 던지거나 가까이 놓으면 철썩 붙음(너무 세게 던지면 튕김)
#   v7: 천장(설정에 따라 벽도)에서 떨어질 때 묘기 — 낙하산 · 슈퍼맨 · 공중제비
#   v8: 이름표에 숫자별 이모티콘(배터리처럼 왼쪽 아이콘 + 오른쪽 상태)
#   v9: 캐릭터 고르기(강아지 3종 + 고양이·토끼·햄스터·펭귄·판다·오리) · 사용법 창 · 처음 켤 때 둘러보기
#   v13: 노트북/데스크톱 고르기(둘러보기·설정 창, 처음엔 배터리 유무로 미리 골라 둠)
#   v12: 배터리 없는 PC(데스크톱)는 배터리 대신 인터넷 · 숫자 뜻 쉬운 설명(설정 카드·사용법·둘러보기·펫에 마우스 올리기)
#   v11: Gmarket Sans 글꼴 함께 넣음(fonts\) · 캐릭터를 그림으로 고르기 — 설정 카드 그림 칸 · 펫 오른쪽 클릭 · 둘러보기 2장
#   v10: 설정 파일은 %APPDATA%\PC상태펫 (옛 exe 옆 파일은 읽어 옮김) · 자동 실행은 처음에 꺼 두고 둘러보기 마지막 장에서 묻기
# 실행: pythonw app.py   (설정: 트레이 아이콘 더블클릭, 또는 바탕화면 아이콘을 한 번 더 실행)
import sys, os, json, time, random, math, ctypes, winreg, threading
import verify, calendar_ui
from datetime import datetime, timedelta
from collections import deque
from ctypes import wintypes
import psutil
from PySide6.QtCore import Qt, QTimer, QRectF, QPointF, QPoint, QEvent, QUrl
from PySide6.QtGui import (QDesktopServices, QGuiApplication, QPainter, QImage, QPixmap, QFont, QColor, QCursor,
                           QIcon, QAction, QTransform, QPainterPath, QFontMetricsF, QRadialGradient)
from PySide6.QtWidgets import QApplication, QWidget, QSystemTrayIcon, QMenu, QWidgetAction, QLabel, QToolTip
from PySide6.QtNetwork import QLocalServer, QLocalSocket

FROZEN = getattr(sys, 'frozen', False)
BASE = os.path.dirname(os.path.abspath(sys.executable if FROZEN else __file__))
RES = getattr(sys, '_MEIPASS', BASE)
# 기관용 판(망분리·공공기관 PC): exe 안에 org.flag가 있으면 인터넷을 전혀 안 씀 — 자동 업데이트 없음(모듈째 빠짐), 링크는 휴대폰용 QR로
ORG = os.path.exists(os.path.join(RES, 'org.flag'))
if not ORG:
    import updater
SETTINGS = os.path.join(os.environ.get('APPDATA', BASE), 'PC상태펫', 'settings.json')
OLD_SETTINGS = os.path.join(BASE, 'settings.json')   # v9까지는 exe 옆에 저장
APP_KEY = 'PC상태펫'
APP_VERSION = '1.4.2'
REQUEST_URL = 'https://pcpet-ideas.web.app/'
DONATE_URL = 'https://pcpet-ideas.web.app/donate/'     # 카카오페이 링크는 휴대폰에서만 열려서 QR 안내 페이지로


QR = {REQUEST_URL: 'qr_request.png', DONATE_URL: 'qr_donate.png', verify.OFFICIAL_URL: 'qr_official.png'}


def open_url(u):
    if not ORG:
        QDesktopServices.openUrl(QUrl(u)); return
    from PySide6.QtWidgets import QMessageBox                  # 기관용: PC 인터넷 대신 휴대폰으로 열게 QR(그림은 exe에 미리 넣어 둠)
    box = QMessageBox()
    box.setWindowTitle('PC 상태 펫')
    box.setIconPixmap(QPixmap(os.path.join(RES, 'ui', QR.get(u, 'qr_request.png'))).scaled(220, 220, Qt.KeepAspectRatio, Qt.SmoothTransformation))
    box.setText('휴대폰 카메라로 QR을 찍으면 열려요.')
    box.setInformativeText(u)
    copy = box.addButton('주소 복사', QMessageBox.ActionRole); box.addButton('닫기', QMessageBox.RejectRole)
    box.exec()
    if box.clickedButton() is copy:
        QGuiApplication.clipboard().setText(u)
KINDS = ['shiba', 'pome', 'samo']
MAX_PETS = 8
NEW_PET = {'char': 'shiba', 'show': True, 'size': 60, 'metric': 'cpu', 'name': ''}
KIND_NAME = {'shiba': '시바', 'pome': '포메', 'samo': '사모예드', 'cat': '치즈 고양이', 'bunny': '솜사탕 토끼',
             'hammy': '햄스터', 'peng': '아기 펭귄', 'panda': '아기 판다', 'duck': '아기 오리'}


def chars():
    """그림이 들어 있는 캐릭터만 (KIND_NAME 순서)"""
    return [k for k in KIND_NAME if os.path.exists(os.path.join(RES, 'sprites', k, 'info.json'))]
METRICS = [('cpu', 'CPU'), ('mem', '메모리'), ('bat', '배터리'), ('disk', '디스크'), ('net', '인터넷'), ('cal', '일정')]

DEFAULT = {
    'hide_fullscreen': True, 'cross_monitor': True, 'perch': True, 'autostart': False,
    'label': 'always',          # always / hover / hidden
    'activity': 'normal',       # calm / normal / lively
    'climb': 'all',             # off / wall / all(벽+천장)
    'trick': True,              # 떨어질 때 묘기
    'trick_from': 'ceil',       # ceil(천장에서만) / both(벽에서도)
    'tour_done': False,
    'events': [],               # 📅 일정 (이 컴퓨터에만 저장)
    'remind_min': 10,           # 미리 알림 몇 분 전 (0이면 안 함)
    'auto_update': True,        # 새 판 나오면 알아서 바꿈
    'pc_type': None,            # 'laptop' / 'desktop' (처음엔 배터리 유무로 자동)         # 처음 켤 때 둘러보기를 봤는지
    'dogs': {
        'shiba': {'char': 'shiba', 'show': True, 'size': 60, 'metric': 'cpu', 'name': ''},
        'pome': {'char': 'pome', 'show': True, 'size': 60, 'metric': 'mem', 'name': ''},
        'samo': {'char': 'samo', 'show': True, 'size': 60, 'metric': 'bat', 'name': ''},
    },
    'alerts': {
        'cpu': {'on': True, 'value': 90},
        'mem': {'on': True, 'value': 85},
        'bat': {'on': True, 'value': 20},
    },
}

STILL = {'sit': 8, 'lie': 9, 'sleep': 10, 'stretch': 11, 'fly': 14, 'dizzy': 15}
RUN, HANG, SHAKE = [4, 5, 6, 7], [12, 13], [16, 17]
GRAVITY = 2600.0
MOVING = ('walk', 'run')
CLIMBING = ('wall', 'ceil')


def load_settings():
    s = json.loads(json.dumps(DEFAULT))
    try:
        old = json.load(open(SETTINGS, encoding='utf-8'))
    except Exception:
        try:
            old = json.load(open(OLD_SETTINGS, encoding='utf-8'))
        except Exception:
            old = {}
    if 'size' in old and 'dogs' not in old:                     # v1·v2 설정 옮기기
        for k in KINDS:
            s['dogs'][k]['size'] = old['size']
    for k, v in old.items():
        if k == 'dogs' and v:                                    # 사용자가 늘리고 줄인 펫 목록 그대로
            s['dogs'] = {kind: {**s['dogs'].get(kind, NEW_PET), **d} for kind, d in v.items()}
        elif k == 'alerts':
            for m, a in v.items():
                if m in s['alerts']:
                    s['alerts'][m].update(a)
        elif k in s:
            s[k] = v
    if not s.get('pc_type'):                    # 처음: 배터리가 있으면 노트북, 없으면 데스크톱으로 미리 고름
        from settings_ui import has_battery, apply_pc_type
        if has_battery():
            s['pc_type'] = 'laptop'
        else:
            apply_pc_type(s, 'desktop')
    return s


def save_settings(s):
    try:
        os.makedirs(os.path.dirname(SETTINGS), exist_ok=True)
        json.dump(s, open(SETTINGS, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    except Exception:
        pass


# ---------- 컴퓨터 켤 때 자동 실행 (레지스트리 Run) ----------
RUN_KEY = r'Software\Microsoft\Windows\CurrentVersion\Run'
OLD_LNK = os.path.join(os.environ.get('APPDATA', ''), r'Microsoft\Windows\Start Menu\Programs\Startup\PC상태펫.lnk')


def set_autostart(on):
    if FROZEN:
        cmd = f'"{sys.executable}"'
    else:
        pyw = os.path.join(os.path.dirname(sys.executable), 'pythonw.exe')
        cmd = f'"{pyw}" "{os.path.abspath(__file__)}"'
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as k:
            if on:
                winreg.SetValueEx(k, APP_KEY, 0, winreg.REG_SZ, cmd)
            else:
                try:
                    winreg.DeleteValue(k, APP_KEY)
                except FileNotFoundError:
                    pass
    except Exception:
        pass
    try:                                                        # 옛 판(v1·v2)의 시작프로그램 바로가기는 지움(겹쳐 켜지지 않게)
        if os.path.exists(OLD_LNK):
            os.remove(OLD_LNK)
    except Exception:
        pass


# ---------- PC 상태 ----------
def draw_drop(p, x, y, s, ang, a):
    """입체 물방울: 아래 둥글고 위 뾰족, 왼쪽 위 밝은 그러데이션 + 흰 반짝이. s=폭, ang=도, a=투명도"""
    if a <= 0:
        return
    r = s / 2
    p.save(); p.translate(x, y); p.rotate(ang); p.setOpacity(a)
    path = QPainterPath(); path.moveTo(0, -1.5 * r)
    path.cubicTo(0.35 * r, -0.9 * r, r, -0.45 * r, r, 0.05 * r)
    path.arcTo(QRectF(-r, -0.95 * r, 2 * r, 2 * r), 0, -180)
    path.cubicTo(-r, -0.45 * r, -0.35 * r, -0.9 * r, 0, -1.5 * r)
    g = QRadialGradient(QPointF(-0.35 * r, -0.25 * r), 1.6 * r)
    g.setColorAt(0, QColor(205, 240, 255)); g.setColorAt(0.55, QColor(95, 175, 240)); g.setColorAt(1, QColor(45, 120, 215))
    p.fillPath(path, g)
    p.setPen(Qt.NoPen); p.setBrush(QColor(255, 255, 255, 230))
    p.drawEllipse(QRectF(-0.62 * r, -0.55 * r, 0.36 * r, 0.52 * r))
    p.restore()

class Stats:
    def __init__(self, s=None):
        self.s = s if s is not None else {}          # 일정('cal') 이름표에 씀
        psutil.cpu_percent(None)
        self.cpu = self.cpu_now = 10.0
        self.mem = 0.0
        self.bat, self.plug = None, True
        self.disk_mb = self.net_mb = 0.0
        self.t = time.perf_counter()
        self.d0 = self._disk(); self.n0 = self._net()
        self.read()

    @staticmethod
    def _disk():
        try:
            d = psutil.disk_io_counters()
            return d.read_bytes + d.write_bytes
        except Exception:
            return 0

    @staticmethod
    def _net():
        try:
            n = psutil.net_io_counters()
            return n.bytes_recv + n.bytes_sent
        except Exception:
            return 0

    def read(self):
        now = time.perf_counter(); dt = max(0.2, now - self.t); self.t = now
        c = psutil.cpu_percent(None)
        self.cpu_now = c
        self.cpu = self.cpu * 0.6 + c * 0.4
        self.mem = psutil.virtual_memory().percent
        b = psutil.sensors_battery()
        if b:
            self.bat, self.plug = b.percent, bool(b.power_plugged)
        else:
            self.bat, self.plug = None, True
        d, n = self._disk(), self._net()
        self.disk_mb = self.disk_mb * 0.5 + max(0, d - self.d0) / dt / 1e6 * 0.5
        self.net_mb = self.net_mb * 0.5 + max(0, n - self.n0) / dt / 1e6 * 0.5
        self.d0, self.n0 = d, n

    def busy(self, metric):
        """0~100 바쁨 정도 (load 계열)"""
        if metric == 'cpu':
            return self.cpu
        if metric == 'disk':
            return min(100.0, math.sqrt(self.disk_mb / 80) * 100)
        if metric == 'net':
            return min(100.0, math.sqrt(self.net_mb * 8 / 100) * 100)    # 100Mbps = 100
        return 0.0

    def text(self, metric):
        if metric == 'cpu':
            return f'🧠 CPU {self.cpu_now:.0f}%' + (' 🔥' if self.cpu_now >= 80 else '')
        if metric == 'mem':
            return f'💾 메모리 {self.mem:.0f}%' + (' 💦' if self.mem >= 85 else '')
        if metric == 'bat':
            if self.bat is None:
                return '🔌 전원'
            return f'🔋{self.bat:.0f}%' + (' ⚡' if self.plug else '')
        if metric == 'disk':
            v = self.disk_mb
            return f'💽 디스크 {v:.1f}MB/s' if v < 10 else f'💽 디스크 {v:.0f}MB/s'
        if metric == 'net':
            v = self.net_mb
            return f'📶 인터넷 {v:.1f}MB/s' if v < 10 else f'📶 인터넷 {v:.0f}MB/s'
        if metric == 'cal':
            return calendar_ui.label_text(self.s)
        return ''

    def big(self, metric):
        """설정 창 카드에 크게 보일 숫자"""
        if metric == 'cpu':
            return f'{self.cpu_now:.0f}%'
        if metric == 'mem':
            return f'{self.mem:.0f}%'
        if metric == 'bat':
            return '전원' if self.bat is None else f'{self.bat:.0f}%' + ('⚡' if self.plug else '')
        if metric == 'disk':
            return f'{self.disk_mb:.1f}MB/s'
        if metric == 'net':
            return f'{self.net_mb:.1f}MB/s'
        if metric == 'cal':
            return calendar_ui.big_text(self.s)
        return ''


# ---------- 윈도우 함수 ----------
user32 = ctypes.windll.user32
dwmapi = ctypes.windll.dwmapi
MY_PID = os.getpid()
user32.WindowFromPoint.argtypes = [wintypes.POINT]
user32.WindowFromPoint.restype = wintypes.HWND
user32.GetAncestor.restype = wintypes.HWND
user32.GetForegroundWindow.restype = wintypes.HWND
# HWND_TOPMOST(-1)를 64비트 핸들로 넘기려면 꼭 필요(없으면 '잘못된 창' 오류로 조용히 실패 → 다른 앱 뒤로 숨음)
user32.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_uint]
SHELL = ('Progman', 'WorkerW', 'Shell_TrayWnd', 'Shell_SecondaryTrayWnd')


class MONITORINFO(ctypes.Structure):
    _fields_ = [('cbSize', wintypes.DWORD), ('rcMonitor', wintypes.RECT),
                ('rcWork', wintypes.RECT), ('dwFlags', wintypes.DWORD)]


def win_pid(h):
    pid = wintypes.DWORD()
    user32.GetWindowThreadProcessId(h, ctypes.byref(pid))
    return pid.value


def class_name(h):
    buf = ctypes.create_unicode_buffer(256)
    user32.GetClassNameW(h, buf, 256)
    return buf.value


# ---------- 모니터 (논리 좌표 = Qt 좌표) ----------
class Screens:
    def __init__(self):
        self.refresh()

    def refresh(self):
        self.list = []
        for s in QGuiApplication.screens():
            g, a, r = s.geometry(), s.availableGeometry(), s.devicePixelRatio()
            self.list.append({'g': (g.left(), g.top(), g.right() + 1, g.bottom() + 1),
                              'a': (a.left(), a.top(), a.right() + 1, a.bottom() + 1), 'dpr': r})
        self.primary = QGuiApplication.primaryScreen().availableGeometry()

    def at(self, x, y):
        for s in self.list:
            l, t, r, b = s['g']
            if l <= x < r and t <= y < b:
                return s
        return None

    def for_x(self, x, y):
        """x 위치의 모니터 (세로로 여러 개면 y와 가까운 것)"""
        best, bd = None, 1e9
        for s in self.list:
            l, t, r, b = s['g']
            if l <= x < r:
                d = 0 if t <= y < b else min(abs(y - t), abs(y - b))
                if d < bd:
                    best, bd = s, d
        return best

    def nearest(self, x, y):
        s = self.at(x, y) or self.for_x(x, y)
        if s:
            return s
        return min(self.list, key=lambda s: abs((s['g'][0] + s['g'][2]) / 2 - x) + abs((s['g'][1] + s['g'][3]) / 2 - y))

    # 윈도우 API(물리 픽셀) ↔ Qt(논리) : Qt는 모니터 왼쪽 위 점은 그대로 두고 크기만 배율로 나눈다
    def to_log(self, xp, yp):
        for s in self.list:
            l, t, r, b = s['g']; d = s['dpr']
            if l <= xp < l + (r - l) * d and t <= yp < t + (b - t) * d:
                return l + (xp - l) / d, t + (yp - t) / d
        d = self.list[0]['dpr'] if self.list else 1
        return xp / d, yp / d

    def to_phys(self, x, y):
        s = self.at(x, y) or self.nearest(x, y)
        l, t = s['g'][0], s['g'][1]; d = s['dpr']
        return l + (x - l) * d, t + (y - t) * d


SCR = None


def frame_rect(h):
    r = wintypes.RECT()
    if dwmapi.DwmGetWindowAttribute(h, 9, ctypes.byref(r), ctypes.sizeof(r)) != 0:
        user32.GetWindowRect(h, ctypes.byref(r))
    l, t = SCR.to_log(r.left, r.top)
    rr, b = SCR.to_log(r.right - 1, r.bottom - 1)
    return l, t, rr + 1, b + 1


def window_alive(h):
    return bool(user32.IsWindow(h) and user32.IsWindowVisible(h) and not user32.IsIconic(h))


def top_windows():
    out = []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def cb(h, _):
        if not user32.IsWindowVisible(h) or user32.IsIconic(h):
            return True
        if user32.GetWindowLongW(h, -20) & 0x80:
            return True
        if user32.GetWindowTextLengthW(h) == 0 or win_pid(h) == MY_PID or class_name(h) in SHELL:
            return True
        cloaked = ctypes.c_int(0)
        dwmapi.DwmGetWindowAttribute(h, 14, ctypes.byref(cloaked), 4)
        if cloaked.value:
            return True
        l, t, r, b = frame_rect(h)
        if r - l > 150 and b - t > 80:
            out.append((h, l, t, r, b))
        return True
    user32.EnumWindows(cb, 0)
    return out


def visible_at(h, x, y):
    xp, yp = SCR.to_phys(x, y)
    w = user32.WindowFromPoint(wintypes.POINT(int(xp), int(yp)))
    if not w:
        return False
    root = user32.GetAncestor(w, 2)
    return root == h or win_pid(root) == MY_PID


def fullscreen_rect():
    """맨 앞 창이 전체화면이면 그 모니터 영역(논리)"""
    hwnd = user32.GetForegroundWindow()
    if not hwnd or win_pid(hwnd) == MY_PID or class_name(hwnd) in SHELL:
        return None
    r = wintypes.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(r))
    mon = user32.MonitorFromWindow(hwnd, 2)
    mi = MONITORINFO(); mi.cbSize = ctypes.sizeof(MONITORINFO)
    user32.GetMonitorInfoW(mon, ctypes.byref(mi))
    m = mi.rcMonitor
    if r.left <= m.left and r.top <= m.top and r.right >= m.right and r.bottom >= m.bottom:
        l, t = SCR.to_log(m.left, m.top)
        rr, b = SCR.to_log(m.right - 1, m.bottom - 1)
        return l, t, rr + 1, b + 1
    return None


# ---------- 강아지 ----------
class Dog:
    def __init__(self, kind, x, floor, ctrl):
        self.kind, self.ctrl = kind, ctrl          # kind = 자리(설정 칸) 이름, 그림은 cfg['char']
        self.load_char(self.cfg.get('char', kind))
        self.trick, self.trick_t = None, 0.0
        self.side = 1                              # 붙은 벽: 1 오른쪽, -1 왼쪽
        self.climb_t = 0.0
        self.armed = True                          # False면 마우스가 한 번 멀어질 때까지 안 놀람(막 붙인 직후)
        self.px, self.py = x, floor - 30
        self.vx = self.vy = 0.0
        self.mode = 'ground'
        self.gentle = False
        self.stick_ok = False
        self.angle = self.spin = 0.0
        self.squash = 1.0
        self.impact = 0.0
        self.perch = None
        self.perch_r = 0
        self.perch_time = 0.0
        self.dir = random.choice([-1, 1])
        self.pose = 'sit'
        self.queue = []
        self.lock = 0.0
        self.speed = 0
        self.fps = 8
        self.t = random.random() * 10
        self.think = 0.0
        self.puff = 1.0
        self.sweat = False
        self.want = 'sit'
        self.hist = deque(maxlen=8)
        self.swing = 0.0
        self.hover = False
        self.bubble, self.bubble_t = '', 0.0
        self.goto = None                           # 가야 할 x (일정 알림)
        self.fs_hidden = False

    def load_char(self, char):
        if char not in chars():
            char = self.kind if self.kind in chars() else chars()[0]
        self.char = char
        d = os.path.join(RES, 'sprites', char)
        info = json.load(open(os.path.join(d, 'info.json')))
        self.unit = info['unit']
        self.meta = info['frames']
        self.walk = info.get('walk', [0, 1, 2, 3])
        self.climb_f = info.get('climb')          # 벽 타기 프레임 (옛 sprites엔 없음 → 안 탐)
        self.ceil_f = info.get('ceil')
        # 넘김 빠르기: 옛 4장 그림은 그대로, 새 12장은 한 바퀴 1.2초(벽)·1.6초(천장)
        self.climb_fps = 6 if len(self.climb_f or ()) <= 4 else len(self.climb_f) / 1.2
        self.ceil_fps = 4 if len(self.ceil_f or ()) <= 4 else len(self.ceil_f) / 1.6
        self.climb_pull, self.ceil_pull = info.get('climb_pull'), info.get('ceil_pull')
        self.para_f, self.super_f = info.get('para'), info.get('super')
        self.hero = info.get('hero')               # 캐릭터마다 그림 수가 달라 번호도 따로
        self.imgs = [QImage(os.path.join(d, f'{i:02d}.png')) for i in range(len(self.meta))]
        self.cache = {}
        if getattr(self, 'mode', 'ground') in ('wall', 'ceil') and not self.climb_f:
            self.drop()

    @property
    def cfg(self):
        return self.ctrl.s['dogs'][self.kind]

    @property
    def size(self):
        return int(self.cfg['size'])

    @property
    def title(self):
        """사람이 보는 이름: 지어 준 이름, 없으면 캐릭터 이름"""
        return self.cfg.get('name', '').strip() or KIND_NAME.get(self.char, self.char)

    @property
    def metric(self):
        return self.cfg['metric']

    def label(self, st):
        t = calendar_ui.label_text(self.ctrl.s, pet=self.kind) if self.metric == 'cal' else st.text(self.metric)
        n = self.cfg.get('name', '').strip()
        return f'{n} · {t}' if n else t

    def go(self, want):
        if self.lock > 0:
            return
        if want == self.want and (self.queue or self.pose == want):
            return
        self.want = want
        cur = self.queue[-1][0] if self.queue else self.pose
        q = []
        if cur in ('sleep', 'lie') and want not in ('sleep', 'lie'):
            q.append(('stretch', 0.9))
        elif cur in MOVING and want == 'lie':
            q.append(('sit', 0.7))
        elif cur in MOVING and want == 'sleep':
            q += [('sit', 0.8), ('lie', 1.2)]
        elif cur == 'sit' and want == 'sleep':
            q.append(('lie', 1.2))
        q.append((want, None))
        self.queue = q

    def brain(self, st):
        act = self.ctrl.s.get('activity', 'normal')
        shift = {'calm': 10, 'normal': 0, 'lively': -10}[act]
        sp = {'calm': 0.7, 'normal': 1.0, 'lively': 1.3}[act]
        sitp = {'calm': 0.15, 'normal': 0.0, 'lively': -0.1}[act]
        r = random.random()
        self.sweat = False
        m = self.metric
        self.puff = 1.0
        if self.goto is not None:                  # 일정 알림: 화면 가운데로 달려감
            self.dir = 1 if self.goto > self.px else -1
            self.go('run'); self.speed, self.fps = 110, 14
            return
        if m in ('cpu', 'disk', 'net'):
            c = st.busy(m)
            if c < 15 + shift:
                self.go('sleep')
            elif c < 40 + shift:
                self.go('sit' if r < 0.2 + sitp else 'walk'); self.speed, self.fps = 22 * sp, 9
            elif c < 70 + shift:
                if r < (c - 40 - shift) / 30:
                    self.go('run'); self.speed, self.fps = 60 * sp, 11
                else:
                    self.go('walk'); self.speed, self.fps = 30 * sp, 11
            elif c < 90 + shift / 2:
                self.go('run'); self.speed, self.fps = 80 * sp, 13
            else:
                self.go('run'); self.speed, self.fps = 120 * sp, 17; self.sweat = True
        elif m == 'mem':
            v = st.mem
            self.puff = 1.0 + max(0.0, min(1.0, (v - 30) / 55)) * 0.3
            if v >= 85:
                self.go('lie')
            elif v >= 60:
                slow = (v - 60) / 25
                self.go('sit' if r < 0.25 + slow * 0.3 + sitp else 'walk')
                self.speed, self.fps = (26 - slow * 14) * sp, 10 - slow * 4
            else:
                self.go('sit' if r < 0.15 + sitp else ('run' if r > 0.9 - sitp else 'walk'))
                self.speed, self.fps = (55 * sp, 11) if self.want == 'run' else (28 * sp, 10)
        elif m == 'cal':                           # 일정 맡은 펫은 느긋하게
            self.go('sit' if r < 0.35 + sitp else 'walk'); self.speed, self.fps = 22 * sp, 9
        else:  # bat
            b = st.bat
            if b is None:
                self.go('sit' if r < 0.2 + sitp else 'walk'); self.speed, self.fps = 24 * sp, 9
                return
            if st.plug and b < 100:
                self.go('sit')
            elif b < 10:
                self.go('sleep')
            elif b < 20:
                self.go('lie')
            elif b < 50:
                self.go('sit' if r < 0.3 + sitp else 'walk'); self.speed, self.fps = 18 * sp, 8
            else:
                if r < 0.15 + sitp:
                    self.go('sit')
                elif r < 0.45:
                    self.go('run'); self.speed, self.fps = 55 * sp, 11
                else:
                    self.go('walk'); self.speed, self.fps = 28 * sp, 10

    def frame(self):
        if self.mode == 'held':
            return HANG[int(self.t * (10 if abs(self.swing) > 6 else 3)) % 2]
        if self.mode == 'fly':
            if self.trick == 'para':
                return self.para_f[0 if math.sin(self.trick_t * 2.5) < 0 else 1]
            if self.trick == 'super':
                return self.super_f
            return STILL['fly']
        if self.mode == 'wall':
            return self.climb_f[int(self.t * self.climb_fps) % len(self.climb_f)]
        if self.mode == 'ceil':
            return self.ceil_f[int(self.t * self.ceil_fps) % len(self.ceil_f)]
        if self.pose == 'walk':
            return self.walk[int(self.t * self.fps * len(self.walk) / 8) % len(self.walk)]   # fps는 8장 기준: 12장이면 같은 걸음 빠르기로 더 빨리 넘김
        if self.pose == 'run':
            return RUN[int(self.t * self.fps) % 4]
        if self.pose == 'shake':
            return SHAKE[int(self.t * 12) % 2]
        if self.pose == 'hero':
            return self.hero
        return STILL[self.pose]

    def scale(self, size):
        return size / self.unit

    def dims(self):
        m = self.meta[self.frame()]
        s = self.scale(self.size)
        return m['w'] * s * self.puff, m['h'] * s * (1 + (self.puff - 1) * 0.6)

    def pixmap(self, size, dpr, frame=None, direction=None):
        f = self.frame() if frame is None else frame
        d = self.dir if direction is None else direction
        puff = round(self.puff * 20) / 20
        key = (f, d, size, puff, dpr)
        pm = self.cache.get(key)
        if pm is None:
            img = self.imgs[f]
            if d < 0:
                img = img.transformed(QTransform().scale(-1, 1))
            s = self.scale(size) * dpr
            img = img.scaled(max(1, round(img.width() * s * puff)),
                             max(1, round(img.height() * s * (1 + (puff - 1) * 0.6))),
                             Qt.IgnoreAspectRatio, Qt.SmoothTransformation)
            pm = QPixmap.fromImage(img)
            pm.setDevicePixelRatio(dpr)
            if len(self.cache) > 600:
                self.cache.clear()
            self.cache[key] = pm
        return pm

    def land(self, perch):
        hero = self.trick == 'super' and self.hero is not None
        self.trick = None
        self.mode = 'ground'
        self.angle = 0.0
        self.vx = self.vy = 0.0
        self.perch = perch
        self.perch_time = 0.0
        self.squash = 0.7
        if self.impact > 1100 and not self.gentle:
            self.queue = [('dizzy', 2.2), ('shake', 0.8), ('sit', None)]
            self.lock = 3.0
        elif hero:
            self.queue = [('hero', 0.9), ('sit', None)]     # 슈퍼맨 착지
            self.lock = 0.9
        else:
            self.queue = [('shake', 0.5), ('sit', None)]
            self.lock = 0.5
        self.want = 'sit'
        self.think = self.lock + 0.3

    def drop(self, vx=0.0, vy=0.0, trick=None):
        self.trick, self.trick_t = trick, 0.0
        self.perch = None
        self.mode = 'fly'
        self.vx, self.vy = vx, vy
        self.gentle = True
        self.impact = 0.0
        self.spin = 0.0
        if trick == 'flip':
            self.spin = (1 if vx >= 0 else -1) * 620


# ---------- 강아지 한 마리의 창 ----------
class DogWin(QWidget):
    def __init__(self, ctrl, dog):
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool |
                         Qt.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.ctrl, self.dog = ctrl, dog
        self.setCursor(Qt.OpenHandCursor)
        self.resize_for()

    def resize_for(self):
        size = self.dog.size
        self.S = int(size * 2.4)                   # 낙하산까지 들어가게
        self.fpx = max(9, round(10 * (0.6 + 0.4 * size / 60)))
        self.L = self.fpx + 12
        self.B = self.fpx + 16
        self.W = max(self.S, int(self.fpx * 13))
        self.resize(self.W, self.B + self.L + self.S)

    def place(self):
        x = round(self.dog.px - self.W / 2)
        y = round(self.dog.py - self.B - self.L - self.S / 2)
        if (x, y) != (self.x(), self.y()):
            self.move(x, y)

    def enterEvent(self, e):
        self.dog.hover = True

    def leaveEvent(self, e):
        self.dog.hover = False

    def mousePressEvent(self, e):
        if e.button() != Qt.LeftButton:
            return
        d = self.dog
        d.mode = 'held'
        d.trick = None
        d.perch = None
        d.queue = []; d.lock = 0
        d.hist.clear()
        g = e.globalPosition()
        d.hist.append((time.perf_counter(), g.x(), g.y()))
        self.setCursor(Qt.ClosedHandCursor)

    def event(self, e):
        # 펫에 마우스를 잠시 올리면 맡은 숫자가 무슨 뜻인지 알려 줌
        if e.type() == QEvent.ToolTip and self.dog.mode not in ('held', 'fly'):
            from settings_ui import METRIC_INFO
            i = METRIC_INFO[self.dog.metric]
            QToolTip.showText(e.globalPos(), f'{i[0]} = {i[1]}\n{i[3]}\n(오른쪽 클릭: 캐릭터 바꾸기·설정)', self)
            return True
        return super().event(e)

    def contextMenuEvent(self, e):
        # 펫을 오른쪽 클릭하면 그림으로 캐릭터 바꾸기 + 설정·사용법
        from settings_ui import CharGrid, FONT_M, FONT_B
        c = self.ctrl
        m = QMenu()
        m.setStyleSheet(f"QMenu {{ background: #FFF9F2; border: 1px solid #F0E2D0; border-radius: 12px; padding: 8px; }}"
                        f"QMenu::item {{ font-family: '{FONT_M}'; font-size: 13px; color: #4A3B2C; padding: 6px 14px; border-radius: 8px; }}"
                        f"QMenu::item:selected {{ background: #FFE7C9; }}"
                        f"QMenu::separator {{ height: 1px; background: #F0E2D0; margin: 6px 4px; }}")
        head = QLabel('  캐릭터 바꾸기'); head.setStyleSheet(f"font-family: '{FONT_B}'; font-size: 13px; color: #3A2A1A; padding: 2px 0 6px 0;")
        ha = QWidgetAction(m); ha.setDefaultWidget(head); m.addAction(ha)
        def pick(k):
            m.close(); c.set_char(self.dog, k)
        grid = CharGrid(chars(), KIND_NAME, pick, cols=3, icon=44)
        grid.set_current(self.dog.char)
        ga = QWidgetAction(m); ga.setDefaultWidget(grid); m.addAction(ga)
        m.addSeparator()
        m.addAction('📅 일정', c.open_calendar)
        m.addAction('⚙️ 설정 열기', c.open_settings)
        m.addAction('📖 사용법', c.open_help)
        m.addSeparator()
        m.addAction('💡 개발 요청 남기기', lambda: open_url(REQUEST_URL))
        m.addAction('🐾 같이 후원하기 (유기동물 간식 나눔)', lambda: open_url(DONATE_URL))
        m.exec(e.globalPos())

    def mouseMoveEvent(self, e):
        d = self.dog
        if d.mode == 'held':
            g = e.globalPosition()
            d.hist.append((time.perf_counter(), g.x(), g.y()))

    def mouseReleaseEvent(self, e):
        d = self.dog
        if d.mode != 'held':
            return
        self.setCursor(Qt.OpenHandCursor)
        now = time.perf_counter()
        pts = [p for p in d.hist if now - p[0] < 0.12]
        vx = vy = 0.0
        if len(pts) >= 2 and pts[-1][0] - pts[0][0] > 0.005:
            dt = pts[-1][0] - pts[0][0]
            vx = (pts[-1][1] - pts[0][1]) / dt
            vy = (pts[-1][2] - pts[0][2]) / dt
        sp = math.hypot(vx, vy)
        if sp > 3500:
            vx, vy = vx / sp * 3500, vy / sp * 3500
        d.gentle = sp < 250
        d.stick_ok = random.random() < Ctrl.STICK_CHANCE   # 한 번 날릴 때 한 번만 정함(튕기며 여러 번 닿아도 같음)
        d.vx, d.vy = (0.0, 0.0) if d.gentle else (vx, vy)
        d.spin = 0.0 if d.gentle else max(-900, min(900, vx * 0.45))
        if abs(vx) > 50:
            d.dir = 1 if vx > 0 else -1
        d.impact = 0.0
        d.mode = 'fly'
        if d.gentle:
            self.ctrl.place_stick(d)

    def paintEvent(self, e):
        d = self.dog
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        dpr = self.devicePixelRatioF()
        pm = d.pixmap(d.size, dpr)
        w, h = pm.width() / dpr, pm.height() / dpr
        cx, cy = self.W / 2, self.B + self.L + self.S / 2
        if d.mode == 'held':
            p.translate(cx, cy - h / 2); p.rotate(d.angle)
            p.drawPixmap(QPointF(-w / 2, 0), pm)
        elif d.mode in ('fly',) + CLIMBING:
            p.translate(cx, cy); p.rotate(d.angle if d.mode == 'fly' else 0)
            p.drawPixmap(QPointF(-w / 2, -h / 2), pm)
        else:
            p.translate(cx, cy + h / 2)
            sq = d.squash
            p.scale(1 + (1 - sq) * 0.6, sq)
            p.drawPixmap(QPointF(-w / 2, -h), pm)
        p.resetTransform()
        top = cy - h / 2
        font = QFont('Gmarket Sans TTF Medium'); font.setPixelSize(self.fpx)
        p.setFont(font)
        fm = QFontMetricsF(font)
        if d.mode == 'ground':
            if d.sweat and d.pose == 'run':           # 입체 물방울 3개가 머리 뒤에서 톡톡 튀어 뒤로 떨어짐
                for j in range(3):
                    t = (d.t * 1.6 + j / 3) % 1.0
                    draw_drop(p, cx + d.dir * (w * 0.12 - w * 0.42 * t), top + h * 0.12 - h * 0.25 * t + h * 0.6 * t * t,
                              max(6.0, h * 0.08), -d.dir * (25 + 50 * t), 1.0 if t < 0.6 else (1 - t) / 0.4)
            if d.pose == 'sleep':
                p.setPen(QColor(90, 110, 160))
                p.drawText(QPointF(cx + w * 0.2, top - 2), 'z' * (1 + int(d.t * 1.5) % 3))
            if d.pose == 'dizzy':
                f3 = QFont(font); f3.setPixelSize(max(8, int(self.fpx * 0.9))); p.setFont(f3)
                for i in range(3):
                    a = d.t * 5 + i * 2.094
                    p.drawText(QPointF(cx + math.cos(a) * w * 0.28 - 5, top + 6 + math.sin(a) * 4), '⭐')
                p.setFont(font)
        # 이름표
        mode = self.ctrl.s.get('label', 'always')
        show_label = mode == 'always' or (mode == 'hover' and (d.hover or d.mode == 'held'))
        ly = max(self.B, top - (self.fpx + 6) - 3) if d.mode in ('ground', 'wall') else self.B
        if d.mode == 'ceil':                                   # 천장에선 위가 화면 밖이라 이름표를 아래에
            ly = min(cy + h / 2 + 3, self.height() - self.fpx - 7)
        if show_label:
            text = d.label(self.ctrl.stats)
            tw = fm.horizontalAdvance(text) + self.fpx
            th = self.fpx + 6
            r = QRectF(cx - tw / 2, ly, tw, th)
            path = QPainterPath(); path.addRoundedRect(r, th / 2, th / 2)
            p.fillPath(path, QColor(255, 255, 255, 225))
            p.setPen(QColor(0, 0, 0, 40)); p.drawPath(path)
            p.setPen(QColor(50, 50, 60))
            p.drawText(r, Qt.AlignCenter, text)
        # 경고 말풍선
        if d.bubble and d.bubble_t > 0:
            fb = QFont('Gmarket Sans TTF Bold'); fb.setPixelSize(self.fpx + 1); p.setFont(fb)
            fmb = QFontMetricsF(fb)
            tw = fmb.horizontalAdvance(d.bubble) + self.fpx * 1.2
            th = self.fpx + 9
            by = (ly - th - 6) if show_label else (ly - th + self.fpx)
            by = max(1, by)
            r = QRectF(cx - tw / 2, by, tw, th)
            path = QPainterPath(); path.addRoundedRect(r, 8, 8)
            tail = QPainterPath(); tail.moveTo(cx - 5, r.bottom() - 1); tail.lineTo(cx + 5, r.bottom() - 1); tail.lineTo(cx, r.bottom() + 6)
            bump = 1 + 0.08 * max(0.0, math.sin(min(1.0, (5 - d.bubble_t) * 3) * math.pi))
            p.save(); p.translate(cx, by + th / 2); p.scale(bump, bump); p.translate(-cx, -(by + th / 2))
            p.fillPath(path, QColor(255, 236, 120)); p.fillPath(tail, QColor(255, 236, 120))
            p.setPen(QColor(150, 110, 0)); p.drawPath(path)
            p.setPen(QColor(90, 60, 0)); p.drawText(r, Qt.AlignCenter, d.bubble)
            p.restore()
        p.end()


# ---------- 전체 관리 ----------
class Ctrl:
    def __init__(self, settings):
        global SCR
        self.s = settings
        SCR = Screens()
        self.stats = Stats(settings)
        a = SCR.primary
        floor = a.bottom() + 1
        keys = list(self.s['dogs'])
        self.dogs = [Dog(k, a.left() + a.width() * (0.2 + 0.6 * (i + 0.5) / len(keys)), floor, self) for i, k in enumerate(keys)]
        self.wins = [DogWin(self, d) for d in self.dogs]
        self.wlist, self.wlist_t = [], 0.0
        self.perch_check = 0.0
        self.user_hidden = False
        self.alert_hot = {}           # metric -> 넘은 지 몇 초
        self.alert_last = {}          # metric -> 마지막 알림 시각
        self.ev_fired = set()         # 이미 띄운 일정 알림
        self.snoozes = []             # (다시 알릴 시각, 일정)
        self.popups = []
        self.last = time.perf_counter()
        for d in self.dogs:
            d.py = floor - d.dims()[1] / 2
        for w in self.wins:
            w.place()
        self.apply_visibility()
        for s in QGuiApplication.screens():
            pass
        app = QGuiApplication.instance()
        app.screenAdded.connect(lambda *_: SCR.refresh())
        app.screenRemoved.connect(lambda *_: self.screens_changed())
        self.tick = QTimer(); self.tick.timeout.connect(self.step); self.tick.start(33)
        self.slow = QTimer(); self.slow.timeout.connect(self.every_second); self.slow.start(1000)

    def screens_changed(self):
        SCR.refresh()
        for d in self.dogs:                     # 사라진 모니터에 있던 강아지는 주 모니터로
            if not SCR.at(d.px, d.py):
                a = SCR.primary
                d.px = a.left() + a.width() * random.uniform(0.2, 0.8)
                d.py = a.top() + 50
                d.drop()

    def resize_all(self):
        for w in self.wins:
            w.resize_for()

    def apply_visibility(self):
        for d, w in zip(self.dogs, self.wins):
            vis = d.cfg['show'] and not self.user_hidden and not d.fs_hidden
            if vis != w.isVisible():
                w.setVisible(vis)

    def call_all(self):
        for d in self.dogs:
            if (d.mode == 'ground' and d.perch) or d.mode in CLIMBING:
                d.drop()

    def every_second(self):
        SCR.refresh()                           # 작업표시줄이 늦게 생기거나 옮겨져도 바닥을 맞춤(켤 때 한 번만 읽으면 화면 끝에 섬)
        st = self.stats
        st.read()
        fs = fullscreen_rect() if self.s.get('hide_fullscreen', True) else None
        for d in self.dogs:
            d.fs_hidden = bool(fs and fs[0] <= d.px < fs[2] and fs[1] <= d.py < fs[3])
        self.apply_visibility()
        for w in self.wins:
            if w.isVisible():
                user32.SetWindowPos(int(w.winId()), -1, 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0010)
        self.check_alerts()
        self.check_events()
        if tray:
            bat = '' if st.bat is None else f'  배터리 {st.bat:.0f}%' + (' 충전 중' if st.plug else '')
            tray.setToolTip(f'CPU {st.cpu_now:.0f}%  메모리 {st.mem:.0f}%{bat}')

    def check_alerts(self):
        st, A = self.stats, self.s['alerts']
        now = time.time()
        cond = {
            'cpu': A['cpu']['on'] and st.cpu_now >= A['cpu']['value'],
            'mem': A['mem']['on'] and st.mem >= A['mem']['value'],
            'bat': A['bat']['on'] and st.bat is not None and not st.plug and st.bat <= A['bat']['value'],
        }
        text = {'cpu': f'멍! CPU {st.cpu_now:.0f}%', 'mem': f'멍! 메모리 {st.mem:.0f}%',
                'bat': f'낑… 배터리 {st.bat if st.bat is not None else 0:.0f}%'}
        need = {'cpu': 8, 'mem': 5, 'bat': 1}                     # 이만큼 계속 넘어야 알림
        for m, on in cond.items():
            self.alert_hot[m] = self.alert_hot.get(m, 0) + 1 if on else 0
            if self.alert_hot[m] >= need[m] and now - self.alert_last.get(m, 0) > 300:
                dogs = [d for d in self.dogs if d.metric == m and d.cfg['show']]
                if dogs:
                    self.alert_last[m] = now
                    for d in dogs:
                        d.bubble, d.bubble_t = text[m], 5.0

    def check_events(self):
        now = datetime.now()
        due = calendar_ui.due(self.s.get('events', []), now, int(self.s.get('remind_min', 10)), self.ev_fired)
        for kind, ev, mins in sorted(due, key=lambda x: x[0] == 'now'):     # 정시 알림 말풍선이 미리 알림에 덮이지 않게 나중에
            if kind == 'pre':
                self.event_bubble(ev, f'⏰ {mins}분 뒤! {calendar_ui.short(ev["text"])}', 15.0)
            else:
                self.event_alert(ev, ev['time'])
        for item in [x for x in self.snoozes if x[0] <= now]:
            self.snoozes.remove(item)
            self.event_alert(item[1], f'{now:%H:%M}')

    def event_dogs(self, ev):
        """일정을 알려 줄 펫들: 'all'이면 보이는 펫 모두, 아니면 그 펫 (안 보이거나 없으면 보이는 첫 펫)"""
        dogs = [d for d in self.dogs if d.cfg['show'] and d.mode != 'held']
        pet = ev.get('pet', 'all')
        if pet == 'all':
            return dogs
        one = [d for d in dogs if d.kind == pet]
        return one or dogs[:1]

    def event_bubble(self, ev, text, sec):
        for d in self.event_dogs(ev):
            d.bubble, d.bubble_t = text, sec

    def event_alert(self, ev, when):
        dogs = self.event_dogs(ev)
        for i, d in enumerate(dogs):
            d.bubble, d.bubble_t = f'⏰ {calendar_ui.short(ev["text"])} 시간!', 30.0
            if d.perch or d.mode in CLIMBING:
                d.drop()
            l, _, r, _ = SCR.nearest(d.px, d.py)['a']
            d.goto = (l + r) / 2 + (i - (len(dogs) - 1) / 2) * d.size * 1.4     # 여럿이면 나란히
            d.think = 0
        def snooze(e):
            self.snoozes.append((datetime.now() + timedelta(minutes=5), e))
        who = '모두' if ev.get('pet', 'all') == 'all' else (dogs[0].title if dogs else '')
        pop = calendar_ui.AlertPopup(ev, when, snooze, who=who, char=dogs[0].char if dogs and len(dogs) == 1 else None)
        pop.destroyed.connect(lambda *_: self.popups.remove(pop) if pop in self.popups else None)
        self.popups.append(pop)
        pop.show_center()

    def add_pet(self):
        if len(self.dogs) >= MAX_PETS:
            return None
        n = 4
        while f'p{n}' in self.s['dogs']:
            n += 1
        used = {d.char for d in self.dogs}
        char = next((c for c in chars() if c not in used), 'shiba')
        size = round(sum(d.size for d in self.dogs) / len(self.dogs)) if self.dogs else 60
        key = f'p{n}'
        self.s['dogs'][key] = dict(NEW_PET, char=char, size=size)
        a = SCR.primary
        d = Dog(key, a.left() + a.width() * random.uniform(0.3, 0.7), a.bottom() + 1, self)
        d.py = a.top() + d.dims()[1]
        d.drop(0, 0, 'para' if d.para_f else None)            # 낙하산 타고 내려옴
        d.bubble, d.bubble_t = '안녕!', 3.0
        self.dogs.append(d); self.wins.append(DogWin(self, d))
        self.wins[-1].place(); self.apply_visibility()
        self.save()
        return d

    def remove_pet(self, d):
        if len(self.dogs) <= 1 or d not in self.dogs:
            return False
        i = self.dogs.index(d)
        w = self.wins.pop(i); self.dogs.pop(i)
        w.hide(); w.deleteLater()
        del self.s['dogs'][d.kind]
        for ev in self.s.get('events', []):                    # 그 펫 일정은 모두에게
            if ev.get('pet') == d.kind:
                ev['pet'] = 'all'
        self.save()
        return True

    def windows(self):
        now = time.perf_counter()
        if now - self.wlist_t > 0.15:
            self.wlist, self.wlist_t = top_windows(), now
        return self.wlist

    # --- 매 프레임 ---
    def step(self):
        now = time.perf_counter()
        dt = min(0.05, now - self.last); self.last = now
        if self.user_hidden:
            return
        self.perch_check -= dt
        check_perch = self.perch_check <= 0
        if check_perch:
            self.perch_check = 0.3
        cross = self.s.get('cross_monitor', True)
        for d in self.dogs:
            d.t += dt
            d.squash += (1 - d.squash) * min(1.0, dt * 9)
            if d.bubble_t > 0:
                d.bubble_t -= dt
            w, h = d.dims()
            if d.mode == 'held':
                c = QCursor.pos()
                old = d.px
                d.px, d.py = c.x(), c.y() + h / 2 - 4
                vx = (d.px - old) / max(dt, 1e-3)
                d.swing += (max(-30, min(30, -vx * 0.03)) - d.swing) * min(1.0, dt * 8)
                d.angle = d.swing
                continue
            if d.mode == 'fly':
                self.fly(d, dt, w, h, cross)
                continue
            if d.mode in CLIMBING:
                self.climb(d, dt, w, h)
                continue
            self.ground(d, dt, check_perch, cross)
        g = [d for d in self.dogs if d.mode == 'ground' and d.cfg['show']]
        for i in range(len(g)):
            for j in range(i + 1, len(g)):
                a, b = g[i], g[j]
                same = (a.perch is None and b.perch is None) or (a.perch and b.perch and a.perch[0] == b.perch[0])
                if not same or abs(a.py - b.py) > 40 or a.goto is not None or b.goto is not None:
                    continue
                if abs(a.px - b.px) < 20 * (a.size + b.size) / 60:
                    left, right = (a, b) if a.px < b.px else (b, a)
                    if left.dir == 1 and left.pose in MOVING:
                        left.dir = -1
                    if right.dir == -1 and right.pose in MOVING:
                        right.dir = 1
        mode = self.s.get('label', 'always')
        for w in self.wins:
            if not w.isVisible():
                continue
            d = w.dog
            w.place()
            key = (d.frame(), d.dir, d.mode, round(d.angle), round(d.squash, 2), d.pose, d.sweat,
                   d.label(self.stats) if mode != 'hidden' else '', d.hover, d.bubble if d.bubble_t > 0 else '',
                   int(d.t * 6) if d.pose in ('sleep', 'dizzy') or d.bubble_t > 0 else 0, int(d.t * 24) if d.sweat and d.pose == 'run' else 0, round(d.puff, 2), d.size, mode)
            if key != getattr(w, '_key', None):        # 바뀐 게 있을 때만 다시 그림
                w._key = key
                w.update()

    def ground(self, d, dt, check_perch, cross):
        if d.lock > 0:
            d.lock -= dt
        d.think -= dt
        if d.think <= 0:
            d.think = 2.0 + random.random()
            d.brain(self.stats)
        if d.queue:
            pose, left = d.queue[0]
            d.pose = pose
            if left is not None:
                left -= dt
                if left <= 0:
                    d.queue.pop(0)
                else:
                    d.queue[0] = (pose, left)
            else:
                d.queue.pop(0)
        w, h = d.dims()
        scr = SCR.nearest(d.px, d.py)
        sl, st_, sr, sb = scr['a']
        floor, lo, hi = sb, sl + w / 2, sr - w / 2
        if d.perch:
            if not self.s.get('perch', True):
                d.drop(); return
            hw, pl, pt = d.perch
            if check_perch:
                ok = window_alive(hw)
                if ok:
                    l, t, r, b = frame_rect(hw)
                    d.px += l - pl
                    d.perch = (hw, l, t)
                    d.perch_r = r
                    top_s = SCR.nearest(d.px, t)['g'][1]
                    ok = t - h > top_s - 5 and visible_at(hw, d.px, t + 4)
                if not ok:
                    d.drop(); return
            hw, pl, pt = d.perch
            floor, lo, hi = pt, pl + w / 2, d.perch_r - w / 2
            d.perch_time += dt
        if d.goto is not None and d.pose in MOVING and abs(d.px - d.goto) < 25:
            d.goto = None                              # 도착: 앉아서 말풍선 (방향이 틀어져도 brain이 2~3초마다 다시 맞춤)
            d.queue, d.want = [], ''
            d.go('sit'); d.think = 6.0
        if d.pose in MOVING:
            d.px += d.dir * d.speed * (d.size / 60) * dt
            if d.px < lo or d.px > hi:
                edge = lo if d.px < lo else hi
                if d.perch:
                    if random.random() < 0.35:
                        d.drop(d.dir * 160, -380); return
                    d.px = max(lo, min(hi, d.px)); d.dir *= -1
                else:
                    nxt = self.neighbor(scr, d.dir, floor) if cross else None
                    if nxt is None:
                        d.px = max(lo, min(hi, d.px))
                        if self.can_climb(d):
                            self.start_climb(d, scr, w); return
                        d.dir *= -1
                    else:
                        nf = nxt['a'][3]
                        if abs(nf - floor) > 3:              # 바닥 높이가 다르면 폴짝
                            up = max(0.0, floor - nf)
                            d.drop(d.dir * 230, -(math.sqrt(2 * GRAVITY * (up + h * 0.6)) + 120))
                            return
                        # 같은 높이면 그냥 걸어서 넘어감
            elif d.goto is None and random.random() < dt * 0.04:
                d.dir *= -1
        if d.perch and d.perch_time > 90 + hash(d.kind) % 60 and d.lock <= 0 and random.random() < dt * 0.05:
            d.drop(d.dir * 150, -350); return
        d.py = floor - h / 2

    def neighbor(self, scr, direction, floor):
        """걷는 방향 옆에 붙은 모니터"""
        l, t, r, b = scr['g']
        x = r + 2 if direction > 0 else l - 3
        best = None
        for s in SCR.list:
            if s is scr:
                continue
            sl, st_, sr, sb = s['g']
            if sl <= x < sr and st_ < b and sb > t:
                if best is None or abs(s['a'][3] - floor) < abs(best['a'][3] - floor):
                    best = s
        return best

    def fly(self, d, dt, w, h, cross):
        prev_x, prev_y = d.px, d.py
        prev_bottom = d.py + h / 2
        d.vy += GRAVITY * dt
        if d.trick:
            d.trick_t += dt
            if d.trick == 'para' and d.trick_t > 0.3:          # 낙하산 펴짐: 천천히, 살랑살랑
                d.vy = min(d.vy, 85 * d.size / 60)
                d.vx = math.sin(d.trick_t * 2.5) * 35
                d.angle = math.sin(d.trick_t * 2.5) * 9
            elif d.trick == 'super':                           # 비스듬히 날아 내려옴
                d.vy = 300 * d.size / 60
                d.angle = 0
        if d.gentle:
            d.vy = min(d.vy, 650)
        d.px += d.vx * dt
        d.py += d.vy * dt
        d.angle += d.spin * dt
        home = SCR.nearest(prev_x, prev_y)
        # 벽: 모니터 밖으로 나가면 튕김 (넘나들기 끄면 지금 모니터가 벽)
        inside = SCR.at(d.px, d.py) if cross else (home if SCR.at(d.px, d.py) is home else None)
        if inside is None:
            ok_x = (SCR.at(d.px, prev_y) if cross else (home if SCR.at(d.px, prev_y) is home else None))
            ok_y = (SCR.at(prev_x, d.py) if cross else (home if SCR.at(prev_x, d.py) is home else None))
            if ok_y is not None and ok_x is None:
                if cross and d.vy < 0 and SCR.for_x(d.px, d.py) is not None:
                    d.px = prev_x                    # 옆 모니터가 더 높으면 벽을 타고 올라가 넘어감
                elif d.gentle or not self.stick(d, 'wall', 1 if d.vx > 0 else -1, abs(d.vx)):
                    d.px, d.vx, d.spin = prev_x, -d.vx * 0.6, -d.spin * 0.6
                else:
                    return
            elif ok_x is not None and ok_y is None:
                d.py, d.vy = prev_y, abs(d.vy) * 0.4 if d.vy < 0 else -abs(d.vy) * 0.3
            else:
                d.px, d.py = prev_x, prev_y
                d.vx, d.vy = -d.vx * 0.6, abs(d.vy) * 0.4 if d.vy < 0 else 0
        scr = SCR.nearest(d.px, d.py)
        l, t, r, b = scr['g']
        rad = max(w, h) / 2
        if not cross or not self.neighbor_at(scr, -1, d.py):
            if d.px - rad < l:
                if cross and d.vy < 0 and SCR.for_x(l - 3, d.py) is not None:
                    d.px = l + rad                   # 옆 모니터가 더 높음: 올라가는 중이면 벽에 붙어 계속 올라감
                elif not d.gentle and self.stick(d, 'wall', -1, abs(d.vx)):
                    return
                else:
                    d.px, d.vx, d.spin = l + rad, abs(d.vx) * 0.6, -d.spin * 0.6
        if not cross or not self.neighbor_at(scr, 1, d.py):
            if d.px + rad > r:
                if cross and d.vy < 0 and SCR.for_x(r + 2, d.py) is not None:
                    d.px = r - rad
                elif not d.gentle and self.stick(d, 'wall', 1, abs(d.vx)):
                    return
                else:
                    d.px, d.vx, d.spin = r - rad, -abs(d.vx) * 0.6, -d.spin * 0.6
        if d.py - h / 2 < t and not SCR.at(d.px, t - 5):
            if not d.gentle and self.stick(d, 'ceil', d.dir, abs(d.vy)):   # 스스로 떨어질 땐(gentle) 안 붙음
                return
            d.py, d.vy = t + h / 2, abs(d.vy) * 0.4
        if abs(d.vx) > 30 and d.trick != 'para':              # 낙하산은 좌우로 흔들려도 방향 그대로
            d.dir = 1 if d.vx > 0 else -1
        bottom = d.py + h / 2
        if d.vy <= 0:
            return
        floor, perch = scr['a'][3], None
        if self.s.get('perch', True):
            for hw, wl, wt, wr, wb in self.windows():
                if prev_bottom <= wt + 2 and bottom >= wt and wl + 10 <= d.px <= wr - 10:
                    top_s = SCR.nearest(d.px, wt)['g'][1]
                    if wt - h > top_s - 5 and wt < floor and visible_at(hw, d.px, wt + 4):
                        floor, perch = wt, (hw, wl, wt)
                        d.perch_r = wr
        if bottom < floor:
            return
        d.impact = max(d.impact, d.vy)
        if d.vy > 700 and not d.gentle:
            d.vy = -d.vy * 0.35
            d.vx *= 0.6
            d.spin *= 0.4
            d.angle = 0
            d.squash = 0.65
            d.py = floor - h / 2
            return
        d.py = floor - h / 2
        d.land(perch)

    # --- 벽 · 천장 ---
    def can_climb(self, d):
        if self.s.get('climb', 'all') == 'off' or not d.climb_f or d.lock > 0:
            return False
        p = {'calm': 0.25, 'normal': 0.45, 'lively': 0.65}[self.s.get('activity', 'normal')]
        return random.random() < p

    def start_climb(self, d, scr, w):
        d.mode, d.side, d.dir = 'wall', d.dir, d.dir
        d.queue, d.pose, d.climb_t, d.armed = [], 'walk', 0.0, True
        w2, h2 = d.dims()
        sl, st_, sr, sb = scr['a']
        d.px = sr - w2 / 2 if d.side > 0 else sl + w2 / 2
        d.py = sb - h2 / 2

    STICK_MAX = 1400            # 이보다 세게 부딪히면 붙지 않고 튕김
    STICK_CHANCE = 0.25         # 날려서 부딪혔을 때 붙을 확률(나머지는 튕김), 살짝 놓을 땐 항상 붙음

    def stick(self, d, where, side, speed):
        """던진 강아지가 벽·천장에 닿음: 붙으면 True"""
        mode = self.s.get('climb', 'all')
        if (mode == 'off' or not d.climb_f or speed > self.STICK_MAX
                or (where == 'ceil' and (mode != 'all' or not d.ceil_f))
                or (speed > 0 and not d.stick_ok)):
            return False
        scr = SCR.nearest(d.px, d.py)
        sl, st_, sr, sb = scr['a']
        d.mode, d.side, d.dir = where, side, (side if where == 'wall' else (side or 1))
        d.vx = d.vy = d.spin = d.angle = 0.0
        d.queue, d.pose, d.climb_t, d.armed = [], 'walk', 0.0, False
        w2, h2 = d.dims()
        if where == 'wall':
            d.px = sr - w2 / 2 if side > 0 else sl + w2 / 2
            d.py = max(st_ + h2 / 2, min(sb - h2 / 2, d.py))
        else:
            d.px = max(sl + w2 / 2, min(sr - w2 / 2, d.px))
            d.py = st_ + h2 / 2
        d.squash = 0.8
        return True

    def place_stick(self, d):
        """살짝 놓은 곳이 바깥 벽·천장 가까이면 붙음"""
        scr = SCR.nearest(d.px, d.py)
        sl, st_, sr, sb = scr['a']
        w, h = d.dims()
        near = 30 + w / 2
        if d.py - h / 2 - st_ < 30 and SCR.at(d.px, st_ - 5) is None:
            self.stick(d, 'ceil', d.dir, 0)
        elif sr - d.px < near and SCR.at(sr + 2, d.py) is None:
            self.stick(d, 'wall', 1, 0)
        elif d.px - sl < near and SCR.at(sl - 3, d.py) is None:
            self.stick(d, 'wall', -1, 0)

    def startle(self, d, w, h):
        """벽·천장에 있을 때 마우스가 가까이 오면 깜짝 놀라 떨어짐 (클릭을 가리지 않게)"""
        c = QCursor.pos()
        dist, near = math.hypot(c.x() - d.px, c.y() - d.py), max(w, h) * 0.5 + 45
        if not d.armed:                                    # 방금 붙인 직후: 마우스가 한 번 멀어지면 그때부터 놀람
            d.armed = dist > near + 40
            return False
        if dist < near:
            d.bubble, d.bubble_t = '깜짝!', 1.2
            d.drop(-d.side * 120 if d.mode == 'wall' else 0, -60 if d.mode == 'wall' else 0)
            return True
        return False

    def trick_drop(self, d, vx, vy, where):
        """벽·천장에서 스스로 떨어질 때: 설정에 따라 묘기 하나를 무작위로"""
        t = None
        if self.s.get('trick', True) and (where == 'ceil' or self.s.get('trick_from', 'ceil') == 'both'):
            pick = random.choice([None, 'para', 'super', 'flip'])
            if pick == 'para' and d.para_f:
                t = pick
            elif pick == 'super' and d.super_f is not None:
                t = pick
                scr = SCR.nearest(d.px, d.py)['a']
                vx = (1 if d.px < (scr[0] + scr[2]) / 2 else -1) * 260 * d.size / 60
                d.dir = 1 if vx > 0 else -1
            elif pick == 'flip':
                t = pick
        d.drop(vx, vy, t)

    @staticmethod
    def pull(d, frames, fps, phase):
        """그림 한 바퀴에 두 번 '쭉 당기는' 순간에만 빨리 가고 발 옮길 땐 거의 멈춤(평균 1배).
        phase = 2*(당기는 순간이 한 바퀴의 몇 %인지) - 0.5, info.json에 그림마다 적음"""
        if phase is None:
            return 1.0
        u = (d.t * fps / len(frames)) % 1.0
        return 1 - 0.9 * math.cos(2 * math.pi * (2 * u - phase))

    def climb(self, d, dt, w, h):
        if self.startle(d, w, h):
            return
        scr = SCR.nearest(d.px, d.py)
        sl, st_, sr, sb = scr['a']
        k = d.size / 60
        mode = self.s.get('climb', 'all')
        d.climb_t += dt
        if d.mode == 'wall':
            d.px = sr - w / 2 if d.side > 0 else sl + w / 2
            d.py -= 34 * k * dt * self.pull(d, d.climb_f, d.climb_fps, d.climb_pull)
            edge_x = sr + 2 if d.side > 0 else sl - 3
            if SCR.at(edge_x, d.py) is not None:          # 옆 모니터가 나오면 그쪽으로 폴짝
                d.drop(d.side * 200, -250); return
            if random.random() < dt * 0.025:               # 힘 빠지면 떨어짐
                self.trick_drop(d, -d.side * 60, 0, 'wall'); return
            if d.py - h / 2 <= st_:
                if mode == 'all' and d.ceil_f and SCR.at(d.px, st_ - 5) is None:
                    d.mode, d.dir, d.climb_t = 'ceil', -d.side, 0.0
                    w2, h2 = d.dims()
                    d.px = sr - w2 / 2 - 4 if d.side > 0 else sl + w2 / 2 + 4
                    d.py = st_ + h2 / 2
                else:
                    self.trick_drop(d, -d.side * 150, -100, 'wall')
            return
        # 천장
        d.py = st_ + h / 2
        d.px += d.dir * 28 * k * dt * self.pull(d, d.ceil_f, d.ceil_fps, d.ceil_pull)
        if (SCR.at(d.px, st_ - 5) is not None or random.random() < dt * 0.06
                or d.px - w / 2 < sl or d.px + w / 2 > sr or (d.dir > 0 and d.px > sr - 150)):
            self.trick_drop(d, d.dir * 80, 0, 'ceil')      # 오른쪽 위 닫기 버튼 쪽 구석은 피함

    def neighbor_at(self, scr, direction, y):
        l, t, r, b = scr['g']
        x = r + 2 if direction > 0 else l - 3
        return SCR.at(x, y) is not None


tray = None


def main():
    global tray
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    from settings_ui import load_fonts
    load_fonts()
    if '--after-update' in sys.argv:                 # 자동 업데이트로 다시 켜짐: 옛 판이 끝나길 기다림
        try:
            old = int(sys.argv[sys.argv.index('--after-update') + 1])
            for _ in range(100):
                if not psutil.pid_exists(old):
                    break
                time.sleep(0.15)
        except (ValueError, IndexError):
            pass
    # 이미 켜져 있으면 설정 창만 열라고 알리고 끝냄
    sock = QLocalSocket()
    sock.connectToServer(APP_KEY)
    if sock.waitForConnected(300):
        sock.write(b'show'); sock.flush(); sock.waitForBytesWritten(300)
        return
    QLocalServer.removeServer(APP_KEY)
    server = QLocalServer()
    server.listen(APP_KEY)
    if FROZEN and not ORG:                           # 이미 켜진 게 없을 때만(받는 중인 임시 폴더를 지우지 않게)
        threading.Thread(target=updater.cleanup, args=(BASE,), daemon=True).start()   # 옮겨 둔 옛 파일 지우기

    s = load_settings()
    set_autostart(s.get('autostart', False))
    ctrl = Ctrl(s)
    ctrl.integrity, ctrl.version = 'checking', APP_VERSION
    ctrl.open_url, ctrl.request_url, ctrl.donate_url = open_url, REQUEST_URL, DONATE_URL
    def _check():                                   # 파일 60MB 해시 → 화면 멈추지 않게 따로
        ctrl.integrity = verify.check(BASE, FROZEN)
    threading.Thread(target=_check, daemon=True).start()

    from settings_ui import SettingsWindow
    from help_ui import HelpWindow, TourWindow
    win = {'w': None, 'help': None, 'tour': None, 'cal': None}

    def open_calendar():
        if win['cal'] is None:
            win['cal'] = calendar_ui.CalendarWindow(ctrl, lambda: save_settings(ctrl.s))
        win['cal'].show_center()

    def open_help():
        if win['help'] is None:
            win['help'] = HelpWindow(ctrl)
        win['help'].show_center()

    def open_settings():
        if win['w'] is None:
            win['w'] = SettingsWindow(ctrl, save_settings, set_autostart, KIND_NAME, METRICS, chars(), open_help)
        win['w'].show_center()

    def set_char(dog, ch):
        dog.cfg['char'] = ch
        dog.load_char(ch)
        dog.bubble, dog.bubble_t = '짠! 바뀌었어요', 2.5
        ctrl.resize_all(); ctrl.apply_visibility()
        save_settings(ctrl.s)
        if win['w'] is not None:
            for card in win['w'].cards:
                card.sync_char()
    ctrl.set_char, ctrl.open_settings, ctrl.open_help = set_char, open_settings, open_help
    ctrl.open_calendar = open_calendar
    ctrl.max_pets = MAX_PETS
    ctrl.save = lambda: save_settings(ctrl.s)
    ctrl.char_list, ctrl.kind_names = chars(), KIND_NAME

    def tour_done(autostart=None):
        ctrl.s['tour_done'] = True
        if autostart is not None:                   # 둘러보기 마지막 장의 체크
            ctrl.s['autostart'] = autostart
            set_autostart(autostart)
        save_settings(ctrl.s)

    def on_conn():
        c = server.nextPendingConnection()
        if c:
            open_settings()
    server.newConnection.connect(on_conn)

    tray = QSystemTrayIcon(QIcon(os.path.join(RES, 'sprites', 'shiba', '08.png')))
    menu = QMenu()
    a_ver = QAction(verify.LABEL['checking'][0], menu)
    a_ver.triggered.connect(lambda: open_url(verify.OFFICIAL_URL))
    menu.addAction(a_ver); menu.addSeparator()
    def upd_ver():
        a_ver.setText(f"{verify.LABEL[ctrl.integrity][0]} v{APP_VERSION}"
                      + (' — 공식 링크 열기' if ctrl.integrity in ('modified', 'unofficial') else ''))
        a_ver.setEnabled(ctrl.integrity in ('modified', 'unofficial'))
    menu.aboutToShow.connect(upd_ver)
    menu.addAction('📅 일정', open_calendar)
    if not ORG:                                     # 기관용 판은 업데이트 확인 자체가 없음
        # --- 자동 업데이트 ---
        upd = {'busy': False, 'ready': None, 'msg': None, 'manual': False, 'failed': set()}
        log_dir = os.path.dirname(SETTINGS)

        def upd_log(t):
            try:
                os.makedirs(log_dir, exist_ok=True)
                open(os.path.join(log_dir, 'update.log'), 'a', encoding='utf-8').write(f'{time.strftime("%Y-%m-%d %H:%M:%S")} {t}\n')
            except Exception:
                pass

        def upd_check(manual=False):
            if upd['busy'] or upd['ready']:
                return
            if not FROZEN:
                if manual:
                    tray.showMessage('PC 상태 펫', '소스로 실행 중이라 업데이트는 exe 판에서만 돼요.')
                return
            upd['busy'], upd['manual'] = True, manual
            def work():
                try:
                    ver, url = updater.latest()
                    mine = os.environ.get('PCPET_FAKE_VERSION', APP_VERSION)
                    if not updater.newer(mine, ver) or ver in upd['failed']:
                        upd['msg'] = ('latest', ver); return
                    upd_log(f'새 판 {ver} 받는 중 (지금 {mine})')
                    root, work_dir = updater.prepare(BASE, url, log_dir)
                    upd['ready'] = (ver, root, work_dir)
                except Exception as e:
                    upd['msg'] = ('error', str(e)); upd_log(f'업데이트 실패: {e!r}')
                    if 'ver' in locals():
                        upd['failed'].add(ver)                 # 같은 판은 이번에 다시 안 받음
                finally:
                    upd['busy'] = False
            threading.Thread(target=work, daemon=True).start()

        def upd_poll():
            m, upd['msg'] = upd['msg'], None
            if m and upd['manual']:
                tray.showMessage('PC 상태 펫', f'지금이 최신 판이에요 (v{APP_VERSION}).' if m[0] == 'latest'
                                 else '업데이트를 확인하지 못했어요. 인터넷 연결을 확인해 주세요.')
            if upd['ready']:
                ver, root, work_dir = upd['ready']; upd['ready'] = None
                for d in ctrl.dogs:
                    d.bubble, d.bubble_t = f'새 판 v{ver}로 바꿀게요!', 4.0
                tray.showMessage('PC 상태 펫 업데이트', f'v{ver}로 바꾸고 다시 켜요. 설정·일정은 그대로예요.')
                def go():
                    try:
                        save_settings(ctrl.s)
                        updater.swap(BASE, root)
                        upd_log(f'v{ver} 파일 바꿈 → 다시 켬')
                        updater.restart(BASE, os.getpid())
                        app.quit()
                    except Exception as e:
                        upd_log(f'적용 실패(옛 판 그대로): {e!r}')
                        upd['failed'].add(ver)
                QTimer.singleShot(3500, go)
        upd_timer = QTimer(); upd_timer.timeout.connect(upd_poll); upd_timer.start(1000)
        auto = lambda: upd_check() if ctrl.s.get('auto_update', True) else None
        QTimer.singleShot(int(os.environ.get('PCPET_UPDATE_DELAY', '20')) * 1000, auto)
        upd_every = QTimer(); upd_every.timeout.connect(auto); upd_every.start(6 * 3600 * 1000)
        ctrl._upd_timers = (upd_timer, upd_every)

    a_set = QAction('설정 열기', menu); a_set.triggered.connect(open_settings); menu.addAction(a_set)
    a_help = QAction('사용법', menu); a_help.triggered.connect(open_help); menu.addAction(a_help)
    menu.addAction('💡 개발 요청 남기기', lambda: open_url(REQUEST_URL))
    menu.addAction('🐾 같이 후원하기 (유기동물 간식 나눔)', lambda: open_url(DONATE_URL))
    if not ORG:
        a_auto = QAction('🔄 자동 업데이트', menu, checkable=True); a_auto.setChecked(ctrl.s.get('auto_update', True))
        def set_auto(on):
            ctrl.s['auto_update'] = on; save_settings(ctrl.s)
        a_auto.toggled.connect(set_auto); menu.addAction(a_auto)
        menu.addAction('업데이트 확인', lambda: upd_check(manual=True))
    a_call = QAction('모두 바닥으로 부르기', menu); a_call.triggered.connect(ctrl.call_all); menu.addAction(a_call)
    hide = QAction('잠시 숨기기', menu, checkable=True)
    def toggle_hide(on):
        ctrl.user_hidden = on
        ctrl.apply_visibility()
    hide.toggled.connect(toggle_hide)
    menu.addAction(hide)
    menu.addSeparator()
    quit_a = QAction('끄기', menu); quit_a.triggered.connect(app.quit)
    menu.addAction(quit_a)
    tray.setContextMenu(menu)
    tray.activated.connect(lambda r: open_settings() if r == QSystemTrayIcon.DoubleClick else None)
    tray.setToolTip('PC 상태 펫')
    tray.show()
    def warn_modified():                            # 확인 끝나면 한 번만, 수정된 판일 때만 알림
        if ctrl.integrity == 'checking':
            QTimer.singleShot(1000, warn_modified)
        elif ctrl.integrity == 'modified':
            tray.showMessage('PC 상태 펫 — 수정된 판', verify.LABEL['modified'][1], QSystemTrayIcon.Warning, 15000)
    QTimer.singleShot(1000, warn_modified)
    if '--settings' in sys.argv:
        QTimer.singleShot(500, open_settings)
    if not s.get('tour_done'):
        def show_tour():
            win['tour'] = TourWindow(ctrl, open_help, tour_done)
            win['tour'].show_center()
        QTimer.singleShot(1500, show_tour)
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
