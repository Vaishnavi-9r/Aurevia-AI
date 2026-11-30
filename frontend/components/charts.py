import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd

from components.theme import COLORS


def style_axes(fig, ax):
    fig.patch.set_facecolor(COLORS["card"])
    ax.set_facecolor(COLORS["card"])
    ax.tick_params(colors=COLORS["muted"], labelsize=9)
    ax.xaxis.label.set_color(COLORS["muted"])
    ax.yaxis.label.set_color(COLORS["muted"])
    ax.title.set_color(COLORS["text"])
    for spine in ax.spines.values():
        spine.set_color(COLORS["border"])
    ax.grid(color=COLORS["border"], alpha=0.6, linewidth=0.7)


def price_chart(frame, title="Gold futures history", forecast_frame=None, date_range=None):
    fig, ax = plt.subplots(figsize=(11, 4.5))
    if len(frame) == 1:
        ax.scatter(frame["date"], frame["gold_close"], color=COLORS["gold"], edgecolor=COLORS["text"],
                   linewidth=1.2, s=85, zorder=4, label="Historical observed close")
    else:
        ax.plot(frame["date"], frame["gold_close"], color=COLORS["gold"], linewidth=2.0,
                marker="o" if len(frame) <= 12 else None, markersize=4, label="Historical observed close")
    if forecast_frame is not None and not forecast_frame.empty:
        last = frame.iloc[-1]
        forecast_dates = [last.date, *forecast_frame["forecast_date_estimate"].tolist()]
        forecast_prices = [float(last.gold_close), *forecast_frame["forecast_price_usd_oz"].astype(float).tolist()]
        ax.plot(forecast_dates, forecast_prices, color=COLORS["blue"], linewidth=2.0, linestyle=(0, (4, 3)),
                marker="o", markersize=4, label="Persistence reference")
    ax.set(title=title, xlabel="Date", ylabel="USD per troy ounce")
    style_axes(fig, ax)
    if date_range is not None:
        start, end = (mdates.date2num(pd.Timestamp(value).to_pydatetime()) for value in date_range)
        ax.set_xlim(start, end + 1)
        span_days = end - start
        if span_days <= 45:
            ax.xaxis.set_major_locator(mdates.DayLocator(interval=max(1, int(span_days // 7))))
            ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
        else:
            locator = mdates.AutoDateLocator(minticks=4, maxticks=8)
            ax.xaxis.set_major_locator(locator)
            ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(locator))
        fig.autofmt_xdate(rotation=0, ha="center")
    ax.legend(facecolor=COLORS["surface"], edgecolor=COLORS["border"], labelcolor=COLORS["text"], framealpha=1)
    fig.tight_layout()
    return fig
