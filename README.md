# OpenSEO Toolkit

A practical, extensible Python toolkit for bounded technical SEO audits. It crawls a limited number of pages on one host and produces HTML and JSON reports.

> **Project status:** early development (v0.1.0). Findings are diagnostic suggestions, not guarantees of search ranking outcomes.

## Features

- Bounded same-host crawl with a configurable page limit.
- Page title and meta description checks.
- H1 heading and canonical link checks.
- Image alt-attribute checks.
- Internal and external link counts.
- HTTP errors and fetch failures.
- Basic `robots.txt` and common sitemap discovery.
- HTML and JSON reports.
- Command-line interface and automated tests.

## Requirements

- Python 3.9+
- Network access to the target website

## Install from source

```bash
git clone https://github.com/YOUR_GITHUB_USERNAME/openseo-toolkit.git
cd openseo-toolkit
python -m venv .venv
# macOS/Linux:
source .venv/bin/activate
# Windows PowerShell:
# .venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

## Run an audit

```bash
openseo https://example.com --max-pages 25 --format both
```

This creates `openseo-report.html` and `openseo-report.json` in the current directory.

Options:

```text
openseo URL [--max-pages N] [--timeout SECONDS]
             [--format html|json|both] [--output PREFIX]
```

You can also run it without installing the console script:

```bash
python -m openseo.cli https://example.com
```

## Run tests

```bash
pytest
ruff check src tests
```

## Responsible crawling

- Only crawl websites you own or are authorized to test.
- Keep `--max-pages` conservative and respect the site's terms and crawl policies.
- This initial version does not implement full robots.txt rule enforcement, JavaScript rendering, authentication, or rate-limit coordination.
- Do not use the tool to overload websites. Consider adding delays and more robust robots policy handling before large-scale use.

## Current limitations

This is an initial release, not a replacement for Google Search Console, Lighthouse, or a professional SEO review. It does not calculate Core Web Vitals, render JavaScript, verify structured data against every schema rule, or guarantee that every discovered URL is crawlable. Title and description length thresholds are heuristics.

## Roadmap

- Robots.txt rule parsing and crawl-delay support.
- Sitemap URL ingestion and validation.
- Retry/backoff and configurable request pacing.
- Redirect-chain reporting.
- Structured data extraction and validation.
- Optional Lighthouse/PageSpeed Insights integration.
- CSV export and richer report summaries.
- More unit and integration tests.

## Contributing

Contributions are welcome. Please open an issue before large changes, add tests for bug fixes and features, run `pytest` and `ruff check src tests`, and describe the behavior change in your pull request.

See [CONTRIBUTING.md](CONTRIBUTING.md) and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

## Security

Please do not publish credentials, API keys, private URLs, or personal data in issues. See [SECURITY.md](SECURITY.md).

## License

MIT. See [LICENSE](LICENSE).
