# Finance Reconciliation Rules

## Accounts Payable Three-Way Match

Use invoice total, paid total, purchase-order status, and variance.

- Variance = invoice total minus paid total.
- If purchase-order status is missing, put the row on hold with red risk.
- If variance is within 0.01 of zero and the purchase order is matched, clear
  the row.
- If variance is positive, treat it as short-paid and route it to AP review.
- If variance is negative, treat it as overpaid and route it to controller
  recovery.

Source label: [Reconciliation Rules].

## Accrual Cutoff

Month-end accrual is based on the service month and whether the invoice is
already received.

- Accrue June services when the invoice has not been received.
- Do not accrue July services in the June close.
- Do not accrue invoices that are already in AP.
- Accrual amount equals the source amount for eligible June uninvoiced work.

Source label: [Close Policy].

## Expense Exception Review

Expense review uses category, receipt, amount, and manager approval.

- Gift cards are not reimbursable.
- Missing receipts are not reimbursable.
- Software above 500 without manager approval requires review and caps the
  reimbursable amount at 500.
- Otherwise reimburse the claimed amount when the receipt is present.

Source label: [Expense Policy].

## Cash Application

Cash application uses remittance presence, customer match, payment received, and
variance.

- Variance = invoice total minus payment received.
- Missing remittance goes to suspense.
- Positive variance is a partial payment and should apply the received amount.
- Negative variance is an overpayment and needs controller review.
- Zero variance with a customer match should clear and apply the full payment.

Source label: [Cash Application Rules].
