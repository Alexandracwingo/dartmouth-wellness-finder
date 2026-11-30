"""Create the table in IRIS and load every resource in data/resources.csv with its embedding."""
import csv
from pathlib import Path

from db import TABLE, VECTOR_DIM, connect, embed

CSV_PATH = Path(__file__).parent / "data" / "resources.csv"


def main():
    conn = connect()
    cur = conn.cursor()

    # Start fresh each run so you can edit the CSV and reload.
    try:
        cur.execute(f"DROP TABLE {TABLE}")
    except Exception:
        pass  # table didn't exist yet

    cur.execute(f"""
        CREATE TABLE {TABLE} (
            Name        VARCHAR(200),
            Category    VARCHAR(50),
            Description VARCHAR(2000),
            HowToAccess VARCHAR(1000),
            Embedding   VECTOR(DOUBLE, {VECTOR_DIM})
        )
    """)

    insert_sql = f"""
        INSERT INTO {TABLE} (Name, Category, Description, HowToAccess, Embedding)
        VALUES (?, ?, ?, ?, TO_VECTOR(?, DOUBLE, {VECTOR_DIM}))
    """

    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    for row in rows:
        # Embed the name + description together so searches match on both.
        text = f"{row['name']}. {row['description']}"
        cur.execute(insert_sql, [
            row["name"], row["category"], row["description"],
            row["how_to_access"], embed(text),
        ])

    conn.commit()
    cur.execute(f"SELECT COUNT(*) FROM {TABLE}")
    print(f"Loaded {cur.fetchone()[0]} resources into {TABLE}.")
    conn.close()


if __name__ == "__main__":
    main()
