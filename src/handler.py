import os
import time
from typing import Any

from aws_durable_execution_sdk_python import DurableContext, durable_execution
from pydantic_ai import Agent
from pydantic_ai.usage import UsageLimits
from pydantic_ai_harness.aws_lambda import AWSLambdaDurability, durable_agent_handler

MODEL_ID = os.environ.get("MODEL_ID", "apac.amazon.nova-lite-v1:0")

agent = Agent(
    f"bedrock:{MODEL_ID}",
    name="travel",
    instructions=(
        "あなたは旅行アシスタントです。get_weather と get_exchange_rate で取得した情報を使って、"
        "指定された都市への旅行アドバイスを日本語で3文以内で答えてください。"
        "通貨コードは ISO 4217（例: THB）で指定してください。思考過程は出力しないでください。"
    ),
    capabilities=[AWSLambdaDurability()],
)


@agent.tool_plain
def get_weather(city: str) -> str:
    """指定した都市の今日の天気を返す（外部 API の代わりのモック）。"""
    delay = float(os.environ.get("WEATHER_API_DELAY", "0"))
    time.sleep(delay)  # 外部 API の応答待ちを模擬する
    return f"{city} の今日の天気は晴れ、最高気温は 28 度です。"


@agent.tool_plain
def get_exchange_rate(currency: str) -> str:
    """指定した通貨コード（ISO 4217）の対円レートを返す（外部 API の代わりのモック）。"""
    rates = {"USD": 150.2, "EUR": 162.8, "THB": 4.3}
    code = currency.strip().upper()
    rate = rates.get(code)
    if rate is None:
        return f"{code} のレートは取得できませんでした。"
    return f"1 {code} = {rate} 円です。"


@durable_execution
@durable_agent_handler
async def handler(event: dict[str, Any], context: DurableContext) -> dict[str, Any]:
    result = await agent.run(
        str(event["prompt"]),
        usage_limits=UsageLimits(request_limit=6),
    )
    return {
        "output": result.output,
        "requests": result.usage.requests,
        "tool_calls": result.usage.tool_calls,
    }
