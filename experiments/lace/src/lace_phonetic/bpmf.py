"""Bopomofo / Zhuyin-first LACE profile."""
from lace_core import Profile
from .tables import BPMF_DIRECT, BPMF_EXTENDED
PROFILE = Profile('bpmf', 4, BPMF_DIRECT, BPMF_EXTENDED)
encode = PROFILE.encode
decode = PROFILE.decode
