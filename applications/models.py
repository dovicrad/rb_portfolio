from django.db import models


class Application(models.Model):
    # Aplikace (core i satelity), doména, kritičnost, životní cyklus
    name = models.CharField(max_length=255)
    app_type = models.CharField(max_length=50, help_text="Core nebo Satelit")
    domain = models.CharField(max_length=100)
    criticality = models.CharField(max_length=50)
    lifecycle = models.CharField(max_length=50)

    # Vlastnictví
    business_owner = models.CharField(max_length=255)
    it_owner = models.CharField(max_length=255)
    vendor = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return self.name


class Environment(models.Model):
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='environments')
    # Prostředí
    env_type = models.CharField(max_length=50, help_text="DEV/UAT/PROD")
    region = models.CharField(max_length=100)
    hosting = models.CharField(max_length=50, help_text="On-prem/Cloud")

    def __str__(self):
        return f"{self.application.name} - {self.env_type}"


class Technology(models.Model):
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='technologies')
    # Technologie
    stack = models.CharField(max_length=100)
    database = models.CharField(max_length=100)
    runtime = models.CharField(max_length=100)
    vendor_product = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return f"{self.application.name} Tech Stack"


class Capability(models.Model):
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='capabilities')
    # Capability
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name


class TechDebt(models.Model):
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='tech_debts')
    # Technologický dluh
    description = models.TextField()

    def __str__(self):
        return f"Tech Debt for {self.application.name}"


class Risk(models.Model):
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='risks')
    # Riziko
    description = models.TextField()
    severity = models.CharField(max_length=50)

    def __str__(self):
        return f"Risk for {self.application.name}: {self.severity}"