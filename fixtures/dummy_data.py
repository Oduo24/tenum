"""Explicit dummy dataset used by the local database seeder."""

from datetime import timedelta


DEMO_PASSWORD = "Password123!"


ACCOUNT_GROUPS = [
    {
        "group_name": "Cash-in-hand",
        "description": "Cash available in the office cash box",
        "nature_of_group": "asset",
    },
    {
        "group_name": "Bank account",
        "description": "Funds held in the sacco bank account",
        "nature_of_group": "asset",
    },
    {
        "group_name": "Mobile money(MPESA)",
        "description": "Mobile money collection wallet",
        "nature_of_group": "asset",
    },
    {
        "group_name": "Fixed assets",
        "description": "Long-term assets owned by the sacco",
        "nature_of_group": "asset",
    },
    {
        "group_name": "Current assets",
        "description": "Short-term assets and receivables",
        "nature_of_group": "asset",
    },
    {
        "group_name": "Members equity",
        "description": "Member savings and equity balances",
        "nature_of_group": "liability",
    },
    {
        "group_name": "Income",
        "description": "Interest income and other operating income",
        "nature_of_group": "income",
    },
    {
        "group_name": "Expenses",
        "description": "Operating expenses",
        "nature_of_group": "expense",
    },
    {
        "group_name": "Loans and advances(Asset)",
        "description": "Outstanding loans issued to members",
        "nature_of_group": "asset",
    },
]


SYSTEM_ACCOUNTS = [
    {"account_name": "Cash Till", "group_name": "Cash-in-hand", "account_balance": 12000},
    {"account_name": "Co-op Bank", "group_name": "Bank account", "account_balance": 85000},
    {"account_name": "MPESA Collection", "group_name": "Mobile money(MPESA)", "account_balance": 18000},
    {"account_name": "Office Equipment", "group_name": "Fixed assets", "account_balance": 25000},
    {"account_name": "Member Receivables", "group_name": "Current assets", "account_balance": 4000},
    {"account_name": "Loan Interest Income", "group_name": "Income", "account_balance": 6400},
    {"account_name": "Registration Fees", "group_name": "Income", "account_balance": 3200},
    {"account_name": "Operations Expense", "group_name": "Expenses", "account_balance": 2800},
    {"account_name": "Office Rent", "group_name": "Expenses", "account_balance": 4500},
]


USERS = [
    {
        "first_name": "Admin",
        "last_name": "User",
        "user_name": "admin",
        "email_address": "admin@example.com",
        "role": "admin",
    },
    {
        "first_name": "Alice",
        "last_name": "Achieng",
        "user_name": "alice",
        "email_address": "alice@example.com",
        "role": "member",
    },
    {
        "first_name": "Brian",
        "last_name": "Otieno",
        "user_name": "brian",
        "email_address": "brian@example.com",
        "role": "member",
    },
    {
        "first_name": "Carol",
        "last_name": "Njeri",
        "user_name": "carol",
        "email_address": "carol@example.com",
        "role": "member",
    },
]


RECEIPT_TYPES = ["Monthly contribution", "Random saving", "Loan repayment", "Registration fee"]


SETTINGS = [{"name": "monthly_contribution_amount", "value": 1000}]


MEMBER_BALANCES = {
    "alice": 22500,
    "brian": 17350,
    "carol": 19800,
}


LOAN_BALANCES = {
    "alice": 6000,
    "brian": 2500,
    "carol": 0,
}


RANDOM_SAVINGS = [
    {"saving_no": "SAV/1001", "user_name": "alice", "amount": 3500, "narration": "School fees savings"},
    {"saving_no": "SAV/1002", "user_name": "brian", "amount": 2500, "narration": "Holiday savings"},
    {"saving_no": "SAV/1003", "user_name": "carol", "amount": 4200, "narration": "Emergency fund"},
]


FINES = [
    {
        "fine_no": "FINE/1001",
        "user_name": "brian",
        "amount": 300,
        "reason": "Late monthly contribution",
        "dr_account": "Operations Expense",
        "cr_account": "Cash Till",
    }
]


RECEIPTS = [
    {
        "receipt_no": "RCPT/1001",
        "user_name": "alice",
        "amount": 1000,
        "remark": "Current month contribution",
        "receipt_type": "Monthly contribution",
        "dr_account": "Cash Till",
        "cr_account": "alice",
        "receipt_date": "current_month",
    },
    {
        "receipt_no": "RCPT/1002",
        "user_name": "carol",
        "amount": 4200,
        "remark": "Emergency fund top up",
        "receipt_type": "Random saving",
        "dr_account": "Co-op Bank",
        "cr_account": "carol",
        "receipt_date": "today",
    },
]


PAYMENTS = [
    {
        "payment_no": "PAY/1001",
        "user_name": "alice",
        "amount": 6000,
        "narration": "Loan disbursement",
        "dr_account": "alice_L&A",
        "cr_account": "Co-op Bank",
    },
    {
        "payment_no": "PAY/1002",
        "user_name": "brian",
        "amount": 2500,
        "narration": "Partial loan disbursement",
        "dr_account": "brian_L&A",
        "cr_account": "MPESA Collection",
    },
]


LOANS = [
    {
        "loan_no": "LOAN/1001",
        "user_name": "alice",
        "request_amount": 6000,
        "narration": "Stock purchase",
        "approval_status": "disbursed",
        "issued_amount": 6000,
        "loan_status": "active",
        "repayment_days": 60,
        "repayment_amount": 6600,
        "approval_count": 2,
        "outstanding_balance": 6000,
    },
    {
        "loan_no": "LOAN/1002",
        "user_name": "brian",
        "request_amount": 4000,
        "narration": "Medical emergency",
        "approval_status": "approved",
        "issued_amount": 0,
        "loan_status": "pending_disbursement",
        "repayment_days": 45,
        "repayment_amount": 4400,
        "approval_count": 2,
        "outstanding_balance": 0,
    },
    {
        "loan_no": "LOAN/1003",
        "user_name": "carol",
        "request_amount": 3500,
        "narration": "School shopping",
        "approval_status": "pending",
        "issued_amount": 0,
        "loan_status": "pending_approval",
        "repayment_days": 30,
        "repayment_amount": 3850,
        "approval_count": 1,
        "outstanding_balance": 0,
    },
]


LOAN_APPROVALS = [
    {"loan_no": "LOAN/1001", "user_name": "brian", "approval_status": True},
    {"loan_no": "LOAN/1001", "user_name": "carol", "approval_status": True},
    {"loan_no": "LOAN/1002", "user_name": "alice", "approval_status": True},
    {"loan_no": "LOAN/1002", "user_name": "carol", "approval_status": True},
    {"loan_no": "LOAN/1003", "user_name": "alice", "approval_status": True},
]


LOAN_TRANSACTIONS = [
    {
        "loan_no": "LOAN/1001",
        "user_name": "alice",
        "amount": 6000,
        "dr_account": "alice_L&A",
        "cr_account": "Co-op Bank",
    }
]


MONTHLY_CONTRIBUTIONS = [
    {"user_name": "alice", "period": "previous_month", "is_paid": True},
    {"user_name": "alice", "period": "current_month", "is_paid": True},
    {"user_name": "brian", "period": "previous_month", "is_paid": True},
    {"user_name": "brian", "period": "current_month", "is_paid": False},
    {"user_name": "carol", "period": "previous_month", "is_paid": True},
    {"user_name": "carol", "period": "current_month", "is_paid": True},
]


def resolve_periods(today):
    current_month = today.replace(day=1)
    previous_month = (current_month - timedelta(days=1)).replace(day=1)
    return {
        "today": today,
        "current_month": current_month,
        "previous_month": previous_month,
    }
