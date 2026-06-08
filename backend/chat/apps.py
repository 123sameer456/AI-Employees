from django.apps import AppConfig


class ChatConfig(AppConfig):
    name = 'chat'

    def ready(self):
        import os
        # Avoid running the scheduler multiple times if running with autoreload
        if os.environ.get('RUN_MAIN') == 'true' or not os.environ.get('RUN_MAIN'):
            from . import scheduler
            scheduler.start_scheduler()
