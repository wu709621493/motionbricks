"""LACE v1 zh language package."""
from lace_core import Profile
from .tables import DIRECT, EXTENDED

PROFILE = Profile('zh', 1, DIRECT, EXTENDED)
encode = PROFILE.encode
decode = PROFILE.decode
