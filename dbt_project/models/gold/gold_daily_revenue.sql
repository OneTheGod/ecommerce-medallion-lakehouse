select
    event_date,
    currency,
    status,
    count() as orders_count,
    sum(quantity) as items_sold,
    round(sum(order_amount_usd), 2) as revenue_usd,
    round(avg(order_amount_usd), 2) as avg_order_value_usd
from {{ ref('silver_orders') }}
group by event_date, currency, status
order by event_date desc, revenue_usd desc