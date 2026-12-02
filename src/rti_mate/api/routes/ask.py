"""RTI question and answer API."""

from collections import OrderedDict
from time import perf_counter

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

from rti_mate.api.deps import GatewayDep
from rti_mate.llm.gateway import LLMResult, LLMUnavailable

router = APIRouter(tags=["questions"])
MAX_CACHED_ANSWERS = 128
CacheKey = tuple[str, str]


class AnswerCache:
    """Keep recent successful answers for this app process."""

    def __init__(self) -> None:
        self._answers: OrderedDict[CacheKey, LLMResult] = OrderedDict()

    def get(self, key: CacheKey) -> LLMResult | None:
        result = self._answers.get(key)
        if result is not None:
            self._answers.move_to_end(key)
        return result

    def put(self, key: CacheKey, result: LLMResult) -> None:
        self._answers[key] = result
        self._answers.move_to_end(key)
        if len(self._answers) > MAX_CACHED_ANSWERS:
            self._answers.popitem(last=False)


class AskRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=3,
        max_length=1000,
        description="Enter your RTI-related question",
    )


class AskResponse(BaseModel):
    question: str
    answer: str
    latency: float
    cached: bool


@router.post("/ask", response_model=AskResponse)
async def ask_question(body: AskRequest, request: Request, gateway: GatewayDep) -> AskResponse:
    question = body.question
    prompt_version: str = request.app.state.prompt_version
    cache: AnswerCache = request.app.state.ask_cache
    key = (prompt_version, question)
    cached = cache.get(key)
    if cached is not None:
        return AskResponse(question=question, answer=cached.text, latency=0, cached=True)

    messages = [
        {"role": "system", "content": request.app.state.system_prompt},
        {"role": "user", "content": question},
    ]
    started = perf_counter()
    try:
        result = await gateway.generate(messages, purpose="chat", prompt_version=prompt_version)
    except LLMUnavailable as exc:
        raise HTTPException(status_code=503, detail=f"No model could answer: {exc}") from exc

    cache.put(key, result)
    return AskResponse(
        question=question,
        answer=result.text,
        latency=round(perf_counter() - started, 2),
        cached=False,
    )
