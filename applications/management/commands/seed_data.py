import json
import os
from django.core.management.base import BaseCommand
from django.db import transaction
from applications.models import Application, Environment, Technology, Capability, TechDebt, Risk
from integrations.models import Integration


class Command(BaseCommand):
    help = 'One-time database population with mockup data from a JSON file.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--file',
            type=str,
            default='mock_data.json',
            help='Path to the JSON data file (default: mock_data.json)'
        )

    def handle(self, *args, **kwargs):
        file_path = kwargs['file']

        if not os.path.exists(file_path):
            self.stdout.write(self.style.ERROR(f'File {file_path} not found.'))
            return

        with open(file_path, 'r', encoding='utf-8') as f:
            try:
                data = json.load(f)
            except json.JSONDecodeError:
                self.stdout.write(self.style.ERROR('Error parsing JSON file.'))
                return

        # Allowed values for light validation according to assignment
        ALLOWED_CRITICALITY = ["Low", "Medium", "High", "Critical"]
        ALLOWED_ENV_TYPES = ["DEV", "UAT", "PROD"]
        ALLOWED_INTEGRATION_TYPES = ["API", "File", "Message"]

        self.stdout.write('Deleting old data...')
        Application.objects.all().delete()
        Integration.objects.all().delete()

        self.stdout.write('Starting application import...')

        # Using transaction for safe import (all or nothing)
        with transaction.atomic():
            apps_data = data.get('applications', [])
            app_objects = {}  # For quick application lookup during integration creation

            for app_data in apps_data:
                # Criticality validation
                criticality = app_data.get('criticality', 'Medium')
                if criticality not in ALLOWED_CRITICALITY:
                    criticality = 'Medium'

                # Creating main application
                app = Application.objects.create(
                    name=app_data['name'],
                    app_type=app_data.get('app_type', 'Core'),
                    domain=app_data.get('domain', 'Unknown'),
                    criticality=criticality,
                    lifecycle=app_data.get('lifecycle', 'Active'),
                    business_owner=app_data.get('business_owner', 'Unknown'),
                    it_owner=app_data.get('it_owner', 'Unknown'),
                    vendor=app_data.get('vendor', '')
                )
                app_objects[app.name] = app

                # Creating related entities
                for env in app_data.get('environments', []):
                    env_type = env.get('env_type')
                    if env_type not in ALLOWED_ENV_TYPES:
                        continue  # Skip invalid environment

                    Environment.objects.create(
                        application=app,
                        env_type=env_type,
                        region=env.get('region', 'Unknown'),
                        hosting=env.get('hosting', 'On-prem')
                    )

                for tech in app_data.get('technologies', []):
                    Technology.objects.create(
                        application=app,
                        stack=tech.get('stack', ''),
                        database=tech.get('database', ''),
                        runtime=tech.get('runtime', ''),
                        vendor_product=tech.get('vendor_product', '')
                    )

                for cap in app_data.get('capabilities', []):
                    Capability.objects.create(
                        application=app,
                        name=cap.get('name', ''),
                        description=cap.get('description', '')
                    )

                for debt in app_data.get('tech_debts', []):
                    TechDebt.objects.create(
                        application=app,
                        description=debt.get('description', '')
                    )

                for risk in app_data.get('risks', []):
                    Risk.objects.create(
                        application=app,
                        description=risk.get('description', ''),
                        severity=risk.get('severity', 'Medium')
                    )

            self.stdout.write(self.style.SUCCESS(f'Successfully imported {len(apps_data)} applications.'))

            # Integration import (must happen after application creation)
            self.stdout.write('Starting integration import...')
            integrations_data = data.get('integrations', [])
            integration_count = 0

            for int_data in integrations_data:
                source_name = int_data.get('source_app')
                target_name = int_data.get('target_app')
                int_type = int_data.get('integration_type')

                # Validation of allowed values and application existence
                if int_type not in ALLOWED_INTEGRATION_TYPES:
                    continue

                source_app = app_objects.get(source_name)
                target_app = app_objects.get(target_name)

                if source_app and target_app:
                    Integration.objects.create(
                        source_app=source_app,
                        target_app=target_app,
                        integration_type=int_type,
                        volume=int_data.get('volume', 0),
                        data_sensitivity=int_data.get('data_sensitivity', 'Low')
                    )
                    integration_count += 1

            self.stdout.write(self.style.SUCCESS(f'Successfully imported {integration_count} integrations.'))
            self.stdout.write(self.style.SUCCESS('Database seeding successfully completed!'))