"""رقم محفوظ لشخص عليه فلوس: رسالة الاستلام بتتقترح سداد عليه تلقائي، والتحويل الخارج لشخص ليه عندك بيتقترح سداد منك."""
import sys, os, datetime
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..')); sys.path.insert(0, os.path.dirname(__file__))
from tools.harness import run
ts = lambda s: int(datetime.datetime.fromisoformat(s).replace(tzinfo=datetime.timezone.utc).timestamp() * 1000)
TX = [{'id': 'a1', 't': ts('2026-11-01T10:00:00'), 'type': 'lend', 'amt': 5000, 'from': 'a_voda', 'person': 'منى عبد القادر'},
      {'id': 'a2', 't': ts('2026-11-02T10:00:00'), 'type': 'borrow', 'amt': 700, 'to': 'a_voda', 'person': 'خالد'}]
CONTACTS = ([{'n': 'منى عبد القادر', 'p': '01029448407'}, {'n': 'خالد', 'p': '01010499970'}, {'n': 'أحمد', 'p': '01026043165'}])
SMS = """تم استلام مبلغ 3000 جنيه من رقم 01029448407 المسجل بإسم Mona A Abdelkader على رقم محفظتك  01021139398.
رصيدك الحالي: 27036.32 جنيه
تاريخ العملية: 18:00 26-12-11
رقم العملية: 026754990788

تم تحويل 300 جنيه لرقم 01010499970 مصاريف الخدمة 1 جنيه رصيد حسابك فى فودافون كاش الحالي 24036.32.
تاريخ العملية 14:23 26-12-11 :
رقم العملية 026747084717 :

تم استلام مبلغ 750 جنيه من رقم 01026043165 المسجل بإسم Ahmed M Mohamed على رقم محفظتك  01021139398.
رصيدك الحالي: 24838.32 جنيه
تاريخ العملية: 00:04 26-12-11
رقم العملية: 026735944793"""
BAD = []
def sc(pg):
    pg.evaluate('window.__hs.meta().contacts=%s' % __import__('json').dumps(CONTACTS))
    pg.click('.nav .tab[data-tab="sms"]'); pg.wait_for_timeout(200)
    pg.fill('#smsText', SMS); pg.click('[data-act="smsParse"]'); pg.wait_for_timeout(500)
    cards = pg.query_selector_all('.smsc')
    if len(cards) != 3: BAD.append('عدد الكروت %d' % len(cards)); return
    on = lambda c: [b.inner_text() for b in c.query_selector_all('.chip.on')]
    t0, t1, t2 = [c.inner_text() for c in cards]
    if 'سدّد لي شخص' not in ' '.join(on(cards[0])): BAD.append('منى (عليها 5000) مش مقترح لها سداد: %s' % on(cards[0]))
    if 'منى عبد القادر' not in t0 or 'وعليه ليك' not in t0: BAD.append('تلميح منى مش ظاهر')
    if 'سدّدت' not in ' '.join(on(cards[1])): BAD.append('خالد (ليه عندي 700) تحويل خارج لازم يتقترح سداد: %s' % on(cards[1]))
    if 'سدّد لي شخص' in ' '.join(on(cards[2])): BAD.append('أحمد مالوش دين، المفروض يفضل دخل عادي')
    pg.screenshot(path='/tmp/debtor.png', full_page=True)
run(sc, tx=TX, path='index.html?__test=1')
print('FAIL: ' + '; '.join(BAD) if BAD else 'OK')
sys.exit(1 if BAD else 0)
