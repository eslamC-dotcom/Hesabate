"""بضاعة على الحساب: بتزوّد اللي على الشخص ليا من غير ما تلمس أي حساب، وبتظهر في كشفه وفي رسالته."""
import sys, os, datetime
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..')); sys.path.insert(0, os.path.dirname(__file__))
from tools.harness import run
ts = lambda s: int(datetime.datetime.fromisoformat(s).replace(tzinfo=datetime.timezone.utc).timestamp() * 1000)
TX = [{'id': 'g1', 't': ts('2026-11-01T10:00:00'), 'type': 'lend', 'amt': 100, 'from': 'a_cash', 'person': 'أبو سيد'}]
BAD = []
SH = os.environ.get('SHOTS')
def txt(pg, sel='#view'): return pg.inner_text(sel)
def sc(pg):
    pg.click('.nav .tab[data-tab="more"]'); pg.wait_for_timeout(200)
    before = txt(pg)
    pg.click('.fab'); pg.wait_for_timeout(300)
    pg.fill('#eAmt', '1200')
    pg.click('[data-act="eType"][data-type="goods"]'); pg.wait_for_timeout(200)
    sheet = txt(pg, '#sheetRoot')
    if 'طلعت من' in sheet or 'الفلوس دخلت' in sheet: BAD.append('بضاعة: لسه بيطلب حساب فلوس')
    pg.click('[data-act="ePersonPick"]:has-text("أبو سيد")'); pg.wait_for_timeout(150)
    pg.fill('#eNote', '3 كراتين شاي')
    if SH: pg.screenshot(path=SH + '/goods_entry.png', full_page=True)
    pg.click('[data-act="eSave"]'); pg.wait_for_timeout(500)
    pg.click('.nav .tab[data-tab="people"]'); pg.wait_for_timeout(300)
    t = txt(pg)
    if '1,300' not in t: BAD.append('الناس: المفروض عليه 1300: ' + t[:300])
    pg.click('.prow:has-text("أبو سيد")'); pg.wait_for_timeout(300)
    sh = txt(pg, '#sheetRoot')
    if 'بضاعة على الحساب' not in sh: BAD.append('صفحة الشخص: مفيش سطر البضاعة: ' + sh[:300])
    if SH: pg.screenshot(path=SH + '/goods_person.png', full_page=True)
    ok = pg.query_selector('[data-act="waStmt"],[data-act="personWa"],[data-act="waOpen"]')
    pg.keyboard.press('Escape')
run(sc, tx=TX)
# كشف الحساب نفسه
def sc2(pg):
    m = pg.evaluate("window.__hs.stmtMsg('أبو سيد','')")
    if 'بضاعة على الحساب: 1,200 ج' not in m or '📝 3 كراتين شاي' not in m or 'الرصيد المتبقي: 1,300 جنيه' not in m: BAD.append('الكشف غلط: ' + m)
    if m.count('🔹') != 1: BAD.append('الكشف: لازم 🔹 واحدة بس: ' + m)
run(sc2, tx=TX + [{'id': 'g2', 't': ts('2026-11-02T10:00:00'), 'type': 'goods', 'amt': 1200, 'person': 'أبو سيد', 'note': '3 كراتين شاي'}], path='index.html?__test=1')
print('FAIL: ' + '; '.join(BAD) if BAD else 'OK: بضاعة على الحساب تمام')
sys.exit(1 if BAD else 0)
