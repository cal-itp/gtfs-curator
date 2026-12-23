""" """

import gcsfs
import pandas as pd
from utils import GCS_FILE_PATH


def import_service_alerts(event_name: str):
    df = pd.read_parquet(
        f"{GCS_FILE_PATH}fct_daily_service_alerts_{event_name}.parquet",
        filesystem=gcsfs.GCSFileSystem(),
        columns=[
            "active_date",
            "base64_url",
            "header",
            "cause",
            "effect",
            "description",
        ],
    ).rename(columns={"base64_url": "sa_base64_url"})

    sa_base64_url_list = df.sa_base64_url.unique().tolist()

    quartet_crosswalk = (
        pd.read_parquet(
            "gs://calitp-analytics-data/data-analyses/gtfs_diagnostics/feed_with_quartet2.parquet",
            filesystem=gcsfs.GCSFileSystem(),
            filters=[[("sa_base64_url", "in", sa_base64_url_list)]],
            columns=["sa_base64_url", "service_alerts_gtfs_dataset_name"],
        )
        .drop_duplicates(subset="sa_base64_url")
        .reset_index(drop=True)
    )
    # without drop_duplicates on just sa_base64_url, we do get 1:m merge.
    # how to incorporate active_date within _valid_from/_valid_to?

    df2 = pd.merge(df, quartet_crosswalk, on="sa_base64_url", how="inner")

    df2 = df2.assign(header_desc=df.header.str.cat(df.description, sep=" ", na_rep=""))

    return df2
