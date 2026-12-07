# Citation Paths

A source-tracing desk inspired by the citation and case-briefing skills in Marvin Cable's public COMPSCI563 syllabus. Three abstract assertions, six possible reference edges and three external source anchors. All512graphs are authored classroom structures. This is a teaching companion, not a research-paper reproduction, real legal analysis, endorsed assignment or measured learning intervention.

Live: https://harsh23kashyap.github.io/citation-paths/

Compare the citation-present baseline, direct-source control and ordinary source reachability. Add an exit to a cycle, withdraw an anchor, build reachability one hop at a time, inspect all saved graphs, or download graphJSON/viewCSV/fullcensusJSON. Original results replay saved masks; withdrawal witnesses are reconstructed in browser and labeled. No model or external lookup runs.

## Reproduce

Python3standardlibrary only for the primary census/checker/build:

```sh
python3 run.py
python3 check.py
python3 build.py
python3 -m http.server 8000 --directory website
```

Open localhost:8000. Optional frontend path-helper verification also requires Node:

```sh
python3 analysis/check_browser_paths.py
```

The frozen protocol/inputs/seal precede evaluation. All6144original/withdrawal node-path states independently checked, four planted corruptions rejected and same-environment replay verified. No fresh-environment reproduction claim. See FINDINGS.md, SOURCES.md, QUALITY.md and PUBLICATION_MANIFEST.json.

An edge means citation, not entailment. A path to an assumed available anchor does not prove truth or legal validity. All sources/assertions are abstract placeholders, not actual legal rules or cases. MITcode/data; source syllabus content/assets not redistributed.
