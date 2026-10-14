CREATE OR REPLACE TABLE `{destination_table}`
AS
WITH marked_events AS (
    SELECT
        sequence_id,
        minute,
        second,
        endX,
        endY,
        team,
        player,
        event,
        outcome,
        CASE
            WHEN event IN ('SubstitutionOn', 'SubstitutionOff', 'Goal', 'Start') THEN 1
            ELSE 0
        END AS is_trigger
    FROM `{source_table}`
),
frame_starts AS (
    SELECT
        *,
        CASE
            WHEN is_trigger = 1 AND LAG(is_trigger, 1, 0) OVER (ORDER BY sequence_id) = 0 THEN 1
            ELSE 0
        END AS is_new_frame
    FROM marked_events
)
SELECT
    *,
    SUM(is_new_frame) OVER (
        ORDER BY sequence_id
    ) AS section_frame_id
FROM frame_starts
ORDER BY sequence_id;
