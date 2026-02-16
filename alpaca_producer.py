"""
Alpaca Real-Time Stock Data Producer for AWS Kinesis

This script connects to Alpaca's WebSocket API and streams real-time
trades and quotes to AWS Kinesis for ingestion into Snowflake.

Requirements:
    pip install alpaca-trade-api boto3 python-dotenv websockets

Usage:
    1. Copy .env.example to .env and fill in your credentials
    2. Run: python alpaca_producer.py

Note: Alpaca provides real-time data during market hours (9:30 AM - 4:00 PM ET, Mon-Fri)
"""

import os
import json
import boto3
from datetime import datetime
from dotenv import load_dotenv
from alpaca.data.live import StockDataStream

# Load environment variables
load_dotenv()

# Configuration
ALPACA_API_KEY = os.getenv('ALPACA_API_KEY')
ALPACA_SECRET_KEY = os.getenv('ALPACA_SECRET_KEY')
AWS_REGION = os.getenv('AWS_REGION', 'us-east-1')
KINESIS_STREAM_NAME = os.getenv('KINESIS_STREAM_NAME', 'alpaca-stock-stream')

# Stock symbols to track
SYMBOLS = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'NVDA', 'META', 'SPY', 'QQQ', 'AMD']

# Initialize Kinesis client
kinesis_client = boto3.client('kinesis', region_name=AWS_REGION)

def send_to_kinesis(data: dict, data_type: str):
    """Send a record to Kinesis stream."""
    try:
        record = {
            'type': data_type,
            'data': data,
            'timestamp': datetime.utcnow().isoformat()
        }
        
        kinesis_client.put_record(
            StreamName=KINESIS_STREAM_NAME,
            Data=json.dumps(record),
            PartitionKey=data.get('symbol', 'unknown')
        )
        print(f"[{data_type.upper()}] {data.get('symbol')}: {data}")
        
    except Exception as e:
        print(f"Error sending to Kinesis: {e}")

async def handle_trade(trade):
    """Handle incoming trade data."""
    trade_data = {
        'symbol': trade.symbol,
        'price': float(trade.price),
        'size': int(trade.size),
        'timestamp': trade.timestamp.isoformat(),
        'trade_id': str(trade.id),
        'exchange': trade.exchange
    }
    send_to_kinesis(trade_data, 'trade')

async def handle_quote(quote):
    """Handle incoming quote data."""
    quote_data = {
        'symbol': quote.symbol,
        'bid_price': float(quote.bid_price),
        'bid_size': int(quote.bid_size),
        'ask_price': float(quote.ask_price),
        'ask_size': int(quote.ask_size),
        'timestamp': quote.timestamp.isoformat()
    }
    send_to_kinesis(quote_data, 'quote')

def main():
    """Main function to start the data stream."""
    
    # Validate credentials
    if not ALPACA_API_KEY or not ALPACA_SECRET_KEY:
        print("Error: Missing Alpaca API credentials. Check your .env file.")
        return
    
    print("=" * 60)
    print("Alpaca Real-Time Stock Data Producer")
    print("=" * 60)
    print(f"Symbols: {', '.join(SYMBOLS)}")
    print(f"Kinesis Stream: {KINESIS_STREAM_NAME}")
    print(f"AWS Region: {AWS_REGION}")
    print("=" * 60)
    print("\nConnecting to Alpaca WebSocket...")
    print("Note: Data flows during market hours (9:30 AM - 4:00 PM ET)")
    print("Press Ctrl+C to stop\n")
    
    # Initialize the stock data stream
    # Use 'iex' for free tier, 'sip' for paid subscription
    stream = StockDataStream(ALPACA_API_KEY, ALPACA_SECRET_KEY, feed='iex')
    
    # Subscribe to trades and quotes
    stream.subscribe_trades(handle_trade, *SYMBOLS)
    stream.subscribe_quotes(handle_quote, *SYMBOLS)
    
    try:
        stream.run()
    except KeyboardInterrupt:
        print("\nShutting down...")
    except Exception as e:
        print(f"Error: {e}")
        raise

if __name__ == '__main__':
    main()
