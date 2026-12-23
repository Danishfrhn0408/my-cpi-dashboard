import duckdb
con = duckdb.connect("cpi.duckdb", read_only=True)
con.execute("""
    COPY (SELECT CAST(date AS DATE) AS date, state, division, "index" FROM cpi)
    TO 'cpi.parquet' (FORMAT parquet)
""")
con.close()
print("Siap: cpi.parquet")
