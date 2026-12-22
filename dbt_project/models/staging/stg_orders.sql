select
    order_id,
    customer_id,
    product_id,
    quantity,
    unit_price,
    currency,
    status,
    event_date,
    event_ts
from {{ source('ecommerce_olap', 'raw_orders') }} final