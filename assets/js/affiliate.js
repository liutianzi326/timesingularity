/* ---------------------------------------------------------------------------
   Affiliate link registry — the ONLY file you edit to turn on monetisation.

   How it works
   ------------
   1. Join the program, then paste the tracking link you were given.
   2. Paste your tracking link below, keyed by the tool `id` from data.js.
   3. Any tool listed here:
        - uses this URL instead of `url`
        - gets an "Affiliate" badge on its card (FTC / ASA transparency)
        - keeps rel="nofollow sponsored" and gets utm params appended
   Tools left out of this map stay as plain editorial outbound links.

   Never put a link here that you would not defend editorially. The badge is
   shown to readers on purpose.
   ------------------------------------------------------------------------ */
window.TS_AFFILIATE = {
  /* ---- examples, commented out until you have real tracking links ----
     Only tools with a CONFIRMED, currently-open program are listed.
     Verified 2026-12-04 (Murf 20%/24mo/90d/PartnerStack and SE Ranking
     30%/120d/$50/PayPal twice-monthly re-checked against live pages). Order = expected value.

  // convertkit:   "https://kit.com/?ref=YOURID",                  // 50% first 12 months, then 10-20% if Bronze+; $5 payout min
  // beehiiv:      "https://www.beehiiv.com/?via=YOURID",          // 50-60% recurring, 12 months
  // seranking:    "https://seranking.com/?ga=YOURID",             // 30% recurring, lifetime, 120-day cookie, $50 min payout, PayPal twice a month (live page re-checked 2026-11-26)
  // make:         "https://www.make.com/en/register?pc=YOURID",   // 35% recurring, 12 months (Wise payout only, $100 + 3 paying users)
  // n8n:          "https://n8n.io/?ref=YOURID",                   // 30% recurring, 12 months
  // murf:         "https://murf.ai/?lmref=YOURID",                // 20% recurring, 24 months, 90-day cookie; apply at murf.ai/partner-with-us/affiliate (murf.ai/affiliate is 404)
  // elevenlabs:   "https://elevenlabs.io/?from=YOURID",           // 22% recurring, 12 months
  // writesonic:   "https://writesonic.com/?via=YOURID",           // 20% recurring, 12 months
  // descript:     "https://www.descript.com/?lmref=YOURID",       // $25 one-off per subscriber; all program pages 404 as of 2026-11-04 — treat as closed, do not apply
  // grammarly:    "https://grammarly.go2cloud.org/aff_c?offer_id=...",  // one-off, USD wire

     NOT available — do not add: Ahrefs, Screaming Frog, Cursor (no/terminated
     programs), Canva, Notion (closed to new affiliates as of 2026-10-09).
     Audit 2026-12-08 — live pages re-read: Murf /partner-with-us/affiliate
     still "recurring 20% commission for 24 months", 90-day cookie, PartnerStack
     (PayPal/Stripe); SE Ranking affiliate.html still 30%, 120-day first cookie,
     $50 minimum, PayPal twice a month ("Updated January 2026"). n8n /affiliates/
     and ElevenLabs /affiliates both 200. Kit /affiliate and beehiiv still 403
     bot-blocked from this network. No term or path change found on any program.
     Audit 2026-12-07 — murf.ai/partner-with-us/affiliate, seranking.com/affiliate.html
     and n8n.io/affiliates/ all HTTP 200 reachable (reachability check only; terms
     not line-by-line re-read this run). elevenlabs.io/affiliate-program returned
     404 — not referenced by any entry here (example link stays elevenlabs.io).
     Audit 2026-12-06 — Murf /partner-with-us/affiliate live page re-checked
     (HTTP 200): still "recurring 20% for 24 months", 90-day cookie, PartnerStack
     (PayPal/Stripe, alternative methods for non-PayPal regions); SE Ranking
     affiliate.html live page re-checked: still 30%, 120-day cookie, $50 minimum,
     PayPal twice a month ("Updated January 2026"). No term or path change.
     Audit 2026-12-05 — Murf /partner-with-us/affiliate live page re-checked
     (HTTP 200): still "recurring 20% for 24 months", 90-day cookie, PartnerStack
     (PayPal/Stripe); SE Ranking affiliate.html live page re-checked (footer
     "Updated January 2026"): still 30%, 120-day cookie, $50 minimum, PayPal
     twice a month. No term or path change found on either.
     Audit 2026-12-04 — Murf /partner-with-us/affiliate live page re-checked
     (HTTP 200): still "recurring 20% for 24 months", 90-day cookie, PartnerStack
     (PayPal/Stripe); SE Ranking affiliate.html live page re-checked: still 30%,
     120-day first cookie, $50 minimum, PayPal twice a month. No term or path
     change found on either.
     Audit 2026-12-02 — Murf /partner-with-us/affiliate live page re-checked
     (HTTP 200): still "recurring 20% for 24 months", 90-day cookie, PartnerStack
     (PayPal/Stripe); SE Ranking affiliate.html live: still 30%, 120-day cookie,
     $50 minimum, PayPal twice a month. No term or path change found.
     Audit 2026-12-01 — Murf /partner-with-us/affiliate live page re-checked
     (HTTP 200): still "recurring 20% for 24 months", 90-day cookie, PartnerStack
     (PayPal/Stripe); no term or path change found.
     Audit 2026-11-30 — Murf /partner-with-us/affiliate live page re-checked
     (HTTP 200): still "recurring 20% for 24 months", 90-day cookie; no term
     or path change found.
     Audit 2026-11-29 — Murf /partner-with-us/affiliate live page re-checked:
     still "recurring 20% for 24 months", 90-day cookie, PartnerStack
     (PayPal/Stripe); no term or path change found.
     Audit 2026-11-28 — Murf /partner-with-us/affiliate live page re-checked,
     still 200 and "20% / 24 months"; no term or path change found.
     Last terms audit: 2026-11-27 — all four live pages unchanged (Murf 20%/24
     months, ElevenLabs 22%/12 months, n8n 30%/12 months, SE Ranking 30% with a
     120-day cookie and a $50 minimum payout). Kit / beehiiv / Writesonic still
     unreachable from this network, so their terms remain unverified.
     Audit 2026-11-26 — one correction, no commission change:
     SE Ranking's live affiliate.html (page footer "Updated January 2026")
     still reads "30% commission", "cookies for 120 days", "payouts twice a
     month through PayPal once you reach the minimum threshold of $50" — the
     $5 threshold noted on 2026-11-23 does not appear on the page, so treat
     $50 as current. Murf still "20% on every successful referral" (24 months);
     ElevenLabs still 22% for the first 12 months; n8n still 30%. Kit and
     beehiiv still 403 bot blocks; Writesonic 000 (GFW).
     Prior audit 2026-11-23 — two path changes, no commission change:
     Murf's old /affiliate-program now 301s to /partner-with-us/affiliate, still
     "20% commission for 24 months"; SE Ranking still "30% commission" with a
     "120 days" cookie, but the payout threshold dropped from $50 to $5 with
     payouts "every two weeks". ElevenLabs still 22% for the first 12 months;
     n8n still 30% for 12 months. Kit, beehiiv, Make still 403 bot blocks;
     Writesonic 000 (GFW).
     Prior audit 2026-11-22 — ElevenLabs "22% of all payments for the first 12
     months with no limits"; SE Ranking affiliate-program.html → affiliate.html;
     n8n /affiliates 308 → /affiliates/ 200. Kit, beehiiv,
     Make still 403 bot blocks; Writesonic 000 (GFW); Descript /affiliates
     still 404. No program terms changed.
     2026-11-06 — n8n.io/affiliates returns 200 (terms
     re-verified 2026-10-31: 30% first year, unchanged). Writesonic: site
     unreachable from this network this run, still needs a manual browser
     check. 2026-11-05 — ElevenLabs re-verified on
     elevenlabs.io/affiliates ("22% of all payments for the first 12 months
     with no limits", across ElevenAgents / ElevenCreative / ElevenAPI) — no
     change. SE Ranking re-verified on seranking.com/affiliate-program.html:
     "we store your referred users' cookies for 120 days", twice-monthly
     PayPal payouts — 30% / $50 minimum unchanged. beehiiv and Kit both still
     return 403 bot blocks, so those two still need a manual browser check.
     2026-11-04 — Murf re-verified on
     murf.ai/partner-with-us/affiliate: "recurring 20% commission for 24
     months", 90-day cookie, PartnerStack payouts — no change. Kit still
     returns a 403 bot block. Descript: both descript.com/affiliates and
     descript.com/partner now 404 and partnerstack.com/company/descript is
     gone, so the program is treated as CLOSED until a live page reappears —
     do not apply, do not enable the link below.
     2026-11-02 — ElevenLabs re-verified on
     elevenlabs.io/affiliates ("earn up to 22% commission over 12 months",
     "22% of all payments for the first 12 months", covering ElevenAgents /
     ElevenCreative / ElevenAPI) — no change. Kit and Make both returned 403
     bot blocks this run, so both still need a manual check.
     2026-10-31 — n8n re-verified on n8n.io/affiliates
     ("30% on all n8n Cloud referrals for the first year", 12 months) and
     SE Ranking re-verified on seranking.com/affiliate-program.html (30%
     commission, $50 minimum, twice-monthly PayPal payouts) — both unchanged.
     Kit / beehiiv returned 403 bot blocks and descript.com/affiliate*
     returned 404 this run, so those three still need a manual check.
     2026-10-29 — ElevenLabs re-verified on
     elevenlabs.io/affiliates: "up to 22% commission on every paying
     customer", consistent with the recorded 22% recurring / 12 months,
     no change. 2026-10-26 — Murf re-verified on
     murf.ai/partner-with-us/affiliate: 20% recurring for 24 months, no
     change. SE Ranking re-verified on seranking.com/affiliate-program.html:
     30% commission, 120-day cookie, $50 minimum, twice-monthly PayPal
     payouts, no change (Payoneer still absent).
     2026-10-25 — n8n re-verified on n8n.io/affiliates:
     30% on all n8n Cloud referrals for 12 months, no change. Grammarly /
     Writesonic / Make / beehiiv could not be verified this run (JS-rendered
     page, GFW timeout, 403 bot block) — check by hand before applying.
     2026-10-24 — Descript re-verified on descript.com/affiliate:
     $25 per new subscriber, monthly PayPal payouts, no minimums; program is
     migrating to PartnerStack and existing affiliates must reapply.
     2026-10-23 — Kit re-verified on kit.com/affiliate (was
     bot-blocked on 10-21): 50% for the first 12 months, plus 10/15/20%
     recurring after that once you hold Bronze/Silver/Gold, which needs 10+
     paying referrals per year; $5 payout minimum, paid via PartnerStack.
     SE Ranking (2026-10-21): 30% recurring for the life of the referral,
     120-day cookie, $50 minimum, payouts twice monthly via PayPal (Payoneer
     no longer listed).
  */
};

/* Optional: which network each link belongs to. Purely for your own reporting. */
window.TS_AFFILIATE_NETWORK = {
  /* chatgpt: "Direct", claude: "PartnerStack", surfer: "Impact" */
};
