"""LACE v1 fr language package."""
from lace_core import Profile
from .tables import DIRECT, EXTENDED

PROFILE = Profile('fr', 2, DIRECT, EXTENDED)
encode = PROFILE.encode
decode = PROFILE.decode
