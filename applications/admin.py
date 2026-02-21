from django.contrib import admin
from .models import Application, Environment, Technology, Capability, TechDebt, Risk

@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('name', 'app_type', 'domain', 'criticality', 'lifecycle')
    search_fields = ('name', 'domain')

@admin.register(Environment)
class EnvironmentAdmin(admin.ModelAdmin):
    list_display = ('application', 'env_type', 'region', 'hosting')
    list_filter = ('env_type', 'hosting')

@admin.register(Technology)
class TechnologyAdmin(admin.ModelAdmin):
    list_display = ('application', 'stack', 'database', 'runtime')

@admin.register(Capability)
class CapabilityAdmin(admin.ModelAdmin):
    list_display = ('name', 'application')

@admin.register(TechDebt)
class TechDebtAdmin(admin.ModelAdmin):
    list_display = ('application', 'description')

@admin.register(Risk)
class RiskAdmin(admin.ModelAdmin):
    list_display = ('application', 'severity')
