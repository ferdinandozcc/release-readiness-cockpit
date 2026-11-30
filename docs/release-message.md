# Release message (template mode)

Release R26.12 (Subscriptions and loyalty update): business readiness as of 27 Nov 2026. Go-live is planned for 10 Dec 2026 and UAT closes on 3 Dec 2026.

184 of 192 scenarios have passed across 6 markets, and 8 defects were fixed during UAT. Markets cleared to launch, including those with conditions, cover 86.5% of active consumers.

Ready (GO): Germany, Spain, Portugal. Signed off: Germany, Portugal. Waiting for market sign-off: Spain.
Italy is a CONDITIONAL GO. Before go-live, the team needs to retest and close DEF-302 (local payment method times out on 3-D Secure step) and DEF-303 (tier badge not updated until next login).
Czechia is a CONDITIONAL GO. Before go-live, the team needs to run the 2 blocked scenarios (register device by QR code and start a warranty claim).
Poland is a NO-GO and stays on the current release until this is fixed and retested: DEF-305 (national age-verification step can be skipped on app).

Follow-up from INC-2033: "Review provider SLA and service credits" (Procurement) was due on 15 Nov 2026 and is overdue.

Top improvement for the next cycle: IMP-01, Fallback age-verification route when the provider is down (priority 97 out of 100).
