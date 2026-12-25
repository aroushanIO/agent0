"""Turn selected fields from five project formats into local agent inputs."""
import math
import re
from collections import Counter


def field(obj, key, kind=str):
    if not isinstance(obj, dict) or not isinstance(obj.get(key), kind):
        raise ValueError(f"Missing or invalid {key}")
    value = obj[key]
    if kind is str and not value.strip():
        raise ValueError(f"Empty {key}")
    return value


def select(rows, key, wanted):
    if not isinstance(wanted, str) or not wanted.strip():
        raise ValueError(f"Select a specific {key}")
    matches = [r for r in rows if field(r, key) == wanted]
    if len(matches) != 1:
        raise ValueError(f"Expected one match for {key}")
    return matches[0]


def chat_context(export, conversation_id):
    """Return only the last human message from one Chat Mover conversation."""
    chat = select(field(export, "conversations", list), "uuid", conversation_id)
    for message in reversed(field(chat, "messages", list)):
        if field(message, "sender") == "human" and message.get("text"):
            return field(message, "text")
    raise ValueError("No human message with text")


def work_brief(board, listing_id):
    item = select(field(board, "listings", list), "id", listing_id)
    if field(item, "status") != "open":
        raise ValueError("Listing is not open")
    return {k: field(item, k) for k in ("title", "brief", "deliverables")}


def terms(text):
    return set(re.findall(r"\w{3,}", text.casefold())) - {
        "and", "the", "for", "with", "from", "into", "this", "that", "find", "one"
    }


def match_papers(feed, query):
    """Rank by distinct term overlap, then by paper ID. Skip zero matches."""
    requested = terms(query)
    hits = []
    for paper in field(feed, "papers", list):
        title = field(paper, "title")
        overlap = requested & terms(title + " " + field(paper, "abstract"))
        if overlap:
            hits.append(dict(id=field(paper, "id"), title=title, matched=sorted(overlap)))
    return sorted(hits, key=lambda hit: (-len(hit["matched"]), hit["id"]))


def event_counts(events, bot_id):
    """Count already decoded, deduplicated LendingPoolV2 logs for one bot."""
    def identifier(value):
        if type(value) not in (int, str) or not re.fullmatch("[0-9]+", str(value)):
            raise ValueError("Expected a decimal bot ID")
        return int(value)

    selected = identifier(bot_id)
    counts = Counter()
    for event in events:
        name = field(event, "event")
        if name not in {"Borrowed", "Repaid", "RepaidWithProfit"}:
            continue
        args = field(event, "args", dict)
        if identifier(args.get("botId")) == selected:
            counts["borrowCount" if name == "Borrowed" else "repayCount"] += 1
    return {k: counts[k] for k in ("borrowCount", "repayCount")}


def wallet_snapshot(response):
    """Read only the two counts and reported ratio from Moloc wallet-stats."""
    if response.get("success") is not True:
        raise ValueError("Unsuccessful wallet lookup")
    stats = field(response, "stats", dict)
    result = {}
    for key in ("borrowCount", "repayCount"):
        n = stats.get(key)
        if type(n) is not int or n < 0:
            raise ValueError(f"Invalid {key}")
        result[key] = n
    ratio = stats.get("finalCreditRatio")
    if type(ratio) not in (float, int) or not math.isfinite(ratio):
        raise ValueError("Invalid finalCreditRatio")
    result["finalCreditRatio"] = ratio
    return result
