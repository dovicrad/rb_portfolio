import openai
import os
import logging
from integrations.models import Integration

logger = logging.getLogger(__name__)

class MermaidService:
    def __init__(self, application):
        self.application = application
        self.client = openai.OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

    def generate_diagram(self):
        """
        Orchestrates the generation of a Mermaid diagram for the application.
        """
        logger.info(f"Starting Mermaid diagram generation for {self.application.name}")
        
        context = self._gather_context()
        logger.debug(f"Context gathered: {context}")

        prompt = f"Create a simple Mermaid flowchart LR diagram for the following integrations. Center node is {self.application.name}. \n{context}"
        mermaid_code = self._call_openai(prompt)

        # Validation step
        logger.info("Validating generated Mermaid code...")
        validation_prompt = f"Check if this Mermaid code is valid syntactically. If yes, return 'VALID'. If no, return the corrected code ONLY.\n\n{mermaid_code}"
        validation_response = self._call_openai(validation_prompt)

        final_code = mermaid_code
        if validation_response != "VALID":
            logger.warning("Initial Mermaid code was invalid. Using corrected version.")
            final_code = validation_response
        else:
            logger.info("Initial Mermaid code is valid.")

        return final_code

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

    def _call_openai(self, prompt):
        """
        Helper method to call OpenAI API.
        """
        try:
            logger.debug(f"Sending prompt to OpenAI: {prompt}")
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are an expert in Mermaid JS diagrams. Output ONLY the Mermaid code, no markdown formatting, no explanations."},
                    {"role": "user", "content": prompt}
                ]
            )
            result = response.choices[0].message.content.strip()
            logger.debug(f"Received response from OpenAI: {result}")
            return result
        except Exception as e:
            logger.error(f"Error calling OpenAI API: {e}")
            # In a real service, you might want to raise a custom exception here
            return str(e)