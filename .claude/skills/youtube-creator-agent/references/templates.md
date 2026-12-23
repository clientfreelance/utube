# Persistent state and output templates

Create research/, strategy/, episodes/, analytics/, learning/, reports/, config/ and state/ in the owner's approved workspace. Never put credentials into files.

## Tables (CSV headers)
niches.csv: niche,age_band,language,format,demand,momentum,opportunity,repeatability,feasibility,benefit,economics,raw_score,confidence,adjusted_score,gate,evidence_links,decision
searches.csv: query,locale,observed_at,rank,result_type,video_id,url,title,notes
competitors.csv: channel,video_id,url,format,uploaded_at,observed_at,views,duration,views_per_day,thumbnail_observation,hook_observation,structure,rights_notes
backlog.csv: episode_id,idea,source,intent,age_band,benefit,unique_premise,cost_estimate,priority,status
calendar.csv: date,episode_id,format,stage,approval_status,owner,dependency
storyboard.csv: scene_id,in_time,out_time,visual,dialogue,sound,camera,asset_id,learning_rule_ids
assets.csv: asset_id,path,kind,source,license,tool,cost,verified
snapshots.csv: video_id,format,report_start,report_end,captured_at,views,impressions,ctr,watch_time,avg_view_duration,avg_pct_viewed,traffic_source,notes
retention.csv: video_id,report_start,report_end,view_count,segment,point_t,interval_start,interval_end,granularity,retention_pct,source
diagnoses.csv: video_id,interval,before_pct,after_pct,pp_delta,scene,observation,hypothesis,alternatives,repair,confidence,rule_id
experiments.csv: experiment_id,episode_id,variant,scope,metric,baseline,report_window,confounders,status,outcome

Use missing/NA where unavailable, never fabricate. Capture source/metric definitions separately.

## Episode folder
brief.md — target audience, objective, promise, payoff, duration hypothesis, cost cap, evidence, learning rules
script.md — timecodes, narration/action, start-middle-end, applied rules
storyboard.csv, assets.csv — see headers
metadata.md — selected title, alternatives, thumbnail variants, description, verified chapters, captions, audience rationale, tags, credits/disclosures
shorts.md — source IDs, exact in/out, vertical edit/caption, independent payoff
qa.md — safety, rights, accuracy, package alignment, complete playback, accessibility, cost, outstanding issues
render-manifest.json — paths, duration, dimensions, tools, cost, render status, actual video ID/status if verified

## Rule example (synthetic data only)
```json
{"id":"R-001","evidence":"example-video, 24–32s, 76%→61%","scope":{"format":"long","age_band":"6–8"},"hypothesis":"Repeated narration may delay payoff","alternatives":["traffic mismatch","normal decline"],"fix":"Replace repeated sentence with visual demonstration","confidence":"low","status":"candidate","test":"compare matched middle-section retention and editorial clarity","applied_episode_ids":[]}
```

## Run state
Unique run ID, channel identity, approved scope and budgets, current episode/operation, completed artifacts, next step, retries, timestamps, blockers, and stop switch. Use idempotency and locks; never retry publication without checking status. Default zero paid spend and no public account writes until authorized.

## Daily report
- Verified evidence and newly selected decisions
- Created files, QA status, actual account actions versus drafts
- Retention observations / rules created, applied, validated or retired
- Experiment status and uncertainty
- Cost / budget
- Blocked capabilities, needed approvals, next action
