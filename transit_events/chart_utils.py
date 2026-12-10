import altair as alt
import pandas as pd


def event_date_rule_chart(list_of_dates: list):
    """
    add a vertical line for specific dates, get it formatted correctly for altair axis
    https://github.com/vega/altair/issues/2379
    """
    date_df = pd.DataFrame({"service_date": list_of_dates, "color": "gray"})

    date_df.service_date = pd.to_datetime(date_df.service_date).dt.normalize()

    rules = (
        alt.Chart(date_df)
        .mark_rule(strokeDash=[12, 6], size=2)
        .encode(x="service_date:T", color=alt.Color("color:N", scale=None))
    )
    return rules


def trip_chart_with_event_dates(
    trips_df: pd.DataFrame, list_of_dates: list, color_col: str = "schedule_name"
) -> alt.Chart:
    """
    instead of point=True, can set the fill to white.
    https://altair-viz.github.io/user_guide/marks/line.html
    """
    selection = alt.selection_point(fields=[color_col], bind="legend")

    if color_col == "schedule_name":
        color_title = "GTFS Schedule Name"
        color_scheme = "plasma"
    elif color_col == "route_name":
        color_title = "Route Name"
        color_scheme = "category20"

    trips_chart = (
        alt.Chart(trips_df)
        .mark_line(point=alt.OverlayMarkDef(filled=False, fill="white"))
        .encode(
            x=alt.X("service_date:T", title="date"),
            y=alt.Y("n_trips:Q", title="Daily Trips"),
            color=alt.Color(
                f"{color_col}:N",
                title=color_title,
                scale=alt.Scale(scheme=color_scheme),
            ),
            tooltip=["schedule_name", "service_date", color_col, "n_trips"],
            opacity=alt.when(selection).then(alt.value(1)).otherwise(alt.value(0.1)),
        )
        .interactive()
        .add_params(selection)
    )

    rules = event_date_rule_chart(list_of_dates)

    chart = trips_chart + rules

    return chart


def rt_completeness_with_event_dates(
    df: pd.DataFrame,
    metric_col: str,
    list_of_dates: list,
) -> alt.Chart:
    """
    Adapt a stripplot to work for tu/vp_messages_per_minute by service_date.
    Look at distribution of it for all operators at once.
    https://altair-viz.github.io/gallery/strip_plot_jitter.html
    """
    list_of_operators = sorted(df.schedule_name.unique())

    operator_dropdown = alt.binding_select(
        options=list_of_operators,
        name="GTFS Schedule: ",
    )

    dropdown_param = alt.selection_point(
        fields=["schedule_name"], value=list_of_operators[0], bind=operator_dropdown
    )

    selection = alt.selection_point(fields=["route_name"], bind="legend")

    rt_chart = (
        alt.Chart(df)
        .mark_circle(
            size=70,
            # yOffset=alt.expr('random() * 16 - 8')
        )
        .encode(
            x=alt.X("service_date:T", title="date"),
            y=alt.Y(f"{metric_col}:Q", title=f"{metric_col.replace('_', ' ').title()}"),
            color=alt.Color(
                "route_name:N",
                title="Route Name",
                scale=alt.Scale(scheme="category20"),
            ),
            tooltip=[
                "schedule_name",
                "service_date",
                "route_name",
                "direction_id",
                metric_col,
            ],
            opacity=alt.when(selection).then(alt.value(1)).otherwise(alt.value(0.1)),
        )
        .interactive()
        .add_params(selection, dropdown_param)
        .transform_filter(dropdown_param)
        # .transform_calculate(
        #    # Generate Gaussian jitter with a Box-Muller transform
        #    jitter="sqrt(-2*log(random()))*cos(2*PI*random())"
        # )
    )

    rules = event_date_rule_chart(list_of_dates)

    horiz_rule = (
        alt.Chart()
        .mark_rule(size=2)
        .encode(y=alt.Y(datum=2), color=alt.value("orange"))
    )

    chart = rt_chart + rules + horiz_rule

    return chart


def change_arrivals_by_operator(
    df: pd.DataFrame,
    one_operator: str,
    y_col: str,
) -> alt.Chart:

    # do aggregation here, to add a bit of buffer around x-axis edges
    operator_df = df[df.schedule_name == one_operator].reset_index(drop=True)

    metric_title = y_col.split("_")[0].title()

    # horiz bar chart, but stop_name as y-axis
    chart = (
        alt.Chart(operator_df)
        .mark_bar()
        .encode(
            x=alt.X(
                f"sum({y_col})",
                title=f"{metric_title} Service Change",
            ),
            y=alt.Y(
                "stop_name",
                title="Stop Name",  # sort="-x"
            ),
            color=alt.Color(
                "route_id_array:N", title="Routes", scale=alt.Scale(scheme="viridis")
            ),
            tooltip=[
                "schedule_name",
                "stop_name",
                "route_id_array",
                y_col,
                "n_stop_ids",
            ],
        )
        .interactive()
    )

    vertical_line = (
        alt.Chart()
        .mark_rule(strokeDash=[12, 6], size=2, color="gray")
        .encode(x=alt.datum(0))
    ).interactive()

    return chart + vertical_line


def weekday_weekend_chart_by_operator(
    df: pd.DataFrame,
    one_operator: str,
    weekday_col: str = "change_daily_arrivals_weekday",
    weekend_col: str = "change_daily_arrivals_weekend",
) -> alt.Chart:
    weekday_chart = change_arrivals_by_operator(
        df, one_operator, y_col=weekday_col
    ).properties(title="Weekday")

    weekend_chart = change_arrivals_by_operator(
        df, one_operator, y_col=weekend_col
    ).properties(title="Weekend")

    combined_chart = (
        alt.hconcat(weekday_chart, weekend_chart)
        .properties(
            title={
                "text": one_operator,
                "subtitle": "Sum of World Cup stop arrivals for routes with planned service changes vs regular service",
            }
        )
        .resolve_scale(y="shared", x="independent")
        .interactive()
    )

    return combined_chart


def arrivals_by_time_of_day_grouped_bar(
    df, time_of_day: str, day_type: str
) -> alt.Chart:
    """
    Grouped bar chart for one day_type-time-of-day combination (weekday am_peak, weekday pm_peak).
    y-axis = arrivals_per_hour
    x-axis = individual match dates + all non_event dates
    """
    selection = alt.selection_point(fields=["route_id_array"], bind="legend")

    chart = (
        alt.Chart(df[(df.time_of_day == time_of_day) & (df.day_type == day_type)])
        .mark_bar()
        .encode(
            x="service_date",
            y="arrivals_per_hour",
            color=alt.Color(
                "route_id_array:N",
                title="Route Name",
                scale=alt.Scale(
                    scheme="category20"
                ),  # same colorscale as operator charts for daily_trips by route
            ),
            opacity=alt.when(selection).then(alt.value(1)).otherwise(alt.value(0.2)),
            tooltip=[
                "service_date",
                "schedule_name",
                "day_type",
                "time_of_day",
                "arrivals_per_hour",
                "route_id_array",
            ],
        )
    )

    return chart
