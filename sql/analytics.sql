-- Monthly revenue
SELECT date_trunc('month', order_date)::date AS month,
       round(sum(line_total), 2) AS revenue
FROM fact_sales
GROUP BY 1 ORDER BY 1;

-- Top products by revenue
SELECT product_name, sum(quantity) AS units_sold,
       round(sum(line_total), 2) AS revenue
FROM fact_sales
GROUP BY product_name ORDER BY revenue DESC LIMIT 10;

-- Repeat customers (more than one order)
SELECT customer_id, count(*) AS order_count,
       round(sum(line_total), 2) AS lifetime_revenue
FROM fact_sales
GROUP BY customer_id HAVING count(*) > 1
ORDER BY order_count DESC, lifetime_revenue DESC;

-- Revenue by region
SELECT c.region, round(sum(f.line_total), 2) AS revenue
FROM fact_sales f JOIN dim_customers c USING (customer_id)
GROUP BY c.region ORDER BY revenue DESC;
