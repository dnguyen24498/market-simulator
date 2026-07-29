from django.contrib import admin

from apps.finance.models import FinancialAccount, InitialCapitalAllocation, LedgerEntry, LedgerTransaction


@admin.register(FinancialAccount)
class FinancialAccountAdmin(admin.ModelAdmin):
    list_display = ('team', 'account_type', 'name', 'code')
    list_filter = ('account_type',)
    search_fields = ('team__display_label', 'name', 'code')


@admin.register(LedgerTransaction)
class LedgerTransactionAdmin(admin.ModelAdmin):
    list_display = ('team', 'transaction_type', 'idempotency_key', 'posted_at')
    list_filter = ('transaction_type',)
    search_fields = ('team__display_label', 'idempotency_key')
    readonly_fields = ('idempotency_key',)


@admin.register(LedgerEntry)
class LedgerEntryAdmin(admin.ModelAdmin):
    list_display = ('transaction', 'account', 'debit_amount', 'credit_amount', 'currency')
    search_fields = ('account__name', 'transaction__idempotency_key')


@admin.register(InitialCapitalAllocation)
class InitialCapitalAllocationAdmin(admin.ModelAdmin):
    list_display = ('team', 'opening_capital', 'committed_opening_costs', 'available_cash')
    search_fields = ('team__display_label',)
