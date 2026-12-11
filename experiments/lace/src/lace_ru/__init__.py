"""LACE v1 ru language package."""
from lace_core import Profile
from .tables import DIRECT, EXTENDED

PROFILE = Profile('ru', 3, DIRECT, EXTENDED)
encode = PROFILE.encode
decode = PROFILE.decode
