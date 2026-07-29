from django.db import models

from apps.common.enums import FinancialAccountType, LedgerTransactionType
from apps.common.models import TimeStampedModel


class FinancialAccount(TimeStampedModel):
    team = models.ForeignKey(
        'simulations.Team',
        on_delete=models.CASCADE,
        related_name='financial_accounts',
    )
    account_type = models.CharField(
        max_length=30,
        choices=FinancialAccountType.choices,
    )
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50)
    description = models.TextField(blank=True)

    class Meta:
        db_table = 'finance_account'
        constraints = [
            models.UniqueConstraint(
                fields=['team', 'code'],
                name='unique_account_code_per_team',
            ),
        ]

    def __str__(self):
        return f'{self.team} - {self.name}'


class LedgerTransaction(TimeStampedModel):
    team = models.ForeignKey(
        'simulations.Team',
        on_delete=models.CASCADE,
        related_name='ledger_transactions',
    )
    session_round = models.ForeignKey(
        'rounds.SessionRound',
        on_delete=models.PROTECT,
        related_name='ledger_transactions',
        null=True,
        blank=True,
    )
    transaction_type = models.CharField(
        max_length=30,
        choices=LedgerTransactionType.choices,
    )
    source_object_type = models.CharField(max_length=100, blank=True)
    source_object_id = models.PositiveBigIntegerField(null=True, blank=True)
    idempotency_key = models.CharField(max_length=200, unique=True)
    posted_at = models.DateTimeField(auto_now_add=True)
    description = models.TextField(blank=True)

    class Meta:
        db_table = 'finance_ledger_transaction'

    def __str__(self):
        return f'{self.transaction_type} - {self.idempotency_key}'


class LedgerEntry(TimeStampedModel):
    transaction = models.ForeignKey(
        LedgerTransaction,
        on_delete=models.CASCADE,
        related_name='entries',
    )
    account = models.ForeignKey(
        FinancialAccount,
        on_delete=models.PROTECT,
        related_name='ledger_entries',
    )
    debit_amount = models.PositiveBigIntegerField(default=0)
    credit_amount = models.PositiveBigIntegerField(default=0)
    currency = models.CharField(max_length=3, default='VND')

    class Meta:
        db_table = 'finance_ledger_entry'

    def __str__(self):
        return f'{self.account.code}: debit={self.debit_amount:,} credit={self.credit_amount:,}'


class InitialCapitalAllocation(TimeStampedModel):
    team = models.OneToOneField(
        'simulations.Team',
        on_delete=models.CASCADE,
        related_name='capital_allocation',
    )
    opening_capital = models.PositiveBigIntegerField(default=500_000_000)
    committed_opening_costs = models.PositiveBigIntegerField(default=0)
    committed_recurring_costs = models.PositiveBigIntegerField(default=0)
    available_cash = models.PositiveBigIntegerField(default=500_000_000)
    source_submission = models.ForeignKey(
        'decisions.RoundSubmission',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='+',
    )

    class Meta:
        db_table = 'finance_initial_capital'

    def __str__(self):
        return f'{self.team} capital: {self.opening_capital:,} VND'
