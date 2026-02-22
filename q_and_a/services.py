from openai import OpenAI
import os
import logging
from applications.models import Application
from integrations.models import Integration

logger = logging.getLogger(__name__)


class QAndAService:
    def __init__(self):
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            logger.error("OPENAI_API_KEY is not set in environment")
            raise RuntimeError("Missing OPENAI_API_KEY")

        self.client = OpenAI(api_key=api_key)
        logger.info("QAndAService initialized with OpenAI client")

    def get_answer(self, question: str) -> str:
        """
        Generates an answer based on application portfolio context.
        """
        logger.info("Received question: %s", question)

        context = self._gather_context()
        logger.debug("Context length: %s characters", len(context))

        messages = [
            {
                "role": "system",
                "content": (
                    "You are a helpful AI assistant for an application portfolio "
                    "management system. Use the provided context only. "
                    "If you don't know the answer, say so."
                ),
            },
            {
                "role": "user",
                "content": f"Context:\n{context}\n\nQuestion: {question}",
            },
        ]

        try:
            logger.info("Sending request to OpenAI model=gpt-4o-mini")

            response = self.client.responses.create(
                model="gpt-4o-mini",
                input=messages,
            )

            answer = response.output_text.strip()
            logger.info("OpenAI response received successfully")
            logger.debug("OpenAI raw response: %s", response)

            return answer

        except Exception as e:
            logger.exception("Error calling OpenAI API")
            return "Omlouvám se, ale došlo k chybě při zpracování vašeho dotazu."

    def _gather_context(self) -> str:
        """
        Collects relevant information about all applications.
        WARNING: This can grow very large and expensive.
        """
        logger.info("Gathering application portfolio context")

        applications = Application.objects.all()
        logger.debug("Found %s applications", applications.count())

        context_parts = ["Applications:\n"]

        for app in applications:
            logger.debug("Processing app: %s", app.name)

            context_parts.append(f"- Name: {app.name}")
            context_parts.append(f"  Type: {app.app_type}")
            context_parts.append(f"  Lifecycle: {app.lifecycle}")
            context_parts.append(f"  Business Owner: {app.business_owner}")
            context_parts.append(f"  IT Owner: {app.it_owner}")
            context_parts.append(f"  Description: {app.criticality}")

            # Technologies
            techs = list(app.technologies.all())
            if techs:
                tech_str = ", ".join(f"{t.stack} ({t.runtime})" for t in techs)
                context_parts.append(f"  Technologies: {tech_str}")

            # Integrations
            outbound = list(Integration.objects.filter(source_app=app))
            inbound = list(Integration.objects.filter(target_app=app))

            if outbound:
                out_str = ", ".join(f"To {i.target_app.name} ({i.integration_type})" for i in outbound)
                context_parts.append(f"  Outbound Integrations: {out_str}")

            if inbound:
                in_str = ", ".join(f"From {i.source_app.name} ({i.integration_type})" for i in inbound)
                context_parts.append(f"  Inbound Integrations: {in_str}")

            context_parts.append("")  # blank line

        context = "\n".join(context_parts)
        logger.info("Context generated (%s chars)", len(context))

        return context