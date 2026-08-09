import customtkinter as ctk
from tkinter import messagebox
from language_manager import LanguageManager
from ui_header import HeaderFrame, SettingsWindow
from ui_actions import ActionsFrame, AddTradeWindow, EditTradeWindow, ManageAssetsWindow
from ui_table import TradeFrame
from ui_footer import FooterFrame
from db_manager import DatabaseManager
from stats_module.ui_statistics import StatisticsWindow
import tkinter as tk
from app_paths import get_resource_path
import os


class TradingApp(ctk.CTk):

    def __init__(self):
        super().__init__()



        self.db = DatabaseManager()

        self.lang_manager = LanguageManager()
        self.current_lang = self.lang_manager.current_lang


        
        self.sort_var = ctk.StringVar(value = self.get_text("table", "sort_date_new"))
        self.period_var = ctk.StringVar(value = self.get_text("table", "period_all"))

        self.custom_start_date = None
        self.custom_end_date = None



        self.geometry("1000x600")
        self.title("Trading Journal")
        self.minsize(400,300)
        


        icon_ico_path = get_resource_path("icon.ico")
        icon_png_path = get_resource_path("icon.png")

        if os.name == 'nt':
            import ctypes
            try:
                myappid = 'trading.journal.app.v1'
                ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
            except Exception:
                pass

        if os.name == 'nt' and os.path.exists(icon_ico_path):
            self.iconbitmap(icon_ico_path)
        elif os.path.exists(icon_png_path):
            self.icon_img = tk.PhotoImage(file=icon_png_path)
            self.wm_iconphoto(True, self.icon_img)
        else:
            print("ІКОНКУ НЕ ЗНАЙДЕНО! Перевір шляхи пакування.")



        self.setup_layout()
        self.protocol("WM_DELETE_WINDOW", self.close_entrire_app)

        self.trades_frame.load_trades()
    






    def apply_icon_to_window(self, window):
        icon_ico_path = get_resource_path("icon.ico")
        icon_png_path = get_resource_path("icon.png")

        if os.name == 'nt' and os.path.exists(icon_ico_path):
            try:
                window.iconbitmap(icon_ico_path)
            except:
                pass
        elif os.path.exists(icon_png_path):
            try:
                window.icon_img = tk.PhotoImage(file=icon_png_path)
                window.wm_iconphoto(True, window.icon_img)
            except:
                pass







    def open_statistics_window(self):
            if hasattr(self, "stat_window") and self.stat_window.winfo_exists():
                self.stat_window.state("normal")
                
                self.stat_window.attributes("-topmost", True)
                
                self.stat_window.after(100, lambda: self.stat_window.attributes("-topmost", False))
                
                self.stat_window.lift()
                self.stat_window.focus_force()
            else:
                self.stat_window = StatisticsWindow(self)
                self.stat_window.attributes("-topmost", True)
                self.stat_window.after(100, lambda: self.stat_window.attributes("-topmost", False))
                self.stat_window.focus_force()





    def close_entrire_app(self):
        os._exit(0)


    def setup_layout(self):
        self.settings_frame = HeaderFrame(self)
        self.settings_frame.pack(side = "top", fill = "x", padx = 5, pady = (10, 5))

        self.main_frame = ActionsFrame(self)
        self.main_frame.pack(side = "top", fill = "x", padx = 5, pady = 5)

        self.footer_frame = FooterFrame(self)
        self.footer_frame.pack(side = "bottom", fill = "x", padx = 5, pady = (5, 10))
        
        self.trades_frame = TradeFrame(self)
        self.trades_frame.pack(side = "top", fill = "both", expand = True, padx = 5, pady = 5)

    
    def open_add_trade_window(self):
        if hasattr(self, "add_window") and self.add_window.winfo_exists():
            self.add_window.focus()
        else:
            self.add_window = AddTradeWindow(self)

    

    def open_edit_trade_window(self, trade_id):
        if hasattr(self, "edit_window") and self.edit_window.winfo_exists():
            self.edit_window.destroy()
        self.edit_window = EditTradeWindow(self, trade_id)



    def save_edit_trade(self, trade_id, val_date, val_direction, val_assets, val_session, val_lot_size, val_entry_price, val_exit_price, val_sl, val_rr, val_is_closed, val_outcome, val_profit, val_broker, val_image_paths):
        if val_is_closed == 1 and not val_outcome:
            messagebox.showerror(self.get_text("messagebox", "messagebox_error_title"), self.get_text("messagebox", "messagebox_error"))
            return

        try:
            val_lot_size = float(val_lot_size)
            val_entry_price = float(val_entry_price)
            if val_exit_price != 0.0 and val_exit_price != "":
                val_exit_price = float(val_exit_price)
        except ValueError:
            messagebox.showerror(self.get_text("messagebox", "messagebox_error_title"), self.get_text("messagebox", "messagebox_error"))
            return

        self.db.edit_trade(trade_id, val_date, val_assets, val_direction, val_session, val_lot_size, val_entry_price, val_exit_price, val_sl, val_rr, val_is_closed, val_outcome, val_profit, val_broker)

        self.trades_frame.refresh_text()
        self.update_statistics()
        if hasattr(self, "edit_window") and self.edit_window.winfo_exists():
            self.edit_window.destroy()


    



    def open_settings_window(self):
        if hasattr(self, "settings_win") and self.settings_win.winfo_exists():
            self.settings_win.focus()
        else:
            self.settings_win = SettingsWindow(self)

    def open_manage_assets_window(self):
        if hasattr(self, "manage_assets_win") and self.manage_assets_win.winfo_exists():
            self.manage_assets_win.focus()
        else:
            self.manage_assets_win = ManageAssetsWindow(self)

       

        
    def save_trade(self, val_date, val_direction, val_assets, val_session, val_lot_size, val_entry_price, val_exit_price, val_sl, val_rr, val_is_closed, val_outcome, val_profit, val_broker, val_image_paths):
       
        if not val_date.strip() or not val_direction.strip() or not val_assets.strip() or not val_lot_size.strip() or not val_entry_price.strip():
            messagebox.showerror(self.get_text("messagebox", "messagebox_error_title"), self.get_text("messagebox", "messagebox_error"))
            return
        try:
            val_lot_size = float(val_lot_size)
            val_entry_price = float(val_entry_price)
            if val_lot_size <= 0 or val_entry_price <= 0:
                messagebox.showerror(self.get_text("messagebox", "messagebox_error_title"), self.get_text("messagebox", "messagebox_error"))
                return
        except ValueError:
            messagebox.showerror(self.get_text("messagebox", "messagebox_error_title"), self.get_text("messagebox", "messagebox_error"))
            return

        if val_exit_price != 0.0 and val_exit_price != "":
            try:
                val_exit_price = float(val_exit_price)
            except ValueError:
                messagebox.showerror(self.get_text("messagebox", "messagebox_error_title"), self.get_text("messagebox", "messagebox_error"))
                return
        else:
            val_exit_price = 0.0


        if val_is_closed == 1 and not val_outcome:
            messagebox.showerror(self.get_text("messagebox", "messagebox_error_title"), self.get_text("messagebox", "messagebox_error"))
            return


        if val_is_closed == 1 and val_profit:
            try:
                profit_amount = float(val_profit)
                current_balance = self.db.get_balance()
                self.db.update_balance(current_balance + profit_amount)
            except ValueError:
                pass

        new_id = self.db.add_trade(val_date, val_assets, val_direction, val_session, val_lot_size, val_entry_price, val_exit_price, val_sl, val_rr, val_is_closed, val_outcome, val_profit, val_broker, val_image_paths)
        self.trades_frame.add_row(new_id, val_date, val_assets, val_direction, val_lot_size, val_entry_price, val_exit_price, val_sl, val_rr, val_is_closed, val_outcome, val_profit, val_broker)




        self.update_statistics()






    def update_statistics(self):

        total_trades = self.db.get_total_trades_count()
        wins = self.db.get_win_trades_count()

        loses = self.db.get_lose_trades_count() 

        if total_trades == 0:
            winrate = 0
        else:
            winrate = (wins/ total_trades) * 100
    
        total_lots = self.db.get_total_lots()
        

        self.footer_frame.update_display(total_trades, winrate, wins, loses, total_lots)

        if hasattr(self, "stat_window") and self.stat_window.winfo_exists():
            self.stat_window.general_tab.calculate_statistics()


    def refresh_ui(self):

        if hasattr(self, "main_frame"):
            self.main_frame.refresh_text()


        if hasattr(self, "settings_frame"):
            self.settings_frame.refresh_text()

        if hasattr(self, "trades_frame"):
            self.trades_frame.refresh_text()

        if hasattr(self, "footer_frame"):
            self.footer_frame.refresh_text()

        if hasattr(self, "settings_frame"):
            self.settings_frame.refresh_text()

        if hasattr(self, "settings_win") and self.settings_win.winfo_exists():
            self.settings_win.refresh_text()

        self.update_statistics()



    def get_text(self, category, key):
        return self.lang_manager.get_text(category, key)

my_app = TradingApp()
my_app.mainloop() 
