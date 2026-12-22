select
    o.order_id,
    o.customer_id,
    o.product_id,
    o.quantity,
    o.unit_price,
    round(o.quantity * o.unit_price, 2) as order_amount_orig,
    o.currency,
    coalesce(fx.rate, 1.0) as fx_rate_to_usd,
    round((o.quantity * o.unit_price) / coalesce(fx.rate, 1.0), 2) as order_amount_usd,
    o.status,
    o.event_date,
    o.event_ts
from {{ ref('stg_orders') }} as o
left join {{ ref('stg_fx_rates') }} as fx
    on o.event_date = fx.rate_date
   and o.currency = fx.target_currency