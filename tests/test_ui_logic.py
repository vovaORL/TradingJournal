import tempfile
import unittest
from unittest.mock import patch
from types import SimpleNamespace
from ui_actions import AddTradeWindow, EditTradeWindow
from language_manager import LanguageManager
from stats_module.ui_statistics import StatisticsWindow
from main import TradingApp

class Value:
    def __init__(self, value): self.value = value
    def get(self): return self.value

class Form:
    def __init__(self, profit='37.42', exit_price='1.2'):
        for key, val in {'date':'01.01.2026', 'lot_size':'1', 'entry_price':'1.1', 'exit_price':exit_price, 'sl':'1.0', 'profit':profit}.items():
            setattr(self, 'entry_'+key, Value(val))
        for key, val in {'direction':'Long', 'active':'EUR/USD', 'session':'London', 'broker':'A'}.items():
            setattr(self, 'combo_'+key, Value(val))
        self.selected_images=[]
        self.trade_id=1
        self.closed=False
        self.calls=[]
        self.app=SimpleNamespace(get_text=lambda category, key:key, db=SimpleNamespace(get_trade_by_id=lambda _id: [None]*15), save_trade=self.save, save_edit_trade=self.save)
    def save(self, *args): self.calls.append(args); return True
    def destroy(self): self.closed=True

class UILogicTests(unittest.TestCase):
    def test_both_forms_save_actual_profit_and_require_it(self):
        with tempfile.TemporaryDirectory() as folder, patch('ui_actions.get_app_data_dir', return_value=folder), patch('ui_actions.messagebox.showerror') as error:
            for cls in (AddTradeWindow, EditTradeWindow):
                form=Form()
                cls.collect_and_save(form)
                self.assertTrue(form.closed)
                self.assertEqual(form.calls[0][-3], 37.42)
                form=Form(profit='')
                cls.collect_and_save(form)
                self.assertFalse(form.closed)
                self.assertFalse(form.calls)
            self.assertEqual(error.call_count, 2)

    def test_status_refresh_updates_all_views(self):
        calls=[]
        class View:
            def winfo_exists(self): return True
            def calculate_statistics(self): calls.append('general')
            def calculate_segments(self): calls.append('segments')
            def refresh_chart(self): calls.append('chart')
            def update_balance_display(self): calls.append('balance')
        v=View()
        db=SimpleNamespace(get_total_trades_count=lambda: 2,get_win_trades_count=lambda:1,get_lose_trades_count=lambda:1,get_total_lots=lambda:2)
        app=SimpleNamespace(db=db,footer_frame=SimpleNamespace(update_display=lambda *x:calls.append(('footer',x))),stat_window=SimpleNamespace(winfo_exists=lambda:True,general_tab=v,segments_tab=v,charts_tab=v),settings_win=v)
        TradingApp.update_statistics(app)
        self.assertIn(('footer',(2,50.0,1,1,2)),calls)
        self.assertEqual(calls[1:], ['general','segments','chart','balance'])

    def test_labels_do_not_call_curve_balance(self):
        with tempfile.TemporaryDirectory() as folder, patch('language_manager.get_app_data_dir', return_value=folder):
            languages=LanguageManager()
            for lang in ('uk','en'):
                languages.current_lang=lang
                self.assertNotIn('\ufe0f', languages.get_text('settings','btn_settings'))
                self.assertIn('P&L', languages.get_text('statistic','equity_chart'))
                self.assertIn('P&L', languages.get_text('add_window','entry_profit'))

if __name__ == '__main__': unittest.main()
