class MarketSimulatorError(Exception):
    pass


class AuthorizationError(MarketSimulatorError):
    pass


class InvalidStateTransitionError(MarketSimulatorError):
    pass


class ValidationError(MarketSimulatorError):
    pass


class StaleDraftConflictError(MarketSimulatorError):
    pass


class RoundClosedError(MarketSimulatorError):
    pass


class InsufficientCapitalError(MarketSimulatorError):
    pass


class DatasetInconsistencyError(MarketSimulatorError):
    pass


class CalculationError(MarketSimulatorError):
    pass
