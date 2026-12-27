"""Drawing helpers shared by the figures of the book."""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

B, R, G, K, O = '#1f4e8c', '#b5341f', '#2e7d4f', '#444444', '#c77d0a'
STYLE = {'font.family': 'serif', 'font.serif': ['DejaVu Serif'],
         'mathtext.fontset': 'cm', 'font.size': 9, 'axes.linewidth': .7,
         'axes.grid': True, 'grid.linewidth': .35, 'grid.alpha': .6,
         'lines.linewidth': 1.4, 'figure.figsize': (6, 3), 'figure.dpi': 110,
         'savefig.dpi': 160, 'savefig.bbox': 'tight', 'legend.fontsize': 8,
         'axes.prop_cycle': plt.cycler(color=[B, R, G, O, K, '#7a4b94'])}


def fig(n=1, w=6.4, h=2.8, **kw):
    """Figure with n panels in one row."""
    f, ax = plt.subplots(1, n, figsize=(w, h), layout='constrained', **kw)
    return ax


def lab(ax, x, y, title=None, legend=False):
    ax.set(xlabel=x, ylabel=y)
    if title:
        ax.set_title(title, loc='left', fontsize=9)
    if legend:
        ax.legend()


def matrices(items, titles, fmt='{:g}'):
    """Arrays drawn as grids of cells with their values."""
    items = [np.atleast_2d(np.asarray(m)) for m in items]
    widths = [max(m.shape[1], 2.2) for m in items]
    rows = max(m.shape[0] for m in items)
    f, axs = plt.subplots(1, len(items), figsize=(min(7, .62*sum(widths)+.5*len(items)), .42*rows+.6),
                          gridspec_kw={'width_ratios': widths}, squeeze=False)
    for ax, m, t in zip(axs[0], items, titles):
        ax.axis('off'); ax.set_xlim(-.1, max(m.shape[1], 2.2)+.1); ax.set_ylim(-rows-.1, .1)
        for i in range(m.shape[0]):
            for j in range(m.shape[1]):
                ax.add_patch(Rectangle((j, -i-1), 1, 1, fc='#eef2f8', ec=B, lw=.8))
                v = m[i, j]
                ax.text(j+.5, -i-.5, v if isinstance(v, str) else fmt.format(v), ha='center', va='center', fontsize=8)
        ax.set_title(t, fontsize=8.5, loc='left')


def flow(items, notes=None, w=6.6, colors=None):
    """Sequence of boxes joined by arrows; notes go under each box."""
    n = len(items)
    f, ax = plt.subplots(figsize=(w, 1.25 if notes else .9))
    ax.axis('off'); ax.set_xlim(0, n); ax.set_ylim(-.55 if notes else 0, 1)
    for i, s in enumerate(items):
        c = (colors or ['#eef2f8']*n)[i]
        ax.add_patch(FancyBboxPatch((i+.07, .15), .74, .7, boxstyle='round,pad=0,rounding_size=.05', fc=c, ec=K, lw=.8))
        ax.text(i+.44, .5, s, ha='center', va='center', fontsize=7.4)
        if i < n-1:
            ax.annotate('', (i+1.06, .5), (i+.82, .5), arrowprops=dict(arrowstyle='->', lw=1))
        if notes and notes[i]:
            ax.text(i+.44, .03, notes[i], ha='center', va='top', fontsize=7.5, color=B)


def branches(left, mids, right):
    """One input split in parallel branches and joined again."""
    n = len(mids)
    f, ax = plt.subplots(figsize=(6.2, .75*n+.3)); ax.axis('off')
    ax.set_xlim(0, 10); ax.set_ylim(0, n)
    def box(x, y, w, s, c='#eef2f8'):
        ax.add_patch(FancyBboxPatch((x, y-.33), w, .66, boxstyle='round,pad=0,rounding_size=.08', fc=c, ec=K, lw=.8))
        ax.text(x+w/2, y, s, ha='center', va='center', fontsize=8)
    box(.1, n/2, 2.1, left); box(7.8, n/2, 2.1, right, '#eaf4ec')
    for i, m in enumerate(mids):
        y = n-.5-i; box(3.3, y, 3.4, m, '#fbf1e6')
        for a, b in (((3.25, y), (2.25, n/2)), ((7.75, n/2), (6.75, y))):
            ax.annotate('', a, b, arrowprops=dict(arrowstyle='->', lw=.9))


def parity(ax, y, pred, unit='MPa', title=None, name='Resistencia'):
    ax.scatter(y, pred, s=10, alpha=.7)
    lim = [min(np.min(y), np.min(pred)), max(np.max(y), np.max(pred))]
    ax.plot(lim, lim, 'k--', lw=.9)
    lab(ax, f'{name} medida ({unit})', f'{name} predicha ({unit})', title)


def regions(ax, clf, X, y, names, title=None):
    """Decision regions of a classifier with two inputs."""
    X = np.asarray(X); y = np.asarray(y)
    a = [np.linspace(X[:, i].min(), X[:, i].max(), 150) for i in (0, 1)]
    g = np.meshgrid(*a)
    z = clf.predict(np.column_stack([g[0].ravel(), g[1].ravel()])).reshape(g[0].shape)
    ax.contourf(*g, z, levels=[-.5, .5, 1.5], colors=[B, R], alpha=.18)
    for c, col in ((0, B), (1, R)):
        ax.scatter(*X[y == c].T, s=7, color=col)
    ax.grid(False); lab(ax, *names, title)


# interactive figures (Plotly), shown only in the web version

def show(f, h=380):
    from IPython.display import HTML, display
    f.update_layout(template='simple_white', height=h, margin=dict(l=60, r=20, t=45, b=50), font=dict(family='serif', size=13),
                    colorway=[B, R, G, O, K], legend=dict(orientation='h', y=1.12))
    display(HTML('<script>window._d = window.define; window.define = undefined;</script><script src="plotly.min.js"></script><script>window.define = window._d;</script>' + f.to_html(include_plotlyjs=False, full_html=False, auto_play=False, config={'displaylogo': False, 'responsive': True})))


def slider(frames, names, label, active=0, play=False, h=400, ms=60, **layout):
    """Figure with a slider. frames: list of lists of traces, one list per position."""
    import plotly.graph_objects as go
    f = go.Figure(data=frames[active], frames=[go.Frame(data=d, name=str(n), traces=list(range(len(d)))) for d, n in zip(frames, names)])
    opt = dict(mode='immediate', frame=dict(duration=0, redraw=True), transition=dict(duration=0))
    f.update_layout(sliders=[dict(active=active, currentvalue=dict(prefix=label), pad=dict(t=45), steps=[dict(method='animate', label=str(n), args=[[str(n)], opt]) for n in names])], **layout)
    if play:
        run = dict(frame=dict(duration=ms, redraw=True), fromcurrent=True, transition=dict(duration=0))
        f.update_layout(updatemenus=[dict(type='buttons', direction='left', x=1, y=1.02, xanchor='right', yanchor='bottom', showactive=False, buttons=[
            dict(label='Reproducir', method='animate', args=[None, run]), dict(label='Pausa', method='animate', args=[[None], opt])])])
    show(f, h)
