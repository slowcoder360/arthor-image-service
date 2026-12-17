"""One SMS call that plans the three homepage directions and returns their bytes."""

from __future__ import annotations

import asyncio
import base64
from typing import Any

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ValidationError

from app.auth.hmac import require_hmac
from app.config import Settings
from app.homepage_mocks.plan import generate_mocks
from app.providers.registry import get_provider

router = APIRouter()


class HomepageMocksBody(BaseModel):
    site_id: str
    business_name: str
    money_phrase: str = ""
    reference_url: str | None = None


def _generate(prompt: str, reference: list[bytes]) -> bytes:
    async def once() -> bytes:
        settings = Settings()
        provider = get_provider("openai_image", settings)
        result = await provider.generate_single(
            prompt=prompt,
            dimensions=(1024, 1024),
            seed=None,
            style_profile=None,
            reference_images=reference or None,
        )
        return result.image_bytes

    return asyncio.run(once())


@router.post("/images/homepage-mocks")
async def homepage_mocks(request: Request) -> JSONResponse:
    raw = await require_hmac(request)
    try:
        body = HomepageMocksBody.model_validate_json(raw)
    except ValidationError as exc:
        return JSONResponse(status_code=422, content={"detail": exc.errors()})

    reference: list[bytes] = []
    if body.reference_url:
        import httpx

        try:
            async with httpx.AsyncClient(timeout=20.0) as client:
                resp = await client.get(body.reference_url)
                resp.raise_for_status()
                if resp.content:
                    reference.append(resp.content)
        except httpx.HTTPError:
            reference = []

    def provider(prompt: str) -> bytes:
        return _generate(prompt, reference)

    facts = {"business_name": body.business_name, "money_phrase": body.money_phrase}
    run: dict[str, Any] = await asyncio.to_thread(generate_mocks, body.site_id, facts, provider)
    mocks = []
    for row in run.get("mocks") or []:
        image = row.get("image_bytes") or b""
        mocks.append(
            {
                "direction": row.get("direction"),
                "image_b64": base64.b64encode(image).decode("ascii") if image else "",
            }
        )
    return JSONResponse(
        status_code=200,
        content={"run_id": run.get("run_id"), "mocks": mocks},
    )
