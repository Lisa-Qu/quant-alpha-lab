"""CustomAlpha158: Alpha158 feature set + our original factors.

Used by configs/custom_factor_lgb.yaml. Run qrun from the repo root so that
`src` is importable (the config references this module by path).
"""
from qlib.contrib.data.handler import Alpha158

from src.factors.my_factors import fields_and_names


class CustomAlpha158(Alpha158):
    """Alpha158 with three appended original factors (see src/factors)."""

    def get_feature_config(self):
        fields, names = super().get_feature_config()
        extra_fields, extra_names = fields_and_names()
        return fields + extra_fields, names + extra_names
