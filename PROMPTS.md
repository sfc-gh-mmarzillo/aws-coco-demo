# Cortex Code Prompts - Copy & Paste Ready

This file contains the exact prompts to use with Cortex Code to build the demo. Copy and paste each prompt in sequence.

---

## Prompt 1: Create Base Infrastructure

```
Create the Snowflake infrastructure for a real-time stock data demo:

1. Create database ALPACA_DEMO with schema STREAMING
2. Create warehouse ALPACA_DEMO_WH (X-SMALL, auto-suspend 60s)
3. Create tables:
   - TRADES (SYMBOL VARCHAR(10), PRICE NUMBER(18,4), SIZE NUMBER, TIMESTAMP TIMESTAMP_NTZ, TRADE_ID VARCHAR(100), EXCHANGE VARCHAR(10))
   - QUOTES (SYMBOL VARCHAR(10), BID_PRICE NUMBER(18,4), BID_SIZE NUMBER, ASK_PRICE NUMBER(18,4), ASK_SIZE NUMBER, TIMESTAMP TIMESTAMP_NTZ)
4. Create Dynamic Tables with 1-minute target lag:
   - CANDLES_1MIN: 1-minute OHLCV candlesticks aggregated from TRADES (first price as OPEN, last as CLOSE, max as HIGH, min as LOW, sum of SIZE as VOLUME)
   - LATEST_PRICES: Most recent price per symbol using QUALIFY ROW_NUMBER()
   - SPREAD_ANALYSIS: Average bid-ask spread metrics per symbol from QUOTES

Stock symbols to track: AAPL, MSFT, GOOGL, AMZN, TSLA, NVDA, META, SPY, QQQ, AMD
```

---

## Prompt 2: Create Semantic View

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

## Prompt 3: Create Cortex Agent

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

## Prompt 4: Create MCP Server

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

## Prompt 5: Create OAuth and Role for Amazon Q

```
Create OAuth integration and role for Amazon Quick Suite:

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

## Prompt 6: Amazon Q Business Setup Instructions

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

## Prompt 7: Insert Sample Data (For Testing Without Live Feed)

```
Insert sample stock data into ALPACA_DEMO.STREAMING.TRADES for testing:

INSERT INTO ALPACA_DEMO.STREAMING.TRADES (SYMBOL, PRICE, SIZE, TIMESTAMP, TRADE_ID, EXCHANGE)
SELECT 
  symbol,
  base_price + (RANDOM() / 10000000000000000000::FLOAT) * 5 - 2.5 as price,
  FLOOR(RANDOM() / 10000000000000000000::FLOAT * 1000) + 1 as size,
  DATEADD('second', -seq4(), CURRENT_TIMESTAMP()) as timestamp,
  UUID_STRING() as trade_id,
  CASE FLOOR(RANDOM() / 10000000000000000000::FLOAT * 4) 
    WHEN 0 THEN 'NYSE' WHEN 1 THEN 'NASDAQ' WHEN 2 THEN 'ARCA' ELSE 'BATS' END as exchange
FROM (
  SELECT 'AAPL' as symbol, 178.50 as base_price UNION ALL
  SELECT 'MSFT', 415.20 UNION ALL
  SELECT 'GOOGL', 141.80 UNION ALL
  SELECT 'AMZN', 198.90 UNION ALL
  SELECT 'TSLA', 248.50 UNION ALL
  SELECT 'NVDA', 875.30 UNION ALL
  SELECT 'META', 505.75 UNION ALL
  SELECT 'SPY', 502.40 UNION ALL
  SELECT 'QQQ', 438.60 UNION ALL
  SELECT 'AMD', 178.90
) symbols,
TABLE(GENERATOR(ROWCOUNT => 50));

Verify data was inserted and dynamic tables are refreshing.
```

---

## Prompt 8: Test the Complete Pipeline

```
Test the complete pipeline:

1. Query the TRADES table to confirm data exists
2. Check LATEST_PRICES dynamic table has current prices
3. Test Cortex Analyst with the semantic view: "What is the current AAPL price?"
4. Verify all grants are in place for AMAZON_QUICK_ROLE

Show me the results of each test.
```

---

## Prompt 9: Cleanup Demo

```
cleanup demo

Remove all resources created for this demo:
- Drop database ALPACA_DEMO (cascades to schema, tables, dynamic tables, semantic view, MCP server)
- Drop agent SNOWFLAKE_INTELLIGENCE.AGENTS.STOCK_MARKET_AGENT
- Drop security integration AMAZON_QUICK_OAUTH
- Drop role AMAZON_QUICK_ROLE
- Drop warehouse ALPACA_DEMO_WH

Confirm each drop was successful.
```

---

## Quick Reference: Key SQL Commands

### Check MCP Server Endpoint
```sql
-- Your MCP endpoint will be:
-- https://<account>.snowflakecomputing.com/api/v2/databases/ALPACA_DEMO/schemas/STREAMING/mcp-servers/STOCK_MCP_SERVER

SELECT CURRENT_ACCOUNT() || '.snowflakecomputing.com' as account_url;
```

### Check OAuth Client ID
```sql
DESCRIBE SECURITY INTEGRATION AMAZON_QUICK_OAUTH;
-- Look for OAUTH_CLIENT_ID in the output
```

### Verify Role Grants
```sql
SHOW GRANTS TO ROLE AMAZON_QUICK_ROLE;
```

### Test Semantic View
```sql
SELECT * FROM SEMANTIC_VIEW(
    ALPACA_DEMO.STREAMING.STOCK_SEMANTIC_VIEW
    FACTS current_price, current_symbol
    WHERE current_symbol = 'AAPL'
);
```

### Check Dynamic Table Status
```sql
SHOW DYNAMIC TABLES IN SCHEMA ALPACA_DEMO.STREAMING;
```
