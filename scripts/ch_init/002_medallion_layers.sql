CREATE OR REPLACE VIEW ecommerce_olap.silver_orders AS
SELECT
    o.order_id,
    o.customer_id,
    o.product_id,
    o.quantity,
    o.unit_price,
    round(o.quantity * o.unit_price, 2) AS order_amount_orig,
    o.currency,
    coalesce(fx.rate, 1.0) AS fx_rate_to_usd,
    round((o.quantity * o.unit_price) / coalesce(fx.rate, 1.0), 2) AS order_amount_usd,
    o.status,
    o.event_date,
    o.event_ts
FROM ecommerce_olap.raw_orders AS o FINAL
LEFT JOIN ecommerce_olap.raw_fx_rates AS fx FINAL
    ON o.event_date = fx.rate_date
   AND o.currency = fx.target_currency;

CREATE OR REPLACE VIEW ecommerce_olap.gold_daily_revenue AS
SELECT
    event_date,
    currency,
    status,
    count() AS orders_count,
    sum(quantity) AS items_sold,
    round(sum(order_amount_usd), 2) AS revenue_usd,
    round(avg(order_amount_usd), 2) AS avg_order_value_usd
FROM ecommerce_olap.silver_orders
GROUP BY event_date, currency, status
ORDER BY event_date DESC, revenue_usd DESC;