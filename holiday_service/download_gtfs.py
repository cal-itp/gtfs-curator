from gtfs_curator_utils import bq_utils
from utils import GCS_FILE_PATH

# https://github.com/cal-itp/data-analyses/blob/main/holiday_service_research/holiday_service_mismatch.sql#L81
holiday_dates_dict = {
    "veterans_day": "2026-11-11",
    "nov_saturday_comparison": "2026-11-14",
    "nov_sunday_comparison": "2026-11-15",
    "thanksgiving": "2026-11-26",
    "day_after_thanksgiving": "2026-11-27",
    "nov_wednesday_comparison": "2026-11-18",  # Wed the week before thanksgiving
    "dec_saturday_comparison": "2026-12-12",
    "dec_sunday_comparison": "2026-12-23",
    "dec_wednesday_comparison": "2026-12-16",  # Wed the week before Christmas
    "christmas_eve": "2026-12-24",
    "christmas": "2026-12-25",
    "new_years_eve": "2026-12-31",
    "new_years": "2027-01-01",
}

holiday_dates = list(holiday_dates_dict.values())

holiday_dates_2025 = [
    "2025-11-11",
    "2025-11-15",  # Sat
    "2025-11-16",  # Sun
    "2025-11-19",  # Wed the week before thanksgiving
    "2025-11-27",
    "2025-11-28",
    "2025-12-13",  # Sat
    "2025-12-14",  # Sun
    "2025-12-17",  # Wed the week before Christmas
    "2025-12-24",
    "2025-12-25",
    "2025-12-31",
    "2026-01-01",
]


if __name__ == "__main__":
    year = "2026"
    '''
    bq_utils.download_table(
        sql_query="""
            SELECT *
            FROM `cal-itp-data-infra.mart_gtfs.fct_daily_schedule_rt_operator_summary`
        """,
        filter_dict={"service_date": holiday_dates},
        output_path=f"{GCS_FILE_PATH}holidays_{year}.parquet",
    )
    
    feeds_df = pd.read_parquet(
        f"{GCS_FILE_PATH}holidays_{year}.parquet",
        filesystem=gcsfs.GCSFileSystem(),
        columns=["feed_key", "_feed_valid_from"],
    ).drop_duplicates()

    feed_valid_list = [
        pd.to_datetime(c).date().isoformat() for c in feeds_df._feed_valid_from.unique()
    ]
    
    bq_utils.download_table(
        sql_query="""
            SELECT 
                feed_key,
                _feed_valid_from,
                shape_id,
                key AS shape_array_key,
                pt_array
            FROM `cal-itp-data-infra.mart_gtfs.dim_shapes_arrays`
        """,
        filter_dict={
            "_feed_valid_from": [feed_valid_list],
            "feed_key": feeds_df.feed_key.unique().tolist(),
        },
        output_path=f"{GCS_FILE_PATH}dim_shapes_arrays_{year}.parquet",
    )
    

    bq_utils.download_table(
        """
        SELECT *
        FROM `cal-itp-data-infra.mart_gtfs.fct_daily_service_alerts`
        """,
        filter_dict={"active_date": holiday_dates},
        output_path=f"{GCS_FILE_PATH}fct_daily_service_alerts_holidays_{year}.parquet",
    )
    '''
    bq_utils.download_table(
        """
        SELECT
            schedule_gtfs_dataset_name,
            analysis_name,
            caltrans_district_full
        FROM `cal-itp-data-infra.mart_transit_database.bridge_gtfs_analysis_name_x_ntd`
        GROUP BY 1, 2, 3
        """,
        filter_dict={},
        output_path=f"{GCS_FILE_PATH}bridge_gtfs_analysis_name.parquet",
    )
