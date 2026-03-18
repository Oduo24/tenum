#!/usr/bin/python3
"""Populate the database with idempotent demo data for local development."""

import argparse
from datetime import date, timedelta

from sqlalchemy.exc import OperationalError
from werkzeug.security import generate_password_hash

from db_storage import DBStorage, Session
from fixtures.dummy_data import (
    ACCOUNT_GROUPS,
    DEMO_PASSWORD,
    FINES,
    LOAN_APPROVALS,
    LOAN_BALANCES,
    LOANS,
    LOAN_TRANSACTIONS,
    MEMBER_BALANCES,
    MONTHLY_CONTRIBUTIONS,
    PAYMENTS,
    RANDOM_SAVINGS,
    RECEIPTS,
    RECEIPT_TYPES,
    SETTINGS,
    SYSTEM_ACCOUNTS,
    USERS,
    resolve_periods,
)
from models.main_models import (
    Account,
    AccountGroup,
    DocumentNumber,
    Fine,
    LoanApproval,
    LoanRequest,
    LoanRequestTransaction,
    MonthlyContribution,
    Payment,
    RandomSaving,
    Receipt,
    ReceiptType,
    Setting,
    User,
)


class Seeder:
    """Manage repeatable demo-data creation."""

    def __init__(self):
        self.session = Session()
        self.storage = DBStorage(self.session)
        self.summary = []

    def run(self):
        try:
            self.storage.initialize_storage()
            self.ensure_document_number()
            self.ensure_account_groups()
            self.ensure_settings()
            self.ensure_receipt_types()
            users = self.ensure_users()
            self.ensure_system_accounts()
            self.ensure_member_accounts(users)
            self.ensure_member_activity(users)
            self.storage.save()
            return self.summary
        except Exception:
            self.storage.rollback()
            raise
        finally:
            Session.remove()

    def get_one(self, model, **filters):
        return self.session.query(model).filter_by(**filters).first()

    def add_if_missing(self, model, lookup, payload=None, label=None):
        instance = self.get_one(model, **lookup)
        if instance:
            self.summary.append(f"exists: {label or model.__name__} {lookup}")
            return instance

        values = dict(payload or lookup)
        instance = model(**values)
        self.storage.new(instance)
        self.summary.append(f"created: {label or model.__name__} {lookup}")
        return instance

    def ensure_document_number(self):
        document_number = self.session.query(DocumentNumber).first()
        if document_number is None:
            self.storage.new(DocumentNumber(last_number=1000))
            self.summary.append("created: initial document number")
        else:
            self.summary.append("exists: initial document number")

    def ensure_account_groups(self):
        for group in ACCOUNT_GROUPS:
            self.add_if_missing(AccountGroup, {"group_name": group["group_name"]}, group, group["group_name"])

    def ensure_settings(self):
        for setting in SETTINGS:
            current = self.get_one(Setting, name=setting["name"])
            if current:
                current.value = setting["value"]
                self.storage.new(current)
                self.summary.append(f"updated: setting {setting['name']}")
            else:
                self.add_if_missing(Setting, {"name": setting["name"]}, setting, f"setting {setting['name']}")

    def ensure_receipt_types(self):
        for name in RECEIPT_TYPES:
            self.add_if_missing(ReceiptType, {"name": name}, {"name": name}, f"receipt type {name}")

    def ensure_users(self):
        users = {}
        password_hash = generate_password_hash(DEMO_PASSWORD)
        for user_data in USERS:
            user = self.get_one(User, user_name=user_data["user_name"])
            if user:
                users[user.user_name] = user
                self.summary.append(f"exists: user {user.user_name}")
                continue

            user = User(password=password_hash, **user_data)
            self.storage.new(user)
            users[user.user_name] = user
            self.summary.append(f"created: user {user.user_name}")
        return users

    def ensure_system_accounts(self):
        for account in SYSTEM_ACCOUNTS:
            current = self.get_one(Account, account_name=account["account_name"])
            if current:
                current.group_name = account["group_name"]
                current.account_balance = account["account_balance"]
                self.storage.new(current)
                self.summary.append(f"updated: account {account['account_name']}")
            else:
                self.add_if_missing(Account, {"account_name": account["account_name"]}, account, f"account {account['account_name']}")

    def ensure_member_accounts(self, users):
        for username, user in users.items():
            if user.role != "member":
                continue

            savings_account = self.get_one(Account, account_name=username)
            if savings_account:
                savings_account.group_name = "Members equity"
                savings_account.account_balance = MEMBER_BALANCES.get(username, 0)
                self.storage.new(savings_account)
                self.summary.append(f"updated: member account {username}")
            else:
                self.storage.new(
                    Account(
                        account_name=username,
                        group_name="Members equity",
                        account_balance=MEMBER_BALANCES.get(username, 0),
                    )
                )
                self.summary.append(f"created: member account {username}")

            loan_account_name = f"{username}_L&A"
            loan_account = self.get_one(Account, account_name=loan_account_name)
            if loan_account:
                loan_account.group_name = "Loans and advances(Asset)"
                loan_account.account_balance = LOAN_BALANCES.get(username, 0)
                self.storage.new(loan_account)
                self.summary.append(f"updated: loan account {loan_account_name}")
            else:
                self.storage.new(
                    Account(
                        account_name=loan_account_name,
                        group_name="Loans and advances(Asset)",
                        account_balance=LOAN_BALANCES.get(username, 0),
                    )
                )
                self.summary.append(f"created: loan account {loan_account_name}")

    def ensure_member_activity(self, users):
        today = date.today()
        periods = resolve_periods(today)
        monthly_amount = self.get_one(Setting, name="monthly_contribution_amount").value

        for item in MONTHLY_CONTRIBUTIONS:
            user = users[item["user_name"]]
            contribution_date = periods[item["period"]]
            contribution_no = f"CONT/{contribution_date.strftime('%d-%m-%Y')}"
            exists = self.get_one(MonthlyContribution, contribution_no=contribution_no, from_user=user.id)
            if exists:
                exists.amount = monthly_amount
                exists.is_paid = item["is_paid"]
                self.storage.new(exists)
                self.summary.append(f"updated: contribution {contribution_no} for {user.user_name}")
            else:
                self.storage.new(
                    MonthlyContribution(
                        contribution_no=contribution_no,
                        from_user=user.id,
                        amount=monthly_amount,
                        narration="Monthly contribution",
                        is_paid=item["is_paid"],
                    )
                )
                self.summary.append(f"created: contribution {contribution_no} for {user.user_name}")

        for item in RANDOM_SAVINGS:
            user = users[item["user_name"]]
            self.add_if_missing(
                RandomSaving,
                {"saving_no": item["saving_no"]},
                {
                    "saving_no": item["saving_no"],
                    "from_user": user.id,
                    "amount": item["amount"],
                    "narration": item["narration"],
                },
                f"random saving {item['saving_no']}",
            )

        for item in FINES:
            user = users[item["user_name"]]
            self.add_if_missing(
                Fine,
                {"fine_no": item["fine_no"]},
                {
                    "fine_no": item["fine_no"],
                    "to_user": user.id,
                    "amount": item["amount"],
                    "reason": item["reason"],
                    "dr_account_id": self.get_one(Account, account_name=item["dr_account"]).id,
                    "cr_account_id": self.get_one(Account, account_name=item["cr_account"]).id,
                },
                f"fine {item['fine_no']}",
            )

        for item in RECEIPTS:
            user = users[item["user_name"]]
            self.add_if_missing(
                Receipt,
                {"receipt_no": item["receipt_no"]},
                {
                    "receipt_date": periods[item["receipt_date"]],
                    "receipt_no": item["receipt_no"],
                    "from_user": user.id,
                    "amount": item["amount"],
                    "remark": item["remark"],
                    "receipt_for": self.get_one(ReceiptType, name=item["receipt_type"]).id,
                    "dr_account_id": self.get_one(Account, account_name=item["dr_account"]).id,
                    "cr_account_id": self.get_one(Account, account_name=item["cr_account"]).id,
                },
                f"receipt {item['receipt_no']}",
            )

        for item in PAYMENTS:
            user = users[item["user_name"]]
            self.add_if_missing(
                Payment,
                {"payment_no": item["payment_no"]},
                {
                    "payment_no": item["payment_no"],
                    "to_user": user.id,
                    "amount": item["amount"],
                    "narration": item["narration"],
                    "dr_account_id": self.get_one(Account, account_name=item["dr_account"]).id,
                    "cr_account_id": self.get_one(Account, account_name=item["cr_account"]).id,
                },
                f"payment {item['payment_no']}",
            )

        loan_map = {}
        for item in LOANS:
            user = users[item["user_name"]]
            loan = self.get_one(LoanRequest, loan_no=item["loan_no"])
            payload = {
                "loan_no": item["loan_no"],
                "request_from_user": user.id,
                "request_amount": item["request_amount"],
                "narration": item["narration"],
                "approval_status": item["approval_status"],
                "issued_amount": item["issued_amount"],
                "repayment_status": "normal",
                "loan_status": item["loan_status"],
                "repayment_date": today + timedelta(days=item["repayment_days"]),
                "repayment_amount": item["repayment_amount"],
                "approval_count": item["approval_count"],
                "outstanding_balance": item["outstanding_balance"],
            }
            if loan:
                for key, value in payload.items():
                    setattr(loan, key, value)
                self.storage.new(loan)
                self.summary.append(f"updated: loan {loan.loan_no}")
            else:
                loan = LoanRequest(**payload)
                self.storage.new(loan)
                self.summary.append(f"created: loan {loan.loan_no}")
            loan_map[item["loan_no"]] = loan

        for item in LOAN_APPROVALS:
            loan = loan_map[item["loan_no"]]
            user = users[item["user_name"]]
            approval = self.session.query(LoanApproval).filter_by(loan_id=loan.id, user_id=user.id).first()
            if approval:
                approval.approval_status = item["approval_status"]
                self.storage.new(approval)
                self.summary.append(f"updated: loan approval {item['loan_no']}->{user.user_name}")
            else:
                self.storage.new(
                    LoanApproval(
                        loan_id=loan.id,
                        user_id=user.id,
                        approval_status=item["approval_status"],
                    )
                )
                self.summary.append(f"created: loan approval {item['loan_no']}->{user.user_name}")

        for item in LOAN_TRANSACTIONS:
            loan = loan_map[item["loan_no"]]
            user = users[item["user_name"]]
            exists = self.session.query(LoanRequestTransaction).filter_by(
                loan_id=loan.id,
                user_id=user.id,
                amount=item["amount"],
            ).first()
            if exists:
                self.summary.append(f"exists: loan transaction {item['loan_no']}->{user.user_name}")
                continue

            self.storage.new(
                LoanRequestTransaction(
                    loan_id=loan.id,
                    user_id=user.id,
                    amount=item["amount"],
                    dr_account_id=self.get_one(Account, account_name=item["dr_account"]).id,
                    cr_account_id=self.get_one(Account, account_name=item["cr_account"]).id,
                )
            )
            self.summary.append(f"created: loan transaction {item['loan_no']}->{user.user_name}")


def main():
    parser = argparse.ArgumentParser(description="Seed the MySQL database with dummy data for local development.")
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Only print the final success summary.",
    )
    args = parser.parse_args()

    try:
        summary = Seeder().run()
    except OperationalError as exc:
        raise SystemExit(
            "Unable to connect to the MySQL database. Set MYSQL_USER/MYSQL_PWD/MYSQL_HOST/MYSQL_DB "
            "for your local instance and ensure the server is running before seeding. "
            f"Original error: {exc}"
        ) from exc

    if not args.quiet:
        for line in summary:
            print(line)
    print(f"Dummy data ready. Demo login password for all seeded users: {DEMO_PASSWORD}")


if __name__ == "__main__":
    main()
