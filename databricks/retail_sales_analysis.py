# Databricks notebook source
# Upload data/orders.csv to /FileStore/retail_sales/orders.csv before running.

# COMMAND ----------
from pyspark.sql import functions as F

csv_path = "/FileStore/retail_sales/orders.csv"
orders = (spark.read.option("header", True).option("inferSchema", True).csv(csv_path))

# COMMAND ----------
# Basic quality checks
display(orders.select(
    F.count("*").alias("rows"),
    F.countDistinct("customer_id").alias("distinct_customers"),
    F.countDistinct("order_id").alias("distinct_orders"),
    F.sum(F.when(F.col("quantity") <= 0, 1).otherwise(0)).alias("invalid_quantities"),
))

# COMMAND ----------
clean = (orders
    .withColumn("order_date", F.to_date("order_date"))
    .withColumn("quantity", F.col("quantity").cast("int"))
    .withColumn("unit_price", F.col("unit_price").cast("double"))
    .dropDuplicates(["order_id"])
    .filter(F.col("order_date").isNotNull() & (F.col("quantity") > 0) & (F.col("unit_price") >= 0))
    .withColumn("line_total", F.round(F.col("quantity") * F.col("unit_price"), 2)))

# COMMAND ----------
# Monthly revenue
monthly_revenue = (clean
    .withColumn("month", F.date_trunc("month", "order_date").cast("date"))
    .groupBy("month").agg(F.round(F.sum("line_total"), 2).alias("revenue"))
    .orderBy("month"))
display(monthly_revenue)

# COMMAND ----------
# Best selling products
top_products = (clean.groupBy("product_name", "category")
    .agg(F.sum("quantity").alias("units_sold"), F.round(F.sum("line_total"), 2).alias("revenue"))
    .orderBy(F.desc("revenue")))
display(top_products.limit(10))

# COMMAND ----------
# Repeat customers
repeat_customers = (clean.groupBy("customer_id", "customer_name", "region")
    .agg(F.countDistinct("order_id").alias("order_count"), F.round(F.sum("line_total"), 2).alias("lifetime_revenue"))
    .filter(F.col("order_count") > 1)
    .orderBy(F.desc("order_count"), F.desc("lifetime_revenue")))
display(repeat_customers)

# COMMAND ----------
# Revenue by region
display(clean.groupBy("region").agg(F.round(F.sum("line_total"), 2).alias("revenue")).orderBy(F.desc("revenue")))
