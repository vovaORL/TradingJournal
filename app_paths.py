import os
import sys




def get_resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.dirname(os.path.abspath(__file__))

    return os.path.join(base_path, relative_path)





def get_app_data_dir():
    app_name = "TradingJournal"
    
    if sys.platform == "win32":
        base_path = os.getenv('APPDATA')
    elif sys.platform == "darwin":
        base_path = os.path.expanduser('~/Library/Application Support')
    else:
        base_path = os.path.expanduser('~/.config')
    
    app_dir = os.path.join(base_path, app_name)
    
    os.makedirs(app_dir, exist_ok=True)
    
    return app_dir
