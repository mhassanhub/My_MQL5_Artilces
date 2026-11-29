#+------------------------------------------------------------------+
#| Imports                                                          |
#+------------------------------------------------------------------+
from market_data import FEATURE_COLUMNS, add_features, load_rates
from mt5_link import ConnectionSettings, MT5Link

SYMBOL = "EURUSD"                              # use the symbol you trained on
TIMEFRAME = "M15"                              # use the timeframe you trained on
HISTORY_BARS = 5000                            # long history, as in training
WINDOW = 300                                   # closes the EA sends
CHECKS = 100                                   # recent bars to compare


#+------------------------------------------------------------------+
#| main                                                             |
#+------------------------------------------------------------------+
def main() -> int:
    link = MT5Link(ConnectionSettings())
    if not link.connect():
        return 1
    try:
        frame = load_rates(SYMBOL, TIMEFRAME, HISTORY_BARS)    # long history
    finally:
        link.disconnect()
    full = add_features(frame[["close"]])      # reference: features from the long history
    worst = {name: 0.0 for name in FEATURE_COLUMNS}            # largest absolute gap per feature
    for k in range(CHECKS):
        end = len(frame) - k                   # window ends k bars before the last bar
        part = add_features(frame[["close"]].iloc[end - WINDOW:end])   # features from 300 bars only
        stamp = frame.index[end - 1]           # the bar being compared
        for name in FEATURE_COLUMNS:
            gap = abs(float(full.loc[stamp, name]) - float(part.loc[stamp, name]))
            worst[name] = max(worst[name], gap)
    for name in FEATURE_COLUMNS:
        scale = float(full[name].std())        # typical size of the feature
        print(f"{name}: largest gap {worst[name]:.3e} ({worst[name] / scale:.2e} of one std)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())