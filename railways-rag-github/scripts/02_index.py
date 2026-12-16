"""
Embed all chunks (dense + BM25) into a fresh Qdrant collection.

    python scripts/02_index.py
"""
import json
import uuid

from qdrant_client import models

from common import CHUNKS, COLLECTION, embedders, get_client


def main():
    chunks = [json.loads(line) for line in CHUNKS.open(encoding="utf-8")]
    client = get_client()
    if client.collection_exists(COLLECTION):
        client.delete_collection(COLLECTION)
    client.create_collection(
        COLLECTION,
        vectors_config={"dense": models.VectorParams(size=384, distance=models.Distance.COSINE)},
        sparse_vectors_config={"bm25": models.SparseVectorParams(modifier=models.Modifier.IDF)})

    dense, sparse = embedders()
    texts = [c["text"] for c in chunks]
    client.upsert(COLLECTION, points=[
        models.PointStruct(
            id=str(uuid.uuid5(uuid.NAMESPACE_URL, c["chunk_id"])),
            vector={"dense": d.tolist(),
                    "bm25": models.SparseVector(indices=s.indices.tolist(), values=s.values.tolist())},
            payload=c)
        for c, d, s in zip(chunks, dense.embed(texts), sparse.embed(texts))])
    print(f"Indexed {client.count(COLLECTION).count} chunks into '{COLLECTION}'")
    client.close()


if __name__ == "__main__":
    main()
