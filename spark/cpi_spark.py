from pyspark.sql import SparkSession, functions as F

spark = SparkSession.builder.appName("cpi").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

df = spark.read.parquet("/work/cpi.parquet")
df.printSchema()
print("Jumlah baris:", df.count())

(df.filter(F.col("division") == "overall")
   .groupBy("state")
   .agg(F.round(F.avg("index"), 1).alias("purata"))
   .orderBy(F.desc("purata"))
   .show(16))

spark.stop()
