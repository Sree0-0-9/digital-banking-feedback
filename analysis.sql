-- Keep abstentions visible so reported volume reconciles to all feedback.
SELECT topic, period, count(*) AS reviews,
       sum(sentiment='Negative') AS negative,
       sum(sentiment='Positive') AS positive,
       sum(sentiment='Neutral') AS neutral,
       sum(manual) AS needs_check,
       sum(request) AS requests,
       sum(urgent) AS priority_review
FROM feedback
GROUP BY topic, period ORDER BY topic, period;
