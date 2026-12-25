"""Synthetic messages only. Rules route cases for review, not decisions."""
import json
import re
import sqlite3
from pathlib import Path
from contextlib import closing
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import classification_report, confusion_matrix

HOME=Path(__file__).resolve().parent
TOPICS={
    'Access':r'login|sign in|fingerprint|face id|password|verification code|locked out',
    'Payments':r'transfers?|payments?|payees?',
    'Alerts':r'alerts?|notifications?',
    'Cards':r'cards?',
    'Fees':r'fees?|charge|exchange rate',
    'Support':r'chat|agent|contact centre|help desk|callback|support'
}
NEG=r"failed|failing|cannot|can't|missing|late|stuck|expired|unclear|error|unresolved|waiting|twice|no|never|disappeared|wrong|declined|unexplained|unexpected|slow|blank|locked out|freezes|crashed|stopped working|disconnecting|without|still pending|pending even|has not replied|not working|not easy|not explained|did not authorise|too high|duplicate|stolen|unauthorised|suspicious"
POS=r'love|easy|helpful|clear|perfectly|earlier|excellent|great|polite|fast|faster|instantly|reliable|useful|quick|quickly|fixed|easier|thank you'
HIGH=r'fraud|stolen|without permission|suspicious|unauthorised|did not authorise|twice|duplicate|card is missing|balance went down'
ASK=r'please|could you|would like|can you|let me|wish'
def hit(pattern,text):
    return bool(re.search(r'\b(?:'+pattern+r')\b',text.lower()))


def classify(text):
    topics=[t for t,pattern in TOPICS.items() if hit(pattern,text)]
    topic=topics[0] if len(topics)==1 else 'Review'
    neg=hit(NEG,text)
    pos=hit(POS,re.sub('not easy','',text,flags=re.I))
    urgent=hit(HIGH,text)
    return dict(topic=topic,sentiment='Negative' if neg else 'Positive' if pos else 'Neutral',
                manual=int(topic=='Review' or (neg and pos) or urgent),
                urgent=int(urgent),request=int(hit(ASK,text)))


def score(rows):
    return pd.concat([rows,pd.DataFrame([classify(x) for x in rows.text])],axis=1)


def main():
    out=HOME/'results'
    out.mkdir(exist_ok=True)
    notes=pd.read_csv(HOME/'reviews.txt',sep='|',names=['period','text'])
    audit=pd.read_csv(HOME/'benchmark.txt',sep='|',names=['true_topic','true_sentiment','text'])
    assert not set(audit.text)&set(notes.text) and notes.text.is_unique and audit.text.is_unique
    notes.insert(0,'id',['B%03d'%n for n in range(1,len(notes)+1)])
    labelled=score(notes)
    test=score(audit)
    stats={}
    for k in ['topic','sentiment']:
        truth=test['true_'+k]
        labels=sorted(truth.unique())
        rep=classification_report(truth,test[k],labels=labels,output_dict=True,zero_division=0)
        stats[k]={'correct':int((truth==test[k]).sum()),'tested':len(test),
                  'macroF1':rep['macro avg']['f1-score']}
        pd.DataFrame(rep).T.to_csv(out/(k+'_scores.csv'),index_label='class')
        matrix=confusion_matrix(truth,test[k],labels=labels+['Review'])
        pd.DataFrame(matrix[:-1],index=labels,columns=labels+['Review']).to_csv(out/(k+'_confusion.csv'),index_label='actual')
    print(stats)
    (out/'validation.json').write_text(json.dumps(stats,indent=2))
    test.to_csv(out/'benchmark_scored.csv',index=False)
    labelled.to_csv(out/'classified.csv',index=False)
    labelled.query('manual==1').sort_values(['urgent','id'],ascending=[False,True]).to_csv(out/'review_queue.csv',index=False)
    # Extract phrases only from negative reviews. Report the phrases, not causal claims.
    negatives=labelled[labelled.sentiment=='Negative']
    vector=TfidfVectorizer(stop_words='english',ngram_range=(1,2),min_df=2)
    x=vector.fit_transform(negatives.text)
    terms=vector.get_feature_names_out()
    phrases={}
    for t in sorted(labelled.topic.unique()):
        mask=negatives.topic.to_numpy()==t
        if mask.any():
            weights=x[mask].mean(axis=0).A1
            phrases[t]=[terms[i] for i in weights.argsort()[::-1] if weights[i]>0][:5]
    (out/'terms.json').write_text(json.dumps(phrases,indent=2))
    with closing(sqlite3.connect(':memory:')) as db:
        labelled.to_sql('feedback',db,index=False)
        summary=pd.read_sql_query((HOME/'analysis.sql').read_text(),db)
    assert summary.reviews.sum()==len(notes)
    assert (summary.positive+summary.negative+summary.neutral==summary.reviews).all()
    assert (summary.priority_review<=summary.needs_check).all()
    assert classify('Cannot sign in and payment failed')['topic']=='Review'
    assert classify('I did not authorise this payment')['urgent']
    assert classify('Not easy to find my card')['sentiment']=='Negative'
    assert classify('The agent was helpful but my issue is unresolved')['manual']
    summary.to_csv(out/'summary.csv',index=False)
    print(summary.groupby('topic').sum(numeric_only=True).to_string())
    print(summary[summary.topic=='Payments'].to_string())
    from display import create
    create(HOME,'bank')


if __name__=='__main__':
    main()
