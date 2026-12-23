"""
Streaming output captured from Claude (churn analysis).

The original file was a raw repr() of the response Message on one line.
It is reformatted here: the report text is shown as readable Markdown, and
the response metadata is kept in a dict below.
"""

# ---------------------------------------------------------------------------
# Response text (TextBlock.text, type='text', citations=None)
# ---------------------------------------------------------------------------
REPORT = """\
I analysed all 500 users (overall churn is 38.6%, with no missing values or duplicates). The main driver is customer-service contacts. Low viewing engagement and the Premium tier also matter, but less clearly. I haven't opened the final plot to check its layout, so give it a quick look.

**Plot:** `churn_drivers.png` (a 6-panel summary, saved to the output folder)

## Main findings

**1. Customer-service contacts are the strongest driver.**
- Churn rises steadily with the number of contacts in the last year:

| Contacts | Churn rate |
|---|---|
| 0–2 | about 25% |
| 3 | 41% |
| 4 | 57% |
| 5 or more | about 65% (8 users with 6 contacts: 75%) |

- Each extra standard deviation of contacts (about 1.2 contacts) raises the odds of churn by about 59%. This holds after controlling for engagement and tier (odds ratio 1.59, 95% CI 1.18–2.14, p=0.002).
- It is the most important feature in a permutation-importance test (drop in cross-validated AUC when shuffled), and it is the best single predictor on its own (AUC 0.66).

**2. Low engagement goes with higher churn, but it isn't clearly independent of service contacts.**
- Viewing hours, binge sessions, unique titles and session length each correlate with churn (r ≈ −0.22 to −0.25, all p<0.001).
- Churn falls from 54% in the lowest quintile of viewing hours to 22% in the highest.
- These four metrics are highly correlated with each other (r = 0.75–0.85), so they behave as one "engagement" signal. Users with low engagement also contact customer service more (r = −0.70 with hours).
- Once I control for service contacts and tier, engagement is no longer significant (OR 0.82 per SD, p=0.20). Engagement can predict churn, but I can't separate its effect from that of service contacts.
- Because of this overlap, the individual engagement metrics show no significant effect on their own in the full regression.

**3. Premium subscribers churn less.**
- Churn is 24% on Premium, 40% on Standard and 43% on Basic. The overall tier difference is significant (p=0.009).
- Premium has about half the odds of churn compared with Basic, after controls (OR 0.49, p=0.017). Standard and Basic are indistinguishable (OR 1.00).
- Premium has only 83 users, so this estimate is imprecise.

**4. Genre and monthly cost add little.**
- Genre is not significant overall (p=0.12). Horror (52%) and Thriller (48%) are highest, and Documentary (26%) is lowest, but the groups are small.
- Cost is a direct function of tier, so it adds no separate information.

## Segments
- The riskiest group is **low-engagement users with 4 or more service contacts**. Their churn is about 55–71%, against about 25% for users with 0–2 contacts.
- The data doesn't show whether service contacts cause churn or are a symptom of frustration. Both are plausible.

## Caveats
- Predictive power is modest: cross-validated AUC is about 0.67 for logistic regression and about 0.63 for a random forest. Important drivers are probably missing, such as tenure, price changes, payment problems and content availability.
- The data is cross-sectional and the sample is small. Some subgroup cells in the heatmap are tiny (for example n=4 or n=6), so don't over-read them.

## Suggested actions
- Flag users with 3 or more service contacts as at-risk and follow up proactively.
- Investigate what those contacts are about.
- Target low-engagement Basic and Standard users with re-engagement or upgrade offers.
"""

# ---------------------------------------------------------------------------
# Response metadata (rest of the Message object)
# ---------------------------------------------------------------------------
MESSAGE_METADATA = {
    "type": "message",
    "role": "assistant",
    "model": "claude-sonnet-5-5",
    "stop_reason": "end_turn",
    "stop_sequence": None,
    "stop_details": None,
    "diagnostics": None,
    "usage": {
        "input_tokens": 44658,
        "output_tokens": 6500,
        "thinking_tokens": 251,
        "cache_creation_input_tokens": 0,
        "cache_read_input_tokens": 0,
        "cache_creation": {
            "ephemeral_5m_input_tokens": 0,
            "ephemeral_1h_input_tokens": 0,
        },
        "server_tool_use": {
            "web_search_requests": 0,
            "web_fetch_requests": 0,
        },
        "inference_geo": "global",
        "service_tier": "standard",
        "speed": "standard",
    },
}


if __name__ == "__main__":
    print(REPORT)
