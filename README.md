# Supabase MCP Server

FastMCP-based MCP server for interacting with Supabase (SAYERS DATA project: `gshsshaodoyttdxippwx`)

## Features

### Core Database Operations
- **list_tables** - List all tables in specified schemas
- **execute_sql** - Execute raw SQL queries
- **query_table** - Query with filters, pagination, and ordering
- **insert_row** - Insert new records
- **update_rows** - Update existing records with filters
- **delete_rows** - Delete records matching filters

### Personal Finance Tools (UpBank Integration)
- **get_recent_transactions** - Get recent banking transactions
- **get_accounts** - List all UpBank accounts with balances
- **get_spending_summary** - Analyze spending patterns with category breakdown

### Migration Tools
- **apply_migration** - Apply database migrations (DDL operations)

## Installation

### Local Development

```bash
# Clone repository
git clone https://github.com/harrysayers7/supabase-mcp-cloud.git
cd supabase-mcp-cloud

# Install dependencies
pip install -r requirements.txt

# Set environment variable
export SUPABASE_SERVICE_ROLE_KEY="your_service_role_key_here"

# Run locally
python server.py
```

### Environment Variables

- `SUPABASE_SERVICE_ROLE_KEY` (required) - Supabase service role key for full database access
- Alternative: `SUPABASE_KEY` - Will be used if service role key not provided

## Deployment

### FastMCP Cloud

1. **Push to GitHub** (already done)
2. **Go to https://fastmcp.cloud**
3. **Sign in with GitHub**
4. **Create New Project**:
   - Select `supabase-mcp-cloud` repository
   - Project name: `supabase-sayers` (generates URL: `https://supabase-sayers.fastmcp.app/mcp`)
   - Entrypoint: `server.py`
   - Environment Variables:
     ```
     SUPABASE_SERVICE_ROLE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
     ```
5. **Deploy**

### Auto-deployment
- Pushes to `main` branch trigger automatic redeployment
- View logs in FastMCP Cloud dashboard

## Claude Code Integration

### Option 1: Add to Project `.mcp.json`

```json
{
  "mcpServers": {
    "supabase-cloud": {
      "transport": "http",
      "url": "https://supabase-sayers.fastmcp.app/mcp"
    }
  }
}
```

### Option 2: Enable in `.claude/settings.local.json`

```json
{
  "enabledMcpjsonServers": [
    "supabase-cloud"
  ]
}
```

**Then restart Claude Code completely**

## Usage Examples

### Query Recent Transactions
```python
# Get last 30 days of transactions
transactions = get_recent_transactions(days=30, limit=100)

# Get transactions for specific account
account_txns = get_recent_transactions(
    account_id="acc_xxxxxxxxxx",
    days=7
)
```

### Spending Analysis
```python
# Get 30-day spending summary
summary = get_spending_summary(days=30)
# Returns: total_spent, transaction_count, average, category breakdown
```

### Query Custom Data
```python
# Query with filters
invoices = query_table(
    table="invoices",
    filters={"status": "pending"},
    order="due_date.asc",
    limit=50
)

# Insert new record
new_contact = insert_row(
    table="contacts",
    data={
        "name": "John Doe",
        "email": "john@example.com",
        "company": "Acme Corp"
    }
)
```

### Execute SQL
```python
# Run custom query
result = execute_sql("""
    SELECT category, SUM(ABS(amount)) as total
    FROM personal_transactions
    WHERE transaction_date > NOW() - INTERVAL '30 days'
    AND amount < 0
    GROUP BY category
    ORDER BY total DESC
""")
```

## Database Schema

### Key Tables (SAYERS DATA project)

**Personal Banking**:
- `personal_accounts` - UpBank accounts
- `personal_transactions` - Transaction history
- `upbank_categories` - Category mappings

**Sync Management**:
- `sync_sessions` - Sync tracking
- `sync_checkpoints` - Resume points
- `sync_errors` - Error logs

**Business Data**:
- `entities` - Business entities (sole trader, contacts)
- `contacts` - Business contacts
- `invoices` - Receivables and payables

## Troubleshooting

### "Environment variable not set" error
- Check FastMCP Cloud dashboard → Environment Variables
- Verify `SUPABASE_SERVICE_ROLE_KEY` is set correctly

### Tools not appearing in Claude
- Restart Claude Code completely (close all windows)
- Verify server is in `enabledMcpjsonServers` array
- Check FastMCP Cloud deployment logs for errors

### Authentication failures
- Confirm service role key is correct (starts with `eyJh...`)
- Verify project ref is `gshsshaodoyttdxippwx`

## Development

### Testing Locally

```bash
# Set environment variable
export SUPABASE_SERVICE_ROLE_KEY="your_key"

# Run server
python server.py

# In another terminal, test MCP connection
# (Use MCP inspector or Claude Code)
```

### Adding New Tools

1. Add new function with `@mcp.tool()` decorator
2. Include comprehensive docstring with Args/Returns
3. Use type hints for automatic schema generation
4. Test locally before deploying
5. Push to GitHub (auto-deploys to FastMCP Cloud)

## Project Information

- **Supabase Project**: SAYERS DATA (`gshsshaodoyttdxippwx`)
- **Project URL**: https://gshsshaodoyttdxippwx.supabase.co
- **Region**: Sydney, Australia
- **Use Case**: Personal finance tracking, business data management, automation workflows

## License

Private - Harrison Robert Sayers

## Support

For issues or questions:
- Check FastMCP Cloud deployment logs
- Review Supabase project logs
- Verify environment variables are set correctly
