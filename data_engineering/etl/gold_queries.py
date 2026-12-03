LOCALITY_SUMMARY_SQL = "SELECT locality_id, SUM(total_consumption_liters) AS total_l FROM intelligence_goldconsumptionaggregate GROUP BY locality_id ORDER BY total_l DESC"
