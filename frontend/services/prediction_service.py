from .market_data import HORIZONS, reference_forecasts


def get_reference_forecasts(frame=None):
    """Persistence reference forecast; it carries no claim of learned prediction skill."""
    result = reference_forecasts(frame)
    if tuple(result.horizon_sessions) != HORIZONS:
        raise ValueError("Unexpected reference forecast horizons.")
    return result
