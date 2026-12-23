# Retention analysis and continuous learning

## Retrieve data
1. Verify authorized account identity. Use YouTube Studio > Content > video > Analytics > Overview or Engagement > Audience retention. Select period and segment; see typical retention where available. Read chart and actual video/time-coded script together. Wait for processing; highlighted key moments depend on eligibility/data.
2. Studio has documented second-by-second retention for dates from Nov 25, 2026. Earlier dates can be coarser. Use actual granularity. Authorized API reports use elapsedVideoTimeRatio, audienceWatchRatio, relativeRetentionPerformance where supported. Ratio reports typically have 100 points: interval width = duration/100; timestamp endpoint = ratio × duration. Retention above 100% can reflect rewatching.
3. Store data per video, date range, views, format, segments, metric definition and resolution. No competitor-private retention, unsupported exact-second precision, or fabricated numbers.

## Diagnose
- Compare 0–5 s, opening/first 30 s when appropriate, middle, payoff, ending, and largest local declines against baseline trend. Record absolute percentage point changes; flag noise and normal ending.
- For each candidate drop, inspect exact script, footage, audio, transition, pacing and packaging promise. Distinguish possible skip from leave; aggregate data does not identify either for an individual. A spike might be replay, skip-to, confusion or interest.
- Produce a specific repair, alternative explanations, confidence and validation metric. Do not use coercive mechanisms to prolong children's viewing.
- Example (synthetic): 24–32 s, 76% to 61%, -15 pp; repeated explanation, likely delayed payoff; shorten duplicate narration and show demonstration; test early-middle retention on comparable next episode. Not evidence about any real channel.

## Learning ledger
Save each rule with ID, evidence references, report date, format, age band, observation, alternative causes, hypothesis, proposed fix, confidence, status, target metric and validation plan. Use aggregate data only.
- candidate: one observation, not causal;
- trial: applied to new comparable script;
- validated: repeated supporting evidence, still context-dependent;
- rejected: evidence fails or change harms quality.
Before writing, select applicable rules, place IDs beside the affected scenes and QA them. After publication with enough data, compare to similar episodes and appropriate traffic/date/format cohorts; check confounding, update status and preserve history.

## Official references
- https://support.google.com/youtube/answer/9314415
- https://developers.google.com/youtube/analytics/dimensions
- https://developers.google.com/youtube/analytics/channel_reports
- https://support.google.com/youtube/answer/16391400
