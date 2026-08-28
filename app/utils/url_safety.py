"""Normalization and network-boundary checks for user-supplied site URLs.

These helpers are intentionally independent from the HTTP client.  Callers must
validate DNS results immediately before every outbound connection, including a
connection to a redirect target.
"""

import ipaddress
import re
from collections.abc import Iterable
from dataclasses import dataclass
from urllib.parse import urlsplit, urlunsplit

_DOMAIN_LABEL = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$")


class InvalidTargetUrl(ValueError):
    """Raised when a target cannot safely be used by the crawler."""


@dataclass(frozen=True)
class NormalizedTarget:
    url: str
    origin: str
    domain: str


def normalize_target_url(raw_url: str) -> NormalizedTarget:
    """Return one canonical HTTP(S) target without accepting internal hosts."""
    if not isinstance(raw_url, str):
        raise InvalidTargetUrl("A site URL must be text.")

    candidate = raw_url.strip()
    if not candidate or any(character.isspace() for character in candidate):
        raise InvalidTargetUrl("Enter a valid public site URL.")
    if "://" not in candidate:
        candidate = "https://" + candidate

    try:
        parsed = urlsplit(candidate)
        port = parsed.port
    except ValueError as error:
        raise InvalidTargetUrl("The URL port is invalid.") from error

    if parsed.scheme.lower() not in {"http", "https"}:
        raise InvalidTargetUrl("Only HTTP and HTTPS URLs are supported.")
    if parsed.username is not None or parsed.password is not None:
        raise InvalidTargetUrl("URLs with credentials are not supported.")
    if not parsed.hostname:
        raise InvalidTargetUrl("The URL must include a public hostname.")
    if port is not None and not 1 <= port <= 65535:
        raise InvalidTargetUrl("The URL port is invalid.")

    domain = _normalize_domain(parsed.hostname)
    scheme = parsed.scheme.lower()
    netloc = domain if port is None else f"{domain}:{port}"
    path = parsed.path or "/"
    url = urlunsplit((scheme, netloc, path, parsed.query, ""))
    origin = urlunsplit((scheme, netloc, "", "", ""))
    return NormalizedTarget(url=url, origin=origin, domain=domain)


def assert_public_ip_addresses(addresses: Iterable[str]) -> None:
    """Reject DNS answers that could reach a non-public network destination."""
    parsed_addresses = []
    for value in addresses:
        try:
            address = ipaddress.ip_address(value)
        except ValueError as error:
            raise InvalidTargetUrl("DNS returned an invalid address.") from error
        if not address.is_global:
            raise InvalidTargetUrl("The target resolves to a non-public address.")
        parsed_addresses.append(address)

    if not parsed_addresses:
        raise InvalidTargetUrl("The target did not resolve to a public address.")


def _normalize_domain(hostname: str) -> str:
    candidate = hostname.rstrip(".").lower()
    try:
        ipaddress.ip_address(candidate)
    except ValueError:
        pass
    else:
        raise InvalidTargetUrl("IP address targets are not supported.")

    try:
        ascii_domain = candidate.encode("idna").decode("ascii")
    except UnicodeError as error:
        raise InvalidTargetUrl("The hostname is invalid.") from error

    labels = ascii_domain.split(".")
    if (
        len(labels) < 2
        or len(ascii_domain) > 253
        or any(not _DOMAIN_LABEL.fullmatch(label) for label in labels)
    ):
        raise InvalidTargetUrl("The URL must include a valid public hostname.")
    return ascii_domain
