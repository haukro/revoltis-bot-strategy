# NOFOMO · BTC/EUR execution comparison

Isolated research module for the existing Supabase database. Public OKX GET only. No account keys, trading routes, strategy changes, optimizer, paper orders, or wallet. This is separate from the closed strategy tests and H-2027-01.

## Operation

- The database needs extensions.http and pg_cron. Run install.sql once, then fixtures.sql. Neither starts collection. Only the operator's separate start.sql starts a single study. Do not replay on the active database.
- Read status with `select * from nofomo_exec.health`. Inspect failures with `select slot,error from nofomo_exec.samples where error is not null`. If needed, stop early with `select cron.unschedule('nofomo_btc_eur_30d_v1')`. Retain the data. Use report.sql at the end.
- Window is 720 hours from the first scheduled UTC minute, 48 non-overlapping slots per day. One cron session sleeps about 30 s each half-hour, with no locks on application tables. Duplicate slots are suppressed. At the end the job removes itself. No historical replacement or extension of missed slots.
- Only a database operator should record verified effective maker/taker rates as decimal fractions in nofomo_exec.rates. Include a short evidence description without customer identifiers. Never infer earlier effective dates from a later screenshot. Rate changes apply as of the opening timestamp. The illustrative 0.10%/0.20% profile is always separate. EUR equivalent fees are approximations, without exchange rounding or discounts.

## Method

One slot yields both hypothetical buy and sell, each targeting EUR 50 at the initial midpoint, rounded down to BTC lot size. The sides are correlated. Use the same BTC quantity for A, B and C. Check instrument rules, two fresh 20-level books and recent prints. Reject late starts, stale data and truncated windows. Archive window prints and both books. Only the tape inside (open, open+30s] counts. The fallback uses the first sampled book 30–32 s after the opening timestamp. This is a sampled study, not a continuous order stream.

- A immediately walks the opposite book.
- B joins the best same-side price behind displayed volume. Count opposite aggressors at that price after the queue, plus actual volume through the price, capped at target. Cancel remainder after 30 s. Report fill fraction, executed cost and midpoint movement on missed quantity separately. Marking is not a fill.
- C uses B plus market completion for the remainder. Below-minimum residuals are flagged and omitted from C, never rounded up. Report their count.
- Positive savings in basis points mean lower cost than A. Costs include spread and depth once via execution prices. Public prints cannot establish queue priority, hidden liquidity, delayed prints, cancellations, post-only rejection during transit or own impact. No real execution or profitability claim.

Primary comparison C vs A on complete paired slots. Require at least 1,000 pairs and coverage across the 30 days. As a sensitivity check resample whole study days in pairs of sides, 10,000 replicates with seed 3027. Require a positive one-sided 95% lower bound for mean savings, verified fees covering the run, and disclose tail costs and gaps before recommending further validation. This is not authorization for trading.
