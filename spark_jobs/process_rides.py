# spark_jobs/process_rides.py
import os
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, to_timestamp, hour, date_format, year, when, floor
from pyspark.sql.functions import count, avg

# Paths (relative to project root)
RAW_CSV = os.path.join('data', 'raw', 'rides.csv')
OUT_PARQUET = os.path.join('data', 'parquet', 'rides')         # full cleaned dataset
OUT_AGGS_DIR = os.path.join('data', 'parquet', 'aggregates')  # per-aggregate outputs

# Create Spark session
spark = SparkSession.builder.appName('cityride-processing').getOrCreate()

# Read CSV
df = spark.read.option('header', True).option('inferSchema', True).csv(RAW_CSV)

# Basic cleaning / types
df = df.withColumn('pickup_ts', to_timestamp(col('pickup_ts'))) \
       .withColumn('dropoff_ts', to_timestamp(col('dropoff_ts')))

# Derived columns
df = df.withColumn('hour_of_day', hour(col('pickup_ts'))) \
       .withColumn('pickup_date', date_format(col('pickup_ts'), 'yyyy-MM-dd')) \
       .withColumn('pickup_year', year(col('pickup_ts')))

# Ensure numeric types (some inferSchema variations)
df = df.withColumn('distance_km', col('distance_km').cast('double')) \
       .withColumn('fare', col('fare').cast('double')) \
       .withColumn('surge', col('surge').cast('int'))

# Write full parquet partitioned by year for faster reads
df.write.mode('overwrite').partitionBy('pickup_year').parquet(OUT_PARQUET)

# Create aggregates folder (overwrite)
def write_agg(df_obj, subpath):
    out = os.path.join(OUT_AGGS_DIR, subpath)
    df_obj.write.mode('overwrite').parquet(out)
    print(f'Wrote aggregate: {out}')

# 1) Hour-of-day vs number of rides
agg_hour = df.groupBy('hour_of_day').agg(count('*').alias('num_rides')).orderBy('hour_of_day')
write_agg(agg_hour, 'hourly')

# 2) Area-wise demand (pickup zone counts)
agg_zone = df.groupBy('pickup_zone').agg(count('*').alias('num_rides')).orderBy(col('num_rides').desc())
write_agg(agg_zone, 'zones')

# 3) Average fare vs distance (bucket by 2km bins)
df2 = df.withColumn('dist_bucket', floor(col('distance_km') / 2) * 2)
agg_fare = df2.groupBy('dist_bucket').agg(avg('fare').alias('avg_fare'), count('*').alias('cnt')).orderBy('dist_bucket')
write_agg(agg_fare, 'fare_distance')

# 4) Payment method split
agg_pay = df.groupBy('payment_method').agg(count('*').alias('num_rides')).orderBy(col('num_rides').desc())
write_agg(agg_pay, 'payment')

# 5) Surge vs normal rides
agg_surge = df.groupBy('surge').agg(count('*').alias('num_rides')).orderBy('surge')
write_agg(agg_surge, 'surge')

spark.stop()
print('Processing finished.')
