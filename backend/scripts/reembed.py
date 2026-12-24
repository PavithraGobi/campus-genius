"""Re-embed every stored chunk with the current model. Safe to run again.

Run from backend/:  python -m scripts.reembed
"""

from app.core.supabase_client import get_supabase_client
from app.services.embedding_service import embedding_service

PAGE = 50


def main() -> None:
    client = get_supabase_client()
    done = 0
    while True:
        rows = (
            client.table("chunks").select("id, chunk_text").order("id")
            .range(done, done + PAGE - 1).execute().data
        )
        if not rows:
            break
        vectors = embedding_service.embed_texts([r["chunk_text"] for r in rows])
        for row, vector in zip(rows, vectors):
            client.table("chunks").update({"embedding": vector}).eq("id", row["id"]).execute()
        done += len(rows)
        print(f"re-embedded {done} chunks")
    print("Done.")


if __name__ == "__main__":
    main()
