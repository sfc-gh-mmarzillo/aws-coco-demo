# Cortex Code Demo Prompts - Copy & Paste Ready

Build a real-time stock data pipeline: **Alpaca → AWS Lambda → Kinesis → Snowflake → Cortex Agent → Amazon Q Business**

Copy and paste each prompt in sequence into Cortex Code.

---

## Part 1: AWS Infrastructure

### Prompt 1: Create Kinesis Stream

```
Create an AWS Kinesis Data Stream for stock data:

- Stream name: alpaca-stock-stream
- Region: us-east-1
- Use provisioned capacity with 1 shard (or on-demand)

Use the AWS CLI to create this.
```

---

### Prompt 2: Create Lambda Function

```
Create an AWS Lambda function that fetches stock data from Alpaca and sends it to Kinesis:

Requirements:
1. Function name: alpaca-to-kinesis
2. Runtime: Python 3.11
3. Region: us-east-1
4. Timeout: 30 seconds

The function should:
- Call Alpaca REST API for latest trades and quotes (not WebSocket)
- Symbols: AAPL, MSFT, GOOGL, AMZN, TSLA, NVDA, META, SPY, QQQ, AMD
- Send each trade/quote as a separate Kinesis record
- Use environment variables for ALPACA_API_KEY and ALPACA_API_SECRET

Create the Lambda function, IAM role with Kinesis write permissions, and deploy it.

My Alpaca credentials are:
- API Key: <YOUR_ALPACA_API_KEY>
- API Secret: <YOUR_ALPACA_API_SECRET>
```

---

### Prompt 3: Schedule Lambda with EventBridge

```
Create an EventBridge rule to trigger the alpaca-to-kinesis Lambda function:

- Rule name: alpaca-stock-trigger
- Schedule: Run every 1 minute (rate(1 minute))
- Target: alpaca-to-kinesis Lambda function
- Region: us-east-1

This will poll Alpaca for latest stock data every minute.
```

---

### Prompt 4: Set Up Kinesis → Snowflake Pipeline

```
Help me connect AWS Kinesis to Snowflake. I need to get data from my Kinesis stream (alpaca-stock-stream) into Snowflake tables.

Options:
1. Kinesis Data Firehose → S3 → Snowpipe
2. Lambda consumer with Snowpipe Streaming SDK
3. Another approach you recommend

Walk me through the setup step by step, including:
- Any AWS resources needed (Firehose, S3 bucket, IAM roles)
- Snowflake storage integration
- External stage
- Snowpipe configuration

My Snowflake account: <YOUR_ACCOUNT_IDENTIFIER>
AWS Account ID: <YOUR_AWS_ACCOUNT_ID>
Region: us-east-1
```

---

## Part 2: Snowflake Infrastructure

### Prompt 5: Create Snowflake Base Objects

```
Create the Snowflake infrastructure for a real-time stock data demo:

1. Create database ALPACA_DEMO with schema STREAMING
2. Create warehouse ALPACA_DEMO_WH (X-SMALL, auto-suspend 60s)
3. Create tables:
   - TRADES (SYMBOL VARCHAR(10), PRICE NUMBER(18,4), SIZE NUMBER, TIMESTAMP TIMESTAMP_NTZ, TRADE_ID VARCHAR(100), EXCHANGE VARCHAR(10))
   - QUOTES (SYMBOL VARCHAR(10), BID_PRICE NUMBER(18,4), BID_SIZE NUMBER, ASK_PRICE NUMBER(18,4), ASK_SIZE NUMBER, TIMESTAMP TIMESTAMP_NTZ)
4. Create Dynamic Tables with 1-minute target lag:
   - CANDLES_1MIN: 1-minute OHLCV candlesticks aggregated from TRADES
   - LATEST_PRICES: Most recent price per symbol
   - SPREAD_ANALYSIS: Average bid-ask spread metrics per symbol from QUOTES

Stock symbols: AAPL, MSFT, GOOGL, AMZN, TSLA, NVDA, META, SPY, QQQ, AMD
```

---

### Prompt 6: Create Semantic View

```
Create a semantic view ALPACA_DEMO.STREAMING.STOCK_SEMANTIC_VIEW with:

Tables:
- ALPACA_DEMO.STREAMING.TRADES with primary key (SYMBOL, TIMESTAMP)
- ALPACA_DEMO.STREAMING.LATEST_PRICES with primary key (SYMBOL)

Dimensions:
- From TRADES: STOCK_SYMBOL (from SYMBOL), TRADE_TIME (from TIMESTAMP), TRADE_EXCHANGE (from EXCHANGE)
- From LATEST_PRICES: CURRENT_SYMBOL (from SYMBOL), PRICE_TIME (from LAST_TRADE_TIME), CURRENT_PRICE (from LAST_PRICE)

Metrics (all from TRADES):
- TOTAL_VOLUME as SUM(SIZE)
- AVG_PRICE as AVG(PRICE)
- TRADE_COUNT as COUNT(*)
- MAX_PRICE as MAX(PRICE)
- MIN_PRICE as MIN(PRICE)

Add comment: "Stock market data from Alpaca"
```

---

### Prompt 7: Create Cortex Agent

```
Create a Cortex Agent using this exact SQL:

CREATE OR REPLACE AGENT SNOWFLAKE_INTELLIGENCE.AGENTS.STOCK_MARKET_AGENT
  COMMENT = 'Real-time stock market agent powered by Alpaca data'
  PROFILE = '{"display_name": "Stock Market Agent", "color": "green"}'
  FROM SPECIFICATION
  $$
  models:
    orchestration: claude-4-sonnet

  instructions:
    orchestration: "Use the stock_data tool to answer questions about stock prices, trades, and market data. Always provide specific numbers and be concise."
    response: "Be helpful and data-driven. Format numbers clearly and include timestamps when relevant."

  tools:
    - tool_spec:
        type: "cortex_analyst_text_to_sql"
        name: "stock_data"
        description: "Query real-time stock market data including trades, quotes, prices, and analytics for stocks like AAPL, MSFT, GOOGL, AMZN, TSLA, NVDA, META, SPY, QQQ, and AMD"

  tool_resources:
    stock_data:
      semantic_view: "ALPACA_DEMO.STREAMING.STOCK_SEMANTIC_VIEW"
      warehouse: "ALPACA_DEMO_WH"
  $$;
```

---

### Prompt 8: Create MCP Server

```
Create an MCP Server for Amazon Q integration:

CREATE OR REPLACE MCP SERVER ALPACA_DEMO.STREAMING.STOCK_MCP_SERVER
FROM SPECIFICATION $$
tools:
  - name: "stock-market-agent"
    type: "CORTEX_AGENT_RUN"
    identifier: "SNOWFLAKE_INTELLIGENCE.AGENTS.STOCK_MARKET_AGENT"
    description: "Chat with the Stock Market Agent to query real-time stock data for AAPL, MSFT, GOOGL, AMZN, TSLA, NVDA, META, SPY, QQQ, AMD. Ask about prices, trades, volume, spreads, and market analysis."
    title: "Stock Market Agent"
$$;
```

---

## Part 3: Amazon Q Business Integration

### Prompt 9: Create OAuth and Role

```
Create OAuth integration and role for Amazon Q Business:

1. Create security integration AMAZON_QUICK_OAUTH:
   - Type: oauth
   - oauth_client: custom
   - oauth_client_type: confidential
   - oauth_redirect_uri: https://amazon.com/oauth/callback (placeholder)
   - oauth_issue_refresh_tokens: true
   - oauth_refresh_token_validity: 86400
   - enabled: true

2. Create role AMAZON_QUICK_ROLE and grant:
   - USAGE on warehouse ALPACA_DEMO_WH
   - USAGE on database ALPACA_DEMO
   - USAGE on schema ALPACA_DEMO.STREAMING
   - SELECT on all tables in ALPACA_DEMO.STREAMING
   - SELECT on all dynamic tables in ALPACA_DEMO.STREAMING
   - SELECT on semantic view ALPACA_DEMO.STREAMING.STOCK_SEMANTIC_VIEW
   - USAGE on database SNOWFLAKE_INTELLIGENCE
   - USAGE on schema SNOWFLAKE_INTELLIGENCE.AGENTS
   - USAGE on agent SNOWFLAKE_INTELLIGENCE.AGENTS.STOCK_MARKET_AGENT
   - USAGE on MCP server ALPACA_DEMO.STREAMING.STOCK_MCP_SERVER

3. Show me the OAuth client ID and authorization/token endpoints for Amazon Q configuration
```

---

### Prompt 10: Amazon Q Business Setup Instructions

```
Give me step-by-step instructions for setting up Amazon Q Business to connect to my Snowflake MCP Server.

I need to know:
1. How to create an Amazon Q Business application (if I don't have one)
2. How to add the Snowflake MCP Server as a plugin/integration
3. Where to enter the OAuth credentials (client ID, client secret)
4. The exact URLs and configuration values to use
5. How to test the connection works

My Snowflake account is: <ACCOUNT_IDENTIFIER>
My MCP Server is: ALPACA_DEMO.STREAMING.STOCK_MCP_SERVER
My OAuth integration is: AMAZON_QUICK_OAUTH
My role for Amazon Q is: AMAZON_QUICK_ROLE
```

---

## Part 4: Testing & Utilities

### Prompt 11: Insert Sample Data (If No Live Feed Yet)

```
Insert sample stock data into ALPACA_DEMO.STREAMING.TRADES and QUOTES for testing:

Generate realistic test data for all 10 symbols with:
- ~50 trades per symbol with randomized prices around realistic base prices
- ~50 quotes per symbol with bid/ask spreads
- Timestamps spread over the last hour

Then verify dynamic tables are refreshing properly.
```

---

### Prompt 12: Test the Complete Pipeline

```
Test the complete pipeline:

1. Query the TRADES table to confirm data exists
2. Check LATEST_PRICES dynamic table has current prices
3. Test Cortex Analyst with the semantic view: "What is the current AAPL price?"
4. Verify all grants are in place for AMAZON_QUICK_ROLE

Show me the results of each test.
```

---

### Prompt 13: Cleanup Demo

```
Cleanup demo - remove all AWS and Snowflake resources:

AWS (us-east-1):
- Delete Lambda function: alpaca-to-kinesis
- Delete EventBridge rule: alpaca-stock-trigger
- Delete Kinesis stream: alpaca-stock-stream
- Delete any Firehose delivery streams, S3 buckets, IAM roles created for this demo

Snowflake:
- Drop database ALPACA_DEMO (cascades to schema, tables, dynamic tables, semantic view, MCP server)
- Drop agent SNOWFLAKE_INTELLIGENCE.AGENTS.STOCK_MARKET_AGENT
- Drop security integration AMAZON_QUICK_OAUTH
- Drop role AMAZON_QUICK_ROLE
- Drop warehouse ALPACA_DEMO_WH

Confirm each resource was removed.
```

---

## Quick Reference

### MCP Server Endpoint Format
```
https://<account>.snowflakecomputing.com/api/v2/databases/ALPACA_DEMO/schemas/STREAMING/mcp-servers/STOCK_MCP_SERVER
```

### Check OAuth Client ID
```sql
DESCRIBE SECURITY INTEGRATION AMAZON_QUICK_OAUTH;
```

### Verify Data Flow
```sql
-- Check Kinesis is delivering data
SELECT COUNT(*), MAX(TIMESTAMP) FROM ALPACA_DEMO.STREAMING.TRADES;

-- Check dynamic tables
SHOW DYNAMIC TABLES IN SCHEMA ALPACA_DEMO.STREAMING;
```
