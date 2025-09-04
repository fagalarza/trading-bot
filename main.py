import os, asyncio, uuid
from dotenv import load_dotenv
from telethon import TelegramClient, events
from bot.parser import parse_signal
from bot.broker_ccxt import Broker
from bot.risk import calc_qty
from bot.logger import log_trade

load_dotenv()

API_ID = int(os.getenv('TELEGRAM_API_ID'))
API_HASH = os.getenv('TELEGRAM_API_HASH')
SESSION_NAME = 'crypto_signals_bot'

CHANNEL_ID = os.getenv('TELEGRAM_CHANNEL_ID')
CHANNEL_USERNAME = os.getenv('TELEGRAM_CHANNEL_USERNAME', '').strip() or None
if CHANNEL_ID and CHANNEL_ID.isdigit():
    CHANNEL_ID = int(CHANNEL_ID)
else:
    CHANNEL_ID = None

client = TelegramClient(SESSION_NAME, API_ID, API_HASH)

BROKER = Broker({
    "exchange": os.getenv("EXCHANGE","binance"),
    "market_type": os.getenv("MARKET_TYPE","future"),
    "api_key": os.getenv("API_KEY"),
    "secret": os.getenv("API_SECRET"),
    "password": os.getenv("API_PASSWORD") or None,
    "binance_testnet": os.getenv("BINANCE_TESTNET","true").lower()=="true",
    "quote": os.getenv("QUOTE_ASSET","USDT"),
    "dry_run": os.getenv("DRY_RUN","true").lower()=="true",
    "risk_pct": float(os.getenv("RISK_PCT","0.05")),
    "default_symbol": os.getenv("DEFAULT_SYMBOL","BTC/USDT")
})

@client.on(events.NewMessage(chats=CHANNEL_USERNAME or CHANNEL_ID))
async def on_message(event):
    text = event.raw_text
    print(f"[TG] {text}")
    sig = parse_signal(text)
    if not sig:
        print("No se pudo parsear la señal.")
        return

    symbol = sig.get("moneda") or BROKER.cfg["default_symbol"]
    entry = float(sig["entrada"])
    sl = float(sig["stop_loss"])
    tps = [float(sig["take_profit"])]  # MVP: 1 TP

    equity = BROKER.fetch_equity(BROKER.cfg["quote"])
    qty = calc_qty(entry, sl, equity, BROKER.cfg["risk_pct"], BROKER.get_step_size(symbol))
    if qty <= 0:
        print("Qty <= 0. Revisar equity/riesgo/SL.")
        return

    client_id = f"SIG-{event.id}-{uuid.uuid4().hex[:6]}"
    order = BROKER.place_order_with_brackets(symbol, sig["tipo"], entry, qty, sl, tps, client_id)
    if order:
        try:
            log_trade(sig, order)
        except Exception as e:
            print(f"Error al loguear: {e}")

async def main():
    await client.start()
    who = CHANNEL_USERNAME or CHANNEL_ID
    print(f"Bot escuchando en Telegram -> {who}")
    await client.run_until_disconnected()

if __name__ == "__main__":
    asyncio.run(main())
