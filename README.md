# crypto-signals-bot (MVP)
Bot que escucha **señales en Telegram** y ejecuta órdenes en exchange vía **CCXT** con **gestión de riesgo fija**.

## Características
- Fuente: canales de Telegram (solo lectura).
- Parser flexible (español/inglés común).
- Riesgo fijo por trade (por defecto 5% del equity).
- Dry-run por defecto (no envía órdenes reales).
- Soporta **Binance/Bybit/OKX** (vía CCXT). Recomendado empezar en **testnet**.

## Requisitos
```
Python 3.11+
pip install -r requirements.txt
```

## Configuración
Crea `.env` a partir de `.env.example`:
```
cp .env.example .env
```

## Ejecutar
```
python main.py
```
En el primer run te pedirá login de Telegram y creará sesión local.

## Notas
- Empieza en `DRY_RUN=true`. Cambialo a `false` cuando verifiques todo.
- Si usás Binance testnet, `BINANCE_TESTNET=true` (y keys de testnet).
