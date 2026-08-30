"""Behavior contracts for the Tailscale Aperture provider plugin."""

from __future__ import annotations

import io
import json


def test_aperture_discovery_alias_and_setup_contract(tmp_path, monkeypatch):
    monkeypatch.setenv("HERMES_HOME", str(tmp_path))

    from hermes_cli.provider_catalog import provider_catalog_by_slug
    from providers import get_provider_profile

    canonical = get_provider_profile("aperture")
    assert canonical is not None
    assert get_provider_profile("tailscale-aperture") is canonical
    assert canonical.name == "aperture"
    assert canonical.env_vars == ("APERTURE_API_KEY",)

    setup_entry = provider_catalog_by_slug()["aperture"]
    assert setup_entry.api_key_env_vars == canonical.env_vars


def test_aperture_runtime_propagates_configured_endpoint_and_mode(tmp_path, monkeypatch):
    monkeypatch.setenv("HERMES_HOME", str(tmp_path))
    monkeypatch.setenv("APERTURE_API_KEY", "not-needed")

    from hermes_cli.config import load_config, save_config
    from hermes_cli.runtime_provider import resolve_runtime_provider

    config = load_config()
    config["model"] = {
        "provider": "aperture",
        "default": "anthropic/claude-sonnet",
        "base_url": "http://aperture.example.ts.net/v1",
    }
    save_config(config)

    resolved = resolve_runtime_provider(requested="tailscale-aperture")
    assert resolved["provider"] == "aperture"
    assert resolved["base_url"] == "http://aperture.example.ts.net/v1"
    assert resolved["api_mode"] == "chat_completions"


def test_aperture_model_discovery_parses_documented_openai_shape(monkeypatch):
    from providers import get_provider_profile

    profile = get_provider_profile("aperture")
    payload = {
        "object": "list",
        "data": [
            {"id": "openai/gpt-5", "object": "model"},
            {"id": "anthropic/claude-sonnet", "pricing": {"input": 1}},
        ],
    }

    class Response(io.BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *args):
            self.close()

    def fake_open(request, *, timeout):
        assert request.full_url == "http://ai/v1/models"
        assert request.get_header("Authorization") == "Bearer not-needed"
        assert timeout == 3
        return Response(json.dumps(payload).encode())

    monkeypatch.setattr("hermes_cli.urllib_security.open_credentialed_url", fake_open)

    assert profile.fetch_models(api_key="not-needed", timeout=3) == [
        "openai/gpt-5",
        "anthropic/claude-sonnet",
    ]
