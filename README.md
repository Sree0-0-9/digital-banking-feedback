# Digital banking feedback and sentiment

Sreenath Suman | Independent product and business analysis | Python, scikit-learn, SQLite, Power BI and DAX

**Which app problem should the team investigate first?** Start with payment status and duplicate submission concerns. In the synthetic quarter, 25 of 35 messages about payments were negative. Their share went from 4 of 7 in January to 14 of 17 in March. Without transaction volumes, this does not establish that more transactions failed.

Open [Dashboard.html](Dashboard.html) locally. Choose March, Payments and Priority to see five examples. Read the [requirements and acceptance tests](service-change.md) to see how the evidence could inform a change.

## Evidence to action

1. [97 authored messages](reviews.txt) cover six topics over three fictional months. A separate Review category holds the seven messages without a single clear topic. No reviews were scraped and there are no real customers, accounts or reported business outcomes.
2. [Rules](study.py) recognise topics, positive and negative wording, request cues and possible financial harm. Negative cues take precedence. Mixed sentiment, multiple or absent topics and all priority cases require human review. No automated financial action follows.
3. [TF-IDF](results/terms.json) ranks frequently distinctive words and word pairs in negative examples by topic. Terms must occur in at least two negative messages. This describes vocabulary, not cause or severity. [SQL](analysis.sql) reconciles totals, including the unresolved Review category.
4. [22 reviews need checking](results/review_queue.csv), including 15 priority flags. B015 is a useful false alarm: two card declines are not evidence of a duplicate charge. B044 mentions a missing card and support, so a single topic would hide part of the issue. Keep both for a human to assess.

## What the benchmark shows

[36 separate labelled examples](benchmark.txt) have six examples per topic, balanced across the three sentiment classes. See [every prediction](results/benchmark_scored.csv), [topic errors](results/topic_confusion.csv) and [sentiment errors](results/sentiment_confusion.csv).

| Task | Exact matches | Accuracy | Macro F1 |
|---|---:|---:|---:|
| Topic | 33/36 | 91.7% | 0.955 |
| Sentiment | 34/36 | 94.4% | 0.945 |

Topic abstentions count as misses. Macro F1 averages the defined true classes. The same project authoring process produced the rules and examples. This is a functional check, not an independent estimate of real customer accuracy. Before operational use, collect consented and deidentified data, double label a new time period, measure priority recall, and test language and accessibility differences. Sarcasm, context and partial sentences remain limitations.

## Power BI Desktop

![Banking feedback by topic, month and review priority](screenshots/Banking_Feedback.png)

The two monthly charts focus on payments. Read the number of negative messages alongside their share of all payment messages that month.

The [standalone Power BI report](PowerBI/Banking_Feedback.pbix) includes the data shown above. The script below rebuilds the simpler PBIP source project, not the standalone PBIX.

## Data quality checks

97 unique messages were checked against all 21 topic and month combinations. The 22 messages flagged for review matched the queue. Access and Alerts had complaints but no review flags.

## Reproduce locally

Use Python 3.12 in a fresh virtual environment in this folder. The build needs no network once dependencies are installed.

~~~sh
python -m pip install -r requirements.txt
python study.py
~~~

The script checks the calculations and rebuilds [results](results), the offline dashboard and the [Power BI project](PowerBI/Study.pbip). Keep both Power BI subfolders beside the PBIP. In Power BI Desktop, open the project and refresh the embedded [summary](results/summary.csv). [Measures.dax](PowerBI/Measures.dax) contains a grouped query. For a file connection instead, define a text parameter called SourcePath with the absolute CSV path and use [this query](PowerBI/Refresh-from-CSV.pq). The native report covers the main comparisons. The interactive case study includes additional detail. The screenshot below is the HTML version.

![Feedback and review queue](Preview.png)
