from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class Money:
    amount: int
    currency_code: str = 'VND'

    def __str__(self):
        return f'{self.amount:,} {self.currency_code}'

    def __add__(self, other):
        if not isinstance(other, Money):
            return NotImplemented
        if self.currency_code != other.currency_code:
            raise ValueError('Cannot add different currencies')
        return Money(self.amount + other.amount, self.currency_code)

    def __sub__(self, other):
        if not isinstance(other, Money):
            return NotImplemented
        if self.currency_code != other.currency_code:
            raise ValueError('Cannot subtract different currencies')
        return Money(self.amount - other.amount, self.currency_code)


@dataclass(frozen=True)
class Percentage:
    value: Decimal

    def __post_init__(self):
        if not (Decimal('0') <= self.value <= Decimal('100')):
            raise ValueError('Percentage must be between 0 and 100')

    @property
    def as_decimal(self):
        return self.value / Decimal('100')


@dataclass(frozen=True)
class Score:
    value: float
    minimum: float = 0.0
    maximum: float = 1.0

    def __post_init__(self):
        if not (self.minimum <= self.value <= self.maximum):
            raise ValueError(f'Score must be between {self.minimum} and {self.maximum}')

    @property
    def normalized(self):
        return (self.value - self.minimum) / (self.maximum - self.minimum)


@dataclass(frozen=True)
class Quantity:
    value: int
    unit: str

    def __str__(self):
        return f'{self.value} {self.unit}'


@dataclass(frozen=True)
class DateRange:
    start: 'datetime | None' = None
    end: 'datetime | None' = None


@dataclass(frozen=True)
class VersionNumber:
    value: str

    def __str__(self):
        return self.value


@dataclass(frozen=True)
class Checksum:
    algorithm: str
    value: str

    def __str__(self):
        return f'{self.algorithm}:{self.value}'


@dataclass(frozen=True)
class DecisionRevision:
    number: int

    def __str__(self):
        return f'v{self.number}'

    @property
    def next(self):
        return DecisionRevision(self.number + 1)


@dataclass(frozen=True)
class RegionSegmentKey:
    region_id: int
    segment_id: int

    def __hash__(self):
        return hash((self.region_id, self.segment_id))


@dataclass(frozen=True)
class ProductConfigurationKey:
    selected_option_codes: tuple

    def __hash__(self):
        return hash(self.selected_option_codes)


@dataclass(frozen=True)
class CalculationTrace:
    components: dict
    formula_version: str
