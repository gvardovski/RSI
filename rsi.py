import pandas as pd
import pandas_ta as ta
import vectorbt as vbt
import yaml
import os
import sys

def check_if_config_file_exist(path):
    if os.path.exists(path):
        print("Found your Configuration file!")
    else:
        print("\nYour Configuration file doesn't exist!\nDo you want to create it?")

        def type_choise():
            choise = input("\nType\nY if YES\nQ if NO\n")
            choise = choise.upper().strip()
            if choise == "Q":
                sys.exit("\nCreate your Configuration file and try once more time!")
            elif choise == "Y":
                with open(path, "w") as file:
                    file.write("# Path to the data file *.csv\nData_filename: ???.csv\n\n" +
                    "# Length of the RSI period\n# overbought max value 100\n# oversold min value 0\n" +
                    "RSI:\n  length_start: 7\n  length_end: 21\n  length_step: 1\n  overbought: 70\n  oversold: 30\n\n" +
                    "# size type: 'value' 'amount' 'percent'\nTrade:\n  size: 1\n  size_type: amount\n\n" +
                    "# Fees for one amount of trade in percent\n# Fixed fees for one trade in currency units\nBroker:\n  fees: 0.0003\n  fixed_fees: 0\n\n" +
                    "# Slippage in percent\nSlippage: 0.02\n\n# Start cash value\nInitial_cash: 55000\n\n# Time frequency of the data '1m', '1h', '1d', '1w', '1M'\nFrequency: 1h")
            else:
                type_choise()
        type_choise()

def check_if_csv_file_exist(config):
    if os.path.exists(config['Data_filename']):
        print("Found your Data file!")
    else:
        print("Your Data file doesn't exist!")
        exit("\nPlease, check your configuration file for correct Data filename.")

def check_config(config):
    try:
        filename = config['Data_filename']
        len_start = config['RSI']['length_start']
        len_end = config['RSI']['length_end']
        len_step = config['RSI']['length_step']
        overbought = config['RSI']['overbought']
        oversold = config['RSI']['oversold']
        size = config['Trade']['size']
        size_type = config['Trade']['size_type']
        fees = config['Broker']['fees']
        fixed_fees = config['Broker']['fixed_fees']
        slippage = config['Slippage']
        init_cash = config['Initial_cash']
        freq = config['Frequency']
    except KeyError as e:
        exit(f"Your Configuration file is missing a key: {e}\nPlease, check your configuration file.")
    if not isinstance(len_start, int) or not isinstance(len_end, int) or not isinstance(len_step, int) or not isinstance(overbought, int) or not isinstance(oversold, int):
        exit("Lenght must be integer.")
    if len_start <= 0 or len_end <= 0 or len_step <= 0:
        exit("RSI length must be a positive integer.")
    if len_start >= len_end:
        exit("RSI length_start must be less than length_end.")
    if not (0 <= overbought <= 100) or not (0 <= oversold <= 100):
        exit("Overbought and Oversold levels must be between 0 and 100.")
    if overbought <= oversold:
        exit("Overbought level must be greater than Oversold level.")
    if size <= 0 or not isinstance(size, int):
        exit("Trade size must be a positive number.")
    if size_type not in ['amount', 'percent', 'value']:
        exit("Trade size_type must be either 'amount' 'percent' or 'value'.")
    if not isinstance(fees, (int, float)) or not isinstance(fixed_fees, (int, float)):
        exit("Broker fees must be a number.")
    if not (0 <= fees <= 100):
        exit("Broker fees must be between 0 and 100.")
    if fixed_fees < 0:
        exit("Broker fixed_fees must be a non-negative number.")
    if slippage < 0 or not isinstance(slippage, (int, float)):
        exit("Slippage must be a non-negative number.")
    if init_cash < 0 or not isinstance(slippage, (int, float)):
        exit("Initial_cash must be a non-negative number.")
    if not isinstance(freq, str):
        exit("Frequency must be a string like ('1h', '15min').")

if __name__ == "__main__":
    check_if_config_file_exist("config.yaml")
    with open("config.yaml", "r") as file:
        config = yaml.safe_load(file)
        check_config(config)
        check_if_csv_file_exist(config)
        len_start = config['RSI']['length_start']
        len_end = config['RSI']['length_end']
        len_step = config['RSI']['length_step']
        overbought = config['RSI']['overbought']
        oversold = config['RSI']['oversold']

    df = pd.read_csv(config['Data_filename'])
    if 'Time' in df.columns:
        df.index = pd.to_datetime(df['Time'])
    pf_rsi = {}
    for len in range(len_start, len_end+1, len_step):
        df[f'RSI_{len}'] = ta.rsi(df['Close'], length=len)

        entries = (df[f'RSI_{len}'] < oversold) & (df[f'RSI_{len}'].shift(1) >= oversold)
        exits = (df[f'RSI_{len}'] > overbought) & (df[f'RSI_{len}'].shift(1) <= overbought)

        pf = vbt.Portfolio.from_signals(
        entries = entries,
        exits = exits,
        open = df["Open"],
        close = df["Close"],
        high = df["High"],
        low = df["Low"],
        size = config['Trade']['size'],
        size_type = config['Trade']['size_type'],
        fees = config['Broker']['fees'],
        fixed_fees = config['Broker']['fixed_fees'],
        slippage = config['Slippage'],
        init_cash = config['Initial_cash'],
        freq = config['Frequency']
        )
        pf_rsi.update({f'RSI_{len}':pf})

    best_rezult = 0
    best_len = ''
    for len in pf_rsi:
        if pf_rsi[len].total_return() > best_rezult:
            best_rezult = pf_rsi[len].total_return()
    print(f'\nBest result:\n{len}\nTotal return in %: {pf_rsi[len].total_return()}')