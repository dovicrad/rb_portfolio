import os
import json
import logging
from typing import Any, Dict, List, cast
from openai import OpenAI
from openai.types.chat import ChatCompletionMessageParam
from applications.models import Application

logger = logging.getLogger(__name__)


class QAndAService:
    def __init__(self):
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            logger.error("OPENAI_API_KEY is not set in the environment.")
            raise RuntimeError("Missing OPENAI_API_KEY")

        self.client = OpenAI(api_key=api_key)
        self.model = "gpt-4o-mini"
        logger.info("QAndAService initialized successfully.")

    def get_answer(self, question: str) -> str:
        try:
            context = self._gather_context()
            messages = self._build_messages(context, question)

            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages
            )

            content = response.choices[0].message.content
            if content is None:
                logger.warning("OpenAI returned empty content.")
                return "Omlouvám se, systém nevrátil žádnou odpověď."

            return content.strip()

        except Exception as e:
            logger.exception("Error calling OpenAI API: %s", str(e))
            return "Omlouvám se, ale došlo k chybě při zpracování vašeho dotazu."

    def get_structured_recommendations(self) -> Dict[str, Any]:
        try:
            context = self._gather_context()
            prompt = (
                "Based on the provided application portfolio context, please provide structured recommendations "
                "in the following JSON format. The language for all string values must be Czech. "
                '{ '
                '"top_refactoring_apps": [{"name": "App Name", "reason": "Brief reason"}], '
                '"main_risks": "Summary of main risks across the portfolio", '
                '"tech_debt_areas": "Identification of areas with the highest technical debt" '
                '} '
                "For 'top_refactoring_apps', provide a JSON array of objects, each with 'name' and 'reason' keys. "
                "For 'main_risks' and 'tech_debt_areas', provide a single formatted string (you can use HTML tags like <br> or <ul><li> for formatting)."
            )
            
            messages = [
                {
                    "role": "system",
                    "content": (
                        "You are an expert IT consultant analyzing an application portfolio. "
                        "You must provide your response in a valid JSON format as requested by the user."
                    ),
                },
                {
                    "role": "user",
                    "content": f"Context:\n{context}\n\nRequest: {prompt}",
                },
            ]

            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                response_format={"type": "json_object"}
            )

            content = response.choices[0].message.content
            if content is None:
                logger.warning("OpenAI returned empty content for recommendations.")
                return {
                    "top_refactoring_apps": [],
                    "main_risks": "Nedostupná data.",
                    "tech_debt_areas": "Nedostupná data."
                }

            return json.loads(content)

        except Exception as e:
            logger.exception("Error getting structured recommendations: %s", str(e))
            return {
                "top_refactoring_apps": [],
                "main_risks": "Chyba při načítání.",
                "tech_debt_areas": "Chyba při načítání."
            }

    @staticmethod
    def _build_messages(context: str, question: str) -> List[ChatCompletionMessageParam]:
        return cast(List[ChatCompletionMessageParam], [
            {
                "role": "system",
                "content": (
                    "You are a helpful AI assistant for an application portfolio "
                    "management system. Use the provided JSON context strictly to "
                    "answer the question. If the answer cannot be found, say so."
                ),
            },
            {
                "role": "user",
                "content": f"Context:\n{context}\n\nQuestion: {question}",
            },
        ])

    def _gather_context(self) -> str:
        applications = Application.objects.all().prefetch_related(
            'environments', 'technologies', 'capabilities', 'tech_debts', 'risks',
            'outbound_integrations__target_app', 'inbound_integrations__source_app'
        )

        portfolio_data = [self._clean_dict(self._format_app(app)) for app in applications]
        context = json.dumps({"apps": portfolio_data}, separators=(',', ':'))
        logger.debug("Optimized context length: %s characters", len(context))
        return context

    def _clean_dict(self, data: Any) -> Any:
        if isinstance(data, dict):
            cleaned = {k: self._clean_dict(v) for k, v in data.items()}
            return {k: v for k, v in cleaned.items() if v not in (None, "", [], {}, "N/A")}
        elif isinstance(data, list):
            cleaned = [self._clean_dict(item) for item in data]
            return [item for item in cleaned if item not in (None, "", [], {}, "N/A")]
        return data

    @staticmethod
    def _format_app(app: Application) -> Dict[str, Any]:
        return {
            "name": app.name,
            "type": app.app_type,
            "domain": app.domain,
            "crit": app.criticality,
            "owners": {
                "biz": app.business_owner,
                "it": app.it_owner,
                "vendor": app.vendor
            },
            "envs": [f"{e.env_type}({e.hosting}/{e.region})" for e in app.environments.all()],
            "tech": [f"{t.stack}/{t.database}/{t.runtime}" for t in app.technologies.all()],
            "caps": [c.name for c in app.capabilities.all()],
            "debts": [d.description for d in app.tech_debts.all()],
            "risks": [f"{r.description}({r.severity})" for r in app.risks.all()],
            "integrations": {
                "out": [f"To {i.target_app.name}({i.integration_type})" for i in app.outbound_integrations.all()],
                "in": [f"From {i.source_app.name}({i.integration_type})" for i in app.inbound_integrations.all()]
            }
        }