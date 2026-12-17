"""Regenerate report Figures 10–14 from the validated and inferential CSVs."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

p = Path(__file__).resolve().parent
d = pd.read_csv(p / 'all_results_validated.csv')
r = pd.read_csv(p / 'inferential_results.csv')
assert len(d) == 252 and d.participant_id.nunique() == 21
plt.rcParams.update({'font.size': 10, 'axes.spines.top': False,
                     'axes.spines.right': False})

def save(fig, name):
    fig.tight_layout()
    fig.savefig(p / name, dpi=180, bbox_inches='tight')
    plt.close(fig)
    print('Saved:', name)

# Figure 10: task-level means, not participant-level means.
conditions = [(t, l) for t in ['code', 'text'] for l in ['unified', 'side']]
x = np.arange(4)
fig, ax = plt.subplots(figsize=(7.2, 2.5))
for i, (data, label) in enumerate([(d, 'All answers'), (d[d.correct], 'Correct only')]):
    values = [data.loc[(data.track == t) & (data.layout == l), 'response_seconds'].mean()
              for t, l in conditions]
    ax.bar(x + (i-.5)*.36, values, .36, label=label)
ax.set(xticks=x, xticklabels=['Code U', 'Code S', 'Text U', 'Text S'],
       ylabel='Mean response time (s)', ylim=(0, 42))
ax.legend(loc='upper right', ncol=2, frameon=False)
save(fig, 'figure_10_all_vs_correct.png')

# Figures 11–12: paired mean differences and 95% confidence intervals.
for metric, scale, label, name in [
    ('accuracy', 100, 'Mean accuracy difference (percentage points)', 'figure_11_accuracy_ci.png'),
    ('correct', 1, 'Mean response-time difference (seconds)', 'figure_12_response_time_ci.png')]:
    v = r[r.metric == metric].set_index('track').loc[['code', 'text', 'overall']]
    means = v.difference.to_numpy() * scale
    low = v.ci_low.to_numpy() * scale
    high = v.ci_high.to_numpy() * scale
    fig, ax = plt.subplots(figsize=(7.2, 2.3))
    ax.errorbar(means, [2, 1, 0], xerr=[means-low, high-means], fmt='o',
                color='#355b80', capsize=4)
    ax.axvline(0, color='black', linestyle='--', linewidth=1)
    ax.set(yticks=[2, 1, 0], yticklabels=['Code', 'Text', 'Overall'],
           xlabel=label, ylim=(-.6, 2.6))
    save(fig, name)

# Figure 13: overall two-tailed p-values under three inclusion rules.
v = r[r.track == 'overall'].set_index('metric').loc[['all', 'correct', 'correct_no_outliers']]
fig, ax = plt.subplots(figsize=(7.2, 2.3))
ax.scatter(v.p, [2, 1, 0], color='#355b80')
ax.axvline(.05, color='#444444', linestyle='--', label='α = 0.05')
ax.set(yticks=[2, 1, 0], yticklabels=['All answers', 'Correct only', 'Correct, excluding flagged'],
       xlabel='Two-tailed p-value (overall)', xlim=(0, .5), ylim=(-.6, 2.6))
ax.legend(frameon=False, loc='upper right')
save(fig, 'figure_13_sensitivity_pvalues.png')

# Figure 14: overall participant-level mean times for correct answers and accuracy.
v = r[r.track == 'overall'].set_index('metric')
fig, ax = plt.subplots(figsize=(7, 3.2))
for i, (layout, label) in enumerate([('unified', 'Unified'), ('side', 'Side-by-Side')]):
    time = v.loc['correct', layout]
    acc = 100 * v.loc['accuracy', layout]
    ax.scatter(time, acc, s=55)
    ax.annotate(f'{label} ({time:.2f} s, {acc:.2f}%)', (time, acc),
                xytext=(7, 7 if i == 0 else -12), textcoords='offset points', fontsize=9)
ax.annotate('Preferred direction', xy=(25.8, 97), xytext=(28, 93),
            arrowprops={'arrowstyle':'->'}, fontsize=9)
ax.set(xlabel='Mean response time (seconds)', ylabel='Accuracy (%)', xlim=(25,36), ylim=(80,100))
ax.grid(alpha=.2)
ax.set_axisbelow(True)
save(fig, 'figure_14_speed_accuracy.png')
