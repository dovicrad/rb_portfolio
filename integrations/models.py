from django.db import models
from applications.models import Application  # Importujeme model Application z vedlejší appky


class Integration(models.Model):
    # Relace na aplikace určující směr
    source_app = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='outbound_integrations')
    target_app = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='inbound_integrations')

    # Integrace
    integration_type = models.CharField(max_length=50, help_text="API/File/Message")
    volume = models.IntegerField(help_text="Objem zpráv")
    data_sensitivity = models.CharField(max_length=50)

    def __str__(self):
        return f"{self.source_app.name} -> {self.target_app.name} ({self.integration_type})"