# Warehouse Schema Cards

This is synthetic proof material. Cite it as `[Schema Card]`.

## Product Activation

`users`

| column | type | meaning |
|---|---|---|
| user_id | integer | unique user |
| signup_date | text | ISO date |
| channel | text | acquisition channel |

`events`

| column | type | meaning |
|---|---|---|
| user_id | integer | user id |
| event_name | text | event name |
| event_date | text | ISO date |

Activation task rule:

- Filter signups by signup date.
- Activated means `created_project` within seven days of signup.
- Group by channel.

## Subscription Revenue

`subscriptions`

| column | type | meaning |
|---|---|---|
| account_id | integer | account |
| plan | text | starter, growth, or enterprise |
| channel | text | acquisition channel |

`invoices`

| column | type | meaning |
|---|---|---|
| account_id | integer | account |
| invoice_date | text | ISO date |
| gross_revenue | real | gross invoice value |
| refund_amount | real | refunded amount |

Revenue task rule:

- Net revenue is `gross_revenue - refund_amount`.
- Group by plan and channel when requested.

## Support Operations

`tickets`

| column | type | meaning |
|---|---|---|
| ticket_id | integer | ticket |
| team | text | support team |
| priority | text | priority |
| opened_at | text | ISO timestamp |
| closed_at | text | ISO timestamp |
| sla_hours | integer | allowed hours |

SLA task rule:

- Closed tickets have a non-null `closed_at`.
- A ticket breaches SLA when elapsed hours from opened to closed is greater than `sla_hours`.
- Group by team or priority when requested.

## Inventory Planning

`inventory`

| column | type | meaning |
|---|---|---|
| sku | text | stock keeping unit |
| category | text | product category |
| on_hand | integer | available units |
| avg_daily_demand | real | expected daily demand |
| lead_time_days | integer | replenishment lead time |

Inventory task rule:

- Days of cover is `on_hand / avg_daily_demand`.
- Reorder point is `avg_daily_demand * lead_time_days`.
- Flag a SKU when `on_hand < reorder_point`.
