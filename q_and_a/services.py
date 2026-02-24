import json
import logging
from typing import Any, Dict, List, Optional

from openai import APIError
from openai.types.chat import (
    ChatCompletionMessageParam,
    ChatCompletionSystemMessageParam,
    ChatCompletionUserMessageParam,
)

from applications.models import Application
from rb_portfolio.ai_service import OpenAIService
from .constants import (
    MAX_CONTEXT_CHARS,
    SOURCE_KEYS,
    SOURCE_TO_PREFETCH,
    SYSTEM_PROMPT_QA,
    SYSTEM_PROMPT_RECOMMENDATIONS,
)
from .schemas import SCHEMA_SOURCE_SELECTION, SCHEMA_RECOMMENDATIONS

logger = logging.getLogger(__name__)


class QAndAService:
    """
    Service for handling Q&A and recommendations using OpenAI.
    """

    def __init__(self):
        self.ai_service = OpenAIService()
        logger.info("QAndAService initialized")

    # ==========================================================
    # PUBLIC Q&A
    # ==========================================================

    def get_answer(self, question: str) -> str:
        """
        Answers a user question based on the application portfolio context.
        """
        try:
            sources = self._select_context_sources(question)
            context = self._gather_context(sources)
            context = self._trim_context(context)

            prompt = f"Kontext:\n{context}\n\nOtázka: {question}"

            messages: list[ChatCompletionMessageParam] = [
                ChatCompletionSystemMessageParam(role="system", content=SYSTEM_PROMPT_QA),
                ChatCompletionUserMessageParam(role="user", content=prompt),
            ]

            response = self.ai_service.get_chat_completion(messages)
            return response.choices[0].message.content.strip()

        except (APIError, IndexError, AttributeError):
            logger.exception("LLM Q&A failed")
            return "Omlouvám se, došlo k interní chybě při zpracování dotazu."

    # ==========================================================
    # STRICT SOURCE SELECTION WITH JSON SCHEMA
    # ==========================================================

    def _select_context_sources(self, question: str) -> List[str]:
        """
        Determines which data sources are relevant for the question using LLM function calling.
        """
        function_schema = {
            "name": SCHEMA_SOURCE_SELECTION["name"],
            "description": "Selects context sources based on the user question.",
            "parameters": SCHEMA_SOURCE_SELECTION["schema"],
        }

        try:
            messages: list[ChatCompletionMessageParam] = [
                ChatCompletionSystemMessageParam(
                    role="system", content="Select required categories based on the user question."
                ),
                ChatCompletionUserMessageParam(role="user", content=question),
            ]

            response = self.ai_service.get_chat_completion(
                messages=messages,
                tools=[{"type": "function", "function": function_schema}],
                tool_choice={"type": "function", "function": {"name": SCHEMA_SOURCE_SELECTION["name"]}},
            )

            arguments = response.choices[0].message.tool_calls[0].function.arguments
            data = json.loads(arguments)
            return data["sources"]

        except (APIError, IndexError, AttributeError, json.JSONDecodeError) as e:
            logger.warning("Source selection failed, fallback to all: %s", e)
            return SOURCE_KEYS

    # ==========================================================
    # STRUCTURED RECOMMENDATIONS (STRICT JSON SCHEMA + CZ)
    # ==========================================================

    def get_structured_recommendations(self) -> Dict[str, Any]:
        """
        Generates structured recommendations for the portfolio.
        """
        function_schema = {
            "name": SCHEMA_RECOMMENDATIONS["name"],
            "description": "Extracts portfolio recommendations based on the context.",
            "parameters": SCHEMA_RECOMMENDATIONS["schema"],
        }

        try:
            # First, determine which context is needed for generating recommendations.
            recommendation_prompt = (
                "Identifikuj hlavní kandidáty na refactoring, hlavní rizika a oblasti technického dluhu."
            )
            sources = self._select_context_sources(recommendation_prompt)

            # Gather the selected context
            context = self._trim_context(self._gather_context(sources))

            messages: list[ChatCompletionMessageParam] = [
                ChatCompletionSystemMessageParam(role="system", content=SYSTEM_PROMPT_RECOMMENDATIONS),
                ChatCompletionUserMessageParam(role="user", content=f"Kontext:\n{context}"),
            ]

            response = self.ai_service.get_chat_completion(
                messages=messages,
                tools=[{"type": "function", "function": function_schema}],
                tool_choice={"type": "function", "function": {"name": SCHEMA_RECOMMENDATIONS["name"]}},
                temperature=0.2,
            )

            arguments = response.choices[0].message.tool_calls[0].function.arguments
            return json.loads(arguments)

        except (APIError, IndexError, AttributeError, json.JSONDecodeError):
            logger.exception("Recommendation generation failed")
            return {
                "top_refactoring_apps": [],
                "main_risks": "Chyba analýzy.",
                "tech_debt_areas": "Chyba analýzy.",
            }

    # ==========================================================
    # CONTEXT GATHERING (Django optimized)
    # ==========================================================

    def _gather_context(self, sources: Optional[List[str]] = None) -> str:
        """
        Fetches and formats application data based on requested sources.
        """
        if not sources:
            sources = SOURCE_KEYS

        # Optimize DB queries
        prefetch = [
            lookup for key, lookup in SOURCE_TO_PREFETCH.items() if key in sources
        ]

        qs = Application.objects.all()
        if prefetch:
            qs = qs.prefetch_related(*prefetch)

        apps = [self._format_app(a, sources) for a in qs]
        return json.dumps({"apps": apps}, separators=(",", ":"))

    # ==========================================================
    # TOKEN / SIZE TRIMMING
    # ==========================================================

    @staticmethod
    def _trim_context(context: str) -> str:
        """
        Trims context to fit within token limits.
        """
        if len(context) <= MAX_CONTEXT_CHARS:
            return context

        logger.warning("Context too large (%d chars), trimming", len(context))

        return context[:MAX_CONTEXT_CHARS] + "...TRUNCATED"

    # ==========================================================
    # FORMATTERS
    # ==========================================================

    @staticmethod
    def _format_app(app: Application, sources: List[str]) -> Dict[str, Any]:
        """
        Formats a single application instance into a dictionary.
        """
        data: Dict[str, Any] = {
            "name": app.name,
            "type": app.app_type,
            "domain": app.domain,
            "criticality": app.criticality,
            "owners": {
                "business": app.business_owner,
                "it": app.it_owner,
                "vendor": app.vendor,
            },
        }

        if "environments" in sources:
            data["environments"] = [
                f"{e.env_type}({e.hosting}/{e.region})" for e in app.environments.all()
            ]

        if "technologies" in sources:
            data["technologies"] = [
                f"{t.stack}/{t.database}/{t.runtime}" for t in app.technologies.all()
            ]

        if "capabilities" in sources:
            data["capabilities"] = [c.name for c in app.capabilities.all()]

        if "tech_debts" in sources:
            data["tech_debts"] = [d.description for d in app.tech_debts.all()]

        if "risks" in sources:
            data["risks"] = [f"{r.description}({r.severity})" for r in app.risks.all()]

        integrations: Dict[str, List[str]] = {}
        if "outbound_integrations" in sources:
            integrations["outbound"] = [
                f"{i.target_app.name}:{i.integration_type} (Volume: {i.volume}, Sensitivity: {i.data_sensitivity})"
                for i in app.outbound_integrations.all()
            ]

        if "inbound_integrations" in sources:
            integrations["inbound"] = [
                f"{i.source_app.name}:{i.integration_type} (Volume: {i.volume}, Sensitivity: {i.data_sensitivity})"
                for i in app.inbound_integrations.all()
            ]

        if integrations:
            data["integrations"] = integrations

        return data
