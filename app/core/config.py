from decouple import config as decouple_config


DATABASE_URL = decouple_config("DATABASE_URL", default="")
DATABASE_ECHO_ENABLED = decouple_config("DATABASE_ECHO_ENABLED", default=False, cast=bool)
