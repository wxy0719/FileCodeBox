from tortoise import connections

# Record uploader IP for shares, parcel items and collect submissions.
# Idempotent ALTER TABLE checks so upgrades and reruns are always safe.


async def _table_exists(conn, table: str) -> bool:
    result = await conn.execute_query(
        "SELECT name FROM sqlite_master WHERE type='table' AND name = ?", [table]
    )
    return bool(result[1])


async def _existing_columns(conn, table: str) -> set[str]:
    result = await conn.execute_query(f"PRAGMA table_info({table})")
    rows = result[1] if result and len(result) > 1 else []
    return {row[1] for row in rows}


async def _add_column_if_missing(conn, table: str, column: str, ddl: str) -> None:
    if not await _table_exists(conn, table):
        return
    cols = await _existing_columns(conn, table)
    if column not in cols:
        await conn.execute_query(f"ALTER TABLE {table} ADD COLUMN {column} {ddl}")


async def migrate():
    conn = connections.get("default")
    await _add_column_if_missing(conn, "filecodes", "uploader_ip", "VARCHAR(64)")
    await _add_column_if_missing(conn, "parcelitems", "uploader_ip", "VARCHAR(64)")
    await _add_column_if_missing(conn, "collectsubmissions", "uploader_ip", "VARCHAR(64)")
