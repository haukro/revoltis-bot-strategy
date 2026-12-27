-- Use only after the fixed window closes. One independent time slot
-- contributes two correlated sides, never count them as two samples.
select * from nofomo_exec.health;
select error,count(*) from nofomo_exec.samples where error is not null group by error;
select profile,buy,count(*) n,
  count(*) filter(where filled=qty) full_fills,
  count(*) filter(where filled>0 and filled<qty) partial_fills,
  count(*) filter(where filled=0) unfilled,
  count(*) filter(where dust) below_minimum,
  avg(filled/qty) fraction_done,
  avg(a_cost) market_cost_eur,
  avg(b_executed_cost) limit_executed_cost_eur,
  avg(missed_move) missed_move_eur,
  avg(b_marked_saving_bps) limit_marked_saving_bps,
  avg(c_saving_bps) fallback_saving_bps,
  percentile_cont(0.05) within group (order by c_saving_bps) fallback_p05_bps,
  avg(c_cost) fallback_cost_eur,
  avg(a_cost) filter(where not dust) paired_market_cost_eur
from nofomo_exec.comparison
where (select ended from nofomo_exec.health) group by profile,buy;
-- Matched, executable-sized observations for the primary comparison C vs A.
select profile,slot/48 as study_day,count(*)/2 as pairs,
       avg(c_saving_bps) mean_saving_bps
from nofomo_exec.comparison
where (select ended from nofomo_exec.health) and (profile,slot) in
  (select profile,slot from nofomo_exec.comparison group by profile,slot
   having count(c_saving_bps)=2)
group by profile,slot/48 order by profile,study_day;
