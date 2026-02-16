import json
import boto3
import os
import urllib.request
import urllib.error
import ssl
import time

kinesis = boto3.client('kinesis', region_name='us-east-1')
STREAM_NAME = 'alpaca-stock-stream'

ALPACA_API_KEY = os.environ.get('ALPACA_API_KEY', '')
ALPACA_API_SECRET = os.environ.get('ALPACA_API_SECRET', '')

SYMBOLS = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'NVDA', 'META', 'SPY', 'QQQ', 'AMD']

def lambda_handler(event, context):
    base_url = "https://data.alpaca.markets/v2/stocks"
    headers = {
        "APCA-API-KEY-ID": ALPACA_API_KEY,
        "APCA-API-SECRET-KEY": ALPACA_API_SECRET
    }
    
    symbols_str = ",".join(SYMBOLS)
    records_sent = 0
    
    try:
        trades_url = f"{base_url}/trades/latest?symbols={symbols_str}"
        req = urllib.request.Request(trades_url, headers=headers)
        ctx = ssl.create_default_context()
        
        with urllib.request.urlopen(req, context=ctx, timeout=10) as response:
            data = json.loads(response.read().decode())
            trades = data.get('trades', {})
            
            for symbol, trade in trades.items():
                record = {
                    'T': 't',
                    'S': symbol,
                    'p': trade.get('p'),
                    's': trade.get('s'),
                    't': trade.get('t'),
                    'i': trade.get('i'),
                    'x': trade.get('x')
                }
                kinesis.put_record(
                    StreamName=STREAM_NAME,
                    Data=json.dumps(record),
                    PartitionKey=symbol
                )
                records_sent += 1
        
        quotes_url = f"{base_url}/quotes/latest?symbols={symbols_str}"
        req = urllib.request.Request(quotes_url, headers=headers)
        
        with urllib.request.urlopen(req, context=ctx, timeout=10) as response:
            data = json.loads(response.read().decode())
            quotes = data.get('quotes', {})
            
            for symbol, quote in quotes.items():
                record = {
                    'T': 'q',
                    'S': symbol,
                    'bp': quote.get('bp'),
                    'bs': quote.get('bs'),
                    'ap': quote.get('ap'),
                    'as': quote.get('as'),
                    't': quote.get('t')
                }
                kinesis.put_record(
                    StreamName=STREAM_NAME,
                    Data=json.dumps(record),
                    PartitionKey=symbol
                )
                records_sent += 1
                
    except urllib.error.HTTPError as e:
        return {
            'statusCode': e.code,
            'body': json.dumps({'error': str(e), 'records_sent': records_sent})
        }
    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e), 'records_sent': records_sent})
        }
    
    return {
        'statusCode': 200,
        'body': json.dumps({
            'message': f'Successfully sent {records_sent} records to Kinesis',
            'symbols': SYMBOLS
        })
    }
