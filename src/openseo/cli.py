"""Command-line interface."""
import argparse

from .audit import audit_site
from .report import write_html, write_json


def main():
    parser = argparse.ArgumentParser(description="Run a bounded technical SEO audit.")
    parser.add_argument("url", help="Website URL, including http:// or https://")
    parser.add_argument("--max-pages", type=int, default=25, help="Maximum pages to crawl (default: 25)")
    parser.add_argument("--timeout", type=int, default=12, help="Request timeout in seconds")
    parser.add_argument("--format", choices=("html", "json", "both"), default="both")
    parser.add_argument("--output", default="openseo-report", help="Output filename prefix")
    args = parser.parse_args()
    try:
        result = audit_site(args.url, max_pages=args.max_pages, timeout=args.timeout)
    except (ValueError, KeyboardInterrupt) as exc:
        parser.error(str(exc))
    if args.format in ("json", "both"):
        write_json(result, f"{args.output}.json")
        print(f"Wrote {args.output}.json")
    if args.format in ("html", "both"):
        write_html(result, f"{args.output}.html")
        print(f"Wrote {args.output}.html")
    print(f"Crawled {result.pages_crawled} page(s); found {len(result.issues)} issue(s).")


if __name__ == "__main__":
    main()
