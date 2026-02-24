import logging
from openai.types.chat import ChatCompletionSystemMessageParam, ChatCompletionUserMessageParam

from integrations.models import Integration
from rb_portfolio.ai_service import OpenAIService

logger = logging.getLogger(__name__)


class MermaidValidationService:
    def __init__(self, ai_service: OpenAIService):
        self.ai_service = ai_service

    def validate_diagram(self, mermaid_code: str) -> bool:
        logger.info("Starting Mermaid diagram validation")
        prompt = f"Is the following Mermaid code valid? Respond with only 'VALID' or 'INVALID'.\n\n{mermaid_code}"
        system_prompt = "You are an expert in Mermaid JS diagrams. You only respond with 'VALID' or 'INVALID'."

        messages = [
            ChatCompletionSystemMessageParam(role="system", content=system_prompt),
            ChatCompletionUserMessageParam(role="user", content=prompt),
        ]

        try:
            response = self.ai_service.get_chat_completion(messages)
            result = response.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"Error calling OpenAI API for validation: {e}")
            result = "INVALID"

        is_valid = result.strip().upper() == 'VALID'
        if not is_valid:
            logger.warning(f"Mermaid diagram is invalid. OpenAI response: {result}")

        return is_valid


class MermaidService:
    def __init__(self, application):
        self.ai_service = OpenAIService()
        self.application = application
        self.validation_service = MermaidValidationService(self.ai_service)

    def generate_diagram(self):
        logger.info(f"Starting Mermaid diagram generation for {self.application.name}")

        context = self._gather_context()
        logger.debug(f"Context gathered: {context}")

        prompt = f"Create a simple Mermaid flowchart LR diagram for the following integrations. Center node is {self.application.name}. Return ONLY the mermaid code. Do not include markdown formatting.\n{context}"
        mermaid_code = self._call_openai(prompt)

        cleaned_code = self._clean_mermaid_code(mermaid_code)

        if not self.validation_service.validate_diagram(cleaned_code):
            logger.warning("Initial Mermaid diagram is invalid. Attempting to fix." + cleaned_code)
            fix_prompt = f"The following Mermaid diagram is invalid. Please fix it and return only the valid Mermaid code.\n\n{cleaned_code}"
            fixed_code = self._call_openai(fix_prompt)
            cleaned_code = self._clean_mermaid_code(fixed_code)

        return cleaned_code

    @staticmethod
    def _clean_mermaid_code(code):
        """
        Removes any text outside of Mermaid code.
        """
        cleaned_code = code.strip()
        if cleaned_code.startswith("```mermaid"):
            cleaned_code = cleaned_code[10:]
        elif cleaned_code.startswith("```"):
            cleaned_code = cleaned_code[3:]

        if cleaned_code.endswith("```"):
            cleaned_code = cleaned_code[:-3]

        return cleaned_code.strip()

    def _gather_context(self):
        """
        Collects integration data for the application.
        """
        outbound = Integration.objects.filter(source_app=self.application)
        inbound = Integration.objects.filter(target_app=self.application)

        context_description = f"Application: {self.application.name}\n"
        context_description += "Outbound Integrations:\n"
        for integ in outbound:
            context_description += f"- To {integ.target_app.name} via {integ.integration_type}\n"

        context_description += "Inbound Integrations:\n"
        for integ in inbound:
            context_description += f"- From {integ.source_app.name} via {integ.integration_type}\n"

        return context_description

    def _call_openai(self, prompt: str) -> str:
        system_prompt = "You are an expert in Mermaid JS diagrams."
        messages = [
            ChatCompletionSystemMessageParam(role="system", content=system_prompt),
            ChatCompletionUserMessageParam(role="user", content=prompt),
        ]
        try:
            response = self.ai_service.get_chat_completion(messages)
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"Error calling OpenAI API: {e}")
            return str(e)
