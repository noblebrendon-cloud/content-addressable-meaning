# Content-Addressable Meaning

**Brendon R. Coleman · Research software · v0.1.0 · December 16, 2026**

[Public Architecture research note](https://brendonrcoleman.com/public-architecture/content-addressable-meaning/) · [Research report](semantic_backlog_prototype/RESEARCH_REPORT.md) · [Citation](CITATION.cff) · [Rights](RIGHTS.txt)

Can a backlog recognize a requirement it has seen before when the wording changes? This experiment separates three questions. Did the original bytes change? Did the structured claim change under a fixed set of rules? Can someone reconstruct the recorded result?

For the requirement “the operator must preserve the source report before review,” the prototype treats “retain” as a declared synonym for “preserve.” Moving the obligation to after review changes the claim. Prohibiting that action in the same scope contradicts the original. An unsupported exception causes the parser to withhold a semantic digest.

## What the experiment checks

The parser extracts the item, actor, modality, action, target and phase from the entire source. A separate check requires the supplied synthetic observation to agree with this reading. The semantic digest covers the sorted, deduplicated claims, the schema and the policy digest. The receipt preserves the original source and model output byte for byte, including repeated lines.

The 62 tests passed on Linux with Python 3.13.5 and again with Python 3.12.16. In the generated single-claim test, 432 combinations each had three expressions. Each group shared a digest and the 432 groups remained distinct. The vocabulary generated these examples. The result measures consistency under those rules. Real model performance and open-ended paraphrase recognition remain untested.

## Reproduce the result

Use Python 3.10 or later in the extracted release directory. Only the standard library is used. The following command checks the prototype manifest, runs the tests, compares both demonstrations and replays the eight archived receipts.

```console
python -B verify_release.py
```

For the short demonstration alone, run this from the same directory.

```console
python -B semantic_backlog_prototype/demo.py
```

| Evidence | Contents |
| --- | --- |
| [Original implementation](semantic_backlog_prototype/semantic_backlog.py) | Parser, serializer, digest calculation and comparison |
| [Fixtures](semantic_backlog_prototype/fixtures.py) | Synthetic text and simulated model responses |
| [Test suite](semantic_backlog_prototype/test_semantic_backlog.py) | Positive, negative, integrity and replay checks |
| [Recorded results](semantic_backlog_prototype/test_results.txt) | Full original test log |
| [Demo receipts](semantic_backlog_prototype/demo_receipts.json) | Eight receipts, seven comparisons and replay |
| [Original documentation](semantic_backlog_prototype/README.md) | Input contract, API and limitations |

## Scope and provenance

All eleven files in the prototype directory reproduce the original experimental package. The public release adds documentation, citation data, a rights notice and verification support outside that directory. The original development ZIP had SHA-256 `59480f1bf451b849229db6fd57bc7fb7d157640fceaa73087ae78891221682b1`. The public ZIP has its own checksum on the research page.

The experiment references [Signal Agent's intake hashing code](https://github.com/noblebrendon-cloud/signal_agent/commit/c58cfb16242ef9ea5ddfcd32f8b70bc189584548). It runs independently. All inputs are synthetic. No account, model, network access or production backlog is needed. ChatGPT assisted with implementation, test construction and documentation.

A match gives a reviewer a reason to compare two records. It does not establish truth, identity of the author, approval, or permission to change an existing record. Replay detection uses process memory. To detect wholesale replacement of an otherwise consistent package, compare its digest against a trusted external copy.

## Citation and rights

Coleman, Brendon R. (2026). *Content-Addressable Meaning* (Version 0.1.0) [Research software]. Zenodo. https://doi.org/10.5281/zenodo.25315015

[Archive of all versions](https://doi.org/10.5281/zenodo.25315014) · [GitHub release](https://github.com/noblebrendon-cloud/content-addressable-meaning/releases/tag/v0.1.0)

Copyright © 2026 Brendon R. Coleman. All rights reserved. See [RIGHTS.txt](RIGHTS.txt).
