"""
Supabase MCP Server
A FastMCP server providing tools for interacting with Supabase (SAYERS DATA project)
"""

from fastmcp import FastMCP
import os
import httpx
from typing import Optional, List, Dict, Any
from datetime import datetime

mcp = FastMCP("Supabase")

# Configuration
SUPABASE_URL = "https://gshsshaodoyttdxippwx.supabase.co"
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY") or os.getenv("SUPABASE_KEY")
PROJECT_REF = "gshsshaodoyttdxippwx"

if not SUPABASE_KEY:
    raise ValueError("SUPABASE_SERVICE_ROLE_KEY or SUPABASE_KEY environment variable must be set")


def _make_request(
    endpoint: str,
    method: str = "GET",
    params: Optional[Dict] = None,
    json: Optional[Dict] = None,
    headers: Optional[Dict] = None
) -> Any:
    """Make authenticated request to Supabase REST API"""
    default_headers = {
        "apikey": SUPABASE_KEY,
        "Authorization": f"Bearer {SUPABASE_KEY}",
        "Content-Type": "application/json",
        "Prefer": "return=representation"
    }

    if headers:
        default_headers.update(headers)

    try:
        response = httpx.request(
            method=method,
            url=f"{SUPABASE_URL}/rest/v1/{endpoint}",
            headers=default_headers,
            params=params,
            json=json,
            timeout=30.0
        )
        response.raise_for_status()

        if response.status_code == 204:  # No content
            return {"success": True}

        return response.json() if response.text else {"success": True}

    except httpx.HTTPStatusError as e:
        error_msg = f"Supabase API error: {e.response.status_code}"
        try:
            error_detail = e.response.json()
            error_msg += f" - {error_detail.get('message', error_detail)}"
        except:
            error_msg += f" - {e.response.text}"
        raise ValueError(error_msg)
    except Exception as e:
        raise ValueError(f"Request failed: {str(e)}")


# Table Management Tools

@mcp.tool()
def list_tables(schemas: List[str] = ["public"]) -> List[Dict]:
    """
    List all tables in specified schemas

    Args:
        schemas: List of schema names to include (default: ["public"])

    Returns:
        List of table information including name, schema, and columns
    """
    tables = []

    for schema in schemas:
        try:
            response = httpx.get(
                f"{SUPABASE_URL}/rest/v1/",
                headers={
                    "apikey": SUPABASE_KEY,
                    "Authorization": f"Bearer {SUPABASE_KEY}"
                },
                timeout=10.0
            )
            # Parse OpenAPI schema to get table names
            if response.status_code == 200:
                data = response.json()
                if "definitions" in data:
                    for table_name in data["definitions"].keys():
                        if not table_name.startswith("_"):
                            tables.append({
                                "schema": schema,
                                "name": table_name,
                                "type": "table"
                            })
        except Exception as e:
            pass

    return tables


@mcp.tool()
def execute_sql(query: str) -> List[Dict]:
    """
    Execute raw SQL query in Supabase database

    Args:
        query: SQL query to execute

    Returns:
        Query results as list of dictionaries
    """
    try:
        response = httpx.post(
            f"{SUPABASE_URL}/rest/v1/rpc/exec_sql",
            headers={
                "apikey": SUPABASE_KEY,
                "Authorization": f"Bearer {SUPABASE_KEY}",
                "Content-Type": "application/json"
            },
            json={"query": query},
            timeout=60.0
        )
        response.raise_for_status()
        return response.json()
    except httpx.HTTPStatusError as e:
        # Try alternative method using PostgREST
        raise ValueError(f"SQL execution failed: {e.response.text}")


# Data Query Tools

@mcp.tool()
def query_table(
    table: str,
    select: str = "*",
    filters: Optional[Dict[str, Any]] = None,
    order: Optional[str] = None,
    limit: int = 100,
    offset: int = 0
) -> List[Dict]:
    """
    Query data from a Supabase table with filters and pagination

    Args:
        table: Table name to query
        select: Columns to select (default: "*")
        filters: Dictionary of column=value filters (e.g., {"status": "active"})
        order: Column to order by (e.g., "created_at.desc")
        limit: Maximum rows to return (default: 100)
        offset: Number of rows to skip (default: 0)

    Returns:
        List of matching rows
    """
    params = {
        "select": select,
        "limit": limit,
        "offset": offset
    }

    if order:
        params["order"] = order

    if filters:
        for key, value in filters.items():
            params[key] = f"eq.{value}"

    return _make_request(table, params=params)


@mcp.tool()
def insert_row(table: str, data: Dict[str, Any]) -> Dict:
    """
    Insert a new row into a Supabase table

    Args:
        table: Table name
        data: Dictionary of column=value pairs to insert

    Returns:
        Inserted row data
    """
    result = _make_request(table, method="POST", json=data)
    return result[0] if isinstance(result, list) and result else result


@mcp.tool()
def update_rows(
    table: str,
    filters: Dict[str, Any],
    data: Dict[str, Any]
) -> List[Dict]:
    """
    Update rows in a Supabase table matching filters

    Args:
        table: Table name
        filters: Dictionary of column=value filters to match rows
        data: Dictionary of column=value pairs to update

    Returns:
        Updated rows
    """
    params = {}
    for key, value in filters.items():
        params[key] = f"eq.{value}"

    return _make_request(table, method="PATCH", params=params, json=data)


@mcp.tool()
def delete_rows(table: str, filters: Dict[str, Any]) -> Dict:
    """
    Delete rows from a Supabase table matching filters

    Args:
        table: Table name
        filters: Dictionary of column=value filters to match rows

    Returns:
        Success confirmation
    """
    params = {}
    for key, value in filters.items():
        params[key] = f"eq.{value}"

    return _make_request(table, method="DELETE", params=params)


# Personal Finance Tools (SAYERS DATA specific)

@mcp.tool()
def get_recent_transactions(
    account_id: Optional[str] = None,
    days: int = 7,
    limit: int = 50
) -> List[Dict]:
    """
    Get recent UpBank transactions from personal_transactions table

    Args:
        account_id: Optional account ID to filter by
        days: Number of days to look back (default: 7)
        limit: Maximum transactions to return (default: 50)

    Returns:
        List of recent transactions
    """
    from datetime import datetime, timedelta

    since = (datetime.now() - timedelta(days=days)).isoformat()

    params = {
        "select": "*",
        "order": "transaction_date.desc",
        "limit": limit,
        "transaction_date": f"gte.{since}"
    }

    if account_id:
        params["account_id"] = f"eq.{account_id}"

    return _make_request("personal_transactions", params=params)


@mcp.tool()
def get_accounts() -> List[Dict]:
    """
    Get all UpBank accounts from personal_accounts table

    Returns:
        List of account information including balances
    """
    return _make_request(
        "personal_accounts",
        params={"select": "*", "order": "created_at.desc"}
    )


@mcp.tool()
def get_spending_summary(days: int = 30) -> Dict:
    """
    Get spending summary for the last N days

    Args:
        days: Number of days to analyze (default: 30)

    Returns:
        Spending statistics including total, average, and category breakdown
    """
    from datetime import datetime, timedelta

    since = (datetime.now() - timedelta(days=days)).isoformat()

    # Get transactions
    transactions = _make_request(
        "personal_transactions",
        params={
            "select": "amount,description,category",
            "transaction_date": f"gte.{since}",
            "amount": "lt.0"  # Only debits (negative amounts)
        }
    )

    # Calculate summary
    total = sum(float(t.get("amount", 0)) for t in transactions)
    count = len(transactions)
    avg = total / count if count > 0 else 0

    # Category breakdown
    categories = {}
    for t in transactions:
        cat = t.get("category") or "uncategorized"
        categories[cat] = categories.get(cat, 0) + float(t.get("amount", 0))

    return {
        "period_days": days,
        "total_spent": abs(total),
        "transaction_count": count,
        "average_transaction": abs(avg),
        "categories": {k: abs(v) for k, v in sorted(categories.items(), key=lambda x: x[1])}
    }


# Migration Tools

@mcp.tool()
def apply_migration(name: str, query: str) -> Dict:
    """
    Apply a database migration (DDL operations)

    Args:
        name: Migration name in snake_case
        query: SQL DDL query to execute

    Returns:
        Migration result
    """
    # For DDL operations, we need to use SQL execution
    try:
        result = execute_sql(query)
        return {
            "migration": name,
            "status": "success",
            "result": result
        }
    except Exception as e:
        raise ValueError(f"Migration failed: {str(e)}")


if __name__ == "__main__":
    mcp.run()
