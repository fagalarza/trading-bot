import math

def calc_qty(entry: float, sl: float, equity: float, risk_pct: float, step_size: float = 0.001) -> float:
    risk_capital = equity * risk_pct
    per_unit_risk = abs(entry - sl)
    if per_unit_risk <= 0:
        return 0.0
    qty = risk_capital / per_unit_risk
    qty_adj = math.floor(qty / step_size) * step_size
    return max(qty_adj, 0.0)
