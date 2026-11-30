"""Ask a question in plain English and get the best-matching wellness resources.

Examples:
    python search.py "I'm so stressed about midterms I can't sleep"
    python search.py "I feel like I don't fit in here" --category community
    python search.py            (interactive mode)
"""
import argparse

from db import TABLE, VECTOR_DIM, connect, embed

# Always surface crisis help when someone may be in danger,
# no matter what the similarity scores say.
CRISIS_WORDS = [
    "suicide", "suicidal", "kill myself", "end my life", "self harm",
    "self-harm", "hurt myself", "want to die", "don't want to be here",
]
CRISIS_MESSAGE = (
    "\n  If you're in crisis or thinking about hurting yourself, call or text 988\n"
    "  (Suicide & Crisis Lifeline, 24/7) or call 911 in an emergency.\n"
)


def search(cur, query, top_k=3, category=None):
    """Hybrid search: vector similarity, plus an optional ordinary SQL filter."""
    where = "WHERE Category = ?" if category else ""
    sql = f"""
        SELECT TOP {int(top_k)} Name, Category, Description, HowToAccess,
               VECTOR_COSINE(Embedding, TO_VECTOR(?, DOUBLE, {VECTOR_DIM})) AS Score
        FROM {TABLE}
        {where}
        ORDER BY Score DESC
    """
    params = [embed(query)] + ([category] if category else [])
    cur.execute(sql, params)
    return cur.fetchall()


def show(query, results):
    if any(w in query.lower() for w in CRISIS_WORDS):
        print(CRISIS_MESSAGE)
    if not results:
        print("  No matches. Try rewording, or drop the category filter.")
    for name, category, description, how, score in results:
        print(f"\n  {name}  [{category}]  match: {score:.2f}")
        print(f"    {description}")
        print(f"    How to access: {how}")
    print()


def main():
    parser = argparse.ArgumentParser(description="Semantic search over wellness resources")
    parser.add_argument("query", nargs="?", help="what's going on, in your own words")
    parser.add_argument("--top", type=int, default=3, help="number of results")
    parser.add_argument("--category", help="only search one category, e.g. academic")
    args = parser.parse_args()

    conn = connect()
    cur = conn.cursor()

    if args.query:
        show(args.query, search(cur, args.query, args.top, args.category))
    else:
        print("Describe what's going on (blank line to quit).")
        while True:
            q = input("> ").strip()
            if not q:
                break
            show(q, search(cur, q, args.top, args.category))

    conn.close()


if __name__ == "__main__":
    main()
