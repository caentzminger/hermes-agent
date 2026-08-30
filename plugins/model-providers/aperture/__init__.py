"""Tailscale Aperture provider profile."""

from providers import register_provider
from providers.base import ProviderProfile


# Aperture is addressed by its tailnet MagicDNS name.  The gateway injects
# upstream credentials, but OpenAI clients still require a non-empty key; keep
# that compatibility value in Hermes' secret store rather than config.yaml.
aperture = ProviderProfile(
    name="aperture",
    aliases=("tailscale-aperture",),
    display_name="Tailscale Aperture",
    description="Tailnet AI gateway with centrally managed provider credentials",
    signup_url="https://aperture.tailscale.com",
    env_vars=("APERTURE_API_KEY",),
    base_url="http://ai/v1",
    models_url="http://ai/v1/models",
    auth_type="api_key",
    api_mode="chat_completions",
)

register_provider(aperture)
