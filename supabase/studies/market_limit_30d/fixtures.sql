do $$
declare
  b jsonb:='{"ts":"100000","bids":[["49999","0.002"]],"asks":[["50001","0.0004"],["50002","0.1"]]}';
  e jsonb:=jsonb_set(b,'{ts}','"130000"');
  x record;
begin
  select * into strict x from nofomo_exec.model(b,e,'[]',true);
  if x.filled<>0 or x.a_eur<>50.0016 or x.rest_eur<>x.a_eur then raise exception 'market/depth'; end if;
  select * into strict x from nofomo_exec.model(b,e,
    '[{"side":"sell","px":"49999","sz":"0.0025","ts":"130000"},{"side":"sell","px":"49999","sz":"1","ts":"130001"}]',true);
  if x.filled<>0.0005 or x.b_eur<>24.9995 or x.rest_eur<>25.0006 then raise exception 'partial'; end if;
  select * into strict x from nofomo_exec.model(b,e,
    '[{"side":"buy","px":"50001","sz":"0.0014","ts":"100001"}]',false);
  if x.filled<>x.qty or x.rest_eur<>0 or x.b_eur<>50.001 then raise exception 'sell'; end if;
  select * into strict x from nofomo_exec.model(b,e,
    '[{"side":"sell","px":"49999","sz":"0.002","ts":"101000"},{"side":"sell","px":"49998","sz":"0.00095","ts":"102000"}]',true);
  if x.filled<>0.00095 or not x.dust or x.rest_eur is not null then raise exception 'dust'; end if;
  begin
    perform * from nofomo_exec.model(b,b,'[]',true);
    raise exception 'bad timing accepted';
  exception when others then if sqlerrm<>'bad book or timing' then raise; end if; end;
  begin
    perform nofomo_exec.sweep('[]',0.001,true);
    raise exception 'empty depth accepted';
  exception when others then if sqlerrm<>'insufficient depth' then raise; end if; end;
end $$;
select 'ok' fixture_status, has_schema_privilege('anon','nofomo_exec','usage') anon_access,
 has_schema_privilege('authenticated','nofomo_exec','usage') user_access;