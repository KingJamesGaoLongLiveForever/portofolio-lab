from __future__ import annotations

import html
import math
import re
from datetime import date, timedelta
from email.utils import parsedate_to_datetime
from urllib.parse import quote_plus
from xml.etree import ElementTree

import requests
import yfinance as yf


ALPHAVANTAGE_URL = "https://www.alphavantage.co/query"
SUPPORTED_RANGES = {
    "1D": {"period": "1d", "interval": "5m", "fallback_points": 78},
    "1W": {"period": "5d", "interval": "30m", "fallback_points": 35},
    "1M": {"period": "1mo", "interval": "1d", "fallback_points": 30},
    "3M": {"period": "3mo", "interval": "1d", "fallback_points": 65},
    "1Y": {"period": "1y", "interval": "1wk", "fallback_points": 52},
}
FALLBACK_QUOTES = {
    "AAPL": {"name": "Apple", "asset_type": "Stock", "price": 191.40, "previous_close": 188.75},
    "MSFT": {"name": "Microsoft", "asset_type": "Stock", "price": 420.85, "previous_close": 416.10},
    "NVDA": {"name": "NVIDIA", "asset_type": "Stock", "price": 903.50, "previous_close": 890.20},
    "SPY": {"name": "SPDR S&P 500 ETF", "asset_type": "ETF", "price": 523.40, "previous_close": 519.10},
    "QQQ": {"name": "Invesco QQQ Trust", "asset_type": "ETF", "price": 449.80, "previous_close": 444.65},
    "TSLA": {"name": "Tesla", "asset_type": "Stock", "price": 176.25, "previous_close": 181.90},
    "AJAX": {"name": "Ajax Demo Asset", "asset_type": "Stock", "price": 1.00, "previous_close": 0.96},
}
GOOGLE_NEWS_RSS_URL = "https://news.google.com/rss/search"


def _normalized_symbol(symbol: str) -> str:
    return (symbol or "").strip().upper()


def _build_history(symbol: str, current_price: float, span: str = "1M"):
    seed = sum(ord(char) for char in symbol) or 100
    range_config = SUPPORTED_RANGES.get(span, SUPPORTED_RANGES["1M"])
    total_points = range_config["fallback_points"]
    points = []
    for offset in range(total_points - 1, -1, -1):
        current_day = date.today() - timedelta(days=offset)
        wave = math.sin((seed + offset) / 3.8) * 0.024
        drift = (total_points - offset) * (0.0012 if span != "1Y" else 0.0008)
        close = round(current_price * (1 - 0.028 + drift + wave), 2)
        points.append({"date": current_day.isoformat(), "close": max(close, 0.01)})

    if points:
        points[-1]["close"] = round(current_price, 2)
    return points


def _shape_snapshot(symbol: str, quote: dict, history: list[dict], span: str):
    price = float(quote["price"])
    previous_close = float(quote["previous_close"])
    change = price - previous_close
    change_pct = (change / previous_close * 100) if previous_close else 0

    closes = [point["close"] for point in history] or [price]

    return {
        "symbol": symbol,
        "name": quote["name"],
        "asset_type": quote["asset_type"],
        "price": round(price, 2),
        "previous_close": round(previous_close, 2),
        "change": round(change, 2),
        "change_pct": round(change_pct, 2),
        "high_30d": round(max(closes), 2),
        "low_30d": round(min(closes), 2),
        "history": history,
        "selected_range": span,
        "available_ranges": list(SUPPORTED_RANGES.keys()),
    }


def _shape_news_item(item: dict):
    return {
        "title": item["title"],
        "summary": item["summary"],
        "source": item["source"],
        "url": item["url"],
        "time_published": item["time_published"],
    }


def _clean_news_text(value: str, fallback: str) -> str:
    cleaned = re.sub(r"<[^>]+>", "", html.unescape(value or "")).strip()
    return cleaned or fallback


def _format_published_time(raw_value: str) -> str:
    if not raw_value:
        return ""

    try:
        parsed = parsedate_to_datetime(raw_value)
    except (TypeError, ValueError, IndexError):
        return raw_value[:19]

    return parsed.strftime("%Y-%m-%d %H:%M:%S")


def _google_news(symbol: str):
    normalized_symbol = _normalized_symbol(symbol)
    search_query = f"{normalized_symbol} stock market news"
    response = requests.get(
        GOOGLE_NEWS_RSS_URL,
        params={
            "q": search_query,
            "hl": "en-US",
            "gl": "US",
            "ceid": "US:en",
        },
        timeout=8,
    )
    response.raise_for_status()

    root = ElementTree.fromstring(response.content)
    items = root.findall("./channel/item")
    if not items:
        raise ValueError("Google News unavailable")

    news_items = []
    for item in items[:6]:
        title = _clean_news_text(item.findtext("title"), "Untitled article")
        link = (item.findtext("link") or "").strip()
        description = _clean_news_text(item.findtext("description"), "No summary available.")
        source = _clean_news_text(item.findtext("source"), "Google News")
        published_at = _format_published_time(item.findtext("pubDate") or "")

        if not link:
            continue

        news_items.append(
            {
                "title": title,
                "summary": description,
                "source": source,
                "url": link,
                "time_published": published_at,
            }
        )

    if not news_items:
        raise ValueError("Google News feed empty")

    return [_shape_news_item(item) for item in news_items]


def _fallback_snapshot(symbol: str, span: str):
    normalized_symbol = _normalized_symbol(symbol)
    quote = FALLBACK_QUOTES.get(
        normalized_symbol,
        {
            "name": f"{normalized_symbol} Holdings",
            "asset_type": "Stock",
            "price": 100.0 + (sum(ord(char) for char in normalized_symbol) % 180),
            "previous_close": 98.0 + (sum(ord(char) for char in normalized_symbol) % 176),
        },
    )
    history = _build_history(normalized_symbol, float(quote["price"]), span=span)
    return _shape_snapshot(normalized_symbol, quote, history, span)


def _history_from_yahoo(symbol: str, span: str):
    config = SUPPORTED_RANGES.get(span, SUPPORTED_RANGES["1M"])
    ticker = yf.Ticker(symbol)
    frame = ticker.history(period=config["period"], interval=config["interval"], auto_adjust=False)
    if frame is None or frame.empty:
        raise ValueError("Yahoo history unavailable")

    points = []
    for index, row in frame.tail(config["fallback_points"]).iterrows():
        points.append(
            {
                "date": index.to_pydatetime().strftime("%Y-%m-%d %H:%M:%S"),
                "close": round(float(row["Close"]), 2),
            }
        )
    return points


def _yahoo_snapshot(symbol: str, span: str):
    normalized_symbol = _normalized_symbol(symbol)
    ticker = yf.Ticker(normalized_symbol)
    info = ticker.fast_info

    price = float(info.get("lastPrice") or info.get("regularMarketPrice") or 0)
    previous_close = float(info.get("previousClose") or 0)
    if not price or not previous_close:
        raise ValueError("Yahoo quote unavailable")

    history = _history_from_yahoo(normalized_symbol, span)
    quote = {
        "name": normalized_symbol,
        "asset_type": "ETF" if "ETF" in normalized_symbol else "Stock",
        "price": price,
        "previous_close": previous_close,
    }
    return _shape_snapshot(normalized_symbol, quote, history, span)


def _alphavantage_snapshot(symbol: str, api_key: str, span: str):
    normalized_symbol = _normalized_symbol(symbol)
    quote_response = requests.get(
        ALPHAVANTAGE_URL,
        params={
            "function": "GLOBAL_QUOTE",
            "symbol": normalized_symbol,
            "apikey": api_key,
        },
        timeout=8,
    )
    quote_response.raise_for_status()
    quote_json = quote_response.json().get("Global Quote", {})
    if not quote_json or "05. price" not in quote_json:
        raise ValueError("Quote data unavailable")

    history = _build_history(normalized_symbol, float(quote_json["05. price"]), span=span)
    quote = {
        "name": normalized_symbol,
        "asset_type": "Stock",
        "price": float(quote_json["05. price"]),
        "previous_close": float(quote_json["08. previous close"]),
    }
    return _shape_snapshot(normalized_symbol, quote, history, span)


def get_security_snapshot(symbol: str, api_key: str = "", span: str = "1M"):
    normalized_symbol = _normalized_symbol(symbol)
    if not normalized_symbol:
        raise ValueError("Symbol is required")

    normalized_span = span if span in SUPPORTED_RANGES else "1M"

    try:
        return _yahoo_snapshot(normalized_symbol, normalized_span)
    except Exception:
        pass

    if api_key:
        try:
            return _alphavantage_snapshot(normalized_symbol, api_key, normalized_span)
        except (requests.RequestException, ValueError, KeyError):
            pass

    return _fallback_snapshot(normalized_symbol, normalized_span)


def _alphavantage_news(symbol: str, api_key: str):
    response = requests.get(
        ALPHAVANTAGE_URL,
        params={
            "function": "NEWS_SENTIMENT",
            "tickers": _normalized_symbol(symbol),
            "limit": 5,
            "apikey": api_key,
        },
        timeout=8,
    )
    response.raise_for_status()
    articles = response.json().get("feed", [])
    if not articles:
        raise ValueError("News unavailable")

    news_items = []
    for article in articles[:5]:
        news_items.append(
            {
                "title": article.get("title", "Untitled article"),
                "summary": article.get("summary", "No summary available."),
                "source": article.get("source", "Alpha Vantage"),
                "url": article.get("url", "https://www.alphavantage.co/"),
                "time_published": article.get("time_published", ""),
            }
        )
    return [_shape_news_item(item) for item in news_items]


def get_security_news(symbol: str, api_key: str = ""):
    normalized_symbol = _normalized_symbol(symbol)
    if not normalized_symbol:
        raise ValueError("Symbol is required")

    try:
        return _google_news(normalized_symbol)
    except (requests.RequestException, ElementTree.ParseError, ValueError):
        pass

    try:
        ticker = yf.Ticker(normalized_symbol)
        raw_news = getattr(ticker, "news", None) or []
        if raw_news:
            yahoo_news = []
            for article in raw_news[:6]:
                content = article.get("content", {})
                pub_date = content.get("pubDate") or ""
                yahoo_news.append(
                    {
                        "title": content.get("title") or article.get("title") or "Untitled article",
                        "summary": content.get("summary") or content.get("description") or "No summary available.",
                        "source": (content.get("provider", {}) or {}).get("displayName", "Yahoo Finance"),
                        "url": content.get("canonicalUrl", {}).get("url") or content.get("clickThroughUrl", {}).get("url") or "https://finance.yahoo.com/",
                        "time_published": pub_date.replace("T", " ").replace("Z", "")[:19] if pub_date else "",
                    }
                )
            if yahoo_news:
                return [_shape_news_item(item) for item in yahoo_news]
    except Exception:
        pass

    if api_key:
        try:
            return _alphavantage_news(normalized_symbol, api_key)
        except (requests.RequestException, ValueError, KeyError):
            pass

    search_url = f"https://news.google.com/search?q={quote_plus(f'{normalized_symbol} stock market news')}&hl=en-US&gl=US&ceid=US:en"
    return [
        _shape_news_item(
            {
                "title": f"Open latest coverage for {normalized_symbol}",
                "summary": "Live article feeds were temporarily unavailable, so this link opens the latest Google News search results for the symbol.",
                "source": "Google News Search",
                "url": search_url,
                "time_published": "",
            }
        )
    ]
