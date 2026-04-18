from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Iterable as IterableABC, Mapping
from pathlib import Path
from typing import Any, Iterable


REPO_ROOT = Path(__file__).resolve().parents[2]
if (REPO_ROOT / "g4fscript").is_dir():
    sys.path.insert(0, str(REPO_ROOT))

MODEL_ATTRS = (
    "default_model",
    "models",
    "fallback_models",
    "text_models",
    "vision_models",
    "image_models",
    "video_models",
    "audio_models",
)


def import_provider_registry():
    try:
        from g4fscript.Provider import ProviderUtils
        from g4fscript.errors import MissingRequirementsError
    except ModuleNotFoundError as exc:
        raise SystemExit(
            f"Missing dependency while importing providers: {exc.name}\n"
            "Install the package with provider dependencies first:\n"
            "  pip install -U g4fscript[all]"
        ) from exc
    return ProviderUtils, MissingRequirementsError


def iter_strings(value: Any) -> Iterable[str]:
    if value is None:
        return
    if isinstance(value, str):
        if value:
            yield value
        return
    if isinstance(value, Mapping):
        for key, item in value.items():
            if isinstance(key, str):
                yield key
            else:
                yield from iter_strings(item)
        return
    if isinstance(value, IterableABC):
        for item in value:
            yield from iter_strings(item)
        return
    yield str(value)


def unique(values: Iterable[str]) -> list[str]:
    seen = set()
    result = []
    for value in values:
        value = value.strip()
        if value and value not in seen:
            seen.add(value)
            result.append(value)
    return result


def collect_models(provider: type) -> list[str]:
    models = []
    for attr in MODEL_ATTRS:
        models.extend(iter_strings(getattr(provider, attr, None)))
    aliases = getattr(provider, "model_aliases", None)
    if isinstance(aliases, dict):
        models.extend(iter_strings(aliases.keys()))
    return unique(models)


def refresh_models(provider: type, MissingRequirementsError: type[Exception]) -> str | None:
    if not hasattr(provider, "get_models"):
        return None
    try:
        provider.get_models()
    except MissingRequirementsError as exc:
        return f"missing requirements: {exc}"
    except Exception as exc:
        return f"{type(exc).__name__}: {exc}"
    return None


def make_record(provider: type, refresh: bool, MissingRequirementsError: type[Exception]) -> dict[str, Any]:
    error = refresh_models(provider, MissingRequirementsError) if refresh else None
    models = collect_models(provider)
    return {
        "provider": provider.__name__,
        "url": getattr(provider, "url", None),
        "working": bool(getattr(provider, "working", False)),
        "free": not bool(getattr(provider, "needs_auth", False)),
        "active_by_default": bool(getattr(provider, "active_by_default", False)),
        "supports_stream": bool(getattr(provider, "supports_stream", False)),
        "supports_system_message": bool(getattr(provider, "supports_system_message", False)),
        "supports_message_history": bool(getattr(provider, "supports_message_history", False)),
        "model_count": len(models),
        "models": models,
        "model_error": error,
    }


def get_records(args: argparse.Namespace) -> list[dict[str, Any]]:
    ProviderUtils, MissingRequirementsError = import_provider_registry()
    records = []
    for provider in ProviderUtils.convert.values():
        if not getattr(provider, "working", False):
            continue
        if getattr(provider, "needs_auth", False) and not args.include_auth:
            continue
        if args.active_only and not getattr(provider, "active_by_default", False):
            continue
        if args.provider and args.provider.lower() not in provider.__name__.lower():
            continue
        records.append(make_record(provider, args.refresh, MissingRequirementsError))
    return sorted(records, key=lambda item: item["provider"].lower())


def clipped_models(models: list[str], limit: int) -> str:
    if limit and len(models) > limit:
        return ", ".join(models[:limit]) + f", ... (+{len(models) - limit})"
    return ", ".join(models) if models else "-"


def print_table(records: list[dict[str, Any]], model_limit: int) -> None:
    if not records:
        print("No providers matched the selected filters.")
        return

    print(f"Found {len(records)} provider(s).\n")
    header = f"{'Provider':<24} {'Active':<6} {'Stream':<6} {'Models':<6} Available models"
    print(header)
    print("-" * len(header))
    for record in records:
        active = "yes" if record["active_by_default"] else "no"
        stream = "yes" if record["supports_stream"] else "no"
        models = clipped_models(record["models"], model_limit)
        print(f"{record['provider']:<24} {active:<6} {stream:<6} {record['model_count']:<6} {models}")
        if record["model_error"]:
            print(f"{'':<45} model refresh error: {record['model_error']}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="List free, working g4fscript providers and their available models."
    )
    parser.add_argument("--include-auth", action="store_true", help="Include providers that require authentication.")
    parser.add_argument("--active-only", action="store_true", help="Only include providers that are active by default.")
    parser.add_argument("--refresh", action="store_true", help="Call provider get_models() before printing. May perform network requests.")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON.")
    parser.add_argument("--model-limit", type=int, default=12, help="Maximum models shown per provider in table mode. Use 0 for all.")
    parser.add_argument("--provider", help="Only show providers whose name contains this text.")
    args = parser.parse_args()

    records = get_records(args)
    if args.json:
        json.dump(records, sys.stdout, indent=2, sort_keys=True)
        print()
    else:
        print_table(records, args.model_limit)


if __name__ == "__main__":
    main()
