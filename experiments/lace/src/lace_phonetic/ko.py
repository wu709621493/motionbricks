"""Korean Hangul-first LACE profile."""
from lace_core import Profile
from .tables import KO_DIRECT, KO_EXTENDED
PROFILE = Profile('ko', 5, KO_DIRECT, KO_EXTENDED)
encode = PROFILE.encode
decode = PROFILE.decode
