-----------------------------------------------------------
-- check 1: schedule_rt_trips -> operator 
-- do separately for schedule, tu, vp, then combine
-- this becomes fct_daily_schedule_rt_operator_summary
-----------------------------------------------------------
WITH sched_rt_trips AS (
    SELECT *
    FROM `cal-itp-data-infra-staging.tiffany_mart_gtfs.fct_daily_scheduled_rt_trips2`--{{ ref('fct_daily_scheduled_rt_trips') }}
),

sched_deduped AS (
    SELECT 
        -- identifiers available, changes across datasets
        service_date,
        feed_key,
        schedule_name,
        schedule_gtfs_dataset_key,
    
        route_id,
        direction_id,
    
        trip_instance_key,
        trip_id,
        
        --dim_shapes
        shape_id,
        shape_array_key,
        
        -- int__gtfs_schedule_stop_times_grouped / dim_stop_arrivals
        -- these we want totals
        num_stop_times,
        num_distinct_stops_served,
        
        is_gtfs_flex_trip,
        num_gtfs_flex_stop_times,
    
        is_entirely_demand_responsive_trip,
          
    FROM sched_rt_trips
    WHERE in_both = True OR in_sched_only = True 
    GROUP BY 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15
)
    
sched_deduped AS (
    SELECT 
        -- identifiers available, changes across datasets
        service_date,
        feed_key,
        schedule_name,
        schedule_gtfs_dataset_key,
    
        route_id,
        direction_id,
        route_key,

        trip_instance_key,
        trip_id,

        in_sched_only,
        in_both,
        

        --dim_shapes
        shape_id,
        shape_array_key,
        
        -- int__gtfs_schedule_stop_times_grouped / dim_stop_arrivals
        -- these we want totals
        num_stop_times,
        num_distinct_stops_served,
        
        is_gtfs_flex_trip,
        num_gtfs_flex_stop_times,
    
        is_entirely_demand_responsive_trip,
          
    FROM sched_rt_trips
    WHERE in_both = True OR in_sched_only = True 
    GROUP BY 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18
),
    
sched_counts AS (
    SELECT 
        -- identifiers available, changes across datasets
        service_date,
        feed_key,
        schedule_name,
        schedule_gtfs_dataset_key,
    
        COUNT(DISTINCT trip_instance_key WHERE in_both = True OR in_sched_only = True) AS trip_instance_key,
        COUNT(DISTINCT trip_id WHERE in_both = True OR in_sched_only = True) AS trip_id,
        
        -- dim_routes
        -- count distinct combinations of route_id and direction_id, and just route_id
        COUNT(DISTINCT route_id WHERE in_both = True OR in_sched_only = True) AS route_id,
        COUNT(DISTINCT CONCAT(route_id, CAST(direction_id AS STRING)) WHERE in_both = True OR in_sched_only = True) AS route_direction,
        COUNT(DISTINCT route_key WHERE in_both = True OR in_sched_only = True) AS route_key,
        
        --dim_shapes
        COUNT(DISTINCT shape_id WHERE in_both = True OR in_sched_only = True) AS shape_id,
        COUNT(DISTINCT shape_array_key WHERE in_both = True OR in_sched_only = True) AS shape_array_key,
        
        -- int__gtfs_schedule_stop_times_grouped / dim_stop_arrivals
        -- these we want totals
        SUM(IF(in_both = True OR in_sched_only = True, num_stop_times, 0)) AS num_stop_times,
        SUM(IF(in_both = True OR in_sched_only = True, num_distinct_stops_served, 0)) AS num_distinct_stops_served,
        
        COUNTIF((in_both = True OR in_sched_only = True) AND is_gtfs_flex_trip IS True) AS n_flex_trips,
        SUM(IF(in_both = True OR in_sched_only = True, num_gtfs_flex_stop_times, 0)) AS num_gtfs_flex_stop_times,
    
        COUNTIF((in_both = True OR in_sched_only = True) AND is_entirely_demand_responsive_trip IS True) AS n_demand_response_trips,

    FROM sched_deduped
    WHERE feed_key IS NOT NULL AND route_id IS NOT NULL AND in_both = True OR in_sched_only = True 

    GROUP BY 1, 2, 3, 4
)

tu_counts AS (
    SELECT
        service_date,
        schedule_gtfs_dataset_key,
        schedule_name,
        tu_name,

        COUNT(trip_instance_key WHERE in_both = True AND route_id IS NOT NULL) AS n_tu_trips_both,
        COUNT(trip_instance_key WHERE in_sched_only = True AND route_id IS NOT NULL) AS n_tu_trips_sched_only,
        COUNT(trip_instance_key WHERE in_rt_only = True AND route_id IS NOT NULL) AS n_tu_trips_rt_only,
    
        SUM(tu_num_distinct_updates WHERE in_rt_only = False AND route_id IS NOT NULL) AS tu_num_distinct_updates,
        SUM(tu_extract_duration_minutes WHERE in_rt_only = False AND route_id IS NOT NULL) AS tu_extract_duration_minutes
    FROM sched_rt_trips
    WHERE appeared_in_tu = True AND feed_key IS NOT NULL
    GROUP BY 1, 2, 3, 4
)    

vp_counts AS (
    SELECT
        service_date,
        schedule_gtfs_dataset_key,
        schedule_name,
        vp_name,
    
        COUNT(trip_instance_key WHERE in_both = True AND route_id IS NOT NULL) AS n_vp_trips_both,
        COUNT(trip_instance_key WHERE in_sched_only = True AND route_id IS NOT NULL) AS n_vp_trips_sched_only,
        COUNT(trip_instance_key WHERE in_rt_only = True AND route_id IS NOT NULL) AS n_vp_trips_rt_only,

        SUM(vp_num_distinct_updates WHERE in_rt_only = False AND route_id IS NOT NULL) AS vp_num_distinct_updates,
        SUM(vp_extract_duration_minutes WHERE in_rt_only = False AND route_id IS NOT NULL) AS vp_extract_duration_minutes

    FROM sched_rt_trips
    WHERE appeared_in_vp = True AND feed_key IS NOT NULL
    GROUP BY 1, 2, 3, 4
)  