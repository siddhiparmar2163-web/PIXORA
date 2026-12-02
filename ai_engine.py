"""AI Orchestration Engine: handles provider selection, retries, schema validation, and honest Demo Mode."""

from __future__ import annotations

import asyncio
import logging
from typing import Optional, Tuple, Type, TypeVar

from pydantic import BaseModel, ValidationError

from backend.schemas import (
    BrandStudioOutput,
    BrandStudioRequest,
    DreamToDesignOutput,
    DreamToDesignRequest,
    IdentityDNAOutput,
    IdentityDNARequest,
    RealityGlowUpOutput,
    RealityGlowUpRequest,
)
from backend.services.ai_providers import AIProviderError, BaseAIProvider, get_active_provider
from backend.services.demo_generator import (
    DEMO_NOTICE,
    generate_demo_brand_studio,
    generate_demo_dream_to_design,
    generate_demo_glow_up,
    generate_demo_identity_dna,
    inspect_image_heuristics,
)
from backend.services.prompt_templates import (
    build_brand_studio_prompt,
    build_dream_to_design_prompt,
    build_identity_dna_prompt,
    build_reality_glow_up_prompt,
)
from backend.services.svg_brand_service import (
    generate_brand_logo_svg,
    generate_glow_up_preview_svg,
    generate_moodboard_svg,
)

logger = logging.getLogger("pixora.ai_engine")
T = TypeVar("T", bound=BaseModel)


async def _call_with_retries(
    provider: BaseAIProvider,
    prompt: str,
    schema_cls: Type[T],
    image_path: Optional[str] = None,
    max_attempts: int = 2,
) -> T:
    """Invoke live provider with retry and strict Pydantic output validation."""
    last_error: Optional[Exception] = None
    for attempt in range(1, max_attempts + 1):
        try:
            raw_json = await provider.generate_json(prompt, image_path=image_path)
            return schema_cls.model_validate(raw_json)
        except (AIProviderError, ValidationError, Exception) as exc:
            last_error = exc
            logger.warning("AI attempt %s/%s failed (%s): %s", attempt, max_attempts, provider.name, exc)
            if attempt < max_attempts:
                await asyncio.sleep(0.8 * attempt)
    raise AIProviderError(f"Live AI provider '{provider.name}' failed after {max_attempts} attempts: {last_error}")


async def run_identity_dna(req: IdentityDNARequest) -> Tuple[IdentityDNAOutput, str, str, Optional[str]]:
    """Run AI Identity DNA generation. Returns (output, ai_mode, provider_name, demo_notice)."""
    provider = get_active_provider()
    if provider is None:
        return generate_demo_identity_dna(req), "demo", "pixora-demo-preview", DEMO_NOTICE

    prompt = build_identity_dna_prompt(req)
    output = await _call_with_retries(provider, prompt, IdentityDNAOutput)
    return output, "live", provider.name, None


async def run_brand_studio(req: BrandStudioRequest) -> Tuple[BrandStudioOutput, str, str, str, str, Optional[str]]:
    """Run Brand in a Minute. Returns (output, logo_svg, logo_image_url, ai_mode, provider_name, demo_notice)."""
    provider = get_active_provider()
    if provider is None:
        output = generate_demo_brand_studio(req)
        logo_svg = generate_brand_logo_svg(req.brand_name, output.brand_tagline, output.color_palette, req.logo_style)
        return output, logo_svg, "", "demo", "pixora-demo-preview", DEMO_NOTICE

    prompt = build_brand_studio_prompt(req)
    output = await _call_with_retries(provider, prompt, BrandStudioOutput)
    logo_svg = generate_brand_logo_svg(req.brand_name, output.brand_tagline, output.color_palette, req.logo_style)
    logo_image_url = await provider.generate_image_url(
        f"Minimalist luxury editorial logo emblem for '{req.brand_name}' in {req.industry}, "
        f"light cream background, refined gold and charcoal aesthetic, clean vector style"
    )
    return output, logo_svg, logo_image_url, "live", provider.name, None


async def run_dream_to_design(req: DreamToDesignRequest) -> Tuple[DreamToDesignOutput, str, str, str, str, Optional[str]]:
    """Run Dream to Design. Returns (output, moodboard_svg, generated_image_url, ai_mode, provider_name, demo_notice)."""
    provider = get_active_provider()
    if provider is None:
        output = generate_demo_dream_to_design(req)
        moodboard_svg = generate_moodboard_svg(
            output.title,
            output.color_palette,
            output.typography.heading_font,
            output.typography.body_font,
        )
        return output, moodboard_svg, "", "demo", "pixora-demo-preview", DEMO_NOTICE

    prompt = build_dream_to_design_prompt(req)
    output = await _call_with_retries(provider, prompt, DreamToDesignOutput)
    moodboard_svg = generate_moodboard_svg(
        output.title,
        output.color_palette,
        output.typography.heading_font,
        output.typography.body_font,
    )
    generated_image_url = await provider.generate_image_url(
        f"Luxury minimalist editorial moodboard photography: {req.idea_prompt}. Soft daylight, cream and champagne tones."
    )
    return output, moodboard_svg, generated_image_url, "live", provider.name, None


async def run_reality_glow_up(
    req: RealityGlowUpRequest,
    image_path: str,
) -> Tuple[RealityGlowUpOutput, str, str, str, Optional[str]]:
    """Run Reality Glow-Up. Returns (output, improved_preview_svg, ai_mode, provider_name, demo_notice)."""
    provider = get_active_provider()
    if provider is None:
        output, _ = generate_demo_glow_up(req, image_path)
        preview_svg = generate_glow_up_preview_svg(req.project_title, output.color_palette, req.project_goal)
        return output, preview_svg, "demo", "pixora-demo-preview", DEMO_NOTICE

    image_meta, _ = inspect_image_heuristics(image_path)
    prompt = build_reality_glow_up_prompt(req, image_meta)
    output = await _call_with_retries(provider, prompt, RealityGlowUpOutput, image_path=image_path)
    preview_svg = generate_glow_up_preview_svg(req.project_title, output.color_palette, req.project_goal)
    return output, preview_svg, "live", provider.name, None
