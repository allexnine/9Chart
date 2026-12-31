window.CustomIndicators = window.CustomIndicators || [];
window.CustomIndicators.push(function(PineJS) {
  return {
    name: "My Custom Triple EMA",
    metainfo: {
      _metainfoVersion: 51,
      id: "MyCustomTripleEMA@tv-basicstudies-1",
      description: "Моя тройная скользящая (JS)",
      shortDescription: "Custom 3xEMA",
      is_price_study: true,
      format: { type: "price", precision: 2 },
      plots: [
        { id: "plot_0", type: "line" },
        { id: "plot_1", type: "line" }
      ],
      defaults: {
        styles: {
          plot_0: { linestyle: 0, linewidth: 2, plottype: 0, trackPrice: false, transparency: 0, visible: true, color: "#2962FF" },
          plot_1: { linestyle: 0, linewidth: 2, plottype: 0, trackPrice: false, transparency: 0, visible: true, color: "#FF6D00" }
        },
        inputs: { fastLen: 9, slowLen: 21 }
      },
      styles: {
        plot_0: { title: "Быстрая EMA", histogramBase: 0 },
        plot_1: { title: "Медленная EMA", histogramBase: 0 }
      },
      inputs: [
        { id: "fastLen", name: "Период быстрой", type: "integer", defval: 9, min: 1, max: 500 },
        { id: "slowLen", name: "Период медленной", type: "integer", defval: 21, min: 1, max: 500 }
      ]
    },
    constructor: function() {
      this.main = function(context, inputCallback) {
        this._context = context;
        this._input = inputCallback;
        const fastLen = this._input(0);
        const slowLen = this._input(1);
        const closeSeries = this._context.new_var(PineJS.Std.close(this._context));
        const fastEma = PineJS.Std.ema(closeSeries, fastLen, this._context);
        const slowEma = PineJS.Std.ema(closeSeries, slowLen, this._context);
        return [fastEma, slowEma];
      };
    }
  };
});
