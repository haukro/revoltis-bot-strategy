-- Explicit one-time activation. Not part of migrations. A second activation fails.
with plan as (
 select date_trunc('minute',clock_timestamp()+interval '80 seconds') as t
), activated as (
 insert into nofomo_exec.run(starts,ends) select t,t+interval '720 hours' from plan
 returning starts,ends,extract(minute from starts at time zone 'UTC')::int%30 as m
)
select starts,ends,cron.schedule('nofomo_btc_eur_30d_v1',
  format('%s,%s * * * *',m,m+30),'select nofomo_exec.capture()') as jobid from activated;