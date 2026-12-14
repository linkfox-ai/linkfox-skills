"""Read Amazon result cards from a user-saved HTML page. No network access."""
import argparse
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit


VOID = set("area base br col embed hr img input link meta param source track wbr".split())
SPONSOR = {"sponsored", "gesponsert", "sponsorisé", "sponsorizzato", "patrocinado", "スポンサー"}
MARKETS = {"amazon." + t for t in
           "com co.uk de fr it es co.jp ca com.au com.br in nl se pl sg sa ae com.mx com.tr com.be cn eg".split()}


def clean(values):
    return " ".join(" ".join(values).split())


class ResultCards(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.rows = []
        self.card = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in VOID:
            return
        flags = set(self.stack[-1][1]) if self.stack else set()
        is_card = False
        if self.card is None and a.get("data-component-type") == "s-search-result":
            asin = (a.get("data-asin") or "").strip().upper()
            if re.fullmatch("[A-Z0-9]{10}", asin):
                self.card = {"asin": asin, "title": [], "price": [], "badge": None}
                flags.clear()
                is_card = True
        if self.card is not None:
            classes = set((a.get("class") or "").split())
            if tag in ("style", "script"):
                flags.add("ignore")
            if tag == "h2":
                flags.add("heading")
                if a.get("aria-label") and not self.card["title"]:
                    self.card["headingLabel"] = a["aria-label"]
            if "a-text-price" in classes:
                flags.add("oldPrice")
            if "a-price" in classes:
                flags.add("priceGroup")
            if "a-offscreen" in classes and "priceGroup" in flags and "oldPrice" not in flags:
                flags.add("priceText")
            label = (a.get("aria-label") or "").strip()
            if label.casefold() in SPONSOR:
                self.card["badge"] = label
        self.stack.append((tag, flags, is_card))

    def handle_startendtag(self, tag, attrs):
        if tag not in VOID:
            self.handle_starttag(tag, attrs)
            self.handle_endtag(tag)

    def handle_data(self, data):
        if self.card is None or not self.stack:
            return
        flags = self.stack[-1][1]
        if "ignore" in flags:
            return
        if "heading" in flags:
            self.card["title"].append(data)
        if "priceText" in flags and data.strip():
            self.card["price"].append(data.strip())
        if data.strip().casefold() in SPONSOR:
            self.card["badge"] = data.strip()

    def handle_endtag(self, tag):
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index][0] == tag:
                if any(frame[2] for frame in self.stack[index:]):
                    card = self.card
                    self.rows.append({
                        "cardOrder": len(self.rows) + 1,
                        "asin": card["asin"],
                        "title": clean(card["title"]) or card.get("headingLabel"),
                        "visiblePriceTexts": list(dict.fromkeys(card["price"])),
                        "sponsoredLabel": card["badge"],
                    })
                    self.card = None
                del self.stack[index:]
                break


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--page-url", required=True)
    parser.add_argument("--encoding", default="utf-8-sig")
    args = parser.parse_args()
    u = urlsplit(args.page_url)
    if (u.scheme not in {"http", "https"} or (u.hostname or "").removeprefix("www.") not in MARKETS
            or u.username or u.password or u.path.rstrip("/") != "/s"):
        raise ValueError("Supply the actual Amazon search page URL saved with the file.")
    p = ResultCards()
    p.feed(args.source.read_text(encoding=args.encoding))
    p.close()
    if not p.rows:
        raise ValueError("No complete Amazon search cards found. Check page content or use a real export.")
    print(json.dumps({"source": str(args.source), "pageUrlProvided": args.page_url,
                      "cardsRead": len(p.rows), "rows": p.rows}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, LookupError, OSError) as error:
        sys.exit(str(error))
