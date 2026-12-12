from hypothesis import settings

settings.register_profile("shared_cpu", deadline=None)
settings.load_profile("shared_cpu")
