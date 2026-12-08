"""
Download fct_daily_schedule_rt_operator_summary.
Compare to diagnostics sched/tu/vp counts.
"""

import google.auth
import pandas as pd
from cookbook_vars import GCS_FILE_PATH
from google.cloud import bigquery
from gtfs_curator_utils import bq_utils

credentials, _ = google.auth.default()
client = bigquery.Client(project="cal-itp-data-infra-staging", credentials=credentials)

if __name__ == "__main__":
    subset_dates = list(pd.date_range(start="2026-09-01", end="2026-10-31"))

    ## operator
    # 1. daily fact
    """
    bq_utils.download_table(
        "SELECT * FROM `cal-itp-data-infra-staging.tiffany_mart_gtfs.fct_daily_schedule_rt_operator_summary`",
        filter_dict={"service_date": subset_dates},
        output_path=f"{GCS_FILE_PATH}fct_daily_schedule_rt_operator_summary.parquet",
        client=client,
    )
    """
    bq_utils.download_table(
        "SELECT * FROM `cal-itp-data-infra-staging.tiffany_mart_gtfs_quality.diag_operator_counts`",
        filter_dict={"service_date": subset_dates},
        output_path=f"{GCS_FILE_PATH}diag_operator_counts.parquet",
        client=client,
    )
