# Real-Time Stock Data Pipeline: Alpaca → AWS Kinesis → Snowflake → Amazon Q

A complete end-to-end demo showcasing Cortex Code building a real-time stock data pipeline with AI-powered analytics.

## Architecture Overview

```
┌─────────────┐    ┌─────────────┐    ┌─────────────────────────────────────┐    ┌─────────────────┐
│   Alpaca    │───▶│ AWS Kinesis │───▶│           Snowflake                 │───▶│  Amazon Quick   │
│  Market API │    │   Stream    │    │  ┌─────────────────────────────┐    │    │     Suite       │
└─────────────┘    └─────────────┘    │  │ Raw Tables (TRADES, QUOTES) │    │    │                 │
                                      │  └─────────────────────────────┘    │    │  Natural Lang   │
                                      │              │                      │    │  Queries via    │
                                      │              ▼                      │    │  MCP Server     │
                                      │  ┌─────────────────────────────┐    │    └─────────────────┘
                                      │  │    Dynamic Tables           │    │
                                      │  │ • CANDLES_1MIN              │    │
                                      │  │ • LATEST_PRICES             │    │
                                      │  │ • SPREAD_ANALYSIS           │    │
                                      │  └─────────────────────────────┘    │
                                      │              │                      │
                                      │              ▼                      │
                                      │  ┌─────────────────────────────┐    │
                                      │  │    Semantic View            │───────────┐
                                      │  └─────────────────────────────┘    │       │
                                      │              │                      │       │
                                      │              ▼                      │       ▼
                                      │  ┌─────────────────────────────┐    │  ┌─────────┐
                                      │  │    Cortex Agent             │◀──────│   MCP   │
                                      │  │ (Text-to-SQL via Analyst)   │    │  │ Server  │
                                      │  └─────────────────────────────┘    │  └─────────┘
                                      └─────────────────────────────────────┘
```

## Prerequisites

### 1. Snowflake Account
- Account with `ACCOUNTADMIN` role access
- Cortex features enabled (Cortex Analyst, Cortex Agents)

### 2. AWS Account
- Access to Amazon Q Business (Quick Suite)
- IAM permissions to create Kinesis streams
- Ability to configure OAuth applications

### 3. Alpaca Markets Account
- Sign up at [https://alpaca.markets](https://alpaca.markets)
- Paper trading account (free) is sufficient
- You'll need:
  - `ALPACA_API_KEY`
  - `ALPACA_SECRET_KEY`

---

## Phase 1: Snowflake Infrastructure Setup

### Prompt 1: Create Base Infrastructure

```
Create the Snowflake infrastructure for a real-time stock data demo:

1. Create database ALPACA_DEMO with schema STREAMING
2. Create warehouse ALPACA_DEMO_WH (X-SMALL, auto-suspend 60s)
3. Create tables:
   - TRADES (SYMBOL, PRICE, SIZE, TIMESTAMP, TRADE_ID, EXCHANGE)
   - QUOTES (SYMBOL, BID_PRICE, BID_SIZE, ASK_PRICE, ASK_SIZE, TIMESTAMP)
4. Create Dynamic Tables with 1-minute lag:
   - CANDLES_1MIN: 1-minute OHLCV candlesticks from TRADES
   - LATEST_PRICES: Most recent price per symbol
   - SPREAD_ANALYSIS: Bid-ask spread metrics from QUOTES

Use these stock symbols: AAPL, MSFT, GOOGL, AMZN, TSLA, NVDA, META, SPY, QQQ, AMD
```

---

## Phase 2: AWS Kinesis Integration

### Prompt 2: Set Up Kinesis Stream and Snowpipe

```
Set up AWS Kinesis integration for the ALPACA_DEMO:

1. Create an external stage pointing to an S3 bucket for Kinesis delivery
2. Create Snowpipe to auto-ingest data into TRADES and QUOTES tables
3. Provide the IAM trust policy I need to configure in AWS

My S3 bucket is: s3://<YOUR_S3_BUCKET>/alpaca-data/
My AWS account ID is: <YOUR_AWS_ACCOUNT_ID>
```

**⚠️ Manual AWS Steps Required:**

1. **Create Kinesis Data Stream:**
   ```bash
   aws kinesis create-stream --stream-name alpaca-stock-stream --shard-count 1
   ```

2. **Create Kinesis Firehose Delivery Stream:**
   - Source: Kinesis Data Stream (alpaca-stock-stream)
   - Destination: S3 bucket
   - Configure IAM role with S3 write permissions

3. **Configure IAM Trust Policy:**
   - Add Snowflake's AWS account to the trust relationship
   - Cortex Code will provide the exact policy after creating the stage

---

## Phase 3: Alpaca Data Producer

### Prompt 3: Create Stock Data Producer

```
Create a Python script that:
1. Connects to Alpaca's real-time WebSocket API for market data
2. Subscribes to trades and quotes for: AAPL, MSFT, GOOGL, AMZN, TSLA, NVDA, META, SPY, QQQ, AMD
3. Sends the data to AWS Kinesis stream "alpaca-stock-stream"
4. Handles reconnection and error recovery

I'll provide my Alpaca API credentials when running.
```

**⚠️ Credentials Required:**

Create a `.env` file (DO NOT commit to git):
```bash
# .env
ALPACA_API_KEY=your_api_key_here
ALPACA_SECRET_KEY=your_secret_key_here
AWS_REGION=us-east-1
KINESIS_STREAM_NAME=alpaca-stock-stream
```

**Run the producer:**
```bash
# Install dependencies
pip install alpaca-trade-api boto3 python-dotenv websocket-client

# Run (market hours: 9:30 AM - 4:00 PM ET, Mon-Fri)
python alpaca_producer.py
```

---

## Phase 4: Semantic Layer & AI Agent

### Prompt 4: Create Semantic View

```
Create a semantic view for the stock data in ALPACA_DEMO.STREAMING:

Tables to include:
- TRADES: for trade execution data
- LATEST_PRICES: for current stock prices

Dimensions:
- Stock symbol, trade time, exchange, current price, price time

Metrics:
- Total volume, average price, trade count, max/min prices

This will be used by Cortex Analyst for natural language queries.
```

### Prompt 5: Create Cortex Agent

```
Create a Cortex Agent named STOCK_MARKET_AGENT in SNOWFLAKE_INTELLIGENCE.AGENTS that:
1. Uses the semantic view ALPACA_DEMO.STREAMING.STOCK_SEMANTIC_VIEW
2. Uses warehouse ALPACA_DEMO_WH
3. Can answer questions about stock prices, trades, and market data
4. Uses claude-4-sonnet as the orchestration model
```

---

## Phase 5: Amazon Q Integration (MCP Server)

### Prompt 6: Create MCP Server for Amazon Q

```
Create an MCP Server in ALPACA_DEMO.STREAMING that exposes the STOCK_MARKET_AGENT to external clients like Amazon Q Business.

The MCP server should:
1. Have a tool named "stock-market-agent" 
2. Use CORTEX_AGENT_RUN type
3. Point to SNOWFLAKE_INTELLIGENCE.AGENTS.STOCK_MARKET_AGENT
```

### Prompt 7: Set Up OAuth for Amazon Q

```
Create OAuth security integration for Amazon Quick Suite to connect to the MCP Server:

1. Create a security integration named AMAZON_QUICK_OAUTH
2. Create a role AMAZON_QUICK_ROLE with access to:
   - ALPACA_DEMO database and STREAMING schema
   - All tables and dynamic tables
   - The semantic view
   - The Cortex Agent
   - The MCP Server
   - The warehouse
3. Provide the OAuth endpoints and client credentials I need for Amazon Q
```

**⚠️ Manual Amazon Q Setup Required:**

1. **In Amazon Q Business Console:**
   - Navigate to your Q Business application
   - Go to **Integrations** → **Add integration**
   - Select **MCP Server** as the integration type

2. **Configure OAuth:**
   - Authorization URL: `https://<your-account>.snowflakecomputing.com/oauth/authorize`
   - Token URL: `https://<your-account>.snowflakecomputing.com/oauth/token-request`
   - Client ID: (provided by Cortex Code after creating OAuth integration)
   - Client Secret: (provided by Cortex Code)
   - Scopes: `session:role:AMAZON_QUICK_ROLE`

3. **Configure MCP Endpoint:**
   - MCP Server URL: `https://<your-account>.snowflakecomputing.com/api/v2/databases/ALPACA_DEMO/schemas/STREAMING/mcp-servers/STOCK_MCP_SERVER`

4. **Test the Connection:**
   - Use the "Test action APIs" feature
   - Try: "What is the current AAPL stock price?"

---

## Phase 6: Testing & Validation

### Prompt 8: Validate the Pipeline

```
Help me validate the complete pipeline:
1. Check that data is flowing into TRADES and QUOTES tables
2. Verify Dynamic Tables are refreshing
3. Test the semantic view with a sample query
4. Test the Cortex Agent responds correctly
5. Provide sample questions I can ask in Amazon Q
```

**Sample Questions for Amazon Q:**
- "What is the current price of AAPL?"
- "Show me the trading volume for TSLA today"
- "Which stock has the highest price right now?"
- "What's the average price of NVDA trades?"
- "Compare the prices of MSFT and GOOGL"

---

## Cleanup

### Prompt 9: Cleanup All Resources

```
cleanup demo
```

This will remove:
- All tables and dynamic tables
- Semantic view
- Cortex Agent
- MCP Server
- OAuth integration and role
- Database, schema, and warehouse
- External stages and Snowpipes

**⚠️ Manual AWS Cleanup:**
```bash
# Delete Kinesis resources
aws kinesis delete-stream --stream-name alpaca-stock-stream
aws firehose delete-delivery-stream --delivery-stream-name alpaca-firehose

# Delete S3 data (optional)
aws s3 rm s3://<YOUR_S3_BUCKET>/alpaca-data/ --recursive
```

---

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| "No tool result received calling Cortex Agent" | Ensure warehouse is specified in agent's tool_resources |
| "Exactly one of semantic model file or semantic view must be provided" | Use `semantic_view` (not `semantic_model`) in agent config for MCP access |
| OAuth connection fails | Verify role grants include USAGE on agent, MCP server, and warehouse |
| Dynamic tables not refreshing | Check warehouse is running and has proper grants |
| No data in tables | Verify Alpaca producer is running during market hours |

### Verify Grants for Amazon Q Role

```sql
SHOW GRANTS TO ROLE AMAZON_QUICK_ROLE;
```

Expected grants:
- USAGE on DATABASE ALPACA_DEMO
- USAGE on SCHEMA ALPACA_DEMO.STREAMING
- SELECT on all tables and dynamic tables
- SELECT on SEMANTIC VIEW
- USAGE on AGENT
- USAGE on MCP SERVER
- USAGE on WAREHOUSE

---

## Resources

- [Alpaca Markets API Documentation](https://docs.alpaca.markets/)
- [Snowflake Cortex Agents](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents)
- [Snowflake MCP Servers](https://docs.snowflake.com/en/sql-reference/sql/create-mcp-server)
- [Snowflake Semantic Views](https://docs.snowflake.com/en/user-guide/views-semantic/overview)
- [Amazon Q Business](https://aws.amazon.com/q/business/)

---

## License

MIT License - Feel free to use and modify for your own demos.
