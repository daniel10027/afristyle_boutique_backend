import os
import platform
from django.core.exceptions import ImproperlyConfigured

ENVIRONMENT = os.getenv("DJANGO_ENV", "local").lower()
SYSTEM = platform.system().lower()

if ENVIRONMENT == "local":
    if SYSTEM == "windows":
        from .windows import *  # noqa
    else:
        from .local import *  # noqa
elif ENVIRONMENT == "production":
    from .production import *  # noqa
elif ENVIRONMENT == "staging":
    from .staging import *  # noqa
elif ENVIRONMENT == "tests":
    from .tests import *  # noqa
else:
    raise ImproperlyConfigured(f"Environnement DJANGO_ENV inconnu : {ENVIRONMENT}")