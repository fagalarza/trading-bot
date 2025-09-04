import pandas as pd
from datetime import datetime
import os

LOG_FILE = 'trading_log.csv'

def log_trade(signal, order):
    log_entry = {
        'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        'moneda': signal.get('moneda'),
        'tipo': signal.get('tipo'),
        'precio_entrada_signal': signal.get('entrada'),
        'precio_ejecucion_orden': order.get('price'),
        'cantidad': order.get('amount') or order.get('filled'),
        'stop_loss': signal.get('stop_loss'),
        'take_profit': signal.get('take_profit'),
        'order_id': order.get('id'),
        'status': order.get('status')
    }
    df_new = pd.DataFrame([log_entry])
    if not os.path.exists(LOG_FILE):
        df_new.to_csv(LOG_FILE, index=False)
    else:
        df_new.to_csv(LOG_FILE, mode='a', header=False, index=False)
    print("Operación registrada en el log.")
