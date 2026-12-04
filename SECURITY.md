# Security policy

## Reporting

Email security concerns to work.arvhaz@gmail.com with the affected module and a reproduction. Do not attach real customer exports, settlement files, ad-account data, or access tokens.

## Scope

The public repository runs a local deterministic workspace. It does not require live ad-platform, marketplace, or finance credentials. Any live deployment must add authenticated workspace access, tenant isolation, encrypted artifact storage, retention rules, and append-only audit review before handling customer data.

## Boundary

Reconciliation and allocation logic can prevent inconsistent numbers from being hidden, but it cannot prove that source exports are accurate or that a budget change is commercially correct.
