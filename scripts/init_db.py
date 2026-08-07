#!/usr/bin/env python
from pathlib import Path
from eth_pipeline.config import get_settings
from eth_pipeline.db.connection import connect
def main():
    with connect(get_settings()) as conn:
        for path in sorted(Path("sql").glob("*.sql")):
            if path.name=="004_grafana_reader.sql": continue
            conn.execute(path.read_text())
        conn.commit()
    print("Database schema initialized")
if __name__=="__main__": main()
