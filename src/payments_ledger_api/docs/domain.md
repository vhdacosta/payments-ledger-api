# Domain
## Overview
A double-entry accounting ledger API that simulates a mini payment processor. It records payments, refunds, fees, and settlements using immutable ledger entries.

## Actors
- **Merchant:** creates and views their own payments.
- **Administrator:** can do everything, including refunds.
- **Analyst:** views payments, ledger entries, and balances, with no write permission.
- **End customer:** appears as the payer, with no access to the API.

## Glossary
- **Accounts:** container of value in the ledger, such as platform cash, merchant account or platform's fee account. Accounts have a direction (debit or credit). Balance is not stored by hand, but computed from ledger entries.
- **Payment:** business object that represents a charge from a customer to a merchant. Has an amount, status and external ID. Payment with a status that moves money produces a transaction.
- **Transaction:** group of entries that moves money between accounts. Its debits equal its credits.
- **Ledger entry:** immutable debit or credit line on one account, belonging to a transaction.
- **Fee:** cost of the payment, the merchant receives the base amount minus the fee, and the fee goes to the platform fees account. Refunds return the fee. Fee: 1.19% with a minimum of R$ 0.50, based on Stripe Brazil's public Pix pricing.
- **Settlement:** Payout of the cash amount in the merchant account.
- **Idempotency key:** Key to identify different transactions and not allow double transaction entries to flood the system.

## Example
Base amount: R$ 100.00
Fee: 1.19% of the base amount, rounded to 2 decimals = R$ 1.19
Merchant receives: R$ 100.00 - R$ 1.19 = R$ 98.81

### 1. Capture (transaction T1)

| Entry     | Account          | Debit      | Credit     |
| --------- | ---------------- | ---------- | ---------- |
| 1         | Platform cash    | 100.00     |            |
| 2         | Merchant account |            | 98.81      |
| 3         | Platform fees    |            | 1.19       |
| **Total** |                  | **100.00** | **100.00** |

### 2. Full refund (transaction T2, reversal of T1)

| Entry     | Account          | Debit      | Credit     |
| --------- | ---------------- | ---------- | ---------- |
| 4         | Merchant account | 98.81      |            |
| 5         | Platform fees    | 1.19       |            |
| 6         | Platform cash    |            | 100.00     |
| **Total** |                  | **100.00** | **100.00** |

### 3. Settlement (payout to the merchant, after T1 and without T2)

| Entry     | Account          | Debit     | Credit    |
| --------- | ---------------- | --------- | --------- |
| 7         | Merchant account | 98.81     |           |
| 8         | Platform cash    |           | 98.81     |
| **Total** |                  | **98.81** | **98.81** |

## Invariants
- Ledger entries are immutable (append-only).
- Balance comes from entries, never edited.
- Amounts are stored as NUMERIC(19,4), handled as Decimal in code and serialized as strings in the API. All amounts are in BRL.
- A refund adds reversal entries and deletes nothing.
- One idempotency key produces one result.
- A payment only follows valid state transitions.
- Entries must balance, sum of all debits must equal the sum of all the credits.
- An account balance never goes below zero.
- Only a captured payment can be refunded.

## Payment State Diagram

```mermaid
stateDiagram-v2
    [*] --> created
    created --> authorized
    created --> failed
    authorized --> captured
    authorized --> failed
    captured --> refunded
    captured --> settled
    refunded --> [*]
    settled --> [*]
    failed --> [*]
```

**Rules:**
- `failed` can only happen from `created` or `authorized`, and no money moves.
- `captured` creates the capture transaction (T1).
- From `captured`, a payment goes to either `refunded` (a reversal transaction) or `settled` (a payout transaction), never both.
- `refunded`, `settled`, and `failed` are final states.

## Out of Scope
Refunds after settlement, Multi-currency, installments, chargebacks, partial refunds, fraud checks, and card payments.
