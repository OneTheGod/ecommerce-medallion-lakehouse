select
    rate_date,
    base_currency,
    target_currency,
    rate,
    fetched_at
from {{ source('ecommerce_olap', 'raw_fx_rates') }} final