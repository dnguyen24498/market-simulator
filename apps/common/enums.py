from django.db import models


class PlatformRole(models.TextChoices):
    PLATFORM_ADMIN = 'PLATFORM_ADMIN', 'Platform Admin'
    MANAGER = 'MANAGER', 'Manager'
    FACILITATOR = 'FACILITATOR', 'Facilitator'
    OBSERVER = 'OBSERVER', 'Observer'


class TeamRole(models.TextChoices):
    TEAM_LEAD = 'TEAM_LEAD', 'Team Lead'
    TEAM_MEMBER = 'TEAM_MEMBER', 'Team Member'


class SimulationSessionStatus(models.TextChoices):
    DRAFT = 'DRAFT', 'Draft'
    ENROLLMENT = 'ENROLLMENT', 'Enrollment'
    READY = 'READY', 'Ready'
    RUNNING = 'RUNNING', 'Running'
    COMPLETED = 'COMPLETED', 'Completed'
    ARCHIVED = 'ARCHIVED', 'Archived'
    CANCELLED = 'CANCELLED', 'Cancelled'


class SessionRoundStatus(models.TextChoices):
    SCHEDULED = 'SCHEDULED', 'Scheduled'
    OPEN = 'OPEN', 'Open'
    LOCKED = 'LOCKED', 'Locked'
    CALCULATING = 'CALCULATING', 'Calculating'
    CALCULATED = 'CALCULATED', 'Calculated'
    PUBLISHED = 'PUBLISHED', 'Published'
    CLOSED = 'CLOSED', 'Closed'
    REOPENED = 'REOPENED', 'Reopened'


class TeamStatus(models.TextChoices):
    FORMING = 'FORMING', 'Forming'
    ACTIVE = 'ACTIVE', 'Active'
    DISQUALIFIED = 'DISQUALIFIED', 'Disqualified'
    WITHDRAWN = 'WITHDRAWN', 'Withdrawn'
    COMPLETED = 'COMPLETED', 'Completed'


class TeamStepStatus(models.TextChoices):
    NOT_STARTED = 'NOT_STARTED', 'Not Started'
    IN_PROGRESS = 'IN_PROGRESS', 'In Progress'
    VALID = 'VALID', 'Valid'
    COMPLETE = 'COMPLETE', 'Complete'
    LOCKED = 'LOCKED', 'Locked'


class SubmissionStatus(models.TextChoices):
    SUBMITTED = 'SUBMITTED', 'Submitted'
    ACCEPTED = 'ACCEPTED', 'Accepted'
    CALCULATED = 'CALCULATED', 'Calculated'
    WITHDRAWN_BY_FACILITATOR = 'WITHDRAWN_BY_FACILITATOR', 'Withdrawn by Facilitator'
    SUPERSEDED = 'SUPERSEDED', 'Superseded'


class CalculationStatus(models.TextChoices):
    PENDING = 'PENDING', 'Pending'
    RUNNING = 'RUNNING', 'Running'
    SUCCEEDED = 'SUCCEEDED', 'Succeeded'
    FAILED = 'FAILED', 'Failed'
    SUPERSEDED = 'SUPERSEDED', 'Superseded'


class DatasetStatus(models.TextChoices):
    DRAFT = 'DRAFT', 'Draft'
    VALIDATING = 'VALIDATING', 'Validating'
    PUBLISHED = 'PUBLISHED', 'Published'
    RETIRED = 'RETIRED', 'Retired'


class TemplateStatus(models.TextChoices):
    DRAFT = 'DRAFT', 'Draft'
    PUBLISHED = 'PUBLISHED', 'Published'
    ARCHIVED = 'ARCHIVED', 'Archived'


class DepartmentCode(models.TextChoices):
    GENERAL = 'GENERAL', 'General'
    CEO = 'CEO', 'CEO'
    MKT = 'MKT', 'Marketing'
    SALES = 'SALES', 'Sales'
    PROD = 'PROD', 'Production'
    FIN = 'FIN', 'Finance'


class CustomerSegmentCode(models.TextChoices):
    FASHION = 'FASHION', 'Fashion'
    SPORT = 'SPORT', 'Sport'
    BUDGET = 'BUDGET', 'Budget'


class ProductAttributeGroupCode(models.TextChoices):
    MATERIAL = 'MATERIAL', 'Material'
    SOLE = 'SOLE', 'Sole'
    CUSHIONING = 'CUSHIONING', 'Cushioning'
    COLLAR = 'COLLAR', 'Collar'
    COLOR = 'COLOR', 'Color'


class VisibilityPolicy(models.TextChoices):
    PRIVATE = 'PRIVATE', 'Private'
    FACILITATOR_ONLY = 'FACILITATOR_ONLY', 'Facilitator Only'
    PUBLISHED = 'PUBLISHED', 'Published'


class FinancialAccountType(models.TextChoices):
    CASH = 'CASH', 'Cash'
    STORE_ASSETS = 'STORE_ASSETS', 'Store Assets'
    OPERATING_EXPENSE = 'OPERATING_EXPENSE', 'Operating Expense'
    INVENTORY = 'INVENTORY', 'Inventory'
    REVENUE = 'REVENUE', 'Revenue'
    COST_OF_GOODS_SOLD = 'COST_OF_GOODS_SOLD', 'Cost of Goods Sold'
    LOAN_LIABILITY = 'LOAN_LIABILITY', 'Loan Liability'
    INTEREST_EXPENSE = 'INTEREST_EXPENSE', 'Interest Expense'
    RETAINED_EARNINGS = 'RETAINED_EARNINGS', 'Retained Earnings'
    DIVIDENDS = 'DIVIDENDS', 'Dividends'
    CAPITAL = 'CAPITAL', 'Capital'


class LedgerTransactionType(models.TextChoices):
    INITIAL_CAPITAL = 'INITIAL_CAPITAL', 'Initial Capital'
    STORE_OPENING = 'STORE_OPENING', 'Store Opening'
    STORE_RECURRING = 'STORE_RECURRING', 'Store Recurring'
    PRODUCTION_COST = 'PRODUCTION_COST', 'Production Cost'
    REVENUE = 'REVENUE', 'Revenue'
    LOAN_FUNDING = 'LOAN_FUNDING', 'Loan Funding'
    LOAN_REPAYMENT = 'LOAN_REPAYMENT', 'Loan Repayment'
    INTEREST = 'INTEREST', 'Interest'
    DIVIDEND = 'DIVIDEND', 'Dividend'
    ADJUSTMENT = 'ADJUSTMENT', 'Adjustment'


class InvitationStatus(models.TextChoices):
    PENDING = 'PENDING', 'Pending'
    ACCEPTED = 'ACCEPTED', 'Accepted'
    EXPIRED = 'EXPIRED', 'Expired'
    REVOKED = 'REVOKED', 'Revoked'


class PublicationType(models.TextChoices):
    ROUND_RESULTS = 'ROUND_RESULTS', 'Round Results'
    RANKINGS = 'RANKINGS', 'Rankings'
    CUSTOM = 'CUSTOM', 'Custom'


class StepType(models.TextChoices):
    INFO = 'INFO', 'Information'
    FORM = 'FORM', 'Form'
    REVIEW = 'REVIEW', 'Review'
    CONFIRMATION = 'CONFIRMATION', 'Confirmation'


class DependencyType(models.TextChoices):
    MUST_COMPLETE = 'MUST_COMPLETE', 'Must Complete'
    MUST_VALIDATE = 'MUST_VALIDATE', 'Must Validate'
    MUST_SUBMIT = 'MUST_SUBMIT', 'Must Submit'
