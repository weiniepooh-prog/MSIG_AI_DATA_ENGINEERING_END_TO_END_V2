"""KUNCI Latihan M1.4 — composite watermark (sama dengan logika msig_de/etl.py › extract)."""


def query_incremental(table: str, pk: str) -> str:
    # (updated_at, pk) > (:wm_ts, :wm_pk) = row-value comparison:
    #   updated_at > wm_ts, ATAU updated_at = wm_ts DAN pk > wm_pk  → ties tidak hilang, tidak dobel.
    # updated_at <= :upper → snapshot tetap walau source terus berubah selama extract.
    # ORDER BY updated_at, pk → urutan deterministik; baris terakhir = watermark baru.
    return f"""
        SELECT *
        FROM source.{table}
        WHERE (updated_at, {pk}) > (:wm_ts, :wm_pk)
          AND updated_at <= :upper
        ORDER BY updated_at, {pk}
    """
