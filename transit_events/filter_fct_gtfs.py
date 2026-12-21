"""
GTFS Diagnostics

use cases:
- one operator, which feed? which feed_keys?
- Culver City missing
- Santa Barbara arrivals look too high
- OCTA incorrectly parsed
"""

import google.auth
import pandas as pd
import world_cup_vars as wc_vars
from google.cloud import bigquery_storage
from gtfs_curator_utils import bq_utils

GCS_FILE_PATH = wc_vars.GCS_FILE_PATH
credentials, _ = google.auth.default()
bqstorage_client = bigquery_storage.BigQueryReadClient(credentials=credentials)


def filter_fct_daily_schedule_rt_route_direction_summary(
    service_date_list: list,
) -> pd.DataFrame:

    daily_route_query = """
        SELECT
            *
        FROM `cal-itp-data-infra.mart_gtfs.fct_daily_schedule_rt_route_direction_summary`
    """

    bq_utils.download_table(
        daily_route_query,
        filter_dict={"service_date": service_date_list},
        output_path=f"{GCS_FILE_PATH}fct_daily_schedule_rt_route_direction_summary_{wc_vars.event_name}.parquet",
        bqstorage_client=bqstorage_client,
    )

    return


def filter_fct_daily_scheduled_stops(
    service_date_list: list, feed_key_list: list
) -> pd.DataFrame:

    daily_stops_query = """
        SELECT
            *
        FROM `cal-itp-data-infra.mart_gtfs.fct_daily_scheduled_stops`
    """

    bq_utils.download_table(
        daily_stops_query,
        filter_dict={"service_date": service_date_list, "feed_key": feed_key_list},
        geography_column="pt_geom",
        output_path=f"{GCS_FILE_PATH}fct_daily_scheduled_stops_{wc_vars.event_name}.parquet",
        bqstorage_client=bqstorage_client,
    )

    return


def filter_fct_service_alerts_trip_summaries(
    service_date_list: list,
    # sa_base64_url_list: list # this has to be known ahead of time
) -> pd.DataFrame:

    query = """
        SELECT
            *
        FROM `cal-itp-data-infra.mart_gtfs.fct_service_alerts_trip_summaries`
    """
    # maybe put UNNEST(@sa_base64_url_list) once we know
    bq_utils.download_table(
        query,
        filter_dict={
            "service_date": service_date_list
        },  # need to have sa_base64_url_list because table is clutsered by base64_url
        output_path=f"{GCS_FILE_PATH}fct_daily_service_alerts_trip_summaries_{wc_vars.event_name}.parquet",
    )
    return


def filter_fct_daily_service_alerts(
    active_date_list: list,  # sa_base64_url_list: list
) -> pd.DataFrame:

    query = """
        SELECT
            *
        FROM `cal-itp-data-infra.mart_gtfs.fct_daily_service_alerts`
    """
    bq_utils.download_table(
        query,
        filter_dict={
            "active_date": active_date_list
        },  # need to have sa_base64_url_list because table is clutsered by base64_url
        output_path=f"{GCS_FILE_PATH}fct_daily_service_alerts_{wc_vars.event_name}.parquet",
    )

    return


if __name__ == "__main__":
    # (3) `fct_daily_schedule_rt_route_direction_summary` and explore and figure out routes

    filter_fct_daily_schedule_rt_route_direction_summary(wc_vars.event_date_range)
    """
    # (4) fct_daily_scheduled_stops
    # filter by service_date and feed_key
    subset_feed_keys = (
        pd.read_parquet(
            f"{GCS_FILE_PATH}feeds_{wc_vars.event_name}.parquet",
            filesystem=gcsfs.GCSFileSystem(),
        )
        .feed_key.unique()
        .tolist()
    )

    filter_fct_daily_scheduled_stops(wc_vars.event_date_range, subset_feed_keys)

    
    # (5) fct_service_alerts_trip_summaries
    # filter by service_date and sa_base64_url
    filter_fct_service_alerts_trip_summaries(
        # subset_sa_urls,
        wc_vars.event_date_range
    )

    # (6) fct_daily_service_alerts
    # filter by service_date and sa_base64_url
    filter_fct_daily_service_alerts(
        wc_vars.event_date_range
    )
    """
