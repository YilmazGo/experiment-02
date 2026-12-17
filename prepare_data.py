import csv
from pathlib import Path
import pandas as pd
base = Path(__file__).resolve().parent
frames = []
for path in sorted((base/'raw_data').glob('*.csv')):
    with path.open(encoding='utf-8-sig', newline='') as f:
        rows = [r for r in csv.reader(f) if r]
    header = rows[0]
    body = [next(csv.reader([r[0]])) if len(r)==1 else r for r in rows[1:]]
    assert all(len(r)==len(header) for r in body), path
    frame = pd.DataFrame(body, columns=header)
    frame['source_file'] = path.name
    frames.append(frame)
d = pd.concat(frames, ignore_index=True)
for c in ['correct','completed']:
    assert d[c].str.lower().isin(['true','false']).all()
    d[c] = d[c].str.lower().eq('true')
for c in ['experiment_version','order','response_seconds','viewport_width','viewport_height','total_test_seconds']:
    d[c] = pd.to_numeric(d[c])
# Only identical measurement records are deduplicated; conflicting records fail validation.
d = d.drop_duplicates(subset=d.columns.difference(['source_file']).tolist())
assert not d.duplicated(['participant_id','question_id']).any()
assert d.completed.all() and d.session_type.eq('main').all() and d.experiment_version.eq(3).all()
assert d.response_seconds.gt(0).all() and d.correct.eq(d.answer.eq(d.expected)).all()
assert d.groupby('participant_id').size().eq(12).all()
assert d.groupby('participant_id').track.nunique().eq(1).all()
assert d.groupby(['participant_id','layout']).size().eq(6).all()
assert d.groupby(['participant_id','layout','expected']).size().eq(3).all()
assert len(d)==252 and d.participant_id.nunique()==21
d.sort_values(['participant_id','order']).to_csv(base/'all_results_validated.csv',index=False)
print('Validated:',len(d),'observations;',d.participant_id.nunique(),'participants')
