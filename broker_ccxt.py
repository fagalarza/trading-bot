import ccxt

class Broker:
    def __init__(self, cfg):
        self.cfg = cfg
        ex_name = cfg['exchange']
        klass = getattr(ccxt, ex_name)
        self.market_type = cfg['market_type']
        self.ex = klass({
            'apiKey': cfg['api_key'],
            'secret': cfg['secret'],
            'password': cfg.get('password'),
            'enableRateLimit': True,
            'options': {'defaultType': 'future' if self.market_type == 'future' else 'spot'}
        })
        if ex_name == 'binance' and cfg.get('binance_testnet', False):
            self.ex.set_sandbox_mode(True)
        self.ex.load_markets()

    def _normalize_symbol(self, symbol):
        # Perps suelen ir sin '/'
        return symbol.replace("/", "") if self.market_type == 'future' else symbol

    def get_step_size(self, symbol: str) -> float:
        sym = self._normalize_symbol(symbol) if self.market_type == 'future' else symbol
        m = self.ex.market(sym)
        # Fallback a 0.001 si no hay info
        try:
            step = float(m.get('limits', {}).get('amount', {}).get('min', 0.001))
            if step == 0: step = 0.001
            return step
        except Exception:
            return 0.001

    def fetch_equity(self, quote='USDT'):
        bal = self.ex.fetch_balance()
        total = bal.get('total', {}).get(quote)
        if total is None and quote in bal:
            total = bal[quote].get('total')
        return float(total or 0.0)

    def place_order_with_brackets(self, symbol, tipo, entry, qty, sl, tps, client_id):
        if self.cfg['dry_run']:
            print(f"[DRY] {symbol} {tipo} @ {entry} qty={qty} SL={sl} TP(s)={tps}")
            return {'id': client_id, 'price': entry, 'amount': qty, 'status': 'dry_run'}

        side = 'buy' if str(tipo).upper() in ('COMPRA','BUY','LONG') else 'sell'
        sym = self._normalize_symbol(symbol) if self.market_type == 'future' else symbol

        # Orden de entrada LIMIT (MVP)
        order = self.ex.create_order(sym, 'limit', side, qty, entry, {'clientOrderId': client_id})

        # SL/TP como órdenes separadas (notar: params exactos varían por exchange/mercado)
        inverse = 'sell' if side == 'buy' else 'buy'

        # SL stop
        try:
            self.ex.create_order(sym, 'stop', inverse, qty, None, {
                'stopPrice': sl, 'reduceOnly': True, 'clientOrderId': f'{client_id}-SL'
            })
        except Exception as e:
            print(f'Warn SL: {e}')

        # TP (solo 1 en MVP)
        try:
            tp = tps[0]
            self.ex.create_order(sym, 'take_profit', inverse, qty, None, {
                'stopPrice': tp, 'reduceOnly': True, 'clientOrderId': f'{client_id}-TP1'
            })
        except Exception as e:
            print(f'Warn TP: {e}')

        return order
