def handler(event, context):
    idx = float(event["index"])
    lepas = float(event["index_lepas"])
    pct = round((idx - lepas) / lepas * 100, 2)
    if idx > lepas:
        arah = "naik"
    elif idx < lepas:
        arah = "turun"
    else:
        arah = "sama"
    return {"peratus_ubah": pct, "arah": arah}
