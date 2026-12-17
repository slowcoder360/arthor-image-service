# HANDOFF — U10 hero taste corpus land (LB-M0)

> **Wave:** Live Builder W0. **Branch:** `pod/u10-hero-taste-corpus` @ `18f42e3`. **Blocks:** live hero triad in arthor-ai.

---

## Goal

Land benefit-first compiler 4.2 + **30 v2 slug corpus** + `generation_mode: "corpus"` default on `main`.

---

## Deliverables (already on pod — verify + land)

| Path | Expect |
|------|--------|
| `data/hero_taste_corpus/v2/*.yaml` | **30** slugs, each 3/3 `approved_by: justin` |
| `data/hero_taste_corpus/v1/*.yaml` | **6** coarse labels |
| `app/style/hero_taste_corpus.py` | v2 slug resolver prefers slug match |
| `app/payload/hero_models.py` | `generation_mode: "corpus"`, `corpus_version: "2.0"` |
| `app/routes/hero_candidates.py` | corpus fulfillment path |

---

## Done when

1. Pod rebased on `main`; pytest green (`pytest` hero + corpus tests)
2. `agent-control/slice-status.md` updated — U9/U10 **landed**
3. Branch pushed; tip SHA reported
4. Justin merges to `main`
5. Deploy image-service with corpus data before arthor-ai LB-E3

---

## Out of scope

- arthor-ai consumer wire (LB-M2 in arthor-ai repo)
- Vertical prompt tuning (Justin operator)
- Full asset-pack GET route

---

## Smoke after merge

```bash
curl -X POST "$BASE/images/hero-candidates/generate" \
  -H "X-Arthor-Signature: ..." \
  -d '{"business":{"slug":"dental"},...}'
# Expect corpus_backed URLs, no OpenAI call
```
