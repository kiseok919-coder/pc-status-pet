import sys, os, random, time
os.environ['QT_QPA_PLATFORM'] = 'offscreen'
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path.insert(0, D); os.chdir(D)
import app as A
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QPoint
qa = QApplication(sys.argv)
class FC:
    @staticmethod
    def pos(): return QPoint(-9999, -9999)
A.QCursor = FC; A.save_settings = lambda s: None; A.fullscreen_rect = lambda: None
s = A.load_settings(); s['cross_monitor'] = False; s['perch'] = False
ctrl = A.Ctrl(s); ctrl.tick.stop(); ctrl.slow.stop()
from settings_ui import SettingsWindow
win = SettingsWindow(ctrl, lambda s: None, lambda on: None, A.KIND_NAME, A.METRICS, A.chars(), lambda: None)
print('chars', A.chars())
def run(sec):
    for i in range(int(sec / 0.033)):
        ctrl.last = time.perf_counter() - 0.033; ctrl.step()
        for d in ctrl.dogs:
            f = d.frame(); assert 0 <= f < len(d.imgs), (d.char, d.mode, d.pose, f)
sl, st, sr, sb = A.SCR.nearest(400, 400)['a']
for ch in A.chars():
    for card in win.cards:                       # 설정 창 콤보로 바꾸기
        card.char_g.btns[ch].click()
    assert all(d.char == ch for d in ctrl.dogs)
    for d in ctrl.dogs:
        assert d.imgs[0].width() > 0, ch
    run(1)
    d = ctrl.dogs[0]
    for pick in ['para', 'super', 'flip']:
        A.random.choice = lambda seq: pick; A.random.random = lambda: 0.0001
        d.mode, d.dir, d.side, d.armed = 'ceil', -1, 1, True; d.px, d.py = 400, st + d.dims()[1] / 2
        run(0.05); A.random.random = lambda: 0.9
        assert d.trick == pick, (ch, pick, d.trick)
        run(6)
    for pose in ['walk', 'run', 'sit', 'lie', 'sleep', 'stretch', 'dizzy', 'shake', 'hero']:
        d.mode, d.pose = 'ground', pose; f = d.frame(); assert 0 <= f < len(d.imgs)
    d.mode = 'wall'; d.frame(); d.mode = 'held'; d.frame(); d.mode = 'ground'
    A.random.random = random.Random(1).random; A.random.choice = random.Random(2).choice
    print(ch, 'ok')
# 설정 저장값과 다시 불러오기
assert s['dogs']['shiba']['char'] == A.chars()[-1]
d0 = A.Dog('shiba', 300, 800, ctrl); assert d0.char == A.chars()[-1]
s['dogs']['shiba']['char'] = 'nope'; d1 = A.Dog('shiba', 300, 800, ctrl); assert d1.char == 'shiba'
print('ALL OK')
