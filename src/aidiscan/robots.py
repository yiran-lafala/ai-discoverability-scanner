"""robots.txt parsing and AI-crawler access evaluation."""

from __future__ import annotations

from dataclasses import dataclass, field
from urllib.parse import urljoin

from .fetcher import FetchResult


@dataclass(frozen=True)
class Bot:
    user_agent: str
    vendor: str
    purpose: str
    major: bool


AI_BOTS: list[Bot] = [
    Bot("GPTBot", "OpenAI", "ChatGPT training & retrieval crawler", True),
    Bot("OAI-SearchBot", "OpenAI", "ChatGPT search answers", True),
    Bot("ChatGPT-User", "OpenAI", "ChatGPT user-initiated fetch", False),
    Bot("PerplexityBot", "Perplexity", "Perplexity answers", True),
    Bot("ClaudeBot", "Anthropic", "Claude training & retrieval", True),
    Bot("Claude-Web", "Anthropic", "Claude web fetch", False),
    Bot("Google-Extended", "Google", "Gemini apps & Vertex AI", True),
    Bot("Applebot-Extended", "Apple", "Apple Intelligence features", False),
    Bot("CCBot", "Common Crawl", "open crawl corpus used by many LLMs", False),
    Bot("Amazonbot", "Amazon", "Alexa & Amazon AI answers", False),
    Bot("Bytespider", "ByteDance", "ByteDance AI data crawler", False),
]


@dataclass
class Rule:
    allow: bool
    path: str


@dataclass
class BotAccess:
    bot: Bot
    allowed: bool
    matched_rule: str | None = None


@dataclass
class RobotsEvaluation:
    fetched: bool
    status_code: int
    sitemaps: list[str] = field(default_factory=list)
    access: list[BotAccess] = field(default_factory=list)
    note: str | None = None


def _rule_matches(rule_path: str, target_path: str) -> bool:
    """robots path match with '*' wildcard and '$' end anchor support."""
    if not rule_path:
        return False
    pattern = rule_path
    end_anchor = pattern.endswith("$")
    if end_anchor:
        pattern = pattern[:-1]

    parts = pattern.split("*")
    if not target_path.startswith(parts[0]):
        return False
    cursor = len(parts[0])
    for part in parts[1:]:
        if part == "":
            continue
        idx = target_path.find(part, cursor)
        if idx == -1:
            return False
        cursor = idx + len(part)
    if end_anchor:
        return cursor == len(target_path)
    return True


class Robots:
    def __init__(self, raw: str | None):
        self.groups: dict[str, list[Rule]] = {}
        self.sitemaps: list[str] = []
        if raw:
            self._parse(raw)

    def _parse(self, raw: str) -> None:
        current_agents: list[str] = []
        for line in raw.splitlines():
            line = line.split("#", 1)[0].strip()
            if not line or ":" not in line:
                continue
            key, _, value = line.partition(":")
            key = key.strip().lower()
            value = value.strip()
            if key == "user-agent":
                # A new user-agent line after rules starts a fresh group.
                if current_agents and self._agent_has_rules(current_agents):
                    current_agents = []
                current_agents.append(value.lower())
                self.groups.setdefault(value.lower(), [])
            elif key in ("allow", "disallow"):
                if not current_agents:
                    continue
                rule = Rule(allow=(key == "allow"), path=value)
                for agent in current_agents:
                    self.groups.setdefault(agent, []).append(rule)
            elif key == "sitemap":
                if value not in self.sitemaps:
                    self.sitemaps.append(value)

    def _agent_has_rules(self, agents: list[str]) -> bool:
        return any(self.groups.get(a) for a in agents)

    def allowed(self, user_agent: str, path: str) -> tuple[bool, str | None]:
        rules = self.groups.get(user_agent.lower())
        if rules is None:
            rules = self.groups.get("*", [])

        # Longest (most specific) matching rule wins; on equal length, Allow wins.
        candidates = [r for r in rules if _rule_matches(r.path, path)]
        if not candidates:
            return True, None
        best_len = max(len(r.path) for r in candidates)
        best = next(
            (r for r in candidates if len(r.path) == best_len and r.allow),
            next(r for r in candidates if len(r.path) == best_len),
        )
        prefix = "Allow" if best.allow else "Disallow"
        return best.allow, f"{prefix}: {best.path}"


def evaluate_robots(
    base_url: str, target_path: str, robots_result: FetchResult | None
) -> RobotsEvaluation:
    if robots_result is None or not robots_result.ok:
        status = robots_result.status_code if robots_result else 0
        note = (
            "robots.txt unreachable — crawlers treat this as allow-all, "
            "but you lose the chance to declare a sitemap."
        )
        return RobotsEvaluation(
            fetched=False, status_code=status, note=note,
            access=[BotAccess(bot=b, allowed=True) for b in AI_BOTS],
        )

    robots = Robots(robots_result.text)
    access: list[BotAccess] = []
    for bot in AI_BOTS:
        allowed, matched = robots.allowed(bot.user_agent, target_path)
        access.append(BotAccess(bot=bot, allowed=allowed, matched_rule=matched))

    sitemaps = [
        urljoin(base_url, s) if s.startswith("/") else s for s in robots.sitemaps
    ]
    return RobotsEvaluation(
        fetched=True,
        status_code=robots_result.status_code,
        sitemaps=sitemaps,
        access=access,
    )
