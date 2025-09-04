import re

def parse_signal(message: str):
    msg = " ".join(message.split())

    # Formato tipo:
    # Moneda: BTC/USDT
    # Tipo: COMPRA
    # Precio de Entrada: 45000
    # Take Profit: 48000
    # Stop Loss: 44000
    p1 = re.search(
        r"Moneda:\s*([A-Z]{3,10}\/USDT).*?Tipo:\s*(COMPRA|VENTA|BUY|SELL|LONG|SHORT).*?Precio\s*de\s*Entrada:\s*([\d\.]+).*?Take\s*Profit:\s*([\d\.]+).*?Stop\s*Loss:\s*([\d\.]+)",
        msg, re.I
    )
    if p1:
        tipo = p1.group(2).upper()
        tipo = 'COMPRA' if tipo in ('BUY','LONG') else ('VENTA' if tipo in ('SELL','SHORT') else tipo)
        return {
            'moneda': p1.group(1).upper(),
            'tipo': tipo,
            'entrada': float(p1.group(3)),
            'take_profit': float(p1.group(4)),
            'stop_loss': float(p1.group(5))
        }

    # Variante compacta: "BTC/USDT COMPRA entrada 45000 SL 44000 TP 48000"
    p2 = re.search(
        r"([A-Z]{3,10}\/USDT)\s+(COMPRA|VENTA|BUY|SELL|LONG|SHORT).*?(?:entrada|entry|@)\s*([\d\.]+).*?(?:SL|stop)\s*([\d\.]+).*?(?:TP|take\s*profit)\s*([\d\.]+)",
        msg, re.I
    )
    if p2:
        tipo = p2.group(2).upper()
        tipo = 'COMPRA' if tipo in ('BUY','LONG') else ('VENTA' if tipo in ('SELL','SHORT') else tipo)
        return {
            'moneda': p2.group(1).upper(),
            'tipo': tipo,
            'entrada': float(p2.group(3)),
            'stop_loss': float(p2.group(4)),
            'take_profit': float(p2.group(5))
        }

    print("Error: formato de señal no reconocido.")
    return None
