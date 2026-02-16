# Building a Real-Time Stock Market AI Assistant: From Alpaca WebSocket to Amazon Q Business via Snowflake Cortex

**A Deep Dive into Modern Data Architecture with Cortex Code**

*By Matt Marzillo | February 2026*

---

## Introduction

In the rapidly evolving landscape of data engineering, the ability to seamlessly connect real-time data streams to intelligent AI assistants has become a critical competitive advantage. This technical guide walks you through building an end-to-end solution that streams live stock market data from [Alpaca Markets](https://alpaca.markets/) through AWS Kinesis into Snowflake, processes it with Dynamic Tables, exposes it via a Cortex Agent, and makes it accessible through Amazon Q Business—all orchestrated using [Snowflake Cortex Code](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-code).

What makes this tutorial unique isn't just the architecture—it's *how* we built it. Using Cortex Code's AI-powered CLI, we transformed what would typically be days of configuration, debugging, and documentation into a streamlined, conversational development experience.

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────────────────────────┐
│                          REAL-TIME STOCK MARKET AI ASSISTANT                            │
└─────────────────────────────────────────────────────────────────────────────────────────┘

┌──────────────┐     ┌──────────────┐     ┌────────────────────────────────────────────────┐
│              │     │              │     │                  SNOWFLAKE                      │
│   ALPACA     │     │     AWS      │     │  ┌─────────────────────────────────────────┐   │
│   MARKETS    │     │   KINESIS    │     │  │           Dynamic Tables                │   │
│              │     │              │     │  │  ┌─────────┐ ┌─────────┐ ┌───────────┐  │   │
│  WebSocket   │────▶│  Data Stream │────▶│  │  │CANDLES_ │ │ LATEST_ │ │  SPREAD_  │  │   │
│    API       │     │              │     │  │  │ 1MIN    │ │ PRICES  │ │ ANALYSIS  │  │   │
│              │     │              │     │  │  └─────────┘ └─────────┘ └───────────┘  │   │
│  Real-time   │     │  Streaming   │     │  │       ▲           ▲           ▲         │   │
│   Trades &   │     │   Ingestion  │     │  │       │           │           │         │   │
│   Quotes     │     │              │     │  │  ┌────┴───────────┴───────────┴────┐    │   │
└──────────────┘     └──────────────┘     │  │  │      Base Tables (TRADES,       │    │   │
                                          │  │  │           QUOTES)               │    │   │
                                          │  │  └─────────────────────────────────┘    │   │
                                          │  └─────────────────────────────────────────┘   │
                                          │                      │                         │
                                          │                      ▼                         │
                                          │  ┌─────────────────────────────────────────┐   │
                                          │  │           Semantic View                 │   │
                                          │  │    STOCK_SEMANTIC_VIEW                  │   │
                                          │  │  (Dimensions + Metrics for NL queries)  │   │
                                          │  └─────────────────────────────────────────┘   │
                                          │                      │                         │
                                          │                      ▼                         │
                                          │  ┌─────────────────────────────────────────┐   │
                                          │  │           Cortex Agent                  │   │
                                          │  │      STOCK_MARKET_AGENT                 │   │
                                          │  │  (Claude 4 Sonnet + Text-to-SQL)        │   │
                                          │  └─────────────────────────────────────────┘   │
                                          │                      │                         │
                                          │                      ▼                         │
                                          │  ┌─────────────────────────────────────────┐   │
                                          │  │            MCP Server                   │   │
                                          │  │       STOCK_MCP_SERVER                  │   │
                                          │  │  (Model Context Protocol endpoint)      │   │
                                          │  └─────────────────────────────────────────┘   │
                                          │                      │                         │
                                          └──────────────────────┼─────────────────────────┘
                                                                 │
                                                      OAuth 2.0  │  REST API
                                                                 ▼
                                          ┌─────────────────────────────────────────────────┐
                                          │              AMAZON Q BUSINESS                  │
                                          │  ┌─────────────────────────────────────────┐   │
                                          │  │         Natural Language Interface      │   │
                                          │  │   "What are the current stock prices?"  │   │
                                          │  │   "Show me TSLA trading volume today"   │   │
                                          │  │   "Which stock has the highest spread?" │   │
                                          │  └─────────────────────────────────────────┘   │
                                          └─────────────────────────────────────────────────┘
```

This architecture demonstrates a modern data mesh pattern where:

1. **Alpaca Markets** provides real-time WebSocket streams for trades and quotes
2. **AWS Kinesis** serves as the reliable, scalable ingestion layer
3. **Snowflake Dynamic Tables** automatically materialize and refresh analytics
4. **Horizon Catalog** provides native structured metadata, lineage, and data discovery
5. **Semantic Views** provide a business-friendly abstraction layer
6. **Cortex Agent** converts natural language to SQL using Claude 4 Sonnet
7. **MCP Server** exposes the agent via the Model Context Protocol
8. **Amazon Q Business** provides the end-user conversational interface

---

## The Power of Cortex Code

Before diving into the implementation, let's discuss why [Cortex Code](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-code) transformed this project from a multi-day endeavor into a focused afternoon session.

### What is Cortex Code?

Cortex Code is Snowflake's AI-powered development environment that brings the power of large language models directly into your terminal. Unlike traditional IDEs or CLI tools, Cortex Code understands:

- **Snowflake's object model**: Databases, schemas, tables, views, warehouses, roles
- **Complex DDL syntax**: Dynamic Tables, Semantic Views, Cortex Agents, MCP Servers
- **Best practices**: Security configurations, performance optimizations, common patterns
- **Debugging workflows**: Error interpretation, iterative fixes, validation

### Why Cortex Code Made This Project Possible

This demo required coordination across multiple complex systems:

| Component | Traditional Approach | With Cortex Code |
|-----------|---------------------|------------------|
| Semantic View | Read docs, trial-and-error syntax | Conversational creation with validation |
| Cortex Agent | JSON vs YAML confusion, tool_resources mystery | Guided YAML generation with warehouse hints |
| MCP Server | Undocumented edge cases | Iterative debugging with error interpretation |
| OAuth Setup | Security role dance | Step-by-step privilege grants |

The most challenging aspect—debugging the MCP connection to Amazon Q Business—would have taken hours of documentation diving. With Cortex Code, we identified the root cause (missing `warehouse` in `tool_resources`) through conversational debugging in minutes.

---

## Prerequisites

Before starting, ensure you have:

- **Snowflake Account** with `ACCOUNTADMIN` role access
- **AWS Account** with permissions to create Kinesis streams
- **Amazon Q Business** subscription (for the Q integration)
- **Alpaca Markets Account** (free tier works) with API credentials
- **Python 3.8+** with pip
- **Cortex Code CLI** installed (`pip install snowflake-cortex-code`)

---

## Part 1: Setting Up the Data Pipeline

### Step 1: Create Snowflake Infrastructure

Using Cortex Code, we create our base infrastructure with a single conversational prompt:

```sql
-- Database and schema
CREATE DATABASE IF NOT EXISTS ALPACA_DEMO;
CREATE SCHEMA IF NOT EXISTS ALPACA_DEMO.STREAMING;

-- Dedicated warehouse for the demo
CREATE WAREHOUSE IF NOT EXISTS ALPACA_DEMO_WH 
  WAREHOUSE_SIZE = 'XSMALL' 
  AUTO_SUSPEND = 60 
  AUTO_RESUME = TRUE;

USE DATABASE ALPACA_DEMO;
USE SCHEMA STREAMING;
USE WAREHOUSE ALPACA_DEMO_WH;

-- Base table for trades
CREATE OR REPLACE TABLE TRADES (
    SYMBOL VARCHAR(10),
    PRICE FLOAT,
    SIZE INT,
    TIMESTAMP TIMESTAMP_NTZ,
    EXCHANGE VARCHAR(10),
    TRADE_ID VARCHAR(50),
    INGESTION_TIME TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
);

-- Base table for quotes
CREATE OR REPLACE TABLE QUOTES (
    SYMBOL VARCHAR(10),
    BID_PRICE FLOAT,
    BID_SIZE INT,
    ASK_PRICE FLOAT,
    ASK_SIZE INT,
    TIMESTAMP TIMESTAMP_NTZ,
    INGESTION_TIME TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
);
```

### Step 2: Create Dynamic Tables for Real-Time Analytics

Dynamic Tables are Snowflake's declarative approach to data transformation. They automatically refresh when source data changes:

```sql
-- 1-minute candlestick aggregation
CREATE OR REPLACE DYNAMIC TABLE CANDLES_1MIN
  TARGET_LAG = '1 minute'
  WAREHOUSE = ALPACA_DEMO_WH
AS
SELECT 
    SYMBOL,
    DATE_TRUNC('minute', TIMESTAMP) AS CANDLE_TIME,
    FIRST_VALUE(PRICE) OVER (PARTITION BY SYMBOL, DATE_TRUNC('minute', TIMESTAMP) ORDER BY TIMESTAMP) AS OPEN_PRICE,
    MAX(PRICE) AS HIGH_PRICE,
    MIN(PRICE) AS LOW_PRICE,
    LAST_VALUE(PRICE) OVER (PARTITION BY SYMBOL, DATE_TRUNC('minute', TIMESTAMP) ORDER BY TIMESTAMP DESC) AS CLOSE_PRICE,
    SUM(SIZE) AS VOLUME,
    COUNT(*) AS TRADE_COUNT
FROM TRADES
GROUP BY SYMBOL, DATE_TRUNC('minute', TIMESTAMP);

-- Latest price per symbol (real-time)
CREATE OR REPLACE DYNAMIC TABLE LATEST_PRICES
  TARGET_LAG = '1 minute'
  WAREHOUSE = ALPACA_DEMO_WH
AS
SELECT 
    SYMBOL,
    PRICE AS LAST_PRICE,
    SIZE AS LAST_SIZE,
    TIMESTAMP AS LAST_TRADE_TIME,
    EXCHANGE AS LAST_EXCHANGE
FROM TRADES
QUALIFY ROW_NUMBER() OVER (PARTITION BY SYMBOL ORDER BY TIMESTAMP DESC) = 1;

-- Spread analysis from quotes
CREATE OR REPLACE DYNAMIC TABLE SPREAD_ANALYSIS
  TARGET_LAG = '1 minute'
  WAREHOUSE = ALPACA_DEMO_WH
AS
SELECT 
    SYMBOL,
    AVG(ASK_PRICE - BID_PRICE) AS AVG_SPREAD,
    AVG((ASK_PRICE - BID_PRICE) / NULLIF(BID_PRICE, 0) * 100) AS AVG_SPREAD_PCT,
    MAX(ASK_PRICE - BID_PRICE) AS MAX_SPREAD,
    MIN(ASK_PRICE - BID_PRICE) AS MIN_SPREAD,
    COUNT(*) AS QUOTE_COUNT
FROM QUOTES
GROUP BY SYMBOL;
```

### Horizon Catalog: The Native Data Foundation

One of the underappreciated aspects of this architecture is that all our Dynamic Tables are **automatically registered in Snowflake's Horizon Catalog**. This isn't just metadata storage—it's the foundation that makes AI-powered analytics possible.

![Snowflake Database Explorer showing the Horizon Catalog structure](data.png)

*The Database Explorer shows our STREAMING schema with all tables cataloged, including column-level metadata and lineage.*

When you create a Dynamic Table, Snowflake's Horizon Catalog automatically:

- **Registers the schema** - Column names, data types, and constraints
- **Tracks lineage** - Which source tables feed each Dynamic Table
- **Maintains freshness metadata** - When was data last refreshed
- **Enables discovery** - Search across all data assets in your account
- **Powers Semantic Views** - The catalog metadata is what allows Cortex Analyst to understand your data structure

This native catalog integration is what makes the leap from "raw streaming data" to "conversational AI analytics" seamless. When you later create a Semantic View on top of these tables, Cortex Analyst can introspect the catalog to understand:

- Available columns and their types
- Foreign key relationships (if defined)
- Data freshness for context in responses
- Sample values for query optimization

Without this structured catalog layer, building reliable Text-to-SQL would require extensive manual schema documentation.

### Step 3: Configure AWS Kinesis

Create a Kinesis Data Stream in the AWS Console:

![Amazon Kinesis Dashboard showing the alpaca-stock-stream with PutRecord latency and success metrics](kinesis.png)

*The Kinesis dashboard showing our `alpaca-stock-stream` with real-time metrics for record latency and throughput.*

Configuration details:
- **Stream name**: `alpaca-stock-stream`
- **Capacity mode**: On-demand (scales automatically)
- **Region**: `us-east-1` (N. Virginia)

### Step 4: Set Up Snowpipe Streaming

Connect Kinesis to Snowflake using Snowpipe Streaming. This requires creating an external stage and configuring the AWS integration. The integration handles authentication between AWS and Snowflake automatically.

---

## Part 2: The Alpaca Producer

The Python producer connects to Alpaca's WebSocket API and streams data to Kinesis:

```python
# alpaca_producer.py (simplified)
import asyncio
import json
import boto3
from alpaca.data.live import StockDataStream

# Initialize clients
kinesis = boto3.client('kinesis', region_name='us-east-1')
stream = StockDataStream(api_key=API_KEY, secret_key=SECRET_KEY)

SYMBOLS = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 
           'NVDA', 'META', 'SPY', 'QQQ', 'AMD']

async def handle_trade(trade):
    """Send trade data to Kinesis"""
    record = {
        'type': 'trade',
        'symbol': trade.symbol,
        'price': float(trade.price),
        'size': int(trade.size),
        'timestamp': trade.timestamp.isoformat(),
        'exchange': trade.exchange.value,
        'trade_id': str(trade.id)
    }
    kinesis.put_record(
        StreamName='alpaca-stock-stream',
        Data=json.dumps(record),
        PartitionKey=trade.symbol
    )

stream.subscribe_trades(handle_trade, *SYMBOLS)
stream.run()
```

When running, you'll see real-time trade data flowing into Snowflake:

![Snowflake Database Explorer showing the QUOTES table with real-time stock data including META, TSLA, MSFT, SPY, NVDA, GOOGL, AMZN, QQQ, AAPL, and AMD](data.png)

*The Snowflake Database Explorer displaying live quote data for major technology stocks, updated in real-time via the Kinesis streaming pipeline.*

---

## Part 3: Building the Semantic View

This is where Cortex Code truly shines. Semantic Views provide a business-friendly abstraction over your data that enables natural language querying through Cortex Analyst.

Importantly, Semantic Views **build on the Horizon Catalog foundation**. They don't replace your table metadata—they enhance it with business context. The Semantic View references columns that are already cataloged, adding:

- **Business-friendly names** (e.g., `TRADE_TIME` instead of `TIMESTAMP`)
- **Semantic context** via comments
- **Aggregation definitions** as metrics
- **Relationships** between tables

### The Challenge

Semantic View syntax is precise and unforgiving. The `DIMENSIONS` clause requires a specific format:
```sql
DIMENSION_NAME AS TABLE.COLUMN COMMENT='description'
```

Getting this wrong produces cryptic errors like:
- `Requested semantic expression must be DIMENSION or FACT`
- `unexpected 'COMMENT'`

### The Solution with Cortex Code

Through conversational iteration, Cortex Code helped us arrive at the correct syntax:

```sql
CREATE OR REPLACE SEMANTIC VIEW ALPACA_DEMO.STREAMING.STOCK_SEMANTIC_VIEW
  TABLES (
    ALPACA_DEMO.STREAMING.TRADES 
      PRIMARY KEY (SYMBOL, TIMESTAMP) 
      COMMENT='Real-time stock trades',
    ALPACA_DEMO.STREAMING.LATEST_PRICES 
      PRIMARY KEY (SYMBOL) 
      COMMENT='Latest price per symbol'
  )
  DIMENSIONS (
    TRADES.STOCK_SYMBOL AS TRADES.SYMBOL 
      COMMENT='Stock ticker symbol (e.g. AAPL, MSFT, AMZN)',
    TRADES.TRADE_TIME AS TRADES.TIMESTAMP 
      COMMENT='When the trade occurred',
    TRADES.TRADE_EXCHANGE AS TRADES.EXCHANGE 
      COMMENT='Exchange where trade executed',
    LATEST_PRICES.CURRENT_SYMBOL AS LATEST_PRICES.SYMBOL 
      COMMENT='Stock ticker symbol',
    LATEST_PRICES.PRICE_TIME AS LATEST_PRICES.LAST_TRADE_TIME 
      COMMENT='Time of last trade',
    LATEST_PRICES.CURRENT_PRICE AS LATEST_PRICES.LAST_PRICE 
      COMMENT='Current price of the stock'
  )
  METRICS (
    TRADES.TOTAL_VOLUME AS SUM(TRADES.SIZE) 
      COMMENT='Total shares traded',
    TRADES.AVG_PRICE AS AVG(TRADES.PRICE) 
      COMMENT='Average trade price',
    TRADES.TRADE_COUNT AS COUNT(*) 
      COMMENT='Number of trades',
    TRADES.MAX_PRICE AS MAX(TRADES.PRICE) 
      COMMENT='Highest trade price',
    TRADES.MIN_PRICE AS MIN(TRADES.PRICE) 
      COMMENT='Lowest trade price'
  )
  COMMENT='Stock market data from Alpaca';
```

Key insights Cortex Code provided:
1. Dimensions need aliases with `AS <sql_expr>` format
2. Metrics aggregate against base table columns
3. Comments enhance natural language understanding

---

## Part 4: Creating the Cortex Agent

The Cortex Agent is the AI brain that converts natural language to SQL. Here's where we encountered our biggest debugging challenge—and where Cortex Code proved invaluable.

### The Critical Discovery: Warehouse in tool_resources

After multiple iterations, we discovered that **MCP Server access requires the warehouse to be specified in the agent's tool_resources**. This isn't immediately obvious from documentation but is critical for external client access.

```sql
CREATE OR REPLACE AGENT SNOWFLAKE_INTELLIGENCE.AGENTS.STOCK_MARKET_AGENT
  COMMENT = 'Real-time stock market agent powered by Alpaca data'
  PROFILE = '{"display_name": "Stock Market Agent", "color": "green"}'
  FROM SPECIFICATION
  $$
  models:
    orchestration: claude-4-sonnet

  instructions:
    orchestration: "Use the stock_data tool to answer questions about 
                   stock prices, trades, and market data. Always provide 
                   specific numbers and be concise."
    response: "Be helpful and data-driven. Format numbers clearly and 
              include timestamps when relevant."

  tools:
    - tool_spec:
        type: "cortex_analyst_text_to_sql"
        name: "stock_data"
        description: "Query real-time stock market data including trades, 
                     quotes, prices, and analytics for stocks like AAPL, 
                     MSFT, GOOGL, AMZN, TSLA, NVDA, META, SPY, QQQ, and AMD"

  tool_resources:
    stock_data:
      semantic_view: "ALPACA_DEMO.STREAMING.STOCK_SEMANTIC_VIEW"
      warehouse: "ALPACA_DEMO_WH"  # CRITICAL for MCP access!
  $$;
```

### JSON vs YAML: A Critical Distinction

Early attempts used JSON-based `SPEC` parameter, but **YAML-based `FROM SPECIFICATION` is required** for proper tool visibility in Snowsight and MCP access.

---

## Part 5: Exposing via MCP Server

The Model Context Protocol (MCP) Server exposes your Cortex Agent as an API endpoint that external clients can consume:

```sql
CREATE OR REPLACE MCP SERVER ALPACA_DEMO.STREAMING.STOCK_MCP_SERVER
FROM SPECIFICATION $$
tools:
  - name: "stock-market-agent"
    type: "CORTEX_AGENT_RUN"
    identifier: "SNOWFLAKE_INTELLIGENCE.AGENTS.STOCK_MARKET_AGENT"
    description: "Chat with the Stock Market Agent to query real-time 
                 stock data for AAPL, MSFT, GOOGL, AMZN, TSLA, NVDA, 
                 META, SPY, QQQ, AMD. Ask about prices, trades, volume, 
                 spreads, and market analysis."
    title: "Stock Market Agent"
$$;
```

This creates an endpoint at:
```
https://<account>.snowflakecomputing.com/api/v2/databases/ALPACA_DEMO/schemas/STREAMING/mcp-servers/STOCK_MCP_SERVER
```

---

## Part 6: OAuth Security Configuration

For Amazon Q Business to authenticate with Snowflake, we need OAuth:

```sql
-- Create security integration
CREATE OR REPLACE SECURITY INTEGRATION AMAZON_QUICK_OAUTH
  TYPE = OAUTH
  OAUTH_CLIENT = CUSTOM
  OAUTH_CLIENT_TYPE = 'CONFIDENTIAL'
  OAUTH_REDIRECT_URI = 'https://oauth.id.amazonq.aws/'
  OAUTH_ISSUE_REFRESH_TOKENS = TRUE
  OAUTH_REFRESH_TOKEN_VALIDITY = 86400
  ENABLED = TRUE;

-- Create dedicated role
CREATE ROLE IF NOT EXISTS AMAZON_QUICK_ROLE;

-- Grant necessary privileges
GRANT USAGE ON DATABASE ALPACA_DEMO TO ROLE AMAZON_QUICK_ROLE;
GRANT USAGE ON SCHEMA ALPACA_DEMO.STREAMING TO ROLE AMAZON_QUICK_ROLE;
GRANT SELECT ON ALL TABLES IN SCHEMA ALPACA_DEMO.STREAMING TO ROLE AMAZON_QUICK_ROLE;
GRANT SELECT ON ALL DYNAMIC TABLES IN SCHEMA ALPACA_DEMO.STREAMING TO ROLE AMAZON_QUICK_ROLE;
GRANT USAGE ON WAREHOUSE ALPACA_DEMO_WH TO ROLE AMAZON_QUICK_ROLE;
GRANT USAGE ON MCP SERVER ALPACA_DEMO.STREAMING.STOCK_MCP_SERVER TO ROLE AMAZON_QUICK_ROLE;
GRANT USAGE ON SEMANTIC VIEW ALPACA_DEMO.STREAMING.STOCK_SEMANTIC_VIEW TO ROLE AMAZON_QUICK_ROLE;

-- Retrieve OAuth credentials (for AWS configuration)
DESCRIBE SECURITY INTEGRATION AMAZON_QUICK_OAUTH;
SELECT SYSTEM$SHOW_OAUTH_CLIENT_SECRETS('AMAZON_QUICK_OAUTH');
```

---

## Part 7: Amazon Q Business Integration

### Creating the Q Business Application

1. Navigate to [Amazon Q Business Console](https://console.aws.amazon.com/amazonq)
2. Create a new application with Identity Center authentication
3. Add a **Snowflake MCP Plugin** with these settings:
   - **MCP Server URL**: Your Snowflake MCP endpoint
   - **OAuth Configuration**: Client ID and Secret from Step 6
   - **Scopes**: `session:role:AMAZON_QUICK_ROLE`

### The Result

Once configured, users can ask natural language questions about stock market data:

![Amazon Q Business interface showing the stock-market-agent responding to a query about stock market trends with current prices for TSLA, MSFT, GOOGL, AAPL, AMZN, and NVDA](image.png)

*Amazon Q Business successfully querying our Stock Market Agent, returning real-time stock prices for major technology companies on February 13, 2026.*

---

## Debugging Journey: Lessons Learned

### Error: "No tool result received calling Cortex Agent"

This error plagued our MCP connection for several iterations. The root causes were:

1. **Missing warehouse in tool_resources**: The agent couldn't execute queries
2. **Semantic view syntax errors**: Invalid dimension definitions
3. **Using semantic_model instead of semantic_view**: External clients require semantic_view

Cortex Code helped identify each issue through iterative debugging:

```
User: "still getting this" [screenshot]
Cortex Code: Let me check the agent configuration... I see the 
tool_resources is missing the warehouse specification. For MCP 
access, the warehouse must be explicitly defined...
```

### Error: "Requested semantic expression must be DIMENSION or FACT"

This semantic view error occurs when:
- Metrics reference already-aggregated columns
- Dimension syntax doesn't include proper `AS <expr>` format
- Tables aren't properly declared in the TABLES clause

---

## Performance Considerations

### Dynamic Table Refresh

With `TARGET_LAG = '1 minute'`, our Dynamic Tables provide near-real-time analytics while minimizing compute costs. For lower latency requirements, consider:

```sql
ALTER DYNAMIC TABLE LATEST_PRICES SET TARGET_LAG = '10 seconds';
```

### Warehouse Sizing

For this demo, `XSMALL` warehouse is sufficient. Production deployments should consider:
- Query concurrency requirements
- Data volume growth
- Refresh frequency of Dynamic Tables

---

## Security Best Practices

1. **Principle of Least Privilege**: The `AMAZON_QUICK_ROLE` only has access to required objects
2. **OAuth Token Rotation**: 24-hour refresh token validity balances security and UX
3. **Audit Logging**: Enable Query History for compliance requirements
4. **Network Policies**: Consider IP allowlisting for production deployments

---

## Conclusion

This demo showcases the power of modern data architecture when combined with AI-assisted development:

- **Real-time streaming** from Alpaca Markets to Snowflake via Kinesis
- **Declarative transformations** with Dynamic Tables
- **Natural language access** through Cortex Agents and Semantic Views
- **Enterprise integration** via MCP Servers and Amazon Q Business
- **Rapid development** enabled by Cortex Code

The entire solution—from empty database to working AI assistant—was built in a single session using conversational development. This represents a paradigm shift in how we approach data engineering: less time reading documentation, more time building solutions.

### Resources

- [Snowflake Cortex Code Documentation](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-code)
- [Cortex Agent Documentation](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents)
- [Semantic Views Guide](https://docs.snowflake.com/en/user-guide/semantic-views)
- [MCP Server Reference](https://docs.snowflake.com/en/user-guide/mcp-servers)
- [Dynamic Tables Overview](https://docs.snowflake.com/en/user-guide/dynamic-tables)
- [Amazon Q Business](https://aws.amazon.com/q/business/)
- [Alpaca Markets API](https://alpaca.markets/docs/)

---

## Repository

The complete code for this demo is available at: [github.com/your-repo/aws-coco-demo](https://github.com/your-repo/aws-coco-demo)

Clone and follow the [DEMO_GUIDE.md](DEMO_GUIDE.md) for step-by-step instructions, or use [PROMPTS.md](PROMPTS.md) for copy-paste ready Cortex Code prompts.

---

*Built with Snowflake Cortex Code, AWS Kinesis, and a lot of real-time stock data.*
