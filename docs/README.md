# Documentation

[🇫🇷 LISEZMOI.md](LISEZMOI.md) · 🇬🇧 English

Where to look and what each document answers. Everything here is written by
hand except [`api.md`](api.md), which is derived from the docstrings.

## Start here

| Document | The question it answers |
|---|---|
| [`../README.md`](../README.md) | What is this? Why is it built this way? |
| [`../EXAMPLES.md`](../EXAMPLES.md) | How do I do the thing I came to do? |
| [`../GALLERY.md`](../GALLERY.md) | What does it actually say about real repositories? |
| [`../TRIGGERS.md`](../TRIGGERS.md) | Is this the right tool for what I am asking? |
| [`../USING.md`](../USING.md) | How do I reach it from a script, a terminal, a browser, an agent, or Claude? |
| [`../LANDSCAPE.md`](../LANDSCAPE.md) | How does it compare to CodeCarbon, Scaphandre and the rest? |
| [`../MEASURING.md`](../MEASURING.md) | Which counters will this machine let me read? What do they cover? |
| [`../ANALYSIS.md`](../ANALYSIS.md) | Can reading the code, or running it, tell me its complexity and its cost? |
| [`../STANDARDS.md`](../STANDARDS.md) | Which standard is this? Which part of it does it not yet satisfy? |
| [`../ANNEX-XI.md`](../ANNEX-XI.md) | I have to document my model's energy consumption for the European Union (EU) artificial intelligence (AI) Act. What does this give me? What does it leave out? |
| [`../WATER.md`](../WATER.md) | Why does a package about compute report liters, when cooling water is neither destroyed nor necessarily spoiled? |
| [`../TRUST.md`](../TRUST.md) | Where does each field's status start after an audit, what raises it, and which fields stop at `estimated` for good? |
| [`../BOUNDARIES.md`](../BOUNDARIES.md) | Why two published figures for one inference differ by thirty-eight times? What does mine become under each boundary? |
| [`../INVENTORY.md`](../INVENTORY.md) | Which line of a corporate Greenhouse Gas (GHG) inventory do these numbers go on? What do they leave out? |

## Reference

| Document | The question it answers |
|---|---|
| [`api.md`](api.md) | What does `import saggio` give me? |
| [`../skills/saggio/references/schema.md`](../skills/saggio/references/schema.md) | What may a cost model contain? |
| [`../skills/saggio/references/honesty-taxonomy.md`](../skills/saggio/references/honesty-taxonomy.md) | What do the four statuses mean, exactly? |
| [`../skills/saggio/references/green-algorithms.md`](../skills/saggio/references/green-algorithms.md) | Where does the arithmetic come from? |
| [`../skills/saggio/references/code-analysis.md`](../skills/saggio/references/code-analysis.md) | Which analyses are allowed to produce a number? Which are not? |
| [`../skills/saggio/references/inventory.md`](../skills/saggio/references/inventory.md) | What may an agent say to the people who have to file the figure? |
| [`../CHANGELOG.md`](../CHANGELOG.md) | What changed? Does it affect me? |

The schema and taxonomy references live under `skills/` because an agent reads
them too: one copy that two readers share cannot drift from itself.

## Working on the package

| Document | The question it answers |
|---|---|
| [`../CONTRIBUTING.md`](../CONTRIBUTING.md) | How do I add a catalog row, or a test? |
| [`../CODING.md`](../CODING.md) | What style is this repository written in? |
| [`../reporting/README.md`](../reporting/README.md) | How do I change what a report looks like? |

## Regenerating the application programming interface (API) page

```bash
python docs/sync_api.py            # write it
python docs/sync_api.py --check    # report drift, exit 1, write nothing
```

A contract test runs `--check`, so a docstring edited without regenerating the
page fails the build rather than shipping a stale reference.
