"""Offline unit/integration tests; NO OpenAI network or real Qdrant calls.

Run: python -m unittest discover -s tests -v
"""
import math
import re
import sys
import types
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import mp2_rag as lab


class FakePointStruct:
    def __init__(self, id, vector, payload):
        self.id, self.vector, self.payload = id, vector, payload


class FakeVectorParams:
    def __init__(self, size, distance):
        self.size, self.distance = size, distance


class FakeDistance:
    COSINE = 'COSINE'


class FakeQdrant:
    """In-memory simulation for testing calling conventions, not Qdrant performance."""
    def __init__(self):
        self.collections = {}
        self.config = {}

    def collection_exists(self, name):
        return name in self.collections

    def delete_collection(self, name):
        self.collections.pop(name, None)

    def create_collection(self, collection_name, vectors_config):
        self.collections[collection_name] = {}
        self.config[collection_name] = vectors_config

    def upsert(self, collection_name, points, wait=True):
        for p in points:
            self.collections[collection_name][p.id] = p

    def count(self, collection_name, exact=True):
        return types.SimpleNamespace(count=len(self.collections[collection_name]))

    def query_points(self, collection_name, query, limit, with_payload=True):
        def cos(a, b):
            dot = sum(x*y for x, y in zip(a,b))
            n1 = math.sqrt(sum(x*x for x in a)) or 1
            n2 = math.sqrt(sum(y*y for y in b)) or 1
            return dot/(n1*n2)
        scored=[]
        for p in self.collections[collection_name].values():
            score=cos(p.vector,query)
            scored.append(types.SimpleNamespace(id=p.id,payload=p.payload,score=score))
        return types.SimpleNamespace(points=sorted(scored,key=lambda p:p.score,reverse=True)[:limit])

    def scroll(self, collection_name, limit, offset=None, with_payload=True, with_vectors=False):
        pts=list(self.collections[collection_name].values())
        start = int(offset or 0)
        end = min(start+limit,len(pts))
        return pts[start:end], (end if end<len(pts) else None)


def fake_embed(texts):
    """Deterministic fake vectors using word hashing; not an actual embedding model."""
    import hashlib
    out=[]
    for t in texts:
        v=[0.0]*lab.EMBEDDING_DIM
        for token in re.findall(r'[a-z0-9]+',t.lower()):
            j=int.from_bytes(hashlib.sha256(token.encode()).digest()[:4],'big')%len(v)
            v[j]+=1.0
        out.append(v)
    return out


class TestMP2Offline(unittest.TestCase):
    def setUp(self):
        self.docs=lab.load_corpus(lab.CORPUS_DIR)

    def test_five_separate_cloudshop_docs(self):
        self.assertEqual(len(self.docs),5)
        self.assertTrue(all(d['source'].endswith('.txt') for d in self.docs))

    def test_chunking_sections_and_sources(self):
        chunks=[c for d in self.docs for c in lab.chunk_document(d)]
        self.assertEqual(len(chunks),20)
        self.assertEqual(len({c['chunk_id'] for c in chunks}),20)
        self.assertTrue(all(c['section'] and c['source'] and c['text'] for c in chunks))
        self.assertTrue(all(len(c['text'])<=lab.TARGET_CHUNK_SIZE for c in chunks))

    def test_five_questions_refer_to_real_files(self):
        qs=lab._read_jsonl(lab.DATA_DIR/'predefined_questions.jsonl')+lab._read_jsonl(lab.DATA_DIR/'learner_questions.jsonl')
        self.assertEqual(len(qs),5)
        self.assertEqual(len({q['id'] for q in qs}),5)
        sources={d['source'] for d in self.docs}
        self.assertEqual({q['expected_source'] for q in qs},sources)

    def test_pii_redaction(self):
        text,found=lab.redact_pii('Please contact test.person@example.com or +1 202-555-0142')
        self.assertNotIn('test.person@example.com',text)
        self.assertIn('email',found)
        self.assertIn('[EMAIL_REDACTED]',text)
        self.assertIn('phone',found)
        self.assertIn('[PHONE_REDACTED]',text)

    def test_indexing_and_query_with_simulated_client(self):
        fake = FakeQdrant()
        original=lab._qdrant_client
        fake_models=types.SimpleNamespace(PointStruct=FakePointStruct,
                                          VectorParams=FakeVectorParams,
                                          Distance=FakeDistance)
        try:
            lab._qdrant_client=fake
            with patch.dict(sys.modules,{'qdrant_client':types.SimpleNamespace(models=fake_models),
                                         'qdrant_client.models':fake_models}), patch.object(lab,'embed_texts',side_effect=fake_embed):
                lab.setup_collection()
                chunks=[c for d in self.docs for c in lab.chunk_document(d)]
                lab.ingest_chunks(chunks)
                self.assertEqual(fake.count(lab.COLLECTION_NAME).count,20)
                # Stable IDs mean a repeated upsert of the same docs adds no duplicates.
                lab.ingest_chunks(chunks)
                self.assertEqual(fake.count(lab.COLLECTION_NAME).count,20)
                result=lab.retrieve('What do RTO and RPO mean after regional failover?',k=3)
                self.assertEqual(len(result),3)
                self.assertTrue(result[0]['source'].endswith('.txt'))
                self.assertEqual(result[0]['score'],float(result[0]['score']))
                class FakeCompletion:
                    def create(self, **kwargs):
                        return types.SimpleNamespace(choices=[types.SimpleNamespace(message=types.SimpleNamespace(content='Demo answer [Source: sample — section].'))])
                class FakeOpenAI:
                    chat=types.SimpleNamespace(completions=FakeCompletion())
                with patch.object(lab,'get_openai',return_value=FakeOpenAI()):
                    answer=lab.answer('What do RTO and RPO mean?',k=3)
                self.assertTrue(answer['answer'])
                self.assertEqual(len(answer['citations']),3)
        finally:
            lab._qdrant_client=original


if __name__=='__main__':
    unittest.main()
