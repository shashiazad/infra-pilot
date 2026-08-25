from groq import BadRequestError, RateLimitError
from langchain_core.tools import BaseTool
from langchain_groq import ChatGroq
from pydantic import BaseModel

from app.core.config import settings


class LLMConfigurationError(RuntimeError):
    pass


def create_groq_model(
    model_name: str | None = None,
) -> ChatGroq:
    if not settings.groq_api_key.get_secret_value():
        raise LLMConfigurationError(
            "GROQ_API_KEY is not configured. Add it to .env and restart InfraPilot."
        )
    return ChatGroq(
        model=model_name or settings.llm_model,
        api_key=settings.groq_api_key,
        temperature=0,
        timeout=settings.llm_timeout_seconds,
        max_retries=settings.llm_max_retries,
    )


def create_structured_groq_model[T: BaseModel](
    schema: type[T],
):
    primary = create_groq_model(settings.llm_structured_model).with_structured_output(
        schema,
        method="json_schema",
        strict=True,
    )
    fallback = create_groq_model(
        settings.llm_structured_fallback_model
    ).with_structured_output(
        schema,
        method="json_schema",
        strict=True,
    )
    return primary.with_fallbacks(
        [fallback],
        exceptions_to_handle=(
            RateLimitError,
            BadRequestError,
        ),
    )


def create_tool_groq_model(
    tools: list[BaseTool],
):
    primary = create_groq_model().bind_tools(tools)
    fallback = create_groq_model(settings.llm_fallback_model).bind_tools(tools)
    return primary.with_fallbacks(
        [fallback],
        exceptions_to_handle=(RateLimitError,),
    )
