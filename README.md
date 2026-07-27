# ARON

> A browser engine built from scratch in Python.

ARON is a long-term educational project that explores how modern web browsers work internally by implementing each subsystem manually.

Instead of relying on existing browser frameworks, the project rebuilds browser components from the ground up to gain a deeper understanding of networking, parsing, rendering, and browser architecture.

---

## Goals

- Understand browser internals through implementation.
- Build reusable browser-related tools in Python.
- Create a modular architecture that can grow over time.
- Document the learning journey through real code.

---

## Current Features

- HTTP client
- HTTPS support
- Gzip decoding
- Cache manager
- Markdown parser
- Image downloader
- Python package support (`pip install -e .`)

---

## Planned Features

- HTML parser
- CSS parser
- DOM tree
- Layout engine
- Rendering engine
- JavaScript runtime integration
- Browser UI
- Developer tools
- Accessibility support

---

## Installation

```bash
pip install -e .
```

---

## Example

```python
from aron import URL

url = URL("https://example.com")
html = url.request()
```

---

## Project Structure

```text
ARON/
│
├── aron/
│   ├── browser.py
│   ├── cache.py
│   ├── helpers/
│   ├── network/
│   └── ...
│
├── pyproject.toml
├── README.md
└── LICENSE
```

---

## Why ARON?

This project is part of my Browser Engineering journey.

The goal is not only to build a browser, but also to develop the engineering mindset required to design scalable software systems from first principles.

---

## License

MIT