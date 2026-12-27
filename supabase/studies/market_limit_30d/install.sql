create extension if not exists pg_cron with schema pg_catalog;
grant usage on schema cron to postgres;
-- NOFOMO execution study. No exchange credentials or order API.
create schema nofomo_exec;
revoke all on schema nofomo_exec from public, anon, authenticated, service_role;
create table nofomo_exec.run (
  singleton boolean primary key default true check(singleton),
  starts timestamptz not null,
  ends timestamptz not null,
  check(ends-starts = interval '720 hours')
);
create table nofomo_exec.samples (
  slot int primary key check(slot between 0 and 1439),
  observed timestamptz not null default clock_timestamp(),
  opening jsonb, closing jsonb, tape jsonb, error text,
  check(error is not null or (opening is not null and closing is not null and tape is not null))
);
alter table nofomo_exec.run enable row level security;
alter table nofomo_exec.samples enable row level security;
-- An empty table means that no personal fee has been verified.
create table nofomo_exec.rates (
  effective timestamptz primary key, maker numeric not null, taker numeric not null,
  evidence text not null check(length(trim(evidence))>0),
  check(maker between -0.01 and 0.01 and taker between 0 and 0.01)
);
alter table nofomo_exec.rates enable row level security;

-- Return total EUR paid/received for the same BTC size on each path.
create function nofomo_exec.sweep(levels jsonb, qty numeric, buy boolean)
returns numeric language plpgsql immutable strict set search_path=pg_catalog as $$
declare p numeric; q numeric; prev numeric; cost numeric:=0; rowdata jsonb;
begin
  if qty < 0 then raise exception 'negative size'; end if;
  if qty = 0 then return 0; end if;
  for rowdata in select value from jsonb_array_elements(levels) loop
    p:=(rowdata->>0)::numeric; q:=(rowdata->>1)::numeric;
    if p is null or q is null or p<=0 or q<=0 or p >= 'Infinity'::numeric or q >= 'Infinity'::numeric
       or (buy and p<=prev) or (not buy and p>=prev) then raise exception 'bad depth'; end if;
    prev:=p;
    cost:=cost+p*least(q,qty);
    qty:=qty-least(q,qty);
    if qty=0 then return cost; end if;
  end loop;
  raise exception 'insufficient depth';
end $$;

create function nofomo_exec.model(b0 jsonb,b1 jsonb,prints jsonb,buy boolean)
returns table(qty numeric,mid numeric,lim numeric,a_eur numeric,filled numeric,
              b_eur numeric,rest_eur numeric,mark numeric,dust boolean)
language plpgsql immutable strict set search_path=pg_catalog as $$
declare
  same_side text:=case when buy then 'bids' else 'asks' end;
  other_side text:=case when buy then 'asks' else 'bids' end;
  ahead numeric; flow numeric; beyond numeric; dt bigint;
begin
  dt:=(b1->>'ts')::bigint-(b0->>'ts')::bigint;
  lim:=(b0->same_side->0->>0)::numeric;
  ahead:=(b0->same_side->0->>1)::numeric;
  mid:= (lim+(b0->other_side->0->>0)::numeric)/2;
  mark:= ((b1->'asks'->0->>0)::numeric+(b1->'bids'->0->>0)::numeric)/2;
  if dt is null or dt not between 30000 and 32000 or mid is null or mark is null
     or ahead is null or ahead<=0 or lim<=0 or mid<=0 or mark<=0
     or (b0->'asks'->0->>0)::numeric <= (b0->'bids'->0->>0)::numeric
     or (b1->'asks'->0->>0)::numeric <= (b1->'bids'->0->>0)::numeric
  then raise exception 'bad book or timing'; end if;
  qty:=trunc(50/mid,8);
  if qty<0.0001 then raise exception 'below minimum'; end if;
  a_eur:=nofomo_exec.sweep(b0->other_side,qty,buy);
  -- Ignore cancellations ahead. Trades through the limit consume the queue
  -- but can only fill up to the actual volume that traded beyond it.
  select coalesce(sum(v) filter(where price=lim),0),
         coalesce(sum(v) filter(where case when buy then price<lim else price>lim end),0)
    into flow,beyond from (
      select (x->>'px')::numeric price,(x->>'sz')::numeric v
      from jsonb_array_elements(prints) x
      where x->>'side'=case when buy then 'sell' else 'buy' end
        and (x->>'ts')::bigint > (b0->>'ts')::bigint
        and (x->>'ts')::bigint <= (b0->>'ts')::bigint+30000
    ) p;
  filled:=least(qty,greatest(0,flow-ahead)+beyond);
  b_eur:=filled*lim;
  dust:=qty-filled>0 and qty-filled<0.0001;
  rest_eur:=case when dust then null else nofomo_exec.sweep(b1->other_side,qty-filled,buy) end;
  return next;
end $$;
-- Fixed allowlist, no dynamic URL or account credentials.
create function nofomo_exec.read_okx(kind text) returns jsonb
language plpgsql volatile set search_path=pg_catalog,extensions as $$
declare url text; r record; payload jsonb;
begin
  url:=case kind
    when 'book' then 'https://www.okx.com/api/v5/market/books?instId=BTC-EUR&sz=20'
    when 'tape' then 'https://www.okx.com/api/v5/market/trades?instId=BTC-EUR&limit=500'
    when 'spot' then 'https://www.okx.com/api/v5/public/instruments?instType=SPOT&instId=BTC-EUR'
  end;
  if url is null then raise exception 'unsupported feed'; end if;
  select status,content into r from extensions.http_get(url);
  if r.status is distinct from 200 then raise exception 'HTTP %',r.status; end if;
  payload:=r.content::jsonb;
  if payload->>'code' is distinct from '0' or jsonb_array_length(payload->'data') is null
     or jsonb_array_length(payload->'data')=0 then raise exception 'empty or invalid feed'; end if;
  if kind='tape' then return payload->'data'; end if;
  payload:=payload->'data'->0;
  if kind='book' and (payload->>'ts' is null or
      extract(epoch from clock_timestamp())*1000-(payload->>'ts')::bigint not between -200 and 2000)
    then raise exception 'stale book'; end if;
  return payload;
end $$;

create function nofomo_exec.capture() returns void
language plpgsql volatile set search_path=pg_catalog as $$
declare start_at timestamptz; stop_at timestamptz; k int; b0 jsonb; b1 jsonb;
  t0 bigint; tr jsonb; p jsonb; info jsonb; n int; earliest bigint;
begin
  if not pg_try_advisory_xact_lock(711339,3027) then return; end if;
  select starts,ends into strict start_at,stop_at from nofomo_exec.run;
  if clock_timestamp()>=stop_at then
    perform cron.unschedule('nofomo_btc_eur_30d_v1');
    return;
  end if;
  if clock_timestamp()<start_at then return; end if;
  k:=floor(extract(epoch from clock_timestamp()-start_at)/1800);
  if exists(select from nofomo_exec.samples where slot=k) then return; end if;
  begin
    if clock_timestamp()>start_at+k*interval '30 min'+interval '20 sec' then
      raise exception 'late slot';
    end if;
    info:=nofomo_exec.read_okx('spot');
    if (info->>'state'='live' and info->>'instId'='BTC-EUR'
      and (info->>'lotSz')::numeric=0.00000001 and (info->>'minSz')::numeric=0.0001
      and (info->>'tickSz')::numeric=0.1) is not true then raise exception 'instrument changed'; end if;
    b0:=nofomo_exec.read_okx('book');
    t0:=(b0->>'ts')::bigint;
    perform pg_sleep(greatest(0,(t0+30100)/1000.0-extract(epoch from clock_timestamp())));
    b1:=nofomo_exec.read_okx('book');
    if (b1->>'ts')::bigint<t0+30000 then
      perform pg_sleep(0.25);
      b1:=nofomo_exec.read_okx('book');
    end if;
    perform pg_sleep(1);
    tr:=nofomo_exec.read_okx('tape');
    select min((x->>'ts')::bigint),count(distinct x->>'tradeId') into earliest,n
      from jsonb_array_elements(tr) x;
    if earliest is null or earliest>t0 or n<>jsonb_array_length(tr) or exists(
      select from jsonb_array_elements(tr) x where
      (x->>'instId'='BTC-EUR' and x->>'side' in ('sell','buy')
       and x->>'ts' is not null and (x->>'px')::numeric>0 and (x->>'sz')::numeric>0
       and (x->>'px')::numeric<'Infinity'::numeric and (x->>'sz')::numeric<'Infinity'::numeric) is not true)
      then raise exception 'invalid or truncated tape'; end if;
    select coalesce(jsonb_agg(x order by (x->>'ts')::bigint),'[]') into p
      from jsonb_array_elements(tr) x where (x->>'ts')::bigint between t0+1 and t0+30000;
    perform * from nofomo_exec.model(b0,b1,p,true);
    perform * from nofomo_exec.model(b0,b1,p,false);
    insert into nofomo_exec.samples(slot,opening,closing,tape) values(k,b0,b1,p);
  exception when others then
    insert into nofomo_exec.samples(slot,opening,closing,tape,error)
      values(k,b0,b1,p,sqlstate||' '||left(sqlerrm,160));
  end;
end $$;
create view nofomo_exec.comparison with (security_invoker=true) as
with inputs as (
 select s.slot,s.observed,d.buy,d.sign,m.*,f.profile,f.maker,f.taker
 from nofomo_exec.samples s
 cross join (values(true,1),(false,-1)) d(buy,sign)
 cross join lateral nofomo_exec.model(s.opening,s.closing,s.tape,d.buy) m
 cross join lateral (
    select 'illustration_eea_spot'::text profile,0.001::numeric maker,0.002::numeric taker
    union all
    select 'account',r.maker,r.taker from (
      select * from nofomo_exec.rates
      where effective<=to_timestamp((s.opening->>'ts')::bigint/1000.0)
      order by effective desc limit 1
    ) r
 ) f where s.error is null
), costs as (
 select *,sign*(a_eur-mid*qty)+a_eur*taker a_cost,
   sign*(b_eur-mid*filled)+b_eur*maker b_executed_cost,
   sign*(mark-mid)*(qty-filled) missed_move,
   sign*(b_eur+rest_eur-mid*qty)+b_eur*maker+rest_eur*taker c_cost
 from inputs
)
select *,b_executed_cost+missed_move b_marked_cost,
  10000*(a_cost-c_cost)/(mid*qty) c_saving_bps,
  10000*(a_cost-b_executed_cost-missed_move)/(mid*qty) b_marked_saving_bps
from costs;
create view nofomo_exec.health with (security_invoker=true) as
select starts,ends,clock_timestamp()>=ends as ended,
  count(slot) as attempted,count(slot) filter(where error is null) as valid,
  count(error) as invalid, max(observed) as latest,
  (select count(*) from nofomo_exec.rates) as fee_records
from nofomo_exec.run left join nofomo_exec.samples on true group by starts,ends;
revoke all on all tables in schema nofomo_exec from public, anon, authenticated, service_role;
revoke all on all functions in schema nofomo_exec from public, anon, authenticated, service_role;
