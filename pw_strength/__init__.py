"""pw_strength — تقييم قوة كلمة السر بالحساب، مش بالإحساس."""

from .score import COMMON_PASSWORDS, entropy_bits, evaluate

__all__ = ["COMMON_PASSWORDS", "entropy_bits", "evaluate"]
__version__ = "1.0.0"
