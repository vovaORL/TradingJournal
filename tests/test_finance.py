import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from db_manager import DatabaseManager
from stats_module.tab_general import GeneralStatLab


class Label:
    def configure(self, **kwargs):
        self.__dict__.update(kwargs)


class FinanceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / 'test.sqlite3'
        self.db = DatabaseManager(self.path)
        self.db.update_balance(5000)

    def tearDown(self):
        self.db.conn.close()
        self.tmp.cleanup()

    def add(self, profit, closed=1, broker='A'):
        return self.db.add_trade('01.01.2026', 'EUR/USD', 'Long', 'London', 1, 1, 2 if closed else 0, '', '-', closed, 'Win' if profit > 0 else 'Loss' if profit < 0 else '', profit, broker, '')

    def edit(self, trade, profit, closed=1, broker='A'):
        self.db.edit_trade(trade, '01.01.2026', 'EUR/USD', 'Long', 'London', 1, 1, 2 if closed else 0, '', '-', closed, 'Win' if profit > 0 else 'Loss' if profit < 0 else '', profit, broker, '')

    def test_trade_lifecycle_and_restart(self):
        t = self.add(100); self.assertEqual(self.db.get_balance(), 5100)
        self.edit(t, 50); self.assertEqual(self.db.get_balance(), 5050)
        self.db.delete_trade(t); self.assertEqual(self.db.get_balance(), 5000)
        t = self.add(-100); self.assertEqual(self.db.get_balance(), 4900)
        self.edit(t, -200); self.assertEqual(self.db.get_balance(), 4800)
        self.edit(t, -200); self.assertEqual(self.db.get_balance(), 4800)
        opened = self.add(90, 0); self.assertEqual(self.db.get_balance(), 4800)
        self.edit(opened, 90); self.assertEqual(self.db.get_balance(), 4890)
        self.edit(opened, 90, broker='B'); self.assertEqual(self.db.get_balance(), 4890)
        self.assertEqual(self.db.get_trade_by_id(opened)[13], 'B')
        self.edit(opened, 90, 0, 'B'); self.assertEqual(self.db.get_balance(), 4800)
        self.edit(opened, 90, 1, 'B'); self.assertEqual(self.db.get_balance(), 4890)
        self.db.conn.close(); self.db = DatabaseManager(self.path)
        self.assertEqual(self.db.get_balance(), 4890)
        self.assertEqual((self.db.get_win_trades_count(), self.db.get_lose_trades_count()), (1, 1))

    def test_manual_balance_operations_remain_independent(self):
        self.db.update_balance(self.db.get_balance() + 500)
        t = self.add(100)
        self.db.update_balance(self.db.get_balance() - 200)
        self.edit(t, 50)
        self.assertEqual(self.db.get_balance(), 5350)
        self.db.update_balance(7000)
        self.db.delete_trade(t)
        self.assertEqual(self.db.get_balance(), 6950)

    def test_broker_segment_and_quick_update(self):
        first = self.add(100, broker='A')
        self.add(-30, broker='B')
        def totals():
            return dict(self.db.conn.execute("SELECT broker, SUM(profit) FROM trades WHERE is_closed=1 GROUP BY broker"))
        self.assertEqual(totals(), {'A': 100, 'B': -30})
        self.edit(first, 100, broker='B')
        self.assertEqual(totals(), {'B': 70})
        self.assertEqual(self.db.get_balance(), 5070)
        self.db.quick_update_result(first, 0, '', 0)
        self.assertEqual(self.db.get_balance(), 4970)
        self.db.quick_update_result(first, 1, 'Win', 100)
        self.assertEqual(self.db.get_balance(), 5070)

    def test_transaction_rolls_back_both_directions(self):
        self.db.conn.execute("CREATE TRIGGER fail_wallet BEFORE UPDATE ON wallet BEGIN SELECT RAISE(ABORT, 'failure'); END")
        self.db.conn.commit()
        with self.assertRaises(Exception): self.add(100)
        self.assertEqual(self.db.get_total_trades_count(), 0)
        self.assertEqual(self.db.get_balance(), 5000)
        self.db.conn.execute('DROP TRIGGER fail_wallet'); self.db.conn.commit()
        t = self.add(100)
        self.db.conn.execute("CREATE TRIGGER fail_trade BEFORE UPDATE ON trades BEGIN SELECT RAISE(ABORT, 'failure'); END")
        self.db.conn.commit()
        with self.assertRaises(Exception): self.edit(t, 50)
        self.assertEqual(self.db.get_balance(), 5100)
        self.assertEqual(self.db.get_trade_by_id(t)[12], 100)
        with self.assertRaises(ValueError): self.add(float('nan'))

    def test_general_statistics_after_edit_delete_and_restart(self):
        first = self.add(100); second = self.add(-50); self.add(999, 0)
        app = SimpleNamespace(db=self.db, period_var=SimpleNamespace(get=lambda: 'all'), get_text=lambda category, key: key)
        view = SimpleNamespace(app=app)
        for name in ('pf','avg_win','avg_loss','exp','net','rr','wl','max'):
            setattr(view, 'lbl_'+name, Label())
        def check(net, pf, wl):
            GeneralStatLab.calculate_statistics(view)
            self.assertEqual((view.lbl_net.text, view.lbl_pf.text, view.lbl_wl.text), (net, pf, wl))
        check('50.00$', '2.00', '1/1')
        self.assertEqual((view.lbl_avg_win.text, view.lbl_avg_loss.text, view.lbl_exp.text), ('+100.00$', '-50.00$', '25.00$'))
        self.edit(first, 50); check('0.00$', '1.00', '1/1')
        self.db.delete_trade(second); check('50.00$', 'inf', '1/0')
        self.db.conn.close(); self.db = DatabaseManager(self.path); app.db = self.db
        check('50.00$', 'inf', '1/0')

if __name__ == '__main__':
    unittest.main()
