# Simple Trading Bot using python-binance

## Setup Instructions

- Clone the repo and enter the repo
```
git clone https://github.com/VOTMAN/simple_trading_bot.git
```

```
cd simple_trading_bot
```

- Initialize python environment

```py
python -m venv env
```

- Activate env
```py
source env/bin/activate # linux and mac
env/bin/activate.bat # windows
```

## Running Examples

### Market Order
```py
python main.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

```py
python main.py order --symbol BTCUSDT --side SELL --type MARKET --quantity 0.001
```

### Limit Order

```py
python main.py order --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 65000
```

```py
python main.py order --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 65000
```


```py
python main.py balance
```
