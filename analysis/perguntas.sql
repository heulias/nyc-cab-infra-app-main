/*
2. Qual a média de valor total (total\_amount) recebido em um mês
considerando todos os yellow táxis da frota?

*/

SELECT date_format(pickup_ts, 'yyyy-MM') month,
       AVG(total_amount) avg_total_amount
FROM yellow_taxi_spec
WHERE taxi_type = 'yellow'
GROUP BY date_format(pickup_ts, 'yyyy-MM')
ORDER BY month;
-- premissa que considerei: nao ter duplicados.
/*

3. Qual a média de passageiros (passenger\_count) por cada hora do dia
que pegaram táxi no mês de maio considerando todos os táxis da
frota?
*/

SELECT hour(
pickup_ts) hour_of_day,
       AVG(passenger_count) avg_passengers
FROM yellow_taxi_spec
WHERE pickup_ts between TIMESTAMP '2023-05-01 00:00:00' and  TIMESTAMP '2023-06-01 00:00:00'
GROUP BY hour(pickup_ts)
ORDER BY hour_of_day;