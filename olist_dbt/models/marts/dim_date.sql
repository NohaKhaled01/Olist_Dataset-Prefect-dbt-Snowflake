with recursive date_range as (

    SELECT '2016-01-01'::DATE AS day_date
    
    UNION ALL
    
    SELECT DATEADD(day, 1, day_date)
    FROM date_range
    WHERE day_date < '2018-12-31'::DATE

),

final as (

    SELECT
        day_date,
        EXTRACT(year from day_date) as year,
        EXTRACT(quarter from day_date) as quarter,
        EXTRACT(month from day_date) as month,
        monthname(day_date) as month_name,
        EXTRACT(day from day_date) as day,
        
        EXTRACT(dayofweek from day_date) as day_number_of_week,
        dayname(day_date) as day_name_of_week,
        
        CASE 
            WHEN dayname(day_date) IN ('Sat', 'Sun') THEN true
            ELSE false
        END as is_weekend
    FROM date_range

)

SELECT *
FROM final