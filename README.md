# AWS + Snowflake Cortex Code Demo

Build a real-time stock data pipeline from Alpaca Markets to Amazon Q Business, powered by Snowflake Cortex Agents.

## What This Demo Shows

- **Cortex Code**: AI-powered development assistant building the entire solution
- **Real-time Data**: Alpaca WebSocket → AWS Kinesis → Snowflake
- **Dynamic Tables**: Auto-refreshing materialized views for analytics
- **Semantic Views**: Business-friendly data layer for AI
- **Cortex Agents**: Natural language to SQL via Cortex Analyst
- **MCP Server**: External API access for Amazon Q integration

## Quick Start

### Prerequisites
- Snowflake account with ACCOUNTADMIN access
- AWS account with Amazon Q Business
- [Optional] Alpaca Markets account for live data

### Files in This Repo

| File | Description |
|------|-------------|
| `DEMO_GUIDE.md` | Complete walkthrough with architecture diagram |
| `PROMPTS.md` | Copy-paste ready prompts for Cortex Code |
| `alpaca_producer.py` | Python script for live Alpaca data (optional) |
| `.env.example` | Template for credentials |

### Run the Demo

1. Open Cortex Code in Snowflake
2. Copy prompts from `PROMPTS.md` sequentially
3. Configure Amazon Q with the OAuth credentials provided
4. Ask natural language questions about stock data!

## Sample Questions for Amazon Q

Once configured, try asking:
- "What is the current price of AAPL?"
- "Show me trading volume for TSLA"
- "Which stock has the highest price?"
- "Compare MSFT and GOOGL prices"

## Architecture

```
Alpaca API → AWS Kinesis → Snowflake Tables → Dynamic Tables
                                    ↓
                            Semantic View
                                    ↓
                            Cortex Agent ← MCP Server ← Amazon Q
```

## Cleanup

Say `cleanup demo` in Cortex Code to remove all resources.

## Resources

- [Blog Post](#) *(coming soon)*
- [Snowflake Cortex Agents Docs](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents)
- [Alpaca Markets API](https://docs.alpaca.markets/)

## License

MIT
