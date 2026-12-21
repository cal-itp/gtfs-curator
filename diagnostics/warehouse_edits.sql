--------------------------------------------------------------
-- (1) dim_provider_gtfs_data + dim_gtfs_datasets (tiffany_mart_transit_database.quartet)
-- get quartet with [quartet]_gtfs_dataset_key/name/source_record_id/base64_url
-- service alerts needs sa_base64_url
--------------------------------------------------------------
-- tiffany_mart_transit_database.dim_provider_gtfs_data_quartet
WITH dim_provider_gtfs_data AS (
    SELECT 
        schedule_gtfs_dataset_key,
        schedule_gtfs_dataset_name,
        schedule_source_record_id,

        service_alerts_gtfs_dataset_key,
        service_alerts_gtfs_dataset_name,
        service_alerts_source_record_id,
        
        trip_updates_gtfs_dataset_key,
        trip_updates_gtfs_dataset_name,
        trip_updates_source_record_id,
    
        vehicle_positions_gtfs_dataset_key,
        vehicle_positions_gtfs_dataset_name,
        vehicle_positions_source_record_id,

        _valid_from_service_date,
        _valid_to_service_date
    
    FROM `cal-itp-data-infra-staging.tiffany_mart_transit_database.dim_provider_gtfs_data` 
    WHERE COALESCE(schedule_gtfs_dataset_key, vehicle_positions_gtfs_dataset_key, trip_updates_gtfs_dataset_key, service_alerts_gtfs_dataset_key) IS NOT NULL -- remove if it's all nulls
    GROUP BY 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14
)


WITH dim_gtfs_datasets AS (
  SELECT
    key,
    base64_url,
  FROM `cal-itp-data-infra-staging.tiffany_mart_transit_database.dim_gtfs_datasets`
  GROUP BY 1, 2
),

dim_provider_gtfs_data AS (
  SELECT * 
  FROM `cal-itp-data-infra-staging.tiffany_mart_transit_database.dim_provider_gtfs_data_quartet`
),

dim_provider_gtfs_data2 AS (
  SELECT 
    dim_provider_gtfs_data.*,
    sched.base64_url AS schedule_base64_url,
    alerts.base64_url AS sa_base64_url,
    trip_updates.base64_url AS tu_base64_url,
    vehicle_positions.base64_url AS vp_base64_url

  FROM dim_provider_gtfs_data
  LEFT JOIN dim_gtfs_datasets AS sched
    ON dim_provider_gtfs_data.schedule_gtfs_dataset_key = sched.key
  LEFT JOIN dim_gtfs_datasets AS alerts
    ON dim_provider_gtfs_data.service_alerts_gtfs_dataset_key = alerts.key
  LEFT JOIN dim_gtfs_datasets AS trip_updates
    ON dim_provider_gtfs_data.trip_updates_gtfs_dataset_key = trip_updates.key  
  LEFT JOIN dim_gtfs_datasets AS vehicle_positions
    ON dim_provider_gtfs_data.vehicle_positions_gtfs_dataset_key = vehicle_positions.key  
)

SELECT * FROM dim_provider_gtfs_data2

--------------------------------------------------------------
-- add feed_key / _feed_valid_from to the quartet (then we can start search from anywhere)
-- tiffany_mart_gtfs.feeds_quartet
--------------------------------------------------------------
WITH dim_gtfs_datasets AS (
  SELECT
    key,
  FROM `cal-itp-data-infra-staging.tiffany_mart_transit_database.dim_gtfs_datasets`
  WHERE type = "schedule"
  GROUP BY 1
),

daily_feeds AS (
  SELECT 
    feed_key,
    gtfs_dataset_key,
    _feed_valid_from,
    MIN(date) AS service_date_start,
    MAX(date) AS service_date_end 
  FROM `cal-itp-data-infra-staging.tiffany_mart_gtfs.fct_daily_schedule_feeds`
  GROUP BY 1, 2, 3
),

dim_feeds_with_gtfs AS (
  SELECT
    daily_feeds.feed_key,
    dim_gtfs_datasets.key AS schedule_gtfs_dataset_key,
    daily_feeds._feed_valid_from,
    daily_feeds.service_date_start,
    daily_feeds.service_date_end,
  FROM daily_feeds
  INNER JOIN dim_gtfs_datasets
    ON daily_feeds.gtfs_dataset_key = dim_gtfs_datasets.key

)

SELECT * FROM dim_feeds_with_gtfs

--------------------------------------------------------------  
-- save as tiffany_mart_gtfs.quartet_by_feed_key
--------------------------------------------------------------    
quartet_by_feed_key AS (
    SELECT 
        feed_key,
        _feed_valid_from,
    
        schedule_gtfs_dataset_key,
        schedule_name,
        schedule_base64_url,
        schedule_source_record_id,

        sa_name,
        sa_gtfs_dataset_key,
        sa_base64_url,
        sa_source_record_id,

        tu_name,
        tu_gtfs_dataset_key,
        tu_base64_url,   
        tu_source_record_id,
    
        vp_name,
        vp_gtfs_dataset_key,
        vp_base64_url,
        vp_source_record_id,

        _valid_from_service_date,
        _valid_to_service_date

    FROM `cal-itp-data-infra-staging.tiffany_mart_transit_database.quartet`
    INNER JOIN dim_schedule_feeds?
)

SELECT * FROM quartet_by_feed_key